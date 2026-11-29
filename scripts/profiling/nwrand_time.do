version 17
nwclear
set more off
timer clear 1
timer on 1
forvalues i = 1/1000 {
	quietly nwrandom 50, prob(.1) name(rn`i')
}
timer off 1
quietly timer list 1
di "NWRANDOM 1000 networks of 50 nodes: " %8.2f r(t1) " s"
timer clear 2
timer on 2
forvalues i = 1/100 {
	quietly nwdrop rn`i'
}
timer off 2
quietly timer list 2
di "NWDROP 100 of 1000 stored: " %8.2f r(t2) " s"
