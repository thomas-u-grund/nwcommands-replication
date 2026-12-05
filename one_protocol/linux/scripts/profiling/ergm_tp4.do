* nwergm sampler throughput at three intervals, both output modes, untimed warm-up per mode (burn-in 200000, nsim 20, seed 1). env N THETA TERMS BENCH
set more off
local n : env N
local theta : env THETA
local terms : env TERMS
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
foreach mode in net stats {
	local opt = cond("`mode'" == "net", "generate(tpnet) replace", "output(stats) generate(tpfr) replace")
	quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(2000) seed(1) `opt'
	local line ""
	foreach I in 2000 52000 102000 {
		timer clear 1
		timer on 1
		quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(`I') seed(1) `opt'
		timer off 1
		quietly timer list 1
		local line "`line' `=string(r(t1), "%9.4f")'"
	}
	di "TP4 `mode' `line'"
}
