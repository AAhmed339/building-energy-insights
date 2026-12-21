"""Compact JSON payload consumed by the static web dashboard in docs/."""
import json
from pathlib import Path

import pandas as pd

from .config import HIGH_LOAD_MIN_EXCESS_KWH, HIGH_LOAD_RATIO, SEED, SITES, TARIFF_SAR_PER_KWH

ALL = "All facilities"


def _r(values, nd=1):
    return [round(float(v), nd) for v in values]


def _profile(g: pd.DataFrame) -> dict:
    p = g.groupby(["is_weekend", "hour"])["energy_kwh"].mean()
    return {"workday": _r(p.loc[False]), "weekend": _r(p.loc[True])}


def _daily(g: pd.DataFrame) -> dict:
    daily = g.groupby("day").agg(kwh=("energy_kwh", "sum"), temp=("temperature_c_simulated", "mean"),
                                 flags=("anomaly_detected", "sum"))
    return {"kwh": _r(daily["kwh"]), "temp": _r(daily["temp"]), "flags": [int(x) for x in daily["flags"]]}


def build_payload(d: pd.DataFrame, metrics: dict, summary: pd.DataFrame,
                  flags: pd.DataFrame, sensitivity: pd.DataFrame, efficiency: pd.DataFrame,
                  decomposition: pd.DataFrame) -> dict:
    days = sorted(d["day"].unique())
    sites = []
    for row in summary.itertuples():
        s = sensitivity.set_index("site").loc[row.site]
        cfg = SITES[row.site]
        e = efficiency.set_index("site").loc[row.site]
        dec = decomposition.set_index("site").loc[row.site]
        g = d[d["site"] == row.site]
        carpet = g.pivot_table(index="day", columns="hour", values="energy_kwh").reindex(days)
        sites.append({
            "name": row.site,
            "total_kwh": round(float(row.total_kwh), 2),
            "offhours_kwh": round(float(row.offhours_kwh), 2),
            "offhours_pct": round(float(row.offhours_share_pct), 2),
            "flagged_hours": int(row.flagged_hours),
            "schedule": {"start": cfg["start"], "end": cfg["end"], "weekend": cfg["weekend"]},
            "drivers": {"base": round(float(s.base_kwh), 2), "cooling": round(float(s.cooling_kwh_per_c), 2),
                        "occupied": round(float(s.occupied_kwh), 2), "r2": round(float(s.r2), 3)},
            "efficiency": {"baseload": round(float(e.baseload_kwh), 2), "peak": round(float(e.peak_kwh), 2),
                           "base_to_peak": round(float(e.base_to_peak), 3),
                           "weekend_vs_workday": round(float(e.weekend_vs_workday), 3),
                           "kwh_per_operating_hr": round(float(e.kwh_per_operating_hr), 2)},
            "split_pct": {k: round(float(dec[f"{k}_pct"]), 1) for k in ("base", "cooling", "occupied")},
            "profile": _profile(g),
            "daily": _daily(g),
            "carpet": [_r(r) for r in carpet.to_numpy()],
        })
    monthly = d.pivot_table(index="month", columns="site", values="energy_kwh", aggfunc="sum")
    return {
        "meta": {"seed": SEED, "tariff_sar_per_kwh": TARIFF_SAR_PER_KWH,
                 "rule": {"ratio": HIGH_LOAD_RATIO, "min_excess_kwh": HIGH_LOAD_MIN_EXCESS_KWH},
                 "weekend": ["Fri", "Sat"]},
        "metrics": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in metrics.items()},
        "days": [pd.Timestamp(x).strftime("%Y-%m-%d") for x in days],
        "all": {"name": ALL, "profile": _profile(d), "daily": _daily(d)},
        "sites": sites,
        "monthly": {"months": list(monthly.index),
                    "values": {c: _r(monthly[c], 0) for c in monthly.columns}},
        "flags": [{"t": r.timestamp.strftime("%Y-%m-%d %H:%M"), "site": r.site, "kwh": r.energy_kwh,
                   "typical": r.typical_kwh, "excess": r.excess_kwh, "injected": bool(r.simulated_spike)}
                  for r in flags.itertuples()],
    }


def write_payload(payload: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return path
