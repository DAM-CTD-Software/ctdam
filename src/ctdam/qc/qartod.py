"""
Automated quality control based on the QARTOD tests of ioos_qc.

Entry point is :func:`run_qartod_qc`, also exposed as ``ds.qc.qartod()``.
The configuration follows the per-variable layout of ioos_qc configs, the
``"qartod"`` level is optional::

    {
        "temperature": {
            "qartod": {
                "gross_range_test": {"fail_span": [-2.5, 40]},
                "spike_test": {"suspect_threshold": 0.5},
            }
        },
    }

Test arguments are passed on to the ``ioos_qc.qartod`` functions unchanged,
except for ``inp``, ``tinp`` and ``zinp``, which are filled in from the
dataset. Time-based thresholds are given in seconds.

The ``density_inversion_test`` runs on ``sigma_theta`` (see
``ds.add.teos10_vars()``) with pressure as ``zinp``; as in ioos_qc its
thresholds are negative. Its flags are also merged into the flags of
:data:`DENSITY_INVERSION_TARGETS`.

Besides the ioos_qc tests, ``sensor_agreement_test`` compares the primary
and secondary sensor of a parameter and flags both where they differ by
more than ``suspect_threshold`` (or ``fail_threshold``).

QARTOD flags are mapped to SeaDataNet flags and merged into the
``<parameter>_qc`` variables ("worst flag wins"). Flags set with
:func:`flag_manually` override them and are reapplied after every run.
The configuration of every applied test is recorded there as a
``qartod_<test>`` JSON attribute. The raw per-test flags are not stored,
:func:`attach_qartod_results` recomputes them on demand in the ioos_qc
netCDF layout.
"""

from __future__ import annotations

import copy
import json
import logging
from typing import Any

import numpy as np
import xarray as xr
from ioos_qc import qartod
from ioos_qc.qartod import QartodFlags

from ctdam.qc.quality_flags import FLAG_DTYPE, SeaDataNetFlag

logger = logging.getLogger(__name__)

SUPPORTED_TESTS = (
    "gross_range_test",
    "spike_test",
    "rate_of_change_test",
    "flat_line_test",
    "attenuated_signal_test",
    "density_inversion_test",
    "sensor_agreement_test",
)

# Tests comparing neighbouring scans or sensors, best run on binned data
BINNING_SENSITIVE_TESTS = ("density_inversion_test", "sensor_agreement_test")

# Cheap single-parameter tests, run whenever a parameter is added to a dataset
PARSING_TESTS = ("gross_range_test", "spike_test")

# Parameters that also get the density inversion flags of sigma_theta
DENSITY_INVERSION_TARGETS = ("temperature", "salinity")

# Thresholds that are rates (per second) or durations (in seconds). They
# have to be rescaled together with the time axis, see _pseudo_time.
_RATE_KWARGS = {
    "rate_of_change_test": ("threshold", "fail_threshold"),
}
_DURATION_KWARGS = {
    "flat_line_test": ("suspect_threshold", "fail_threshold"),
    "attenuated_signal_test": ("test_period", "min_period"),
}
TIME_BASED_TESTS = (*_RATE_KWARGS, *_DURATION_KWARGS)

# ioos_qc casts time steps to whole seconds. To support sub-second sampling
# (e.g. 24 Hz CTD data), the time axis is stretched such that the median
# time step is at least this many (pseudo-)seconds.
_MIN_PSEUDO_TIME_STEP = 1000
# keep stretched time spans representable as datetime64[ns]
_MAX_PSEUDO_TIME_SPAN = 9e9

