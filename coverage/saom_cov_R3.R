# RSiena: add one effect (RSiena shortName) to density + reciprocity on the three Glasgow waves; 3 seeds; output coefficient 3, its se, tconv.max
suppressMessages(library(RSiena)); source(file.path(Sys.getenv("BENCH"), "scripts", "saom_specs.R"))
l <- read.csv(file.path(Sys.getenv("BENCH"), "coverage", "saom_cov_list3.csv"), stringsAsFactors = FALSE)
out <- file.path(Sys.getenv("BENCH"), "coverage", "saom_cov_R3.csv"); cat("idx,short,seed,rc,secs,tconv,b,se\n", file = out)
d <- sienaDataCreate(friendship = net3())
for (i in seq_len(nrow(l))) for (s in 1:3) {
  r <- tryCatch({
    e <- includeEffects(getEffects(d), recip, name = "friendship")
    e <- includeEffects(e, l$short[i], character = TRUE, name = "friendship")
    t <- system.time(ans <- siena07(sienaAlgorithmCreate(projname = NULL, seed = s), data = d, effects = e, batch = TRUE, silent = TRUE))[["elapsed"]]
    th <- ans$theta; se <- ans$se; k <- 3
    c(0, t, ans$tconv.max, th[k], se[k])
  }, error = function(err) c(1, NA, NA, NA, NA))
  cat(sprintf("%d,%s,%d,%d,%s,%s,%s,%s\n", l$idx[i], l$short[i], s, as.integer(r[1]), r[2], r[3], r[4], r[5]), file = out, append = TRUE)
}
cat("done\n")
