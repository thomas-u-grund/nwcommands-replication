# Ministeps per phase-3 simulation in RSiena (returnChains) for the series models; usage: Rscript saom_chain.R MODEL
a <- commandArgs(TRUE); model <- a[1]
suppressMessages(library(RSiena)); source(file.path(Sys.getenv("BENCH"), "scripts", "benchmark", "saom_specs.R"))
d <- sienaDataCreate(friendship = net3()); e <- getEffects(d)
inc <- list(M2 = c("recip"), M3 = c("recip", "inPopSqrt", "outAct"), M4 = c("recip", "transTrip"), M5 = c("recip", "transTrip", "transTies", "gwespFF", "cycle3"),
            M6 = c("recip", "transTrip", "transTies", "gwespFF", "cycle3", "transRecTrip", "inPopSqrt", "outAct"))
for (nm in inc[[model]]) e <- includeEffects(e, nm, character = TRUE)
ans <- siena07(sienaAlgorithmCreate(projname = NULL, seed = 1, n3 = 200), data = d, effects = e, batch = TRUE, silent = TRUE, returnChains = TRUE)
ch <- ans$chain; L <- unlist(lapply(ch, function(x) lapply(x[[1]], function(p) length(p[[1]]))))
# structure: chain[[run]][[group]][[period]]  -> list of ministeps
len <- sapply(ch, function(run) sum(sapply(run[[1]], function(per) length(per))))
cat(sprintf("CHAIN %s sims %d mean ministeps per sim (both periods) %.1f sd %.1f; effects %d\n", model, length(len), mean(len), sd(len), sum(e$include & e$type != "rate")))
