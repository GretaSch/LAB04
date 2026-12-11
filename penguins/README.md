# pmda-penguins-r

Case study for the course *Programming Methodologies for Data Analysis*
(PhD in Statistical Sciences, University of Padova, A.Y. 2026/27).

`analysis.R` analyses body measurements of Palmer penguins by species and sex:
summaries by species, measurements standardised within species, a linear
model for body mass, and a bootstrap interval for the male - female
difference in body mass of Gentoo penguins. Results are written to
`results/`.
The script has been corrected and reframed using LLMs. Feel free to enrich 
them as you think is more suitable.

## Run

    Rscript analysis.R

## Data

`penguins.csv` is the `penguins` data set of the R `datasets` package
(R >= 4.5.0), written to CSV by `make_data.R`. 