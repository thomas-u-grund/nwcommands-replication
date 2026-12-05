* nwlsm: four chains (seeds 1-4) per network, benchmark settings; posterior mean tie probabilities and distances per chain, and the
* posterior draws, for lsm_post.py.  usage: stata-mp -b do lsm_post_nw.do <repository folder> <output folder>   (needs nwcommands, nwlsm)
args bench out
capture mkdir "`out'"
set more off
do "`bench'/scripts/benchmark/loadcsvnet.do"
foreach n in 50 100 200 {
	forvalues s = 1/4 {
		loadnet "`bench'/data/lsm/lsm_n`n'.csv" 0
		nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(`s') threads(1) savedraws("`out'/nw_draws_n`n'_c`s'")
		foreach w in P D {
			mata: M = st_matrix("e(`w')")
			mata: fh = fopen("`out'/nw_`w'_n`n'_c`s'.csv", "w")
			mata: for (r=1; r<=rows(M); r++) fput(fh, invtokens(strofreal(M[r,.], "%18.10g"), ","))
			mata: fclose(fh)
		}
		preserve
		use "`out'/nw_draws_n`n'_c`s'.dta", clear
		export delimited "`out'/nw_draws_n`n'_c`s'.csv", replace
		restore
	}
}
