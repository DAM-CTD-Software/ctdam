import json
import logging
import re
import warnings
from datetime import datetime, timezone
from inspect import getmembers, isfunction
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from ctdam import PARAMETER_MAPPING, SBS_NAME_MAPPING
from ctdam.conv import raw_conversion
from ctdam.conv.calculations import descent_rate
from ctdam.conv.unit_conversion import oxygen_to_umolperkg
from ctdam.parser.seabird_data_files import CnvFile, HexFile, SeabirdDataFile
from ctdam.qc.flow_meter import apply_flow_meter_interval_check
from ctdam.utils import coordinates_to_float

logger = logging.getLogger(__name__)

# time in ctdam: float seconds since 1970, with these CF attributes
TIME_ATTRS = {
    "units": "seconds since 1970-01-01 00:00:00",
    "calendar": "standard",
    "standard_name": "time",
}


def create_array_coords(
    raw_file_data: SeabirdDataFile,
    data_length: int = 0,
) -> dict:
    """
    Sets the datasets coordinates.

    Parameters
    ----------
    raw_file_data: SeabirdDataFile :
        The raw data source

    Returns
    -------
    A dictionary format for xarray
    """
    # parse to xarray coords
    coords = {
        "sensor": ("sensor", ["primary", "secondary"]),
    }
    if data_length:
        coords["scan"] = (("scan",), np.arange(data_length))
    if raw_file_data.unixtime.size > 1:
        coords["time"] = (
            ("scan",),
            raw_file_data.unixtime,
            {
                "units": "seconds since 1970-01-01 00:00:00",
                "calendar": "standard",
                "standard_name": "time",
            },
        )
        if not data_length:
            coords["scan"] = (
                ("scan",),
                np.arange(len(raw_file_data.unixtime)),
            )

    return coords


def create_array_attrs(raw_file_data: SeabirdDataFile) -> dict:
    """
    Sets the datasets attributes.

    Parameters
    ----------
    raw_file_data: SeabirdDataFile :
        The raw data source

    Returns
    -------
    A dictionary format for xarray
    """
    attrs = {}
    # parse to xarray attrs (holds metadata)
    # general metadata
    attrs["start_time"] = str(raw_file_data.start_time)
    attrs["position"] = raw_file_data.start_position
    attrs["cruise"] = raw_file_data.cruise
    attrs["station"] = raw_file_data.station
    attrs["path_to_source_file"] = str(raw_file_data.path_to_file.absolute())
    attrs["sample_rate"] = ""
    for line in raw_file_data.data_table_description:
        if line.startswith("interval"):
            unit, value = line.split("=", 1)[1].split(":", 1)
            unit = unit.strip()
            value = float(value.strip())

            if unit == "seconds":
                sample_rate = float(np.round(1 / value))
                if sample_rate == 1:
                    attrs["sample_rate"] = f"{value:g} second"
                else:
                    attrs["sample_rate"] = sample_rate
            elif unit in ("decibars", "db"):
                attrs["sample_rate"] = f"{value:g} dbar"
            break

    # instrument metadata
    attrs["instrument_metadata"] = "".join(raw_file_data.instrument_metadata)
    # custom metadata
    attrs["custom_metadata"] = "".join(raw_file_data.custom_metadata)
    # sensor metadata
    xmlcon = getattr(raw_file_data, "xmlcon", None)
    if xmlcon is not None:  # HEX metadata
        sensor_meta = xmlcon.get_sensor_info()
    elif raw_file_data.sensor_metadata:  # CNV metadata
        sensor_xml = "".join(raw_file_data.sensor_metadata)
        sensor_meta = raw_file_data.sensor_xml_to_flattened_dict(sensor_xml)
    else:
        sensor_meta = []

    attrs["sensor_metadata"] = json.dumps(sensor_meta, indent=4)

    # data provenance metadata
    try:
        attrs["provenance_metadata"] = "".join(
            raw_file_data.processing_history[:-1]
        )
    except KeyError:
        attrs["provenance_metadata"] = ""

    return attrs


def sorting_parameters(
    sensor_pairs,
    rule=None,
):
    """Returns sorted parameter for conversion."""
    if rule is None:
        rule = [
            "PressureSensor",
            "TemperatureSensor1",
            "TemperatureSensor2",
            "ConductivitySensor1",
            "ConductivitySensor2",
        ]

    out = []

    for name in rule:
        for sensor, raw_data in sensor_pairs:
            if sensor == name:
                out.append((sensor, raw_data))

    for sensor, raw_data in sensor_pairs:
        if sensor not in rule:
            out.append((sensor, raw_data))

    return out


def parse_oxygen_data(
    name: str,
    data: np.ndarray,
    cnv: CnvFile,
) -> np.ndarray:
    """Returns oxygen data in umol/kg"""
    if "0" in name:
        practical_salinity = "sal00"
        temperature = "t090C"
    else:
        practical_salinity = "sal11"
        temperature = "t190C"
    if name in ["sbeox0Mm/L", "sbeox1Mm/L"]:
        unit = "umol/l"
    elif name in ["sbeox0ML/L", "sbeox1ML/L"]:
        unit = "ml/l"
    else:
        return np.ndarray([])

    try:
        return oxygen_to_umolperkg(
            data,
            unit,
            practical_salinity=cnv.data[practical_salinity],
            temperature=cnv.data[temperature],
            pressure=cnv.data["prDM"],
            position=cnv.start_position,
        )
    except KeyError:
        return np.ndarray([])


