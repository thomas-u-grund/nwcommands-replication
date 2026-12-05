* The example calls of the table of commands in the paper, as printed, one after the other. Run in a Stata that has the seven model packages
* installed (releases of ENVIRONMENT.md); nwwebuse downloads the example data.
nwwebuse lazega, nwclear
nwergm lazega_adv, edges mutual
nwwebuse zachary, nwclear
nwlsm zachary_bin, dim(2)
nwwebuse zachary, nwclear
nwsbm zachary_bin, maxblocks(5)
nwwebuse zachary, nwclear
generate byte faction = (group == 2)
nwalaam faction zachary_bin, ///
    effects(density activity contagion)
nwwebuse glasgow, nwclear
nwsaom, waves(glasgow1 glasgow2 glasgow3) ///
    outdegree reciprocity gwesp(.69)
nwwebuse manufacturing, nwclear
keep if t < 5
nwset sender receiver, directed eventtime(t) name(mail)
nwdynam mail, inertia recip indeg
nwwebuse manufacturing, nwclear
keep if t < 5
nwset sender receiver, directed eventtime(t) name(mail)
nwrem mail, nodsnd nidrec
