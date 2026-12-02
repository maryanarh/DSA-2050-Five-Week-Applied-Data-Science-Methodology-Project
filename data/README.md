# Data: sources, links and permitted access

No file in `raw/`  has been modified. Processed files can be regenerated with `scripts/build_integrated_dataset.py`.

## Sources and permitted use
| Source | Link | Licence | Access and permitted use |
|---|---|---|---|
| Power Consumption of Tetouan City (Salam & El Hibaoui, 2018) | https://archive.ics.uci.edu/dataset/849/power+consumption+of+tetouan+city, doi:10.24432/C5B034 | CC BY 4.0 | Public. May be shared and adapted with credit to the creators and a note of changes. No personal data: zone-level aggregates |
| Open-Meteo historical weather | https://open-meteo.com/en/docs/historical-weather-api | CC BY 4.0 (https://open-meteo.com/en/licence) | Public API. Credit "Weather data by Open-Meteo.com" with a link; do not imply endorsement. Check their terms for any commercial use 
| 



## Files
| File | Description | Rows × columns | SHA-256 |
|---|---|---|---|
| `raw/Tetuan City power consumption.csv` | 10-minute energy and weather fields, three zones (mirror copy) | 52,416 × 9 | `d5f8e106…0dcb55` |
| `external/openmeteo_hourly_extract_2017.csv` | Seven Open-Meteo variables, hourly, extracted from the merged CSV (not an original download) | 8,736 × 8 | `0b94085a…f5aae3aa` |
| `processed/energy.sqlite` | Tables `energy_readings`, `weather_hourly`, `integrated_hourly`; view `integrated_10min` | n/a | regenerated |

## Known limitations
- Units and time zone of the energy data are not documented by UCI; kW and °C are assumptions.
- 31 December 2017 is absent from the source and was not filled.

