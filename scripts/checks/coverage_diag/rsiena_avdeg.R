suppressMessages(library(RSiena))
cat("RSiena", as.character(packageVersion("RSiena")), R.version.string, "\n")
w <- lapply(list(s501,s502,s503), function(x){x[x>1]<-0; x})
d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(50,50,3))))
a <- allEffects <- getEffects(d)$shortName
for (ef in c("avDeg","outMore.ego")) {
  eff <- getEffects(d); i <- which(eff$shortName==ef & eff$type=="eval")
  cat(ef,"parm",eff$parm[i],"\n")
  eff <- includeEffects(eff, ef, character=TRUE)
  for (s in 1:3) {
    alg <- sienaAlgorithmCreate(projname=NULL, seed=s)
    f <- siena07(alg, data=d, effects=eff, batch=TRUE, silent=TRUE, useCluster=FALSE)
    j <- which(f$requestedEffects$shortName==ef)
    cat("R",ef,s,"b",f$theta[j],"se",f$se[j],"tconv.max",f$tconv.max,"\n")
  }
}
