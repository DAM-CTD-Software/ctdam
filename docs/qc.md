# Quality control

ctdam flags CTD data with [SeaDataNet quality flags](https://vocab.nerc.ac.uk/collection/L20/current/).
Every parameter gets a flag variable, e.g. `temperature_qc` for
`temperature`, which is linked via the `ancillary_variables` attribute.

| Flag | Meaning              |
| ---- | -------------------- |
| 0    | no quality control   |
| 1    | good value           |
| 2    | probably good value  |
| 3    | probably bad value   |
| 4    | bad value            |
| 9    | missing value        |

When flags are combined, the worst flag wins.

## Entry points

```python
ds.qc.qartod()                    # automated QARTOD tests, see below
ds.qc.station(bbox=(9, 53, 31, 66))  # check cast start time and position
ds.qc.set_flag("salinity", 4, ds.pressure < 2, "surface soak")  # manual flags

ds.qc.flags("temperature")           # the SeaDataNet flags
ds.qc.flags("temperature", "spike")  # raw flags of one QARTOD test
ds.qc.masked("temperature", 4)       # data where flags have certain values

ds.export.to_netcdf("cast.nc", qartod_details=True)  # with per-test flags
```

A gross range and spike test already run when the data are read. The
recommended order for the remaining QC is:

1. process and bin the data
2. `ds.qc.qartod()`
3. `ds.qc.station()`
4. look at the profiles and correct flags with `ds.qc.set_flag()`

## QARTOD tests

`ds.qc.qartod()` runs tests of the [IOOS QARTOD](https://ioos.noaa.gov/project/qartod/)
manuals, as implemented in [ioos_qc](https://github.com/ioos/ioos_qc), plus
a sensor comparison of ctdam:

| Test                     | Source | Parameters                                        |
| ------------------------ | ------ | ------------------------------------------------- |
| `gross_range_test`       | ioos_qc | pressure, temperature, conductivity, salinity, oxygen, flow meter |
| `spike_test`             | ioos_qc | temperature, conductivity, salinity, oxygen      |
| `flat_line_test`         | ioos_qc | temperature, conductivity, salinity              |
| `density_inversion_test` | ioos_qc | sigma_theta, merged into temperature and salinity |
| `sensor_agreement_test`  | ctdam  | temperature, conductivity, salinity (primary vs. secondary sensor) |

Thresholds are set in `ctdam.qc.qartod.DEFAULT_QARTOD_CONFIG` and can be
replaced by passing your own config in the same layout:

```python
config = {"temperature": {"qartod": {"spike_test": {"suspect_threshold": 0.3}}}}
ds.qc.qartod(config)
```

`rate_of_change_test` and `attenuated_signal_test` of ioos_qc can be used
via the config as well. Density inversion and sensor agreement compare
neighbouring scans or sensors and should run on binned data.

As automated tests alone cannot confirm good data, passing values get flag
2 (probably good). The configuration of every applied test is stored on the
flag variable, so the results stay reproducible.

## SeaDataNet coverage

Together with the loop removal during processing, these checks cover most
of the automated checks of the SeaDataNet data quality control procedures
for CTD profiles:

| SeaDataNet check              | ctdam                                     |
| ----------------------------- | ----------------------------------------- |
| impossible date               | `ds.qc.station()`                         |
| impossible position           | `ds.qc.station()`                         |
| global range                  | `gross_range_test`                        |
| regional range                | `gross_range_test` with regional limits in your own config |
| pressure increasing           | loop removal during processing            |
| spike / gradient              | `spike_test`                              |
| stuck value                   | `flat_line_test`                          |
| density inversion             | `density_inversion_test`                  |
| visual inspection             | `ds.qc.set_flag()`                        |

Not covered yet are checks that need external data or several casts:
position on land, maximum depth against bathymetry, climatology, ship speed
between stations and duplicate profiles.
