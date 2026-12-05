# R-level profile of one benchmark fit script.  Usage: Rscript prof_wrap.R SCRIPT ARGS...   (env BENCH, OUT as for the script; PROFOUT = text report)
a <- commandArgs(TRUE); script <- a[1]; args <- a[-1]
commandArgs <- function(trailingOnly = FALSE) if (trailingOnly) args else c("R", args)
pf <- tempfile(); Rprof(pf, interval = 0.005, line.profiling = FALSE, memory.profiling = FALSE)
t0 <- proc.time()[["elapsed"]]
source(script, local = FALSE)
el <- proc.time()[["elapsed"]] - t0
Rprof(NULL)
s <- summaryRprof(pf)
sink(Sys.getenv("PROFOUT", "prof_out.txt"))
cat("script", script, "args", args, "elapsed (warm-up + timed fit)", round(el, 2), "s; total samples", s$sampling.time, "s\n\n")
cat("BY SELF (top 25)\n"); print(head(s$by.self, 25))
cat("\nBY TOTAL (top 35)\n"); print(head(s$by.total, 35))
sink()
