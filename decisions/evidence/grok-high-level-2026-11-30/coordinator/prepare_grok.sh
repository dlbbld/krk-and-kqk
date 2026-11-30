#!/bin/zsh
# usage: prepare_grok.sh <method>   -- verify the packet against its manifest and copy it into an empty reviewer workspace
set -e
m=$1; R=/Users/claudecode/review-high-level; P=$R/packets/$m
/opt/homebrew/bin/python3 - $P <<'PY'
import json, hashlib, sys, pathlib
p = pathlib.Path(sys.argv[1]); m = json.load(open(p / 'manifest.json'))
found = {f.relative_to(p / 'packet').as_posix() for f in (p / 'packet').rglob('*') if f.is_file()}
assert found == set(m['packet_sha256']), found ^ set(m['packet_sha256'])
for name, h in m['packet_sha256'].items():
    assert hashlib.sha256((p / 'packet' / name).read_bytes()).hexdigest() == h, name
print('manifest ok:', m['method'], m['source_commit'][:7], m['graph_headers'][0][1], len(found), 'files')
PY
cd /tmp
W=/Users/reviewer/high-level/grok/$m
sudo -n -u reviewer /bin/mkdir -p $W
[ -z "$(sudo -n -u reviewer /bin/ls -A $W)" ] || { echo "workspace not empty: $W"; exit 1; }
tar -C $P/packet -cf - . | sudo -n -u reviewer /usr/bin/tar -C $W -xf -
sudo -n -u reviewer /bin/zsh -c "cd $W && /usr/bin/find . -type f | sort | xargs /usr/bin/shasum -a 256" > $R/$m/workspace-inputs.sha256
echo "copied $(wc -l < $R/$m/workspace-inputs.sha256) files to $W"
