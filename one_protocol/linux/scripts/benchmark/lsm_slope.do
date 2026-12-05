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
local bu : env BURN
local ns : env NS
local iv : env INT
if "`thr'" == "" local thr 1
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/lsm_n50.csv" 0
qui nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(100) threads(`thr')
loadnet "`bdir'/data/lsm/`net'.csv" 0
timer clear 1
timer on 1
capture noisily quietly nwlsm bnet, dim(2) nsample(`ns') burnin(`bu') interval(`iv') seed(`seed') threads(`thr')
local rc = _rc
timer off 1
qui timer list 1
local secs = r(t1)
if `rc' exit `rc'
file open fh using "`out'", write text replace
file write fh "secs`T'`=string(`secs', "%12.4f")'" _n
file close fh