def read_cnv(
    path_to_cnv_file: Path | str,
    only_header: bool = False,
) -> xr.Dataset:
    """
    Parse Seabird .cnv data to cf-compliant xarray Dataset.

    Parameters
    ----------
    path_to_cnv_file: Path | str :
        The path to the .cnv file
    only_header: bool :
        Whether to only parse the header information

    Returns
    -------
    A cf-compliant xarray Dataset.
    """
    raw_file_data = CnvFile(path_to_cnv_file, only_header)

    return parse_cnv(raw_file_data)


def parse_cnv(raw_file_data):
    """Parsing CNV to Xarray using the raw data"""
    coords = create_array_coords(raw_file_data)
    attrs = create_array_attrs(raw_file_data)
    ds = xr.Dataset(
        {},
        coords=coords,
        attrs=attrs,
    )

    for name, data in raw_file_data.data.items():
        if name in ("c0S/m", "c1S/m"):
            data = data * 10
            name = name.replace("S/m", "mS/cm")
        try:
            basic_name = SBS_NAME_MAPPING[name]["base"]
        except KeyError:
            continue
        # handle heterogenous oxygen units
        if basic_name == "oxygen":
            # check whether not in cf output format
            if not name in ["sbox0Mm/Kg", "sbox1Mm/Kg"]:
                # differentiate primary and secondary sensor
                target = "sbox0Mm/Kg" if "0" in name else "sbox1Mm/Kg"
                if not target in raw_file_data.data.keys():
                    data = parse_oxygen_data(name, data, raw_file_data)
                    if data.size == 1:
                        continue
                else:
                    continue
        ds.add.parameter(basic_name, data)
    has_sbe43_oxygen = any(
        "Oxygen, SBE 43" in line
        for line in raw_file_data.data_table_description
    )

    if "oxygen" in ds and has_sbe43_oxygen:
        ds["oxygen"].attrs["sensor_model"] = ["SBE43"] * ds[
            "oxygen"
        ].sizes.get("sensor", 1)

    return ds


def build_sensor_pairs(
    hex_file: HexFile,
    coefficients: pd.DataFrame,
) -> list[tuple[str, np.ndarray]]:
    """
    Match XMLCON sensors to their raw HEX channels.

    Channels 1-5 correspond to f0-f4.
    Channels 6-13 correspond to v0-v7.
    """

    sensor_pairs = []

    for sensor_name in coefficients.columns:
        channel_number = int(coefficients[sensor_name]["channel"])

        if 1 <= channel_number <= 5:
            raw_channel = f"f{channel_number - 1}"

        elif 6 <= channel_number <= 13:
            raw_channel = f"v{channel_number - 6}"

        else:
            logger.warning(
                "Unsupported XMLCON channel %s for sensor %s.",
                channel_number,
                sensor_name,
            )
            continue

        if raw_channel not in hex_file.raw_ds:
            logger.warning(
                "Raw channel %s for sensor %s is missing.",
                raw_channel,
                sensor_name,
            )
            continue

        sensor_pairs.append(
            (
                sensor_name,
                hex_file.raw_ds[raw_channel].data.astype(float),
            )
        )

    return sensor_pairs


