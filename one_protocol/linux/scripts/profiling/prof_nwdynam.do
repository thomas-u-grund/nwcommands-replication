* One timed nwdynam fit in its own Stata process.
* Environment: SIZE, SET (C1 C2 C3 R1 R2), OUT, BENCH, BENCH_PLUS, BENCH_ADOPATH, NWC.
* Untimed warm-up fit first (200 events); the timer covers the nwdynam command only.
version 17
set more off
local T = char(9)
local bdir : env BENCH
local size : env SIZE
local set : env SET
local out : env OUT
do "`bdir'/scripts/benchmark/hdr.do"

local opt_C1 ""
local opt_C2 "inertia recip indeg same(group)"
local opt_C3 "inertia trans"
local opt_R1 "submodel(rate)"
local opt_R2 "submodel(rate) indeg outdeg ego(x)"
local opt_R1i "submodel(rate) intercept"
local opt_R2i "submodel(rate) intercept indeg outdeg ego(x)"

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

_dyn_load e200_n20 "`bdir'"
qui nwdynam evnet, `opt_C1'
_dyn_load `size' "`bdir'"
local reps : env REPS
forvalues r = 1/`reps' {
	local seed = `r'

	nwdynam evnet, `opt_`set''
}
di "PROFRUN done"