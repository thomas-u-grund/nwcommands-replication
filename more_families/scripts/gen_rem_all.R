# Regenerates the six REM event/covariate files of data/rem (same generator as nwrem/dev/speed/gen_and_time_R.R (four ladder sizes) and scripts/gen_rem.R (e5000_n20, e5000_n100)).
# Usage: BENCH=<outdir> Rscript gen_rem_all.R   (writes <outdir>/<id>_events.csv and <id>_cov.csv)
B <- Sys.getenv("BENCH"); dir.create(B, showWarnings = FALSE, recursive = TRUE)
allids <- c("e200","e1000","e5000","e20000")
gen <- function(nev, n, seed) {
  set.seed(seed)
  cs <- rnorm(n); cr <- rnorm(n); ci <- rnorm(n)
  ws <- exp(0.7*rnorm(n) + 0.3*cs); wr <- exp(0.7*rnorm(n) + 0.2*cr)
  el <- matrix(0, nev, 3); last <- NULL
  for (i in seq_len(nev)) {
    u <- runif(1)
    if (i > 1 && u < 0.2) { j <- sample.int(i-1,1); s <- el[j,2]; r <- el[j,3] }
    else if (i > 1 && u < 0.3) { j <- sample.int(i-1,1); s <- el[j,3]; r <- el[j,2] }
    else { s <- sample.int(n,1,prob=ws); r <- sample.int(n,1,prob=wr); while (r==s) r <- sample.int(n,1,prob=wr) }
    el[i,] <- c(i,s,r)
  }
  # make sure every actor appears
  miss <- setdiff(seq_len(n), unique(c(el[,2],el[,3])))
  for (m in miss) { k <- sample.int(nev,1); if (runif(1)<.5) el[k,2] <- m else el[k,3] <- m
    if (el[k,2]==el[k,3]) el[k,3] <- (el[k,3] %% n) + 1 }
  stopifnot(all(el[,2]!=el[,3]), length(unique(c(el[,2],el[,3])))==n)
  list(el=el, cs=cs, cr=cr, ci=ci)
}

sizes <- data.frame(id=c("e200","e1000","e5000","e20000","e5000_n20","e5000_n100"), nev=c(200,1000,5000,20000,5000,5000), n=c(20,30,50,100,20,100),
                    seed=c(20261026+1:4, 20261026+11, 20261026+12))
for (k in seq_len(nrow(sizes))) { z <- sizes[k,]; d <- gen(z$nev, z$n, z$seed)
  write.csv(data.frame(sender=d$el[,2], receiver=d$el[,3], eventtime=d$el[,1]), file.path(B, paste0(z$id,"_events.csv")), row.names=FALSE)
  write.csv(data.frame(covsnd=d$cs, covrec=d$cr, covint=d$ci), file.path(B, paste0(z$id,"_cov.csv")), row.names=FALSE) }
