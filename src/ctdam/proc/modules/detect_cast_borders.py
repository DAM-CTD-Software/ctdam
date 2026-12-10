import logging

from ctdam.conv.cast_borders import get_cast_borders
from ctdam.exceptions import MissingParameterError
from ctdam.proc.module import Module

logger = logging.getLogger(__name__)


class CastBorders(Module):
    """
    Detect cast borders from pressure data.
    """

    synonyms = ["cast_borders", "cast_limits", "limits"]

    def __init__(self) -> None:
        super().__init__()

    def transformation(self) -> bool:
        # check, if cast borders already cut
        if [
            module
            for module in self.ds.meta.provenance.keys()
            if module in self.names
        ]:
            logger.warning("CastBorders already cut.")
            return False
        self.check_whether_working_on_binned_data()
        if not self._check_parameter_existence("pressure"):
            raise MissingParameterError(self.name, "pressure")

        pressure_parameter = self.arguments.pop(
            "pressure_parameter", "pressure"
        )
        cast_type = self.arguments.pop("cast_type", "full")

        pressure = self.ds[pressure_parameter].data

        borders = get_cast_borders(
            pressure=pressure,
            cast=cast_type,
            sample_interval=1 / self.sample_rate,
            **self.arguments,
        )

        self.arguments = {**self.arguments, **borders}

        if not self.arguments.pop("debug", False):
            self.arguments.pop("fd_minima", False)
            self.arguments.pop("sd_maxima", False)

        if cast_type == "down":
            self._crop(
                borders["down_start"],
                borders["down_end"] + 1,
            )

        if cast_type == "up":
            self._crop(
                borders["up_start"],
                borders["up_end"] + 1,
            )

        return True

    def _crop(self, start: int, end: int) -> None:
        self.ds = self.ds.isel(scan=slice(start, end))

        self.flags = self.flags[start:end]