def read_hex(path_to_hex_file: Path | str) -> xr.Dataset:
    """
    Parse Seabird .hex data to cf-compliant xarray Dataset.

    Parameters
    ----------
    path_to_cnv_file: Path | str :
        The path to the .hex file

    Returns
    -------
    A cf-compliant xarray Dataset.
    """
    hex_file = HexFile(path_to_hex_file)

    coords = create_array_coords(hex_file)
    attrs = create_array_attrs(hex_file)
    ds = xr.Dataset(
        {},
        coords=coords,
        attrs=attrs,
    )

    if hex_file.xmlcon:
        df = hex_file.xmlcon.coefficients.drop(
            columns=["SPAR_Sensor"], errors="ignore"
        )

        sensor_pairs = build_sensor_pairs(
            hex_file,
            df,
        )

        sensor_pairs = sorting_parameters(sensor_pairs)

        converted = {}
        oxygen_models = []
        conv_functions = {
            n: f for n, f in getmembers(raw_conversion, isfunction)
        }

        for sensor, raw_data in sensor_pairs:
            sensor_id = str(df[sensor]["cal"].get("@SensorID", "")).strip()
            name = sensor.replace("_Sensor", "").replace("Sensor", "").lower()

            if name.endswith(("1", "2")):
                name = name[:-1]

            # some sensors require name mapping
            name_aliases = {
                "fluorowetlabeco_afl_fl": "fluorescence",
                "turbiditymeter": "turbidity",
            }

            name = name_aliases.get(name, name)

            if name != "userpolynomial" and name not in PARAMETER_MAPPING:
                continue

            if name not in conv_functions:
                continue

            if name == "temperature":
                converted_data = conv_functions[name](
                    raw_data,
                    df[sensor],
                )

            elif name == "pressure":
                converted_data = conv_functions[name](
                    raw_data,
                    df[sensor],
                    hex_file.raw_ds["ptempC"].data.astype(float),
                )

            elif name == "conductivity":
                if sensor.endswith("1"):
                    temperature = converted["TemperatureSensor1"]
                    salinity_name = "Salinity1"

                else:
                    temperature = converted["TemperatureSensor2"]
                    salinity_name = "Salinity2"

                pressure = converted["PressureSensor"]

                converted_data = conv_functions[name](
                    raw_data,
                    df[sensor],
                    temperature,
                    pressure,
                )

                # saving conductivity
                converted[sensor] = converted_data

                ds.add.parameter(
                    name,
                    converted_data,
                )

                # calculating salinity
                salinity_data = raw_conversion.salinity(
                    converted_data,
                    temperature,
                    pressure,
                )

                converted[salinity_name] = salinity_data

                ds.add.parameter(
                    "salinity",
                    salinity_data,
                )

                continue

            elif name == "oxygen":
                if sensor_id != "38":
                    logger.debug(
                        "Skipping unsupported oxygen sensor ID %s",
                        sensor,
                    )
                    continue

                if sensor.endswith("1"):
                    temperature = converted["TemperatureSensor1"]
                    salinity = converted["Salinity1"]

                else:
                    temperature = converted["TemperatureSensor2"]
                    salinity = converted["Salinity2"]

                pressure = converted["PressureSensor"]

                if "time" in hex_file.raw_ds:
                    time = hex_file.raw_ds["time"].data
                else:
                    time = np.arange(len(raw_data), dtype=float)

                converted_data = conv_functions[name](
                    raw_data,
                    df[sensor],
                    temperature,
                    salinity,
                    pressure,
                    use_tau_correction=True,
                    use_hysteresis_correction=True,
                )
                oxygen_models.append("SBE43")

            else:
                converted_data = conv_functions[name](
                    raw_data,
                    df[sensor],
                )

            if name == "userpolynomial":
                metadata = df[sensor]["cal"]
                name = user_polynomial_mapping(metadata)

                if name is None:
                    logger.debug(
                        "Unrecognized user-polynomial sensor: %s",
                        metadata,
                    )
                    continue

                if name == "oxygen":  # pyro oxygen sensor in this case
                    # Convert the polynomial's µmol/L output to µmol/kg.
                    converted_data = oxygen_to_umolperkg(
                        converted_data,
                        "umol/l",
                        practical_salinity=converted["Salinity1"],
                        temperature=converted["TemperatureSensor1"],
                        pressure=converted["PressureSensor"],
                        position=hex_file.start_position,
                    )
                    oxygen_models.append("PyroScience")

            # all parameters except for conductivity
            converted[sensor] = converted_data

            ds.add.parameter(
                name,
                converted_data,
            )
            if name == "oxygen":
                ds["oxygen"].attrs["sensor_model"] = oxygen_models

        # add provenance information
        ds.add.processing_metadata(module="hex2py")
        if hex_file.gaps:
            ds.add.processing_metadata(
                module="hex2py",
                key="time_correction",
                value=", ".join(
                    [
                        f"{str(key)}: {str(value)}"
                        for key, value in hex_file.gaps.items()
                    ]
                ),
            )

    return ds