DEFAULT_QARTOD_CONFIG: dict[str, dict[str, Any]] = {
    "pressure": {
        "qartod": {
            "gross_range_test": {
                "fail_span": [-5, 11000],
                "suspect_span": [0, 10000],
            },
        },
    },
    "temperature": {
        "qartod": {
            "gross_range_test": {
                "fail_span": [-2.5, 40],
                "suspect_span": [-2, 35],
            },
            "spike_test": {"suspect_threshold": 0.5, "fail_threshold": 2.0},
            "flat_line_test": {
                "suspect_threshold": 30,
                "fail_threshold": 60,
                "tolerance": 1e-6,
            },
            "sensor_agreement_test": {"suspect_threshold": 0.01},
        },
    },
    "conductivity": {
        "qartod": {
            "gross_range_test": {
                "fail_span": [0, 100],
                "suspect_span": [0, 70],
            },
            "spike_test": {"suspect_threshold": 0.5, "fail_threshold": 2.0},
            "flat_line_test": {
                "suspect_threshold": 30,
                "fail_threshold": 60,
                "tolerance": 1e-6,
            },
            "sensor_agreement_test": {"suspect_threshold": 0.01},
        },
    },
    "salinity": {
        "qartod": {
            "gross_range_test": {"fail_span": [0, 42]},
            "spike_test": {"suspect_threshold": 0.2, "fail_threshold": 0.9},
            "flat_line_test": {
                "suspect_threshold": 30,
                "fail_threshold": 60,
                "tolerance": 1e-6,
            },
            "sensor_agreement_test": {"suspect_threshold": 0.01},
        },
    },
    "sigma_theta": {
        "qartod": {
            "density_inversion_test": {"suspect_threshold": -0.03},
        },
    },
    "oxygen": {
        "qartod": {
            "gross_range_test": {
                "fail_span": [0, 600],
                "suspect_span": [0, 450],
            },
            "spike_test": {"suspect_threshold": 20, "fail_threshold": 50},
        },
    },
    "flow_meter": {
        "qartod": {
            "gross_range_test": {
                "fail_span": [0.8, 3],
                "suspect_span": [0.8, 1.95],
            },
        },
    },
}

QARTOD_FLAG_VALUES = np.array(
    [
        QartodFlags.GOOD,
        QartodFlags.UNKNOWN,
        QartodFlags.SUSPECT,
        QartodFlags.FAIL,
        QartodFlags.MISSING,
    ],
    dtype=FLAG_DTYPE,
)
QARTOD_FLAG_MEANINGS = "GOOD UNKNOWN SUSPECT FAIL MISSING"


def qartod_to_seadatanet(
    flags: np.ndarray,
    good_flag: int = SeaDataNetFlag.PROBABLY_GOOD,
) -> np.ndarray:
    """
    Map QARTOD flags to SeaDataNet flags.

    QARTOD GOOD becomes ``good_flag`` (default: 2 = probably good, as
    automated checks alone cannot confirm good data), UNKNOWN (not
    evaluated) becomes 0 = no QC, SUSPECT, FAIL and MISSING map to 3, 4 and 9.
    """
    mapping = {
        QartodFlags.GOOD: good_flag,
        QartodFlags.UNKNOWN: SeaDataNetFlag.NO_QC,
        QartodFlags.SUSPECT: SeaDataNetFlag.PROBABLY_BAD,
        QartodFlags.FAIL: SeaDataNetFlag.BAD,
        QartodFlags.MISSING: SeaDataNetFlag.MISSING,
    }
    flags = np.asarray(flags)
    result = np.full(flags.shape, SeaDataNetFlag.NO_QC, dtype=FLAG_DTYPE)
    for qartod_flag, sdn_flag in mapping.items():
        result[flags == qartod_flag] = sdn_flag
    return result


def merge_flags(current: np.ndarray, new: np.ndarray) -> np.ndarray:
    """
    Merge new SeaDataNet flags into existing ones.

    Like the range and spike checks: a new flag replaces an existing flag
    from 0 to 4 if it is more severe, missing (9) always wins and special
    flags (5 to 8) are kept.
    """
    current = np.asarray(current)
    new = np.asarray(new, dtype=current.dtype)
    update = (np.isin(current, [0, 1, 2, 3, 4]) & (new > current)) | (
        new == SeaDataNetFlag.MISSING
    )
    return np.where(update, new, current)


