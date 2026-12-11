"""Run the penguins analysis in Python and write the results to results/."""

from pathlib import Path

import numpy as np
import pandas as pd

from penguins_py.analysis import (
    boot_diff,
    clean_penguins,
    fit_mass_model,
    summary_by_species,
    zscore,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "penguins" / "penguins.csv"
OUT = ROOT / "results"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    penguins = pd.read_csv(DATA)

    # --- cleaning ---
    peng = clean_penguins(penguins)
    print("Rows kept:", len(peng), "of", len(penguins))
    print(peng["species"].value_counts().sort_index())

    # --- summaries by species ---
    tables = []
    for var in ["bill_len", "flipper_len", "body_mass"]:
        s = summary_by_species(peng, var)
        s["variable"] = var
        tables.append(s)
    summaries = pd.concat(tables, ignore_index=True)
    summaries.to_csv(OUT / "summaries.csv", index=False)

    # --- measurements standardised within species ---
    for var in ["bill_len", "flipper_len", "body_mass"]:
        peng[var + "_z"] = peng.groupby("species")[var].transform(zscore)

    unusual = peng.loc[
        peng["body_mass_z"].abs() > 2.5, ["species", "sex", "body_mass", "body_mass_z"]
    ]
    print(unusual)
    # row number in the original file, counted from 1 as in R
    unusual.index = unusual.index + 1
    unusual.to_csv(OUT / "unusual_mass.csv", index_label="row")

    # --- body mass model ---
    coefs = fit_mass_model(peng)
    print(coefs)
    coefs.to_csv(OUT / "mass_model.csv", index=False)

    # --- bootstrap: male - female difference in body mass, Gentoo ---
    gentoo = peng[peng["species"] == "Gentoo"]
    male = gentoo.loc[gentoo["sex"] == "male", "body_mass"]
    female = gentoo.loc[gentoo["sex"] == "female", "body_mass"]
    obs = male.mean() - female.mean()
    diffs = boot_diff(gentoo["body_mass"], gentoo["sex"], seed=42)
    lower, upper = np.quantile(diffs, [0.025, 0.975])
    print(f"Gentoo, male - female: {obs} g, 95% CI {lower} - {upper}")
    pd.DataFrame({"estimate": [obs], "lower": [lower], "upper": [upper]}).to_csv(
        OUT / "gentoo_boot.csv", index=False
    )


if __name__ == "__main__":
    main()
