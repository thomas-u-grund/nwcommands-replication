* Block tie probabilities of nwsbm on the four benchmark networks (seed 1), to compare with sbm_pi_R.R (same networks, sbm, seed 1).
* usage: stata -b do sbm_pi_nw.do <repository folder> <output folder>   (needs nwcommands, nwsbm)
args bench out
capture mkdir "`out'"
set more off
do "`bench'/scripts/benchmark/loadcsvnet.do"
foreach n in 50 100 200 300 {
	loadnet "`bench'/data/lsm/sbm_n`n'.csv" 0
	nwsbm bnet, maxblocks(5) seed(1) nodisplay
	mata: P = st_matrix("e(pi)")
	mata: fh = fopen("`out'/nw_pi_`n'.csv", "w")
	mata: for (r=1; r<=rows(P); r++) fput(fh, invtokens(strofreal(P[r,.], "%18.12g"), ","))
	mata: fclose(fh)
}
