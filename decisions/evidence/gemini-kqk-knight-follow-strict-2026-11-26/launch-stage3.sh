set -euo pipefail
base=/var/tmp/kqk-strict-20261126
scratch=target/gemini-strict-2026-11-26
evidence=decisions/evidence/gemini-kqk-knight-follow-strict-2026-11-26
freeze=$1
git cat-file -e "$freeze:$evidence/stage2-result/sha256.json"
for supplied in 03-compare.md 03-author-source.zip; do
  install -m 0440 -o root -g kqkreview "$scratch/packet-build/$supplied" "$base/review/input/$supplied"
done
for supplied in author-graph.tsv author-graph-manifest.json; do
  install -m 0440 -o root -g kqkreview "$scratch/$supplied" "$base/review/input/$supplied"
done
exec "$base/run" stage3 gemini-4-argon-high "$scratch/launch-stage3-assessment.txt" 98d622f4-095f-4067-9c3c-57a555b4fb30
