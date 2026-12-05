#!/bin/bash
# Short timing check: one cell of the benchmark (model E7, the Lazega advice network, ergm against nwergm), measured as in the benchmark:
# each fit in its own process, an untimed warm-up fit first, the timer around the estimation call only, five fits per program, medians.
# It uses the benchmark's own runner scripts. Wall-clock times depend on the computer; the archived medians are those of the benchmark machine.
# Environment variables as for quickcheck.sh: PKGS (checkouts of nwcommands v3.43.2 and nwergm v1.17.1), STATA, optional RSCRIPT, RLIB_EXTRA, QC_CPU.
set -u
BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; export BENCH
: "${PKGS:?set PKGS to the folder with the package checkouts (see quickcheck.sh)}"
STATA=${STATA:-$(command -v stata-mp || true)}; : "${STATA:?set STATA to the Stata executable}"
RS=${RSCRIPT:-Rscript}; S=$BENCH/scripts/benchmark
[ -n "${RLIB_EXTRA:-}" ] && export R_LIBS="$RLIB_EXTRA${R_LIBS:+:$R_LIBS}"
PIN=""; [ -n "${QC_CPU:-}" ] && PIN="taskset -c $QC_CPU"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
W=$(mktemp -d "${TMPDIR:-/tmp}/timingcheck.XXXXXX"); mkdir -p "$W/plus" "$W/out"; cd "$W"
NWC=$PKGS/nwcommands; OSP=unix; [ "$(uname)" = Darwin ] && OSP=macos
ADO="$NWC:$NWC/lib:$NWC/lib/plugins/$OSP:$PKGS/nwergm:$PKGS/nwergm/lib:$PKGS/nwergm/lib/plugins/$OSP"
printf 'do "%s"\n' "$S/ergm_nw.do" > "$W/tc.do"
T0=$(date +%s)
echo "Short timing check: ERGM E7 (Lazega), five fits per program, one thread. Working dir: $W"
for seed in 1 2 3 4 5; do
  $PIN $RS --vanilla "$S/ergm_one.R" Lazega $seed "$W/out/ergm_$seed" >"$W/r_$seed.log" 2>&1 || echo "  (ergm fit $seed failed, see $W/r_$seed.log)"
  env BENCH_PLUS="$W/plus" NWC="$NWC" BENCH_ADOPATH="$ADO" BENCH_PROCS=1 MODEL=Lazega SEED=$seed EXTRA="" OUT="$W/out/nwergm_$seed" $PIN "$STATA" -b do tc.do >/dev/null 2>&1 || echo "  (nwergm fit $seed failed)"
  cp tc.log "tc_$seed.log" 2>/dev/null
done
python3 -I "$BENCH/scripts/checks/timingcheck_report.py" "$W/out" "$BENCH/timings/paper/ergm.csv"; rc=$?
echo "wall-clock of the check: $(( $(date +%s) - T0 )) s"
exit $rc
