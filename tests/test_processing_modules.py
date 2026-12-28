import logging
from pathlib import Path

import gsw
import numpy as np
import pytest
import xarray as xr
from conftest import (
    assert_different_np_array,
    base_path,
    btl_path,
    cnv_path,
    hex_path,
    test_cnv,
)

from ctdam.conv.calculations import descent_rate
from ctdam.conv.cast_borders import get_downcast_end
from ctdam.conv.raw_conversion import calculate_oxsol
from ctdam.conv.unit_conversion import get_potential_density
from ctdam.exceptions import (
    BinnedDataError,
    MissingParameterError,
    NoDataError,
)
from ctdam.parser.read_ctd_data import parse
from ctdam.parser.seabird_data_files import BottleFile, BottleLogFile
from ctdam.proc.modules import (
    AirPressureCorrection,
    AlignCTD,
    BinAvg,
    CastBorders,
    LoopRemoval,
    WFilter,
    WildeditGEOMAR,
)
from ctdam.proc.modules.seabird_functions import CellTM
from ctdam.proc.utils import is_directly_measured_value

logger = logging.getLogger(__name__)


@pytest.fixture
def ds():
    return parse(test_cnv)


def test_alignctd_matches_seabird():
    """EMB356_11-1_aligned.cnv is EMB356_11-1.cnv after Sea-Bird's Align CTD
    with all oxygen columns advanced by 3 s."""
    ds = parse(test_cnv)
    seabird = parse(cnv_path / "EMB356_11-1_aligned.cnv")
    aligned = AlignCTD()(ds, {"oxygen": 3})
    last_3_seconds = 3 * 24
    np.testing.assert_array_equal(
        aligned.oxygen[:-last_3_seconds], seabird.oxygen[:-last_3_seconds]
    )
    # Sea-Bird writes its bad flag there instead of NaN
    assert np.isnan(aligned.oxygen[-last_3_seconds:]).all()


@pytest.mark.parametrize(
    "file", ["EMB356_11-1.cnv", "EMB295_14-1.cnv", "SO308-2_007_3.cnv"]
)
def test_wildedit_geomar(file):
    ds = parse(cnv_path / file)
    # a spike far outside the profile in fluorescence, whose values come in
    # coarse steps, right behind a gap of missing values that must not hide it
    fluorescence = ds.fluorescence.values
    top, bottom = np.nanmax(fluorescence), np.nanmin(fluorescence)
    fluorescence[950:1000] = np.nan
    fluorescence[1000] = top + (top - bottom)
    # light sensors are left alone, even with a spike in PAR
    par = ds.par_biosphericallicorchelsea.values
    par[1500] = 2 * np.nanmax(par)
    # a sensor stuck at one value has no outliers
    ds.turbidity.values[:] = 7.3
    # a bubble in the conductivity cell: a dip over several scans, whose
    # shallow edge stands out only once the deep scans left the statistics
    bubble = np.arange(3) + ds.sizes["scan"] // 2
    conductivity = ds.conductivity.values
    conductivity[bubble, 0] = conductivity[bubble[0] - 1, 0] * (
        1 + np.array([-0.012, -0.014, -0.004])
    )
    # the same with a single value slightly off the step grid
    shifted = ds.copy(deep=True)
    shifted.fluorescence.values[2000] += 1e-4

    for flag_points in (True, False):
        settings = {"flag_points": flag_points}
        new_ds = ds.proc.module("wildedit_geomar", settings)

        assert np.isnan(new_ds.fluorescence.values[1000])
        assert not np.isnan(new_ds.par_biosphericallicorchelsea.values[1500])
        assert np.isnan(new_ds.conductivity.values[bubble, 0]).all()
        for name in ds.data_vars:
            if not is_directly_measured_value(name):
                continue
            old, new = ds[name].values, new_ds[name].values
            # outliers are rare, a single value step is no outlier
            assert (np.isnan(new) & ~np.isnan(old)).mean() < 0.02, name
            # all other values stay unchanged
            kept = ~np.isnan(new)
            np.testing.assert_array_equal(new[kept], old[kept])
        if not flag_points:
            # outliers flag their whole scan
            assert new_ds.flag.values[1000]

        # the value off the step grid changes nothing
        shifted_ds = shifted.proc.module("wildedit_geomar", settings)
        flagged = int(np.isnan(new_ds.fluorescence).sum())
        flagged_shifted = int(np.isnan(shifted_ds.fluorescence).sum())
        assert abs(flagged_shifted - flagged) <= 1

    # casts shorter than the window work too
    ds.isel(scan=slice(0, 40)).proc.module("wildedit_geomar")


