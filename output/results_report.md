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

**Important:** Off-hours consumption is not automatically waste. Site operating schedules are simulated assumptions; equipment and cooling may be needed when a site is closed. Savings are hypothetical, not measured or guaranteed. High-load flags are heuristic indicators for review, not confirmed faults.

**Rule:** Flag if hourly consumption is more than 1.65× the median for the same facility, hour and weekend status, AND more than 6 kWh above that median. Ground-truth simulated spikes are never used to compute the flags.

**Outputs:** `energy_dashboard.png`, `site_summary.csv`, `high_load_flags.csv`.
