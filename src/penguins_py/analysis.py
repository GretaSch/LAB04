"""Palmer penguins: body measurements by species and sex.

Python port of ``penguins/analysis.R``.
"""

import re

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def clean_penguins(d: pd.DataFrame) -> pd.DataFrame:
    """Drop rows with any missing value (R: ``na.omit``)."""
    return d.dropna()


def summary_by_species(d: pd.DataFrame, var: str) -> pd.DataFrame:
    """Number, mean, standard deviation and standard error of ``var`` by species."""
    out = (
        d.groupby("species", observed=True)[var]
        .agg(n="count", mean="mean", sd="std")  # std uses n - 1, as sd() in R
        .reset_index()
    )
    out["se"] = out["sd"] / np.sqrt(out["n"])
    return out


def zscore(x: pd.Series) -> pd.Series:
    """Standardise a vector (sample standard deviation, as in R)."""
    return (x - x.mean()) / x.std()


def _r_term_name(name: str) -> str:
    """Rename statsmodels terms as R does: 'species[T.Gentoo]' -> 'speciesGentoo'."""
    if name == "Intercept":
        return "(Intercept)"
    return re.sub(r"\[T\.(.+)\]", r"\1", name)


def fit_mass_model(d: pd.DataFrame) -> pd.DataFrame:
    """Linear model body_mass ~ flipper_len + species + sex: estimates and standard errors."""
    fit = smf.ols("body_mass ~ flipper_len + species + sex", data=d).fit()
    return pd.DataFrame(
        {
            "term": [_r_term_name(t) for t in fit.params.index],
            "estimate": fit.params.to_numpy(),
            "std_error": fit.bse.to_numpy(),
        }
    )


def boot_diff(x, g, B: int = 2000, seed: int | None = None) -> np.ndarray:
    """Bootstrap distribution of mean(x | male) - mean(x | female)."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, dtype=float)
    g = np.asarray(g)
    n = len(x)
    diffs = np.empty(B)
    for b in range(B):
        idx = rng.integers(0, n, size=n)  # resample with replacement
        xb, gb = x[idx], g[idx]
        diffs[b] = xb[gb == "male"].mean() - xb[gb == "female"].mean()
    return diffs