def test_wildedit_geomar_dual_sensors_only(ds):
    # a cast with only dual-sensor parameters after pressure
    ds = ds.drop_vars(
        ["fluorescence", "turbidity", "par_biosphericallicorchelsea"]
    )
    ds.temperature.values[1000, 1] += 5

    new_ds = ds.proc.module("wildedit_geomar", {"flag_points": False})

    assert new_ds.flag.values[1000]


def test_air_pressure_correction(ds):
    # the file was recorded at 1000.8 hPa
    custom_metadata = ds.attrs["custom_metadata"]
    assert "Air_Pressure = 1000.8 hPa" in custom_metadata
    # the conversion to sea pressure already assumes 1013.53 hPa of air
    ds.attrs["custom_metadata"] = custom_metadata.replace("1000.8", "1013.53")
    new_ds = AirPressureCorrection()(ds=ds)
    np.testing.assert_allclose(new_ds.pressure, ds.pressure)
    # 10 hPa more air pressure means 0.1 dbar less sea pressure
    ds.attrs["custom_metadata"] = custom_metadata.replace("1000.8", "1023.53")
    new_ds = AirPressureCorrection()(ds=ds)
    np.testing.assert_allclose(new_ds.pressure, ds.pressure - 0.1)


def test_airpressure_with_bugged_metadata(ds):
    # ds.meta.custom is rebuilt from the attrs on each access, so change those
    ds.attrs["custom_metadata"] = ds.attrs["custom_metadata"].replace(
        "1000.8 hPa", "definitely_not_a_number"
    )
    new_ds = AirPressureCorrection()(ds=ds)
    # an unreadable air pressure leaves the pressure alone
    np.testing.assert_array_equal(new_ds.pressure, ds.pressure)


def test_binned_data_error():
    ds = parse(cnv_path / "MSM140_1.cnv")
    with pytest.raises(BinnedDataError):
        AlignCTD()(ds=ds)
    with pytest.raises(BinnedDataError):
        CellTM()(ds=ds)
    with pytest.raises(BinnedDataError):
        WildeditGEOMAR()(ds=ds)


def test_bin_avg(ds, create_files, tmp_path):
    bin_variable = "pressure"
    if bin_variable not in ds:
        pytest.skip()
    new_ds = BinAvg()(
        ds=ds,
        arguments={
            "bin_variable": bin_variable,
            "bin_size": 0.1,
        },
    )
    # next to the source files only with -F, other tests list that folder
    out_dir = new_ds.access.path.parent if create_files else tmp_path
    out_path = out_dir / f"binavg_{new_ds.access.path.name}"
    new_ds.export.to_cnv(out_path)
    diff = np.diff(new_ds[bin_variable].data)
    assert len(diff[np.isclose(diff, 0.1)]) > len(diff) * 0.95
    assert new_ds.access.binned
    parse_in = parse(out_path)
    exclude_vars = {"time", "timeU", "flag"}
    parse_in_names = {
        name
        for name in parse_in.variables
        if not name.endswith("_qc") and name not in exclude_vars
    }
    new_ds_names = {
        name
        for name in new_ds.variables
        if not name.endswith("_qc") and name not in exclude_vars
    }
    assert parse_in_names == new_ds_names
    assert parse_in.access.size == new_ds.access.size


def test_bin_avg_errors():
    # no pressure and no time coordinate, binning by depth still works
    ds = parse(cnv_path / "SO300-2_063.cnv")
    with pytest.raises(MissingParameterError):
        BinAvg()(ds)
    assert BinAvg()(ds, {"bin_variable": "depth"}).access.binned
    # all scans flagged, e.g. a cast that is only a station hold
    ds = parse(test_cnv)
    ds["flag"][:] = 1
    with pytest.raises(NoDataError):
        BinAvg()(ds)
    # all pressure values flagged bad
    ds = parse(test_cnv)
    ds["pressure_qc"][:] = 4
    with pytest.raises(NoDataError):
        BinAvg()(ds)


