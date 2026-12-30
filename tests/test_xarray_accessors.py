import logging
from pathlib import Path

import numpy as np
import pytest
import xarray as xr
from conftest import assert_different_np_array, btl_path, cnv_path, hex_path
from xarray.testing import assert_identical

from ctdam.exceptions import BinnedDataError, MissingParameterError
from ctdam.parser.read_ctd_data import parse, read_cnv
from ctdam.parser.seabird_data_files import BottleLogFile, CnvFile
from ctdam.proc.workflow import Workflow

logger = logging.getLogger(__name__)


def test_cnv_to_xarray_method(tmp_path):
    path = tmp_path / "EMB356_11-1.cnv"
    path.write_bytes((cnv_path / path.name).read_bytes())

    cnv = CnvFile(path)
    expected = read_cnv(path)

    path.unlink()
    actual = cnv.xarray()

    assert_identical(actual, expected)


def test_cnv_export_keeps_source_file(tmp_path):
    # on a copy, so a broken check can't overwrite the test data
    source = tmp_path / "EMB356_11-1.cnv"
    source.write_bytes((cnv_path / source.name).read_bytes())
    ds = parse(source)

    with pytest.raises(ValueError):
        ds.export.to_cnv()
    with pytest.raises(ValueError):
        ds.export.to_cnv(tmp_path / "EMB356_11-1")
    assert source.read_bytes() == (cnv_path / source.name).read_bytes()

    # any other path is written
    ds.export.to_cnv(tmp_path / "other.cnv")
    assert (tmp_path / "other.cnv").exists()


def test_sensor_metadata_exists(ds):
    assert ds.meta.sensors


def test_cnv_export_adds_missing_flag(tmp_path):
    ds = read_cnv(cnv_path / "EMB356_11-1.cnv")
    output = tmp_path / "with_flag.cnv"

    ds.export.to_cnv(output)
    restored = read_cnv(output)

    assert "flag" in restored


def test_cnv_xarray_parsing(ds, create_files, tmp_path):
    for var in ds.data_vars:
        # descent_rate has no CF standard name
        assert {"standard_name", "long_name"} & set(ds[var].attrs)
        # Sea-Bird's bad flag is read as NaN
        assert not (ds[var] == -9.990e-29).any(), var
        if "qc" in var:
            assert "flag_values" in ds[var].attrs
        else:
            assert "units" in ds[var].attrs
    # next to the source files only with -F, other tests list that folder
    out_dir = cnv_path if create_files else tmp_path
    file_path = (
        out_dir / f"out_test_{Path(ds.attrs['path_to_source_file']).name}"
    )
    ds.export.to_cnv(file_path)
    restored = read_cnv(file_path)
    # missing values are written as Sea-Bird's bad flag and read back as NaN
    for var in ds.data_vars:
        if var in restored and not var.endswith("_qc"):
            np.testing.assert_array_equal(
                np.isnan(restored[var]), np.isnan(ds[var]), err_msg=var
            )


def test_temperature_uncertainty(ds):
    if "temperature" not in ds:
        pytest.skip("Dataset has no temperature parameter.")

    assert ds.uncertainty.get("temperature") == 0.001

    ds.uncertainty.set("temperature", 0.002)
    assert ds["temperature"].attrs["uncertainty"] == 0.002


def test_conductivity_uncertainty(ds):
    if "conductivity" not in ds:
        pytest.skip("Dataset has no conductivity parameter.")

    assert ds.uncertainty.get("conductivity") == 0.003


def test_pressure_uncertainty_manual_override():
    ds: xr.Dataset = parse(cnv_path / "EMB356_11-1.cnv")

    ds.uncertainty.set_pressure(3000)

    assert ds["pressure"].attrs["sensor_rating"] == "3000 psia"
    assert ds["pressure"].attrs["sensor_rating_source"] == "given"


