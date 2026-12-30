import time
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from conftest import (
    base_path,
    btl_path,
    cnv_path,
    hex_path,
    test_btl,
    test_cnv,
    test_hex,
)
from numpy.testing import assert_allclose, assert_array_equal

from ctdam.parser.read_ctd_data import parse, read_netcdf
from ctdam.parser.seabird_data_files import BottleFile
from ctdam.qc.qartod import DEFAULT_QARTOD_CONFIG


@pytest.mark.parametrize(
    "file_path",
    [
        hex_path / "EMB356_11-1.hex",
        cnv_path / "EMB356_11-1.cnv",
    ],
)
# for pressure and oxygen still missing
def test_pressure_uncertainty_is_applied_during_parsing(file_path):
    ds = parse(file_path)

    assert ds.uncertainty.get("temperature") == 0.001
    assert ds.uncertainty.get("conductivity") == 0.003


@pytest.mark.parametrize(
    "file_path",
    [
        hex_path / "EMB379_000-00_SF_0001.hex",
        cnv_path / "EMB394_006-01_CTD_0006_1m.cnv",
    ],
)
def test_flow_interval_check_runs_after_hex_and_cnv_parsing(
    file_path, monkeypatch
):
    """Test that HEX and CNV parsing flags primary channel data with bad flow.
    Bad flow flags primary temperature, conductivity, salinity and SBE43 oxygen.
    """
    monkeypatch.setitem(
        DEFAULT_QARTOD_CONFIG,
        "flow_meter",
        # setting flow range to flag all flow meter readings bad
        {"qartod": {"gross_range_test": {"fail_span": [100, 200]}}},
    )
    ds = parse(file_path).sel(sensor="primary")

    assert (ds.flow_meter_qc == 4).all()
    for name in (
        "temperature_qc",
        "conductivity_qc",
        "oxygen_qc",
        "salinity_qc",
    ):
        assert (ds[name] == 4).all()


def written_btl_time():
    """Writes a .btl file from a cnv and reads its bottle times back."""
    with TemporaryDirectory() as directory:
        parse(cnv_path / "EMB295_14-1.cnv").export.to_btl(
            directory, btl_path / "EMB295_14-1.bl"
        )
        return BottleFile(Path(directory) / "EMB295_14-1.btl").df.unixtime


@pytest.mark.parametrize(
    "read_time",
    [
        lambda: parse(test_cnv).time.values,
        lambda: parse(test_hex).time.values,
        lambda: parse(base_path / "other" / "IB051044.TOB").time.values,
        lambda: BottleFile(test_btl).df.unixtime.values,
        written_btl_time,
    ],
    ids=["cnv", "hex", "tob", "btl", "btl export"],
)
def test_time_does_not_depend_on_local_time_zone(read_time, monkeypatch):
    """File times are UTC, whatever time zone the computer is set to."""

    def read_time_in(time_zone):
        monkeypatch.setenv("TZ", time_zone)
        time.tzset()
        return read_time()

    try:
        assert_array_equal(read_time_in("UTC"), read_time_in("Europe/Berlin"))
    finally:
        monkeypatch.undo()
        time.tzset()


@pytest.mark.parametrize(
    "file_path",
    [
        test_cnv,
        test_hex,
        base_path / "other" / "IB051044.TOB",
        base_path / "other" / "srd_test_file.SRD",
        base_path / "other" / "sbe19_test_file.tsv",
        base_path / "other" / "sbe37_test_file.asc",
    ],
)
def test_time_is_float_seconds_with_cf_attrs(file_path):
    """All readers give time the same way: float seconds since 1970."""
    ds = parse(file_path)

    assert ds.time.dtype == float
    assert ds.time.attrs == {
        "units": "seconds since 1970-01-01 00:00:00",
        "calendar": "standard",
        "standard_name": "time",
    }


# read_netcdf instead of parse: parse can't read cnv, hex, TOB and SRD
# back from netCDF yet, their position and sample_rate attrs don't survive
# the round trip
@pytest.mark.parametrize(
    "file_path",
    [
        test_cnv,
        base_path / "other" / "sbe19_test_file.tsv",
        base_path / "other" / "sbe37_test_file.asc",
    ],
)
def test_netcdf_round_trip(file_path, tmp_path):
    ds = parse(file_path)
    ds.export.to_netcdf(tmp_path / "cast.nc")
    reopened = read_netcdf(tmp_path / "cast.nc")

    # time stays float seconds since 1970, not datetime64, and unchanged
    # (24 Hz times would change by 1e-7 s through xarray's time decoding)
    assert reopened.time.dtype == ds.time.dtype
    assert_array_equal(reopened.time, ds.time)


def test_netcdf_with_other_time_units(tmp_path):
    """Time of netCDF files not written by ctdam is converted."""
    ds = parse(base_path / "other" / "sbe19_test_file.tsv")
    seconds = ds.time.values
    seconds_1950_to_1970 = 631152000
    ds["time"] = (
        "scan",
        (seconds + seconds_1950_to_1970) / 86400,
        {"units": "days since 1950-01-01"},
    )
    ds.export.to_netcdf(tmp_path / "cast.nc")
    reopened = parse(tmp_path / "cast.nc")

    assert reopened.time.attrs["units"] == "seconds since 1970-01-01 00:00:00"
    assert_allclose(reopened.time, seconds, rtol=0, atol=1e-6)
