suppressMessages(library(RSiena))
w <- lapply(list(s501,s502,s503), function(x){x[x>1]<-0; diag(x)<-0; x})
d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(50,50,3))))
grid <- list(isolatePop=c(0,-2,-4,-6,-9,-13,-18,-25,-40), primCompress=c(2,0,-2,-5,-10,-20,-35,-45))
for (nm in names(grid)) for (b in grid[[nm]]) {
  eff <- includeEffects(getEffects(d), nm, character=TRUE, verbose=FALSE)
  i <- which(eff$include & eff$shortName==nm & eff$type=="eval"); eff$initialValue[i] <- b; eff$fix[i] <- TRUE
  j <- which(eff$include & eff$shortName=="recip" & eff$type=="eval"); eff$initialValue[j] <- 2.8
  r <- tryCatch({ invisible(capture.output(f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=1, n3=3000), data=d, effects=eff, batch=TRUE, silent=TRUE, useCluster=FALSE)))
    m <- colMeans(f$sf); s <- apply(f$sf,2,sd)
    sprintf("RES R %s b %g target %g simmean %.3f simsd %.3f tfixed %.3f others %.2f %.2f theta %.3f %.3f", nm, b, f$targets[3], f$targets[3]+m[3], s[3], m[3]/s[3], m[1]/s[1], m[2]/s[2], f$theta[1], f$theta[2])},
    error=function(e) sprintf("RES R %s b %g ERROR %s", nm, b, conditionMessage(e)))
  cat(r,"\n")
}
