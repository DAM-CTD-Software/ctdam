import json

import numpy as np
import pytest
import xarray as xr

from ctdam.qc.flow_meter import apply_flow_meter_interval_check
from ctdam.qc.qartod import (
    DEFAULT_QARTOD_CONFIG,
    attach_qartod_results,
    merge_flags,
    qartod_to_seadatanet,
    run_qartod_qc,
)
from ctdam.qc.station import check_station, position_flag, start_time_flag

NAN = float("nan")


def _dataset(time=None, **variables):
    data_vars = {}
    for name, values in variables.items():
        values = np.asarray(values, dtype=float)
        dims = ("scan", "sensor") if values.ndim == 2 else ("scan",)
        data_vars[name] = xr.DataArray(values, dims=dims)
    coords = {}
    if time is not None:
        coords["time"] = ("scan", np.asarray(time, dtype=float))
    ds = xr.Dataset(data_vars, coords=coords)
    if any("sensor" in ds[v].dims for v in ds.data_vars):
        ds = ds.assign_coords(sensor=["primary", "secondary"])
    return ds


def test_flag_mapping_and_merging():
    assert qartod_to_seadatanet([1, 2, 3, 4, 9]).tolist() == [2, 0, 3, 4, 9]
    assert qartod_to_seadatanet([1], good_flag=1).tolist() == [1]

    # worst flag wins, special flags (5 to 8) are kept, missing always wins
    current = np.array([0, 4, 2, 5, 9, 1], dtype="i1")
    new = np.array([2, 2, 3, 4, 2, 9], dtype="i1")
    assert merge_flags(current, new).tolist() == [2, 4, 3, 5, 9, 9]


def test_qartod_tests():
    # gross range per sensor, in the ioos_qc config layout
    ds = _dataset(
        temperature=[[10.0, 10.0], [36.0, 10.0], [45.0, -3.0], [NAN, 10.0]]
    )
    gross_range = {"fail_span": [-2.5, 40], "suspect_span": [-2, 35]}
    run_qartod_qc(
        ds, {"temperature": {"qartod": {"gross_range_test": gross_range}}}
    )
    assert ds.temperature.attrs["ancillary_variables"] == "temperature_qc"
    assert ds.temperature_qc.values.tolist() == [
        [2, 2],
        [3, 2],
        [4, 4],
        [9, 2],
    ]

    # spike flags are merged into existing flags, the profile ends cannot
    # be evaluated
    ds = _dataset(temperature=[10.0, 10.0, 10.8, 10.0, 10.0])
    ds.temperature.attrs["ancillary_variables"] = "temperature_qc"
    ds["temperature_qc"] = ("scan", np.array([4, 0, 0, 0, 0], dtype="i1"))
    spike = {"suspect_threshold": 0.5, "fail_threshold": 2}
    run_qartod_qc(ds, {"temperature": {"spike_test": spike}})
    assert ds.temperature_qc.values.tolist() == [4, 2, 3, 2, 0]

    # sensor agreement flags both sensors, and needs two of them
    agreement = {
        "temperature": {
            "sensor_agreement_test": {
                "suspect_threshold": 0.01,
                "fail_threshold": 0.05,
            }
        }
    }
    ds = _dataset(
        temperature=[
            [10.0, 10.0],
            [10.0, 10.005],
            [10.0, 10.02],
            [10.0, 10.1],
            [10.0, NAN],
        ]
    )
    run_qartod_qc(ds, agreement)
    assert ds.temperature_qc.values.tolist() == [
        [2, 2],
        [2, 2],
        [3, 3],
        [4, 4],
        [0, 0],
    ]
    ds = _dataset(temperature=[10.0, 10.0, 12.0])
    run_qartod_qc(ds, agreement)
    assert "temperature_qc" not in ds

    # density inversion runs on sigma_theta and is merged into T and S
    ds = _dataset(
        pressure=[1, 2, 3, 4, 5, 6],
        temperature=[10, 10, 10, 14, 14, 14],
        salinity=[10, 10, 10, 10, 10, 10],
        conductivity=[3, 3, 3, 3, 3, 3],
        sigma_theta=[7.6, 7.6, 7.6, 7.0, 7.0, 7.0],
    )
    inversion = {"suspect_threshold": -0.03}
    run_qartod_qc(ds, {"sigma_theta": {"density_inversion_test": inversion}})
    expected = [2, 2, 3, 3, 2, 2]
    assert ds.sigma_theta_qc.values.tolist() == expected
    assert ds.temperature_qc.values.tolist() == expected
    assert ds.salinity_qc.values.tolist() == expected
    source = ds.temperature_qc.attrs["qartod_density_inversion_test_source"]
    assert source == "sigma_theta"
    # recorded on sigma_theta only, so recomputing does not run it on T/S
    assert "qartod_tests" not in ds.temperature_qc.attrs
    assert "conductivity_qc" not in ds
    assert "pressure_qc" not in ds

    # coordinates, like pressure after binning, are not flagged
    ds = xr.Dataset(
        {"temperature": ("pressure", [10.0, 10.0, 10.0])},
        coords={"pressure": [1.0, 2.0, 3.0]},
    )
    run_qartod_qc(ds, tests=["gross_range_test"])
    assert "pressure_qc" not in ds
    assert ds.temperature_qc.values.tolist() == [2, 2, 2]

    with pytest.raises(ValueError):
        run_qartod_qc(ds, {"temperature": {"location_test": {}}})


