version 17
set more off
local bdir : env BENCH
local dir : env DIRECTED
local net : env NET
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/`net'.csv" `dir'
foreach cmd in nwbetween nwcloseness nwevcent {
	local g1 "generate(wm)"
	if "`cmd'" == "nwcloseness" local g1 "generate(wm wf wn)"
	quietly `cmd' bnet, `g1' replace
	capture drop wm wf wn
	forvalues r = 1/3 {
		timer clear 1
		timer on 1
		local g2 "generate(w`r')"
		if "`cmd'" == "nwcloseness" local g2 "generate(w`r' f`r' n`r')"
		quietly `cmd' bnet, `g2' replace
		timer off 1
		quietly timer list 1
		di "CT `cmd' directed `dir' net `net' rep `r' secs " %8.4f r(t1)
		capture drop w`r' f`r' n`r'
	}
}
