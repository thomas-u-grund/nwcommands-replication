# Time of one RSiena fit with phase-3 length n3 = K3 (env), same seed: the difference between two K3 values gives the cost per phase-3 simulation.
# Usage: Rscript saom_k3.R MODEL SEED   (env BENCH, K3).  Prints DIAG lines.
a <- commandArgs(TRUE); model <- a[1]; seed <- as.integer(a[2]); k3 <- as.integer(Sys.getenv("K3", "1000"))
suppressMessages(library(RSiena))
source(file.path(Sys.getenv("BENCH"), "scripts", "benchmark", "saom_specs.R"))
mk <- function(m) { x <- spec[[m]](); list(d = x[[1]], e = x[[2]], cond = if (!is.null(x$cond)) x$cond else NA) }
invisible({ w0 <- mk("N1"); siena07(sienaAlgorithmCreate(projname = NULL, seed = 100L, cond = w0$cond), data = w0$d, effects = w0$e, batch = TRUE, silent = TRUE) })
m <- mk(model)
alg <- sienaAlgorithmCreate(projname = NULL, seed = seed, cond = m$cond, n3 = k3)
t <- system.time(ans <- siena07(alg, data = m$d, effects = m$e, batch = TRUE, silent = TRUE))[["elapsed"]]
cat(sprintf("DIAG %s seed %d k3 %d secs %.4f n %d\n", model, seed, k3, t, ans$n))
