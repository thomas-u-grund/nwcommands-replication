# One simulate call (for instruction counting): Rscript tp_one.R N THETA FORM INTERVAL
suppressMessages({library(network); library(ergm)})
a <- commandArgs(TRUE); n <- as.integer(a[1]); theta <- as.numeric(strsplit(a[2], ",")[[1]]); form <- a[3]; I <- as.integer(a[4])
nw0 <- network.initialize(n, directed = FALSE); f <- as.formula(paste("nw0 ~", form)); environment(f) <- environment()
set.seed(1); x <- simulate(f, coef = theta, nsim = 20L, control = control.simulate.formula(MCMC.burnin = 200000L, MCMC.interval = I), basis = nw0, output = "stats")
cat("TPDONE", I, nrow(x), "\n")
