import logging

import xarray as xr

from ctdam.proc.module import Module

logger = logging.getLogger(__name__)


class GSWFunction(Module):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name

    def __call__(
        self,
        ds: xr.Dataset,
        arguments: dict = {},
        default_values: dict = {},
    ) -> xr.Dataset:
        return super().__call__(ds, arguments, default_values)

    def transformation(self) -> bool:
        self.ds.add.teos10_vars()
        try:
            new_parameter = self.ds.gsw.__getitem__(self.name)
        except AttributeError:
            raise
        except (KeyError, TypeError) as error:
            logger.error(f"Failed to run gsw-function {self.name}: {error}")
            return False

        # gsw finds the arguments of its functions by standard name, so a
        # second variable with the same standard name breaks all following
        # gsw functions. A variable of the same quantity (e.g.
        # absolute_salinity from teos10_vars) gets the new values instead and
        # keeps its attributes.
        standard_name = new_parameter.attrs.get("standard_name")
        same_quantity = [
            name
            for name in self.ds.data_vars
            if standard_name
            and self.ds[name].attrs.get("standard_name") == standard_name
        ]
        if same_quantity:
            name = same_quantity[0]
            # e.g. salinity from one conductivity and two temperatures: gsw
            # gives two salinities, the second one made up
            if new_parameter.dims != self.ds[name].dims:
                logger.error(
                    f"gsw-function {self.name} would change {name} from "
                    f"{self.ds[name].dims} to {new_parameter.dims}"
                )
                return False
            new_parameter.attrs = self.ds[name].attrs
        else:
            name = new_parameter.name
        self.ds[name] = new_parameter

        return True
