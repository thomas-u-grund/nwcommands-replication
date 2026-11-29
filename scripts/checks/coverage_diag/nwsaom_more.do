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
foreach p in 1 2 5 10 {
	forvalues s=1/3 {
		capture quietly nwsaom, waves(w1 w2 w3) outdegree reciprocity ownx(primcompress:`p') seed(`s') cores(1)
		if _rc di "RES S primcompress parm `p' seed `s' rc " _rc
		else di "RES S primcompress parm `p' seed `s' b " %8.3f _b[nat_primcompress] " se " %8.3f _se[nat_primcompress] " tconvmax " %6.3f e(tconv_max)
	}
}
forvalues s=1/10 {
	capture quietly nwsaom, waves(w1 w2 w3) outdegree reciprocity isolatepop seed(`s') cores(1)
	if _rc di "RES S isolatepop seed `s' rc " _rc
	else di "RES S isolatepop seed `s' b " %8.2f _b[isolatepop] " se " %8.2f _se[isolatepop] " tconvmax " %6.3f e(tconv_max)
}
