version 17
set more off
local bdir : env BENCH
do "`bdir'/scripts/benchmark/hdr.do"
do "`bdir'/scripts/benchmark/loadcsvnet.do"
loadnet "`bdir'/data/lsm/lsm_n50.csv" 0
qui nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(100) threads(1)
loadnet "`bdir'/data/lsm/lsm_n100.csv" 0
profiler on
quietly nwlsm bnet, dim(2) nsample(1000) burnin(2000) interval(10) seed(1) threads(1)
profiler off
profiler report
