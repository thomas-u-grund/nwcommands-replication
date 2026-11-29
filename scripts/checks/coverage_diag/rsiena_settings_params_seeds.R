suppressMessages(library(RSiena))
w <- lapply(list(s501,s502,s503), function(x){x[x>1]<-0; diag(x)<-0; x})
for (k in 1:2) { x <- w[[k]]; u <- (x + t(x)) > 0; two <- u | ((u %*% u) > 0); diag(two) <- FALSE
  size <- rowSums(two); od <- rowSums(x); inside <- sum(w[[k+1]] * two)
  cat("start wave",k,": primary setting size median",median(size),"range",range(size),"| actors where size - outdegree > 10:",sum(size-od>10),"of 50",
      "| end-wave ties inside start setting:",inside,"of",sum(w[[k+1]]),"\n") }
# same effect with other parameters
d <- sienaDataCreate(friendship=sienaDependent(array(unlist(w), dim=c(50,50,3))))
for (p in c(1,2,5,10)) for (s in 1:3) {
  eff <- setEffect(getEffects(d), primCompress, parameter=p, character=FALSE, verbose=FALSE)
  r <- tryCatch({ invisible(capture.output(f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=s), data=d, effects=eff, batch=TRUE, silent=TRUE, useCluster=FALSE)))
    sprintf("b %.3f se %.3f tconvmax %.3f target %g", f$theta[3], f$se[3], f$tconv.max, f$targets[3]) }, error=function(e) paste("ERROR", conditionMessage(e)))
  cat("RES R primCompress parm",p,"seed",s,r,"\n") }
# spread of isolatePop estimates across seeds
for (s in 1:10) { invisible(capture.output(f <- siena07(sienaAlgorithmCreate(projname=NULL, seed=s), data=d, effects=includeEffects(getEffects(d), isolatePop, verbose=FALSE), batch=TRUE, silent=TRUE, useCluster=FALSE)))
  cat(sprintf("RES R isolatePop seed %d b %.2f se %.2f tconvmax %.3f\n", s, f$theta[3], f$se[3], f$tconv.max)) }