def normalize_config(config: dict[str, Any]) -> dict[str, dict[str, dict]]:
    """
    Bring a config into the form {parameter: {test_name: kwargs}}.

    Accepts the ioos_qc layout with a ``"qartod"`` level as well as the
    flat layout without it.
    """
    normalized: dict[str, dict[str, dict]] = {}
    for parameter, tests in config.items():
        tests = tests or {}
        if "qartod" in tests:
            other = set(tests) - {"qartod"}
            if other:
                logger.warning(
                    f"Ignoring non-qartod config entries for {parameter}: "
                    f"{sorted(other)}"
                )
            tests = tests["qartod"] or {}
        for test_name in tests:
            if test_name not in SUPPORTED_TESTS:
                raise ValueError(
                    f"Unsupported QARTOD test '{test_name}' for {parameter}. "
                    f"Supported tests: {', '.join(SUPPORTED_TESTS)}"
                )
        normalized[parameter] = {
            name: dict(kwargs or {}) for name, kwargs in tests.items()
        }
    return normalized


def aggregate_flags(flags: list[np.ndarray]) -> np.ndarray:
    """
    Combine QARTOD flag arrays of equal shape into one.

    Same precedence as ``ioos_qc.qartod.qartod_compare``, which only
    supports 1-D input: FAIL > SUSPECT > GOOD > UNKNOWN > MISSING.
    """
    result = np.full(np.shape(flags[0]), QartodFlags.MISSING, dtype=FLAG_DTYPE)
    for priority in (
        QartodFlags.UNKNOWN,
        QartodFlags.GOOD,
        QartodFlags.SUSPECT,
        QartodFlags.FAIL,
    ):
        for array in flags:
            result[array == priority] = priority
    return result


def run_qartod_qc(
    ds: xr.Dataset,
    config: dict[str, Any] | None = None,
    *,
    parameters: list[str] | None = None,
    tests: list[str] | tuple[str, ...] | None = None,
    good_flag: int = SeaDataNetFlag.PROBABLY_GOOD,
) -> xr.Dataset:
    """
    Run the automated QARTOD quality control on a CTD dataset.

    The dataset is modified in place: the aggregated QARTOD result of each
    parameter is merged into its ``<parameter>_qc`` flag variable, which is
    created if missing, and the configuration of the applied tests is
    recorded on it. Parameters with a ``sensor`` dimension are tested for
    each sensor individually.

    Parameters
    ----------
    ds: xr.Dataset :
        The CTD dataset.
    config: dict | None :
        Per-parameter test configuration, see module docstring. Defaults to
        DEFAULT_QARTOD_CONFIG.
    parameters: list[str] | None :
        Only test these parameters of the config.
    tests: list[str] | None :
        Only run these tests of the config.
    good_flag: int :
        SeaDataNet flag given to values passing all tests.

    Returns
    -------
    The quality controlled dataset.
    """
    config = select_config(
        config if config is not None else DEFAULT_QARTOD_CONFIG,
        parameters,
        tests,
    )
    for parameter, parameter_tests in config.items():
        results = _compute_parameter(ds, parameter, parameter_tests)
        if not results:
            continue
        dims = ds[parameter].dims
        qc = _merge_qartod_flags(
            ds,
            parameter,
            xr.DataArray(aggregate_flags(list(results.values())), dims=dims),
            good_flag,
        )
        previous = qc.attrs.get("qartod_tests", "").split(", ")
        qc.attrs["qartod_tests"] = ", ".join(
            dict.fromkeys(filter(None, [*previous, *results]))
        )
        for name in results:
            qc.attrs[f"qartod_{name}"] = _to_json(parameter_tests[name])

        inversion = results.get("density_inversion_test")
        if inversion is None:
            continue
        for target in DENSITY_INVERSION_TARGETS:
            if target == parameter or target not in ds.data_vars:
                continue
            if set(ds[target].dims) != set(dims):
                logger.warning(
                    f"QARTOD: cannot merge density inversion flags of "
                    f"{parameter} {dims} into {target} {ds[target].dims}."
                )
                continue
            target_qc = _merge_qartod_flags(
                ds, target, xr.DataArray(inversion, dims=dims), good_flag
            )
            target_qc.attrs["qartod_density_inversion_test_source"] = parameter
    return ds


