from math import floor

import gsw
import numpy as np
import pandas as pd
from scipy import stats

from ctdam.conv.calculations import bridge_gaps, savgol
from ctdam.conv.unit_conversion import oxygen_to_umolperkg

# Air pressure in dbar (14.7 psi, 1013.53 hPa) that the conversion subtracts
# from the absolute pressure to get sea pressure, as Sea-Bird does.
ATMOSPHERIC_PRESSURE = 10.1353


def calculate_oxsol(temp, salinity):
    """
    Calculate oxygen solubility using Garcia and Gordon (1992).
    Returns oxygen solubility in ml/L.
    """
    T_scaled = np.log((298.15 - temp) / (273.15 + temp))

    # Garcia and Gordon (1992) coefficients
    A0 = 2.00907
    A1 = 3.22014
    A2 = 4.05010
    A3 = 4.94457
    A4 = -0.256847
    A5 = 3.88767
    B0 = -0.00624523
    B1 = -0.00737614
    B2 = -0.0103410
    B3 = -0.00817083
    C0 = -0.000000488682

    oxsol = np.exp(
        A0
        + A1 * T_scaled
        + A2 * T_scaled**2
        + A3 * T_scaled**3
        + A4 * T_scaled**4
        + A5 * T_scaled**5
        + salinity * (B0 + B1 * T_scaled + B2 * T_scaled**2 + B3 * T_scaled**3)
        + C0 * salinity**2
    )

    return oxsol


def pressure(
    data: np.ndarray,
    cfgp: pd.Series,
    sensor_temperature: np.ndarray,
) -> np.ndarray:

    pcal = cfgp["cal"]

    psi_to_dbar = 0.689476

    Td = float(pcal.AD590M) * sensor_temperature + float(pcal.AD590B)

    c = float(pcal.C1) + Td * (float(pcal.C2) + Td * float(pcal.C3))

    d = float(pcal.D1) + Td * float(pcal.D2)

    t0 = float(pcal.T1) + Td * (
        float(pcal.T2)
        + Td * (float(pcal.T3) + Td * (float(pcal.T4) + Td * float(pcal.T5)))
    )

    t0f = 1e-6 * t0 * data
    factor = 1.0 - t0f**2

    pressure_absolute = psi_to_dbar * c * factor * (1.0 - d * factor)

    pressure_absolute = float(pcal.Slope) * pressure_absolute + float(
        pcal.Offset
    )

    return pressure_absolute - ATMOSPHERIC_PRESSURE


def temperature(data: np.ndarray, cfgp: pd.Series):
    """Calculate  temperature given frequency and
    temperature calibration structure tcal
    D. Rudnick 01/06/05"""
    tcal = cfgp.cal
    logf0f = np.log(float(tcal.F0) / data)
    temp = (
        1
        / (
            float(tcal.G)
            + logf0f
            * (
                float(tcal.H)
                + logf0f * (float(tcal.I) + logf0f * float(tcal.J))
            )
        )
    ) - 273.15
    # correct via custom slope and offset
    temp = float(tcal.Slope) * temp + float(tcal.Offset)
    return temp


def conductivity(
    data: np.ndarray,
    cfgp: pd.Series,
    temperature: np.ndarray,
    pressure: np.ndarray,
):
    """Calculates conductivity given frequency, temperature,
    pressure and conductivity calibration structure ccal.
    D. Rudnick 01/06/05"""

    ccal = cfgp["cal"].Coefficients[1]

    ff = data / 1000.0

    g = float(ccal.G)
    h = float(ccal.H)
    i = float(ccal.I)
    j = float(ccal.J)
    ctcor = float(ccal.CTcor)
    cpcor = float(ccal.CPcor)

    conductivity = (g + ff**2 * (h + ff * (i + ff * j))) / (
        1.0 + ctcor * temperature + cpcor * pressure
    )

    # correct via custom slope and offset
    conductivity = float(cfgp["cal"].Slope) * conductivity + float(
        cfgp["cal"].Offset
    )
    return conductivity


