* set the environment variable DIAG first (see README.md)
global DIAG : environment DIAG
clear all
sysdir set PLUS "$DIAG/plus"
sysdir set PERSONAL "$DIAG/personal"
adopath ++ "$DIAG/nwcommands"
adopath ++ "$DIAG/nwcommands/lib"
adopath ++ "$DIAG/nwcommands/lib/plugins/macos"
adopath ++ "$DIAG/nwsaom"
adopath ++ "$DIAG/nwsaom/lib"
adopath ++ "$DIAG/nwsaom/lib/plugins/macos"
which nwsaom
forvalues w = 1/3 {
	import delimited using "$DIAG/w`w'.csv", clear
	mkmat _all, matrix(W`w')
	clear
	nwset, mat(W`w') name(w`w') nooutput
}
foreach sp in "ownx(outmoreego:2)" {
	forvalues s = 1/30 {
		capture quietly nwsaom, waves(w1 w2 w3) outdegree reciprocity `sp' seed(`s') cores(1)
		local rc = _rc
		if `rc' == 0 di "RES `sp' seed `s' rc 0 b " %9.5f _b[`=cond("`sp'"=="avdeg(2)","avdeg","nat_outmoreego")'] " se " %9.5f _se[`=cond("`sp'"=="avdeg(2)","avdeg","nat_outmoreego")'] " all " %9.5f _se[outdegree] %9.5f _se[reciprocity]
		else di "RES `sp' seed `s' rc `rc'"
	}
}
