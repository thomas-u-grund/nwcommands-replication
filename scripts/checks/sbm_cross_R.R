# Memberships and block-probability matrices of sbm and blockmodels on the benchmark networks sbm_n50..sbm_n300 (B1..B4), settings of sbm_one.R.
# Usage: Rscript sbm_cross_R.R SEED   (env BENCH); writes results/sbm_cross_raw/R_<impl>_<net>_s<seed>.{memb,pi}.csv
seed <- as.integer(commandArgs(TRUE)[1]); B <- Sys.getenv("BENCH"); O <- file.path(B, "results", "sbm_cross_raw")
suppressMessages({library(sbm); library(blockmodels)})
rd <- function(f) unname(as.matrix(read.csv(file.path(B, "data", "lsm", paste0(f, ".csv")), header = FALSE)))
for (net in sprintf("sbm_n%d", c(50, 100, 200, 300))) {
  A <- rd(net)
  set.seed(seed); m <- estimateSimpleSBM(A, "bernoulli", directed = FALSE, estimOptions = list(verbose = FALSE, plot = FALSE, nbCores = 1, exploreMax = 5))
  z <- apply(m$probMemberships, 1, which.max)
  write.table(data.frame(actor = seq_along(z), block = z, Q = m$nbBlocks, ICL = m$ICL), file.path(O, sprintf("R_sbm_%s_s%d.memb.csv", net, seed)), sep = ",", row.names = FALSE)
  write.table(m$connectParam$mean, file.path(O, sprintf("R_sbm_%s_s%d.pi.csv", net, seed)), sep = ",", row.names = FALSE, col.names = FALSE)
  set.seed(seed); bm <- BM_bernoulli("SBM_sym", A, verbosity = 0, plotting = "", explore_max = 5, ncores = 1); bm$estimate()
  i <- which.max(bm$ICL); z <- apply(bm$memberships[[i]]$Z, 1, which.max)
  write.table(data.frame(actor = seq_along(z), block = z, Q = i, ICL = bm$ICL[i]), file.path(O, sprintf("R_blockmodels_%s_s%d.memb.csv", net, seed)), sep = ",", row.names = FALSE)
  write.table(bm$model_parameters[[i]]$pi, file.path(O, sprintf("R_blockmodels_%s_s%d.pi.csv", net, seed)), sep = ",", row.names = FALSE, col.names = FALSE)
}
