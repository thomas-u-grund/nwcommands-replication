# Time of ONE relevent objective evaluation (rem.dyad.n2llik, C code over the whole history) and of the statistics preparation.
# Usage: Rscript rel_evalcost.R SIZE SET   (env BENCH)  -> one CSV line
suppressMessages(library(relevent))
a <- commandArgs(TRUE); size <- a[1]; sn <- a[2]; B <- Sys.getenv("BENCH")
sets <- list(S1_nodsnd_nidrec=c("NODSnd","NIDRec"), S5_covariates=c("NODSnd","NIDRec","CovSnd","CovRec","CovInt"))
ev <- read.csv(file.path(B,"data/rem",paste0(size,"_events.csv"))); cv <- read.csv(file.path(B,"data/rem",paste0(size,"_cov.csv"))); n <- nrow(cv)
el <- cbind(ev$eventtime, ev$sender, ev$receiver)
covar <- if (sn == "S5_covariates") list(CovSnd=cv$covsnd, CovRec=cv$covrec, CovInt=cv$covint) else NULL
ns <- asNamespace("relevent"); orig <- get("rem.dyad.n2llik", ns); st <- new.env()
cap <- function(...) { st$args <- list(...); stop("captured") }
unlockBinding("rem.dyad.n2llik", ns); assign("rem.dyad.n2llik", cap, ns); assign("rem.dyad.n2llik", cap, globalenv())
try(rem.dyad(el, n, effects=sets[[sn]], covar=covar, ordinal=TRUE, fit.method="MLE", hessian=FALSE, gof=FALSE, verbose=FALSE), silent=TRUE)
A <- st$args; stopifnot(!is.null(A))
tm <- function(f, reps=3) median(vapply(seq_len(reps), function(i) system.time(f())[["elapsed"]], 0))
t_acl <- tm(function() accum.interact(el)); acl <- accum.interact(el)
t_deg <- tm(function() {acl.deg(acl, n, cmode="in"); acl.deg(acl, n, cmode="out")})
reps <- if (n >= 100 && nrow(el) >= 5000) 3 else 5
t_obj <- tm(function() do.call(orig, A), reps)
cat(sprintf("%s,%s,%d,%d,%d,%.5f,%.5f,%.5f\n", sn, size, nrow(el), n, length(A[[1]]), t_acl, t_deg, t_obj))
