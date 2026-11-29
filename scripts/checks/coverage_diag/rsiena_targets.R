suppressMessages(library(RSiena))
w <- lapply(list(s501,s502,s503), function(x){x[x>1]<-0; diag(x)<-0; x})
d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(50,50,3))))
e0 <- getEffects(d)
for (nm in c("isolatePop","primCompress")) { i <- e0$shortName==nm; print(data.frame(shortName=e0$shortName[i], type=e0$type[i], parm=e0$parm[i], name=e0$effectName[i], setting=e0$setting[i])) }
for (k in 1:3) { x <- w[[k]]; iso <- rowSums(x)==0 & colSums(x)==0; only <- colSums(x)==1 & rowSums(x)==0
  cat("wave",k,"ties",sum(x),"actors with outdegree 0:",sum(rowSums(x)==0),"full isolates",sum(iso),"actors with outdegree 0 and indegree exactly 1:",sum(only),"-> ids",which(only),"\n") }
for (nm in c("isolatePop","primCompress")) {
  cat("=====",nm,"\n")
  r <- try({ eff <- includeEffects(getEffects(d), nm, character=TRUE)
    f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=1), data=d, effects=eff, batch=TRUE, silent=TRUE, useCluster=FALSE, returnDeps=FALSE)
    cat("targets", f$targets, "\n"); cat("targets by period:\n"); print(f$targets2)
    cat("theta", f$theta, "\nse", f$se, "\ntconv", f$tconv, "max", f$tconv.max, "\nfixed", f$fixed, "\n")
    cat("mean simulated minus target:", colMeans(f$sf), "\nsd:", apply(f$sf,2,sd), "\n") })
}