def sst2xarray(input_path: Path | str, delimiter: str = " ") -> xr.Dataset:
    """
    Read CTD data from an SST .TOB data file and create an Xarray Dataset.

    Parses SST .TOB files directly into a common Xarray structure with:
    - "scan" dimension for each measurement row
    - Data variables incl. metadata
    - Provenance and common metadata tracking

    Based on a MATLAB script written by Johanna Grote and Jens Faber.

    Parameters
    ----------
    input_path : Path | str
        The path to the .TOB file
    delimiter : str, optional
        The data file delimiter (default: " ")

    Returns
    -------
    A cf-compliant xarray Dataset
    """

    mapping = {
        "press": "pressure",
        "temp": "temperature",
        "cond": "conductivity",
        "do_ml": "oxygen",
        "salin": "salinity",
        "intd": "timeU",
        "long": "longitude",
        "lat": "latitude",
    }

    nr_hl = 0  # total header lines
    nr_simi = 0  # semicolon-only line counter
    nr_dl = 0  # number of data lines
    sst_ids = []

    with Path(input_path).open("r", encoding="latin-1") as fileID:
        while nr_simi < 4:
            rline = fileID.readline()
            if not rline:
                break
            rline = rline.rstrip("\n").rstrip("\r")

            if rline and rline[0] == ";":
                nr_simi += 1

            if "Lines :" in rline:
                colon_pos = rline.index(":")
                nr_dl = int(float(rline[colon_pos + 1 :].strip()))

            elif nr_simi == 2:
                parts = rline.split(delimiter)
                sst_ids = [p for p in parts if p not in (";", " ", "", "\t")]
                output_data = np.full((nr_dl, len(sst_ids)), np.nan)

            nr_hl += 1

        # Read raw data (after header)
        fileID.seek(0)
        for _ in range(nr_hl):
            fileID.readline()

        raw_rows = []
        for line in fileID:
            line = line.rstrip("\n").rstrip("\r")
            tokens = [t for t in line.split(delimiter) if t != ""]
            if tokens:
                raw_rows.append(tokens)

    # Build raw_data as list-of-lists indexed [row][col]
    # Pad / trim rows to n_vars
    raw_data = []
    for row in raw_rows:
        if len(row) >= len(sst_ids):
            raw_data.append(row[: len(sst_ids)])

    n_vars = len(sst_ids)

    # Detect date / time columns and fill data array
    time_ind = None
    date_ind = None
    date_format = None

    last_row = raw_data[-1] if raw_data else [""] * n_vars

    for ind in range(n_vars):
        cell = last_row[ind] if ind < len(last_row) else ""

        if re.search(r"\d{2}:\d{2}:\d{2}", cell):
            time_ind = ind
        elif re.search(r"\d{2}/\d{2}/\d{4}", cell):
            date_ind = ind
            date_format = "Typ_1"
        elif re.search(r"\d{2}\.\d{2}\.\d{4}", cell):
            date_ind = ind
            date_format = "Typ_2"
        elif re.search(r"\d{2}-\d{2}-\d{4}", cell):
            date_ind = ind
            date_format = "Typ_3"
        elif re.search(r"\d{4}-\d{2}-\d{2}", cell):
            date_ind = ind
            date_format = "Typ_4"
        elif cell[-1] in ("N", "S", "E", "W"):
            try:
                output_data[:, ind] = np.full(
                    nr_dl, coordinates_to_float(cell)
                )
            except ValueError:
                pass

        else:
            col_vals = []
            for row in raw_data:
                try:
                    col_vals.append(
                        float(row[ind]) if ind < len(row) else np.nan
                    )
                except (ValueError, IndexError):
                    col_vals.append(np.nan)
            output_data[: len(col_vals), ind] = col_vals

    # Combine date + time into a unix timestamp
    fmt_map = {
        "Typ_1": ("%d/%m/%Y", "%H:%M:%S"),
        "Typ_2": ("%d.%m.%Y", "%H:%M:%S"),
        "Typ_3": ("%d-%m-%Y", "%H:%M:%S"),
        "Typ_4": ("%Y-%m-%d", "%H:%M:%S"),
    }

    if date_ind is not None:
        dates = [
            row[date_ind] if date_ind < len(row) else "00/00/0000"
            for row in raw_data
        ]
    else:
        dates = ["00/00/0000"] * nr_dl
        warnings.warn("No date in exported data, times will be corrupt")

    if time_ind is not None:
        date_fmt, time_fmt = fmt_map[date_format]
        combined_fmt = date_fmt + time_fmt

        serial_times = []
        for i, row in enumerate(raw_data):
            date_str = dates[i]
            time_str = row[time_ind] if time_ind < len(row) else "00:00:00"
            try:
                dt = datetime.strptime(date_str + time_str, combined_fmt)
                # assumes the probe clock runs on UTC
                serial_times.append(
                    dt.replace(tzinfo=timezone.utc).timestamp()
                )
            except ValueError:
                serial_times.append(np.nan)

        output_data[: len(serial_times), time_ind] = serial_times
    else:
        warnings.warn("No time given in data set")

    # Drop the separate date column (its info is merged into the time column)
    if date_ind is not None and time_ind is not None:
        output_data = np.delete(output_data, date_ind, axis=1)
        del sst_ids[date_ind]

    output_data = np.array(output_data).T
    data_vars = {}

    scan_index = np.arange(len(output_data[0]))

    ds = xr.Dataset(
        data_vars=data_vars,
        coords={
            "scan": scan_index,
        },
    )

    _add_parameters(output_data, sst_ids, mapping, ds, logger)
    # oxygen comes in ml/l, ctdam uses umol/kg for every file type; it is
    # added again so that the quality flags are set on umol/kg
    if "oxygen" in ds:
        oxygen = oxygen_to_umolperkg(
            ds["oxygen"].values,
            "ml/l",
            practical_salinity=ds["salinity"].values,
            temperature=ds["temperature"].values,
            pressure=ds["pressure"].values,
            position=ds.attrs["position"],
        )
        ds = ds.drop_vars(["oxygen", "oxygen_qc"])
        ds.add.parameter("oxygen", oxygen)
    _add_metadata(ds, input_path, date_format)
    return ds


def _parse_srd_header(path_to_file: Path | str) -> dict:
    """Parse sensor configuration and metadata from an SRD header."""

    path_to_file = Path(path_to_file)
    content = path_to_file.read_bytes()
    header_end = content.find(b"\x1a")
    if header_end == -1:
        raise ValueError("Could not find end of SRD header")
    header = content[:header_end].decode("latin-1")
    lines = [line.strip() for line in header.splitlines() if line.strip()]
    sensors = []
    for line in lines:
        parts = line.split()

        if len(parts) < 7 or not parts[0].isdigit():
            continue

        sensors.append(
            {
                "group": int(parts[0]),
                "instrument": parts[1],
                "channel": int(parts[2]),
                "type": parts[3],
                "name": parts[4],
                "unit": parts[5],
                "coefficients": [float(value) for value in parts[6:]],
            }
        )

    return {
        "software": lines[0],
        "configuration": lines[1],
        "start_time": lines[2],
        "sensors": sensors,
        "header_end": header_end,
    }


