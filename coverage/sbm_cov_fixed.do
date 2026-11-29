* nwsbm option runs, corrected harness: blocks(3) is given WITHOUT maxblocks() (the two cannot be combined); all other options as in lsm_sbm_cov.do
version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/hdr.do"
do "`bdir'/scripts/loadcsvnet.do"
loadnet "`bdir'/data/lsm/sbm_n50.csv" 0
local c = 0
foreach eff in "model(bernoulli)" "model(poisson)" "model(gaussian)" "model(poisson) degreecorrected" "blocks(3)" "fast" "restarts(2)" "icl(exact)" "icl(exact) greedy" "model(gaussian) blockvar" {
	local ++c
	if strpos(`"`eff'"', "blocks(") local mb ""
	else local mb "maxblocks(4)"
	capture quietly nwsbm bnet, `mb' seed(1) nodisplay `eff'
	local rc = _rc
	if `rc' == 0 di "SBM `c' [`eff'] rc 0 Q " e(Q)
	else di "SBM `c' [`eff'] rc `rc'"
}
