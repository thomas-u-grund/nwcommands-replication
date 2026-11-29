# Diagnostics of one RSiena fit: number and cost of simulation calls, R-versus-compiled split (Rprof), simulation-only time per simulation.
# Usage: Rscript saom_diag.R MODEL SEED   (env BENCH, DIAGOUT = text report).  Not a timing run (tracing and profiling add overhead).
a <- commandArgs(TRUE); model <- a[1]; seed <- as.integer(a[2])
suppressMessages(library(RSiena))
source(file.path(Sys.getenv("BENCH"), "scripts", "benchmark", "saom_specs.R"))
ns <- asNamespace("RSiena")
mk <- function(m) { x <- spec[[m]](); list(d = x[[1]], e = x[[2]], cond = if (!is.null(x$cond)) x$cond else NA) }
invisible({ w0 <- mk("N1"); siena07(sienaAlgorithmCreate(projname = NULL, seed = 100L, cond = w0$cond), data = w0$d, effects = w0$e, batch = TRUE, silent = TRUE) })
m <- mk(model)
.nS <- 0; .tS <- 0; .t0 <- 0
trace("simstats0c", tracer = quote({ .nS <<- .nS + 1; .t0 <<- proc.time()[[3]] }), exit = quote(.tS <<- .tS + proc.time()[[3]] - .t0), print = FALSE, where = ns)
alg <- sienaAlgorithmCreate(projname = NULL, seed = seed, cond = m$cond)
pf <- tempfile(); Rprof(pf, interval = 0.005)
t <- system.time(ans <- siena07(alg, data = m$d, effects = m$e, batch = TRUE, silent = TRUE))[["elapsed"]]
Rprof(NULL); untrace("simstats0c", where = ns)
s <- summaryRprof(pf)
out <- Sys.getenv("DIAGOUT", "saom_diag_out.txt"); sink(out)
cat("model", model, "seed", seed, "\n")
cat(sprintf("fit seconds (with tracing/profiling) %.2f; simstats0c calls %d; seconds inside simstats0c %.2f (%.0f%%); ms per call %.3f\n", t, .nS, .tS, 100 * .tS / t, 1000 * .tS / .nS))
cat("ans$n =", ans$n, " tconv.max =", ans$tconv.max, "\n")
cat("by.self top 12 (seconds):\n"); print(head(s$by.self, 12))
sink()
# simulation-only cost per simulation at the fitted theta: 200 and 1000 simulations
e2 <- updateTheta(m$e, ans)
sim <- function(N) { al <- sienaAlgorithmCreate(projname = NULL, seed = seed, cond = m$cond, simOnly = TRUE, n3 = N)
  system.time(siena07(al, data = m$d, effects = e2, batch = TRUE, silent = TRUE))[["elapsed"]] }
t200 <- sim(200); t1000 <- sim(1000)
cat(sprintf("simulation only: 200 sims %.3f s, 1000 sims %.3f s -> %.3f ms per simulation (slope)\n", t200, t1000, 1000 * (t1000 - t200) / 800), file = out, append = TRUE)
