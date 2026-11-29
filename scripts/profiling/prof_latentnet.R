# One timed latentnet::ergmm fit in its own process.  Usage: Rscript lsm_one.R NET SEED OUTFILE  (env BENCH).  Untimed warm-up fit (lsm_n50) first.
suppressMessages({library(network); library(latentnet); library(coda)})
a <- commandArgs(TRUE); net <- a[1]; reps <- as.integer(a[2])
D <- file.path(Sys.getenv("BENCH"), "data", "lsm")
mk <- function(f) { M <- as.matrix(read.csv(file.path(D, paste0(f, ".csv")), header = FALSE)); network(M, directed = FALSE) }
fit <- function(f, s) { nw <- mk(f); t <- system.time(m <- ergmm(nw ~ euclidean(d = 2), control = ergmm.control(burnin = 2000, sample.size = 1000, interval = 10), seed = s, verbose = 0))[["elapsed"]]; list(t = t, m = m) }
invisible(fit("lsm_n50", 100L))
for (s in seq_len(reps)) fit(net, s)
cat("PROFRUN done\n")
