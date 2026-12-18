import logging
import warnings
from pathlib import Path
from typing import Dict

import gsw
import numpy as np
import pandas as pd
import xarray as xr
from scipy import signal
from scipy.ndimage import convolve1d
from scipy.signal.windows import boxcar, triang

from ctdam import PARAMETER_MAPPING
from ctdam.conv.calculations import bridge_gaps, savgol
from ctdam.conv.cast_borders import get_downcast_end
from ctdam.conv.raw_conversion import calculate_oxsol
from ctdam.conv.unit_conversion import get_potential_density
from ctdam.exceptions import MissingParameterError, NoDataError
from ctdam.proc.module import Module

logger = logging.getLogger(__name__)


class LoopRemoval(Module):
    """
    Flags pressure loops caused by ship heave, and the wake of the CTD.

    A scan is flagged when

    - the CTD is too slow: its descent rate is below ``mean_speed_percent``
      of the mean descent rate over ``mean_window`` seconds (after the
      method of Dr. Jens Faber, IOW),
    - or it measures water that was already sampled: the pressure, smoothed
      over 1 s, is not above its previous maximum minus ``delta`` (dbar),

    and for ``delay`` seconds after each flagged stretch, while the sensors
    are still in the water disturbed by the CTD.

    Down- and upcast are edited separately, split at the deepest point (see
    get_downcast_end). The upcast is edited like a downcast with pressure
    and descent rate negated, so the ascent rate and the pressure minimum
    take their place. A part shorter than ``mean_window`` is flagged
    completely. Uses the descent rate calculated on parsing.
    """

    synonyms = ["deloop", "loopedit"]

    def __init__(self) -> None:
        super().__init__()

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        default_values: dict = {
            "delta": 0.05,
            "mean_speed_percent": 20,
            "mean_window": 10,
            "delay": 2,
        },
    ) -> xr.Dataset:
        return super().__call__(ds, arguments, default_values)

    def transformation(self) -> bool:
        for parameter in ("pressure", "descent_rate"):
            if not self._check_parameter_existence(parameter):
                raise MissingParameterError(self.name, parameter)
        self.check_whether_working_on_binned_data()
        for removed in ("use_jens", "method"):
            if removed in self.arguments:
                raise ValueError(
                    f"LoopRemoval has no option '{removed}' anymore, it "
                    "always combines the descent rate and pressure checks."
                )

        pressure = self.ds.pressure.values
        descent_rate = self.ds.descent_rate.values
        sample_interval = 1 / self.sample_rate
        bottom = get_downcast_end(pressure, sample_interval) + 1
        down = self.loop_flags(
            pressure[:bottom],
            descent_rate[:bottom],
            sample_interval,
            **self.arguments,
        )
        # the upcast seen as a downcast
        up = self.loop_flags(
            -pressure[bottom:],
            -descent_rate[bottom:],
            sample_interval,
            **self.arguments,
        )
        self.handle_new_flags(np.concatenate([down, up]))
        return True

    @staticmethod
    def loop_flags(
        pressure: np.ndarray,
        descent_rate: np.ndarray,
        sample_interval: float,
        delta: float = 0.05,
        mean_speed_percent: float = 20,
        mean_window: float = 10,
        delay: float = 2,
    ) -> np.ndarray:
        """
        Flags of loops and the wake of the CTD, see LoopRemoval.

        Parameters
        ----------
        pressure: np.ndarray
            Pressure, in dbar
        descent_rate: np.ndarray
            Descent rate, positive downwards
        sample_interval: float
            Time between two scans, in seconds
        delta: float
            Pressure decrease that still counts as noise, in dbar
        mean_speed_percent: float
            Percentage of the mean descent rate below which the CTD is too
            slow
        mean_window: float
            Window of the mean descent rate, in seconds
        delay: float
            Seconds to flag after each flagged stretch

        Returns
        -------
        A boolean array, True for flagged scans.
        """
        # too short for the mean descent rate, e.g. the few scans after the
        # bottom in a file that ends there
        if pressure.size <= round(mean_window / sample_interval):
            return np.ones(pressure.size, dtype=bool)
        # pressure noise at 24 Hz exceeds the descent per scan, so check
        # reversals on smoothed pressure
        smooth_pressure = savgol(pressure, sample_interval, 1)
        previous_max = np.fmax.accumulate(np.r_[-np.inf, smooth_pressure[:-1]])
        reversal = smooth_pressure <= previous_max - delta

        mean_rate = savgol(descent_rate, sample_interval, mean_window)
        too_slow = descent_rate < mean_rate * mean_speed_percent / 100

        # flag a scan if any scan in the previous `delay` seconds is flagged
        flags = reversal | too_slow
        wake = int(round(delay / sample_interval)) + 1
        return np.convolve(flags, np.ones(wake))[: flags.size] > 0