def _parse_srd_data(path_to_file: Path | str) -> list[dict]:
    """Read binary SRD data and decode CTD and GPS records."""

    content = Path(path_to_file).read_bytes()
    data_start = content.find(b"\x1a")
    if data_start == -1:
        raise ValueError("Could not find SRD data")

    while data_start < len(content) and content[data_start] == 0x1A:
        data_start += 1

    records = []
    for block in content[data_start:].split(b"\xff" * 4):
        if not block:
            continue
        if block.startswith(b"\xff") and (len(block) - 1) % 4 == 0:
            block = block[1:]
        if len(block) % 4 != 0:
            continue

        entries = [block[i : i + 4] for i in range(0, len(block), 4)]

        channels = [entry[0] for entry in entries]

        if channels == [1, 2, 3, 4, 5]:
            record_type = "ctd"
        elif channels == [0xFC, 0xFD, 1, 2, 3, 4, 5]:
            record_type = "ctd_extra"
        elif channels == list(range(1, 9)):
            record_type = "gps"
        else:
            record_type = "unknown"

        records.append(
            {
                "type": record_type,
                "values": {
                    entry[0]: int.from_bytes(entry[1:], "big")
                    for entry in entries
                },
            }
        )
    for i, record in enumerate(records):
        record["record_index"] = i
    return records


def _decode_srd_gps(record):
    """Decode latitude and longitude from an SRD GPS record."""

    raw = record["values"]
    lat = raw[3] - 0x280000
    lon = raw[5] - 0x280000
    latitude = lat // 100 + (lat % 100 + (raw[4] - 0x200000) * 1e-6) / 60
    longitude = lon // 100 + (lon % 100 + (raw[6] - 0x200000) * 1e-6) / 60

    return latitude, longitude


def _calibrate_srd_value(raw: int, sensor: dict) -> float:
    """Calibrate a raw sensor value using its calibration coefficients."""

    coefficients = sensor["coefficients"]
    sensor_type = sensor["type"].upper()

    if sensor_type == "N":
        return sum(
            coefficient * raw**i for i, coefficient in enumerate(coefficients)
        )

    if sensor_type == "P":
        return (
            sum(
                coefficient * raw**i
                for i, coefficient in enumerate(coefficients[:-1])
            )
            - coefficients[-1]
        )

    raise NotImplementedError(
        f"Calibration for sensor type {sensor_type} not implemented"
    )


def _calculate_srd_oxygen(oxygen_hpa, temperature, salinity):
    """Calculate dissolved oxygen in ml/l from oxygen partial pressure, temperature, and salinity."""

    T = np.asarray(temperature) + 273.15
    S = np.asarray(salinity)
    x = T / 100
    oxygen_saturation = 1.428 * np.exp(
        -173.4292
        + 249.6339 * 100 / T
        + 143.3483 * np.log(x)
        - 21.8492 * x
        + S * (-0.033096 + 0.014259 * x - 0.0017 * x**2)
    )
    oxygen_mg_l = oxygen_saturation * oxygen_hpa / 210.707
    return oxygen_mg_l / 1.42903


