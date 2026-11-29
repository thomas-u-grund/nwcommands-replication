# Environment of the v3.39.0 rerun (Part 2). Package checkouts at the tags: scr/treeA = nwcommands v3.39.0, nwergm v1.16.1, nwsaom v1.9.2, nwdynam v1.11.2;
# scr/treeB = nwlsm v1.0.6, nwsbm v1.1.0; nw7, nw9, nw10 -> treeA, nw7b -> treeB, nw8b/nwsbm -> treeB/nwsbm (the folder names the plans expect).
export BENCH=${BENCH:-$HOME/nwlinux_edge/RR2/repo}
export SCR=${SCR:-$HOME/nwlinux_edge/RR2/scr}
export NW3=$SCR/nw7
export STATA=${STATA:-/usr/local/bin/stata-mp}
export R_LIBS_USER=$HOME/nwtest/Rlib_siena1614:$HOME/nwtest/Rlib:$HOME/R/x86_64-pc-linux-gnu-library/4.6
export PYTHONDONTWRITEBYTECODE=1
