# Effect-matching check: remverse statistics array evaluated at the nwrem and relevent estimates (same parameter vector), compared with nwrem e(ll).
# Usage: Rscript check_small.R CELLID SET     (reads nwrem/relevent rows from the one-protocol CSV, rep 1)
source(file.path(Sys.getenv("HOME"), "nwtest/remverse/scripts/rv_common.R"))
a <- commandArgs(TRUE); id <- a[1]; st <- a[2]; ref <- a[3]
d <- rd(id); o <- pipeline(d, st, first = 1)
S <- o$stats; dn <- dimnames(S)[[3]]; dn <- dn[dn != "baseline"]
nm <- unname(nmap[dn]); if (anyNA(nm)) nm <- unname(nmap[sub("^(send|receive|average)_", "\\1_", dn)])
cat("remstats dims", dim(S), "stats", dn, "->", nm, "\n")
dm <- o$reh$edgelist_id$dyad # dyad index of every event (1-based?) 
if (is.null(dm)) dm <- o$reh$ids$dyad
cat("dyad index range", range(dm), " D =", dim(S)[2], "\n")
ll_at <- function(beta) { # beta named by relevent names
  b <- beta[nm]; if (any(is.na(b))) stop("missing coef"); b[nm == "CovInt"] <- 2 * b[nm == "CovInt"]  # average = sum/2
  X <- matrix(S[, , dn, drop = FALSE], ncol = length(dn)); eta <- matrix(X %*% b, nrow = dim(S)[1])
  mx <- apply(eta, 1, max); sum(eta[cbind(seq_along(dm), dm)] - mx - log(rowSums(exp(eta - mx))))
}
rows <- read.csv(ref, sep = ",", stringsAsFactors = FALSE)
cell <- paste0(st, "_", id)
for (impl in c("nwrem", "relevent_hessT")) {
  r <- rows[rows$cell == cell & rows$impl == impl & rows$rep == 1 & rows$status == "ok", ]; if (!nrow(r)) { cat("no row", impl, "\n"); next }
  nms <- strsplit(r$names, "\t")[[1]]; est <- as.numeric(strsplit(r$ests, "\t")[[1]]); names(est) <- sub("(_cov(snd|rec|int))$|\\.1$", "", nms); names(est) <- sub("^(cov(snd|rec|int))_cov.*$", "\\1", names(est)); names(est) <- names(nmap)[match(tolower(names(est)), tolower(nmap))] ; names(est) <- nmap[names(est)]
  nll <- if (impl == "nwrem") r$ll else as.numeric(r$ll) / 2
  cat(sprintf("%-15s ll_remverse_stats_at_estimate = %.8f  reference ll (%s) = %.8f  diff = %.2e\n", impl, ll_at(est), impl, as.numeric(nll), ll_at(est) - as.numeric(nll)))
  if (impl == "nwrem") nwest <- est
}
fit <- o$fit; cf <- fit$coefficients; names(cf) <- nm; se <- fit$se; names(se) <- nm; cf["CovInt"] <- cf["CovInt"] / 2; se["CovInt"] <- se["CovInt"] / 2  # back to the sum scale
cat(sprintf("remstimate: ll = %.8f converged = %s iterations = %s\n", fit$loglik, fit$converged, paste(fit$iterations, collapse="/")))
cat("remstimate coef:", paste(names(cf), sprintf("%.6f", cf), collapse = "  "), "\n")
if (exists("nwest")) { cat("max |remstimate - nwrem| in remstimate SEs:", max(abs(cf[names(nwest)] - nwest) / se[names(nwest)]), "\n") }
