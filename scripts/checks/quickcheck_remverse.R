# The remverse fit of the quick check (a setup check, not the benchmark): the three steps remify, remstats and remstimate on one cell.
# usage: Rscript quickcheck_remverse.R SIZE SET OUTFILE   (env BENCH = the folder more_families; R packages remify, remstats, remstimate)
source(file.path(Sys.getenv("BENCH"), "remverse", "scripts", "rv_common.R"))
a <- commandArgs(TRUE); d <- rd(a[1]); st <- a[2]; out <- a[3]
invisible(pipeline(rd("e200"), st)); invisible(gc())   # untimed warm-up
o <- pipeline(d, st); f <- o$fit; cf <- f$coefficients
wr <- function(k, v) cat(k, "\t", paste(v, collapse = "\t"), "\n", sep = "", file = out, append = TRUE)
unlink(out)
wr("secs", sprintf("%.4f", o$t_remify + o$t_remstats + o$t_remstimate)); wr("converged", as.integer(isTRUE(f$converged)))
wr("names", unname(nmap[names(cf)])); wr("ests", sprintf("%.10g", cf)); wr("ses", sprintf("%.10g", f$se))
wr("version", sprintf("remify %s remstats %s remstimate %s", packageVersion("remify"), packageVersion("remstats"), packageVersion("remstimate")))
