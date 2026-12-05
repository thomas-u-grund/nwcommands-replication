suppressMessages(library(sbm)); a <- commandArgs(TRUE)
for (n in c(50,100,200,300)) { A <- unname(as.matrix(read.csv(file.path(a[1], sprintf("sbm_n%d.csv", n)), header = FALSE))); set.seed(1)
  m <- estimateSimpleSBM(A, "bernoulli", directed = FALSE, estimOptions = list(verbose = FALSE, plot = FALSE, nbCores = 1, exploreMax = 5))
  write.table(m$connectParam$mean, file.path(a[2], sprintf("R_pi_%d.csv", n)), sep = ",", row.names = FALSE, col.names = FALSE)
  cat(n, m$nbBlocks, m$ICL, packageVersion("sbm") |> as.character(), "\n") }
