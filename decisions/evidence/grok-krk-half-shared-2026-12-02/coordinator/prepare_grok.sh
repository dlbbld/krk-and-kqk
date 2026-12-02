#!/bin/zsh
# usage: prepare_grok.sh  -- verify the packet against its manifest, pin the three coordinator programs, fill the empty workspace with the three initial files
set -e
. ${0:A:h}/common.sh
mkdir -p $X $OUT
cd $X && unzip -oq $P/01-initial.zip
cp $P/manifest.json $P/01-initial.zip $P/02-measure.md $P/03-compare.md $P/03-author-source.zip $P/04-explanations-and-companion.md $P/04-written-material.zip $X/
$PY -I - $X $PROGRAMS <<'PY'
import json, hashlib, sys
x, programs = sys.argv[1], sys.argv[2]
m = json.load(open(x + '/manifest.json'))
lf = lambda path: hashlib.sha256(open(path, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()
raw = lambda path: hashlib.sha256(open(path, 'rb').read()).hexdigest()
assert m['initial_access'] == ['instructions.md', 'prompt.md', 'selector-interface.md']
for name, h in m['initial_inputs_sha256_lf'].items():
    assert lf(f'{x}/{name}') == h, name
for name in ('01-initial.zip', '02-measure.md', '03-compare.md', '03-author-source.zip',
             '04-explanations-and-companion.md', '04-written-material.zip'):
    assert raw(f'{x}/{name}') == m['file_sha256_raw'][name], name
for name, h in m['review_programs_sha256_lf'].items():
    assert lf(programs + '/' + name.split('/')[1]) == h, name
print('manifest ok:', m['method'], m['source_commit'], m['runtime_source_identity'])
PY
cd /tmp
sudo -n -u reviewer /bin/mkdir -p $W
[ -z "$(sudo -n -u reviewer /bin/ls -A $W)" ] || { echo "workspace not empty: $W"; exit 1; }
for f in prompt.md instructions.md selector-interface.md; do sudo -n -u reviewer /usr/bin/tee $W/$f < $X/$f >/dev/null; done
sudo -n -u reviewer /bin/ls -A $W
sudo -n -u reviewer /usr/bin/shasum -a 256 $W/prompt.md $W/instructions.md $W/selector-interface.md