class AlignCTD(Module):
    """
    Align the given parameter columns.

    Like Sea-Bird's Align CTD, a positive value in seconds advances the
    parameter: each scan gets the value measured that many seconds later.
    Advances are rounded to whole scans; the last scans become NaN.
    """

    synonyms = ["align"]

    def __init__(self) -> None:
        super().__init__()

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        default_values: dict = {"oxygen": 3},
    ) -> xr.Dataset:
        return super().__call__(ds, arguments, default_values)

    def transformation(self) -> bool:
        self.check_whether_working_on_binned_data()
        return_value = True
        for parameter in self.arguments:
            if not self._check_parameter_existence(parameter):
                raise MissingParameterError(self.name, parameter)
        for name, seconds in self.arguments.items():
            scans = int(round(seconds * self.ds.access.sample_rate))
            self.ds[name] = self.ds[name].shift(scan=-scans)
        return return_value


class WFilter(Module):
    """Apply a signal processing filter to certain data columns."""

    synonyms = ["despike", "smooth"]

    def __init__(self) -> None:
        super().__init__()

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        default_values: dict = {
            "pressure": {
                "window_type": "gaussian",
                "window_width": 21,
                "half_width": 0.415,
                "offset": 0,
            },
            "temperature": {
                "window_type": "gaussian",
                "window_width": 25,
                "half_width": 0.5,
                "offset": 0,
            },
            "conductivity": {
                "window_type": "gaussian",
                "window_width": 25,
                "half_width": 0.5,
                "offset": 0,
            },
            "salinity": {
                "window_type": "gaussian",
                "window_width": 25,
                "half_width": 0.5,
                "offset": 0,
            },
            "oxygen": {
                "window_type": "gaussian",
                "window_width": 49,
                "half_width": 1,
                "offset": 0,
            },
            "fluorescence": {
                "window_type": "median",
                "window_width": 5,
                "half_width": 1,
                "offset": 0,
            },
            "turbidity": {
                "window_type": "median",
                "window_width": 5,
                "half_width": 1,
                "offset": 0,
            },
            "par_biosphericallicorchelsea": {
                "window_type": "median",
                "window_width": 5,
                "half_width": 1,
                "offset": 0,
            },
            "spar": {
                "window_type": "median",
                "window_width": 5,
                "half_width": 1,
                "offset": 0,
            },
            "flow_meter": {
                "window_type": "median",
                "window_width": 5,
                "half_width": 1,
                "offset": 0,
            },
        },
    ) -> xr.Dataset:
        self.default_values = default_values
        return super().__call__(ds, arguments)

    def transformation(self) -> bool:
        """
        Calls window_filter method and handles argument display.

        Returns
        -------
        A boolean to indicate the success of the operation.
        """
        general_kwargs = {
            "sample_interval": 1 / self.sample_rate,
            "flag_value": self.bad_flag,
        }
        # sanitize user input: "Turb idity" -> "turbidity"
        user_arguments = {
            key.replace(" ", "").lower(): value
            for key, value in self.arguments.items()
        }
        for key in self.arguments:
            if key.replace(" ", "").lower() not in self.ds.data_vars:
                logger.info(
                    f"WFilter: no variable {key!r} in the data, "
                    "setting ignored"
                )
        new_arguments = {}
        for param, da in self.ds.data_vars.items():
            specific_kwargs = self.default_values.get(param, {})
            if param in user_arguments:
                # start from the parameter's defaults, or SPAR's if it has
                # none, so the user does not need to set all 4 values
                base = self.default_values.get(
                    param, self.default_values["spar"]
                )
                specific_kwargs = {**base, **user_arguments[param]}
                specific_kwargs["window_type"] = specific_kwargs[
                    "window_type"
                ].lower()
            if specific_kwargs:
                # handle dual-sensor case
                if "sensor" in da.dims:
                    for i in [0, 1]:
                        with warnings.catch_warnings(action="ignore"):
                            self.ds[param].values[:, i] = self.window_filter(
                                data_in=self.ds[param].values[:, i],
                                **general_kwargs,
                                **specific_kwargs,
                            )

                else:
                    with warnings.catch_warnings(action="ignore"):
                        self.ds[param].values = self.window_filter(
                            data_in=self.ds[param].values,
                            **general_kwargs,
                            **specific_kwargs,
                        )
                new_arguments[param] = ", ".join(
                    [str(value) for value in specific_kwargs.values()]
                )

        self.arguments = new_arguments

        return True

    def window_filter(
        self,
        data_in: np.ndarray,
        window_type: str,
        window_width: int,
        sample_interval: float,
        half_width: float = 1.0,
        offset: float = 0.0,
        flag_value: float = -9.99e-29,
    ) -> np.ndarray:
        """
        Filters a dataset by convolving it with an array of weights.

        The available window filter types are boxcar, cosine, triangle,
        gaussian, and median. Refer to the SeaSoft data processing manual
        version 7.26.8, page 108.

        Parameters
        ----------
        data_in: np.ndarray
            Data to be filtered.
        flags: np.ndarray
            Flagged data defined by loop edit.
        window_type: str
            The filter type (boxcar, cosine, triangle, gaussian, or median).
        window_width: int
            Width of the window filter, in scans. Even widths are
            increased by one.
        sample_interval: float
            Sample interval of the dataset.
        half_width: float
            Width of the Gaussian curve. (Default value = 1.0)
        offset: float
            Shifts the center point of the Gaussian. (Default value = 0.0)
        exclude_flags: bool
            Exclude flagged values from the dataset. (Default value = False)
        flag_value: float
            The flag value in flags. (Default value = -9.99e-29)

        Returns
        -------
        A numpy array of the convolution of data_in and the window filter.
        """
        # Convert flags to NaN for processing
        data = np.where(data_in == flag_value, np.nan, data_in)

        # an odd width centres the window exactly on each scan
        if window_width % 2 == 0:
            window_width += 1

        # Define the window filter
        window_start = -(window_width - 1) // 2
        window_end = (window_width - 1) // 2 + 1

        if window_type == "boxcar":
            window = boxcar(window_width)
        elif window_type == "cosine":
            n = np.arange(window_start, window_end)
            window = np.cos((n * np.pi) / (window_width + 1))
        elif window_type == "triangle":
            window = triang(window_width)
        elif window_type == "gaussian":
            phase = offset / sample_interval
            scale = np.log(2) * (2 * sample_interval / half_width) ** 2
            n = np.arange(window_start, window_end)
            window = np.exp(-((n - phase) ** 2) * scale)
        elif window_type == "median":
            pass
        else:
            logger.warning(
                f"No known window_type: {window_type}. Skipping wfilter."
            )
            return data

        padding_size = window_width

        # Pad with the edge values against boundary effects, NaN stay NaN
        data_padded = np.pad(data, padding_size, mode="edge")
        missing = np.isnan(data_padded)

        if window_type == "median":
            # For median, use a sliding window approach (no direct vectorization)
            # centred on each scan, so the data is not shifted in time
            start = padding_size - window_width // 2
            data_out = np.array(
                [
                    np.nanmedian(
                        data_padded[start + i : start + i + window_width]
                    )
                    for i in range(len(data))
                ]
            )
        else:
            # Weighted mean of the valid values inside the window, centred on
            # each scan: NaN get no weight and the other weights are
            # renormalised (as in Sea-Bird's window filter), so NaN don't pull
            # their neighbours towards 0
            weighted_sum = convolve1d(
                np.where(missing, 0, data_padded), window, mode="constant"
            )
            sum_of_weights = convolve1d(
                (~missing).astype(float), window, mode="constant"
            )
            data_out = (weighted_sum / sum_of_weights)[
                padding_size:-padding_size
            ]

        # gaps and bad values are left as they are, not filled
        return np.where(np.isnan(data), data_in, data_out)


