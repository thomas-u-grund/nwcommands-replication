# sbm and blockmodels on the 192 planted-block networks; both explore 1..10 blocks.  args: netdir index out
suppressMessages({library(sbm); library(blockmodels)})
a <- commandArgs(TRUE); idx <- read.csv(a[2]); out <- a[3]
cat("file,program,actor,block,Q,ICL\n", file = out)
for (f in idx$file) {
  A <- unname(as.matrix(read.csv(file.path(a[1], f), header = FALSE, na.strings = "."))); stopifnot(all(is.na(diag(A))), sum(is.na(A)) == nrow(A)); diag(A) <- 0
  stopifnot(isSymmetric(A), all(A %in% 0:1), all(diag(A) == 0))
  r <- list()
  r$sbm <- tryCatch({ set.seed(1); m <- estimateSimpleSBM(A, "bernoulli", directed = FALSE, estimOptions = list(verbosity = 0, plot = FALSE, nbCores = 1, exploreMin = 10, exploreMax = 10))
    list(z = apply(m$probMemberships, 1, which.max), Q = m$nbBlocks, icl = m$ICL) }, error = function(e) { message(f, " sbm: ", conditionMessage(e)); NULL })
  r$blockmodels <- tryCatch({ set.seed(1); bm <- BM_bernoulli("SBM_sym", A, verbosity = 0, plotting = "", explore_min = 10, explore_max = 10, ncores = 1); bm$estimate()
    i <- which.max(bm$ICL); list(z = apply(bm$memberships[[i]]$Z, 1, which.max), Q = i, icl = bm$ICL[i]) }, error = function(e) { message(f, " blockmodels: ", conditionMessage(e)); NULL })
  for (p in names(r)) if (!is.null(r[[p]])) cat(paste(f, p, seq_along(r[[p]]$z), r[[p]]$z, r[[p]]$Q, sprintf("%.8f", r[[p]]$icl), sep = ",", collapse = "\n"), "\n", sep = "", file = out, append = TRUE)
  cat(f, "done\n")
}