def read_srd(path_to_file: Path | str) -> xr.Dataset:
    """
    Read CTD data from an SST .SRD file and create an Xarray Dataset.

    Parses binary SST .SRD files into a common Xarray structure with:
    - "scan" dimension for each CTD measurement
    - Calibrated sensor values and calculated salinity and oxygen
    - Timestamps derived from the internal time counter
    - GPS position, sensor metadata, and provenance information

    Parameters
    ----------
    path_to_file : Path | str
        The path to the .SRD file.

    Returns
    -------
    xr.Dataset
        Dataset containing CTD measurements and metadata.
    """

    path_to_file = Path(path_to_file)
    header = _parse_srd_header(path_to_file)
    records = _parse_srd_data(path_to_file)
    gps = next(
        (record for record in records if record["type"] == "gps"),
        None,
    )
    position = _decode_srd_gps(gps) if gps else None
    sensors = {
        sensor["channel"]: sensor
        for sensor in header["sensors"]
        if sensor["instrument"] == "CTM1745"
    }

    ctd_records = [
        record for record in records if record["type"] in ("ctd", "ctd_extra")
    ]
    if not ctd_records:
        raise ValueError("No CTD records found in SRD file")

    time_positions = []
    time_values = []

    for i, record in enumerate(ctd_records):
        if record["type"] == "ctd_extra":
            time_positions.append(i)
            time_values.append(record["values"][0xFD])

    if len(time_positions) < 2:
        raise ValueError(
            "Not enough time records found to interpolate timestamps"
        )

    time_values = np.array(time_values, dtype=float)
    time_values = (time_values - time_values[0]) / 128
    time_seconds = np.interp(
        np.arange(len(ctd_records)),
        time_positions,
        time_values,
    )

    dt = (time_values[-1] - time_values[-2]) / (
        time_positions[-1] - time_positions[-2]
    )
    for i in range(time_positions[-1] + 1, len(ctd_records)):
        time_seconds[i] = time_values[-1] + (i - time_positions[-1]) * dt
    start_time = pd.to_datetime(
        header["start_time"].split(", ", 1)[-1],
        format="%d %B %Y %H:%M:%S",
    )
    timestamps = start_time + pd.to_timedelta(
        time_seconds,
        unit="s",
    )
    name_mapping = {
        "Press": "pressure",
        "Temp": "temperature",
        "Cond": "conductivity",
        "rawO2": "oxygen_raw",
    }

    data_vars = {}
    for channel, sensor in sensors.items():
        name = name_mapping.get(sensor["name"])
        if name is None:
            continue

        raw = np.array(
            [record["values"][channel] - 0x100000 for record in ctd_records]
        )

        if sensor["type"].upper() in ("N", "P"):
            values = np.array(
                [_calibrate_srd_value(value, sensor) for value in raw]
            )
        elif name == "oxygen_raw":
            values = raw * 0.001
        else:
            values = raw

        data_vars[name] = ("scan", values)
        if name in ("pressure", "temperature", "conductivity"):
            data_vars[f"{name}_qc"] = (
                "scan",
                np.zeros(len(ctd_records), dtype=int),
            )

    unix_time = (
        np.asarray(timestamps, dtype="datetime64[ns]").astype("int64") / 1e9
    )

    ds = xr.Dataset(
        data_vars=data_vars,
        coords={
            "scan": np.arange(len(ctd_records)),
            "time": ("scan", unix_time),
        },
    )
    ds["salinity"] = (
        "scan",
        np.nan_to_num(
            raw_conversion.salinity(
                ds["conductivity"].values,
                ds["temperature"].values,
                ds["pressure"].values,
            ),
            nan=0.0,
        ),
    )

    ds["salinity"].attrs = {
        "units": "1",
        "long_name": "Practical Salinity",
    }

    ds["salinity_qc"] = (
        "scan",
        np.zeros(len(ctd_records), dtype=int),
    )

    ds["oxygen"] = (
        "scan",
        _calculate_srd_oxygen(
            ds["oxygen_raw"].values,
            ds["temperature"].values,
            ds["salinity"].values,
        ),
    )
    ds["oxygen"].attrs = {
        "units": "ml/l",
        "long_name": "Dissolved oxygen",
    }
    ds["oxygen_qc"] = (
        "scan",
        np.zeros(len(ctd_records), dtype=int),
    )
    ds = ds.drop_vars("oxygen_raw")

    for sensor in sensors.values():
        name = name_mapping.get(sensor["name"], sensor["name"])

        if name not in ds:
            continue

        ds[name].attrs = {
            "units": (
                sensor["unit"]
                if sensor["type"].upper() in ("N", "P")
                else "raw counts"
            ),
            "sensor_type": sensor["type"],
            "channel": sensor["channel"],
            "calibration_coefficients": sensor["coefficients"],
        }

    ds["time"].attrs["long_name"] = "Measurement time"

    sensor_meta = [
        {
            "channel": sensor["channel"],
            "name": sensor["name"],
            "type": sensor["type"],
            "unit": sensor["unit"],
        }
        for sensor in sensors.values()
    ]

    ds.attrs = {
        "start_time": float(unix_time[0]),
        "position": position,
        "provenance_metadata": "",
        "cruise": "",
        "station": "",
        "path_to_source_file": str(path_to_file),
        "sample_rate": None,
        "instrument_metadata": header["configuration"],
        "custom_metadata": "",
        "sensor_metadata": json.dumps(sensor_meta, indent=4),
        "time_decoding": "estimated from FD counter (128 units/s)",
    }
    # oxygen is calculated in ml/l, ctdam uses umol/kg for every file type
    ds["oxygen"].values = oxygen_to_umolperkg(
        ds["oxygen"].values,
        "ml/l",
        practical_salinity=ds["salinity"].values,
        temperature=ds["temperature"].values,
        pressure=ds["pressure"].values,
        position=position,
    )
    ds["oxygen"].attrs["units"] = "umol/kg"

    return ds


def _add_parameters(output_data, sst_ids, mapping, ds, logger):
    """Add parameters, coordinates, and position attributes to dataset."""
    position = [None, None]

    for array, sst_name in zip(output_data, sst_ids):
        try:
            parameter_name = mapping[sst_name.lower()]

            # Add parameter (skip latitude/longitude)
            if parameter_name not in ("latitude", "longitude"):
                ds.add.parameter(parameter_name, array)

            # Handle time coordinate
            if parameter_name == "timeU":
                ds.coords["time"] = ("scan", array)
                ds.attrs["start_time"] = array[0]

            # Extract position
            if parameter_name == "latitude":
                position[0] = float(array[0])
            elif parameter_name == "longitude":
                position[1] = float(array[0])

        except KeyError:
            logger.debug(f"{sst_name} had no successful mapping.")

    ds.attrs["position"] = tuple(position)
    ds.add.parameter("flag", np.zeros(len(output_data[0])))


