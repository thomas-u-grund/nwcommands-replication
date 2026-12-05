source(file.path(Sys.getenv("HOME"), "nwtest/remverse/scripts/rv_common.R"))
a <- commandArgs(TRUE); id <- a[1]; st <- a[2]
d <- rd(id)
for (first in c(1, 2)) {
  o <- pipeline(d, st, first = first); S <- o$stats; fit <- o$fit
  dma <- o$reh$edgelist_id$dyad; dm <- dma[first:length(dma)]
  dn <- dimnames(S)[[3]]; X <- matrix(S, ncol = length(dn))
  ll <- function(b) { eta <- matrix(X %*% b, nrow = dim(S)[1]); mx <- apply(eta, 1, max); sum(eta[cbind(seq_along(dm), dm)] - mx - log(rowSums(exp(eta - mx)))) }
  b <- fit$coefficients
  H <- optimHess(b, ll, control = list(ndeps = rep(1e-4, length(b))))
  cat(sprintf("first=%d  M rows=%d  ll(remstimate)=%.6f  ll(mine at coef)=%.6f\n", first, dim(S)[1], fit$loglik, ll(b)))
  cat("  SE numerical:", sprintf("%.5f", sqrt(diag(solve(-H)))), "\n  SE remstimate:", sprintf("%.5f", fit$se), "\n  ratio:", sprintf("%.4f", fit$se / sqrt(diag(solve(-H)))), "\n")
}
