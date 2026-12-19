# HUMAN-ZONE: ditulis manual, AI hanya boleh menjelaskan/me-review


def anova_table(data, factor, trait):
    bersih = data[[factor, trait]].dropna()
    warnings = {}
    if bersih.empty:
        warnings["Warning"] = "tidak ada data valid"
        return warnings
    sire = len(bersih[factor].unique().tolist())
    if sire < 2:
        warnings["Warning"] = f"Minimal 2 faktor diperlukan, hanya {sire} faktor valid"
        return warnings
    group_sire = bersih.groupby(factor)[trait].agg(["sum", "count"])
    jumlah_anak_per_pejantan = group_sire["count"]
    jumlah_total_anak = len(bersih)
    jumlah_total_anak_kuadrat = (jumlah_anak_per_pejantan**2).sum()
    k = (1 / (sire - 1)) * (
        jumlah_total_anak - (jumlah_total_anak_kuadrat / jumlah_total_anak)
    )
    jumlah_data = bersih[trait].sum()
    jumlah_data_kuadrat = (bersih[trait] ** 2).sum()
    antar_pejantan = ((group_sire["sum"] ** 2) / group_sire["count"]).sum()
    faktor_koreksi = (jumlah_data**2) / jumlah_total_anak
    ss_sire = antar_pejantan - faktor_koreksi
    ss_individu = jumlah_data_kuadrat - antar_pejantan
    df_sire = sire - 1
    df_individu = jumlah_total_anak - sire
    ms_sire = ss_sire / df_sire
    ms_individu = ss_individu / df_individu
    return {
        "ss_sire": ss_sire,
        "ss_individu": ss_individu,
        "ms_sire": ms_sire,
        "ms_individu": ms_individu,
        "k": k,
        "s": sire,
        "n_valid": jumlah_total_anak,
        "average": (jumlah_data / jumlah_total_anak),
    }


def estimate_heritability(data, factor, traits):
    result = {}
    n_total = len(data)
    data = data.dropna(subset=[factor])
    for trait in traits:
        anova = anova_table(data, factor, trait)
        if "Warning" in anova:
            result[trait] = anova
            continue
        sigma_s = (anova["ms_sire"] - anova["ms_individu"]) / anova["k"]
        if sigma_s < 0:
            result[trait] = {
                "heritability": 0,
                "SE": 0,
                "ms_sire": anova["ms_sire"],
                "ms_individu": anova["ms_individu"],
                "k": anova["k"],
                "n_valid": anova["n_valid"],
                "n_total": n_total,
                "n_missing": (n_total - anova["n_valid"]),
                "n_groups": anova["s"],
                "Warning": f"Komponen ragam negatif untuk {trait}",
            }
            continue
        t = sigma_s / (sigma_s + anova["ms_individu"])
        heritability = (4 * sigma_s) / (sigma_s + anova["ms_individu"])
        se = 4 * (
            pow(
                (
                    (2 * (1 - t) * pow((1 + (anova["k"] - 1) * t), 2))
                    / (anova["k"] * (anova["k"] - 1) * (anova["s"] - 1))
                ),
                0.5,
            )
        )
        result[trait] = {
            "heritability": heritability,
            "SE": se,
            "ms_sire": anova["ms_sire"],
            "ms_individu": anova["ms_individu"],
            "k": anova["k"],
            "n_valid": anova["n_valid"],
            "n_total": n_total,
            "n_missing": (n_total - anova["n_valid"]),
            "n_groups": anova["s"],
            "average": anova["average"],
        }
    return result
