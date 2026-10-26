#!/bin/sh
# Runs the unchanged comparison harness against each mutant copy (40 starts each)
# and against an unmutated byte-identical copy (expect 0 mismatches).
set -u
H=/work/stage3/harness/compare_paired.py
O=/work/stage3/oracle-target/release/quarter-oracle
D=/work/stage3/controls
python3 $D/make_mutants.py $D/mutants
cp /work/src/krk_method.py $D/mutants/m0_identity.py
for m in m0_identity m1_candidates m2_rule_label m3_successor_memory m4_target_memory m5_gap; do
  rm -rf $D/runs/$m
  mkdir -p $D/runs
  PYTHONDONTWRITEBYTECODE=1 KRK_METHOD_PATH=$D/mutants/$m.py python3 $H --oracle $O \
     --out $D/runs/$m --limit 40 --states-mode mismatch > $D/runs/$m.stdout.log 2> $D/runs/$m.stderr.log
  echo "$m exit $?"
  python3 -c "import json,sys; s=json.load(open('$D/runs/$m/summary.json')); print('  ', s['identity']['selector_sha256'][:12], s['mismatch_records_by_kind'])"
done
