"""Audit condition/move gaps without altering any playing choice.

The retained base plus diagnostic-only patch is reconstructed separately.
Full reachable-state audits catch empty selected rules. Additional observers
catch code paths that could skip a true stated condition on an empty result.
Three instructions without explicit availability guards are reported separately.
This is not an automatic proof of arbitrary natural-language rule conditions.
"""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = '111d58c152d99e340395f57b1ce57f264dde217f'
EVIDENCE = ROOT / 'decisions/evidence/rule-condition-moves'
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES

METHODS = (
    ('KRK half-board', 'krk_daniel', '--half', 'krk-half-board-method.md'),
    ('KRK quarter-board', 'krk_daniel', '--quarter', 'krk-quarter-board-method.md'),
    ('KQK half-board', 'kqk_daniel', '--half', 'kqk-half-board-method.md'),
    ('KQK quarter-board', 'kqk_daniel', '--quarter', 'kqk-quarter-board-method.md'),
    ('KQK knight approach', 'kqk_daniel', '--knight-approach', 'kqk-knight-approach-method.md'),
)


def sha(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def identity(source):
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in (source / name).read_bytes().replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def reconstruct(destination):
    destination = destination.resolve()
    relative = destination.relative_to(ROOT).as_posix()
    assert relative.startswith('target/') and not destination.exists()
    destination.mkdir(parents=True)
    archive = subprocess.check_output(['git', 'archive', '--format=zip', BASE,
        'src', 'Cargo.toml', 'Cargo.lock'], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(archive)) as stream:
        stream.extractall(destination)
    subprocess.run(['git', 'apply', '--directory=' + relative,
        str(EVIDENCE / 'guard-trace.patch')], cwd=ROOT, check=True)
    print(str(destination) + ' | ' + identity(destination), flush=True)


def verify_current_source():
    # Current pending runtime edits only rename four displayed check labels.
    # Do not let this audit silently measure a different playing algorithm.
    for name in SOURCE_FILES:
        before = subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT)
        before = before.replace(b'\r\n', b'\n')
        if name == 'src/kqk/half.rs':
            for prefix, old, new in [('FR4', 'Special', 'Diagonal'), ('FF4', 'Special', 'Diagonal'),
                                     ('FR5', 'Standard', 'Straight'), ('FF5', 'Standard', 'Straight')]:
                before = before.replace(f'{prefix} {old} check'.encode(), f'{prefix} {new} check'.encode())
        assert before == (ROOT / name).read_bytes().replace(b'\r\n', b'\n'), name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reconstruct', type=Path)
    parser.add_argument('--source-dir', type=Path, default=ROOT / 'target/rule-condition-moves-reconstructed')
    parser.add_argument('--binary-dir', type=Path, default=ROOT / 'target/rule-condition-moves-build/release')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/rule-condition-moves.json')
    args = parser.parse_args()
    if args.reconstruct:
        reconstruct(args.reconstruct)
        return
    verify_current_source()
    expected = identity(args.source_dir)
    result = {'base_commit': BASE, 'diagnostic_patch': 'decisions/evidence/rule-condition-moves/guard-trace.patch',
        'diagnostic_patch_sha256_lf': sha(EVIDENCE / 'guard-trace.patch'),
        'reconstructed_runtime_source_identity': expected, 'checker_sha256_lf': sha(Path(__file__)),
        'execution': 'native Windows' if os.name == 'nt' else os.name, 'methods': {}}
    explicit_errors, missing_guards = [], []
    for name, binary_name, flag, document in METHODS:
        binary = args.binary_dir / (binary_name + ('.exe' if os.name == 'nt' else ''))
        binary = binary.resolve()
        measured = subprocess.check_output([str(binary), 'build-id'], text=True).strip()
        assert measured == expected, (measured, expected)
        text = subprocess.check_output([str(binary), flag, 'condition-audit'], text=True)
        audits, rows = [], []
        for line in text.splitlines():
            if not line.startswith('condition\t'):
                audits.append(line)
                continue
            _, method, rule, scanned, holds, empty, example = line.split('\t')
            row = {'method': method, 'rule': rule, 'evaluations': int(scanned),
                'holds': int(holds), 'without_move': int(empty), 'example': example}
            rows.append(row)
            if int(empty):
                (missing_guards if '(implicit availability)' in rule else explicit_errors).append(row)
        match = re.search(r'(\d+)/(\d+) legal starting positions', text)
        assert match and match[1] == match[2], (name, text)
        result['methods'][name] = {'runtime_source_identity': measured,
            'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
            'audit': audits, 'condition_observers': rows,
            'current_instruction_document_sha256_lf': sha(ROOT / 'docs/methods' / document)}
        print(name + ': no selected-rule move gaps; ' + str(sum(row['without_move'] for row in rows))
              + ' empty results in the separately classified observer rows', flush=True)
    result['true_stated_guard_skipped_without_move'] = explicit_errors
    result['unguarded_instructions_relying_on_availability'] = missing_guards
    result['current_playing_logic_matches_base_except_display_labels'] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    assert not explicit_errors, explicit_errors
    print('Explicit observed conditions pass; three instructions rely on implicit availability -> ' + str(args.output), flush=True)


if __name__ == '__main__':
    main()
