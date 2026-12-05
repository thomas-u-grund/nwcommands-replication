# latentnet: four chains (seeds 1-4) per network, benchmark settings; posterior mean tie probabilities and distances per chain.  args: datadir outdir
suppressMessages({library(network); library(latentnet); library(coda)})
a <- commandArgs(TRUE)
for (n in c(50, 100, 200)) for (s in 1:4) {
  M <- as.matrix(read.csv(file.path(a[1], sprintf("lsm_n%d.csv", n)), header = FALSE)); nw <- network(M, directed = FALSE)
  m <- ergmm(nw ~ euclidean(d = 2), control = ergmm.control(burnin = 2000, sample.size = 1000, interval = 10), seed = s, verbose = 0)
  Z <- m$sample$Z; b <- as.numeric(m$sample$beta); K <- length(b); P <- D <- matrix(0, n, n)
  for (k in 1:K) { d <- as.matrix(dist(Z[k, , ])); P <- P + plogis(b[k] - d); D <- D + d }
  write.table(P / K, file.path(a[2], sprintf("R_P_n%d_c%d.csv", n, s)), sep = ",", row.names = FALSE, col.names = FALSE)
  write.table(D / K, file.path(a[2], sprintf("R_D_n%d_c%d.csv", n, s)), sep = ",", row.names = FALSE, col.names = FALSE)
  write.csv(data.frame(beta = b, loglik = as.numeric(m$sample$lpY)), file.path(a[2], sprintf("R_draws_n%d_c%d.csv", n, s)), row.names = FALSE)
  cat("done", n, s, "\n")
}
