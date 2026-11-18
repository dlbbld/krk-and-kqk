#!/bin/zsh
# usage: prepare_grok.sh <n-method>  (inputs already verified in $R/<m>/inputs by prepare_method.sh, or rebuilt here)
set -e
m=$1; R=/Users/claudecode/review-knight-follow-2026-11-18; P=$R/packets/$m; X=$R/$m/inputs; mkdir -p $X
cd $X && unzip -oq $P/01-initial.zip && cp $P/manifest.json $P/01-initial.zip $P/02-measure.md $P/03-compare.md $P/03-author-source.zip $X/
/opt/homebrew/bin/python3 - $X <<'PY'
import json, hashlib, sys
x = sys.argv[1]; m = json.load(open(x + '/manifest.json'))
for name, h in m['initial_inputs_sha256_lf'].items():
    assert hashlib.sha256(open(f'{x}/{name}', 'rb').read()).hexdigest() == h, name
for name in ('01-initial.zip', '02-measure.md', '03-compare.md', '03-author-source.zip'):
    assert hashlib.sha256(open(f'{x}/{name}', 'rb').read()).hexdigest() == m['file_sha256_raw'][name], name
print('manifest ok:', m['method'], m['source_commit'][:7], m['runtime_source_identity'])
PY
cd /tmp
W=/Users/reviewer/gate-2026-11-18/grok/$m
sudo -n -u reviewer /bin/mkdir -p $W
[ -z "$(sudo -n -u reviewer /bin/ls -A $W)" ] || { echo "workspace not empty: $W"; exit 1; }
for f in prompt.md instructions.md; do sudo -n -u reviewer /usr/bin/tee $W/$f < $X/$f >/dev/null; done
sudo -n -u reviewer /usr/bin/shasum -a 256 $W/prompt.md $W/instructions.md
