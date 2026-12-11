# Palmer penguins: body measurements by species and sex
# PMDA case study, A.Y. 2026/27

penguins <- read.csv("penguins.csv", stringsAsFactors = TRUE)
dir.create("results", showWarnings = FALSE)

# --- cleaning ----------------------------------------------------------------

clean_penguins <- function(d) {
  d <- na.omit(d)
  d
}

peng <- clean_penguins(penguins)
cat("Rows kept:", nrow(peng), "of", nrow(penguins), "\n")
print(table(peng$species))

# --- summaries by species ----------------------------------------------------

summary_by_species <- function(d, var) {
  x <- d[[var]]
  n <- tapply(x, d$species, length)
  m <- tapply(x, d$species, mean)
  s <- tapply(x, d$species, sd)
  data.frame(species = names(m), n = as.vector(n), mean = as.vector(m),
             sd = as.vector(s), se = as.vector(s / sqrt(n)))
}

bill <- summary_by_species(peng, "bill_len")
bill$variable <- "bill_len"
flipper <- summary_by_species(peng, "flipper_len")
flipper$variable <- "flipper_len"
mass <- summary_by_species(peng, "body_mass")
mass$variable <- "body_mass"
summaries <- rbind(bill, flipper, mass)
write.csv(summaries, "results/summaries.csv", row.names = FALSE)

# --- measurements standardised within species --------------------------------

zscore <- function(x) (x - mean(x)) / sd(x)

peng$bill_len_z <- ave(peng$bill_len, peng$species, FUN = zscore)
peng$flipper_len_z <- ave(peng$flipper_len, peng$species, FUN = zscore)
peng$body_mass_z <- ave(peng$body_mass, peng$species, FUN = zscore)

unusual <- peng[abs(peng$body_mass_z) > 2.5, c("species", "sex", "body_mass", "body_mass_z")]
print(unusual)
write.csv(unusual, "results/unusual_mass.csv")

# --- body mass model ---------------------------------------------------------

fit_mass_model <- function(d) {
  fit <- lm(body_mass ~ flipper_len + species + sex, data = d)
  co <- summary(fit)$coefficients
  data.frame(term = rownames(co), estimate = co[, 1], std_error = co[, 2],
             row.names = NULL)
}

coefs <- fit_mass_model(peng)
print(coefs)
write.csv(coefs, "results/mass_model.csv", row.names = FALSE)

# --- bootstrap: male - female difference in body mass, Gentoo ----------------

boot_diff <- function(x, g, B = 2000) {
  diffs <- numeric(B)
  for (b in 1:B) {
    idx <- sample(length(x), replace = TRUE)
    xb <- x[idx]
    gb <- g[idx]
    diffs[b] <- mean(xb[gb == "male"]) - mean(xb[gb == "female"])
  }
  diffs
}

set.seed(42)
gentoo <- peng[peng$species == "Gentoo", ]
obs <- mean(gentoo$body_mass[gentoo$sex == "male"]) -
  mean(gentoo$body_mass[gentoo$sex == "female"])
diffs <- boot_diff(gentoo$body_mass, gentoo$sex)
ci <- quantile(diffs, c(0.025, 0.975))
cat("Gentoo, male - female:", obs, "g, 95% CI", ci[1], "-", ci[2], "\n")
write.csv(data.frame(estimate = obs, lower = ci[1], upper = ci[2]),
          "results/gentoo_boot.csv", row.names = FALSE)

