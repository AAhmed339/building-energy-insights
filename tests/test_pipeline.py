import json
import shutil

from energy_insights import config
from energy_insights.pipeline import run


def test_end_to_end_outputs(tmp_path):
    dataset = tmp_path / "data" / "energy.csv"
    dataset.parent.mkdir()
    shutil.copy(config.DATASET_PATH, dataset)
    out, web = tmp_path / "out", tmp_path / "web"
    result = run(dataset=dataset, out_dir=out, web_dir=web)
    for name in ["site_summary.csv", "high_load_flags.csv", "load_drivers.csv",
                 "results_report.md", "energy_dashboard.png"]:
        assert (out / name).stat().st_size > 0, name
    assert "314,445.20 kWh" in result["report"]

    payload = json.loads((web / "dashboard.json").read_text(encoding="utf-8"))
    assert len(payload["days"]) == 92
    assert len(payload["sites"]) == 4
    assert len(payload["flags"]) == payload["metrics"]["detected_count"] == 80
    for site in payload["sites"]:
        assert len(site["carpet"]) == 92 and all(len(r) == 24 for r in site["carpet"])
        assert len(site["profile"]["workday"]) == len(site["profile"]["weekend"]) == 24


def test_regenerate_creates_missing_dataset(tmp_path):
    dataset = tmp_path / "fresh.csv"
    run(dataset=dataset, out_dir=tmp_path / "o", web_dir=tmp_path / "w", png=False)
    assert dataset.exists()
    assert not (tmp_path / "o" / "energy_dashboard.png").exists()


def test_bundled_web_data_is_current(tmp_path):
    run(out_dir=tmp_path / "o", web_dir=tmp_path / "w", png=False)
    fresh = json.loads((tmp_path / "w" / "dashboard.json").read_text(encoding="utf-8"))
    bundled = json.loads((config.WEB_DATA_DIR / "dashboard.json").read_text(encoding="utf-8"))
    # Summation order can differ across NumPy builds, so allow last-digit rounding drift.
    assert _close(fresh, bundled), "Run `python main.py` to refresh docs/data/dashboard.json"


def _close(a, b, tol=0.11):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_close(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(_close(x, y, tol) for x, y in zip(a, b, strict=True))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= max(tol, 1e-6 * abs(b))
    return a == b
