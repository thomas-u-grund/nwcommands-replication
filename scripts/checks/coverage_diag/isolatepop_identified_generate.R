# independent ministep simulator: outdegree, reciprocity, isolatePop; 3 data sets, 100 actors, 3 waves
n <- 100; th <- c(-2.6, 2.0, 1.0)
obj <- function(x, i) { al <- which(x[i,]==1); th[1]*length(al) + th[2]*sum(x[al,i]) + if (length(al)) th[3]*sum(colSums(x[,al,drop=FALSE])==1 & rowSums(x[al,,drop=FALSE])==0) else 0 }
step <- function(x) { i <- sample(n,1); v <- numeric(n)
  for (j in 1:n) if (j==i) v[j] <- obj(x,i) else { y <- x; y[i,j] <- 1-y[i,j]; v[j] <- obj(y,i) }
  j <- sample(n,1,prob=exp(v-max(v))); if (j!=i) x[i,j] <- 1-x[i,j]; x }
for (k in 1:3) { set.seed(100+k)
  x <- matrix(rbinom(n*n,1,1.3/n),n,n); diag(x) <- 0
  for (s in 1:1500) x <- step(x)
  for (w in 1:3) { write.table(x, sprintf("iso%d_w%d.csv",k,w), sep=",", row.names=FALSE, col.names=FALSE)
    iso <- colSums(x)==1 & rowSums(x)==0; cat("data",k,"wave",w,"ties",sum(x),"qualifying friendships",sum(iso),"\n")
    if (w<3) for (s in 1:(4*n)) x <- step(x) } }
