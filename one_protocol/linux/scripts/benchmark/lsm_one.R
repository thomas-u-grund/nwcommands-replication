# One timed latentnet::ergmm fit in its own process.  Usage: Rscript lsm_one.R NET SEED OUTFILE  (env BENCH).  Untimed warm-up fit (lsm_n50) first.
suppressMessages({library(network); library(latentnet); library(coda)})
a <- commandArgs(TRUE); net <- a[1]; seed <- as.integer(a[2]); out <- a[3]
D <- file.path(Sys.getenv("BENCH"), "data", "lsm")
mk <- function(f) { M <- as.matrix(read.csv(file.path(D, paste0(f, ".csv")), header = FALSE)); network(M, directed = FALSE) }
fit <- function(f, s) { nw <- mk(f); t <- system.time(m <- ergmm(nw ~ euclidean(d = 2), control = ergmm.control(burnin = 2000, sample.size = 1000, interval = 10), seed = s, verbose = 0))[["elapsed"]]; list(t = t, m = m) }
invisible(fit("lsm_n50", 100L)); r <- fit(net, seed); m <- r$m
lp <- as.numeric(m$sample$lpY); ess <- tryCatch(as.numeric(effectiveSize(mcmc(lp))), error = function(e) NA)
b0 <- tryCatch(mean(m$sample$beta), error = function(e) NA)
wr <- function(k, v) cat(k, "\t", paste(v, collapse = "\t"), "\n", sep = "", file = out, append = TRUE)
unlink(out)
wr("secs", sprintf("%.4f", r$t)); wr("converged", 1); wr("iters", NA); wr("ll", sprintf("%.8f", mean(lp)))
wr("names", c("_cons", "ess_loglik")); wr("ests", c(sprintf("%.10g", b0), sprintf("%.6g", ess))); wr("ses", c(NA, NA))
wr("version", paste0("latentnet ", packageVersion("latentnet"), " ergm ", packageVersion("ergm")))
