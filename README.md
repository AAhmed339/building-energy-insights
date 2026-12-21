<div align="center">

# Building Energy Insights

**Hourly energy analytics for four facilities: load patterns, high-load detection, cooling drivers and efficiency indicators.**

[العربية](README.ar.md) · [Live dashboard](https://aahmed339.github.io/building-energy-insights/) · [Run report](output/results_report.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-1f7473) ![pandas](https://img.shields.io/badge/pandas-2.x-1f7473) ![Tests](https://img.shields.io/badge/tests-pytest-f5a524) ![Data](https://img.shields.io/badge/data-synthetic-8fa5ab)

[![Building Energy Insights dashboard](docs/assets/screenshots/dashboard-en.png)](https://aahmed339.github.io/building-energy-insights/)

</div>

## Overview

Facility managers often receive thousands of hourly meter readings with no clear picture of where the energy goes. This project turns 92 days of hourly readings from four facilities into answers an operations team can act on: when each building consumes, how much runs while it is closed, how strongly load follows outdoor temperature, and which hours deserve a closer look.

The dataset is **synthetic and seeded**, so every number below can be reproduced exactly. It is not measured utility data.

## Business problem

- Monthly bills show totals, not the hourly behaviour that explains them.
- Energy used outside operating hours is easy to miss and hard to attribute.
- Cooling dominates summer load in Saudi Arabia, but its share per site is rarely quantified.
- Unusual spikes get noticed late, after the bill arrives.

## Objectives

1. Profile load by facility, hour of day and Saudi workweek (Sun–Thu) versus weekend (Fri–Sat).
2. Quantify off-hours consumption and standard efficiency indicators per site.
3. Separate base, cooling and occupancy load with a transparent regression.
4. Flag high-load hours with a simple, auditable rule and measure how well it works.
5. Publish an interactive bilingual dashboard alongside reproducible CSV and Markdown outputs.

## Screenshots

| Facility view (Service Center) | Arabic interface |
|---|---|
| ![Facility view](docs/assets/screenshots/facility-analysis-en.png) | ![Arabic dashboard](docs/assets/screenshots/dashboard-ar.png) |

| Mobile (Arabic, RTL) | Static report image |
|---|---|
| <img src="docs/assets/screenshots/mobile-ar.png" width="260" alt="Mobile view"> | ![Static dashboard](output/energy_dashboard.png) |

All screenshots are captured from the running dashboard in this repository.

## Features

**Interactive dashboard** (`docs/`, plain HTML, CSS and JavaScript, no build step)
- **Load carpet**: a 92 × 24 heatmap of every hour, with high-load flags outlined.
- **Average day** for workdays versus weekends.
- **Temperature vs daily energy** with separate least-squares fits for workdays and weekends.
- **Daily trend** with a 7-day rolling average and flagged days.
- **Load drivers** split into base, cooling and occupancy, plus operating schedule and model fit.
- **Off-hours share** per facility with efficiency notes.
- **High-load log**: sortable, filterable by facility and by flags without an injected spike.
- English and Arabic with full RTL layout, keyboard-navigable facility tabs, shareable URLs (`?lang=ar&site=2`), loading and error states, responsive down to phone width.

**Analysis pipeline** (`energy_insights/`)
- Schema validation: required columns, empty values, negative readings and duplicate timestamps raise clear errors.
- High-load rule that never reads the ground-truth spike column.
- Least-squares load model per facility, fitted with flagged hours excluded.
- Efficiency indicators: night baseload, P95 peak, base-to-peak ratio, weekend-to-workday ratio, kWh per operating hour.

## Key findings (synthetic data)

| Facility | Total kWh | Off-hours share | Cooling kWh per °C | Base-to-peak | Weekend ÷ workday |
|---|---:|---:|---:|---:|---:|
| Administration Office | 72,600 | 54.9% | 2.27 | 0.27 | 0.79 |
| Logistics Depot | 96,785 | 18.7% | 2.22 | 0.36 | 1.00 |
| Service Center | 92,889 | 43.7% | 2.89 | 0.26 | 0.76 |
| Training Hub | 52,171 | 57.4% | 1.76 | 0.25 | 0.79 |

- **Total:** 314,445 kWh over 92 days; illustrative cost SAR 78,611 at SAR 0.25/kWh.
- **40.9% of energy** is used outside configured operating hours. The Training Hub and Administration Office use more than half their energy while closed, driven by base and cooling load that keeps running at night and on weekends.
- **Cooling is the largest modelled component** at three of the four sites (42–46% of modelled energy). The Service Center is the most temperature-sensitive at 2.89 kWh per °C above 27 °C.
- **The Logistics Depot** runs seven days a week, so its weekend load matches its workdays and it has the highest base-to-peak ratio (0.36).
- A hypothetical 10% cut in off-hours energy would save about 12,847 kWh (SAR 3,212 under the stated rate). This is a scenario, not a measured saving.

## Detection and model performance

**Rule:** flag an hour when consumption is more than **1.65×** the median for the same facility, hour of day and weekend status, **and** at least **6 kWh** above that median.

| Measure | Result |
|---|---:|
| Hours flagged | 80 |
| Injected test spikes | 78 |
| Flags matching an injected spike | 76 |
| Precision | 95.0% |
| Recall | 97.4% |

The spikes were injected into the synthetic data only to evaluate the rule. The rule itself never sees them, and a test shuffles that column to prove it.

**Load model:** `energy ≈ base + cooling × max(temperature − 27 °C, 0) + occupied × operating_hour`. Fitted per facility with R² between 0.965 and 0.988, it recovers the simulated cooling coefficients within 0.04 kWh per °C.

## Dataset

`data/synthetic_energy_hourly.csv`: 8,832 rows (92 days × 24 hours × 4 facilities), 1 July to 30 September 2026.

| Column | Description |
|---|---|
| `timestamp` | Hour start |
| `site` | Facility name |
| `temperature_c_simulated` | Simulated outdoor temperature (°C) |
| `is_weekend` | Friday or Saturday |
| `is_operating_hour` | Inside the facility's configured schedule |
| `energy_kwh` | Hourly consumption |
| `simulated_spike` | Ground truth for evaluating the detection rule only |

The generator (`energy_insights/simulate.py`, seed `20261102`) rebuilds the identical file with `python main.py --regenerate`.

## Technologies

Python · pandas · NumPy · Matplotlib · pytest · Ruff · HTML/CSS/JavaScript (SVG charts, no framework) · GitHub Actions · GitHub Pages

## Run it

```bash
pip install -r requirements.txt
python main.py                 # refresh every output from the bundled dataset
python main.py --regenerate    # rebuild the seeded dataset first
```

View the dashboard locally:

```bash
python -m http.server 8000 --directory docs
# open http://localhost:8000
```

Run the checks:

```bash
pip install pytest ruff
ruff check . && pytest -q
```

## Project structure

```
energy_insights/   simulate, validate and analyse; charts, report and dashboard data
tests/             22 tests covering data, rule, indicators, model and pipeline
data/              synthetic hourly dataset
output/            CSV summaries, run report and static dashboard image
docs/              interactive dashboard served by GitHub Pages
main.py            command-line entry point
```

## Outputs

| File | Content |
|---|---|
| `output/results_report.md` | Full run report with caveats |
| `output/site_summary.csv` | Totals, off-hours energy and flags per facility |
| `output/high_load_flags.csv` | Every flagged hour with typical and excess kWh |
| `output/load_drivers.csv` | Regression coefficients and R² per facility |
| `output/efficiency_indicators.csv` | Baseload, peak and ratio indicators |
| `output/energy_dashboard.png` | Static four-panel summary |
| `docs/data/dashboard.json` | Data feed for the web dashboard |

## Limitations

- All readings, temperatures and schedules are simulated.
- SAR 0.25/kWh is an illustrative rate, not an official Saudi tariff.
- Off-hours energy is not automatically waste: cooling, security and equipment may need to run.
- High-load flags are prompts for review, not confirmed faults.

## Author

**Ahmed Aljabri**
Data Analytics | Business Intelligence | Artificial Intelligence
[GitHub](https://github.com/AAhmed339) · [Portfolio](https://aahmed339.github.io)
