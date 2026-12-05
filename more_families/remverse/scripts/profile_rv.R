# Profile of one remverse fit.  Usage: Rscript profile_rv.R SIZE SET OUTPREFIX   (env BENCH, R_LIBS_USER)
# Method: the pipeline of rv_one.R is repeated step by step in one process; (1) wall time per step, (2) VmRSS/VmHWM after every step,
# (3) Rprof (function level, 10 ms) over remify() and over remstats() separately, (4) the optimisation of remstimate is reproduced by the same
# call remstimate makes internally (trust::trust with remDerivatives; code read from remstimate:::.remstimate_mle_cpp_tie, so this part is INFERRED from the code)
# with a wrapper that counts and times every objective call (value + gradient + Hessian), (5) the result is compared with remstimate()'s own fit.
source(file.path(Sys.getenv("HOME"), "nwtest/remverse/scripts/rv_common.R"))
a <- commandArgs(TRUE); id <- a[1]; st <- a[2]; pre <- a[3]
mem <- function(tag) { s <- readLines("/proc/self/status"); g <- function(k) as.numeric(sub("[^0-9]*([0-9]+).*", "\\1", grep(paste0("^", k), s, value = TRUE))) / 1024
  cat(sprintf("MEM %-28s VmRSS %8.0f MB  VmHWM %8.0f MB\n", tag, g("VmRSS"), g("VmHWM"))) }
tm <- function(tag, expr) { t <- system.time(v <- expr)[["elapsed"]]; cat(sprintf("TIME %-28s %9.3f s\n", tag, t)); v }
invisible(pipeline(rd("e200"), st, first = 1)); invisible(gc()); mem("after warm-up")
d <- rd(id); n <- nrow(d$cv); mem("after reading data")
el <- data.frame(time = d$ev$eventtime, actor1 = as.character(d$ev$sender), actor2 = as.character(d$ev$receiver))
attr <- if (st == "S5_covariates") data.frame(name = as.character(seq_len(n)), time = 0, covsnd = d$cv$covsnd, covrec = d$cv$covrec, covint = d$cv$covint) else NULL
f <- if (st == "S5_covariates") eval(bquote(~ outdegreeSender(scaling="prop") + indegreeReceiver(scaling="prop") + send("covsnd", attr_actors = .(attr)) + receive("covrec", attr_actors = .(attr)) + average("covint", attr_actors = .(attr)))) else fml[[st]]
Rprof(paste0(pre, "_remify.prof"), interval = 0.01)
reh <- tm("remify", remify(el, directed = TRUE, ordinal = TRUE, model = "tie", actors = as.character(seq_len(n)), riskset = "full"))
Rprof(NULL); mem("after remify")
Rprof(paste0(pre, "_remstats.prof"), interval = 0.01)
S <- tm("remstats", remstats(reh, tie_effects = f, first = 1))
Rprof(NULL); mem("after remstats")
cat(sprintf("STATS array dims %s  size %.0f MB (double)\n", paste(dim(S), collapse = " x "), prod(dim(S)) * 8 / 1024^2))
ns <- asNamespace("remstimate")
env <- tm("remstimate setup (.remstimate_cpp_setup)", ns$.remstimate_cpp_setup(reh, S, 1L)); mem("after setup")
P <- dim(S)[3]; dyad_field <- lapply(as.integer(env$dyadID), identity)
sa <- tm("aperm(stats, c(2,3,1))", aperm(S, perm = c(2, 3, 1))); mem("after aperm copy")
nc <- 0L; tc <- 0; calls <- numeric(0)
of <- function(...) { t0 <- proc.time()[["elapsed"]]; r <- ns$remDerivatives(...); dt <- proc.time()[["elapsed"]] - t0; nc <<- nc + 1L; tc <<- tc + dt; calls <<- c(calls, dt); r }
tt <- system.time(opt <- trust::trust(objfun = of, parinit = rep(0, P), rinit = 1, rmax = 100, stats = sa, actor1 = list(), actor2 = list(), dyad = dyad_field,
        omit_dyad = list(), interevent_time = rep(1, dim(S)[1]), model = "tie", ordinal = TRUE, ncores = 1L))[["elapsed"]]
cat(sprintf("TIME %-28s %9.3f s\n", "trust (whole optimisation)", tt)); mem("after trust")
cat(sprintf("TRUST iterations %d  converged %s  objective calls (value+gradient+Hessian) %d  total in remDerivatives %.3f s (%.1f%% of trust)  mean per call %.3f s  min %.3f max %.3f s\n",
    opt$iterations, opt$converged, nc, tc, 100 * tc / tt, mean(calls), min(calls), max(calls)))
cat(sprintf("TRUST time outside the objective (R code of trust, the 'trust' solver) %.3f s\n", tt - tc))
cat("TRUST per-call seconds (first 5):", sprintf("%.3f", head(calls, 5)), "\n")
fit <- tm("remstimate (as in the benchmark)", remstimate(reh, S, approach = "frequentist", ncores = 1L)); mem("after remstimate")
cat(sprintf("CHECK loglik reproduced %.8f vs remstimate %.8f ; iterations %d vs %d\n", -opt$value, fit$loglik, opt$iterations, fit$iterations))
for (w in c("remify", "remstats")) { p <- summaryRprof(paste0(pre, "_", w, ".prof")); cat("RPROF", w, "total", p$sampling.time, "s; by.total (top):\n"); print(head(p$by.total, 8)); cat("RPROF", w, "by.self (top):\n"); print(head(p$by.self, 6)) }
