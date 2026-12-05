* One timed nwsbm fit in its own Stata process.  Environment: NET (sbm_n200 ...), SEED, OUT, BENCH, BENCH_PLUS, BENCH_ADOPATH, NWC.
version 17
set more off
local T = char(9)
local bdir : env BENCH
local net : env NET
local seed : env SEED
local out : env OUT
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/sbm_n50.csv" 0
qui nwsbm bnet, maxblocks(5) seed(100) nodisplay
loadnet "`bdir'/data/lsm/`net'.csv" 0
local reps : env REPS
forvalues r = 1/`reps' {
	local seed = `r'

	quietly nwsbm bnet, maxblocks(5) seed(`r') nodisplay
}
di "PROFRUN done"