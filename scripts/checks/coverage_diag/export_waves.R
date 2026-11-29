# Writes the three Glasgow waves (s501-s503 of RSiena) to $DIAG/w1.csv-w3.csv for the .do files.
library(RSiena)
D <- Sys.getenv("DIAG"); stopifnot(nzchar(D))
for (w in 1:3) write.table(get(paste0("s50", w)), file.path(D, paste0("w", w, ".csv")), sep = ",", row.names = FALSE, col.names = FALSE)