def _add_metadata(ds, input_path, date_format):
    """Add metadata to dataset."""
    ds.attrs["provenance_metadata"] = ""

    ds.add.processing_metadata(
        module="sst_parser",
        key="source_file",
        value=str(input_path),
    )

    if date_format is not None:
        ds.add.processing_metadata(
            module="sst_parser",
            key="date_format_detected",
            value=date_format,
        )

    # Initialize mostly empty metadata fields
    metadata_fields = {
        "cruise": "",
        "station": "",
        "path_to_source_file": str(input_path),
        "sample_rate": "",
        "instrument_metadata": "",
        "custom_metadata": "",
        "sensor_metadata": "",
    }

    for key, value in metadata_fields.items():
        ds.attrs[key] = value


def _parse_sbe19(path_to_file: Path | str) -> pd.DataFrame:
    df = pd.read_csv(path_to_file, sep="\t")

    pattern = re.compile(
        r"(-?\d+(?:\.\d+)?),\s*"
        r"(-?\d+(?:\.\d+)?),\s*"
        r"(-?\d+(?:\.\d+)?),\s*"
        r"(-?\d+(?:\.\d+)?)"
    )

    rows = []
    cast_id = -1

    for timestamp, raw_line in zip(df["timestamp"], df["raw_line"]):
        raw_line = str(raw_line)

        if "startnow" in raw_line.lower():
            cast_id += 1
            continue

        match = pattern.search(raw_line)

        if match is None or cast_id < 0:
            continue

        rows.append(
            (
                pd.Timestamp(timestamp),
                cast_id,
                *[float(value) for value in match.groups()],
            )
        )

    return pd.DataFrame(
        rows,
        columns=[
            "time",
            "cast_id",
            "temperature",
            "conductivity",
            "pressure",
            "voltage0",
        ],
    )


def read_sbe19(path_to_file: Path | str) -> xr.Dataset:
    path_to_file = Path(path_to_file)
    data = _parse_sbe19(path_to_file)
    time = data["time"].to_numpy(dtype="datetime64[ns]").astype("int64") / 1e9

    ds = xr.Dataset(
        coords={
            "scan": (
                "scan",
                np.arange(len(data)),
            ),
            "time": (
                "scan",
                time,
                {
                    "units": "seconds since 1970-01-01 00:00:00",
                    "calendar": "standard",
                    "standard_name": "time",
                },
            ),
        },
        attrs={
            "start_time": str(data["time"].iloc[0]),
            "position": "",
            "cruise": "",
            "station": "",
            "path_to_source_file": str(path_to_file),
            "sample_rate": "",
            "instrument_metadata": "Sea-Bird SBE 19plus V2",
            "custom_metadata": "",
            "sensor_metadata": "",
            "provenance_metadata": "",
        },
    )

    ds["cast_id"] = ("scan", data["cast_id"].to_numpy())
    ds.add.parameter("temperature", data["temperature"].to_numpy())
    ds.add.parameter("conductivity", data["conductivity"].to_numpy())
    ds.add.parameter("pressure", data["pressure"].to_numpy())
    ds.add.parameter(
        "salinity",
        raw_conversion.salinity(
            ds.conductivity.data,
            ds.temperature.data,
            ds.pressure.data,
        ),
    )

    ds["voltage0"] = (
        "scan",
        data["voltage0"].to_numpy(),
        {
            "long_name": "auxiliary sensor voltage channel 0",
            "units": "V",
        },
    )

    ds.add.processing_metadata(module="sbe19_to_xarray")

    return ds


def _parse_sbe37(path_to_file: Path | str) -> pd.DataFrame:
    rows = []
    data_started = False
    pressure_included = False

    with Path(path_to_file).open(
        "r",
        encoding="latin-1",
    ) as file:
        for line in file:
            line = line.strip()
            if line.startswith("start sample number"):
                data_started = True
                continue

            if not data_started:
                continue

            parts = [part.strip() for part in line.split(",")]

            if len(parts) != 4:
                try:
                    temperature = float(parts[0])
                    conductivity = float(parts[1])
                    pressure_included = True
                    pressure = float(parts[2])
                    time = pd.to_datetime(
                        f"{parts[3]} {parts[4]}",
                        format="mixed",
                    )
                except ValueError:
                    continue
                rows.append((time, pressure, temperature, conductivity))
            else:
                try:
                    temperature = float(parts[0])
                    conductivity = float(parts[1])
                    time = pd.to_datetime(
                        f"{parts[2]} {parts[3]}",
                        format="mixed",
                    )
                except ValueError:
                    continue
                rows.append((time, temperature, conductivity))
    if pressure_included:
        return pd.DataFrame(
            rows,
            columns=[
                "time",
                "pressure",
                "temperature",
                "conductivity",
            ],
        ), True
    else:
        return pd.DataFrame(
            rows,
            columns=[
                "time",
                "temperature",
                "conductivity",
            ],
        ), False


