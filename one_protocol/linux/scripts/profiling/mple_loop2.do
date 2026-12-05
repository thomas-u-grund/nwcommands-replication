* One timed nwergm fit in its own Stata process (ergm benchmark).  Environment: MODEL, SEED, OUT, BENCH, BENCH_PLUS, BENCH_ADOPATH, NWC,
* EXTRA (optional extra nwergm options, e.g. the MCMC settings of ergm).  Untimed warm-up fit (seed 99) first; the timer covers the nwergm command only.
version 17
set more off
local T = char(9)
local bdir : env BENCH
local id : env MODEL
local r : env SEED
local out : env OUT
local extra : env EXTRA
do "`bdir'/scripts/benchmark/hdr.do"
local D "`bdir'/data/ergm"
capture program drop loadnet
program loadnet
    args file directed
    nwclear
    clear
    mata: loadcsv("`file'", `directed')
    nwset ego alter value, edgelist `=cond(`directed'==1,"directed","undirected")' name(bnet)
end
mata:
void loadcsv(string scalar f, real scalar directed)
{
    real matrix M
    string scalar ln
    real scalar fh, i, n, k, j
    real colvector eg, al, va
    fh = fopen(f, "r")
    M = J(0,0,.)
    i = 0
    while ((ln = fget(fh)) != J(0,0,"")) {
        i++
        if (i==1) {
            n = cols(tokens(subinstr(ln, ",", " ", .)))
            M = J(n,n,0)
        }
        M[i,.] = strtoreal(tokens(subinstr(ln, ",", " ", .)))
    }
    fclose(fh)
    n = rows(M)
    if (directed) k = n*(n-1); else k = n*(n-1)/2
    eg = J(k,1,.); al = J(k,1,.); va = J(k,1,.)
    k = 0
    for (i=1; i<=n; i++) for (j=1; j<=n; j++) {
        if (i==j) continue
        if (!directed & j<i) continue
        k++
        eg[k] = i; al[k] = j; va[k] = (M[i,j]!=0)
    }
    st_addobs(k)
    st_addvar("double", ("ego","alter","value"))
    st_store(., ("ego","alter","value"), (eg,al,va))
}
end
capture program drop addattr
program addattr
    args f
    preserve
    quietly import delimited using "`f'", clear varnames(nonames)
    mata: G = st_data(., "v1")
    restore
    quietly generate double grp = .
    mata: st_store((1::rows(G)), "grp", G)
end

local net "bnet"
loadnet "`D'/net1000.csv" 1
addattr "`D'/attr1000.csv"
local cmd "edges mutual nodematch(grp)"
local tag : env TAG
* warm-up fit (untimed) on a small model so the code is loaded
quietly nwergm `net', `cmd' method(mple) seed(1)
forvalues r = 1/8 {
	timer clear 8
	timer on 8
	quietly nwergm `net', `cmd' method(mple) seed(`r')
	timer off 8
	quietly timer list 8
	di "MPLEFIT `tag' fit `r' secs " %9.4f r(t8)
	tempname b V
	matrix `b' = e(b)
	matrix `V' = e(V)
	local line ""
	forvalues j = 1/`=colsof(`b')' {
		local line "`line' `=strofreal(`b'[1,`j'], "%21x")'"
	}
	forvalues i = 1/`=rowsof(`V')' {
		forvalues j = 1/`=colsof(`V')' {
			local line "`line' `=strofreal(`V'[`i',`j'], "%21x")'"
		}
	}
	file open fh using "/tmp/mple_vals_`tag'.txt", write text append
	file write fh "`r'`line'" _n
	file close fh
}
