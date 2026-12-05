#!/bin/bash
# Quick live check of the replication setup (NOT the benchmark): one small model in each of six families (not ALAAMs, whose reference
# program ALAAMEE has to be fetched separately), fitted by both programs once; for relational events nwrem is compared with remverse and with relevent.
# Required environment variables:
#   PKGS    folder that contains checkouts of the seven packages at the release tags used in the paper, one folder per package:
#           nwcommands (v3.43.2), nwergm (v1.17.1), nwsaom (v1.10.2), nwdynam (v1.11.3), nwlsm (v1.0.8), nwsbm (v1.1.2), nwrem (v1.7.3)
#           (git clone --branch v<version> https://github.com/thomas-u-grund/<package>.git "$PKGS/<package>")
#   STATA   the Stata executable (Stata MP 17 or later), if not named stata-mp on the PATH
# Optional: BENCH (this repository, default: two levels above this script), RSCRIPT (default Rscript), RLIB_EXTRA (an additional R library folder (set in R_LIBS,
#   searched before the user library), e.g. the one that holds remverse), QC_CPU (core for taskset), PLUS_DIR (empty scratch folder for Stata's PLUS, default inside the work dir).
# Exits 0 on PASS, 1 on FAIL.  Needs R with ergm, RSiena, goldfish, latentnet, sbm, relevent, remify, remstats, remstimate.
set -u
BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; export BENCH
: "${PKGS:?set PKGS to the folder with the package checkouts (see the header of this script)}"
STATA=${STATA:-$(command -v stata-mp || true)}; : "${STATA:?set STATA to the Stata executable}"
RS=${RSCRIPT:-Rscript}; S=$BENCH/scripts/benchmark; C=$BENCH/scripts/checks
[ -n "${RLIB_EXTRA:-}" ] && export R_LIBS="$RLIB_EXTRA${R_LIBS:+:$R_LIBS}"
PIN=""; [ -n "${QC_CPU:-}" ] && PIN="taskset -c $QC_CPU"
W=$(mktemp -d "${TMPDIR:-/tmp}/quickcheck.XXXXXX"); mkdir -p "$W/plus" "$W/out"; cd "$W"
PLUS=${PLUS_DIR:-$W/plus}
NWC=$PKGS/nwcommands
OSP=unix; [ "$(uname)" = Darwin ] && OSP=macos
ado() { echo "$NWC:$NWC/lib:$NWC/lib/plugins/$OSP:$PKGS/$1:$PKGS/$1/lib:$PKGS/$1/lib/plugins/$OSP"; }
fail() { echo "  ($1 failed)"; }
echo "================================================================================"
echo " nwcommands replication archive: QUICK SETUP CHECK (not the benchmark)."
echo " One small fit in six families in both programs, one repeat, default settings; times"
echo " are those of a single fit call and are NOT the benchmark. Working dir: $W"
for p in nwcommands nwergm nwsaom nwdynam nwlsm nwsbm nwrem; do
  v=$(git -C "$PKGS/$p" describe --tags 2>/dev/null || grep -m1 "^d Version" "$PKGS/$p/$p.pkg" 2>/dev/null || echo "?"); echo "   $p: $v"
done
echo "================================================================================"
T0=$(date +%s)
st() { # name package do-file, rest = environment assignments
  local name=$1 pkg=$2 dofile=$3; shift 3
  printf 'do "%s"\n' "$S/$dofile" > "$W/qc_$name.do"   # a wrapper, so that folder names with spaces work
  env BENCH_PLUS="$PLUS" NWC="$NWC" BENCH_ADOPATH="$(ado $pkg)" BENCH_PROCS=1 OUT="$W/out/$name.stata" "$@" $PIN "$STATA" -b do "qc_$name.do" >/dev/null 2>&1 || fail "Stata fit $name"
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
# 6 relational event model, 200 events among 20 actors, two degree effects  (relevent / nwrem); data and scripts in more_families
$PIN env BENCH="$BENCH/more_families" $RS --vanilla "$BENCH/more_families/scripts/rem_one.R" e200 S1_nodsnd_nidrec TRUE "$W/out/rem.r" >/dev/null 2>&1 || fail "R fit rem"
printf 'do "%s"\n' "$BENCH/more_families/scripts/rem_nw.do" > "$W/qc_rem.do"
env BENCH="$BENCH/more_families" BENCH_PLUS="$PLUS" NWC="$NWC" BENCH_ADOPATH="$(ado nwrem)" OUT="$W/out/rem.stata" SIZE=e200 SET=S1_nodsnd_nidrec SEED=1 $PIN "$STATA" -b do qc_rem.do >/dev/null 2>&1 || fail "Stata fit rem"
# 6b the same cell with remverse (remify, remstats, remstimate), the main comparator of the paper
$PIN env BENCH="$BENCH/more_families" $RS --vanilla "$C/quickcheck_remverse.R" e200 S1_nodsnd_nidrec "$W/out/remverse.r" >/dev/null 2>&1 || fail "R fit remverse"
cp "$W/out/rem.stata" "$W/out/remverse.stata" 2>/dev/null
python3 -I "$C/quickcheck_report.py" "$W/out"; rc=$?
echo "wall-clock of the check: $(( $(date +%s) - T0 )) s (setup check, not a benchmark)"
exit $rc
