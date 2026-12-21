"""End-to-end run: load or generate data, analyse, and write every output."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import config
from .analysis import (
    compute_metrics,
    cooling_sensitivity,
    efficiency_indicators,
    high_load_flags,
    load_decomposition,
    prepare,
    site_summary,
)
from .charts import draw_dashboard
from .report import render_report
from .simulate import create_synthetic_data
from .web import build_payload, write_payload


def run(dataset: Path = config.DATASET_PATH, out_dir: Path = config.OUTPUT_DIR,
        web_dir: Path = config.WEB_DATA_DIR, regenerate: bool = False, png: bool = True) -> dict:
    dataset.parent.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    if regenerate or not dataset.exists():
        create_synthetic_data().to_csv(dataset, index=False)

    d = prepare(pd.read_csv(dataset))
    metrics = compute_metrics(d)
    summary = site_summary(d)
    flags = high_load_flags(d)
    drivers = cooling_sensitivity(d)
    efficiency = efficiency_indicators(d)
    decomposition = load_decomposition(d, drivers)

    summary.round(2).to_csv(out_dir / "site_summary.csv", index=False)
    flags.to_csv(out_dir / "high_load_flags.csv", index=False)
    drivers.round(3).to_csv(out_dir / "load_drivers.csv", index=False)
    efficiency.round(3).to_csv(out_dir / "efficiency_indicators.csv", index=False)
    report = render_report(metrics, drivers, efficiency)
    (out_dir / "results_report.md").write_text(report, encoding="utf-8")
    write_payload(build_payload(d, metrics, summary, flags, drivers, efficiency, decomposition), web_dir / "dashboard.json")
    if png:
        draw_dashboard(d, metrics, out_dir / "energy_dashboard.png")
    return {"metrics": metrics, "report": report}