def salinity(
    conductivity: np.ndarray,
    temperature: np.ndarray,
    pressure: np.ndarray,
) -> np.ndarray:
    """ """

    practical_salinity = gsw.SP_from_C(
        conductivity,
        temperature,
        pressure,
    )

    return practical_salinity


KELVIN_OFFSET_0C = 273.15


def convert_sbe43_oxygen(
    voltage: np.ndarray,
    temperature: np.ndarray,
    pressure: np.ndarray,
    salinity: np.ndarray,
    cal,
    apply_tau_correction: bool = True,
    apply_hysteresis_correction: bool = True,
    window_size: float = 2.0,
    sample_interval: float = 1.0,
) -> np.ndarray:
    """Convert SBE43 voltage to oxygen in ml/L."""

    # XMLCON calibration coefficients
    soc = float(cal.Soc)
    v_offset = float(cal.offset)

    a = float(cal.A)
    b = float(cal.B)
    c = float(cal.C)
    e = float(cal.E)

    tau_20 = float(cal.Tau20)
    d1 = float(cal.D1)
    d2 = float(cal.D2)

    h1 = float(cal.H1)
    h2 = float(cal.H2)
    h3 = float(cal.H3)

    # Tau correction

    dvdt_values = np.zeros(
        len(voltage),
        dtype=float,
    )

    if apply_tau_correction:
        # linear regression slope over window_size seconds
        dvdt_values = savgol(voltage, sample_interval, window_size, deriv=1)
        # as in the old ParameterMapping, no dV/dt at the profile ends
        scans_per_side = floor(window_size / 2 / sample_interval)
        dvdt_values[:scans_per_side] = 0
        dvdt_values[len(voltage) - scans_per_side :] = 0

    # Hysteresis correction, Application Note 64-3: the previous corrected
    # voltage in the first term, the previous measured one in the second.
    # The sensor keeps its memory through time gaps in the data, so the
    # correction runs through them on bridged values; gap scans stay NaN.
    missing = np.isnan(np.asarray(voltage, dtype=float))
    measured_voltage = bridge_gaps(np.asarray(voltage, dtype=float))
    bridged_pressure = bridge_gaps(np.asarray(pressure, dtype=float))
    corrected_voltage = measured_voltage.copy()

    if apply_hysteresis_correction:
        c_hyst = np.exp(-sample_interval / h3)
        for i in range(1, len(corrected_voltage)):
            d = 1.0 + h1 * (np.exp(bridged_pressure[i] / h2) - 1.0)
            ox_volts = measured_voltage[i] + v_offset
            previous_ox_volts = measured_voltage[i - 1] + v_offset
            previous_new_volts = corrected_voltage[i - 1] + v_offset

            ox_volts_new = (
                (ox_volts + previous_new_volts * c_hyst * d)
                - (previous_ox_volts * c_hyst)
            ) / d

            corrected_voltage[i] = ox_volts_new - v_offset

    corrected_voltage[missing] = np.nan

    return _convert_sbe43_oxygen(
        voltage=corrected_voltage,
        temperature=temperature,
        pressure=pressure,
        salinity=salinity,
        soc=soc,
        v_offset=v_offset,
        a=a,
        b=b,
        c=c,
        e=e,
        tau_20=tau_20,
        d1=d1,
        d2=d2,
        dvdt_value=dvdt_values,
    )


