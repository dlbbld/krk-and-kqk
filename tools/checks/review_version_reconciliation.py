"""Reconcile the six retained November 18 reviews with a committed candidate.

Checks input provenance, exact playing text and runtime sources, and hashes
the retained final reports. It does not rerun or replace the AI reviews.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from make_instruction_litmus import METHODS, instruction_excerpt
from method_tools import SOURCE_FILES

OLD_EXIT = """**Exit state** describes the position in which a phase is left: the position
after Black's reply to the phase's last White move. A phase that can end the
game says so in its exit state. It adds no check for the player."""
NEW_EXIT = """**Exit state** describes the position in which a phase is left: after Black's
reply to the phase's last White move, or immediately after that White move if
it delivers the phase's prescribed checkmate. A phase that can end the game
says so in its exit state. It adds no check for the player."""


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_files(ref):
    with tarfile.open(fileobj=io.BytesIO(git('archive', ref, 'src'))) as archive:
        return {name: archive.extractfile(name).read().replace(b'\r\n', b'\n') for name in SOURCE_FILES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', default='HEAD')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    candidate = git('rev-parse', args.ref+'^{commit}').decode().strip()
    sources = source_files(candidate)
    digest = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in sources[name]:
            digest = ((digest ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    rows = []
    for reviewer in ('gemini', 'grok'):
        for key in ('krk-half', 'krk-quarter', 'kqk-knight-follow'):
            directory = ROOT / f'decisions/evidence/{reviewer}-{key}-review-2026-11-18'
            packet = directory / 'packet'
            manifest = json.loads((packet / 'manifest.json').read_text())
            reviewed = manifest['source_commit']
            method = next(m for m in METHODS if m.key == key)
            document = manifest['source_document']
            original = git('show', reviewed+':'+document).replace(b'\r\n', b'\n')
            assert sha(original) == manifest['source_document_sha256_lf']
            with zipfile.ZipFile(packet / '01-initial.zip') as archive:
                assert set(archive.namelist()) == {'instructions.md', 'prompt.md'}
                for name, expected in manifest['initial_inputs_sha256_lf'].items():
                    assert sha(archive.read(name).replace(b'\r\n', b'\n')) == expected
                given = archive.read('instructions.md')
            assert instruction_excerpt(original.decode(), method) == given
            current = instruction_excerpt(git('show', candidate+':'+document).decode(), method)
            old, new = given.decode(), current.decode()
            change = 'identical' if old == new else 'exit-state definition only'
            assert old == new or (old.count(OLD_EXIT) == 1 and old.replace(OLD_EXIT, NEW_EXIT) == new)
            assert sources == source_files(reviewed), (reviewer, key, 'runtime sources changed')
            assert manifest['runtime_source_identity'] == f'{digest:016x}'
            retained, external, manifests = 0, 0, []
            if reviewer == 'grok':
                for stage in ('stage1', 'stage2', 'stage3'):
                    sums = directory / stage / 'SHA256SUMS'
                    manifests.append((sums.relative_to(ROOT).as_posix(), sha(sums.read_bytes())))
                    for line in sums.read_text().splitlines():
                        expected, name = line.split(maxsplit=1)
                        path = directory / stage / name.removeprefix('./')
                        if path.is_file():
                            assert sha(path.read_bytes()) == expected, path
                            retained += 1
                        else:
                            # Original run/session files are retained on the iMac,
                            # as disclosed in each review; do not claim to check them.
                            external += 1
                    present = list((directory / stage / 'workspace').rglob('*'))
                    listed = {line.split(maxsplit=1)[1].removeprefix('./') for line in sums.read_text().splitlines()}
                    # The original checksum command excludes SHA256SUMS files,
                    # including a nested independent-snapshot inventory.
                    assert all(p.relative_to(directory/stage).as_posix() in listed
                               for p in present if p.is_file() and p.name != 'SHA256SUMS')
            else:
                snapshots = ['final-assessment', 'full-comparison']
                if (directory / 'final-correction/manifest.json').exists():
                    snapshots.append('final-correction')
                for snapshot in snapshots:
                    path = directory / snapshot / 'manifest.json'
                    manifests.append((path.relative_to(ROOT).as_posix(), sha(path.read_bytes())))
                    frozen = json.loads(path.read_text())
                    for name, info in frozen['files'].items():
                        base = path.parent if frozen.get('coordinator_execution') else path.parent / 'work'
                        artifact = base / name
                        expected = info.get('sha256_raw', info.get('stored_sha256'))
                        assert expected and sha(artifact.read_bytes()) == expected, artifact
                        retained += 1
            rows.append(dict(reviewer=reviewer, method=key, reviewed_commit=reviewed,
                             instruction_sha256_lf=sha(given), current_instruction_sha256_lf=sha(current),
                             difference=change, runtime_sources_identical=True,
                             retained_artifact_hash_checks=retained,
                             external_inventory_entries_not_rechecked=external,
                             manifests=dict(manifests)))
    result = dict(candidate_commit=candidate, runtime_source_identity=f'{digest:016x}',
                  scope='Version reconciliation and retained-artifact integrity; no new review or exhaustive run',
                  reviews=rows, passed=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
