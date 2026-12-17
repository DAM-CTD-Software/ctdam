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

    A second run does not detect new borders, but applies the recorded ones.
    It can crop data that was not cut ("none") and narrow "full" to "down"
    or "up". Scans that were cut away are gone: for other parts, parse the
    file again.
    """

    synonyms = ["cast_borders", "cast_limits", "limits"]

    def __init__(self) -> None:
        super().__init__()

    def transformation(self) -> bool:
        self.check_whether_working_on_binned_data()
        if not self._check_parameter_existence("pressure"):
            raise MissingParameterError(self.name, "pressure")

        cast_type = self.arguments.pop("cast_type", "full")

        previous = self.ds.meta.provenance.get(self.name)
        if previous:
            # detecting new borders on data that was already cut goes wrong
            if "cut" not in previous or cast_type == "none":
                logger.warning("CastBorders already ran.")
                return False
            if self.arguments:
                logger.warning(
                    "CastBorders already ran, applying its borders and "
                    f"ignoring {', '.join(self.arguments)}."
                )
                self.arguments = {}
            borders = {
                key: int(previous[key])
                for key in ("down_start", "down_end", "up_start", "up_end")
            }
            kept = previous["cut"]
        else:
            pressure_parameter = self.arguments.pop(
                "pressure_parameter", "pressure"
            )
            borders = get_cast_borders(
                pressure=self.ds[pressure_parameter].data,
                cast="full" if cast_type == "none" else cast_type,
                sample_interval=1 / self.sample_rate,
                **self.arguments,
            )
            kept = "none"

        # the part of the cast that was kept, "none" for no cut
        self.arguments = {**self.arguments, **borders, "cut": cast_type}

        if not self.arguments.pop("debug", False):
            self.arguments.pop("fd_minima", False)
            self.arguments.pop("sd_maxima", False)

        if cast_type == "none":
            return True

        parts = {
            "down": (borders["down_start"], borders["down_end"]),
            "up": (borders["up_start"], borders["up_end"]),
            "full": (borders["down_start"], borders["up_end"]),
        }
        start, end = parts[cast_type]
        # the borders refer to the record before any cut, which starts at
        # the start of the kept part
        offset = 0
        if kept != "none":
            offset, kept_end = parts[kept]
            if start < offset or end > kept_end:
                logger.warning(
                    f"CastBorders already cut to {kept}, {cast_type} is not "
                    "in the data."
                )
                return False

        self._crop(start - offset, end - offset + 1)
        return True

    def _crop(self, start: int, end: int) -> None:
        self.ds = self.ds.isel(scan=slice(start, end))

        self.flags = self.flags[start:end]
