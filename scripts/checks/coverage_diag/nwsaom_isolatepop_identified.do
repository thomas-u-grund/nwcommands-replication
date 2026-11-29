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
forvalues k=1/3 {
	capture nwdrop _all
	clear all
	forvalues w = 1/3 {
		import delimited using "$DIAG/iso`k'_w`w'.csv", clear
		mkmat _all, matrix(W`w')
		clear
		nwset, mat(W`w') name(w`w') nooutput
	}
	forvalues s=1/3 {
		capture quietly nwsaom, waves(w1 w2 w3) outdegree reciprocity isolatepop seed(`s') cores(1)
		if _rc di "RES S data `k' seed `s' rc " _rc
		else di "RES S data `k' seed `s' b " %9.4f _b[outdegree] %9.4f _b[reciprocity] %9.4f _b[isolatepop] " se " %9.4f _se[outdegree] %9.4f _se[reciprocity] %9.4f _se[isolatepop] " tconvmax " %6.3f e(tconv_max)
	}
}
