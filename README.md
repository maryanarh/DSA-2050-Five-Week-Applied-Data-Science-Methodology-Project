# Energy Peak-Demand Planning

A reproducible, leakage-safe pipeline that identifies **when and where peak demand occurs**
across the three power-consumption zones of Tetouan City, Morocco, and tests whether peak
hours can be flagged in advance. Simple rules, a Logistic Regression baseline and three
tree-based candidates are compared under a chronological fit / select / validate / test
protocol, with block-bootstrap uncertainty and a full sensitivity analysis.

**Course:** DSA 2050 Data Science Methodology · Option 09 · **Group:** [group name]

---

## 1. Decision problem and scope

**Decision question:** *Which periods or locations drive costly peak demand?*

Planners must prepare for the highest demand, not the average. This project answers:

1. At which hours, days and months does demand peak?
2. Which zones add most when total demand is high?
3. Can an hour be flagged as a peak one hour or one day ahead better than a simple rule?
4. Do extra Open-Meteo weather variables improve the flagging?

> *"Will this hour be a peak-demand hour for zone k?"*

A peak is an hour whose demand exceeds the **90th percentile of the same zone over the
previous 30 complete days**. It is relative to recent demand, not a physical grid limit.

The project emphasises:

- **Leakage safety:** labels, thresholds and features use only past information; a
  perturbation test confirms that changing future data leaves earlier inputs unchanged.
- **Fair model comparison:** every method gets identical chronological splits and the
  same cut-off procedure; methods are chosen on four validation folds, never on the test set.
- **Validation-only threshold tuning:** the alert cut-off is chosen on a later slice of the
  training window than the one used to fit the model.
- **Honest uncertainty:** 7-day moving-block bootstrap, because hourly demand is autocorrelated.
- **Proportional conclusions:** the cost score (false alarms + 10 × missed peaks) is a
  hypothetical penalty, not money; results are associations from one year.

**Out of scope:** tariffs, grid capacity, customer-level data, causal effects.

---

## 2. Setup

<<<<<<< HEAD
**Tetuan City power consumption** — a public dataset of hourly electricity
consumption for three city zones together with weather covariates.
<<<<<<< HEAD
=======
=======
Python 3.10 or newer (tested with 3.13).
>>>>>>> cf6d37b (added some changes)

```
pip install -r requirements.txt
pip install jupyter      # only if Jupyter is not already installed
```

### Repository layout

| Path | Contents |
|---|---|
| `notebooks/DSA2050_energy_peak_analysis.ipynb` | Executed notebook: integration, quality audit, EDA, uncertainty, models, sensitivity |
| `notebooks/energy_peak_outputs/` | Figures, tables and HTML dashboard written by the notebook |
| `sql/` | `create_tables.sql`, `integrate_sources.sql` (LEFT JOIN), `queries.sql` |
| `scripts/` | `build_integrated_dataset.py` (rebuilds SQLite and CSVs), `download_openmeteo.py` (not yet run) |
| `data/` | Raw, interim and processed data; see `data/README.md` |
| `original/` | Untouched inputs: earlier notebook, merged CSV, brief, `SHA256SUMS.txt` |
| `reports/` | `final_report.docx` and `.pdf` |
| `presentation/`, `slides/` | 10-slide deck with speaker notes, and a PDF copy |

---

## 3. Data provenance

<<<<<<< HEAD
Cloud cover and radiation can help examine solar availability; precipitation may contextualize weather events; dew point and pressure add atmospheric context. These variables are candidate explanatory covariates, not causal evidence. Existing energy-file weather fields were retained without duplicating them in the external extract.
>>>>>>> fc612b6 (5th commit)
=======
### Energy: Tetouan City power consumption

Salam & El Hibaoui (2018), *Power Consumption of Tetouan City*, UCI Machine Learning
Repository, https://doi.org/10.24432/C5B034, **CC BY 4.0**. 52,416 ten-minute records, nine
columns (timestamp, temperature, humidity, wind speed, two solar-flow fields, three zone
consumptions).

Expected file name: `Tetuan City power consumption.csv` (in `data/raw/`).