class CellTM(Module):
    """
    Fix cell thermal mass errors of the conductivity sensors.

    The glass of the conductivity cell stores heat: after a temperature
    change, the water inside the cell is warmer or colder than the water
    outside for some seconds. Following Morison et al. (1994), this
    temperature difference is estimated with Sea-Bird's recursive filter,
    with the amplitude alpha and the time constant tau. The conductivity is
    corrected to the one that gives the salinity of the water inside the
    cell at the measured temperature. Sea-Bird corrects the conductivity
    with a fixed dC/dT, which is only right for a salinity of about 35 and
    overcorrects brackish water (4 times at a salinity of 7). The salinity
    of every conductivity sensor and the SBE43 oxygen are recomputed with
    the corrected conductivity.

    Morison, J., R. Andersen, N. Larson, E. D'Asaro, and T. Boyd, 1994: The
    correction for thermal-lag effects in Sea-Bird CTD data. J. Atmos.
    Oceanic Technol., 11, 1151-1164.
    """

    def __init__(self) -> None:
        super().__init__()

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        # Sea-Bird's alpha and tau (time constant in s, '1/beta' in SeaSoft)
        default_mapping: dict = {
            "sbe9": (0.03, 7.0),
            "sbe19": (0.04, 8.0),
        },
    ) -> xr.Dataset:
        self.cell_tm_param_mapping = default_mapping
        return super().__call__(ds, arguments)

    def cell_thermal_mass(
        self,
        temperature: np.ndarray,
        conductivity: np.ndarray,
        pressure: np.ndarray,
        amplitude: float,
        time_constant: float,
        sample_interval: float,
    ) -> np.ndarray:
        """
        Remove the cell thermal mass error from the conductivity.

        Parameters
        ----------
        temperature: np.ndarray
            Temperature, in degrees C.
        conductivity: np.ndarray
            Conductivity, in mS/cm.
        pressure: np.ndarray
            Pressure, in dbar.
        amplitude: float
            Amplitude of the thermal anomaly (alpha).
        time_constant: float
            Time constant of the thermal anomaly (tau), in seconds.
        sample_interval: float
            Time between two samples, in seconds.

        Returns
        -------
        The corrected conductivity, in mS/cm.
        """
        a = 2 * amplitude / (sample_interval / time_constant + 2)
        b = 1 - 2 * a / amplitude
        # how much warmer the water outside the cell is than inside
        temperature_change = np.diff(temperature, prepend=temperature[0])
        cell_lag = signal.lfilter(b=[a, 0], a=[1, b], x=temperature_change)
        salinity = gsw.SP_from_C(
            conductivity, temperature - cell_lag, pressure
        )
        return gsw.C_from_SP(salinity, temperature, pressure)

    def transformation(self) -> bool:
        """
        Correct the conductivity of each sensor strand.

        Returns
        -------
        A boolean to indicate the success of the operation.
        """
        self.check_whether_working_on_binned_data()
        if not self._check_parameter_existence("pressure"):
            raise MissingParameterError(self.name, "pressure")
        if "beta" in self.arguments:
            raise ValueError(
                "CellTM has no option 'beta' anymore, use 'tau', the time "
                "constant in seconds ('1/beta' in SeaSoft, e.g. 7)."
            )
        if "alpha" in self.arguments and "tau" in self.arguments:
            self.alpha = self.arguments["alpha"]
            self.tau = self.arguments["tau"]
        else:
            instrument = self.ds.attrs.get("instrument_metadata", "")
            instrument = instrument.split("\n")[0]
            known = [
                key
                for key in self.cell_tm_param_mapping
                if key in instrument.lower().replace(" ", "")
            ]
            if not known:
                logger.error(
                    f"No cell thermal mass parameters for the instrument "
                    f"'{instrument}', no correction applied. Pass 'alpha' "
                    "and 'tau' to correct it anyway."
                )
                return False
            self.alpha, self.tau = self.cell_tm_param_mapping[known[0]]
            self.arguments["alpha"] = self.alpha
            self.arguments["tau"] = self.tau
        pressure = bridge_gaps(self.ds.pressure.values)
        salinities = []
        for index, strand in enumerate(
            [self.ds.access.sensor_strand(number) for number in [1, 2]]
        ):
            if not "conductivity" in strand:
                continue
            # check availability of temperature in this sensor strand
            if not "temperature" in strand:
                continue
            # a single conductivity sensor belongs to the primary strand
            if index > 0 and "sensor" not in self.ds.conductivity.dims:
                continue

            # gsw works with mS/cm
            unit = strand.conductivity.units
            if unit == "mS/cm":
                factor = 1
            elif unit == "S/m":
                factor = 10
            else:
                logger.error(f"Unknown conductivity unit {unit}. Aborting.")
                return False
            conductivity = strand.conductivity.values
            conductivity = factor * np.where(
                conductivity == self.bad_flag, np.nan, conductivity
            )
            temperature = strand.temperature.values
            corrected_conductivity = self.cell_thermal_mass(
                # the recursive filter can't handle NaN: they would spread to
                # all later scans, so bridge the temperature gaps linearly
                temperature=bridge_gaps(temperature),
                conductivity=conductivity,
                pressure=pressure,
                amplitude=self.alpha,
                time_constant=self.tau,
                sample_interval=1 / self.sample_rate,
            )
            new_values = {"conductivity": corrected_conductivity / factor}

            # recompute what depends on the conductivity
            salinity = gsw.SP_from_C(
                corrected_conductivity, temperature, pressure
            )
            salinities.append(salinity)
            if self.has_sbe43_oxygen(index):
                # SBE43 oxygen depends on salinity through the oxygen
                # solubility and, in umol/kg, the potential density (the
                # position hardly matters for the ratio of densities)
                old_salinity = gsw.SP_from_C(
                    conductivity, temperature, pressure
                )
                old_density = get_potential_density(
                    old_salinity, temperature, pressure, 0, 0
                )
                density = get_potential_density(
                    salinity, temperature, pressure, 0, 0
                )
                ratio = (
                    calculate_oxsol(temperature, salinity)
                    / calculate_oxsol(temperature, old_salinity)
                    * (old_density + 1000)
                    / (density + 1000)
                )
                oxygen = strand.oxygen.values
                # unchanged where it is flagged bad or a salinity is missing
                unchanged = (oxygen == self.bad_flag) | np.isnan(ratio)
                new_values["oxygen"] = np.where(
                    unchanged, oxygen, oxygen * ratio
                )

            # write only now, the arrays of the strand are views of the
            # dataset's arrays
            for name, values in new_values.items():
                if "sensor" in self.ds[name].dims:
                    self.ds[name].data[:, index] = values
                else:
                    self.ds[name].data[:] = values

        if not salinities:
            return True
        # every conductivity sensor gets its salinity, also where the data
        # had no salinity or only one for two conductivity sensors
        salinity = np.stack(salinities, axis=-1).reshape(
            self.ds.conductivity.shape
        )
        if "salinity" in self.ds and self.ds.salinity.shape == salinity.shape:
            self.ds.salinity.data[:] = salinity
        else:
            self.ds = self.ds.drop_vars(
                ["salinity", "salinity_qc"], errors="ignore"
            )
            for values in salinities:
                self.ds.add.parameter("salinity", values)

        return True

    def has_sbe43_oxygen(self, index: int) -> bool:
        """
        Whether the sensor strand with this index has SBE43 oxygen. Oxygen
        sensors belong to the strand with the same index, a single one to
        the primary strand.
        """
        if "oxygen" not in self.ds:
            return False
        if "sensor" not in self.ds.oxygen.dims and index > 0:
            return False
        models = self.ds.oxygen.attrs.get("sensor_model", [])
        return len(models) > index and models[index] == "SBE43"