def _merge_qartod_flags(
    ds: xr.Dataset, parameter: str, flags: xr.DataArray, good_flag: int
) -> xr.DataArray:
    """Merge QARTOD flags into the SeaDataNet flags of a parameter."""
    qc = ds[_ensure_flag_variable(ds, parameter)]
    qc.data = merge_flags(
        qc.values,
        qartod_to_seadatanet(flags.transpose(*qc.dims).values, good_flag),
    )
    _apply_manual_flags(qc)
    return qc


def flag_manually(
    ds: xr.Dataset,
    parameter: str,
    where: xr.DataArray | np.ndarray,
    flag: int,
    comment: str = "",
) -> xr.DataArray:
    """
    Set SeaDataNet flags of a parameter by hand, e.g. after visual QC.

    Manual flags override automatic ones, also downgrades like 4 to 1, and
    are recorded as ``manual_flags`` JSON on the flag variable, so that
    :func:`run_qartod_qc` reapplies them. A mask without the ``sensor``
    dimension flags all sensors.

    Parameters
    ----------
    ds: xr.Dataset :
        The CTD dataset, modified in place.
    parameter: str :
        The parameter to flag, e.g. "salinity".
    where: xr.DataArray | np.ndarray :
        Boolean mask of the values to flag, e.g. ds.pressure < 2.
    flag: int :
        The SeaDataNet flag, 0 to 9.
    comment: str :
        Reason for the flag, stored with it.
    """
    if flag not in range(10):
        raise ValueError(f"{flag} is not a SeaDataNet flag (0 to 9).")
    qc = ds[_ensure_flag_variable(ds, parameter)]
    if not isinstance(where, xr.DataArray):
        where = xr.DataArray(np.asarray(where), dims=qc.dims[: np.ndim(where)])
    mask = where.broadcast_like(qc).fillna(False).astype(bool)
    index = np.flatnonzero(mask.transpose(*qc.dims).values)
    if index.size == 0:
        return qc
    # store as [start, stop) ranges of the flattened flags
    breaks = np.flatnonzero(np.diff(index) > 1)
    starts = np.r_[index[0], index[breaks + 1]]
    stops = np.r_[index[breaks], index[-1]] + 1
    entries = json.loads(qc.attrs.get("manual_flags", "[]"))
    entries.append(
        {
            "flag": int(flag),
            "comment": comment,
            "shape": list(qc.shape),
            "ranges": [[int(a), int(b)] for a, b in zip(starts, stops)],
        }
    )
    qc.attrs["manual_flags"] = json.dumps(entries)
    _apply_manual_flags(qc)
    return qc


def _apply_manual_flags(qc: xr.DataArray):
    """Write the manual flags recorded on a flag variable into it."""
    entries = json.loads(qc.attrs.get("manual_flags", "[]"))
    if not entries:
        return
    values = qc.values.copy()
    flat = values.reshape(-1)
    for entry in entries:
        if tuple(entry["shape"]) != values.shape:
            logger.warning(
                f"{qc.name}: manual flag '{entry['comment']}' was set on "
                f"shape {entry['shape']}, not {values.shape}. Skipping it."
            )
            continue
        for start, stop in entry["ranges"]:
            flat[start:stop] = entry["flag"]
    qc.data = values


