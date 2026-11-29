suppressMessages({library(network); library(ergm)})
source_lines <- readLines(file.path(Sys.getenv("BENCH"), "scripts", "benchmark", "ergm_one.R"))
a <- commandArgs(TRUE); id <- a[1]
eval(parse(text = source_lines[grep("^D <-|^rdm|^mk <-|^grp <-|^setup <-", source_lines)[1]:(grep("^ctrl_extra", source_lines) - 1)]))
x <- setup(id); nwk <- x$nw; fm <- update(x$f, nwk ~ .)
set.seed(1); t <- system.time(f <- ergm(fm, control = control.ergm(seed = 1), verbose = TRUE))[["elapsed"]]
cat("TOTAL_SECS", t, "\n")
