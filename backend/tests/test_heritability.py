import json
from pathlib import Path

import pandas as pd
import pytest

from app.services.heritability import anova_table, estimate_heritability

BACKEND = Path(__file__).parent.parent


def test_mainan():
    data = {
        "sire": ["ujang", "janaka", "ujang", "buser", "janaka", "buser", "ujang"],
        "birth_weight": [2.3, 1.9, 2.1, 2.2, 2.3, 1.74, 2.08],
    }
    data = pd.DataFrame(data)
    hasil = anova_table(data, "sire", "birth_weight")
    assert pytest.approx(hasil["ss_sire"], abs=1e-4) == 0.0437
    assert pytest.approx(hasil["ss_individu"], abs=1e-4) == 0.2154
    assert pytest.approx(hasil["ms_sire"], abs=1e-4) == 0.0218
    assert pytest.approx(hasil["ms_individu"], abs=1e-4) == 0.0539
    assert pytest.approx(hasil["k"], abs=1e-4) == 2.2857


def test_ragam_negatif():
    data = {
        "sire": ["ujang", "janaka", "ujang", "buser", "janaka", "buser", "ujang"],
        "birth_weight": [2.3, 1.9, 2.1, 2.2, 2.3, 1.74, 2.08],
    }
    data = pd.DataFrame(data)
    hasil = estimate_heritability(data, "sire", ["birth_weight"])
    result = hasil["birth_weight"]
    assert "Warning" in result
    assert result["heritability"] == 0
    assert result["SE"] == 0


def test_heritabilty():
    data = pd.read_csv(BACKEND / "data" / "demo.csv")

    with open(
        BACKEND / "tests" / "golden" / "heritability.json", encoding="utf-8"
    ) as f:
        json_data = json.load(f)
    traits = ["birth_weight", "weaning_weight", "average_daily_gain"]
    hasil = estimate_heritability(data, "sire", traits)
    for key, value in json_data.items():
        result = hasil[key]
        assert value["h2"] == pytest.approx(result["heritability"], abs=1e-6)
        assert value["SE"] == pytest.approx(result["SE"], abs=1e-6)
        assert value["MSs"] == pytest.approx(result["ms_sire"], abs=1e-6)
        assert value["MSw"] == pytest.approx(result["ms_individu"], abs=1e-6)
        assert value["k"] == pytest.approx(result["k"], abs=1e-6)
        assert value["nValid"] == pytest.approx(result["n_valid"], abs=1e-6)
        assert value["nGroups"] == pytest.approx(result["n_groups"], abs=1e-6)
        assert value["average"] == pytest.approx(result["average"], abs=1e-6)
