from pathlib import Path

import numpy as np
import pytest
import xarray as xr
from conftest import base_path, cnv_path, hex_path
from numpy.testing import assert_allclose

from ctdam.conv.unit_conversion import oxygen_to_umolperkg
from ctdam.parser.read_ctd_data import (
    parse,
    read_cnv,
    read_hex,
    user_polynomial_mapping,
)
from ctdam.parser.xmlfiles import XMLCONFile


@pytest.fixture(params=hex_path.glob("*.hex"), scope="class")
def ds(request):
    return read_hex(request.param)


class TestHexConversion:
    def test_sensor_metadata_exists(self, ds):
        assert ds.meta.sensors

    def test_datcnv_comparison(self, ds):
        assert "conductivity" in ds.data_vars
        file_name = Path(ds.attrs["path_to_source_file"]).name
        try:
            comp_ds = read_cnv((cnv_path / file_name).with_suffix(".cnv"))
        except FileNotFoundError:
            pytest.skip(f"No comparison file for {file_name}")
        comparison_file_length = comp_ds.access.size
        # (rtol, atol), about the rounding of the cnv values. Pressure within
        # its noise: a wrong reference air pressure would shift it by about
        # 0.1 dbar
        tolerances = {
            "pressure": (0, 0.05),
            "temperature": (0, 1e-4),
            "conductivity": (0, 1e-6),
            "salinity": (0, 1e-4),
            "fluorescence": (0, 1e-4),
            "turbidity": (0, 1e-4),
            "par_biosphericallicorchelsea": (1e-4, 1e-3),
        }
        for parameter in [*tolerances, "oxygen"]:
            if parameter not in ds or parameter not in comp_ds:
                continue

            actual = ds[parameter].data[:comparison_file_length]
            comparison = comp_ds[parameter].data

            # HEX can contain two sensors while
            # the comparison CNV contains only one.
            # In that case compare the primary sensor.
            if actual.ndim == 2 and comparison.ndim == 1:
                actual = actual[:, 0]

            if parameter == "oxygen":
                # Differs scan by scan: ctdam takes dV/dt for the tau
                # correction from a centred window, datcnv from the preceding
                # 2 s (up to 85 µmol/kg at sharp changes). Calibration, units
                # and the hysteresis correction show in the median (without
                # hysteresis correction -0.24 µmol/kg in MSM138_10-1).
                median = np.median(actual - comparison, axis=0)
                assert np.all(np.abs(median) < 0.1), (
                    f"{file_name}: oxygen median difference {median}"
                )
                continue

            rtol, atol = tolerances[parameter]
            assert_allclose(
                actual,
                comparison,
                rtol=rtol,
                atol=atol,
                err_msg=f"{file_name}: mismatch for parameter {parameter}",
            )

    @pytest.mark.skip(reason="Not implemented")
    def test_cnv_export(self, ds, create_files):
        if not isinstance(ds, xr.Dataset):
            pytest.skip()
        file_path = (
            hex_path / f"out_test_{Path(ds.attrs['path_to_source_file']).name}"
        )
        ds.export.to_cnv(file_path)
        if not create_files:
            file_path.unlink()

    def test_downcast_only(self, ds):
        file_path = Path(ds.attrs["path_to_source_file"])

        downcast = parse(
            file_path,
            downcast_only=True,
        )

        assert downcast.sizes["scan"] < ds.sizes["scan"]
        assert "castborders" in downcast.meta.provenance


@pytest.mark.parametrize(
    ("sensor_name", "serial_number", "expected"),
    [
        ("Flow Meter [l/min]", "18237", "flow_meter"),
        (None, "Pyro1", "oxygen"),
        ("TestingWeirdInput", "randomlol", None),
    ],
)
def test_user_polynomial_mapping(sensor_name, serial_number, expected):
    metadata = {
        "@SensorID": "61",
        "SensorName": sensor_name,
        "SerialNumber": serial_number,
    }

    actual = user_polynomial_mapping(metadata)

    assert actual == expected


def test_sbe19_parsing():
    ds = parse(base_path / "other" / "sbe19_test_file.tsv")
    assert len(ds.salinity) > 10000