def test_time_based_tests_with_sub_second_sampling():
    # 24 Hz, rising by 0.1 per scan = 2.4 units per second
    n = 48
    for threshold, expected_flag in [(2.0, 3), (3.0, 2)]:
        ds = _dataset(time=np.arange(n) / 24, temperature=np.arange(n) * 0.1)
        rate = {"rate_of_change_test": {"threshold": threshold}}
        run_qartod_qc(ds, {"temperature": rate})
        flags = ds.temperature_qc.values
        assert flags[0] == 2
        assert (flags[1:] == expected_flag).all()

    flat_line = {
        "temperature": {
            "flat_line_test": {
                "suspect_threshold": 2,
                "fail_threshold": 4,
                "tolerance": 1e-6,
            }
        }
    }
    n = 24 * 6
    time = np.arange(n) / 24
    ds = _dataset(time=time, temperature=np.full(n, 5.0))
    run_qartod_qc(ds, flat_line)
    flags = ds.temperature_qc.values
    assert (flags[time < 1.9] == 2).all()
    assert (flags[(time > 2.1) & (time < 3.9)] == 3).all()
    assert (flags[time > 4.1] == 4).all()

    # skipped without a time coordinate
    ds = _dataset(temperature=np.full(10, 5.0))
    run_qartod_qc(ds, flat_line)
    assert "temperature_qc" not in ds


