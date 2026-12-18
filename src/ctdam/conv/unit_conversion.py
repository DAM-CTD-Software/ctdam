import gsw
import numpy as np

# The oxygen conversions between volume and mass units take as
# potential_density the potential density anomaly sigma_theta (about
# 25 kg/m^3 in the open ocean), not the full density (about 1025 kg/m^3).


def oxygen_mlperl_to_umolperkg(
    data: np.ndarray,
    potential_density: np.ndarray,
) -> np.ndarray:
    return oxygen_umolperl_to_umolperkg(
        oxygen_mlperl_to_umolperl(data), potential_density
    )


def oxygen_mlperl_to_umolperl(data: np.ndarray) -> np.ndarray:
    factor = 44.66
    return data * factor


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
