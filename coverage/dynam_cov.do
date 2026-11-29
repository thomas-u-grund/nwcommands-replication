version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/hdr.do"
capture program drop _dyn_load
program define _dyn_load
	args id bdir
	nwclear
	qui import delimited "`bdir'/data/dynam/`id'_events.csv", clear varnames(1)
	qui nwset sender receiver, eventtime(eventtime) name(evnet)
	qui import delimited "`bdir'/data/dynam/`id'_actors.csv", clear varnames(1)
	tempfile av
	qui save `av'
	qui nwload evnet, xvars
	qui merge 1:1 _n using `av', nogenerate
end
_dyn_load e1000_n30 "`bdir'"
describe, short
local list "inertia|recip|indeg|outdeg|trans|cycle|commonsender|commonreceiver|four|nodetrans|same(group)|diff(x)|sim(x)|alter(x)|tertius(x)|inertiawindow(100)|recipwindow(100)|weightedinertia|submodel(rate) indeg|submodel(rate) outdeg|submodel(rate) ego(x)|submodel(rate) intercept|submodel(choice_coordination) inertia"
local i 0
while `"`list'"' != "" {
	gettoken eff list : list, parse("|")
	gettoken bar list : list, parse("|")
	local ++i
	capture quietly nwdynam evnet, `eff'
	di "DYN `i' [`eff'] rc " _rc
}
