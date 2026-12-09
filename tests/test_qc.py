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


def test_flag_mapping():
    assert qartod_to_seadatanet([1, 2, 3, 4, 9]).tolist() == [2, 0, 3, 4, 9]
    assert qartod_to_seadatanet([1], good_flag=1).tolist() == [1]


def test_merge_flags_keeps_worst_and_special_flags():
    current = np.array([0, 4, 2, 5, 9, 1], dtype="i1")
    new = np.array([2, 2, 3, 4, 2, 9], dtype="i1")
    assert merge_flags(current, new).tolist() == [2, 4, 3, 5, 9, 9]


def test_gross_range_per_sensor_creates_flag_variable():
    ds = _dataset(
        temperature=[[10.0, 10.0], [36.0, 10.0], [45.0, -3.0], [NAN, 10.0]]
    )
    config = {
        "temperature": {
            "qartod": {
                "gross_range_test": {
                    "fail_span": [-2.5, 40],
                    "suspect_span": [-2, 35],
                }
            }
        }
    }
    run_qartod_qc(ds, config)

    assert ds.temperature.attrs["ancillary_variables"] == "temperature_qc"
    assert ds.temperature_qc.dims == ("scan", "sensor")
    assert ds.temperature_qc.values.tolist() == [
        [2, 2],
        [3, 2],
        [4, 4],
        [9, 2],
    ]
    assert ds.temperature_qc.attrs["qartod_tests"] == "gross_range_test"


def test_spike_merges_into_existing_flags():
    ds = _dataset(temperature=[10.0, 10.0, 10.8, 10.0, 10.0])
    ds.temperature.attrs["ancillary_variables"] = "temperature_qc"
    ds["temperature_qc"] = ("scan", np.array([4, 0, 0, 0, 0], dtype="i1"))

    run_qartod_qc(
        ds,
        {
            "temperature": {
                "spike_test": {"suspect_threshold": 0.5, "fail_threshold": 2}
            }
        },
    )

    # first and last value can not be evaluated by the spike test
    assert ds.temperature_qc.values.tolist() == [4, 2, 3, 2, 0]


@pytest.mark.parametrize("threshold, expected_flag", [(2.0, 3), (3.0, 2)])
def test_rate_of_change_with_sub_second_sampling(threshold, expected_flag):
    # 24 Hz, rising by 0.1 per scan = 2.4 units per second
    n = 48
    ds = _dataset(time=np.arange(n) / 24, temperature=np.arange(n) * 0.1)

    run_qartod_qc(
        ds, {"temperature": {"rate_of_change_test": {"threshold": threshold}}}
    )

    flags = ds.temperature_qc.values
    assert flags[0] == 2
    assert (flags[1:] == expected_flag).all()


def test_flat_line_with_sub_second_sampling():
    n = 24 * 6
    time = np.arange(n) / 24
    ds = _dataset(time=time, temperature=np.full(n, 5.0))

    run_qartod_qc(
        ds,
        {
            "temperature": {
                "flat_line_test": {
                    "suspect_threshold": 2,
                    "fail_threshold": 4,
                    "tolerance": 1e-6,
                }
            }
        },
    )

    flags = ds.temperature_qc.values
    assert (flags[time < 1.9] == 2).all()
    assert (flags[(time > 2.1) & (time < 3.9)] == 3).all()
    assert (flags[time > 4.1] == 4).all()


def test_time_based_tests_skipped_without_time():
    ds = _dataset(temperature=np.full(10, 5.0))
    run_qartod_qc(
        ds,
        {
            "temperature": {
                "flat_line_test": {
                    "suspect_threshold": 2,
                    "fail_threshold": 4,
                    "tolerance": 1e-6,
                }
            }
        },
    )
    assert "temperature_qc" not in ds


