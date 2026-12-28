import logging
from typing import Tuple

import numpy as np
import xarray as xr

from ctdam.proc.module import Module
from ctdam.proc.utils import is_directly_measured_value

logger = logging.getLogger(__name__)


class WildeditGEOMAR(Module):
    """
    Flags outliers in a dataset via standard deviation.

    Iterates over blocks of data, calculates mean and standard deviation and
    flags data outside a pre-set standard deviation window. In contrast to the
    standard SeaBird processing module, wild_edit, this module uses a sliding
    window around each data point instead of fixed blocks of data.
    Additionally, while the SeaBird variant terminates after two fixed cycles
    of flagging, here we iterate as long as there are bad values found.
    """

    synonyms = [
        "outlier",
        "outlier_detection",
        "wildedit_geomar",
        "flag_outlier",
    ]

    def __init__(self) -> None:
        super().__init__()
        self.name = "wildedit"
        self.names = [*self.synonyms, self.name]

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        default_values: dict = {
            "std1": 3.0,
            "std2": 5.0,
            "window_size": 50,
            "minstd": 0,
            "flag_points": True,
        },
    ) -> xr.Dataset:
        return super().__call__(ds, arguments, default_values)

    def transformation(self) -> bool:
        """
        Selects the appropiate data columns and applies the flagging to each
        one individually.

        Returns
        -------
        A numpy array, representing full cnv data with outliers removed.

        """
        self.check_whether_working_on_binned_data()
        for key, value in self.arguments.items():
            try:
                self.arguments[key] = float(value)
            except ValueError:
                self.arguments[key] = value
            if key == "window_size":
                self.arguments[key] = int(value)
        return_value = False
        all_wildedit_flags = np.zeros_like(self.ds["flag"].data, dtype=bool)
        for name, da in self.ds.data_vars.items():
            if is_directly_measured_value(name):
                # light sensors are left out: their fast changes are real
                # light (flecks, clouds, ship shadow), not sensor errors
                if name in ("par_biosphericallicorchelsea", "spar"):
                    continue
                if "sensor" in da.dims:
                    for i in [0, 1]:
                        new_data, new_flag = wildedit_geomar(
                            data=da.data[:, i],
                            flag=all_wildedit_flags,
                            **self.arguments,
                        )
                        da.data[:, i] = new_data
                        if not self.arguments["flag_points"]:
                            all_wildedit_flags |= new_flag
                else:
                    new_data, new_flag = wildedit_geomar(
                        data=da.data,
                        flag=all_wildedit_flags,
                        **self.arguments,
                    )
                    da.data = new_data
                    if not self.arguments["flag_points"]:
                        all_wildedit_flags |= new_flag
                return_value = True
        if not self.arguments["flag_points"]:
            self.handle_new_flags(all_wildedit_flags)
        return return_value


def wildedit_geomar(
    data: np.ndarray,
    flag: np.ndarray = np.ndarray(shape=(0, 0)),
    std1: float = 3.0,
    std2: float = 5.0,
    window_size: int = 50,
    minstd: float = 0,
    **kwargs,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Wild editing filter, addapted from Gerd Krahmann.

    Uses a sliding window and repeated flagging loops until no bad values are
    found.

    Parameters
    ----------
    data: np.ndarray
        The input data array.

    flag: np.ndarray
        The data flag array.

    std1: float
        The standard deviation cutoff for the first flagging loop.
         (Default value = 3.0)
    std2: float
        The standard deviation cutoff for all following loops, in which the
        values flagged so far have left the statistics. These loops find the
        edges of errors over several scans (e.g. a bubble in the conductivity
        cell) and spikes hidden by a larger one nearby. Values of unflagged
        scans are part of their own window, so they are at most sqrt(n - 1)
        population standard deviations from the mean, n being the number of
        good scans in the window (7 for 50 scans): std2 has to stay below that
        to flag them.
         (Default value = 5.0)
    window_size: int
        The size of the sliding window.
         (Default value = 50)
    minstd: float
        Lower limit for the standard deviation used for flagging. The value
        step of the data (10th percentile of the non-zero changes between
        neighbouring scans) is used instead if it is larger.
         (Default value = 0)

    Returns
    -------
    A tuple of cleaned data and new data flags.

    """

    if window_size < 10:
        raise ValueError("window_size must be >= 10")

    data = np.asarray(data, dtype=float)

    # Signals with coarse value steps (e.g. fluorescence at depth or SPAR at
    # night) have windows without any variation. Never use a standard
    # deviation below the value step, otherwise a single step counts as an
    # outlier. The smallest changes between neighbouring scans are one step;
    # the 10th percentile instead of the smallest change ignores a few
    # values off the step grid.
    changes = np.abs(np.diff(data[~np.isnan(data)]))
    changes = changes[changes > 0]
    if changes.size > 0:
        minstd = max(minstd, np.percentile(changes, 10))
    else:
        # A signal that never changes has no outliers. Without this, rounding
        # in the running statistics flags most of its values.
        return data.copy(), np.zeros_like(data, dtype=bool)

    # Missing values and scans flagged by an earlier parameter don't enter
    # the statistics.
    good = ~np.isnan(data)
    if flag.size > 0:
        good &= ~np.asarray(flag, dtype=bool)

    def running_mean_std(
        data: np.ndarray, good: np.ndarray, window_size: int
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Running mean and standard deviation over the good scans only."""

        def window_sum(x: np.ndarray) -> np.ndarray:
            """Sum over the window around each scan, cut at the cast ends."""
            full = np.convolve(x, np.ones(window_size))
            return full[(window_size - 1) // 2 :][: len(x)]

        values = np.where(good, data, 0.0)
        count = window_sum(good.astype(float))
        total = window_sum(values)
        total_sq = window_sum(values**2)
        # windows without good scans give NaN, which flags nothing
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = total / count
            var = total_sq / count - mean**2
        return mean, np.sqrt(np.maximum(var, 0))

    def flag_bad_points(
        x: np.ndarray,
        mean: np.ndarray,
        std: np.ndarray,
        threshold: float,
        min_std: float,
    ) -> np.ndarray:
        """Apply mean and standard deviation to find outliers."""
        std = np.abs(std)
        if len(std) > 100:
            sorted_std = np.sort(std)
            low_limit = sorted_std[len(std) // 100]
            std = np.maximum(std, low_limit)
        std = np.maximum(std, min_std)
        return np.abs(x - mean) > threshold * std

    total_bad_mask = np.zeros_like(data, dtype=bool)
    threshold = std1

    while True:
        # outliers found so far leave the statistics as well
        mean, std = running_mean_std(data, good & ~total_bad_mask, window_size)
        bad_mask = flag_bad_points(data, mean, std, threshold, minstd)
        new_bad_mask = bad_mask & ~total_bad_mask

        if not np.any(new_bad_mask):
            break

        total_bad_mask |= new_bad_mask
        # switch to second threshold after first iteration
        threshold = std2

    data_geomar = data.copy()
    data_geomar[total_bad_mask] = np.nan

    flag_geomar = np.zeros_like(data, dtype=bool)
    flag_geomar[total_bad_mask] = True

    return data_geomar, flag_geomar
