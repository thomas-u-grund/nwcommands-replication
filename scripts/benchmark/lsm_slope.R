# One timed latentnet::ergmm fit in its own process.  Usage: Rscript lsm_one.R NET SEED OUTFILE  (env BENCH).  Untimed warm-up fit (lsm_n50) first.
suppressMessages({library(network); library(latentnet); library(coda)})
a <- commandArgs(TRUE); net <- a[1]; seed <- as.integer(a[2]); out <- a[3]; bu <- as.integer(a[4]); ns <- as.integer(a[5]); iv <- as.integer(a[6])
D <- file.path(Sys.getenv("BENCH"), "data", "lsm")
mk <- function(f) { M <- as.matrix(read.csv(file.path(D, paste0(f, ".csv")), header = FALSE)); network(M, directed = FALSE) }
fit <- function(f, s, bu = 2000L, ns = 1000L, iv = 10L) { nw <- mk(f); t <- system.time(m <- ergmm(nw ~ euclidean(d = 2), control = ergmm.control(burnin = bu, sample.size = ns, interval = iv), seed = s, verbose = 0))[["elapsed"]]; list(t = t, m = m) }
invisible(fit("lsm_n50", 100L)); r <- fit(net, seed, bu, ns, iv); m <- r$m
unlink(out); cat("secs\t", sprintf("%.4f", r$t), "\n", sep = "", file = out)