def test_density_inversion_on_sigma_theta():
    ds = _dataset(
        pressure=[1, 2, 3, 4, 5, 6],
        temperature=[10, 10, 10, 14, 14, 14],
        salinity=[10, 10, 10, 10, 10, 10],
        conductivity=[3, 3, 3, 3, 3, 3],
        sigma_theta=[7.6, 7.6, 7.6, 7.0, 7.0, 7.0],
    )
    config = {
        "sigma_theta": {"density_inversion_test": {"suspect_threshold": -0.03}}
    }
    run_qartod_qc(ds, config)

    expected = [2, 2, 3, 3, 2, 2]
    assert ds.sigma_theta_qc.values.tolist() == expected
    assert ds.temperature_qc.values.tolist() == expected
    assert ds.salinity_qc.values.tolist() == expected
    assert ds.temperature_qc.attrs["qartod_density_inversion_test_source"] == (
        "sigma_theta"
    )
    # recorded on sigma_theta only, so recomputing does not run it on T/S
    assert "qartod_tests" not in ds.temperature_qc.attrs
    assert "conductivity_qc" not in ds
    assert "pressure_qc" not in ds


def test_qartod_accessor_computes_sigma_theta(ds):
    if not {"temperature", "salinity", "pressure"} <= set(ds.data_vars):
        pytest.skip("Dataset cannot calculate sigma_theta.")
    ds = ds.drop_vars(["sigma_theta", "sigma_theta_qc"], errors="ignore")
    ds.qc.qartod(parameters=["sigma_theta"])
    if "sigma_theta" not in ds:
        pytest.skip("Dataset has no position for TEOS-10 variables.")

    assert "sigma_theta_qc" in ds
    assert ds.temperature_qc.attrs["qartod_density_inversion_test_source"] == (
        "sigma_theta"
    )


def test_density_inversion_warns_on_unbinned_data(caplog):
    ds = _dataset(
        pressure=[1, 2, 3, 4],
        temperature=[10, 10, 14, 14],
        salinity=[10, 10, 10, 10],
        sigma_theta=[7.6, 7.6, 7.0, 7.0],
    )
    ds.qc.qartod(parameters=["sigma_theta"])
    assert "unbinned data" in caplog.text

    caplog.clear()
    ds.attrs["sample_rate"] = "1 db"
    ds.qc.qartod(parameters=["sigma_theta"])
    assert "unbinned data" not in caplog.text

    # no warning if the density inversion test is not run
    del ds.attrs["sample_rate"]
    caplog.clear()
    ds.qc.qartod(tests=["gross_range_test"])
    assert "unbinned data" not in caplog.text


AGREEMENT = {
    "temperature": {
        "sensor_agreement_test": {
            "suspect_threshold": 0.01,
            "fail_threshold": 0.05,
        }
    }
}


def test_sensor_agreement_flags_both_sensors():
    ds = _dataset(
        temperature=[
            [10.0, 10.0],
            [10.0, 10.005],
            [10.0, 10.02],
            [10.0, 10.1],
            [10.0, NAN],
        ]
    )
    run_qartod_qc(ds, AGREEMENT)

    assert ds.temperature_qc.values.tolist() == [
        [2, 2],
        [2, 2],
        [3, 3],
        [4, 4],
        [0, 0],
    ]
    agreement = ds.qc.flags("temperature", "sensor_agreement")
    assert agreement.attrs["ioos_qc_module"] == "ctdam"
    assert agreement.attrs["standard_name"] == "quality_flag"
    assert agreement.values[:, 0].tolist() == [1, 1, 3, 4, 2]


def test_sensor_agreement_needs_two_sensors():
    ds = _dataset(temperature=[10.0, 10.0, 12.0])
    run_qartod_qc(ds, AGREEMENT)
    assert "temperature_qc" not in ds


def test_sensor_agreement_warns_on_unbinned_data(caplog):
    ds = _dataset(temperature=[[10.0, 10.0], [10.0, 10.02]])
    ds.qc.qartod(AGREEMENT)
    assert "sensor_agreement_test on unbinned data" in caplog.text


