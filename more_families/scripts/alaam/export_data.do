* Export Lazega (lazega_fr) and Glasgow (glasgow1) with outcome and covariate as plain CSV (edges.csv with from,to; nodes.csv)
capture program drop nwinstall
local plus "/home/USER/nwtest/more/scr/plus_empty_alaam"
sysdir set PLUS "`plus'"
sysdir set PERSONAL "`plus'/pers"
local T "/home/USER/nwtest/more/trees"
foreach p in "`T'/nwcommands" "`T'/nwcommands/lib" "`T'/nwcommands/lib/plugins/unix" "`T'/nwalaam" "`T'/nwalaam/lib" "`T'/nwalaam/lib/plugins/unix" {
	adopath ++ "`p'"
}
global nwwebpath "`T'/nwcommands/data"
set more off
capture program drop _exp
program define _exp
	args net out
	nwtomata `net', mat(__G)
	mata: n = rows(__G); fh = fopen("`out'/edges.csv", "w"); fput(fh, "from,to"); for (i=1;i<=n;i++) for (j=1;j<=n;j++) if (__G[i,j]!=0 & __G[i,j]!=. & i!=j) fput(fh, strofreal(i)+","+strofreal(j)); fclose(fh); st_local("nn", strofreal(n))
	di "nodes: `nn'"
end
nwclear
nwwebuse lazega, nwclear
generate byte corporate = (practicenum == 2)
quietly summarize age
generate double age_c = age - r(mean)
_exp lazega_fr "/home/USER/nwtest/more/data_alaam/lazega"
preserve
keep corporate age_c
gen id = _n
order id
export delimited using "/home/USER/nwtest/more/data_alaam/lazega/nodes.csv", replace
restore
nwclear
nwwebuse glasgow, nwclear
generate byte smoker1 = (smoke1 > 1)
quietly summarize alcohol1
generate double alc_c = alcohol1 - r(mean)
_exp glasgow1 "/home/USER/nwtest/more/data_alaam/glasgow"
keep smoker1 alc_c
gen id = _n
order id
export delimited using "/home/USER/nwtest/more/data_alaam/glasgow/nodes.csv", replace
