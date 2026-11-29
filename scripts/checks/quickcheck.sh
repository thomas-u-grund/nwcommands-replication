#!/bin/bash
# Quick live check of the replication setup (NOT the benchmark): one small model per family, fitted by both programs once.
# Required environment variables:
#   PKGS    folder that contains checkouts of the six packages at the release tags used in the paper, one folder per package:
#           nwcommands (v3.39.0), nwergm (v1.16.1), nwsaom (v1.9.2), nwdynam (v1.11.2), nwlsm (v1.0.6), nwsbm (v1.1.0)
#           (git clone --branch v<version> https://github.com/thomas-u-grund/<package>.git "$PKGS/<package>")
#   STATA   the Stata executable (Stata MP 17 or later), if not named stata-mp on the PATH
# Optional: BENCH (this repository, default: two levels above this script), RSCRIPT (default Rscript), RLIB_EXTRA (an R library folder that is put first on
#   R_LIBS_USER, e.g. the one that holds latentnet), QC_CPU (core for taskset), PLUS_DIR (empty scratch folder for Stata's PLUS, default inside the work dir).
# Exits 0 on PASS, 1 on FAIL.  Needs R with ergm, RSiena, goldfish, latentnet, sbm.
set -u
BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; export BENCH
: "${PKGS:?set PKGS to the folder with the package checkouts (see the header of this script)}"
STATA=${STATA:-$(command -v stata-mp || true)}; : "${STATA:?set STATA to the Stata executable}"
RS=${RSCRIPT:-Rscript}; S=$BENCH/scripts/benchmark; C=$BENCH/scripts/checks
[ -n "${RLIB_EXTRA:-}" ] && export R_LIBS_USER="$RLIB_EXTRA${R_LIBS_USER:+:$R_LIBS_USER}"
PIN=""; [ -n "${QC_CPU:-}" ] && PIN="taskset -c $QC_CPU"
W=$(mktemp -d "${TMPDIR:-/tmp}/quickcheck.XXXXXX"); mkdir -p "$W/plus" "$W/out"; cd "$W"
PLUS=${PLUS_DIR:-$W/plus}
NWC=$PKGS/nwcommands
ado() { echo "$NWC:$NWC/lib:$NWC/lib/plugins/unix:$PKGS/$1:$PKGS/$1/lib:$PKGS/$1/lib/plugins/unix"; }
fail() { echo "  ($1 failed)"; }
echo "================================================================================"
echo " nwcommands replication archive: QUICK SETUP CHECK (not the benchmark)."
echo " One small fit per family in both programs, one repeat, default settings; times"
echo " are those of a single fit call and are NOT the benchmark. Working dir: $W"
for p in nwcommands nwergm nwsaom nwdynam nwlsm nwsbm; do
  v=$(git -C "$PKGS/$p" describe --tags 2>/dev/null || grep -m1 "^d Version" "$PKGS/$p/$p.pkg" 2>/dev/null || echo "?"); echo "   $p: $v"
done
echo "================================================================================"
T0=$(date +%s)
st() { # name package do-file, rest = environment assignments
  local name=$1 pkg=$2 dofile=$3; shift 3
  env BENCH_PLUS="$PLUS" NWC="$NWC" BENCH_ADOPATH="$(ado $pkg)" BENCH_PROCS=1 OUT="$W/out/$name.stata" "$@" $PIN "$STATA" -b do "$S/$dofile" >/dev/null 2>&1 || fail "Stata fit $name"
}
# 1 ERGM on Lazega (ergm / nwergm)
$PIN $RS --vanilla "$S/ergm_one.R" Lazega 1 "$W/out/ergm.r" >/dev/null 2>&1 || fail "R fit ergm"
st ergm nwergm ergm_nw.do MODEL=Lazega SEED=1 EXTRA=""
# 2 SAOM on Glasgow waves 1-2 (model N1: outdegree, reciprocity)  (RSiena / nwsaom)
$PIN $RS --vanilla "$S/saom_one.R" N1 1 "$W/out/saom.r" 1 >/dev/null 2>&1 || fail "R fit saom"
st saom nwsaom saom_one.do MODEL=N1 SEED=1 CORES=1
# 3 DyNAM, 200 events among 20 actors, repetition + reciprocity + in-degree  (goldfish default_c / nwdynam)
$PIN $RS --vanilla "$S/dynam_gf.R" e200_n20 C1 default_c "$W/out/dynam.r" >/dev/null 2>&1 || fail "R fit dynam"
st dynam nwdynam dynam_nw.do SIZE=e200_n20 SET=C1
# 4 latent space model, 50 actors, 2 dimensions  (latentnet / nwlsm)
$PIN $RS --vanilla "$S/lsm_one.R" lsm_n50 1 "$W/out/lsm.r" >/dev/null 2>&1 || fail "R fit lsm"
st lsm nwlsm lsm_nw.do NET=lsm_n50 SEED=1 THREADS=1
# 5 SBM, 50 actors, 3 planted blocks  (sbm / nwsbm)
$PIN $RS --vanilla "$S/sbm_one.R" sbm_n50 1 "$W/out/sbm.r" sbm >/dev/null 2>&1 || fail "R fit sbm"
st sbm nwsbm sbm_nw.do NET=sbm_n50 SEED=1
python3 -I "$C/quickcheck_report.py" "$W/out"; rc=$?
echo "wall-clock of the check: $(( $(date +%s) - T0 )) s (setup check, not a benchmark)"
exit $rc
