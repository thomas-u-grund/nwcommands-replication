# Shares of one relevent fit from Rprof output + call counts.  Usage: Rscript sum_relprof.R  (env BENCH) -> resultsA/A3_relevent_profile.csv
B <- Sys.getenv("BENCH")
cnt <- read.csv(text = gsub("^cell,", "", readLines(file.path(B, "resultsA/A3_relevent_counts_prof.txt"))), header = FALSE)
rows <- list()
for (i in seq_len(nrow(cnt))) {
  v <- unlist(cnt[i, ]); cellname <- as.character(v[1]); co <- as.list(setNames(v[seq(3, length(v), 2)], v[seq(2, length(v)-1, 2)]))
  sset <- sub("_e[0-9].*$", "", cellname); size <- sub("^.*?_(e[0-9].*)$", "\\1", cellname)
  f <- file.path(B, "resultsA/prof", paste0("prof_", size, "_", sset, ".out")); if (!file.exists(f)) next
  x <- summaryRprof(f)$by.total; tot <- x["\"system.time\"", "total.time"]; if (is.na(tot)) tot <- x["\"rem.dyad\"", "total.time"]
  g <- function(nm) { r <- x[paste0("\"", nm, "\""), "total.time"]; if (is.na(r)) 0 else r }
  stats <- g("acl.deg") + g("accum.interact") + g("accum.rrl") + g("acl.ps") + g("acl.tri")
  obj <- g("orig"); optim_all <- g("optim"); p <- as.numeric(co$nparm); ncall <- as.numeric(co$objective_calls)
  nfn <- as.numeric(co$optim_fn); ngr <- as.numeric(co$optim_gr)
  # BFGS part: fn calls + 2p per numerical gradient; Hessian part: the remaining calls (optimHess finite differences of the numerical gradient)
  n_bfgs <- nfn + ngr * 2 * p; n_hess <- ncall - n_bfgs; percall <- obj / ncall
  rows[[length(rows) + 1]] <- data.frame(cell = cellname, total_s = tot, calls = ncall, calls_in_BFGS_fn = nfn, calls_in_BFGS_numgrad = ngr * 2 * p, calls_in_optimHess = n_hess,
    pct_build_statistics = 100 * stats / tot, pct_objective_C_total = 100 * obj / tot, pct_objective_in_BFGS_fn = 100 * percall * nfn / tot, pct_objective_in_numgrad = 100 * percall * ngr * 2 * p / tot,
    pct_Hessian_optimHess = 100 * percall * n_hess / tot, pct_optim_overhead = 100 * (optim_all - obj) / tot, pct_other_R = 100 * (tot - obj - stats - (optim_all - obj)) / tot, per_call_ms = 1000 * percall)
}
out <- do.call(rbind, rows); out[-1] <- lapply(out[-1], function(z) round(z, 2)); write.csv(out, file.path(B, "resultsA/A3_relevent_profile.csv"), row.names = FALSE); print(out)
