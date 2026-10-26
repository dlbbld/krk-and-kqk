"""Focused checks for the adopted cage names; no game graphs or mating bounds.

Compare source after reversing declared display-label substitutions, and model
the old/new geometric definitions over nonadjacent-king placements. This does
not parse natural language or establish human usability.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from glossary_gate import check_glossary, rows
from method_tools import SOURCE_FILES, source_digest


def geometric(k, p, b):
    if p[0] == b[0] or p[1] == b[1]:
        return None
    c = (0 if b[0] < p[0] else 7, 0 if b[1] < p[1] else 7)
    if min(c[0], p[0]) <= k[0] <= max(c[0], p[0]) and min(c[1], p[1]) <= k[1] <= max(c[1], p[1]):
        return None
    return c, abs(c[0] - p[0]), abs(c[1] - p[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='039ff2b')
    parser.add_argument('--label-map', type=Path, default=ROOT / 'decisions/evidence/cage-naming/label-map.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a receipt'
    base = subprocess.check_output(['git', 'rev-parse', args.base], cwd=ROOT, text=True).strip()
    changes = json.loads(args.label_map.read_text(encoding='utf-8'))
    for file in SOURCE_FILES:
        before = subprocess.check_output(['git', 'show', base + ':' + file], cwd=ROOT).replace(b'\r\n', b'\n').decode()
        after = (ROOT / file).read_text(encoding='utf-8')
        for old, new in changes.get(file, {}).items():
            assert after.count('"' + new + '"') == 1, (file, new)
            after = after.replace('"' + new + '"', '"' + old + '"')
        assert before == after, 'Non-label runtime source change: ' + file
    assert not check_glossary()
    table = rows((ROOT / 'docs/glossary.md').read_text(encoding='utf-8'))
    xy = lambda name: (ord(name[0]) - 97, int(name[1]) - 1)
    locks = {}
    for c, q, _, _ in table:
        locks.setdefault(xy(c), set()).add(xy(q))
    counts = dict(placements=0, old_final=0, new_final=0, final_differences=0,
                  rook_one_rank=0, rook_one_file=0, one_line_differences=0,
                  rook_quarter=0, queen_quarter=0)
    for k, p, b in itertools.permutations(itertools.product(range(8), repeat=2), 3):
        if max(abs(k[0] - b[0]), abs(k[1] - b[1])) <= 1:
            continue
        counts['placements'] += 1
        g = geometric(k, p, b)
        if g is None:
            continue
        c, w, h = g
        counts['rook_quarter'] += 1
        queen = (w + 1) * (h + 1) != 6
        counts['queen_quarter'] += queen
        old_rank, old_file = abs(p[1] - c[1]) == 1, abs(p[0] - c[0]) == 1
        counts['rook_one_rank'] += old_rank
        counts['rook_one_file'] += old_file
        counts['one_line_differences'] += old_rank != (h == 1) or old_file != (w == 1)
        # The previous half-board corner-rectangle definition allowed either lock.
        old_half_final = p in locks[c]
        # The previous quarter/knight wording selected the lock on its one line.
        old_line_final = queen and any(p == lock and ((h == 1 and p[1] == lock[1]) or
                                                      (w == 1 and p[0] == lock[0])) for lock in locks[c])
        new_final = queen and p in locks[c]
        counts['old_final'] += old_half_final
        counts['new_final'] += new_final
        counts['final_differences'] += not (old_half_final == old_line_final == new_final)
    assert counts['placements'] == 223944
    assert counts['final_differences'] == counts['one_line_differences'] == 0
    assert counts['old_final'] == counts['new_final'] == 1344
    # The distinction approved by Daniel: Kb6/Rc7 vs Ka8 is a rook target cage.
    witness = geometric(xy('b6'), xy('c7'), xy('a8'))
    assert witness == (xy('a8'), 2, 1)
    assert (witness[1] + 1) * (witness[2] + 1) == 6
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dependency_hashes = {}
    if (ROOT / 'decisions/evidence').resolve() in args.output.resolve().parents:
        paths = list(SOURCE_FILES) + [
            'docs/glossary.md', 'tools/glossary_inventory.json', 'tools/glossary_gate.py',
            'tools/make_instruction_litmus.py', 'tools/doc_gates.py',
            Path(__file__).relative_to(ROOT).as_posix(),
            args.label_map.resolve().relative_to(ROOT).as_posix(),
        ] + sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / 'docs/methods').glob('*method.md'))
        for file in paths:
            current = (ROOT / file).read_bytes().replace(b'\r\n', b'\n')
            retained = subprocess.check_output(['git', 'show', commit + ':' + file], cwd=ROOT).replace(b'\r\n', b'\n')
            assert current == retained, 'Commit the exact dependency before recording: ' + file
            dependency_hashes[file] = hashlib.sha256(current).hexdigest()
    result = dict(commit=commit, baseline=base, runtime_source_identity=source_digest(),
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  dependency_sha256_lf=dependency_hashes,
                  source_changes='declared display labels only; inverse substitutions restore all runtime source',
                  geometry=counts, rook_six_square_witness_preserved=True,
                  glossary_and_exports=True, passed=True,
                  scope='Geometric placements, definition tables and source equivalence; no game-graph rerun')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
