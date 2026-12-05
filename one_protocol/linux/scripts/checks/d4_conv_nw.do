* D4 (R1i, e20000_n100): nwdynam output and stored convergence information
version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
nwclear
qui import delimited "`bdir'/data/dynam/e20000_n100_events.csv", clear varnames(1)
qui nwset sender receiver, eventtime(eventtime) name(evnet)
qui import delimited "`bdir'/data/dynam/e20000_n100_actors.csv", clear varnames(1)
tempfile av
qui save `av'
qui nwload evnet, xvars
qui merge 1:1 _n using `av', nogenerate
nwdynam evnet, submodel(rate) intercept indeg outdeg
di "ll = " %18.10f e(ll)
ereturn list
