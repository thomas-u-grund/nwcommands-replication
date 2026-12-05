* nwergm sampler throughput, 1.16.0: untimed warm-up call (the first simulate call of a Stata process carries about 1 s of one-off cost), then timed calls at interval 2000, 102000, 2000, 102000 (burn-in 200000, nsim 20, seed 1), once with generate() networks (mode net, as ergm_tp.do) and once with output(stats) (mode stats).
* env N THETA TERMS BENCH
set more off
local n : env N
local theta : env THETA
local terms : env TERMS
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
foreach mode in net stats {
	local opt = cond("`mode'" == "net", "generate(tpnet) replace", "output(stats) generate(tpfr) replace")
	quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(2000) seed(1) `opt'
	foreach I in 2000 102000 2000 102000 {
		timer clear 1
		timer on 1
		quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(`I') seed(1) `opt'
		timer off 1
		quietly timer list 1
		di "TP3 `mode' `I' " %9.4f r(t1)
	}
}
