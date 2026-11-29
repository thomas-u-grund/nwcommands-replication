suppressMessages(library(RSiena))
w <- lapply(list(s501,s502,s503), function(x){x[x>1]<-0; x})
d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(50,50,3))))
for (p in c(0,2)) for (s in 1:3) {
  eff <- setEffect(getEffects(d), outMore_ego, parameter=p)
  f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=s), data=d, effects=eff, batch=TRUE, silent=TRUE, useCluster=FALSE)
  cat("RES parm",p,"seed",s,"names",f$requestedEffects$shortName[f$requestedEffects$type=="eval"],"b",f$theta,"se",f$se,"\n")
}
