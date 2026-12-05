# ergm sampler throughput at three intervals (same burn-in, nsim 20, seed 1), untimed warm-up first; output "stats" or "network". Usage: Rscript ergm_tp4.R N THETA FORMULA OUTPUT
suppressMessages({library(network); library(ergm)})
a <- commandArgs(TRUE); n <- as.integer(a[1]); theta <- as.numeric(strsplit(a[2], ",")[[1]]); form <- a[3]; out <- a[4]
nsim <- 20L; burn <- 200000L; ints <- c(2000L, 52000L, 102000L)
nw0 <- network.initialize(n, directed = FALSE)
f <- as.formula(paste("nw0 ~", form)); environment(f) <- environment()
run <- function(I) { set.seed(1); system.time(simulate(f, coef = theta, nsim = nsim, control = control.simulate.formula(MCMC.burnin = burn, MCMC.interval = I), basis = nw0, output = out))[["elapsed"]] }
invisible(run(2000L))
tm <- sapply(ints, run)
cat(sprintf("TP4 %s %s\n", out, paste(sprintf("%.4f", tm), collapse = " ")))
