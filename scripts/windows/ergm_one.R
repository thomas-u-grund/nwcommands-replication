# One timed ergm fit in its own process.  Usage: Rscript ergm_one.R MODEL SEED OUTFILE   (env BENCH; optional ERGM_CTRL = extra control.ergm args as R code)
# Untimed warm-up fit (seed 99) first; the timer covers ergm() only.
suppressMessages({library(network); library(ergm)})
a <- commandArgs(TRUE); id <- a[1]; seed <- as.integer(a[2]); out <- a[3]
D <- file.path(Sys.getenv("BENCH"), "nwergm", "networks")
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
ctrl_extra <- Sys.getenv("ERGM_CTRL")
fit <- function(s) {
  x <- setup(id); set.seed(s); nwk <- x$nw
  fm <- update(x$f, nwk ~ .); environment(fm) <- environment()
  ctl <- if (nzchar(ctrl_extra)) eval(parse(text = paste0("control.ergm(seed = ", s, ", ", ctrl_extra, ")"))) else control.ergm(seed = s)
  eargs <- Sys.getenv("ERGM_ARGS"); ea <- if (nzchar(eargs)) eval(parse(text = paste0("list(", eargs, ")"))) else list()
  t <- system.time(f <- do.call(ergm, c(list(fm, control = ctl), ea)))[["elapsed"]]
  list(t = t, f = f) }
invisible(fit(99L))
r <- fit(seed); f <- r$f
sm <- summary(f)$coefficients
wr <- function(k, v) cat(k, "\t", paste(v, collapse = "\t"), "\n", sep = "", file = out, append = TRUE)
unlink(out)
wr("secs", sprintf("%.4f", r$t)); wr("converged", as.integer(!isTRUE(f$failure)))
wr("iters", if (!is.null(f$iterations)) f$iterations else NA); wr("ll", sprintf("%.8f", tryCatch(as.numeric(logLik(f, add = FALSE)), error = function(e) NA)))
wr("names", names(coef(f))); wr("ests", sprintf("%.10g", coef(f))); wr("ses", sprintf("%.10g", sm[, "Std. Error"]))
wr("version", paste0("ergm ", packageVersion("ergm"), " samplesize ", if (!is.null(f$control$MCMC.samplesize)) f$control$MCMC.samplesize else NA,
   " burnin ", f$control$MCMC.burnin, " interval ", f$control$MCMC.interval))
