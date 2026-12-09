from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd
import xarray as xr

from ctdam.qc.quality_flags import SeaDataNetFlag

logger = logging.getLogger(__name__)

EARLIEST_START_TIME = "1950-01-01"


def start_time_flag(
    start_time: Any,
    period: tuple[Any, Any] | None = None,
    earliest: Any = EARLIEST_START_TIME,
    good_flag: int = SeaDataNetFlag.PROBABLY_GOOD,
) -> tuple[int, str]:
    """
    SeaDataNet flag and reason for a cast start time.

    Missing (9) if absent, bad (4) if unreadable, before ``earliest`` or in
    the future, probably bad (3) if outside the expected ``period`` (e.g.
    the cruise dates), else ``good_flag``. Numbers are read as unix time.
    """
    if start_time is None or str(start_time).strip() in ("", "None", "nan"):
        return SeaDataNetFlag.MISSING, "start time missing"
    try:
        if isinstance(start_time, (int, float, np.number)):
            time = pd.Timestamp(float(start_time), unit="s")
        else:
            time = pd.Timestamp(start_time)
    except (TypeError, ValueError):
        return SeaDataNetFlag.BAD, f"start time {start_time!r} unreadable"
    if time.tzinfo is not None:
        time = time.tz_convert(None)
    now = pd.Timestamp.now(tz="UTC").tz_convert(None)
    if not pd.Timestamp(earliest) <= time <= now + pd.Timedelta(days=1):
        return SeaDataNetFlag.BAD, f"start time {time} impossible"
    if period is not None:
        start, end = (pd.Timestamp(t) for t in period)
        if not start <= time <= end:
            return (
                SeaDataNetFlag.PROBABLY_BAD,
                f"start time {time} outside {start} to {end}",
            )
    return good_flag, ""


def position_flag(
    position: Any,
    bbox: tuple[float, float, float, float] | None = None,
    good_flag: int = SeaDataNetFlag.PROBABLY_GOOD,
) -> tuple[int, str]:
    """
    SeaDataNet flag and reason for a cast position (latitude, longitude).

    Missing (9) if absent or (0, 0), the default of Sea-Bird files without
    NMEA position. Bad (4) if out of range, probably bad (3) if outside
    ``bbox`` (lon_min, lat_min, lon_max, lat_max), else ``good_flag``.
    """
    try:
        lat, lon = (float(v) for v in position)
    except (TypeError, ValueError):
        return SeaDataNetFlag.MISSING, "position missing"
    if np.isnan(lat) or np.isnan(lon):
        return SeaDataNetFlag.MISSING, "position missing"
    if lat == 0 and lon == 0:
        return (
            SeaDataNetFlag.MISSING,
            "position (0, 0), most likely no NMEA position recorded",
        )
    if abs(lat) > 90 or abs(lon) > 180:
        return SeaDataNetFlag.BAD, f"position ({lat}, {lon}) impossible"
    if bbox is not None:
        lon_min, lat_min, lon_max, lat_max = bbox
        if not (lon_min <= lon <= lon_max and lat_min <= lat <= lat_max):
            return (
                SeaDataNetFlag.PROBABLY_BAD,
                f"position ({lat}, {lon}) outside {list(bbox)}",
            )
    return good_flag, ""


def check_station(
    ds: xr.Dataset,
    *,
    bbox: tuple[float, float, float, float] | None = None,
    period: tuple[Any, Any] | None = None,
    earliest: Any = EARLIEST_START_TIME,
    good_flag: int = SeaDataNetFlag.PROBABLY_GOOD,
) -> xr.Dataset:
    """
    Check start time and position of a cast, modifying ``ds`` in place.

    Uses the ``start_time`` and ``position`` attributes. Sets the
    attributes ``start_time_qc``, ``position_qc`` and
    ``station_qc_comment`` and logs a warning for failed checks.

    Parameters
    ----------
    ds: xr.Dataset :
        The CTD dataset.
    bbox: tuple | None :
        Expected region (lon_min, lat_min, lon_max, lat_max).
    period: tuple | None :
        Expected time span, e.g. the cruise dates.
    earliest:
        Earlier start times are impossible.
    good_flag: int :
        SeaDataNet flag of passed checks.
    """
    results = {
        "start_time_qc": start_time_flag(
            ds.attrs.get("start_time"), period, earliest, good_flag
        ),
        "position_qc": position_flag(
            ds.attrs.get("position"), bbox, good_flag
        ),
    }
    reasons = []
    for name, (flag, reason) in results.items():
        ds.attrs[name] = int(flag)
        if reason:
            logger.warning(f"Station QC: {reason}.")
            reasons.append(reason)
    if reasons:
        ds.attrs["station_qc_comment"] = "; ".join(
            reason for reason in reasons
        )
    return ds
