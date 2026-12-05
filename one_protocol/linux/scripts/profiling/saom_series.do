version 17
set more off
local bdir : env BENCH
local model : env MODEL
local seed : env SEED
local k3 : env K3
do "`bdir'/scripts/benchmark/hdr.do"
global XDIR "`bdir'/data/saom"
include "`bdir'/scripts/benchmark/bench_models.do"
mata: __nwsaom_cores = 1
_bench_data N1
qui nwsaom, `cmd_N1' seed(100) cores(1)
_bench_data N2
local w "waves(glasgow1 glasgow2 glasgow3)"
local base "outdegree"
if "`model'" == "M1" local cmd "`w' outdegree"
if "`model'" == "M2" local cmd "`w' outdegree reciprocity"
if "`model'" == "M3" local cmd "`w' outdegree reciprocity indegpopularity outactivity"
if "`model'" == "M4" local cmd "`w' outdegree reciprocity transtrip"
if "`model'" == "M5" local cmd "`w' outdegree reciprocity transtrip transties gwesp(.69) cycle3"
if "`model'" == "M6" local cmd "`w' outdegree reciprocity transtrip transties gwesp(.69) cycle3 transrectrip indegpopularity outactivity"
timer clear 1
timer on 1
capture noisily nwsaom, `cmd' seed(`seed') cores(1) k3(`k3')
local rc = _rc
timer off 1
quietly timer list 1
di "DIAG `model' seed `seed' k3 `k3' rc `rc' secs " %8.4f r(t1) " tconv " %6.3f e(tconv_max)
