* Builds data/sbmgrid.nwdta (all 192 networks of the block model grid, nwcommands format, names g001-g192 as in
* data/sbmgrid_index.csv) from the adjacency-matrix CSVs written by scripts/benchmark/gen_sbm_grid.R (run that first: Rscript scripts/benchmark/gen_sbm_grid.R).
* usage: BENCH=<this folder> ... stata -e do scripts/benchmark/sbm_grid_to_nwdta.do   (environment as in scripts/benchmark/hdr.do)
version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
import delimited using "`bdir'/data/sbmgrid_index.csv", clear varnames(1) stringcols(1 6)
local N = _N
forvalues i = 1/`N' {
	local f = file[`i']
	local nm = net[`i']
	preserve
	clear
	mata: loadcsv("`bdir'/data/sbmgrid/`f'", 0)
	nwset ego alter value, edgelist undirected name(`nm')
	restore, not
	import delimited using "`bdir'/data/sbmgrid_index.csv", clear varnames(1) stringcols(1 6)
}
nwsave "`bdir'/data/sbmgrid.nwdta", replace
