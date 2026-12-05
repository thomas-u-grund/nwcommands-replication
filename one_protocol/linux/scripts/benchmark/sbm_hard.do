set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
foreach k in 1 2 3 {
	loadnet "`bdir'/data/lsm/sbmhard_`k'.csv" 0
	foreach opt in "" "fast" {
		foreach r in 1 2 3 {
			timer clear 1
			timer on 1
			quietly nwsbm bnet, maxblocks(8) seed(`r') nodisplay `opt'
			timer off 1
			quietly timer list 1
			di "HARD net `k' opt[`opt'] seed `r' seconds " %7.3f r(t1) " Q " e(Q) " ICL " %12.3f e(ICL)
		}
	}
}
