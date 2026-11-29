suppressMessages(library(RSiena))
for (k in 1:3) { w <- lapply(1:3, function(i) as.matrix(read.csv(sprintf("iso%d_w%d.csv",k,i), header=FALSE)))
  d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(100,100,3))))
  for (s in 1:3) { r <- try({ invisible(capture.output(f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=s), data=d, effects=includeEffects(getEffects(d), isolatePop, verbose=FALSE), batch=TRUE, silent=TRUE, useCluster=FALSE)))
    cat("RES R data",k,"seed",s,"b",f$theta,"se",f$se,"tconvmax",f$tconv.max,"\n") }, silent=TRUE); if (inherits(r,"try-error")) cat("RES R data",k,"seed",s,"ERROR",gsub("\n"," ",conditionMessage(attr(r,"condition"))),"\n") } }
