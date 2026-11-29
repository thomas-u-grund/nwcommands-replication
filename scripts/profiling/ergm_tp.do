* nwergm sampler throughput: simulate nsim networks from an empty start at fixed theta; two intervals, same burn-in; slope = cost per MCMC step.
* env N THETA TERMS (nwergm options text) BENCH_ADOPATH etc.
set more off
local n : env N
local theta : env THETA
local terms : env TERMS
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
foreach I in 2000 102000 {
	timer clear 1
	timer on 1
	quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(`I') seed(1) generate(tpnet)
	timer off 1
	quietly timer list 1
	di "TP interval `I' seconds " %9.4f r(t1)
}
