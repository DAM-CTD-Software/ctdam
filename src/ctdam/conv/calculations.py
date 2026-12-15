import gsw
import numpy as np
from scipy.signal import savgol_filter


def bridge_gaps(data: np.ndarray) -> np.ndarray:
    """
    Fill NaN gaps (e.g. from WildEdit or time gaps in hex files) by linear
    interpolation between the valid neighbours. NaN at the start or end get
    the first or last valid value.
    """
    missing = np.isnan(data)
    if not missing.any():
        return data
    index = np.arange(data.size)
    return np.interp(index, index[~missing], data[~missing])


def savgol(
    data: np.ndarray,
    sample_interval: float,
    window_seconds: float,
    polyorder: int = 1,
    deriv: int = 0,
) -> np.ndarray:
    """
    Smooth data or calculate its time derivative over a moving window.

    Fits a polynomial to every window of ``window_seconds`` (Savitzky-Golay
    filter). With ``polyorder=1, deriv=1`` this is the linear regression
    slope inside each window, e.g. the descent rate from pressure or dV/dt
    of the oxygen voltage.

    Parameters
    ----------
    data: np.ndarray
        Evenly sampled data, e.g. pressure.
    sample_interval: float
        Time between two samples, in seconds.
    window_seconds: float
        Width of the moving window, in seconds.
    polyorder: int
        Order of the fitted polynomial.
    deriv: int
        0 to smooth, 1 for the first time derivative (per second).

    Returns
    -------
    The smoothed data or its derivative, NaN where the data is NaN.
    """
    # bridge NaN gaps: the filter fails on NaN near the ends and spreads
    # them over a whole window elsewhere
    missing = np.isnan(data)
    data = bridge_gaps(data)
    # round, as sample intervals from file headers are rounded (0.0416667 s)
    half_window = int(round(window_seconds / sample_interval)) // 2
    result = savgol_filter(
        data,
        window_length=2 * half_window + 1,
        polyorder=polyorder,
        deriv=deriv,
        delta=sample_interval,
    )
    result[missing] = np.nan
    return result


def descent_rate(
    pressure: np.ndarray,
    latitude: float,
    sample_interval: float,
    window_seconds: float = 2.0,
) -> np.ndarray:
    """
    Descent rate of the CTD in m/s, positive downwards.

    Linear regression of the depth over a moving window, like the Sea-Bird
    descent rate (dz/dtM). The latitude only changes the depth by up to
    0.5 %.

    Parameters
    ----------
    pressure: np.ndarray
        Pressure, in dbar.
    latitude: float
        Latitude, in degrees north.
    sample_interval: float
        Time between two samples, in seconds.
    window_seconds: float
        Width of the regression window, in seconds.
    """
    depth = -gsw.z_from_p(pressure, latitude)
    return savgol(depth, sample_interval, window_seconds, deriv=1)
