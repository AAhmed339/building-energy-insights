import pandas as pd
import pytest

from energy_insights import config
from energy_insights.analysis import (
    compute_metrics,
    cooling_sensitivity,
    high_load_flags,
    prepare,
    site_summary,
    validate,
)


def test_published_baseline_is_unchanged(prepared):
    m = compute_metrics(prepared)
    assert m["records"] == 8832 and m["days"] == 92 and m["sites"] == 4
    assert m["total_kwh"] == pytest.approx(314445.20, abs=0.01)
    assert m["offhours_pct"] == pytest.approx(40.86, abs=0.01)
    assert m["detected_count"] == 80
    assert m["injected_count"] == 78
    assert m["true_positive_count"] == 76


def test_cost_uses_stated_tariff(prepared):
    m = compute_metrics(prepared)
    assert m["estimated_cost_sar"] == pytest.approx(m["total_kwh"] * config.TARIFF_SAR_PER_KWH)
    assert m["hypothetical_saving_kwh"] == pytest.approx(m["offhours_kwh"] * 0.10)


def test_detection_ignores_ground_truth(raw, prepared):
    shuffled = raw.copy()
    shuffled["simulated_spike"] = shuffled["simulated_spike"].sample(frac=1, random_state=0).to_numpy()
    assert prepare(shuffled)["anomaly_detected"].equals(prepared["anomaly_detected"])


def test_rule_thresholds_hold_for_every_flag(prepared):
    flags = high_load_flags(prepared)
    assert (flags["energy_kwh"] > flags["typical_kwh"] * config.HIGH_LOAD_RATIO - 0.01).all()
    assert (flags["excess_kwh"] > config.HIGH_LOAD_MIN_EXCESS_KWH - 0.01).all()


def test_site_summary_reconciles_with_total(prepared):
    s = site_summary(prepared)
    assert s["total_kwh"].sum() == pytest.approx(prepared["energy_kwh"].sum())
    assert s["flagged_hours"].sum() == prepared["anomaly_detected"].sum()
    assert s["offhours_share_pct"].between(0, 100).all()


def test_load_drivers_recover_simulated_parameters(prepared):
    fit = cooling_sensitivity(prepared).set_index("site")
    for site, p in config.SITES.items():
        assert fit.loc[site, "cooling_kwh_per_c"] == pytest.approx(p["cooling"], abs=0.15)
        assert fit.loc[site, "occupied_kwh"] == pytest.approx(p["occupied"], abs=0.6)
        assert fit.loc[site, "r2"] > 0.9


def test_string_booleans_are_parsed():
    df = pd.DataFrame({
        "timestamp": ["2026-07-03 10:00", "2026-07-04 10:00"], "site": ["A", "A"],
        "temperature_c_simulated": [30.0, 31.0], "is_weekend": ["True", "false"],
        "is_operating_hour": ["False", "TRUE"], "energy_kwh": [10.0, 12.0], "simulated_spike": ["False", "False"],
    })
    d = prepare(df)
    assert d["is_weekend"].tolist() == [True, False]
    assert d["is_operating_hour"].tolist() == [False, True]


@pytest.mark.parametrize("mutate, message", [
    (lambda df: df.drop(columns="energy_kwh"), "missing columns"),
    (lambda df: df.assign(energy_kwh=-1.0), "non-negative"),
    (lambda df: pd.concat([df, df.head(1)]), "Duplicate"),
    (lambda df: df.assign(site=None), "empty values"),
])
def test_validate_rejects_bad_data(raw, mutate, message):
    with pytest.raises(ValueError, match=message):
        validate(mutate(raw.head(50).copy()))


def test_efficiency_indicators_are_sane(prepared):
    from energy_insights.analysis import efficiency_indicators
    e = efficiency_indicators(prepared).set_index("site")
    assert (e["base_to_peak"].between(0, 1)).all()
    assert (e["baseload_kwh"] < e["peak_kwh"]).all()
    # The depot runs seven days a week; office-type sites drop at the weekend.
    assert e.loc["Logistics Depot", "weekend_vs_workday"] == pytest.approx(1.0, abs=0.05)
    assert e.loc["Administration Office", "weekend_vs_workday"] < 0.85


def test_load_decomposition_explains_total(prepared):
    from energy_insights.analysis import load_decomposition
    dec = load_decomposition(prepared, cooling_sensitivity(prepared))
    pct = dec[["base_pct", "cooling_pct", "occupied_pct"]].sum(axis=1)
    assert pct.round(6).eq(100).all()
    totals = prepared.groupby("site")["energy_kwh"].sum()
    # Spikes are the only unmodelled load, so the residual stays small and positive.
    assert (dec.set_index("site")["unexplained_kwh"] / totals).between(-0.01, 0.03).all()
