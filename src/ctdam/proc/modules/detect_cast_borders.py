import logging

from ctdam.conv.cast_borders import get_cast_borders
from ctdam.exceptions import MissingParameterError
from ctdam.proc.module import Module

logger = logging.getLogger(__name__)


class CastBorders(Module):
    """
    Detect cast borders from pressure data.

    Crops the data to the downcast ("down"), the upcast ("up") or both
    ("full", default), without the soaking at the start, the stop at the
    bottom (for "down" and "up") and the last stop at the end. "none" only
    records the borders, without cropping.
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
            cast="full" if cast_type == "none" else cast_type,
            sample_interval=1 / self.sample_rate,
            **self.arguments,
        )

        # the part of the cast that was kept, "none" for no cut
        self.arguments = {**self.arguments, **borders, "cut": cast_type}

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

        if cast_type == "full":
            self._crop(
                borders["down_start"],
                borders["up_end"] + 1,
            )

        return True

    def _crop(self, start: int, end: int) -> None:
        self.ds = self.ds.isel(scan=slice(start, end))

        self.flags = self.flags[start:end]