class BinAvg(Module):
    """
    Bin data points in pressure or time bins.

    Down- and upcast are binned separately, split at the deepest point of
    the bin variable (see get_downcast_end). cast_type "down" (default)
    bins the downcast, "up" the upcast from the bottom up, and "full" the
    downcast followed by the upcast, with the bottom bin only once, e.g. a
    pressure of 1 2 3 2 1.
    """

    synonyms = ["bin", "binning"]

    def __init__(self) -> None:
        super().__init__()

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        default_values: dict = {
            "bin_variable": "pressure",
            "bin_size": 1,
            "cast_type": "down",
            "remove_bad_flagged_data": True,
            "check_surface_bin": True,
        },
    ) -> xr.Dataset:
        return super().__call__(ds, arguments, default_values)

    def transformation(self) -> bool:
        self.check_whether_working_on_binned_data()
        bin_variable = self.arguments["bin_variable"]
        bin_size = self.arguments["bin_size"]
        cast_type = self.arguments["cast_type"]
        if bin_variable not in self.ds.variables:
            raise MissingParameterError(self.name, bin_variable)
        unit = PARAMETER_MAPPING[bin_variable]["cf"]["unit"]
        # binned data has no flag variable to write the flags back to
        self.flags = []
        if self.arguments["check_surface_bin"]:
            self.arguments["surface_bin_removed"] = False

        # the downcast end counts all scans, so split before dropping flagged
        down_end = get_downcast_end(
            self.ds[bin_variable].values, 1 / self.sample_rate
        )
        down = self.ds.isel(scan=slice(None, down_end + 1))
        up = self.ds.isel(scan=slice(down_end + 1, None))
        bottom_up = {bin_variable: slice(None, None, -1)}
        if cast_type == "down":
            ds = self.bin_cast(down)
        elif cast_type == "up":
            ds = self.bin_cast(up).isel(bottom_up)
        elif cast_type == "full":
            down = self.bin_cast(down)
            up = self.bin_cast(up)
            # the bottom bin only once, from the downcast
            shallower = up[bin_variable] < down[bin_variable].max()
            up = up.isel({bin_variable: shallower.values})
            ds = xr.concat([down, up.isel(bottom_up)], dim=bin_variable)
        else:
            raise ValueError(
                "BinAvg: cast_type must be 'down', 'up' or 'full', not "
                f"{cast_type!r}"
            )
        ds.attrs["sample_rate"] = f"{bin_size} {unit}"
        # reset quality flags
        for var in ds.data_vars:
            qc_flag = ds.qc._flag_var(var)
            if qc_flag:
                shape = (
                    (ds.access.size, 2)
                    if "sensor" in ds[var].dims
                    else (ds.access.size)
                )
                ds[qc_flag].data = np.zeros(shape, dtype="i1")
        ds.qc.qartod(tests=["gross_range_test"])
        self.ds = ds
        return True

    def bin_cast(self, ds: xr.Dataset) -> xr.Dataset:
        """Average one cast, down or up, in bins of the bin variable."""
        bin_variable = self.arguments["bin_variable"]
        bin_size = self.arguments["bin_size"]
        if self.arguments["remove_bad_flagged_data"]:
            ds = ds.where(ds["flag"] == 0.0, drop=True)
            ds.qc.remove_bad_data()
        # all scans flagged, e.g. a cast that is only a station hold, or all
        # values of the bin variable flagged bad
        if ds.access.size == 0 or ds[bin_variable].isnull().all():
            raise NoDataError(Path(self.ds.attrs["path_to_source_file"]))

        bin_coord = f"{bin_variable}_bins"
        # average the time per bin, like the other variables
        if "time" in ds.coords:
            ds = ds.reset_coords("time")
        ds[bin_coord] = np.round(ds[bin_variable] / bin_size) * bin_size
        ds = ds.set_coords(bin_coord)
        ds = ds.groupby(bin_coord).mean()
        drop_cols = [
            c
            for c in (bin_variable, f"{bin_variable}_qc", "flag")
            if c in ds.variables
        ]
        ds = ds.drop_vars(drop_cols)
        ds = ds.rename({bin_coord: bin_variable})

        # check top bin for crazy outliers
        if self.arguments["check_surface_bin"] and self.top_bin_outlier(
            ds.access.pandas_dataframe(cnv_compliant=True)
        ):
            ds = ds.isel({bin_variable: slice(1, None)})
            self.arguments["surface_bin_removed"] = True
        return ds

    def top_bin_outlier(
        self,
        df: pd.DataFrame,
        k: float = 3.0,
        min_bins: int = 5,
        min_rel_spread: float = 0.1,
    ) -> bool:
        if len(df) < min_bins:
            return False

        df = df.drop(
            [
                c
                for c in df.columns
                if not c.startswith(("temperature", "conductivity"))
            ],
            axis=1,
        )

        differences = df.diff()
        first = differences.iloc[1]
        ref = differences.iloc[2:]
        spread = np.maximum(ref.std(ddof=1), min_rel_spread * ref.mean().abs())
        mask = (first - ref.mean()).abs() > k * spread
        return mask.any()