def test_bin_avg_cast_type():
    # a cast with a long upcast after the deepest point
    ds = parse(hex_path / "M206_011_2_010.hex")
    # flagged scans before the deepest point must not shift the split
    flag = np.zeros(ds.sizes["scan"])
    flag[:1000] = 1
    ds["flag"] = ("scan", flag)
    down_end = get_downcast_end(ds.pressure.values, 1 / ds.access.sample_rate)
    downcast = ds.isel(scan=slice(None, down_end + 1))
    down = BinAvg()(ds)
    xr.testing.assert_equal(down.temperature, BinAvg()(downcast).temperature)

    up = BinAvg()(ds, {"cast_type": "up"})
    full = BinAvg()(ds, {"cast_type": "full"})
    # downcast, then the upcast from the bottom up, the bottom bin only once
    pressure = full.pressure.values
    bottom = pressure.argmax()
    assert (np.diff(pressure[: bottom + 1]) > 0).all()
    assert (np.diff(pressure[bottom:]) < 0).all()
    np.testing.assert_array_equal(
        full.temperature[: bottom + 1], down.temperature
    )
    np.testing.assert_array_equal(
        full.temperature[bottom + 1 :], up.temperature[1:]
    )
    with pytest.raises(ValueError):
        BinAvg()(ds, {"cast_type": "both"})


def test_modules_after_wildedit():
    # wildedit sets outliers to NaN, e.g. a pressure value near the start
    ds = parse(cnv_path / "EMB295_14-1.cnv").proc.module("wildedit_geomar")
    ds.pressure.values[1] = np.nan
    binned = ds.proc.workflow(["loopedit", "cast_borders", "binavg"])
    assert binned.access.binned


def test_wfilter(ds, create_files: bool):
    pre_ds = ds.copy(deep=True)
    new_ds = WFilter()(
        ds=ds,
        arguments={
            "tUrB iDIty": {"window_type": "median", "window_width": 10},
            "temperature": {"window_width": 50},
            "Oxygen": {"half_width": 2, "offset": 5},
            "Conductivity": {
                "window_type": "triangle",
                "window_width": 200,
                "half_width": 3,
                "offset": 3,
            },
        },
    )
    # lowercase keys work, unset values come from the parameter's defaults
    settings = new_ds.meta.provenance["wfilter"]
    assert settings["temperature"] == "gaussian, 50, 0.5, 0"
    assert settings["oxygen"] == "gaussian, 49, 2, 5"
    # check for boundary effects
    assert new_ds.pressure[0] > 0.2
    assert ds.access.size == new_ds.access.size
    # the filter is centred: no time shift, which would lower the pressure
    # of the descending CTD
    shift = np.nanmedian(new_ds.pressure.values - pre_ds.pressure.values)
    assert abs(shift) < 0.02
    for param in pre_ds:
        if param not in [
            "pressure",
            "temperature",
            "conductivity",
            "salinity",
            "oxygen",
            "fluorometer",
            "turbidity meter",
            "par_biosphericallicorchelsea",
            "spar",
        ]:
            continue
        if create_files:
            new_ds.export.to_cnv(
                f"wfilter_{new_ds.attrs['path_to_source_file']}"
            )
        assert_different_np_array(
            pre_ds[param].data, new_ds[param].data, new_ds
        )
    # NaN, here at the end of oxygen after AlignCTD, stay NaN and don't
    # pull their neighbours towards 0
    aligned = AlignCTD()(pre_ds)
    oxygen = aligned.oxygen.values
    filtered = WFilter()(aligned).oxygen.values
    assert np.isnan(oxygen).any()
    np.testing.assert_array_equal(np.isnan(filtered), np.isnan(oxygen))
    assert np.nanmax(np.abs(filtered - oxygen)) < 1


