* The 192 planted-block networks (data/sbmgrid.nwdta) as adjacency matrices for sbm_grid_R.R (diagonal ".").
* usage: stata-mp -b do sbm_export.do <repository folder> <output folder>   (needs nwcommands)
args bench out
capture mkdir "`out'"
nwuse "`bench'/data/sbmgrid.nwdta"
import delimited using "`bench'/data/sbmgrid_index.csv", clear varnames(1) stringcols(1 6)
local N = _N
forvalues i = 1/`N' {
	local f = file[`i']
	local nm = net[`i']
	nwtomata `nm', mat(__A)
	mata: fh = fopen("`out'/`f'", "w")
	mata: for (r=1; r<=rows(__A); r++) fput(fh, invtokens(strofreal(__A[r,.]), ","))
	mata: fclose(fh)
}
