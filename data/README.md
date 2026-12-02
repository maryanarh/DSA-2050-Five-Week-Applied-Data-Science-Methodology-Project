# Data: sources, links and permitted access

No file in `raw/` or `original/` has been modified. Processed files can be regenerated with `scripts/build_integrated_dataset.py`.

## Sources and permitted use
| Source | Link | Licence | Access and permitted use |
|---|---|---|---|
| Power Consumption of Tetouan City (Salam & El Hibaoui, 2018) | https://archive.ics.uci.edu/dataset/849/power+consumption+of+tetouan+city, doi:10.24432/C5B034 | CC BY 4.0 | Public. May be shared and adapted with credit to the creators and a note of changes. No personal data: zone-level aggregates |
| Open-Meteo historical weather | https://open-meteo.com/en/docs/historical-weather-api | CC BY 4.0 (https://open-meteo.com/en/licence) | Public API. Credit "Weather data by Open-Meteo.com" with a link; do not imply endorsement. Check their terms for any commercial use |
| Mirror used for the energy file | https://github.com/salahmak/ML-project (`data/data.csv`, commit 0a7fc41) | Not stated by the mirror; the data licence is UCI's | Third-party copy used because UCI was unreachable. Compare with the official download before final submission |

Suggested citation: Salam, A., & El Hibaoui, A. (2018). *Power Consumption of Tetouan City* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5B034

## Files
| File | Description | Rows × columns | SHA-256 |
|---|---|---|---|
| `raw/Tetuan City power consumption.csv` | 10-minute energy and weather fields, three zones (mirror copy) | 52,416 × 9 | `d5f8e106…0dcb55` |
| `interim/openmeteo_hourly_extract_2017.csv` | Seven Open-Meteo variables, hourly, extracted from the merged CSV (not an original download) | 8,736 × 8 | `0b94085a…f5aae3aa` |
| `processed/energy.sqlite` | Tables `energy_readings`, `weather_hourly`, `integrated_hourly`; view `integrated_10min` | n/a | regenerated |
| `processed/integrated_10min.csv` | LEFT JOIN result at 10-minute grain | 52,416 × 16 | regenerated |
| `processed/integrated_hourly.csv` | Hourly analysis table | 8,736 × 16 | regenerated |
| `../original/tetouan_energy_weather_hourly_2017.csv` | Group's earlier merged file (preserved) | 8,736 × 16 | `d14dfdc0…3f53e` |

Full hashes for the `original/` files are in `../original/SHA256SUMS.txt`; check yours with `sha256sum <file>`.

## Known limitations
- Weather retrieval settings (coordinates, date, model) unrecorded: provenance unverified. Reanalysis values are not station measurements.
- Units and time zone of the energy data are not documented by UCI; kW and °C are assumptions.
- 31 December 2017 is absent from the source and was not filled.
- Anything added later with customer-level or smart-meter data would need consent, minimisation and access control; it must not be placed in this folder.
