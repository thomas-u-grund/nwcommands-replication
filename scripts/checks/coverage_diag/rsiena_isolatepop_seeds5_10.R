suppressMessages(library(RSiena))
w <- lapply(list(s501,s502,s503), function(x){x[x>1]<-0; diag(x)<-0; x})
d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(50,50,3))))
# spread of isolatePop estimates across seeds
for (s in 5:10) { r <- try({ invisible(capture.output(f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=s), data=d, effects=includeEffects(getEffects(d), isolatePop, verbose=FALSE), batch=TRUE, silent=TRUE, useCluster=FALSE)))
  cat(sprintf("RES R isolatePop seed %d b %.2f se %.2f tconvmax %.3f\n", s, f$theta[3], f$se[3], f$tconv.max)) }) }
