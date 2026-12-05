# Count objective evaluations, time per call, and phase times of one relevent fit.  Usage: Rscript rel_count.R SIZE SET HESS [profile 0|1]
suppressMessages(library(relevent))
a <- commandArgs(TRUE); size <- a[1]; sn <- a[2]; hess <- as.logical(a[3]); prof <- length(a) > 3 && a[4] == "1"
B <- Sys.getenv("BENCH")
sets <- list(S1_nodsnd_nidrec=c("NODSnd","NIDRec"), S3_degree4_inertia=c("NODSnd","NIDRec","NIDSnd","NODRec","FrPSndSnd","FrRecSnd"), S5_covariates=c("NODSnd","NIDRec","CovSnd","CovRec","CovInt"))
ev <- read.csv(file.path(B,"data/rem",paste0(size,"_events.csv"))); cv <- read.csv(file.path(B,"data/rem",paste0(size,"_cov.csv"))); n <- nrow(cv)
el <- cbind(ev$eventtime, ev$sender, ev$receiver)
covar <- if (sn == "S5_covariates") list(CovSnd=cv$covsnd, CovRec=cv$covrec, CovInt=cv$covint) else NULL
ns <- asNamespace("relevent")
cnt <- new.env(); cnt$n <- 0; cnt$t <- 0
orig <- get("rem.dyad.n2llik", ns)
wrapped <- function(...) { t0 <- proc.time()[[3]]; r <- orig(...); cnt$t <- cnt$t + proc.time()[[3]] - t0; cnt$n <- cnt$n + 1; r }
unlockBinding("rem.dyad.n2llik", ns); assign("rem.dyad.n2llik", wrapped, ns); assign("rem.dyad.n2llik", wrapped, globalenv())
phase <- new.env()
if (prof) Rprof(file.path(Sys.getenv("OUTP", "."), paste0("prof_", size, "_", sn, ".out")), line.profiling = FALSE, interval = 0.01)
set.seed(1)
t <- system.time(f <- rem.dyad(el, n, effects=sets[[sn]], covar=covar, ordinal=TRUE, fit.method="MLE", hessian=hess, gof=FALSE, verbose=FALSE))[["elapsed"]]
if (prof) Rprof(NULL)
cat(sprintf("cell,%s_%s,hess,%s,elapsed,%.3f,objective_calls,%d,objective_secs,%.3f,per_call_ms,%.2f,optim_fn,%d,optim_gr,%d,compute.time,%.3f,nparm,%d\n", sn, size, hess, t, cnt$n, cnt$t, 1000*cnt$t/cnt$n, f$counts[1], f$counts[2], f$compute.time, length(f$coef)))
