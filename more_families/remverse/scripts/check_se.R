source(file.path(Sys.getenv("HOME"), "nwtest/remverse/scripts/rv_common.R"))
a <- commandArgs(TRUE); id <- a[1]; st <- a[2]
d <- rd(id); o <- pipeline(d, st, first = 1); S <- o$stats; dm <- o$reh$edgelist_id$dyad; fit <- o$fit
dn <- dimnames(S)[[3]]; X <- matrix(S, ncol = length(dn))
ll <- function(b) { eta <- matrix(X %*% b, nrow = dim(S)[1]); mx <- apply(eta, 1, max); sum(eta[cbind(seq_along(dm), dm)] - mx - log(rowSums(exp(eta - mx)))) }
b <- fit$coefficients
H <- optimHess(b, ll, control = list(fnscale = 1, ndeps = rep(1e-4, length(b))))
cat("SE from numerical Hessian of the log likelihood at the MLE:", sqrt(diag(solve(-H))), "\n")
cat("remstimate se:", fit$se, "\n"); cat("remstimate hessian:\n"); print(fit$hessian); cat("numerical -H:\n"); print(-H)
