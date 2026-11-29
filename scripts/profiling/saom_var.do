* nwsaom fit of an X-model with extra options (env OPTS), writing estimates and SEs.  env MODEL SEED OPTS OUT BENCH BENCH_PLUS BENCH_ADOPATH NWC
version 17
set more off
local T = char(9)
local bdir : env BENCH
local model : env MODEL
local seed : env SEED
local opts : env OPTS
local out : env OUT
do "`bdir'/scripts/benchmark/hdr.do"
global XDIR "`bdir'/data/saom"
include "`bdir'/scripts/benchmark/bench_models.do"
include "`bdir'/scripts/benchmark/saom_models_x.do"
mata: __nwsaom_cores = 1
_bench_data N1
qui nwsaom, `cmd_N1' seed(100) cores(1)
local isx = inlist("`model'", "X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8")
if `isx' _x_data `model'
else _bench_data `model'
timer clear 1
timer on 1
capture noisily quietly nwsaom, `cmd_`model'' seed(`seed') cores(1) `opts'
local rc = _rc
timer off 1
quietly timer list 1
if `rc' exit `rc'
tempname b V
matrix `b' = e(b)
matrix `V' = e(V)
local nm0 : colnames `b'
local j 0
local line "`seed'`T'`=string(r(t1), "%9.3f")'`T'`=string(e(tconv_max), "%7.3f")'"
foreach nm of local nm0 {
	local ++j
	local line "`line'`T'`nm'`T'`=string(`b'[1,`j'], "%12.5f")'`T'`=string(sqrt(`V'[`j',`j']), "%12.5f")'"
}
file open fh using "`out'", write text append
file write fh "`line'" _n
file close fh
