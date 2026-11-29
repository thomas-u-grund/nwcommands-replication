version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
nwuse "`bdir'/data/sbmgrid.nwdta"
import delimited using "`bdir'/data/sbmgrid_index.csv", clear varnames(1) stringcols(1 6)
local N = _N
forvalues i = 1/`N' {
	local f = file[`i']
	local nm = net[`i']
	preserve
	nwload `nm'
	foreach opt in "" "fast" "restarts(2)" "restarts(20)" {
		timer clear 1
		timer on 1
		capture quietly nwsbm `nm', maxblocks(10) seed(1) nodisplay `opt'
		local rc = _rc
		timer off 1
		quietly timer list 1
		di "G `f' opt[`opt'] rc `rc' secs " %8.4f r(t1) " Q " e(Q) " ICL " %14.4f e(ICL)
	}
	restore
}
