version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
set seed 2026
nwwebuse lazega, nwclear
nwergm lazega_adv, edges mutual nodematch(office practice) ///
    nodeofactor(status) nodeifactor(status) gwesp(.5) seed(2026)
* xsize() and ysize() only set the shape of the graph, so that its labels stay legible in print
estat gof, gof(odegree idegree esp distance) plot seed(2026) xsize(9) ysize(6)
* the goodness-of-fit figure of the paper (copied to paper/figures/fig_gof_nwergm.pdf)
graph export "`bdir'/results/example_gof_lazega_plot.pdf", replace
nwergm simulate, nsim(100) seed(2026) output(stats)
matrix S = r(stats)
preserve
clear
set obs 100
svmat S, names(s)
generate density = s1/(71*70)
rename s1 edges
rename s2 mutual
summarize edges density mutual
restore
display "observed: edges = 892, density = " %6.4f 892/(71*70) ", mutual (reciprocated pairs) = 192"
