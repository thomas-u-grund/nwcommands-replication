B <- Sys.getenv("BENCH"); wr <- function(A, f) write.table(A, f, sep = ",", row.names = FALSE, col.names = FALSE)
for (cfg in list(c(200, 4, .25, .08, 1), c(200, 5, .22, .10, 2), c(300, 4, .18, .09, 3))) {
  n <- cfg[1]; Qt <- cfg[2]; w <- cfg[3]; b <- cfg[4]; set.seed(3000 + cfg[5])
  g <- sample(rep(1:Qt, length.out = n)); P <- ifelse(outer(g, g, "=="), w, b); diag(P) <- 0
  U <- matrix(runif(n * n), n, n); A <- (U < P) * 1; A[lower.tri(A)] <- 0; A <- A + t(A)
  wr(A, file.path(B, "data", "lsm", sprintf("sbmhard_%d.csv", cfg[5])))
}
