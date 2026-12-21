import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from energy_insights import config  # noqa: E402
from energy_insights.analysis import prepare  # noqa: E402


@pytest.fixture(scope="session")
def raw():
    return pd.read_csv(config.DATASET_PATH)


@pytest.fixture(scope="session")
def prepared(raw):
    return prepare(raw)