The copy analysed came from a public GitHub mirror (`salahmak/ML-project`, commit `0a7fc41`)
because UCI could not be reached. Its hourly means reproduce the group's earlier merged
file, but it **should still be compared with the official download**. Units and time zone
are undocumented; kW and °C are assumptions.

### Independent weather source and SQL integration

Seven hourly **Open-Meteo Historical Weather** variables (cloud cover, precipitation, dew
point, surface pressure, shortwave, direct and diffuse radiation) are held in
`data/interim/openmeteo_hourly_extract_2017.csv`. Open-Meteo data are CC BY 4.0
("Weather data by Open-Meteo.com"). The values were **extracted from the group's merged
file**; the original request, coordinates, retrieval date and model are not recorded, so
provenance is **unverified**. They are gridded reanalysis estimates, not station
observations. Cloud cover and radiation describe solar availability, precipitation gives
weather-event context, and dew point and pressure add atmospheric context. They are
candidate covariates, not causal evidence.

SQLite integration is built into `data/processed/energy.sqlite`: `energy_readings` keeps the
original 10-minute rows, `weather_hourly` is the external table, `integrated_10min` is a
view using an exact-key LEFT JOIN, and `integrated_hourly` holds hourly means joined to
weather. **Validation:** 52,416 raw records; 8,736 energy hours; 8,736 weather hours;
8,736 joined rows; zero duplicate keys; zero unmatched timestamps. Timestamps were not
shifted; exact key alignment does not prove both sources use the same time zone.

Full file list, checksums and permitted use: `data/README.md`.

---

## 4. Steps to reproduce

1. **Notebook (main route, about 4 minutes on 2 cores).** Place
   `Tetuan City power consumption.csv` and `tetouan_energy_weather_hourly_2017.csv`
   (in `original/`) next to the notebook, or keep this folder layout, which the notebook
   searches. Open `notebooks/DSA2050_energy_peak_analysis.ipynb` and choose *Restart and
   Run All*. Outputs are saved to `energy_peak_outputs/`. The final cell runs automatic
   consistency checks and fails if any do not pass.
2. **SQL rebuild (optional).** From the repository root:
   `python scripts/build_integrated_dataset.py`. It creates the SQLite database and the
   integrated CSVs (52,416 × 16 and 8,736 × 16), writes `outputs/tables/join_validation.csv`,
   and stops with an error if any check fails.
3. **Weather re-download (optional).** `python scripts/download_openmeteo.py --lat <LAT> --lon <LON>`
   once the original coordinates are known.

Random seed 42. Two clean runs gave identical results apart from rounding noise below 1e-15.

### Headline results (test period, 1,743 hours)

| Zone | Selected on validation | Recall | Precision | Cost |
|---|---|---|---|---|
| 1 | Same hour yesterday rule | 0.98 | 0.56 | 118 |
| 2 | Logistic Regression + external weather | 0.97 | 0.65 | 200 |
| 3 | Same hour yesterday rule | 0.89 | 0.55 | 197 |

94–99% of peak hours fall between 18:00 and 22:59. The test period had been inspected in
earlier project work, so it is not a pristine hold-out.

---

## 5. Roles and contribution

| Member | Role | Contribution |
|---|---|---|
| **Mark** | Data and SQL lead | Acquired and documented the sources; built the SQLite tables, LEFT JOIN and row-count checks; data-quality audit and cleaning log; data dictionary and `data/README.md` |
| **Lesala** | Analysis and modelling lead | Exploratory analysis and charts; peak definition and leakage-safe features; baseline and candidate models; nested validation, sensitivity analysis and block bootstrap |
| **Nicholas** | Reporting and recommendations lead | Final report; stakeholder recommendations; randomized-experiment protocol and ethics; slides and speaker notes; repository packaging |

**Shared:** every member reviews all results and can explain the methods and findings.

> **Draft division of work. Confirm or edit it so it matches who actually did what before
> submission.**

**AI assistance:** an AI assistant (Claude, Anthropic) was used to revise and extend the
code, run the notebook, and draft the slides, report and READMEs from the group's earlier
work. Members must verify the content and keep this statement accurate.

---

## Known open items

Official UCI file comparison · original Open-Meteo retrieval details · group name and
GitHub link · whether the 10,000-record requirement is accepted for the 52,416-row joined table.
>>>>>>> cf6d37b (added some changes)
