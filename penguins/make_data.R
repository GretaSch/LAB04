# Writes penguins.csv from the penguins data set in base R.
# Requires R >= 4.5.0, where penguins is part of the datasets package.

write.csv(datasets::penguins, "penguins.csv", row.names = FALSE)
