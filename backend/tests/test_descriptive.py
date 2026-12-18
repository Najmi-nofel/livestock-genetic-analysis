import json
from pathlib import Path

import pandas as pd
import pytest

from app.services.descriptive import descriptive_analytics, standard_deviation


def test_sd():
    test = standard_deviation(pd.Series([400, 500, 450]))
    assert test == pytest.approx(50)


BACKEND = Path(__file__).parent.parent


def test_descriptive():
    data = pd.read_csv(BACKEND / "data" / "demo.csv")

    with open(BACKEND / "tests" / "golden" / "descriptive.json", encoding="utf-8") as f:
        json_data = json.load(f)
    traits = ["birth_weight", "weaning_weight", "average_daily_gain"]
    hasil = descriptive_analytics(data, "sire", traits)
    for trait, value in json_data.items():
        baris = hasil[hasil["Traits"] == trait].iloc[0]
        assert value["sire"] == int(baris["sire"])
        assert value["nValid"] == int(baris["nValid"])
        assert float(value["average"]) == pytest.approx(
            float(baris["Average"]), abs=0.005
        )
        assert float(value["SD"]) == pytest.approx(float(baris["SD"]), abs=0.005)
        assert float(value["maxValue"]) == pytest.approx(float(baris["Max"]), abs=0.005)
        assert float(value["minValue"]) == pytest.approx(float(baris["Min"]), abs=0.005)
