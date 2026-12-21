import numpy as np
import pandas as pd

from energy_insights import config
from energy_insights.simulate import COLUMNS, create_synthetic_data


def test_shape_and_columns():
    df = create_synthetic_data()
    assert list(df.columns) == COLUMNS
    assert len(df) == 92 * 24 * len(config.SITES) == 8832
    assert df["timestamp"].min() == pd.Timestamp("2026-07-01 00:00")
    assert df["timestamp"].max() == pd.Timestamp("2026-09-30 23:00")


def test_deterministic_for_same_seed():
    pd.testing.assert_frame_equal(create_synthetic_data(), create_synthetic_data())
    assert not create_synthetic_data(seed=1)["energy_kwh"].equals(create_synthetic_data()["energy_kwh"])


def test_matches_bundled_dataset(raw):
    fresh = create_synthetic_data()
    assert np.allclose(fresh["energy_kwh"].to_numpy(), raw["energy_kwh"].to_numpy())
    assert (fresh["site"].to_numpy() == raw["site"].to_numpy()).all()


def test_saudi_weekend_is_friday_and_saturday():
    df = create_synthetic_data()
    weekend_days = set(df.loc[df["is_weekend"], "timestamp"].dt.day_name())
    assert weekend_days == {"Friday", "Saturday"}


def test_closed_sites_do_not_operate_on_weekend():
    df = create_synthetic_data()
    closed = [s for s, p in config.SITES.items() if not p["weekend"]]
    assert not df.loc[df["site"].isin(closed) & df["is_weekend"], "is_operating_hour"].any()


def test_energy_is_positive():
    assert (create_synthetic_data()["energy_kwh"] >= 1.0).all()
