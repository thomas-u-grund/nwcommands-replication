# (The shipped data/sbmgrid_index.csv is the index written below plus a column net = g001 ... g192 in row order; scripts/benchmark/sbm_grid_to_nwdta.do turns the CSVs into data/sbmgrid.nwdta.)
# Planted-block undirected Bernoulli networks: n x K x signal level x replicate.  Writes data/sbmgrid/g_<n>_<K>_<lev>_<rep>.csv (adjacency matrix) and index.csv.
set.seed(20261122); dir.create("data/sbmgrid", recursive = TRUE, showWarnings = FALSE)
levs <- list(strong = c(0.30, 0.04), mid = c(0.20, 0.08), weak = c(0.15, 0.09), hard = c(0.25, 0.08))
idx <- NULL
for (n in c(50, 100, 200, 300)) for (K in c(2, 3, 4, 6)) for (lev in names(levs)) for (rep in 1:3) {
  z <- rep(1:K, length.out = n); P <- matrix(levs[[lev]][2], K, K); diag(P) <- levs[[lev]][1]
  pr <- P[z, z]; A <- matrix(0L, n, n); u <- runif(n * (n - 1) / 2); A[upper.tri(A)] <- as.integer(u < pr[upper.tri(pr)]); A <- A + t(A)
  f <- sprintf("g_%d_%d_%s_%d.csv", n, K, lev, rep)
  write.table(A, file.path("data/sbmgrid", f), sep = ",", row.names = FALSE, col.names = FALSE)
  idx <- rbind(idx, data.frame(file = f, n = n, K = K, lev = lev, rep = rep))
}
write.csv(idx, "data/sbmgrid/index.csv", row.names = FALSE); cat(nrow(idx), "networks\n")
