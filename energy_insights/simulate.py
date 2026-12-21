"""Deterministic generator for the synthetic hourly dataset."""
import numpy as np
import pandas as pd

from .config import COOLING_BALANCE_POINT_C, PERIOD_END, PERIOD_START, SEED, SITES, WEEKEND_DAYS

COLUMNS = ["timestamp", "site", "temperature_c_simulated", "is_weekend",
           "is_operating_hour", "energy_kwh", "simulated_spike"]


def create_synthetic_data(seed: int = SEED) -> pd.DataFrame:
    """Generate 92 days of hourly simulated consumption with seeded spikes.

    The random draw order is part of the contract: changing it changes the
    published dataset, so keep it identical when editing this function.
    """
    rng = np.random.default_rng(seed)
    hours = pd.date_range(PERIOD_START, PERIOD_END, freq="h")
    n = len(hours)
    h = hours.hour.to_numpy()
    is_weekend = np.isin(hours.dayofweek.to_numpy(), WEEKEND_DAYS)
    seasonal = 1.7 * np.sin(np.arange(n) / 24 / 92 * np.pi)

    frames = []
    for site, p in SITES.items():
        operating = (h >= p["start"]) & (h < p["end"]) & (p["weekend"] | ~is_weekend)
        temp = 32 + 5.3 * np.sin((h - 8) * 2 * np.pi / 24) + seasonal + rng.normal(0, 0.8, n)
        kwh = (p["base"] + p["cooling"] * np.maximum(temp - COOLING_BALANCE_POINT_C, 0)
               + p["occupied"] * operating.astype(float) + rng.normal(0, 2.2, n))
        kwh = np.maximum(kwh, 1.0)
        # Known injected spikes exist only to evaluate the detection rule.
        injected = rng.random(n) < 0.009
        kwh[injected] *= rng.uniform(1.9, 2.55, injected.sum())
        frames.append(pd.DataFrame({
            "timestamp": hours, "site": site,
            "temperature_c_simulated": np.round(temp, 1),
            "is_weekend": is_weekend, "is_operating_hour": operating,
            "energy_kwh": np.round(kwh, 2), "simulated_spike": injected,
        }))
    df = pd.concat(frames, ignore_index=True)
    return df.sort_values(["timestamp", "site"]).reset_index(drop=True)[COLUMNS]
