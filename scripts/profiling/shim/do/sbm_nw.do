* One timed nwsbm fit in its own Stata process.  Environment: NET (sbm_n200 ...), SEED, OUT, BENCH, BENCH_PLUS, BENCH_ADOPATH, NWC.
version 17
set more off
local T = char(9)
local bdir : env BENCH
local net : env NET
local seed : env SEED
local out : env OUT
do "`bdir'/scripts/benchmark/hdr.do"
program probe, plugin using("`bdir'/scripts/profiling/shim/probe.plugin")
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/sbm_n50.csv" 0
qui nwsbm bnet, maxblocks(5) seed(100) nodisplay
loadnet "`bdir'/data/lsm/`net'.csv" 0
timer clear 1
plugin call probe, "begin"
timer on 1
capture noisily quietly nwsbm bnet, maxblocks(5) seed(`seed') nodisplay
local rc = _rc
timer off 1
plugin call probe, "end"
qui timer list 1
local secs = r(t1)
if `rc' exit `rc'
local q = e(Q)
local icl = e(ICL)
file open fh using "`out'", write text replace
file write fh "secs`T'`=string(`secs', "%12.4f")'" _n
file write fh "converged`T'1" _n
file write fh "iters`T'." _n
file write fh "ll`T'`=string(`icl', "%18.6f")'" _n
file write fh "names`T'Q`T'ICL" _n
file write fh "ests`T'`q'`T'`=string(`icl', "%18.6f")'" _n
file write fh "ses`T'.`T'." _n
file write fh "version`T'nwsbm `e(version)' stata `c(stata_version)'" _n
file close fh
