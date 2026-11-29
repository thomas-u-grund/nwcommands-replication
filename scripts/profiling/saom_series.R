# Cost per phase-3 simulation of RSiena for a series of network-only models on the 3 Glasgow waves.  Usage: Rscript saom_series.R MODEL SEED K3 (env BENCH)
a <- commandArgs(TRUE); model <- a[1]; seed <- as.integer(a[2]); k3 <- as.integer(a[3])
suppressMessages(library(RSiena)); source(file.path(Sys.getenv("BENCH"), "scripts", "benchmark", "saom_specs.R"))
d <- sienaDataCreate(friendship = net3()); e <- getEffects(d)
inc <- list(M1 = c(), M2 = c("recip"), M3 = c("recip", "inPopSqrt", "outAct"), M4 = c("recip", "transTrip"),
            M5 = c("recip", "transTrip", "transTies", "gwespFF", "cycle3"),
            M6 = c("recip", "transTrip", "transTies", "gwespFF", "cycle3", "transRecTrip", "inPopSqrt", "outAct"))
for (nm in inc[[model]]) e <- includeEffects(e, nm, character = TRUE)
invisible(siena07(sienaAlgorithmCreate(projname = NULL, seed = 100L), data = sienaDataCreate(friendship = net2()), effects = getEffects(sienaDataCreate(friendship = net2())), batch = TRUE, silent = TRUE))
t <- system.time(ans <- siena07(sienaAlgorithmCreate(projname = NULL, seed = seed, n3 = k3), data = d, effects = e, batch = TRUE, silent = TRUE))[["elapsed"]]
cat(sprintf("EFF %d\n", sum(e$include & e$type != "rate")))
cat(sprintf("DIAG %s seed %d k3 %d secs %.4f tconv %.3f n %d\n", model, seed, k3, t, ans$tconv.max, ans$n))
