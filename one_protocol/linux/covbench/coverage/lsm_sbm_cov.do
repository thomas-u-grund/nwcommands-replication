version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/hdr.do"
do "`bdir'/scripts/loadcsvnet.do"
loadnet "`bdir'/data/lsm/lsm_n50.csv" 1
local c = 0
foreach eff in "dim(2)" "dim(1)" "dim(3)" "bilinear" "clusters(2)" "sender" "receiver" "sociality" "family(poisson)" "family(binomial) trials(1)" "family(normal)" "chains(2)" "dim(2) savedraws(/tmp/lsm_cov_draws.dta)" {
	local ++c
	capture quietly nwlsm bnet, `eff' nsample(200) burnin(200) interval(5) seed(1) threads(1)
	di "LSM `c' [`eff'] rc " _rc
}
loadnet "`bdir'/data/lsm/lsm_n50.csv" 0
foreach eff in "dim(2)" "bilinear" "clusters(2)" "sociality" "family(poisson)" "family(normal)" {
	local ++c
	capture quietly nwlsm bnet, `eff' nsample(200) burnin(200) interval(5) seed(1) threads(1)
	di "LSM `c' undirected [`eff'] rc " _rc
}
* covariates: edge covariate network and absdiff
loadnet "`bdir'/data/lsm/sbm_n50.csv" 0
local c = 0
foreach eff in "model(bernoulli)" "model(poisson)" "model(gaussian)" "model(poisson) degreecorrected" "blocks(3)" "fast" "restarts(2)" "icl(exact)" "icl(exact) greedy" "model(gaussian) blockvar" {
	local ++c
	capture quietly nwsbm bnet, maxblocks(4) seed(1) nodisplay `eff'
	di "SBM `c' [`eff'] rc " _rc " Q " e(Q)
}
