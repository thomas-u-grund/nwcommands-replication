a <- commandArgs(TRUE); model <- a[1]; reps <- as.integer(a[2])
suppressMessages(library(RSiena)); source(file.path(Sys.getenv("BENCH"), "scripts", "benchmark", "saom_specs.R"))
x <- spec[[model]](); d <- x[[1]]; e <- x[[2]]; cond <- if (!is.null(x$cond)) x$cond else NA
invisible(siena07(sienaAlgorithmCreate(projname = NULL, seed = 100L, cond = cond), data = d, effects = e, batch = TRUE, silent = TRUE))
t0 <- proc.time()[["elapsed"]]
for (s in seq_len(reps)) siena07(sienaAlgorithmCreate(projname = NULL, seed = s, cond = cond), data = d, effects = e, batch = TRUE, silent = TRUE)
cat("elapsed fits", proc.time()[["elapsed"]] - t0, "\n")
