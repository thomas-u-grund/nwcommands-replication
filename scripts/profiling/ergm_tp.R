# Sampler throughput of ergm: simulate nsim networks from an empty start at fixed theta; time for two intervals, same burn-in: the slope in interval is the cost per MCMC step.
suppressMessages({library(network); library(ergm)})
a <- commandArgs(TRUE); n <- as.integer(a[1]); theta <- as.numeric(strsplit(a[2], ",")[1][[1]]); form <- a[3]; undirected <- TRUE
nsim <- 20L; burn <- 200000L; ints <- c(2000L, 102000L)
nw0 <- network.initialize(n, directed = FALSE)
f <- as.formula(paste("nw0 ~", form)); environment(f) <- environment()
tm <- sapply(ints, function(I) { set.seed(1); system.time(simulate(f, coef = theta, nsim = nsim, control = control.simulate.formula(MCMC.burnin = burn, MCMC.interval = I), basis = nw0, output = "stats"))[["elapsed"]] })
steps <- nsim * diff(ints)
cat(sprintf("ergm n=%d form=%s: times %s s; slope %.3f microseconds per MCMC step (%.2f M steps/s)\n", n, form, paste(sprintf("%.3f", tm), collapse = " / "), 1e6 * diff(tm) / steps, steps / diff(tm) / 1e6))
