# Networks simulated at the mean estimates of each program (converged benchmark fits), with the same simulator and seed
# (simulate of ergm), compared on statistics that are not terms of the model.  BENCH=<repo> Rscript ergm_sim.R OUTFILE
suppressMessages({library(network); library(ergm); library(sna)})
B <- Sys.getenv("BENCH"); out <- commandArgs(TRUE)[1]
src <- readLines(file.path(B, "scripts", "benchmark", "ergm_one.R"))
eval(parse(text = src[grep("^D <- ", src):(grep("^ctrl_extra", src) - 1)]))   # rdm, mk, grp, setup()
raw <- read.csv(file.path(B, "timings", "paper", "ergm.csv"))
res <- NULL
for (id in c("Lazega", "B6")) {
  x <- setup(id); nwk <- x$nw; fm <- update(x$f, nwk ~ .); environment(fm) <- environment()
  stats <- function(nw) {
    A <- as.sociomatrix(nw); diag(A) <- 0; dirn <- is.directed(nw); A2 <- A %*% A
    G <- geodist(A, inf.replace = Inf)$gdist; p <- if (dirn) G[row(G) != col(G)] else G[upper.tri(G)]
    if (dirn) c(ties = sum(A), triples_transitive = sum(A * A2), cycles3 = sum(A * t(A2)) / 3, sd_indegree = sd(colSums(A)), sd_outdegree = sd(rowSums(A)),
                pairs_distance2 = sum(p == 2), pairs_distance3 = sum(p == 3))
    else c(ties = sum(A) / 2, triangles = sum(A * A2) / 6, sd_degree = sd(rowSums(A)), isolates = sum(rowSums(A) == 0), max_degree = max(rowSums(A)),
           pairs_distance3 = sum(p == 3), pairs_unreachable = sum(is.infinite(p)))
  }
  nsim <- if (id == "Lazega") 2000 else 400
  sim <- list()
  for (prog in c("ergm", "nwergm")) {
    r <- raw[raw$cell == id & raw$impl == prog & raw$status == "ok" & raw$converged == 1, ]
    co <- colMeans(do.call(rbind, lapply(strsplit(r$ests, "\t"), as.numeric)))
    stopifnot(length(co) == length(summary(fm)))
    nets <- simulate(fm, coef = unname(co), nsim = nsim, seed = 2026, control = control.simulate.formula(MCMC.burnin = if (id == "Lazega") 1e6 else 5e6, MCMC.interval = if (id == "Lazega") 5e4 else 2e5))
    sim[[prog]] <- t(sapply(nets, stats))
    cat(id, prog, nrow(r), "fits; coefficients:", format(co, digits = 5), "\n")
  }
  ob <- stats(nwk)
  for (s in names(ob)) { a <- sim$ergm[, s]; b <- sim$nwergm[, s]; p <- sqrt((var(a) + var(b)) / 2)
    res <- rbind(res, data.frame(model = id, statistic = s, observed = ob[[s]], mean_at_ergm = mean(a), mean_at_nwergm = mean(b), sd_at_ergm = sd(a), sd_at_nwergm = sd(b),
                                 diff_in_sd = if (p > 0) (mean(b) - mean(a)) / p else 0, nsim = nsim)) }
}
write.csv(res, out, row.names = FALSE); print(res, digits = 4)
