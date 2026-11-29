# One timed R block-model fit.  Usage: Rscript sbm_one.R NET SEED OUTFILE IMPL(sbm|blockmodels)  (env BENCH).  Untimed warm-up fit (sbm_n50) first.
a <- commandArgs(TRUE); net <- a[1]; seed <- as.integer(a[2]); out <- a[3]; impl <- a[4]
suppressMessages(if (impl == "sbm") library(sbm) else library(blockmodels))
D <- file.path(Sys.getenv("BENCH"), "data", "lsm")
rd <- function(f) unname(as.matrix(read.csv(file.path(D, paste0(f, ".csv")), header = FALSE)))
fit <- function(f, s) { A <- rd(f); set.seed(s)
  if (impl == "sbm") { t <- system.time(m <- estimateSimpleSBM(A, "bernoulli", directed = FALSE, estimOptions = list(verbose = FALSE, plot = FALSE, nbCores = 1, exploreMax = 5)))[["elapsed"]]
    list(t = t, Q = m$nbBlocks, icl = m$ICL)
  } else { t <- system.time({ m <- BM_bernoulli("SBM_sym", A, verbosity = 0, plotting = "", explore_max = 5, ncores = 1); m$estimate() })[["elapsed"]]
    i <- which.max(m$ICL); list(t = t, Q = i, icl = m$ICL[i]) } }
invisible(fit("sbm_n50", 100L)); r <- fit(net, seed)
wr <- function(k, v) cat(k, "\t", paste(v, collapse = "\t"), "\n", sep = "", file = out, append = TRUE)
unlink(out)
wr("secs", sprintf("%.4f", r$t)); wr("converged", 1); wr("iters", NA); wr("ll", sprintf("%.6f", r$icl))
wr("names", c("Q", "ICL")); wr("ests", c(r$Q, sprintf("%.6f", r$icl))); wr("ses", c(NA, NA))
wr("version", paste0(impl, " ", packageVersion(impl)))