TWO_TESTS = {
    "temperature": {
        "gross_range_test": {"fail_span": [-2.5, 40]},
        "spike_test": {"suspect_threshold": 0.5},
    }
}


def _two_tests_dataset():
    ds = _dataset(temperature=[10.0, 10.0, 10.8, 10.0, 50.0])
    run_qartod_qc(ds, TWO_TESTS)
    return ds


def test_applied_tests_are_recorded_and_accumulate():
    ds = _dataset(temperature=[10.0, 10.0, 10.8, 10.0, 50.0])
    run_qartod_qc(ds, TWO_TESTS, tests=["gross_range_test"])
    run_qartod_qc(
        ds, {"temperature": {"spike_test": {"suspect_threshold": 0.3}}}
    )

    attrs = ds.temperature_qc.attrs
    assert attrs["qartod_tests"] == "gross_range_test, spike_test"
    assert json.loads(attrs["qartod_gross_range_test"]) == {
        "fail_span": [-2.5, 40]
    }
    assert json.loads(attrs["qartod_spike_test"]) == {"suspect_threshold": 0.3}
    # no per-test variables in the working dataset
    assert not [v for v in ds.data_vars if "_qartod_" in v]


def test_attach_qartod_results():
    ds = _two_tests_dataset()
    out = attach_qartod_results(attach_qartod_results(ds))

    gross_range = out.temperature_qartod_gross_range
    assert gross_range.values.tolist() == [1, 1, 1, 1, 4]
    assert out.temperature_qartod_aggregate.values.tolist() == [1, 1, 3, 3, 4]
    assert gross_range.attrs["standard_name"] == (
        "gross_range_test_quality_flag"
    )
    assert gross_range.attrs["ioos_qc_test"] == "gross_range_test"
    assert gross_range.attrs["ioos_qc_target"] == "temperature"
    assert json.loads(gross_range.attrs["ioos_qc_config"]) == {
        "fail_span": [-2.5, 40]
    }
    aggregate = out.temperature_qartod_aggregate.attrs
    assert aggregate["standard_name"] == "aggregate_quality_flag"
    assert "ioos_qc_config" not in aggregate
    # attached twice, listed once
    assert out.temperature.attrs["ancillary_variables"] == (
        "temperature_qc temperature_qartod_gross_range "
        "temperature_qartod_spike temperature_qartod_aggregate"
    )
    # the original dataset is untouched
    assert ds.temperature.attrs["ancillary_variables"] == "temperature_qc"
    assert "temperature_qartod_aggregate" not in ds

    # QC still finds the flag variable among the ancillary variables
    run_qartod_qc(out, TWO_TESTS)
    assert out.temperature_qc.values.tolist() == [2, 2, 3, 3, 4]
    assert [v for v in out.data_vars if v.endswith("_qc")] == [
        "temperature_qc"
    ]


def test_export_to_netcdf_with_qartod_details(tmp_path):
    ds = _two_tests_dataset()
    ds.export.to_netcdf(tmp_path / "plain.nc")
    ds.export.to_netcdf(tmp_path / "details.nc", qartod_details=True)

    with xr.open_dataset(tmp_path / "plain.nc") as plain:
        assert "temperature_qartod_spike" not in plain
    with xr.open_dataset(tmp_path / "details.nc") as details:
        spike = details.temperature_qartod_spike
        assert spike.values.tolist() == [2, 1, 3, 3, 2]
        assert spike.attrs["ioos_qc_target"] == "temperature"


def test_flags_accessor():
    ds = _two_tests_dataset()

    assert ds.qc.flags("temperature").name == "temperature_qc"
    spike = ds.qc.flags("temperature", "spike")
    assert spike.values.tolist() == [2, 1, 3, 3, 2]
    assert spike.identical(ds.qc.flags("temperature", "spike_test"))
    aggregate = ds.qc.flags("temperature", "aggregate")
    assert aggregate.values.tolist() == [1, 1, 3, 3, 4]
    assert "temperature_qartod_spike" not in ds
    with pytest.raises(KeyError):
        ds.qc.flags("temperature", "flat_line")


