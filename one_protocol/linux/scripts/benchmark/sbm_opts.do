set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/sbm_n50.csv" 0
qui nwsbm bnet, maxblocks(5) seed(100) nodisplay
foreach n in 200 300 {
	loadnet "`bdir'/data/lsm/sbm_n`n'.csv" 0
	foreach opt in "" "fast" "restarts(1)" "restarts(0)" "fast restarts(1)" {
		forvalues r = 1/3 {
			timer clear 1
			timer on 1
			capture quietly nwsbm bnet, maxblocks(5) seed(`r') nodisplay `opt'
			local rc = _rc
			timer off 1
			quietly timer list 1
			di "SBM n=`n' opt[`opt'] rep `r' rc `rc' seconds " %7.3f r(t1) " Q " e(Q) " ICL " %12.4f e(ICL)
		}
	}
}
