#!/bin/zsh
# usage: assemble_evidence.sh <key> <short name> <destination dir>
# Copies the repository's share of one frozen high-level review into <destination>/<short name>:
# the packet and its manifest, the freeze files, the launch file, the pre-run and after-run checks,
# the comparison, the coordinator's checks, and every file Grok wrote in the workspace.
# The two result tables are stored gzip-compressed; SHA256SUMS lists the uncompressed files.
# Every copied workspace file is checked against the frozen SHA256SUMS before it is accepted.
set -e
m=$1; s=$2; D=$3/$s; R=/Users/claudecode/review-high-level; F=$R/$m/grok/frozen
[ -f $F/SHA256SUMS ] || { echo "missing freeze: $F"; exit 1; }
[ -e $D ] && { echo "destination exists: $D"; exit 1; }
(cd $F && shasum -a 256 -c SHA256SUMS >/dev/null) || { echo "freeze does not verify"; exit 1; }
mkdir -p $D/workspace $D/coordinator-check
cp $R/packets/$m/packet.zip $R/packets/$m/manifest.json $D/
cp $F/FREEZE.txt $F/SHA256SUMS $F/run-launch.txt $D/
cp $R/$m/pre-run-check.txt $R/$m/after-run-check.txt $D/
cp $R/$m/grok/comparison.json $D/comparison.json
cp $R/$m/coordinator-check/* $D/coordinator-check/ 2>/dev/null || true
rm -rf $D/coordinator-check/__pycache__ $D/coordinator-check/replay_lines.py
inputs=$(awk '{print $2}' $R/$m/workspace-inputs.sha256 | sed 's|^\./||')
(cd $F/workspace && find . -type f | sed 's|^\./||' | sort) | while read -r f; do
  if print -r -- "$inputs" | grep -qxF -- "$f"; then continue; fi
  mkdir -p "$D/workspace/$(dirname $f)"
  case $f in
    per-start.tsv|reached.tsv) gzip -n -9 -c "$F/workspace/$f" > "$D/workspace/$f.gz"
      [ "$(gzip -dc "$D/workspace/$f.gz" | shasum -a 256 | cut -d' ' -f1)" = "$(grep -F "  ./workspace/$f" $F/SHA256SUMS | cut -d' ' -f1)" ] || { echo "table mismatch: $f"; exit 1; } ;;
    *) cp "$F/workspace/$f" "$D/workspace/$f"; chmod 644 "$D/workspace/$f"
      [ "$(shasum -a 256 "$D/workspace/$f" | cut -d' ' -f1)" = "$(grep -F "  ./workspace/$f" $F/SHA256SUMS | cut -d' ' -f1)" ] || { echo "file mismatch: $f"; exit 1; } ;;
  esac
done
chmod -R u+w $D
echo "$s: $(find $D -type f | wc -l | tr -d ' ') files, $(du -sh $D | cut -f1)"
