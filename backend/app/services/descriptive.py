# HUMAN-ZONE: ditulis manual, AI hanya boleh menjelaskan/me-review
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd


def standard_deviation(data):

    sifat = data.dropna()
    if len(sifat) < 2:
        return float("nan")
    avg = sifat.mean()
    jarak = pow(sifat - avg, 2)
    sd = pow(jarak.sum() / (len(sifat) - 1), 0.5)

    return sd


def descriptive_analytics(data, factor: str, traits: list[str]):
    result = {
        "Traits": traits,
        factor: [],
        "nValid": [],
        "Average": [],
        "SD": [],
        "Max": [],
        "Min": [],
    }

    data = data.dropna(subset=[factor])

    for trait in traits:
        data_bersih = data[[factor, trait]].dropna(subset=[trait])
        result[factor].append(len(data_bersih[factor].unique().tolist()))
        result["nValid"].append(len(data_bersih))
        result["Average"].append(data_bersih[trait].mean())
        sd = standard_deviation(data_bersih[trait])
        result["SD"].append(sd)
        result["Max"].append(data_bersih[trait].max())
        result["Min"].append(data_bersih[trait].min())

    df = pd.DataFrame(result)
    df = df.apply(
        lambda col: col.map(
            lambda x: (
                Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if isinstance(x, float)
                else x
            )
        )
    )
    return df
