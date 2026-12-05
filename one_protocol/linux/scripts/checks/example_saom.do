version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
nwwebuse glasgow, nwclear
nwsaom, waves(glasgow1 glasgow2 glasgow3) ///
    outdegree reciprocity gwesp(.69) seed(2026)
display "overall maximum convergence ratio e(tconv_max) = " %9.5f e(tconv_max)
matrix list e(tconv), format(%9.5f)
matrix list e(rate_tratios), format(%9.5f)
ereturn list
nwsaom, waves(glasgow1 glasgow2 glasgow3) outdegree reciprocity gwesp(.69) seed(2026) detail
