"""Check the Python port against the results of the original R script."""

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

# folder with the data and the results of the R script
FOLDER = Path(__file__).parent.parent / "penguins"

# data used by every test
peng = clean_penguins(pd.read_csv(FOLDER / "penguins.csv"))


def test_clean():
    # R keeps 333 rows out of 344
    assert len(peng) == 333


def test_summaries():
    r = pd.read_csv(FOLDER / "results" / "summaries.csv")
    py = summary_by_species(peng, "body_mass")
    r = r[r["variable"] == "body_mass"]
    assert np.allclose(py["mean"], r["mean"])
    assert np.allclose(py["sd"], r["sd"])


def test_unusual_mass():
    r = pd.read_csv(FOLDER / "results" / "unusual_mass.csv")
    z = peng.groupby("species")["body_mass"].transform(zscore)
    assert np.allclose(sorted(z[abs(z) > 2.5]), sorted(r["body_mass_z"]))


def test_mass_model():
    r = pd.read_csv(FOLDER / "results" / "mass_model.csv")
    py = fit_mass_model(peng)
    assert np.allclose(sorted(py["estimate"]), sorted(r["estimate"]))


def test_bootstrap():
    r = pd.read_csv(FOLDER / "results" / "gentoo_boot.csv")
    gentoo = peng[peng["species"] == "Gentoo"]
    diffs = boot_diff(gentoo["body_mass"], gentoo["sex"], seed=42)
    lower, upper = np.quantile(diffs, [0.025, 0.975])
    # R and Python use different random numbers: the interval is only close
    assert abs(lower - r["lower"][0]) < 25
    assert abs(upper - r["upper"][0]) < 25
