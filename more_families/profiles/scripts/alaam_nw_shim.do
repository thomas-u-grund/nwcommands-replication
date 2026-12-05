* One timed nwalaam fit in its own Stata process.  Environment: MODEL, METHOD (sa|ee), SEED, OUT, PKGSET (tree root with nwcommands, nwalaam), RUNS, ITER.
* Untimed warm-up fit (karate, SA) first; the timer covers the nwalaam command only (the data are loaded before).
version 19
set more off
local T = char(9)
local model : env MODEL
local method : env METHOD
local seed : env SEED
local out : env OUT
local runs : env RUNS
local iter : env ITER
local tr : env TREES
local DD "/home/USER/nwtest/more/data_alaam"
capture program drop nwinstall
local plus "/home/USER/nwtest/more/scr/plus_empty_alaam"
sysdir set PLUS "`plus'"
sysdir set PERSONAL "`plus'/pers"
foreach p in "`tr'/nwcommands" "`tr'/nwcommands/lib" "`tr'/nwcommands/lib/plugins/unix" "`tr'/nwalaam" "`tr'/nwalaam/lib" "`tr'/nwalaam/lib/plugins/unix" {
	adopath ++ "`p'"
}
global nwwebpath "`tr'/nwcommands/data"
set processors 1
program probe, plugin using("/home/USER/nwtest/more/shim/probe.plugin")
nwclear
* warm-up
import delimited "`DD'/karate/edges.csv", clear
nwfromedge from to, undirected name(karate)
import delimited "`DD'/karate/nodes.csv", clear
qui nwalaam faction karate, effects(density activity contagion) seed(100)
* the data of the model
nwclear
if "`model'" == "K1" {
	import delimited "`DD'/karate/edges.csv", clear
	nwfromedge from to, undirected name(net)
	import delimited "`DD'/karate/nodes.csv", clear
	local y faction
	local eff "density activity contagion"
}
else if "`model'" == "L1" {
	nwwebuse lazega, nwclear
	generate byte corporate = (practicenum == 2)
	quietly summarize age
	generate double age_c = age - r(mean)
	local y corporate
	local eff "density contagion sender receiver ego(age_c)"
	local net lazega_fr
}
else if "`model'" == "G1" {
	nwwebuse glasgow, nwclear
	generate byte smoker1 = (smoke1 > 1)
	quietly summarize alcohol1
	generate double alc_c = alcohol1 - r(mean)
	local y smoker1
	local eff "density contagion sender receiver ego(alc_c)"
	local net glasgow1
}
else {
	local d = lower("`model'")
	import delimited "`DD'/sim`=substr("`model'", 2, .)'/edges.csv", clear
	nwfromedge from to, undirected name(net)
	import delimited "`DD'/sim`=substr("`model'", 2, .)'/nodes.csv", clear
	local y y
	local eff "density activity contagion triangle1 ego(x)"
}
if "`net'" == "" local net net
local opts "seed(`seed')"
if "`method'" == "ee" {
	local opts "method(ee) seed(`seed') threads(1)"
	if "`runs'" != "" local opts "`opts' runs(`runs')"
	if "`iter'" != "" local opts "`opts' iterations(`iter')"
}
timer clear 1
plugin call probe, "begin"
timer on 1
capture noisily quietly nwalaam `y' `net', effects(`eff') `opts'
local rc = _rc
timer off 1
plugin call probe, "end"
qui timer list 1
local secs = r(t1)
file open fh using "`out'", write text replace
file write fh "secs`T'`=string(`secs', "%12.4f")'" _n
file write fh "rc`T'`rc'" _n
if !`rc' {
	file write fh "proposals`T'`=e(proposals)'" _n
	if "`method'" == "sa" {
		file write fh "repetitions`T'`=e(repetitions)'" _n
		file write fh "saiter`T'`=e(saiter)'" _n
	}
	else {
		file write fh "runs_used`T'`=e(runs_used)'" _n
		file write fh "iterations`T'`=e(iterations)'" _n
		file write fh "acceptance`T'`=e(acceptance)'" _n
	}
}
if `rc' {
	file write fh "converged`T'0" _n
	file close fh
	exit 0
}
tempname b V tr2
matrix `b' = e(b)
matrix `V' = e(V)
local names ""
local ests ""
local ses ""
local nm0 : colnames `b'
local j 0
foreach nm of local nm0 {
	local ++j
	local names "`names'`=cond("`names'"=="","","`T'")'`nm'"
	local ests  "`ests'`=cond("`ests'"=="","","`T'")'`=string(`b'[1,`j'], "%18.10g")'"
	local ses   "`ses'`=cond("`ses'"=="","","`T'")'`=string(sqrt(`V'[`j',`j']), "%18.10g")'"
}
local trs ""
capture matrix `tr2' = e(tratio)
if !_rc {
	forvalues j = 1/`=colsof(`tr2')' {
		local trs "`trs'`=cond("`trs'"=="","","`T'")'`=string(`tr2'[1,`j'], "%12.5g")'"
	}
}
local conv = 1
if "`method'" == "sa" local conv = e(sa_converged)
file write fh "converged`T'`conv'" _n
file write fh "names`T'`names'" _n
file write fh "ests`T'`ests'" _n
file write fh "ses`T'`ses'" _n
file write fh "tratios`T'`trs'" _n
file write fh "runs_used`T'`=cond("`method'"=="ee", string(e(runs_used)), string(e(saiter)))'" _n
file write fh "version`T'nwalaam `e(version)' stata `c(stata_version)' method `e(method)'" _n
file close fh