def attach_qartod_results(
    ds: xr.Dataset,
    parameters: list[str] | None = None,
    tests: list[str] | tuple[str, ...] | None = None,
) -> xr.Dataset:
    """
    Return a copy of ``ds`` with the raw flags of the applied QARTOD tests.

    The tests recorded on the flag variables are rerun on the current data.
    Adds one ``<parameter>_qartod_<test>`` variable per parameter and test,
    plus ``<parameter>_qartod_aggregate``, in the ioos_qc netCDF layout
    (``ioos_qc_module``, ``ioos_qc_test``, ``ioos_qc_target`` and
    ``ioos_qc_config`` attributes), listed in the ``ancillary_variables``
    of the parameter. If the data changed after the QC run (e.g. binning),
    the flags can differ from those merged into ``<parameter>_qc``.

    Parameters
    ----------
    ds: xr.Dataset :
        The CTD dataset, which is not modified.
    parameters, tests :
        Restrict the recomputed results, as in :func:`run_qartod_qc`.
    """
    config = select_config(_applied_config(ds), parameters, tests)
    out = ds.copy()
    for parameter, parameter_tests in config.items():
        results = _compute_parameter(ds, parameter, parameter_tests)
        if not results:
            continue
        results["aggregate"] = aggregate_flags(list(results.values()))
        names = [
            _store_test_result(
                out, parameter, name, flags, parameter_tests.get(name)
            )
            for name, flags in results.items()
        ]
        # only take out[parameter] after adding variables, adding them can
        # replace the variable objects of the dataset
        _add_ancillary_variables(out[parameter], names)
    return out


def flag_variable_name(ds: xr.Dataset, parameter: str) -> str:
    """
    Name of the SeaDataNet flag variable of a parameter.

    ``ancillary_variables`` can list several variables (e.g. the QARTOD
    test results); the flag variable is the one with standard name
    ``status_flag``, falling back to the first entry. Empty if none.
    """
    candidates = ds[parameter].attrs.get("ancillary_variables", "").split()
    for name in candidates:
        if name in ds and ds[name].attrs.get("standard_name") == "status_flag":
            return name
    return candidates[0] if candidates else ""


def _applied_config(ds: xr.Dataset) -> dict[str, dict[str, dict]]:
    """The QARTOD configuration recorded on the flag variables."""
    config = {}
    for parameter in ds.data_vars:
        qc_var = flag_variable_name(ds, parameter)
        if qc_var not in ds:
            continue
        attrs = ds[qc_var].attrs
        names = [n for n in attrs.get("qartod_tests", "").split(", ") if n]
        if names:
            config[parameter] = {
                name: json.loads(attrs.get(f"qartod_{name}", "{}"))
                for name in names
            }
    return config


def select_config(
    config: dict[str, Any],
    parameters: list[str] | None = None,
    tests: list[str] | tuple[str, ...] | None = None,
) -> dict[str, dict[str, dict]]:
    """Normalized config, restricted to the given parameters and tests."""
    config = normalize_config(copy.deepcopy(config))
    if parameters is not None:
        unknown = set(parameters) - set(config)
        if unknown:
            logger.debug(f"No QARTOD config for {sorted(unknown)}")
        config = {k: v for k, v in config.items() if k in parameters}
    if tests is not None:
        config = {
            parameter: {t: kw for t, kw in tests_.items() if t in tests}
            for parameter, tests_ in config.items()
        }
    return config


def _to_json(value) -> str:
    return json.dumps(
        value, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)
    )


def _add_ancillary_variables(da: xr.DataArray, names: list[str]):
    existing = da.attrs.get("ancillary_variables", "").split()
    da.attrs["ancillary_variables"] = " ".join(
        dict.fromkeys([*existing, *names])
    )


def _compute_parameter(
    ds: xr.Dataset, parameter: str, tests: dict[str, dict]
) -> dict[str, np.ndarray]:
    """Raw QARTOD flags of every runnable test, shaped like the parameter."""
    # coordinates, like pressure after binning, are not flagged
    if parameter not in ds.data_vars:
        logger.debug(f"QARTOD: {parameter} not in dataset, skipping.")
        return {}
    da = ds[parameter]
    main_dims = [d for d in da.dims if d != "sensor"]
    if len(main_dims) != 1:
        logger.warning(
            f"QARTOD: {parameter} has dimensions {da.dims}, expected one "
            "data dimension (plus 'sensor'). Skipping."
        )
        return {}
    dim = main_dims[0]

    time_info = None
    if any(t in TIME_BASED_TESTS for t in tests):
        time_info = _pseudo_time(ds, dim)
        if time_info is None:
            logger.warning(
                f"QARTOD: no usable time coordinate along '{dim}', skipping "
                f"time-based tests for {parameter}."
            )

    results: dict[str, np.ndarray] = {}
    for sensor in range(da.sizes.get("sensor", 1)):
        sel = {"sensor": sensor} if "sensor" in da.dims else {}
        inp = np.asarray(da.isel(sel).values, dtype=float)
        for test_name, kwargs in tests.items():
            if test_name == "sensor_agreement_test":
                continue
            flags = _run_test(
                ds, test_name, kwargs, inp, dim, time_info, parameter
            )
            if flags is None:
                continue
            if test_name not in results:
                results[test_name] = np.full(
                    da.shape, QartodFlags.UNKNOWN, dtype=FLAG_DTYPE
                )
            _assign(results[test_name], da, sensor, flags)

    if "sensor_agreement_test" in tests:
        flags = _sensor_agreement(da, tests["sensor_agreement_test"])
        if flags is not None:
            results["sensor_agreement_test"] = flags
    return results