def test_masked_accessor():
    ds = _two_tests_dataset()

    # SeaDataNet flags [2, 2, 3, 3, 4]
    bad = ds.qc.masked("temperature", 4)
    assert np.isnan(bad.values[:4]).all() and bad.values[4] == 50.0
    assert ds.qc.masked("temperature", 4, drop=True).values.tolist() == [50.0]
    # raw spike flags [2, 1, 3, 3, 2]
    suspect = ds.qc.masked("temperature", 3, test="spike", drop=True)
    assert suspect.values.tolist() == [10.8, 10.0]

    # with sensors, scans without any match are dropped
    ds = _dataset(
        temperature=[[10.0, 10.0], [36.0, 10.0], [45.0, -3.0], [NAN, 10.0]]
    ).assign_coords(scan=[0, 1, 2, 3])
    run_qartod_qc(
        ds, {"temperature": {"gross_range_test": {"fail_span": [-2.5, 40]}}}
    )
    ds.temperature_qc[1, 0] = 4
    bad = ds.qc.masked("temperature", 4, drop=True)
    assert bad.dims == ("scan", "sensor")
    assert bad.scan.values.tolist() == [1, 2]
    assert bad.values[1].tolist() == [45.0, -3.0]
    assert np.isnan(bad.values[0, 1])


def test_unsupported_test_raises():
    ds = _dataset(temperature=[10.0, 11.0])
    with pytest.raises(ValueError):
        run_qartod_qc(ds, {"temperature": {"location_test": {}}})


def test_accessor_entry_points():
    ds = _dataset(
        time=np.arange(5),
        pressure=[1, 2, 3, 4, 5],
        temperature=[[10.0, 10.0], [10.0, 10.0], [60.0, 10.0]]
        + [[10.0, 10.0]] * 2,
        salinity=[[7.0, 7.0]] * 5,
    )
    out = ds.qc.qartod(parameters=["temperature"])
    assert out is not None
    assert "temperature_qc" in ds
    assert "salinity_qc" not in ds
    assert ds.temperature_qc.values[2, 0] == 4

    ds.ctd.qc.qartod()
    assert "salinity_qc" in ds
    assert "pressure_qc" in ds


def test_default_config_on_cnv_files(ds):
    ds.qc.qartod()
    valid = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9}
    for parameter in DEFAULT_QARTOD_CONFIG:
        if parameter not in ds:
            continue
        qc_var = ds[parameter].attrs["ancillary_variables"]
        assert set(np.unique(ds[qc_var].values)) <= valid


def test_tests_filter():
    ds = _dataset(temperature=[10.0, 10.0, 10.8, 10.0, 50.0])
    run_qartod_qc(ds, tests=["gross_range_test"])
    # no spike flags, only the range failure
    assert ds.temperature_qc.values.tolist() == [2, 2, 2, 2, 4]
    assert ds.temperature_qc.attrs["qartod_tests"] == "gross_range_test"


def test_coordinates_are_not_flagged():
    ds = xr.Dataset(
        {"temperature": ("pressure", [10.0, 10.0, 10.0])},
        coords={"pressure": [1.0, 2.0, 3.0]},
    )
    run_qartod_qc(ds, tests=["gross_range_test"])
    assert "pressure_qc" not in ds
    assert ds.temperature_qc.values.tolist() == [2, 2, 2]


def test_flow_meter_in_default_config():
    ds = _dataset(flow_meter=[0.5, 1.0, 1.8, 2.0])
    run_qartod_qc(ds)
    assert ds.flow_meter_qc.values.tolist() == [4, 2, 2, 4]


