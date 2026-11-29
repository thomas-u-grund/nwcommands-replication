* One timed nwlsm fit in its own Stata process.  Environment: NET (lsm_n100 ...), SEED, THREADS, OUT, BENCH, BENCH_PLUS, BENCH_ADOPATH, NWC.
* Untimed warm-up fit (lsm_n50, seed 100) first; the timer covers the nwlsm command only (the network is loaded before).
version 17
set more off
local T = char(9)
local bdir : env BENCH
local net : env NET
local seed : env SEED
local thr : env THREADS
local out : env OUT
if "`thr'" == "" local thr 1
do "`bdir'/scripts/benchmark/hdr.do"
program probe, plugin using("`bdir'/scripts/profiling/shim/probe.plugin")
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/lsm_n50.csv" 0
qui nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(100) threads(`thr')
loadnet "`bdir'/data/lsm/`net'.csv" 0
timer clear 1
plugin call probe, "begin"
timer on 1
capture noisily quietly nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(`seed') threads(`thr')
local rc = _rc
timer off 1
plugin call probe, "end"
qui timer list 1
local secs = r(t1)
if `rc' exit `rc'
tempname b
matrix `b' = e(b)
local ess = .
local rhat = .
capture {
	qui estat mcmcdiag
	matrix D = r(diag)
	local rn : rownames D
	local i 0
	foreach r of local rn {
		local ++i
		if "`r'" == "loglik" local ess = D[`i', 1]
	}
}
file open fh using "`out'", write text replace
file write fh "secs`T'`=string(`secs', "%12.4f")'" _n
file write fh "converged`T'1" _n
file write fh "iters`T'." _n
file write fh "ll`T'`=string(e(ll_mean), "%18.8f")'" _n
file write fh "names`T'_cons`T'ess_loglik" _n
file write fh "ests`T'`=string(`b'[1,1], "%18.10g")'`T'`=string(`ess', "%18.6g")'" _n
file write fh "ses`T'.`T'." _n
file write fh "version`T'nwlsm `e(version)' stata `c(stata_version)' threads `thr' N `e(N)'" _n
file close fh