def read_sbe37(path_to_file: Path | str) -> xr.Dataset:
    path_to_file = Path(path_to_file)

    data, pressure_included = _parse_sbe37(path_to_file)
    time = data["time"].to_numpy(dtype="datetime64[ns]").astype("int64") / 1e9

    ds = xr.Dataset(
        coords={
            "scan": (
                "scan",
                np.arange(len(data)),
            ),
            "time": (
                "scan",
                time,
                {
                    "units": "seconds since 1970-01-01 00:00:00",
                    "calendar": "standard",
                    "standard_name": "time",
                },
            ),
        },
        attrs={
            "start_time": str(data["time"].iloc[0]),
            "position": "",
            "cruise": "",
            "station": "",
            "path_to_source_file": str(path_to_file),
            "sample_rate": "",
            "instrument_metadata": "Sea-Bird SBE37",
            "custom_metadata": "",
            "sensor_metadata": "",
            "provenance_metadata": "",
        },
    )
    if pressure_included:
        ds.add.parameter(
            "pressure",
            data["pressure"].to_numpy(),
        )

    ds.add.parameter(
        "temperature",
        data["temperature"].to_numpy(),
    )

    ds.add.parameter(
        "conductivity",
        data["conductivity"].to_numpy(),
    )

    ds.add.processing_metadata(
        module="sbe37_to_xarray",
    )

    return ds


def read_netcdf(path_to_file: Path | str) -> xr.Dataset:
    """
    Open a netCDF file with time as float seconds since 1970.

    Time in these units, as ctdam writes it, is used unchanged, as is time
    without a reference date (no units, or e.g. "s"). Time in other CF
    units, e.g. "days since 1950-01-01", is converted.
    """
    ds = xr.open_dataset(path_to_file, decode_times=False)
    if "time" not in ds:
        return ds
    units = ds["time"].attrs.get("units", "")
    if units == TIME_ATTRS["units"] or " since " not in units:
        return ds
    decoded = xr.decode_cf(xr.Dataset({"time": ds["time"].variable}))
    seconds = (decoded["time"].values - np.datetime64("1970-01-01")) / (
        np.timedelta64(1, "s")
    )
    ds["time"] = (ds["time"].dims, seconds, TIME_ATTRS)
    return ds


def parse(
    file_path: Path | str,
    downcast_only: bool = False,
    **kwargs,
) -> xr.Dataset:
    """
    Parse different file types to a cf-compliant xarray Dataset.

    Can handle Seabirds .cnv and .hex file formats and Sea&Suns
    .TOB file format.

    Parameters
    ----------
    file_path: Path | str :
        The path to the ctd data file

    Returns
    -------
    A cf-compliant xarray Dataset
    """
    data_path = Path(file_path)
    suffix = data_path.suffix.lower().lstrip(".")

    if suffix == "cnv":
        ds = read_cnv(file_path)
    elif suffix == "hex":
        ds = read_hex(file_path)
    elif suffix == "tob":
        ds = sst2xarray(file_path)
    elif suffix == "srd":
        ds = read_srd(file_path)
    elif suffix == "tsv":
        ds = read_sbe19(file_path)
    elif suffix == "nc":
        ds = read_netcdf(file_path)
    elif suffix == "asc":
        ds = read_sbe37(file_path)
    else:
        raise IOError(
            f"Unknown file type: '{data_path.suffix}', aborting input parsing."
        )

    if "flow_meter" in ds and "time" in ds:
        apply_flow_meter_interval_check(ds)

    # replaces Sea-Bird's dz/dtM of unbinned files, binned ones keep theirs
    window_size = 2 * ds.access.sample_rate
    if (
        "pressure" in ds.data_vars
        and not ds.access.binned
        and 3 <= window_size < ds.access.size
    ):
        latitude = (ds.attrs.get("position") or (0, 0))[0] or 0
        ds.add.parameter(
            "descent_rate",
            descent_rate(
                ds.pressure.values, latitude, 1 / ds.access.sample_rate
            ),
        )

    # uncertainty handling for cnv and hex files. can later be extended to other file types
    if suffix == "cnv" or suffix == "hex":
        if "pressure" in ds:
            ds.uncertainty.set_pressure()
        if "temperature" in ds:
            ds.uncertainty.set(
                "temperature",
                PARAMETER_MAPPING["temperature"]["seabird"]["uncertainty"],
            )
        if "conductivity" in ds:
            ds.uncertainty.set(
                "conductivity",
                PARAMETER_MAPPING["conductivity"]["seabird"]["uncertainty"],
            )
        if "oxygen" in ds:
            ds.uncertainty.set_oxygen_from_saturation()

    if downcast_only:
        ds = ds.proc.module(
            "cast_borders",
            {
                "cast_type": "down",
                **kwargs,
            },
        )

    return ds


def user_polynomial_mapping(metadata: dict) -> str | None:
    """Return a supported sensor's parameter name, or None if unknown.

    Add recognition rules for new sensors here.
    """

    if str(metadata.get("@SensorID", "")).strip() != "61":
        return None

    config_name = str(metadata.get("SensorName") or "")
    name_without_unit = config_name.partition("[")[0]
    name = " ".join(name_without_unit.casefold().split())

    if "flowmeter" in name.lower().replace("_", " ").replace(" ", ""):
        return "flow_meter"

    serial = str(metadata.get("SerialNumber") or "").strip().casefold()
    if serial == "pyro1":
        return "oxygen"

    return None
