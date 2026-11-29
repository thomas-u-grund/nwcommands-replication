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
foreach spec in isolatepop primcompress {
	if "`spec'" == "isolatepop" {
		local grid 0 -2 -4 -6 -9 -13 -18 -25 -40
		local opt isolatepop
		local fx isolatepop
	}
	else {
		local grid 2 0 -2 -5 -10 -20 -35 -45
		local opt ownx(primcompress)
		local fx primcompress
	}
	foreach b of local grid {
		capture quietly nwsaom, waves(w1 w2 w3) outdegree reciprocity `opt' theta0(-2 2.8 `b') fix(`fx') k3(3000) seed(1) cores(1)
		if _rc {
			di "RES S `spec' b `b' rc " _rc
			continue
		}
		matrix T = e(tconv)
		matrix B = e(b)
		di "RES S `spec' b `b' tfixed " %7.3f T[1,3] " others " %6.2f T[1,1] " " %6.2f T[1,2] " theta " %7.3f B[1,1] " " %7.3f B[1,2]
	}
}
