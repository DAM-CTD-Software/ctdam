import logging

import xarray as xr

from ctdam.conv.raw_conversion import ATMOSPHERIC_PRESSURE
from ctdam.proc.module import Module

logger = logging.getLogger(__name__)


class AirPressureCorrection(Module):
    """
    Corrects water pressure by the given air pressure.

    Parameters
    ----------
    input: Path | str | CTDData | pd.DataFrame | np.ndarray
        The input CTD data
    arguments: dict
        The argument to run the module with
    output: str
        The output type
    output_name: str | None
        The output name
    """

    synonyms = ["aircorrection", "air_pressure", "air_correction"]

    def __init__(self) -> None:
        super().__init__()
        self.name = "airpressure"
        self.names = [*self.synonyms, self.name]

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
    ) -> xr.Dataset:
        return super().__call__(ds, arguments)

    def transformation(self) -> bool:
        """
        Base logic to correct pressure.

        Returns
        -------
        A boolean to indicate the success of the operation.
        """
        try:
            ctd_pressure = self.ds["pressure"].data
            air_pressure = float(
                self.ds.meta.custom["Air_Pressure"].replace("hPa", "")
            )
        except (KeyError, ValueError):
            return False

        # the conversion to sea pressure subtracted a fixed air pressure,
        # replace it by the one measured at the station (hPa to dbar)
        pressure_diff = round(air_pressure / 100 - ATMOSPHERIC_PRESSURE, 4)
        self.ds["pressure"].data = ctd_pressure - pressure_diff
        self.arguments["pressure_diff"] = f"{str(-pressure_diff)} dbar"

        return True
