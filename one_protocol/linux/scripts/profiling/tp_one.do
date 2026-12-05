version 17
set more off
local n : env N
local theta : env THETA
local terms : env TERMS
local I : env INT
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
quietly nwergm simulate `n', `terms' theta(`theta') nsim(20) mcmcburnin(200000) mcmcinterval(`I') seed(1) generate(tpnet)
di "TPDONE `I'"
