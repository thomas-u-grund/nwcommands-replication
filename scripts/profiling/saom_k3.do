* diagnostics of one nwsaom fit: fit time, and the time per simulation (slope of estat simulate over nsim).  env MODEL SEED BENCH BENCH_PLUS BENCH_ADOPATH NWC
version 17
set more off
local bdir : env BENCH
local model : env MODEL
local seed : env SEED
local k3 : env K3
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
quietly nwsaom, `cmd_`model'' seed(`seed') cores(1) k3(`k3')
timer off 1
quietly timer list 1
di "DIAG fit_seconds " %9.3f r(t1)