def _convert_sbe43_oxygen(
    voltage: np.ndarray,
    temperature: np.ndarray,
    pressure: np.ndarray,
    salinity: np.ndarray,
    soc: float,
    v_offset: float,
    a: float,
    b: float,
    c: float,
    e: float,
    tau_20: float,
    d1: float,
    d2: float,
    dvdt_value: np.ndarray,
) -> np.ndarray:
    """Convert SBE43 voltage to oxygen in ml/L."""

    solubility = calculate_oxsol(temperature, salinity)

    # Tau correction
    tau = (
        tau_20 * np.exp(d1 * pressure + d2 * (temperature - 20.0)) * dvdt_value
    )
    soc_term = soc * (voltage + v_offset + tau)
    temp_term = 1.0 + a * temperature + b * temperature**2 + c * temperature**3

    pressure_term = np.exp((e * pressure) / (temperature + KELVIN_OFFSET_0C))

    oxygen_ml_per_l = soc_term * solubility * temp_term * pressure_term

    return oxygen_ml_per_l


def oxygen(
    data: np.ndarray,
    cfgp: pd.Series,
    temperature: np.ndarray,
    salinity: np.ndarray,
    pressure: np.ndarray,
    use_tau_correction: bool = True,
    use_hysteresis_correction: bool = True,
) -> np.ndarray:

    ocal = cfgp["cal"]

    equation_index = (
        int(ocal.Use2007Equation)
        if hasattr(
            ocal,
            "Use2007Equation",
        )
        else 1
    )

    cal = ocal.CalibrationCoefficients[equation_index]

    sample_interval = 1.0 / 24.0

    oxygen_ml_per_l = convert_sbe43_oxygen(
        voltage=data,
        temperature=temperature,
        pressure=pressure,
        salinity=salinity,
        cal=cal,
        apply_tau_correction=(use_tau_correction),
        apply_hysteresis_correction=(use_hysteresis_correction),
        window_size=2.0,
        sample_interval=sample_interval,
    )

    # the position isn't known here and hardly matters for the conversion
    return oxygen_to_umolperkg(
        oxygen_ml_per_l,
        "ml/l",
        practical_salinity=salinity,
        temperature=temperature,
        pressure=pressure,
        position=(0, 0),
    )


def par_biosphericallicorchelsea(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Convert PAR voltage to PAR values."""

    cal = cfgp["cal"]

    multiplier = float(cal.Multiplier)
    b = float(cal.B)
    m = float(cal.M)
    calibration_constant = float(cal.CalibrationConstant)
    offset = float(cal.Offset)

    par_data = (
        multiplier * (1e9 * 10 ** ((data - b) / m)) / calibration_constant
    ) + offset

    return par_data


def altimeter(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Calculate altimeter distance from voltage."""

    cal = cfgp["cal"]

    scale_factor = float(cal.ScaleFactor)
    offset = float(cal.Offset)

    altitude = 300.0 * data / scale_factor + offset

    return altitude


def fluorescence(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Convert fluorescence voltage using XMLCON calibration."""

    cal = cfgp["cal"]

    scale_factor = float(cal.ScaleFactor)
    vblank = float(cal.Vblank)

    return scale_factor * (data - vblank)


def turbidity(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Convert turbidity voltage using XMLCON calibration."""

    cal = cfgp["cal"]

    scale_factor = float(cal.ScaleFactor)
    dark_voltage = float(cal.DarkVoltage)

    return scale_factor * (data - dark_voltage)


def fluorowetlabcdom(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Convert CDOM voltage using XMLCON calibration."""

    cal = cfgp["cal"]

    scale_factor = float(cal.ScaleFactor)
    vblank = float(cal.Vblank)

    return scale_factor * (data - vblank)


def spar(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Convert SPAR voltage using XMLCON calibration."""

    cal = cfgp["cal"]

    conversion_factor = float(cal.ConversionFactor)
    ratio_multiplier = float(cal.RatioMultiplier)

    return data * conversion_factor * ratio_multiplier


def userpolynomial(
    data: np.ndarray,
    cfgp: pd.Series,
) -> np.ndarray:
    """Apply a user polynomial using its XMLCON calibration coefficients."""

    cal = cfgp["cal"]

    return (
        float(cal.A0)
        + float(cal.A1) * data
        + float(cal.A2) * data**2
        + float(cal.A3) * data**3
    )