def test_qartod_results_are_recorded_and_recomputed(tmp_path):
    two_tests = {
        "temperature": {
            "gross_range_test": {"fail_span": [-2.5, 40]},
            "spike_test": {"suspect_threshold": 0.5},
        }
    }
    ds = _dataset(temperature=[10.0, 10.0, 10.8, 10.0, 50.0])

    # applied tests and their config accumulate on the flag variable
    run_qartod_qc(ds, two_tests, tests=["gross_range_test"])
    spike = {"spike_test": {"suspect_threshold": 1}}
    run_qartod_qc(ds, {"temperature": spike})
    attrs = ds.temperature_qc.attrs
    assert attrs["qartod_tests"] == "gross_range_test, spike_test"
    assert json.loads(attrs["qartod_spike_test"]) == {"suspect_threshold": 1}
    run_qartod_qc(ds, two_tests)
    assert ds.temperature_qc.values.tolist() == [2, 2, 3, 3, 4]
    # no per-test variables in the working dataset
    assert not [v for v in ds.data_vars if "_qartod_" in v]

    # recomputed in the ioos_qc layout, attaching twice lists them once
    out = attach_qartod_results(attach_qartod_results(ds))
    gross_range = out.temperature_qartod_gross_range
    assert gross_range.values.tolist() == [1, 1, 1, 1, 4]
    assert gross_range.attrs["standard_name"] == (
        "gross_range_test_quality_flag"
    )
    assert gross_range.attrs["ioos_qc_target"] == "temperature"
    assert json.loads(gross_range.attrs["ioos_qc_config"]) == {
        "fail_span": [-2.5, 40]
    }
    assert out.temperature_qartod_aggregate.values.tolist() == [1, 1, 3, 3, 4]
    assert out.temperature.attrs["ancillary_variables"] == (
        "temperature_qc temperature_qartod_gross_range "
        "temperature_qartod_spike temperature_qartod_aggregate"
    )
    # the original dataset is untouched
    assert ds.temperature.attrs["ancillary_variables"] == "temperature_qc"
    # QC still finds the flag variable among the ancillary variables
    run_qartod_qc(out, two_tests)
    assert out.temperature_qc.values.tolist() == [2, 2, 3, 3, 4]

    # netCDF export, only with details on request
    ds.export.to_netcdf(tmp_path / "plain.nc")
    ds.export.to_netcdf(tmp_path / "details.nc", qartod_details=True)
    with xr.open_dataset(tmp_path / "plain.nc") as plain:
        assert "temperature_qartod_spike" not in plain
    with xr.open_dataset(tmp_path / "details.nc") as details:
        spike = details.temperature_qartod_spike
        assert spike.values.tolist() == [2, 1, 3, 3, 2]

    # accessors: flags of a parameter or a test, data by flag value
    assert ds.qc.flags("temperature").name == "temperature_qc"
    spike = ds.qc.flags("temperature", "spike")
    assert spike.values.tolist() == [2, 1, 3, 3, 2]
    assert spike.identical(ds.qc.flags("temperature", "spike_test"))
    assert "temperature_qartod_spike" not in ds
    with pytest.raises(KeyError):
        ds.qc.flags("temperature", "flat_line")
    bad = ds.qc.masked("temperature", 4)
    assert np.isnan(bad.values[:4]).all() and bad.values[4] == 50.0
    assert ds.qc.masked("temperature", 4, drop=True).values.tolist() == [50.0]
    suspect = ds.qc.masked("temperature", 3, test="spike", drop=True)
    assert suspect.values.tolist() == [10.8, 10.0]

    # with sensors, only scans without any match are dropped
    ds = _dataset(
        temperature=[[10.0, 10.0], [36.0, 10.0], [45.0, -3.0], [NAN, 10.0]]
    ).assign_coords(scan=[0, 1, 2, 3])
    run_qartod_qc(ds, tests=["gross_range_test"])
    ds.temperature_qc[1, 0] = 4
    bad = ds.qc.masked("temperature", 4, drop=True)
    assert bad.dims == ("scan", "sensor")
    assert bad.scan.values.tolist() == [1, 2]
    assert bad.values[1].tolist() == [45.0, -3.0]
    assert np.isnan(bad.values[0, 1])


def test_qartod_accessor(caplog):
    ds = _dataset(
        time=np.arange(5),
        pressure=[1, 2, 3, 4, 5],
        temperature=[[10.0, 10.0], [10.0, 10.0], [60.0, 10.0]]
        + [[10.0, 10.0]] * 2,
        salinity=[[7.0, 7.0]] * 5,
        sigma_theta=[7.6, 7.6, 7.0, 7.0, 7.0],
    )
    ds.qc.qartod(parameters=["temperature"])
    assert ds.temperature_qc.values[2, 0] == 4
    assert "salinity_qc" not in ds

    # comparing tests warn on unbinned data
    assert "sensor_agreement_test on unbinned data" in caplog.text
    caplog.clear()
    ds.qc.qartod(tests=["gross_range_test"])
    assert "unbinned data" not in caplog.text
    ds.attrs["sample_rate"] = "1 db"
    ds.ctd.qc.qartod()
    assert "unbinned data" not in caplog.text
    assert "salinity_qc" in ds
    assert "pressure_qc" in ds


def test_qartod_on_cnv_files(ds):
    # sigma_theta for the density inversion test is calculated if missing
    ds = ds.drop_vars(["sigma_theta", "sigma_theta_qc"], errors="ignore")
    ds.qc.qartod()
    for parameter in DEFAULT_QARTOD_CONFIG:
        if parameter in ds:
            flags = ds.qc.flags(parameter).values
            assert set(np.unique(flags)) <= set(range(10))
    if "sigma_theta" in ds:
        assert "sigma_theta_qc" in ds


