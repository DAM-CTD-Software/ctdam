import numpy as np
from scipy.signal import savgol_filter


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
    The smoothed data or its derivative.
    """
    half_window = int(np.floor(window_seconds / 2 / sample_interval))
    return savgol_filter(
        data,
        window_length=2 * half_window + 1,
        polyorder=polyorder,
        deriv=deriv,
        delta=sample_interval,
    )
