# RSiena side of the follow-up with explicit parameters (same parameter as the nwsaom option): avDeg 2, outMore_ego 2, primCompress 10.
# Like saom_cov_R3.R, but setEffect(..., parameter = ), and the RSiena and R versions are written into the output.
suppressMessages(library(RSiena)); source(file.path(Sys.getenv("BENCH"), "scripts", "saom_specs.R"))
l <- read.csv(file.path(Sys.getenv("BENCH"), "coverage", "saom_cov_list5.csv"), stringsAsFactors = FALSE)
out <- file.path(Sys.getenv("BENCH"), "coverage", "saom_cov_R5.csv")
cat(sprintf("# RSiena %s, %s\n", as.character(packageVersion("RSiena")), R.version.string), file = out)
cat("idx,short,seed,rc,secs,tconv,b,se,parm\n", file = out, append = TRUE)
d <- sienaDataCreate(friendship = net3())
for (i in seq_len(nrow(l))) for (s in 1:3) {
  r <- tryCatch({
    e <- includeEffects(getEffects(d), recip, name = "friendship")
    e <- setEffect(e, l$short[i], parameter = l$rsiena_parm[i], character = TRUE, name = "friendship")   # parameter has no effect in includeEffects; setEffect includes the effect and sets parm
    t <- system.time(ans <- siena07(sienaAlgorithmCreate(projname = NULL, seed = s), data = d, effects = e, batch = TRUE, silent = TRUE))[["elapsed"]]
    th <- ans$theta; se <- ans$se; k <- 3
    c(0, t, ans$tconv.max, th[k], se[k])
  }, error = function(err) c(1, NA, NA, NA, NA))
  cat(sprintf("%d,%s,%d,%d,%s,%s,%s,%s,%d\n", l$idx[i], l$short[i], s, as.integer(r[1]), r[2], r[3], r[4], r[5], l$rsiena_parm[i]), file = out, append = TRUE)
}
cat("done\n")
