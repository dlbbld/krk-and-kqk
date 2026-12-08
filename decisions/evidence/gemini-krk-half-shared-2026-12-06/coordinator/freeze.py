#!/usr/bin/env python3
"""Freeze one stage of Gemini's review: snapshot the workspace and the access records, write SHA256SUMS, make read-only.

usage: freeze.py CHECKOUT STAGE CONVERSATION_ID REQUEST_PREFIX [REQUEST_PREFIX ...]
The frozen folder is runs/krk-half/gemini/<STAGE>-frozen with workspace/ (the reviewer's files, byte for byte) and
records/ (the request streams, the tool-policy log, the CLI's own transcript of the conversation and CLI logs).
"""
import io, os, subprocess, sys, tarfile, time, shutil
CHECKOUT, STAGE, CONV, PREFIXES = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
sys.path.insert(0, CHECKOUT + '/tools/review_coordinator')
import gates
R = '/Users/claudecode/review-krk-half-gemini-2026-12-06'
final = f'{R}/runs/krk-half/gemini/{STAGE}-frozen'
staging = final + '.staging'
assert not os.path.exists(final) and not os.path.exists(staging), 'exists already'
os.makedirs(staging + '/records')

def reviewer_tar(base, members):
    out = subprocess.run(['sudo', '-n', '-u', 'reviewer', '/usr/bin/env', 'COPYFILE_DISABLE=1', '/usr/bin/tar', '--no-xattrs', '-C', base, '-cf', '-', *members],
                         capture_output=True, cwd='/')
    if out.returncode != 0:
        raise SystemExit(out.stderr.decode())
    return tarfile.open(fileobj=io.BytesIO(out.stdout))

with reviewer_tar('/Users/reviewer/review-2026-12-06/gemini', ['krk-half']) as t:
    for m in t.getmembers():
        assert not (m.issym() or m.islnk() or m.isdev()), f'unexpected member {m.name}'
    t.extractall(staging, filter='data')
os.rename(staging + '/krk-half', staging + '/workspace')
with reviewer_tar('/Users/reviewer', ['review-2026-12-06/hook-log.jsonl', f'.gemini/antigravity-cli/brain/{CONV}/.system_generated/logs',
                                      '.gemini/antigravity-cli/log']) as t:
    t.extractall(staging + '/records/cli', filter='data')
for prefix in PREFIXES:
    for suffix in ('.stream.jsonl', '.stderr.txt', '.start', '.end', '.exit', '.profile.sb', '.listeners.txt'):
        if os.path.exists(prefix + suffix):
            shutil.copy2(prefix + suffix, staging + '/records/' + os.path.basename(prefix) + suffix)
shutil.copy2(f'{R}/logs/proxy.jsonl', staging + '/records/proxy.jsonl')
open(staging + '/records/frozen-at.txt', 'w').write(time.strftime('%Y-%m-%dT%H:%M:%SZ\n', time.gmtime()))
count = gates.write_sums(staging)
os.rename(staging, final)
gates.read_only(final)
print('frozen', final, count, 'files')
print(open(final + '/SHA256SUMS').read())
