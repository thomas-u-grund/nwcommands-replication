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
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/lsm_n50.csv" 0
qui nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(100) threads(`thr')
loadnet "`bdir'/data/lsm/`net'.csv" 0
local reps : env REPS
forvalues r = 1/`reps' {
	local seed = `r'

	quietly nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(`r') threads(`thr')
}
di "PROFRUN done"