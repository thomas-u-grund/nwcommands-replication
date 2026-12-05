suppressMessages(library(RSiena))
set.seed(1)
n <- 30
mk <- function(p) matrix(rbinom(n*n,1,p),n,n)
w1 <- mk(.1); w2 <- mk(.1); w3 <- mk(.1); diag(w1) <- diag(w2) <- diag(w3) <- 0
net <- sienaDependent(array(c(w1,w2,w3), dim=c(n,n,3)))
beh <- sienaDependent(matrix(sample(1:5,n*3,TRUE), n, 3), type="behavior")
cc <- coCovar(rnorm(n)); vc <- varCovar(matrix(rnorm(n*2), n, 2)); dc <- coDyadCovar(matrix(rnorm(n*n), n, n))
net2 <- sienaDependent(array(c(mk(.1),mk(.1),mk(.1)), dim=c(n,n,3)))
d1 <- sienaDataCreate(net, beh, cc, vc, dc)           # network + behaviour + covariates
e1 <- getEffects(d1)
d2 <- sienaDataCreate(net, net2, cc)                  # two networks (multiplex)
e2 <- getEffects(d2)
# undirected
u1 <- matrix(rbinom(n*n,1,.1),n,n); u1[lower.tri(u1)] <- t(u1)[lower.tri(u1)]; diag(u1) <- 0
u <- function() { m <- matrix(rbinom(n*n,1,.1),n,n); m[lower.tri(m)] <- t(m)[lower.tri(m)]; diag(m) <- 0; m }
unet <- sienaDependent(array(c(u(),u(),u()), dim=c(n,n,3)), type="oneMode"); 
# bipartite
A <- sienaNodeSet(n, nodeSetName="A"); B <- sienaNodeSet(15, nodeSetName="B")
bp <- sienaDependent(array(rbinom(n*15*3,1,.2), dim=c(n,15,3)), type="bipartite", nodeSet=c("A","B"))
d3 <- sienaDataCreate(bp, nodeSets=list(A,B)); e3 <- getEffects(d3)
out <- rbind(cbind(kind="network+behaviour", e1[,c("name","shortName","type","interaction1")]),
             cbind(kind="second network", e2[e2$name=="net2" , c("name","shortName","type","interaction1")]),
             cbind(kind="bipartite", e3[,c("name","shortName","type","interaction1")]))
write.csv(out, "coverage/rsiena_effects_all.csv", row.names=FALSE)
cat(nrow(out), "rows\n")
u1d <- sienaDataCreate(unet); e4 <- getEffects(u1d); write.csv(e4[,c("name","shortName","type")], "coverage/rsiena_effects_undirected.csv", row.names=FALSE); cat(nrow(e4), "undirected rows\n")