def test_qc_on_parameter_creation_and_flow_meter():
    ds = xr.Dataset(coords={"time": ("scan", np.arange(20) / 5)})
    temperature = np.full(20, 10.0)
    temperature[3] = 60.0
    ds.add.parameter("temperature", temperature)
    # 60 fails the gross range test, its neighbours fail the spike test
    assert ds.temperature_qc.values[2:5].tolist() == [4, 4, 4]

    # flow meter range check: too low flow is bad, slightly high flow only
    # suspect. The interval check flags the other parameters while the pump
    # flow is bad
    flow = np.full(20, 1.78)
    flow[[0, 1, 10, 11, 12]] = 0.5
    flow[5] = 2.0
    ds.add.parameter("flow_meter", flow)
    assert ds.flow_meter_qc.values[[0, 2, 5]].tolist() == [4, 2, 3]
    ds.add.parameter("conductivity", np.full(20, 40.0))
    ds.add.parameter("oxygen", np.full(20, 200.0))
    ds.oxygen.attrs["sensor_model"] = ["SBE43"]

    apply_flow_meter_interval_check(ds, interval_seconds=1)
    expected = [4] * 5 + [2] * 5 + [4] * 5 + [2] * 5
    assert ds.conductivity_qc.values.tolist() == expected
    assert ds.oxygen_qc.values.tolist() == expected


def test_manual_flags():
    ds = _dataset(
        pressure=[1, 2, 3, 4],
        temperature=[[10, 10], [10, 10], [10, 10], [50, 10]],
    )
    config = {"temperature": {"gross_range_test": {"fail_span": [-2.5, 40]}}}
    run_qartod_qc(ds, config)

    # a mask without sensor dimension flags both sensors
    ds.qc.set_flag("temperature", 4, ds.pressure < 2, "surface soak")
    # the expert decides the high value is fine
    primary_bottom = (ds.pressure == 4) & (ds.sensor == "primary")
    ds.qc.set_flag("temperature", 1, primary_bottom, "checked")
    expected = [[4, 4], [2, 2], [2, 2], [1, 2]]
    assert ds.temperature_qc.values.tolist() == expected

    # manual flags survive rerunning the QC
    run_qartod_qc(ds, config)
    assert ds.temperature_qc.values.tolist() == expected
    entries = json.loads(ds.temperature_qc.attrs["manual_flags"])
    assert [e["comment"] for e in entries] == ["surface soak", "checked"]

    with pytest.raises(ValueError):
        ds.qc.set_flag("temperature", 12, ds.pressure < 2)

    # the flag variable is created if missing
    ds["salinity"] = ("scan", np.full(4, 7.0))
    ds.qc.set_flag("salinity", 3, np.array([False, True, False, False]))
    assert ds.salinity_qc.values.tolist() == [0, 3, 0, 0]


def test_station_check(caplog):
    bbox = (9, 53, 31, 66)
    positions = [
        ((54.1, 12.1), 2),
        ((0, 0), 9),
        ("", 9),
        (None, 9),
        ((95, 12), 4),
        ((54, 200), 4),
        ((40, 12), 3),
    ]
    for position, flag in positions:
        assert position_flag(position, bbox)[0] == flag, position

    period = ("2024-06-01", "2024-06-10")
    start_times = [
        ("2024-06-05 10:00:00", 2),
        (1717581600.0, 2),
        ("None", 9),
        ("garbage", 4),
        ("1900-01-01", 4),
        ("2999-01-01", 4),
        ("2024-05-01 10:00:00", 3),
    ]
    for start_time, flag in start_times:
        assert start_time_flag(start_time, period)[0] == flag, start_time

    ds = xr.Dataset(attrs={"start_time": "None", "position": (0, 0)})
    ds.qc.station()
    assert ds.attrs["start_time_qc"] == 9
    assert ds.attrs["position_qc"] == 9
    assert "NMEA" in ds.attrs["station_qc_comment"]
    assert "start time missing" in caplog.text

    ds = xr.Dataset(
        attrs={"start_time": "2024-06-05 10:00:00", "position": (54.1, 12.1)}
    )
    check_station(ds)
    assert ds.attrs["start_time_qc"] == 2
    assert ds.attrs["position_qc"] == 2
    assert "station_qc_comment" not in ds.attrs
