* Mean simulated statistics per network: ONE simulate call in a fresh Stata process (env MODE=net|stats, INTERVAL). Repeated generate(tpnet) calls that replace existing networks read back wrongly, so no earlier call may run.
* untimed warm-up call, then timed calls at interval 2000, 102000, 2000, 102000 (burn-in 200000, nsim 20, seed 1) in both modes.
* After the timed calls, one untimed call per mode and interval for the statistics (edges, gwesp(0.5), triangle of each of the 20 networks).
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
local mode : env MODE
local I : env INTERVAL
local opt = cond("`mode'" == "net", "generate(tpnet)", "output(stats) generate(tpfr)")
quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(`I') seed(1) `opt'
if "`mode'" == "stats" {
	frame tpfr: quietly ds
	frame tpfr: local vars `r(varlist)'
	local line ""
	foreach v of local vars {
		quietly frame tpfr: summarize `v'
		local line `line' `v'=`: di %9.4f r(mean)'
	}
	di "MS stats `I' `line'"
}
else {
	mata: S = J(20, 3, .)
	forvalues k = 1/20 {
		quietly nwtomata tpnet_`k', mat(M)
		mata: S[`k', .] = tpstat(M, 0.5)
	}
	mata: st_local("m1", strofreal(mean(S[,1]), "%9.4f")); st_local("m2", strofreal(mean(S[,2]), "%9.4f")); st_local("m3", strofreal(mean(S[,3]), "%9.4f"))
	di "MS net `I' edges=`m1' gwesp=`m2' triangle=`m3'"
}
