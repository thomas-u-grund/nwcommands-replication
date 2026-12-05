* validity check of nwergm >= 1.16.1: net mode with a repeated generate() name must give symmetric draws equal, draw by draw, to output(stats)
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
foreach term in "edges gwesp(.5)|-3 0.5" "edges triangle|-3 0.1" "edges gwdegree(.5)|-3 0.3" "edges kstar(2)|-3 0.01" {
	gettoken tm th : term, parse("|")
	local th = subinstr("`th'", "|", "", 1)
	capture frame drop fr
	quietly nwergm simulate 100, `tm' theta(`th') nsim(20) mcmcburnin(20000) mcmcinterval(2000) seed(1) output(stats) generate(fr) replace
	capture nwdrop tpnet*
	forvalues k = 1/3 {
		quietly nwergm simulate 100, `tm' theta(`th') nsim(20) mcmcburnin(20000) mcmcinterval(2000) seed(1) generate(tpnet) replace
		local nasym 0
		local nbad 0
		forvalues j = 1/20 {
			quietly nwtomata tpnet_`j', mat(MM)
			mata: st_local("e", strofreal(sum(MM)/2))
			mata: st_local("sy", strofreal(max(abs(MM - MM'))))
			frame fr: local es = edges[`j']
			if `sy' > 0 local ++nasym
			if abs(`e' - `es') > 1e-9 local ++nbad
		}
		di "VALID4 [`tm'] call `k' asymmetric_draws `nasym' draws_unequal_to_stats `nbad'"
	}
}
