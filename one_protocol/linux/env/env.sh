# Environment of the one-protocol rerun (Linux). Releases in scr/trees (see one_protocol/PROTOCOL.md); scr/nw7, nw7b, nw8b, nw9, nw10 are links to scr/trees (folder names the plans expect).
export BENCH=${BENCH:-$HOME/nwtest/one}
export SCR=${SCR:-$BENCH/scr}
export NW3=$SCR/nw7
export STATA=${STATA:-/usr/local/bin/stata-mp}
export R_LIBS_USER=$HOME/nwtest/Rlib_siena1614:$HOME/nwtest/Rlib:$HOME/R/x86_64-pc-linux-gnu-library/4.6
export PYTHONDONTWRITEBYTECODE=1
export BENCH_PROCS=1 MAXREPS=5
