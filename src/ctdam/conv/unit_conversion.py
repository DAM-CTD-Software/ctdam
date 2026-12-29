import gsw
import numpy as np

# The oxygen conversions between volume and mass units take as
# potential_density the potential density anomaly sigma_theta (about
# 25 kg/m^3 in the open ocean), not the full density (about 1025 kg/m^3).

# umol of oxygen in one ml of oxygen gas
UMOL_PER_ML = 44.66


def oxygen_to_umolperkg(
    data: np.ndarray,
    unit: str,
    practical_salinity: np.ndarray,
    temperature: np.ndarray,
    pressure: np.ndarray,
    position: tuple | None = None,
) -> np.ndarray:
    """
    Convert oxygen in ml/l or umol/l to umol/kg.

    The potential density comes from salinity, temperature and pressure of
    the same scans. position is (latitude, longitude); a missing position is
    taken as 0. It only shifts absolute salinity, which changes oxygen by a
    few hundredths of a umol/kg.
    """
    latitude, longitude = position or (None, None)
    potential_density = get_potential_density(
        practical_salinity=practical_salinity,
        temperature=temperature,
        pressure=pressure,
        longitude=longitude or 0,
        latitude=latitude or 0,
    )
    if unit == "ml/l":
        data = oxygen_mlperl_to_umolperl(data)
    elif unit != "umol/l":
        raise ValueError(f"Unknown oxygen unit {unit}, use ml/l or umol/l")
    return oxygen_umolperl_to_umolperkg(data, potential_density)


def oxygen_mlperl_to_umolperkg(
    data: np.ndarray,
    potential_density: np.ndarray,
) -> np.ndarray:
    return oxygen_umolperl_to_umolperkg(
        oxygen_mlperl_to_umolperl(data), potential_density
    )


def oxygen_mlperl_to_umolperl(data: np.ndarray) -> np.ndarray:
    return data * UMOL_PER_ML


def oxygen_umolperl_to_mlperl(data: np.ndarray) -> np.ndarray:
    return data / UMOL_PER_ML


def oxygen_umolperkg_to_umolperl(
    data: np.ndarray,
    potential_density: np.ndarray,
) -> np.ndarray:
    return data * (potential_density + 1000) / 1000


def oxygen_umolperl_to_umolperkg(
    data: np.ndarray,
    potential_density: np.ndarray,
) -> np.ndarray:
    return data * 1000 / (potential_density + 1000)


def get_potential_density(
    practical_salinity: np.ndarray,
    temperature: np.ndarray,
    pressure: np.ndarray,
    longitude: np.ndarray,
    latitude: np.ndarray,
) -> np.ndarray:
    absolute_salinity = gsw.SA_from_SP(
        SP=practical_salinity,
        p=pressure,
        lon=longitude,
        lat=latitude,
    )
    conservative_temperature = gsw.conversions.CT_from_t(
        SA=absolute_salinity,
        t=temperature,
        p=pressure,
    )
    return gsw.density.sigma0(
        SA=absolute_salinity,
        CT=conservative_temperature,
    )