def test_qc_checks_run_on_parameter_creation():
    ds = xr.Dataset()

    ds.add.parameter(
        "temperature",
        np.array([10.0, 60.0, 10.0, -2.0]),
    )
    ds.add.parameter(
        "flow_meter",
        np.array([3.0, 0.5, 1.0, 1.8]),
    )

    # 60 fails the gross range test, its neighbours fail the spike test
    assert ds.temperature_qc.values.tolist() == [2, 4, 4, 2]
    assert ds.flow_meter_qc.values.tolist() == [4, 4, 2, 2]


def test_flow_meter_interval_check():
    ds = xr.Dataset(coords={"time": ("scan", np.arange(20) / 5)})
    flow = np.full(20, 1.78)
    flow[[0, 1, 10, 11, 12]] = 2.7
    ds.add.parameter("flow_meter", flow)
    ds.add.parameter("temperature", np.full(20, 10.0))
    ds.add.parameter("conductivity", np.full(20, 40.0))
    ds.add.parameter("oxygen", np.full(20, 200.0))
    ds.oxygen.attrs["sensor_model"] = ["SBE43"]

    apply_flow_meter_interval_check(ds, interval_seconds=1)

    expected = [4] * 5 + [2] * 5 + [4] * 5 + [2] * 5
    print(ds.temperature_qc.values.tolist())
    assert ds.temperature_qc.values.tolist() == expected
    assert ds.conductivity_qc.values.tolist() == expected
    assert ds.oxygen_qc.values.tolist() == expected


def test_manual_flags_override_and_survive_qartod():
    ds = _dataset(
        pressure=[1, 2, 3, 4],
        temperature=[[10, 10], [10, 10], [10, 10], [50, 10]],
    )
    config = {"temperature": {"gross_range_test": {"fail_span": [-2.5, 40]}}}
    run_qartod_qc(ds, config)
    expected = [[2, 2], [2, 2], [2, 2], [4, 2]]
    assert ds.temperature_qc.values.tolist() == expected

    # a mask without sensor dimension flags both sensors
    ds.qc.set_flag("temperature", 4, ds.pressure < 2, "surface soak")
    # expert decides the high value is fine
    primary_bottom = (ds.pressure == 4) & (ds.sensor == "primary")
    ds.qc.set_flag("temperature", 1, primary_bottom, "checked")
    expected = [[4, 4], [2, 2], [2, 2], [1, 2]]
    assert ds.temperature_qc.values.tolist() == expected

    run_qartod_qc(ds, config)
    assert ds.temperature_qc.values.tolist() == expected
    entries = json.loads(ds.temperature_qc.attrs["manual_flags"])
    assert [e["comment"] for e in entries] == ["surface soak", "checked"]

    with pytest.raises(ValueError):
        ds.qc.set_flag("temperature", 12, ds.pressure < 2)


def test_manual_flags_create_flag_variable():
    ds = _dataset(salinity=[7.0, 7.0, 7.0])
    ds.qc.set_flag("salinity", 3, np.array([False, True, False]))
    assert ds.salinity_qc.values.tolist() == [0, 3, 0]


@pytest.mark.parametrize(
    "position, flag",
    [
        ((54.1, 12.1), 2),
        ((0, 0), 9),
        ("", 9),
        (None, 9),
        ((None, None), 9),
        ((95, 12), 4),
        ((54, 200), 4),
        ((40, 12), 3),
    ],
)
def test_position_flag(position, flag):
    assert position_flag(position, bbox=(9, 53, 31, 66))[0] == flag


@pytest.mark.parametrize(
    "start_time, flag",
    [
        ("2024-06-05 10:00:00", 2),
        (1717581600.0, 2),
        ("None", 9),
        (None, 9),
        ("garbage", 4),
        ("1900-01-01", 4),
        ("2999-01-01", 4),
        ("2024-05-01 10:00:00", 3),
    ],
)
def test_start_time_flag(start_time, flag):
    period = ("2024-06-01", "2024-06-10")
    assert start_time_flag(start_time, period)[0] == flag


def test_station_accessor(caplog):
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
