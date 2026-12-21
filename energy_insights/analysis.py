"""Analysis layer: data validation, high-load detection, KPIs and summaries."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    COOLING_BALANCE_POINT_C,
    HIGH_LOAD_MIN_EXCESS_KWH,
    HIGH_LOAD_RATIO,
    HYPOTHETICAL_OFFHOURS_REDUCTION,
    TARIFF_SAR_PER_KWH,
)
from .simulate import COLUMNS

BOOL_COLUMNS = ["is_weekend", "is_operating_hour", "simulated_spike"]


def _to_bool(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    return series.astype(str).str.strip().str.lower().isin(["true", "1"])


def validate(df: pd.DataFrame) -> None:
    """Raise ValueError when the dataset breaks the expected schema."""
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing columns: {missing}")
    if df[COLUMNS].isna().any().any():
        raise ValueError("Dataset contains empty values")
    if (pd.to_numeric(df["energy_kwh"], errors="coerce") < 0).any():
        raise ValueError("energy_kwh must be non-negative")
    if df.duplicated(["timestamp", "site"]).any():
        raise ValueError("Duplicate (timestamp, site) readings found")


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Validate, type-cast and add calendar and high-load columns.

    The high-load rule compares each reading with the median of the same
    facility, hour of day and weekend status. It never reads simulated_spike.
    """
    validate(df)
    d = df.copy()
    d["timestamp"] = pd.to_datetime(d["timestamp"])
    for col in BOOL_COLUMNS:
        d[col] = _to_bool(d[col])
    d["hour"] = d["timestamp"].dt.hour
    d["month"] = d["timestamp"].dt.strftime("%Y-%m")
    d["day"] = d["timestamp"].dt.floor("D")
    typical = d.groupby(["site", "hour", "is_weekend"])["energy_kwh"].transform("median")
    d["typical_kwh"] = typical
    d["anomaly_detected"] = ((d["energy_kwh"] > typical * HIGH_LOAD_RATIO)
                             & (d["energy_kwh"] > typical + HIGH_LOAD_MIN_EXCESS_KWH))
    return d


def compute_metrics(d: pd.DataFrame) -> dict:
    total = float(d["energy_kwh"].sum())
    offhours = float(d.loc[~d["is_operating_hour"], "energy_kwh"].sum())
    detected = d["anomaly_detected"]
    n_detected = int(detected.sum())
    n_injected = int(d["simulated_spike"].sum())
    tp = int((detected & d["simulated_spike"]).sum())
    saving_kwh = offhours * HYPOTHETICAL_OFFHOURS_REDUCTION
    return {
        "records": int(len(d)),
        "days": int(d["day"].nunique()),
        "sites": int(d["site"].nunique()),
        "period_start": d["timestamp"].min().strftime("%Y-%m-%d"),
        "period_end": d["timestamp"].max().strftime("%Y-%m-%d"),
        "total_kwh": total,
        "estimated_cost_sar": total * TARIFF_SAR_PER_KWH,
        "offhours_kwh": offhours,
        "offhours_pct": offhours / total * 100 if total else 0.0,
        "hypothetical_saving_kwh": saving_kwh,
        "hypothetical_saving_sar": saving_kwh * TARIFF_SAR_PER_KWH,
        "detected_count": n_detected,
        "injected_count": n_injected,
        "true_positive_count": tp,
        "precision_pct": tp / max(1, n_detected) * 100,
        "recall_pct": tp / max(1, n_injected) * 100,
    }


def site_summary(d: pd.DataFrame) -> pd.DataFrame:
    by_site = (d.groupby("site")
                 .agg(total_kwh=("energy_kwh", "sum"), flagged_hours=("anomaly_detected", "sum"))
                 .reset_index())
    off = d.loc[~d["is_operating_hour"]].groupby("site")["energy_kwh"].sum()
    by_site["offhours_kwh"] = by_site["site"].map(off).fillna(0.0)
    by_site["offhours_share_pct"] = 100 * by_site["offhours_kwh"] / by_site["total_kwh"]
    return by_site


def high_load_flags(d: pd.DataFrame) -> pd.DataFrame:
    cols = ["timestamp", "site", "energy_kwh", "typical_kwh", "simulated_spike"]
    flags = d.loc[d["anomaly_detected"], cols].copy()
    flags["typical_kwh"] = flags["typical_kwh"].round(2)
    flags["excess_kwh"] = (flags["energy_kwh"] - flags["typical_kwh"]).round(2)
    return flags.reset_index(drop=True)


def cooling_sensitivity(d: pd.DataFrame) -> pd.DataFrame:
    """Estimate each site's load drivers with ordinary least squares.

    energy_kwh ~ base + cooling * max(temp - balance_point, 0) + occupied * operating

    Flagged high-load hours are excluded so that spikes do not bias the fit.
    """
    rows = []
    for site, g in d.loc[~d["anomaly_detected"]].groupby("site"):
        cdh = np.maximum(g["temperature_c_simulated"].to_numpy() - COOLING_BALANCE_POINT_C, 0)
        X = np.column_stack([np.ones(len(g)), cdh, g["is_operating_hour"].to_numpy(float)])
        y = g["energy_kwh"].to_numpy()
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        pred = X @ coef
        r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        rows.append({"site": site, "base_kwh": coef[0], "cooling_kwh_per_c": coef[1],
                     "occupied_kwh": coef[2], "r2": r2})
    return pd.DataFrame(rows)


def efficiency_indicators(d: pd.DataFrame) -> pd.DataFrame:
    """Common building-energy KPIs per facility.

    baseload_kwh          median hourly load between 01:00 and 04:59 (night floor)
    peak_kwh              95th percentile hourly load
    base_to_peak          baseload / peak; high values mean a heavy always-on load
    weekend_vs_workday    mean daily kWh on Fri/Sat divided by Sun-Thu
    kwh_per_operating_hr  total energy divided by configured operating hours
    """
    rows = []
    for site, g in d.groupby("site"):
        base = float(g.loc[g["hour"].between(1, 4), "energy_kwh"].median())
        peak = float(g["energy_kwh"].quantile(0.95))
        daily = g.groupby(["day", "is_weekend"])["energy_kwh"].sum().reset_index()
        wk = daily.groupby("is_weekend")["energy_kwh"].mean()
        op_hours = int(g["is_operating_hour"].sum())
        rows.append({
            "site": site, "baseload_kwh": base, "peak_kwh": peak, "base_to_peak": base / peak,
            "weekend_vs_workday": float(wk.get(True, np.nan) / wk.get(False, np.nan)),
            "kwh_per_operating_hr": float(g["energy_kwh"].sum()) / max(1, op_hours),
        })
    return pd.DataFrame(rows)


def load_decomposition(d: pd.DataFrame, drivers: pd.DataFrame) -> pd.DataFrame:
    """Split each facility's modelled energy into base, cooling and occupancy kWh."""
    rows = []
    fit = drivers.set_index("site")
    for site, g in d.groupby("site"):
        c = fit.loc[site]
        cdh = np.maximum(g["temperature_c_simulated"] - COOLING_BALANCE_POINT_C, 0).sum()
        parts = {"base": c.base_kwh * len(g), "cooling": c.cooling_kwh_per_c * cdh,
                 "occupied": c.occupied_kwh * g["is_operating_hour"].sum()}
        modelled = sum(parts.values())
        rows.append({"site": site, **{f"{k}_kwh": v for k, v in parts.items()},
                     **{f"{k}_pct": 100 * v / modelled for k, v in parts.items()},
                     "unexplained_kwh": float(g["energy_kwh"].sum()) - modelled})
    return pd.DataFrame(rows)
