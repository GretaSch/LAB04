

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from penguins_py.analysis import (
    boot_diff,
    clean_penguins,
    fit_mass_model,
    summary_by_species,
    zscore,
)

ROOT = Path(__file__).resolve().parents[1]
R_RESULTS = ROOT / "penguins" / "results"


@pytest.fixture(scope="module")
def peng():
    return clean_penguins(pd.read_csv(ROOT / "penguins" / "penguins.csv"))


def test_clean_drops_missing(peng):
    assert len(peng) == 333
    assert not peng.isna().any().any()


@pytest.mark.parametrize("var", ["bill_len", "flipper_len", "body_mass"])
def test_summaries_match_r(peng, var):
    r = pd.read_csv(R_RESULTS / "summaries.csv")
    r = r[r["variable"] == var].reset_index(drop=True)
    py = summary_by_species(peng, var)
    assert list(py["species"]) == list(r["species"])
    assert list(py["n"]) == list(r["n"])
    for col in ["mean", "sd", "se"]:
        np.testing.assert_allclose(py[col], r[col], rtol=1e-10)



def test_unusual_mass_match_r(peng):
    z = peng.groupby("species")["body_mass"].transform(zscore)
    unusual = peng[z.abs() > 2.5]
    r = pd.read_csv(R_RESULTS / "unusual_mass.csv")
    # R writes the original row numbers, counted from 1
    assert list(unusual.index + 1) == list(r.iloc[:, 0])
    np.testing.assert_allclose(z[z.abs() > 2.5], r["body_mass_z"], rtol=1e-10)


def test_mass_model_match_r(peng):
    r = pd.read_csv(R_RESULTS / "mass_model.csv")
    # statsmodels lists the terms in a different order from R: match them by name
    py = fit_mass_model(peng).set_index("term").loc[r["term"]].reset_index()
    assert list(py["term"]) == list(r["term"])
    np.testing.assert_allclose(py["estimate"], r["estimate"], rtol=1e-8)
    np.testing.assert_allclose(py["std_error"], r["std_error"], rtol=1e-8)


def test_bootstrap_close_to_r(peng):
    # R and Python use different random numbers: the observed difference must
    # be identical, the bootstrap interval only close.
    r = pd.read_csv(R_RESULTS / "gentoo_boot.csv").iloc[0]
    gentoo = peng[peng["species"] == "Gentoo"]
    obs = (
        gentoo.loc[gentoo["sex"] == "male", "body_mass"].mean()
        - gentoo.loc[gentoo["sex"] == "female", "body_mass"].mean()
    )
    assert obs == pytest.approx(r["estimate"])
    diffs = boot_diff(gentoo["body_mass"], gentoo["sex"], seed=42)
    lower, upper = np.quantile(diffs, [0.025, 0.975])
    assert lower == pytest.approx(r["lower"], abs=25)
    assert upper == pytest.approx(r["upper"], abs=25)
