* nwergm sampler throughput, Windows port of ergm_tp3.do ().
* untimed warm-up call, then timed calls at interval 2000, 102000, 2000, 102000 (burn-in 200000, nsim 20, seed 1) in both modes.

set more off
local n : env N
local theta : env THETA
local terms : env TERMS
local bdir : env BENCH
do "`bdir'/scripts/hdr.do"
mata:
real rowvector tpstat(real matrix A, real scalar al)
{
	real matrix A2
	A = (A :== 1)
	A2 = A * A
	return (sum(A)/2, exp(al) * sum((1 :- (1 - exp(-al)):^A2) :* A) / 2, sum(A :* A2) / 6)
}
end
foreach mode in net stats {
	local opt = cond("`mode'" == "net", "generate(tpnet)", "output(stats) generate(tpfr)")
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

