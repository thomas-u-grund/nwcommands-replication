# Simulated networks of the latent space and block model benchmarks (settings of the Windows study), written once as adjacency-matrix CSV files.
# LSM: logit p_ij = 1 - dist(z_i, z_j), z ~ N(0, I_2), undirected, n = 50/100/200.  SBM: 3 planted blocks (equal sizes), within .30, between .04, n = 50/100/200/300.
B <- Sys.getenv("BENCH"); dir.create(file.path(B, "data", "lsm"), recursive = TRUE, showWarnings = FALSE)
wr <- function(A, f) write.table(A, f, sep = ",", row.names = FALSE, col.names = FALSE)
for (n in c(50, 100, 200)) {
  set.seed(1000 + n); Z <- matrix(rnorm(2 * n), n, 2); D <- as.matrix(dist(Z)); P <- plogis(1 - D); diag(P) <- 0
  U <- matrix(runif(n * n), n, n); A <- (U < P) * 1; A[lower.tri(A)] <- 0; A <- A + t(A)
  wr(A, file.path(B, "data", "lsm", sprintf("lsm_n%d.csv", n))); cat("lsm", n, "edges", sum(A) / 2, "\n")
}
for (n in c(50, 100, 200, 300)) {
  set.seed(2000 + n); g <- rep(1:3, length.out = n); P <- ifelse(outer(g, g, "=="), 0.30, 0.04); diag(P) <- 0
  U <- matrix(runif(n * n), n, n); A <- (U < P) * 1; A[lower.tri(A)] <- 0; A <- A + t(A)
  wr(A, file.path(B, "data", "lsm", sprintf("sbm_n%d.csv", n))); cat("sbm", n, "edges", sum(A) / 2, "\n")
}