def _sensor_agreement(da: xr.DataArray, kwargs: dict) -> np.ndarray | None:
    """
    Flag both sensors where they differ by more than a threshold.

    QARTOD flags shaped like ``da``: SUSPECT above ``suspect_threshold``,
    FAIL above the optional ``fail_threshold``, UNKNOWN where a sensor has
    no value. Requires exactly two sensors.
    """
    if da.sizes.get("sensor") != 2:
        logger.debug(f"QARTOD: {da.name} has no sensor pair to compare.")
        return None
    unknown = set(kwargs) - {"suspect_threshold", "fail_threshold"}
    if unknown or "suspect_threshold" not in kwargs:
        logger.error(
            f"QARTOD sensor_agreement_test for {da.name} needs "
            f"'suspect_threshold' (and optionally 'fail_threshold'), "
            f"got {sorted(kwargs)}."
        )
        return None
    diff = abs(da.isel(sensor=0) - da.isel(sensor=1))
    suspect, fail = kwargs["suspect_threshold"], kwargs.get("fail_threshold")
    flags = xr.full_like(diff, QartodFlags.GOOD, dtype=FLAG_DTYPE)
    flags = flags.where(diff <= suspect, QartodFlags.SUSPECT)
    if fail is not None:
        flags = flags.where(diff <= fail, QartodFlags.FAIL)
    flags = flags.where(diff.notnull(), QartodFlags.UNKNOWN)
    return (
        flags.broadcast_like(da).transpose(*da.dims).values.astype(FLAG_DTYPE)
    )


def _run_test(
    ds: xr.Dataset,
    test_name: str,
    kwargs: dict,
    inp: np.ndarray,
    dim: str,
    time_info: tuple[np.ndarray, float] | None,
    parameter: str,
) -> np.ndarray | None:
    kwargs = dict(kwargs)
    if test_name in TIME_BASED_TESTS:
        if time_info is None:
            return None
        tinp, scale = time_info
        kwargs["tinp"] = tinp
        for key in _RATE_KWARGS.get(test_name, ()):
            if kwargs.get(key) is not None:
                kwargs[key] = kwargs[key] / scale
        for key in _DURATION_KWARGS.get(test_name, ()):
            if kwargs.get(key) is not None:
                kwargs[key] = kwargs[key] * scale

    if test_name == "density_inversion_test":
        if "pressure" not in ds:
            logger.warning(
                f"QARTOD: no pressure, skipping density inversion test for "
                f"{parameter}."
            )
            return None
        kwargs["zinp"] = _along_dim(ds["pressure"], dim)

    try:
        flags = getattr(qartod, test_name)(inp=inp, **kwargs)
    except Exception as error:
        logger.error(f"QARTOD {test_name} failed for {parameter}: {error}")
        return None
    return np.ma.filled(
        np.ma.asarray(flags), fill_value=QartodFlags.MISSING
    ).astype(FLAG_DTYPE)


def _assign(target: np.ndarray, da: xr.DataArray, sensor: int, values):
    if "sensor" in da.dims:
        index = [slice(None)] * da.ndim
        index[da.dims.index("sensor")] = sensor
        target[tuple(index)] = values
    else:
        target[...] = values


