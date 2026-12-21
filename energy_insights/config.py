"""Project-wide constants. Every value here is an explicit, documented assumption."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"
WEB_DATA_DIR = ROOT / "docs" / "data"
DATASET_PATH = DATA_DIR / "synthetic_energy_hourly.csv"

SEED = 20261102
PERIOD_START = "2026-07-01"
PERIOD_END = "2026-09-30 23:00:00"

# Illustrative assumption, NOT an official utility tariff.
TARIFF_SAR_PER_KWH = 0.25
HYPOTHETICAL_OFFHOURS_REDUCTION = 0.10

# Saudi weekend: Friday (4) and Saturday (5), with Monday = 0.
WEEKEND_DAYS = (4, 5)

# Outdoor temperature above which cooling load is assumed to start (degrees C).
COOLING_BALANCE_POINT_C = 27.0

# High-load rule: flag when consumption exceeds BOTH thresholds against the
# median of the same facility, hour of day and weekend status.
HIGH_LOAD_RATIO = 1.65
HIGH_LOAD_MIN_EXCESS_KWH = 6.0

# Simulated facility profiles (kWh per hour).
#   base      constant load
#   cooling   extra kWh per degree above the cooling balance point
#   occupied  extra load during operating hours
#   start/end operating window [start, end)
#   weekend   whether the site also operates on Fri/Sat
SITES = {
    "Administration Office": {"base": 13.5, "cooling": 2.3, "occupied": 19.0, "start": 8, "end": 17, "weekend": False},
    "Service Center": {"base": 16.0, "cooling": 2.9, "occupied": 22.0, "start": 8, "end": 20, "weekend": False},
    "Training Hub": {"base": 9.0, "cooling": 1.8, "occupied": 14.0, "start": 9, "end": 17, "weekend": False},
    "Logistics Depot": {"base": 20.0, "cooling": 2.2, "occupied": 15.0, "start": 6, "end": 22, "weekend": True},
}