def test_cell_tm(ds, create_files):
    if not "conductivity" in ds:
        pytest.skip()
    pre_ds = ds.copy(deep=True)
    new_ds = CellTM()(
        ds=ds,
        arguments={},
    )
    if create_files:
        new_ds.export.to_cnv(f"celltm_{new_ds.attrs['path_to_source_file']}")
    assert_different_np_array(
        pre_ds.conductivity.data,
        new_ds.conductivity.data,
        new_ds,
    )
    # salinity and oxygen are recomputed with the corrected conductivity
    salinity = gsw.SP_from_C(
        new_ds.conductivity.values,
        new_ds.temperature.values,
        new_ds.pressure.values[:, np.newaxis],
    )
    np.testing.assert_allclose(new_ds.salinity.values, salinity)
    assert_different_np_array(pre_ds.oxygen.data, new_ds.oxygen.data)

    # the oxygen per oxygen solubility and volume stays the same
    def oxygen_per_solubility(ds):
        temperature, salinity = ds.temperature.values, ds.salinity.values
        density = get_potential_density(
            salinity, temperature, ds.pressure.values[:, np.newaxis], 0, 0
        )
        solubility = calculate_oxsol(temperature, salinity)
        return ds.oxygen.values / solubility * (density + 1000)

    np.testing.assert_allclose(
        oxygen_per_solubility(new_ds), oxygen_per_solubility(pre_ds), rtol=1e-6
    )
    # salinities are computed also where the data had none
    no_salinity = pre_ds.drop_vars(["salinity", "salinity_qc"])
    new_salinity = CellTM()(ds=no_salinity).salinity
    np.testing.assert_allclose(new_salinity, new_ds.salinity)
    # bad oxygen values stay bad
    bad_oxygen = pre_ds.copy(deep=True)
    bad_oxygen["oxygen"][:] = CellTM.bad_flag
    assert (CellTM()(ds=bad_oxygen).oxygen == CellTM.bad_flag).all()
    # after a temperature step of 1 K, the correction is alpha times the
    # dC/dT of the water (also in brackish water), then it decays with the
    # time constant tau (alpha 0.03 and tau 7 s for the SBE 9)
    step = pre_ds.copy(deep=True)
    step["temperature"][:] = 10.0
    step["temperature"][2000:] = 11.0
    corrected = CellTM()(ds=step).conductivity.values[:, 0]
    correction = corrected - step.conductivity.values[:, 0]
    pressure = step.pressure.values[2000]
    salinity = gsw.SP_from_C(step.conductivity.values[2000, 0], 11, pressure)
    dc_dt = gsw.C_from_SP(salinity, 11.5, pressure) - gsw.C_from_SP(
        salinity, 10.5, pressure
    )
    assert correction[2000] == pytest.approx(0.03 * dc_dt, rel=0.01)
    seven_seconds = round(7 * step.access.sample_rate)
    decay = correction[2000 + seven_seconds] / correction[2000]
    assert decay == pytest.approx(np.exp(-1), abs=0.01)
    with pytest.raises(ValueError):
        CellTM()(ds=pre_ds, arguments={"alpha": 0.03, "beta": 7.0})
    # instruments without known parameters (here a Sea & Sun CTD) are only
    # corrected with alpha and tau given
    tob = parse(base_path / "other" / "IB051044.TOB")
    skipped = CellTM()(ds=tob)
    np.testing.assert_array_equal(skipped.conductivity, tob.conductivity)
    assert "celltm" not in skipped.attrs["provenance_metadata"]
    corrected = CellTM()(ds=tob, arguments={"alpha": 0.03, "tau": 7.0})
    assert_different_np_array(tob.conductivity, corrected.conductivity)


def test_loop_removal(create_files):
    for file in cnv_path.glob("*.cnv"):
        ds = parse(file)
        if "descent_rate" not in ds:
            continue
        ds = LoopRemoval()(ds=ds)
        if create_files:
            ds.export.to_cnv(f"loopremoval_{ds.attrs['path_to_source_file']}")
        flags = ds.flag.values.astype(bool)
        assert flags.any(), file.name
        # a cast that is only a station hold is flagged completely
        if not flags.all():
            assert BinAvg()(ds=ds).access.binned
    # the upcast with bottle stops is edited, not flagged completely
    ds = LoopRemoval()(ds=parse(hex_path / "M206_011_2_010.hex"))
    bottom = get_downcast_end(ds.pressure.values, 1 / ds.access.sample_rate)
    upcast_flags = ds.flag.values[bottom + 1 :].astype(bool)
    assert upcast_flags.any() and not upcast_flags.all()
    assert BinAvg()(ds, {"cast_type": "up"}).access.binned


def test_loop_flags():
    dt = 1 / 24
    time = np.arange(0, 100, dt)
    # 1 m/s with a winch stop at 30 to 40 s and a heave loop at 60 to 64 s
    pressure = np.interp(time, [0, 30, 40, 100], [0, 30, 30, 90])
    pressure -= np.where(
        (time > 60) & (time < 64), 3 * np.sin(np.pi * (time - 60) / 4), 0
    )
    pressure += np.random.default_rng(0).normal(0, 0.03, time.size)
    flags = LoopRemoval.loop_flags(
        pressure=pressure,
        descent_rate=descent_rate(pressure, 54, dt),
        sample_interval=dt,
    )
    assert not flags[(time > 5) & (time < 28)].any()
    assert flags[(time > 31) & (time < 41)].all()
    assert not flags[(time > 45) & (time < 58)].any()
    # back at the previous maximum after about 2.7 s, plus 2 s of wake
    assert flags[(time > 60.5) & (time < 64)].all()
    assert not flags[(time > 66) & (time < 99)].any()


