# One timed remverse fit in its own process.  Usage: Rscript rv_one.R SIZE SET OUTFILE   (env BENCH, R_LIBS_USER with the remverse library first)
# Untimed warm-up (e200, same effect set, whole pipeline) in the same process.  Reading the input stays outside the timers.
# Timers: remify(), remstats(), remstimate() separately; secs = sum of the three (preparation + estimation).
source(file.path(Sys.getenv("HOME"), "nwtest/remverse/scripts/rv_common.R"))
a <- commandArgs(TRUE); id <- a[1]; st <- a[2]; out <- a[3]
invisible(pipeline(rd("e200"), st, first = 1)); invisible(gc())
d <- rd(id)
o <- pipeline(d, st, first = 1)
f <- o$fit; cf <- f$coefficients; se <- f$se
nm <- unname(nmap[names(cf)]); if (anyNA(nm)) nm <- unname(nmap[sub("^baseline$", "baseline", names(cf))])
isint <- nm == "CovInt"; cf[isint] <- cf[isint] / 2; se[isint] <- se[isint] / 2   # relevent/nwrem CovInt = x_j + x_k; remstats average = (x_j + x_k)/2
hwm <- as.numeric(sub("[^0-9]*([0-9]+).*", "\\1", grep("^VmHWM", readLines("/proc/self/status"), value = TRUE))) / 1024
wr <- function(k, v) cat(k, "\t", paste(v, collapse = "\t"), "\n", sep = "", file = out, append = TRUE)
unlink(out)
tp <- o$t_remify + o$t_remstats; te <- o$t_remstimate
wr("secs", sprintf("%.4f", tp + te)); wr("converged", as.integer(isTRUE(f$converged))); wr("iters", paste(f$iterations, collapse = "/"))
wr("ll", sprintf("%.8f", f$loglik)); wr("names", nm); wr("ests", sprintf("%.10g", cf)); wr("ses", sprintf("%.10g", se))
wr("version", sprintf("remify %s remstats %s remstimate %s R %s; t_remify=%.4f t_remstats=%.4f t_prep=%.4f t_est=%.4f maxrss_MB=%.0f; CovInt on the sum scale (coef(average)/2)",
   packageVersion("remify"), packageVersion("remstats"), packageVersion("remstimate"), getRversion(), o$t_remify, o$t_remstats, tp, te, hwm))