@pytest.mark.parametrize(
    "file_path",
    [
        cnv_path / "EMB356_11-1.cnv",  # one CNV with SBE43
        hex_path / "EMB379_000-00_SF_0001.hex",  # SBE43 and PyroScience HEX
    ],
)
def test_oxygen_uncertainty_by_sensor_model(file_path):
    ds = parse(file_path)
    if "oxygen" not in ds:
        pytest.skip("Dataset has no oxygen parameter.")

    expected_ds = ds.copy()
    expected_ds.add.teos10_vars()

    if "absolute_salinity" not in expected_ds:
        pytest.skip("Dataset cannot calculate oxygen saturation.")

    expected = 0.02 * expected_ds.gsw.O2sol().max(skipna=True).item()

    flat_ds = ds.access.flattened_ds()
    for data in flat_ds[["oxygen", "oxygen2"]].data_vars.values():
        model = data.attrs.get("sensor_model", [])
        if model == "SBE43":
            assert data.attrs["uncertainty"] == pytest.approx(expected)
        elif model == "PyroScience":
            assert np.isnan(data.attrs["uncertainty"])


def test_workflow_processing(ds, create_files, tmp_path):
    proc_settings = {
        "modules": {
            "cast_borders": {},
            "airpressure": {},
            "loopremoval": {},
            "wildedit": {},
            "wfilter": {},
            "celltm": {},
            "bottlefile": {"bl_path": btl_path, "output_path": tmp_path},
            "binavg": {},
        }
    }
    try:
        wf = Workflow(
            ds,
            proc_settings,
        )
        ds = wf.output
    except (MissingParameterError, BinnedDataError):
        pytest.skip("Missing a mandatory parameter.")
    for module in list(proc_settings["modules"].keys()):
        if module == "airpressure":
            if not "Air_Pressure" in ds.meta.custom.keys():
                continue
        assert module.replace("_", "") in list(ds.meta.provenance.keys())
    if create_files:
        ds.export.to_cnv(
            cnv_path / f"binavg_{Path(ds.attrs['path_to_source_file']).name}"
        )


def test_accessor_processing(ds):
    parsed = ds.copy(deep=True)
    try:
        new_ds = ds.proc.module("loopremoval")
    except (MissingParameterError, BinnedDataError):
        pytest.skip("Missing pressure.")
    # processing returns a new dataset and never changes its input
    assert_identical(ds, parsed)
    ds = new_ds
    assert ds.proc.last == "loopremoval"
    assert ds.flag.sum() == int(
        ds.meta.provenance["loopremoval"]["bad_rows"].split()[0]
    )

    con = ds.conductivity.copy(deep=True)
    ds = ds.proc.workflow(["celltm"])
    assert ds.proc.last == "celltm"
    assert_different_np_array(con, ds.conductivity.data, ds)

    if "longitude" in ds.data_vars and "latitude" in ds.data_vars:
        ds["SA"] = ds.gsw.SA_from_SP()
        assert "SA" in ds.data_vars

    # repeated binning works, as ds and its accessor stay unbinned
    assert ds.proc.module("BinAvg").access.binned
    assert not ds.access.binned
    # runs binavg, not the modules of the earlier workflow call
    assert ds.proc.workflow(["binavg"]).access.binned
    with pytest.raises(ValueError):
        ds.proc.module("binavgg")


def test_wfilter(ds):
    try:
        t = ds.salinity.copy(deep=True)
    except AttributeError:
        pytest.skip(f"No salinity in {ds.attrs['path_to_source_file']}")
    new_ds = ds.proc.module("wfilter")
    assert_different_np_array(t, new_ds.salinity.data, new_ds)


def test_bottle_info_parsing():
    test_file = "EMB295_14-1.cnv"
    cnv = cnv_path / test_file
    bl = (btl_path / test_file).with_suffix(".bl")
    ds = read_cnv(cnv)
    ds.add.bottles(bl)
    btl_info = ds.access.btl_info
    assert btl_info.bottle_info.size == 7
    # integers, also without the IOW Cast line that converts them on the way
    assert BottleLogFile(bl).df["Bottle ID"].dtype == int


def test_sample_rate_accessor():
    ds = read_cnv(cnv_path / "EMB295_14-1.cnv")
    assert ds.access.sample_rate == 24

    binned_ds = read_cnv(cnv_path / "EMB394_006-01_CTD_0006_1m.cnv")
    assert binned_ds.access.sample_rate == 1
    assert binned_ds.access.bin_unit == "dbar"

    ds.attrs["sample_rate"] = "1 second"
    assert ds.access.sample_rate == 1
    assert ds.access.bin_unit == "second"
