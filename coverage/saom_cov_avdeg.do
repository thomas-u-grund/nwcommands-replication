version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/hdr.do"
global XDIR "`bdir'/data/saom"
include "`bdir'/scripts/bench_models.do"
mata: __nwsaom_cores = 1
_bench_data N1
qui nwsaom, `cmd_N1' seed(100) cores(1)
_bench_data N2
import delimited using "`bdir'/coverage/saom_cov_list_avdeg.csv", clear varnames(1) stringcols(2 3)
local N = _N
forvalues i = 1/`N' {
	local short = short[`i']
	local opt = opt[`i']
	preserve
	_bench_data N2
	forvalues s = 1/3 {
		timer clear 1
		timer on 1
		capture quietly nwsaom, waves(glasgow1 glasgow2 glasgow3) outdegree reciprocity `opt' seed(`s') cores(1)
		local rc = _rc
		timer off 1
		quietly timer list 1
		local b = .
		local se = .
		local tc = .
		if `rc' == 0 {
			local b = el(e(b),1,3)
			local se = sqrt(el(e(V),3,3))
			local tc = e(tconv_max)
		}
		di "COV `i' `short' `s' rc `rc' secs " %8.3f r(t1) " tconv " %8.3f `tc' " b " %12.5f `b' " se " %12.5f `se'
	}
	restore
}