def test_loop_removal_old_arguments(ds):
    with pytest.raises(ValueError):
        LoopRemoval()(ds=ds, arguments={"use_jens": True})


def test_bottle_output_parsing(tmp_path, create_files):
    file_name = "EMB295_14-1.cnv"
    ds = parse(cnv_path / file_name)
    if create_files:
        output_path = btl_path
    else:
        output_path = tmp_path
    ds.export.to_btl(output_path, (btl_path / file_name).with_suffix(".bl"))
    btl = BottleFile((output_path / file_name).with_suffix(".btl"))
    assert btl.start_time
    assert btl.start_position
    assert btl.df.shape[0] == 4 * 7


def test_cast_borders_module():
    for file in cnv_path.glob("*.cnv"):
        ds = parse(file)
        if "descent_rate" not in ds:
            continue
        uncut = CastBorders()(ds=ds, arguments={"cast_type": "none"})
        assert uncut.sizes["scan"] == ds.sizes["scan"], file.name
        borders = uncut.meta.provenance["castborders"]
        assert borders["cut"] == "none", file.name
        down_start = int(borders["down_start"])
        down_end = int(borders["down_end"])
        assert down_start < down_end <= int(borders["up_end"]), file.name

    # the downcast ends where the CTD stops at the bottom, so the deepest
    # bin stays (the edge of the 1 dbar band alone would lose it)
    ds = parse(test_cnv)
    downcast = CastBorders()(ds=ds, arguments={"cast_type": "down"})
    deepest_bin = BinAvg()(downcast).pressure.max().item()
    assert deepest_bin == BinAvg()(ds).pressure.max().item()

    # a second run applies the recorded borders and ignores detection
    # parameters (stop_speed=1e9 would move the end of the downcast)
    uncut = CastBorders()(ds, {"cast_type": "none"})
    again = CastBorders()(uncut, {"cast_type": "down", "stop_speed": 1e9})
    assert np.array_equal(again.scan, downcast.scan)
    # scans that were cut away are gone
    again = CastBorders()(downcast, {"cast_type": "up"})
    assert again.sizes == downcast.sizes

    # the TOB leaves the water: the upcast ends at the surface (in air
    # 0.7 dbar), not at the edge of the band
    tob = parse(base_path / "other" / "IB051044.TOB")
    upcast = CastBorders()(ds=tob, arguments={"cast_type": "up"})
    assert upcast.pressure.values[-1] < 1
    # the recorded borders also apply to data that was cut already
    full = CastBorders()(tob, {"cast_type": "full"})
    again = CastBorders()(full, {"cast_type": "up"})
    assert np.array_equal(again.scan, upcast.scan)

    # a cast with bottle stops on the upcast and a stop at the end
    ds = parse(hex_path / "M206_011_2_010.hex")
    up = CastBorders()(ds=ds, arguments={"cast_type": "up"})
    borders = up.meta.provenance["castborders"]
    start, end = int(borders["up_start"]), int(borders["up_end"])
    # stopped (heave of about 1 dbar) for 30 s before the start and after
    # the end, rising by more than 4 dbar after the start and before the end
    pressure = ds.pressure.values
    window = 30 * 24
    assert np.ptp(pressure[start - window : start]) < 2
    assert pressure[start] - pressure[start + window] > 4
    assert pressure[end - window] - pressure[end] > 4
    assert np.ptp(pressure[end : end + window]) < 2


def test_bottles_after_cast_border_crop():
    file_name = "EMB295_14-1.cnv"
    bl_file = (btl_path / file_name).with_suffix(".bl")

    ds = parse(cnv_path / file_name)

    ds.add.bottles(bl_file=BottleLogFile(bl_file))

    cropped = CastBorders()(
        ds=ds.drop_vars("bottle_info"), arguments={"cast_type": "down"}
    )

    cropped.add.bottles(bl_file=BottleLogFile(bl_file))

    for bottle in np.unique(
        cropped.bottle_info.values[cropped.bottle_info.values != 0]
    ):
        original_scans = ds.scan.values[ds.bottle_info.values == bottle]

        cropped_scans = cropped.scan.values[
            cropped.bottle_info.values == bottle
        ]

        assert np.array_equal(
            cropped_scans,
            original_scans[
                np.isin(
                    original_scans,
                    cropped.scan.values,
                )
            ],
        )
