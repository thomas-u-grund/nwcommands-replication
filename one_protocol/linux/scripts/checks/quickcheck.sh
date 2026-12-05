#!/bin/bash
# Quick live check of the replication setup (NOT the benchmark): one small model per family, fitted by both programs once.
# Usage: scripts/checks/quickcheck.sh            (env: BENCH = archive folder, default = two levels above this script; SCR = folder with the package checkouts;
#        STATA = Stata executable; QC_CPU = core for taskset, optional)
# Needs the pinned packages (see ENVIRONMENT.md; env/env7.sh = final tags) and Stata MP.  Exits 0 on PASS, 1 on FAIL.
set -u
ARCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}
USCR=${SCR:-}; USTATA=${STATA:-}
[ -f "$ARCH/env/env7.sh" ] && source "$ARCH/env/env7.sh"
# env7.sh describes the benchmark machine: data and scripts must come from this archive, and SCR / STATA given by the caller win
export BENCH="$ARCH"; export SCR=${USCR:-${SCR:-$BENCH/scr}}; NW3=$SCR/nw7; STATA=${USTATA:-${STATA:-/usr/local/bin/stata-mp}}
RS=${RSCRIPT:-Rscript}; S=$BENCH/scripts/benchmark; C=$BENCH/scripts/checks
PIN=""; [ -n "${QC_CPU:-}" ] && PIN="taskset -c $QC_CPU"
W=$(mktemp -d "${TMPDIR:-/tmp}/quickcheck.XXXXXX"); mkdir -p "$W/plus" "$W/out"; cd "$W"
NWC=$NW3/nwcommands
ado() { echo "$NWC:$NWC/lib:$NWC/lib/plugins/unix:$1:$1/lib:$1/lib/plugins/unix"; }
statafit() { # name pkgtree out  (env passed by caller)
  env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$(ado "$2")" BENCH_PROCS=1 OUT="$W/out/$1.stata" "${@:3}" $PIN $STATA -b do "$S/$4" >/dev/null 2>&1 || echo "  (Stata fit $1 failed, see $W/$4.log)"; }
echo "================================================================================"
echo " nwcommands replication archive: QUICK SETUP CHECK (not the benchmark)."
echo " One small fit per family in both programs, one repeat, default settings; times"
echo " are those of a single fit call and are NOT the benchmark. Working dir: $W"
echo "================================================================================"
T0=$(date +%s)
# 1 ERGM on Lazega (ergm / nwergm)
$PIN $RS --vanilla "$S/ergm_one.R" Lazega 1 "$W/out/ergm.r" >/dev/null 2>&1 || echo "  (R fit ergm failed)"
env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$(ado $NW3/nwergm)" BENCH_PROCS=1 MODEL=Lazega SEED=1 OUT="$W/out/ergm.stata" EXTRA="" $PIN $STATA -b do "$S/ergm_nw.do" >/dev/null 2>&1 || echo "  (Stata fit ergm failed)"
# 2 SAOM on Glasgow waves 1-2 (model N1: outdegree, reciprocity)  (RSiena / nwsaom)
$PIN $RS --vanilla "$S/saom_one.R" N1 1 "$W/out/saom.r" 1 >/dev/null 2>&1 || echo "  (R fit saom failed)"
env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$(ado $NW3/nwsaom)" MODEL=N1 SEED=1 OUT="$W/out/saom.stata" CORES=1 BENCH_PROCS=1 $PIN $STATA -b do "$S/saom_one.do" >/dev/null 2>&1 || echo "  (Stata fit saom failed)"
# 3 DyNAM, 200 events among 20 actors, repetition + reciprocity + in-degree  (goldfish default_c / nwdynam)
$PIN $RS --vanilla "$S/dynam_gf.R" e200_n20 C1 default_c "$W/out/dynam.r" >/dev/null 2>&1 || echo "  (R fit dynam failed)"
env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$(ado $NW3/nwdynam)" SIZE=e200_n20 SET=C1 OUT="$W/out/dynam.stata" BENCH_PROCS=1 $PIN $STATA -b do "$S/dynam_nw.do" >/dev/null 2>&1 || echo "  (Stata fit dynam failed)"
# 4 latent space model, 50 actors, 2 dimensions  (latentnet / nwlsm)
RL=${RLIB_LSM:-$HOME/nwtest/Rlib_lsm}; [ -d "$RL" ] && export R_LIBS_USER="$RL:$R_LIBS_USER"
$PIN $RS --vanilla "$S/lsm_one.R" lsm_n50 1 "$W/out/lsm.r" >/dev/null 2>&1 || echo "  (R fit lsm failed)"
env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$(ado $SCR/nw7b/nwlsm)" NET=lsm_n50 SEED=1 THREADS=1 OUT="$W/out/lsm.stata" BENCH_PROCS=1 $PIN $STATA -b do "$S/lsm_nw.do" >/dev/null 2>&1 || echo "  (Stata fit lsm failed)"
# 5 SBM, 50 actors, 3 planted blocks  (sbm / nwsbm)
$PIN $RS --vanilla "$S/sbm_one.R" sbm_n50 1 "$W/out/sbm.r" sbm >/dev/null 2>&1 || echo "  (R fit sbm failed)"
env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$(ado $SCR/nw8b/nwsbm)" NET=sbm_n50 SEED=1 OUT="$W/out/sbm.stata" BENCH_PROCS=1 $PIN $STATA -b do "$S/sbm_nw.do" >/dev/null 2>&1 || echo "  (Stata fit sbm failed)"
python3 -I "$C/quickcheck_report.py" "$W/out"; rc=$?
echo "wall-clock of the check: $(( $(date +%s) - T0 )) s (setup check, not a benchmark)"
exit $rc
