# penguins-py

Python port of the R case study `penguins/analysis.R` (course *Programming
Methodologies for Data Analysis*, PhD in Statistical Sciences, University of
Padova, A.Y. 2026/27).

The analysis studies body measurements of Palmer penguins by species and sex:

- summaries (n, mean, sd, se) by species;
- measurements standardised within species, and unusual body masses (|z| > 2.5);
- a linear model `body_mass ~ flipper_len + species + sex`;
- a bootstrap 95% interval for the male - female difference in body mass of
  Gentoo penguins.

## Repository layout

| Path | Content |
|---|---|
| `penguins/analysis.R` | original R script |
| `penguins/results/` | results of the R script (reference values) |
| `penguins/penguins.csv` | data |
| `src/penguins_py/analysis.py` | Python port, as functions in a package |
| `scripts/run_analysis.py` | script that runs the analysis in Python |
| `tests/test_analysis.py` | tests comparing Python with the R results |

## Install

Requires [uv](https://docs.astral.sh/uv/). The environment is locked in `uv.lock`.

    git clone https://github.com/GretaSch/LAB04.git
    cd LAB04
    uv sync

## Run

    uv run python scripts/run_analysis.py

Results are written to `results/`.

To rerun the original R script (R >= 4.5.0):

    cd penguins
    Rscript analysis.R

## Test

    uv run pytest

The tests check that the Python functions give the same summaries, outliers and
model coefficients as R. The bootstrap uses different random numbers in R and
Python, so only the observed difference must match exactly; the interval must
be within 25 g of R's.

## Data

`penguins.csv` is the `penguins` data set of the R `datasets` package
(R >= 4.5.0), originally from Gorman, Williams and Fraser (2014),
*PLoS ONE* 9(3): e90081, released under CC0. It is written by
`penguins/make_data.R`.

## Licence and citation

MIT licence (see `LICENSE`). To cite this work, see `CITATION.cff`.
