import numpy as np
import pandas as pd
import pytest
from conftest import cnv_path
from munch import Munch
from numpy.testing import assert_allclose

from ctdam.conv import raw_conversion
from ctdam.conv.pressure_rating import guess_pressure_rating
from ctdam.conv.unit_conversion import (
    get_potential_density,
    oxygen_mlperl_to_umolperl,
    oxygen_to_umolperkg,
    oxygen_umolperkg_to_umolperl,
    oxygen_umolperl_to_mlperl,
)
from ctdam.parser.seabird_data_files import CnvFile


def test_user_polynomial_conversion():
    voltage = np.array([0.0, 1.0, 2.0])
    cfgp = pd.Series(
        {
            "cal": Munch(
                A0="1.0",
                A1="2.0",
                A2="3.0",
                A3="4.0",
            )
        }
    )

    expected = np.array([1.0, 10.0, 49.0])
    actual = raw_conversion.userpolynomial(voltage, cfgp)

    assert_allclose(actual, expected)


def test_guess_pressure_rating():
    # From EMB379_000-00_SF_0001.XMLCON sensor 0853
    calibration = {
        "C1": -1.544512e004,
        "C2": 4.633850e-003,
        "C3": 3.812460e-003,
        "D1": 4.741300e-002,
        "D2": 0.000000e000,
        "T1": 3.017247e001,
        "T2": -2.347700e-004,
        "T3": 3.247000e-006,
        "T4": 3.849310e-009,
        "T5": 0.000000e000,
        "AD590M": 1.283640e-002,
        "AD590B": -9.854378e000,
        "Slope": 1.00000000,
        "Offset": 0.00000,
    }

    assert guess_pressure_rating(calibration) == 3000


@pytest.mark.parametrize(
    "file_path", sorted(cnv_path.glob("*.cnv")), ids=lambda p: p.name
)
def test_oxygen_unit_conversions_match_seabird(file_path):
    """Compare against the oxygen that Sea-Bird wrote in ml/l and umol/kg.
    Files that were binned or processed after deriving oxygen differ by up to
    0.2 %, the unprocessed ones by less than 0.01 %. Using in-situ instead of
    potential density gives up to 0.7 % on the deeper casts."""
    cnv = CnvFile(file_path)
    if not {"sbeox0ML/L", "sbox0Mm/Kg"} <= cnv.data.keys():
        pytest.skip("No Sea-Bird oxygen in both ml/l and umol/kg.")
    ml_per_l = np.asarray(cnv.data["sbeox0ML/L"], dtype=float)
    umol_per_kg = np.asarray(cnv.data["sbox0Mm/Kg"], dtype=float)
    umol_per_l = ml_per_l * 44.66

    assert_allclose(oxygen_mlperl_to_umolperl(ml_per_l), umol_per_l)
    assert_allclose(oxygen_umolperl_to_mlperl(umol_per_l), ml_per_l)
    # the conversion every reader uses, from both volume units
    for data, unit in ((ml_per_l, "ml/l"), (umol_per_l, "umol/l")):
        assert_allclose(
            oxygen_to_umolperkg(
                data,
                unit,
                practical_salinity=cnv.data["sal00"],
                temperature=cnv.data["t090C"],
                pressure=cnv.data["prDM"],
                position=cnv.start_position,
            ),
            umol_per_kg,
            rtol=2.5e-3,
        )
    # and back
    sigma_theta = get_potential_density(
        practical_salinity=cnv.data["sal00"],
        temperature=cnv.data["t090C"],
        pressure=cnv.data["prDM"],
        longitude=cnv.start_position[1],
        latitude=cnv.start_position[0],
    )
    assert_allclose(
        oxygen_umolperkg_to_umolperl(umol_per_kg, sigma_theta),
        umol_per_l,
        rtol=2.5e-3,
    )
