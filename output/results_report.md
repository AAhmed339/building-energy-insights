# Building Energy Insights — Verified run

**Data:** Synthetic, deterministic (seed 20261102); NOT measured utility data.
**Period:** 2026-07-01 to 2026-09-30 inclusive, hourly. Saudi weekend Fri–Sat.

| Metric | Result |
|---|---:|
| Hourly records | 8,832 |
| Facilities | 4 |
| Days | 92 |
| Total energy | 314,445.20 kWh |
| Illustrative cost (SAR 0.25/kWh) | 78,611.30 SAR |
| Off-hours consumption | 128,468.04 kWh (40.86%) |
| Hypothetical 10% reduction in off-hours consumption | 12,846.80 kWh |
| Hypothetical cost saving under stated tariff | 3,211.70 SAR |
| Detected high-load hours | 80 |
| Injected simulated spikes | 78 |
| Correctly detected injected spikes | 76 |
| Precision vs injected spikes | 95.0% |
| Recall vs injected spikes | 97.4% |

## Load drivers per facility (least squares, flagged hours excluded)

`energy_kwh ≈ base + cooling × max(temperature − 27 °C, 0) + occupied × operating_hour`

| Facility | Base kWh | Cooling kWh per °C | Occupied kWh | R² |
|---|---:|---:|---:|---:|
| Administration Office | 13.57 | 2.27 | 19.42 | 0.979 |
| Logistics Depot | 20.05 | 2.22 | 14.71 | 0.978 |
| Service Center | 15.99 | 2.89 | 22.10 | 0.988 |
| Training Hub | 9.15 | 1.76 | 14.34 | 0.965 |

## Efficiency indicators

| Facility | Night baseload kWh | Peak (P95) kWh | Base-to-peak | Weekend ÷ workday (daily kWh) | kWh per operating hour |
|---|---:|---:|---:|---:|---:|
| Administration Office | 15.9 | 59.6 | 0.27 | 0.79 | 122.2 |
| Logistics Depot | 22.5 | 61.9 | 0.36 | 1.00 | 65.8 |
| Service Center | 19.1 | 72.4 | 0.26 | 0.76 | 117.3 |
| Training Hub | 11.3 | 44.5 | 0.25 | 0.79 | 98.8 |

**Important:** Off-hours consumption is not automatically waste. Site operating schedules are simulated assumptions; equipment and cooling may be needed when a site is closed. Savings are hypothetical, not measured or guaranteed. High-load flags are heuristic indicators for review, not confirmed faults.

**Rule:** Flag if hourly consumption is more than 1.65× the median for the same facility, hour and weekend status, AND more than 6 kWh above that median. Ground-truth simulated spikes are never used to compute the flags.

**Outputs:** `energy_dashboard.png`, `site_summary.csv`, `high_load_flags.csv`, `load_drivers.csv`, `efficiency_indicators.csv`, `../docs/data/dashboard.json`.
