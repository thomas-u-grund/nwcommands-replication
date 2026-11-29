version 17
set more off
local bdir : env BENCH
local tag : env SBMTAG
do "`bdir'/scripts/benchmark/hdr.do"
nwuse "`bdir'/data/sbmgrid.nwdta"
import delimited using "`bdir'/data/sbmgrid_index.csv", clear varnames(1) stringcols(1 6)
local N = _N
tempname fh
file open `fh' using "`bdir'/results/sbm_ari_raw/memb_`tag'.csv", write replace
file write `fh' "file,opt,actor,block,Q,ICL,secs" _n
* warm-up (first call in a process is slow)
preserve
nwload g001
capture quietly nwsbm g001, maxblocks(10) seed(1) nodisplay
restore
forvalues i = 1/`N' {
	local f = file[`i']
	local n = n[`i']
	local nm = net[`i']
	preserve
	nwload `nm'
	foreach opt in "" "fast" "restarts(2)" "restarts(20)" {
		timer clear 1
		timer on 1
		capture quietly nwsbm `nm', maxblocks(10) seed(1) nodisplay generate(blk) replace `opt'
		local rc = _rc
		timer off 1
		quietly timer list 1
		local secs = r(t1)
		if `rc' == 0 {
			local q = e(Q)
			local icl = e(ICL)
			forvalues a = 1/`n' {
				file write `fh' "`f',`opt',`a'," (blk[`a']) ",`q',`icl',`secs'" _n
			}
		}
		else file write `fh' "`f',`opt',0,.,.,.,`secs'" _n
	}
	restore
}
file close `fh'