def _along_dim(da: xr.DataArray, dim: str) -> np.ndarray:
    """1-D values of a variable, using the first sensor if it has several."""
    if "sensor" in da.dims:
        da = da.isel(sensor=0)
    return np.asarray(da.transpose(dim).values, dtype=float)


def _pseudo_time(ds: xr.Dataset, dim: str) -> tuple[np.ndarray, float] | None:
    """
    Seconds since the first sample, stretched by a scale factor.

    ioos_qc truncates time steps to whole seconds, which breaks the time
    based tests for sub-second sampling. Stretching the time axis by
    ``scale`` and rescaling the thresholds accordingly circumvents that.
    """
    if "time" not in ds or ds["time"].dims != (dim,):
        return None
    time = ds["time"].values
    if np.issubdtype(time.dtype, np.datetime64):
        seconds = (time - time[0]) / np.timedelta64(1, "s")
    else:
        try:
            seconds = np.asarray(time, dtype=float)
        except (TypeError, ValueError):
            return None
        if str(ds["time"].attrs.get("units", "")).startswith("days"):
            seconds = seconds * 86400
        seconds = seconds - seconds[0]
    seconds = seconds.astype(float)
    if seconds.size < 2 or not np.isfinite(seconds).any():
        return None
    steps = np.diff(seconds)
    steps = steps[np.isfinite(steps) & (steps > 0)]
    if steps.size == 0:
        return None
    median_step = float(np.median(steps))
    scale = 10.0 ** max(
        0, np.ceil(np.log10(_MIN_PSEUDO_TIME_STEP / median_step))
    )
    span = float(np.nanmax(seconds) - np.nanmin(seconds))
    if span * scale > _MAX_PSEUDO_TIME_SPAN:
        scale = 10.0 ** np.floor(np.log10(_MAX_PSEUDO_TIME_SPAN / span))
        if median_step * scale < 1:
            logger.warning(
                "QARTOD: time series too long for its sampling rate, time "
                "based tests will be imprecise."
            )
    return seconds * scale, scale


def _store_test_result(
    ds: xr.Dataset,
    parameter: str,
    test_name: str,
    flags: np.ndarray,
    kwargs: dict | None,
) -> str:
    """Add a QARTOD result variable in ioos_qc layout, return its name."""
    if test_name == "sensor_agreement_test":
        module = "ctdam"
        standard_name = "quality_flag"
        long_name = "Sensor Agreement Test Quality Flag"
    else:
        # ioos_qc tests and ``aggregate`` carry their CF names
        module = "qartod"
        standard_name = getattr(qartod, test_name).standard_name
        long_name = getattr(qartod, test_name).long_name
    attrs = {
        "standard_name": standard_name,
        "long_name": long_name,
        "flag_values": QARTOD_FLAG_VALUES,
        "flag_meanings": QARTOD_FLAG_MEANINGS,
        "references": "https://ioos.noaa.gov/project/qartod/",
        "ioos_qc_module": module,
        "ioos_qc_test": test_name,
        "ioos_qc_target": parameter,
    }
    if kwargs is not None:
        attrs["ioos_qc_config"] = _to_json(kwargs)
    name = f"{parameter}_qartod_{test_name.removesuffix('_test')}"
    ds[name] = (ds[parameter].dims, flags, attrs)
    return name


def _ensure_flag_variable(ds: xr.Dataset, parameter: str) -> str:
    """Return the parameters flag variable name, creating it if needed."""
    qc_var = flag_variable_name(ds, parameter) or f"{parameter}_qc"
    if qc_var not in ds:
        ds[qc_var] = (
            ds[parameter].dims,
            np.zeros(ds[parameter].shape, dtype=FLAG_DTYPE),
            {
                "standard_name": "status_flag",
                "flag_values": np.array([0, 1, 2, 3, 4, 9], dtype=FLAG_DTYPE),
                "flag_meanings": "no_qc good_data probably_good_data "
                "probably_bad_data bad_data missing_value",
            },
        )
    _add_ancillary_variables(ds[parameter], [qc_var])
    return qc_var
