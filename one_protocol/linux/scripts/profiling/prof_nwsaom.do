version 17
set more off
local bdir : env BENCH
local model : env MODEL
local reps : env REPS
do "`bdir'/scripts/benchmark/hdr.do"
global XDIR "`bdir'/data/saom"
include "`bdir'/scripts/benchmark/bench_models.do"
include "`bdir'/scripts/benchmark/saom_models_x.do"
mata: __nwsaom_cores = 1
_bench_data N1
qui nwsaom, `cmd_N1' seed(100) cores(1)
_bench_data `model'
timer clear 1
timer on 1
forvalues r = 1/`reps' {
	quietly nwsaom, `cmd_`model'' seed(`r') cores(1)
}
timer off 1
quietly timer list 1
di "PROFRUN fits seconds " %8.3f r(t1)
