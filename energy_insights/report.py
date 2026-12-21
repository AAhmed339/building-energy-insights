"""Markdown run report."""
from .config import HIGH_LOAD_MIN_EXCESS_KWH, HIGH_LOAD_RATIO, SEED, TARIFF_SAR_PER_KWH


def render_report(m: dict, sensitivity, efficiency) -> str:
    sens_rows = "\n".join(
        f"| {r.site} | {r.base_kwh:.2f} | {r.cooling_kwh_per_c:.2f} | {r.occupied_kwh:.2f} | {r.r2:.3f} |"
        for r in sensitivity.itertuples())
    eff_rows = "\n".join(
        f"| {r.site} | {r.baseload_kwh:.1f} | {r.peak_kwh:.1f} | {r.base_to_peak:.2f} | {r.weekend_vs_workday:.2f} "
        f"| {r.kwh_per_operating_hr:.1f} |"
        for r in efficiency.itertuples())
    return f"""# Building Energy Insights — Verified run

**Data:** Synthetic, deterministic (seed {SEED}); NOT measured utility data.
**Period:** {m['period_start']} to {m['period_end']} inclusive, hourly. Saudi weekend Fri–Sat.

| Metric | Result |
|---|---:|
| Hourly records | {m['records']:,} |
| Facilities | {m['sites']} |
| Days | {m['days']} |
| Total energy | {m['total_kwh']:,.2f} kWh |
| Illustrative cost (SAR {TARIFF_SAR_PER_KWH:.2f}/kWh) | {m['estimated_cost_sar']:,.2f} SAR |
| Off-hours consumption | {m['offhours_kwh']:,.2f} kWh ({m['offhours_pct']:.2f}%) |
| Hypothetical 10% reduction in off-hours consumption | {m['hypothetical_saving_kwh']:,.2f} kWh |
| Hypothetical cost saving under stated tariff | {m['hypothetical_saving_sar']:,.2f} SAR |
| Detected high-load hours | {m['detected_count']} |
| Injected simulated spikes | {m['injected_count']} |
| Correctly detected injected spikes | {m['true_positive_count']} |
| Precision vs injected spikes | {m['precision_pct']:.1f}% |
| Recall vs injected spikes | {m['recall_pct']:.1f}% |

## Load drivers per facility (least squares, flagged hours excluded)

`energy_kwh ≈ base + cooling × max(temperature − 27 °C, 0) + occupied × operating_hour`

| Facility | Base kWh | Cooling kWh per °C | Occupied kWh | R² |
|---|---:|---:|---:|---:|
{sens_rows}

## Efficiency indicators

| Facility | Night baseload kWh | Peak (P95) kWh | Base-to-peak | Weekend ÷ workday (daily kWh) | kWh per operating hour |
|---|---:|---:|---:|---:|---:|
{eff_rows}

**Important:** Off-hours consumption is not automatically waste. Site operating schedules are simulated assumptions; equipment and cooling may be needed when a site is closed. Savings are hypothetical, not measured or guaranteed. High-load flags are heuristic indicators for review, not confirmed faults.

**Rule:** Flag if hourly consumption is more than {HIGH_LOAD_RATIO}× the median for the same facility, hour and weekend status, AND more than {HIGH_LOAD_MIN_EXCESS_KWH:g} kWh above that median. Ground-truth simulated spikes are never used to compute the flags.

**Outputs:** `energy_dashboard.png`, `site_summary.csv`, `high_load_flags.csv`, `load_drivers.csv`, `efficiency_indicators.csv`, `../docs/data/dashboard.json`.
"""