def test_sbe37_parsing():
    ds = parse(base_path / "other" / "sbe37_test_file.asc")
    assert "temperature" in ds
    assert "conductivity" in ds
    assert "pressure" in ds
    assert len(ds.pressure) > 100


def test_tob_parsing():
    path = base_path / "other" / "IB051044.TOB"
    ds = parse(path)
    # time is a coordinate along scan, not a dimension of its own
    assert ds["time"].dims == ("scan",)
    assert ds.proc.module("binavg").access.binned
    # oxygen comes in ml/l (DO_ml, 8th column of the lines starting with the
    # scan number) and is converted to umol/kg: 44.66 umol per ml, and a
    # litre of water weighs 0.999 to 1.03 kg
    lines = path.read_text(errors="ignore").splitlines()
    data_lines = [line for line in lines if line[:11].strip().isdigit()]
    oxygen_mlperl = np.array([float(line.split()[7]) for line in data_lines])
    ratio = ds.oxygen.values / oxygen_mlperl
    assert ((ratio > 44.66 / 1.03) & (ratio < 44.66 / 0.999)).all()
    # brackish water weighs more than fresh water
    assert (ratio[ds.salinity.values > 10] < 44.66 / 1.005).all()
    # files without a position convert too, the position hardly matters
    without_position = oxygen_to_umolperkg(
        oxygen_mlperl,
        "ml/l",
        practical_salinity=ds.salinity.values,
        temperature=ds.temperature.values,
        pressure=ds.pressure.values,
        position=(None, None),
    )
    np.testing.assert_allclose(without_position, ds.oxygen, atol=0.1)


def test_srd_parsing():
    ds = parse(base_path / "other" / "srd_test_file.SRD")

    assert ds.sizes["scan"] > 0

    for var in (
        "pressure",
        "temperature",
        "conductivity",
        "salinity",
        "oxygen",
    ):
        assert var in ds
        assert ds[var].dims == ("scan",)
        assert np.isfinite(ds[var].values).all()
    # oxygen in umol/kg like every other file type: the oxygenated water
    # near the surface holds more than 200 umol/kg, in ml/l it would be < 10
    assert ds.oxygen.attrs["units"] == "umol/kg"
    assert 200 < ds.oxygen.values.max() < 500

    assert ds["time"].dims == ("scan",)
    assert np.isfinite(ds["time"].values).all()
    assert np.all(np.diff(ds["time"].values) >= 0)

    assert np.isfinite(ds.attrs["start_time"])
    assert np.isfinite(ds.attrs["position"]).all()


def test_user_polynomial_outputs():
    """Read flow and Pyro from a real HEX file with their names and units."""
    ds = read_hex(hex_path / "EMB379_000-00_SF_0001.hex")

    assert ds.sizes["scan"] > 0

    assert "flow_meter" in ds
    assert ds.flow_meter.attrs["units"] == "l/min"

    ds_flat = ds.access.flattened_ds()

    assert "oxygen2" in ds_flat and ds_flat
    assert ds_flat.oxygen2.attrs["units"] == "umol/kg"


def test_xmlcon_keeps_pyro_and_flow_calibration_on_separate_channels():
    repo_root = Path(__file__).resolve().parents[1]
    xml_path = repo_root / "sbs_data/hex/EMB379_000-00_SF_0001.XMLCON"
    coefficients = XMLCONFile(xml_path).coefficients

    pyro = coefficients["UserPolynomialSensor1"]
    flow = coefficients["UserPolynomialSensor2"]
    assert pyro["cal"]["SerialNumber"] == "Pyro1"
    assert flow["cal"]["SerialNumber"] == "18237"
    assert pyro["channel"] == 8
    assert flow["channel"] == 12


@pytest.mark.parametrize(
    ("filename", "expected_sensors"),
    [
        ("EMB379_000-00_SF_0001.hex", 1),
        ("EMB356_11-1.hex", 1),
    ],
)
def test_hex_only_converts_sbe43_oxygen(filename, expected_sensors):
    ds = read_hex(hex_path / filename)
    ds_flat = ds.access.flattened_ds()
    assert "oxygen" in ds_flat
    assert ds_flat.oxygen.attrs["sensor_model"] == "SBE43"
    assert ds_flat.oxygen.sizes.get("sensor", 1) == expected_sensors
