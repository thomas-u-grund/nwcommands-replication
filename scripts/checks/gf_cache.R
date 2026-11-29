# goldfish 1.6.12, engine default_c, effect set C1 (paper D1): one-time preprocessing, fit with reused preprocessing, adding one effect.
# Usage: Rscript gf_cache.R SIZE OUTFILE [ENGINE]   (env BENCH). One process = untimed warm-up + the timed steps below, in this order:
#  scratch  estimate(C1)                                   (preprocessing + estimation, as in dynam_gf.R)
#  prep     estimate(C1, preprocessingOnly=TRUE)           (a: one-time preprocessing)
#  reuse    estimate(C1, preprocessingInit=prep)           (b: fit with the preprocessed statistics reused)
#  addone   estimate(C2 = C1 + same(actors$group), preprocessingOnly=TRUE)   (c: goldfish has no incremental route; the formula is preprocessed anew)
#  reuse_wrong  estimate(C2, preprocessingInit=prep(C1)): goldfish 1.6.12 then computes only the new effect (see estimate.formula); this is the 'add one effect' route (c)
# The objects live in the global environment and estimate() runs with its default envir (new.env()): with envir = globalenv() the first fit updates the network objects in place and every later fit is wrong (verified, logs/gfc/exp2.R); preprocessingInit$formula is parsed without envir, so a private envir for the objects fails with "object dep not found".
suppressMessages(library(goldfish))
a <- commandArgs(TRUE); size <- a[1]; out <- a[2]; engine <- if (length(a) > 2) a[3] else "default_c"
B <- Sys.getenv("BENCH"); source(file.path(B, "scripts", "benchmark", "dynam_sets.R"))
mk <- function(id) {
  ev <- read.csv(file.path(B, "data", "dynam", paste0(id, "_events.csv"))); ac <- read.csv(file.path(B, "data", "dynam", paste0(id, "_actors.csv")))
  actors <- data.frame(label = paste0("A", ac$actor), present = TRUE, group = ac$group, x = ac$x)
  events <- data.frame(time = ev$eventtime, sender = paste0("A", ev$sender), receiver = paste0("A", ev$receiver), increment = 1)
  net <- defineNetwork(nodes = actors, directed = TRUE); net <- linkEvents(x = net, changeEvent = events, nodes = actors)
  dep <- defineDependentEvents(events = events, nodes = actors, defaultNetwork = net)
  env <- globalenv(); env$actors <- actors; env$dep <- dep; env$net <- net; env$events <- events; env }
fm <- function(set, env) as.formula(paste("dep ~", dsets[[set]]$rhs), env = env)
init <- list(engine = engine)
tm <- function(expr) system.time(expr)[["elapsed"]]
invisible({e0 <- mk("e200_n20"); estimate(fm("C1", e0), model = "DyNAM", subModel = "choice", estimationInit = init)})
env <- mk(size); f1 <- fm("C1", env); f2 <- fm("C2", env)
wr <- function(k, v) cat(k, "\t", paste(v, collapse = "\t"), "\n", sep = "", file = out, append = TRUE); unlink(out)
t_scratch <- tm(m0 <- estimate(f1, model = "DyNAM", subModel = "choice", estimationInit = init))
t_prep <- tm(P <- estimate(f1, model = "DyNAM", subModel = "choice", estimationInit = init, preprocessingOnly = TRUE))
t_reuse <- tm(m1 <- estimate(f1, model = "DyNAM", subModel = "choice", estimationInit = init, preprocessingInit = P))
t_add <- tm(P2 <- estimate(f2, model = "DyNAM", subModel = "choice", estimationInit = init, preprocessingOnly = TRUE))
t_reuse2 <- tm(m2 <- estimate(f2, model = "DyNAM", subModel = "choice", estimationInit = init, preprocessingInit = P2))
t_inc <- NA; dmax <- NA; w <- tryCatch({ t_inc <- tm(mw <- estimate(f2, model = "DyNAM", subModel = "choice", estimationInit = init, preprocessingInit = P)); dmax <- max(abs(mw$parameters - m2$parameters)); "ok" }, error = function(e) paste("error:", conditionMessage(e)))
wr("secs", sprintf("%.4f", t_scratch)); wr("prep", sprintf("%.4f", t_prep)); wr("reuse", sprintf("%.4f", t_reuse)); wr("addone_prep", sprintf("%.4f", t_add)); wr("reuse_C2", sprintf("%.4f", t_reuse2))
wr("addone_incremental", c(sprintf("%.4f", t_inc), w, sprintf("maxabsdiff_vs_full_C2=%.3g", dmax)))
wr("ll", sprintf("%.8f", c(m0$logLikelihood, m1$logLikelihood))); wr("ests_scratch", sprintf("%.8g", m0$parameters)); wr("ests_reuse", sprintf("%.8g", m1$parameters))
wr("version", paste0("goldfish ", packageVersion("goldfish"), " engine ", engine))
