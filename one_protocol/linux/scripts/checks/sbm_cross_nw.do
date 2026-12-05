* nwsbm memberships and e(pi) on sbm_n50..sbm_n300, settings of sbm_nw.do (maxblocks(5), seed from env SEED).  Env: BENCH, SEED, BENCH_PLUS, BENCH_ADOPATH, NWC
version 17
set more off
local bdir : env BENCH
local seed : env SEED
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/sbm_n50.csv" 0
qui nwsbm bnet, maxblocks(5) seed(100) nodisplay
foreach n in 50 100 200 300 {
	loadnet "`bdir'/data/lsm/sbm_n`n'.csv" 0
	qui nwsbm bnet, maxblocks(5) seed(`seed') nodisplay generate(blk) replace
	local q = e(Q)
	tempname fh
	file open `fh' using "`bdir'/results/sbm_cross_raw/nwsbm_sbm_n`n'_s`seed'.memb.csv", write replace
	file write `fh' "actor,block,Q,ICL" _n
	forvalues a = 1/`n' {
		file write `fh' "`a'," (blk[`a']) ",`q'," (e(ICL)) _n
	}
	file close `fh'
	matrix P = e(pi)
	file open `fh' using "`bdir'/results/sbm_cross_raw/nwsbm_sbm_n`n'_s`seed'.pi.csv", write replace
	forvalues i = 1/`q' {
		local line ""
		forvalues j = 1/`q' {
			local line "`line'`=cond(`j'>1, ",", "")'`=string(P[`i',`j'], "%18.12f")'"
		}
		file write `fh' "`line'" _n
	}
	file close `fh'
}
