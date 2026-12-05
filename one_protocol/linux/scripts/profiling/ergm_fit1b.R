# One timed ergm fit in its own process.  Usage: Rscript ergm_one.R MODEL SEED OUTFILE   (env BENCH; optional ERGM_CTRL = extra control.ergm args as R code)
# Untimed warm-up fit (seed 99) first; the timer covers ergm() only.
suppressMessages({library(network); library(ergm)})
a <- commandArgs(TRUE); id <- a[1]; seed <- as.integer(a[2]); out <- a[3]
D <- file.path(Sys.getenv("BENCH"), "data", "ergm")
rdm <- function(f) as.matrix(read.csv(file.path(D, f), header = FALSE))
mk <- function(f, directed, attr = NULL) {
  M <- rdm(f); diag(M) <- 0; M[M != 0] <- 1
  nw <- network(M, directed = directed, loops = FALSE)
  if (!is.null(attr)) for (n in names(attr)) set.vertex.attribute(nw, n, attr[[n]])
  nw }
grp <- function(f) read.csv(file.path(D, f), header = FALSE)[[1]]
setup <- function(id) switch(id,
  B1 = list(nw = mk("bench_net.csv", TRUE), f = ~ edges + mutual),
  B2 = list(nw = mk("net100dir.csv", TRUE, list(grp = grp("attr100dir.csv"))), f = ~ edges + mutual + nodematch("grp")),
  B3 = list(nw = mk("net100undir.csv", FALSE), f = ~ edges + gwesp(0.5, fixed = TRUE)),
  B4 = list(nw = mk("net500.csv", FALSE, list(grp = grp("attr500.csv"))), f = ~ edges + nodematch("grp") + gwesp(0.5, fixed = TRUE)),
  B5 = list(nw = mk("net1000.csv", TRUE, list(grp = grp("attr1000.csv"))), f = ~ edges + mutual + nodematch("grp")),
  B6 = list(nw = mk("net_sp.csv", FALSE), f = ~ edges + gwesp(0.5, fixed = TRUE) + gwnsp(0.5, fixed = TRUE)),
  Lazega = { at <- read.csv(file.path(D, "lazega_attr.csv"))
    list(nw = mk("lazega_adv.csv", TRUE, as.list(at)),
         f = ~ edges + mutual + nodematch("officen") + nodematch("practicen") + nodeofactor("statusn") + nodeifactor("statusn") + gwesp(0.5, fixed = TRUE)) },
  Mesa = { at <- read.csv(file.path(D, "mesa_attr.csv"))
    list(nw = mk("mesa.csv", FALSE, as.list(at)), f = ~ edges + nodematch("grade") + nodematch("racen") + gwesp(0.25, fixed = TRUE)) },
  stop("unknown model"))
x <- setup(id); nwk <- x$nw; fm <- update(x$f, nwk ~ .); set.seed(seed)
t0 <- proc.time()[["elapsed"]]; f <- ergm(fm, control = control.ergm(seed = seed), eval.loglik = (Sys.getenv("LOGLIK") == "1")); cat("FITSECS", proc.time()[["elapsed"]] - t0, "\n")
cat("FITDONE iterations", f$iterations, "\n")
