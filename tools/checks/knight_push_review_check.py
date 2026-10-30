"""Audit Knight Push geometry, held direction and all eight board symmetries.

This supplements the independent chess replay and document-model pairing.
It reads a complete, identity-matched production graph; it adds no playing
instruction and is not a blinded reading or a human usability test.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest

DOCUMENT = 'docs/methods/kqk-knight-push-method.md'
SELF = 'tools/checks/knight_push_review_check.py'


def square(name):
    return ord(name[0]) - 97 + 8 * (int(name[1]) - 1)


def placement(fen):
    result = {}
    for rank, row in zip(range(7, -1, -1), fen.split()[0].split('/')):
        file = 0
        for piece in row:
            if piece.isdigit():
                file += int(piece)
            else:
                result[piece] = file + 8 * rank
                file += 1
    return result['K'], result['Q'], result['k']


def distance(a, b):
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8))


def rectangle(k, q, b):
    if q % 8 == b % 8 or q // 8 == b // 8:
        return None
    cf, cr = (0 if b % 8 < q % 8 else 7), (0 if b // 8 < q // 8 else 7)
    corner = cf + 8 * cr
    bounds = min(cf, q % 8), max(cf, q % 8), min(cr, q // 8), max(cr, q // 8)
    if inside(k, bounds) or sorted((abs(cf - q % 8), abs(cr - q // 8))) == [1, 2]:
        return None
    return corner, bounds


def inside(square, bounds):
    left, right, bottom, top = bounds
    return left <= square % 8 <= right and bottom <= square // 8 <= top


def waiting(q, corner):
    df = 1 if corner % 8 > q % 8 else -1
    dr = 1 if corner // 8 > q // 8 else -1
    file, rank = q % 8 - df, q // 8 - dr
    return file + 8 * rank if 0 <= file < 8 and 0 <= rank < 8 else None


def span(rect, rank):
    _, (left, right, bottom, top) = rect
    return top - bottom + 1 if rank else right - left + 1


def transform(square, transpose, flip_file, flip_rank):
    file, rank = square % 8, square // 8
    if transpose:
        file, rank = rank, file
    return (7 - file if flip_file else file) + 8 * (7 - rank if flip_rank else rank)


def reflected_memory(memory, transpose):
    if transpose:
        return memory.replace('Rank', 'TEMP').replace('File', 'Rank').replace('TEMP', 'File')
    return memory


def snapshot(commit):
    hashes = {}
    for name in (*SOURCE_FILES, 'tools/method_tools.py', DOCUMENT, SELF):
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        retained = subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT)
        assert data == retained.replace(b'\r\n', b'\n'), name
        hashes[name] = hashlib.sha256(data).hexdigest()
    return hashes


def audit(path):
    nodes, actions = [], []
    headers = {}
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] in ('source', 'method'):
                headers[row[0]] = row[1]
            elif row[0] == 'node':
                assert int(row[1]) == len(nodes) and row[3] == '0'
                nodes.append((placement(row[5]), sys.intern(row[6]), int(row[4]), row[2] == '1'))
                actions.append(set())
            elif row[0] == 'edge':
                actions[int(row[1])].add((legacy("kqk-knight-push", row[6].split()[0]), square(row[3][:2]),
                                         square(row[3][2:]), None if row[5] == '-' else int(row[5])))
            else:
                raise ValueError(row)
    assert headers == {'source': source_digest(), 'method': 'KQK knight push method'}
    lookup = {(p, memory): i for i, (p, memory, _, _) in enumerate(nodes)}
    assert len(lookup) == len(nodes)
    text = (ROOT / DOCUMENT).read_text(encoding='utf-8')
    table = {}
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if len(cells) == 4 and all(re.fullmatch('[a-h][1-8]', cell) for cell in cells):
            corner, lock, support, mate = map(square, cells)
            table[corner, lock] = support, mate
    expected = {}
    for corner in (0, 7, 56, 63):
        df, dr = (1 if corner % 8 == 0 else -1), (1 if corner // 8 == 0 else -1)
        at = lambda f, r: corner + df * f + 8 * dr * r
        expected[corner, at(3, 1)] = at(1, 2), at(1, 1)
        expected[corner, at(1, 3)] = at(2, 1), at(1, 1)
    assert table == expected
    signatures, counts, lengths = [], Counter(), Counter()
    for i, ((k, q, b), memory, length, root) in enumerate(nodes):
        if root:
            lengths[length] += 1
        here = rectangle(k, q, b)
        signature = set()
        for label, origin, target, child in actions[i]:
            next_memory = nodes[child][1] if child is not None else 'terminal'
            signature.add((label, origin, target, next_memory))
        signatures.append(signature)
        for label, origin, target, next_memory in signature:
            counts[label] += 1
            if label.startswith(('FR', 'FF')):
                assert here is not None
                rank = label.startswith('FR')
                direction = 'Rank' if rank else 'File'
                assert 'phase: Push(' not in memory or f'phase: Push({direction})' in memory
                assert (next_memory.endswith((f'Push({direction}) }})', 'AfterOneLine })',
                                              f'AfterReach({direction}) }})'))
                        or 'Mate' in next_memory)
                number = label[-1]
                if number in '123':
                    assert origin == q
                    after = rectangle(k, target, b)
                    assert after is not None
                    if number == '1':
                        assert span(here, rank) != 2 and span(after, rank) == 2
                        assert distance(q, target) == 1
                    elif number == '2':
                        assert here[0] == after[0] and span(after, rank) <= span(here, rank)
                        assert sorted((abs(target % 8 - b % 8), abs(target // 8 - b // 8))) == [1, 2]
                    else:
                        assert after[0] == here[0] ^ (7 if rank else 56)
                else:
                    point = waiting(q, here[0])
                    assert point is not None and origin == k and not inside(target, here[1])
                    if number == '4':
                        assert k != point and distance(target, point) < distance(k, point)
                    else:
                        assert k == point and distance(target, q) == 1
            if label.startswith('M'):
                assert here is not None and (here[0], q) in table
                support, mating = table[here[0], q]
                if label == 'M1':
                    assert k != support and origin == k and not inside(target, here[1])
                else:
                    assert k == support and origin == q and target == mating and next_memory == 'terminal'
            if next_memory == 'terminal':
                assert label in ('C1', 'A1', 'M2')
    assert sum(lengths.values()) == 144508
    for transpose in (False, True):
        for flip_file in (False, True):
            for flip_rank in (False, True):
                tx = lambda sq: transform(sq, transpose, flip_file, flip_rank)
                for i, (p, memory, length, root) in enumerate(nodes):
                    j = lookup[tuple(map(tx, p)), reflected_memory(memory, transpose)]
                    assert nodes[j][2:] == (length, root)
                    mirrored = set()
                    for label, origin, target, next_memory in signatures[i]:
                        if transpose:
                            label = ('FF' + label[2:] if label.startswith('FR') else
                                     'FR' + label[2:] if label.startswith('FF') else label)
                        mirrored.add((label, tx(origin), tx(target), reflected_memory(next_memory, transpose)))
                    assert mirrored == signatures[j], (i, j, transpose, flip_file, flip_rank)
    return {'nodes': len(nodes), 'geometric_action_checks': sum(counts.values()),
            'action_checks_by_rule': dict(sorted(counts.items())), 'symmetry_state_checks': 8 * len(nodes),
            'finishing_table_rows_checked': len(table), 'legal_starts': sum(lengths.values()),
            'maximum_white_moves': max(lengths), 'sum_per_start_longest_white_moves': sum(n * count for n, count in lengths.items()),
            'mean_per_start_longest_white_moves': sum(n * count for n, count in lengths.items()) / sum(lengths.values()),
            'length_distribution': dict(sorted(lengths.items())), 'passed': True}


def finish_definitions(binary, graph):
    """Compare this controller's detector, including absence, at every root."""
    assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == source_digest()
    table = {}
    for line in (ROOT / DOCUMENT).read_text(encoding='utf-8').splitlines():
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if len(cells) == 4 and all(re.fullmatch('[a-h][1-8]', cell) for cell in cells):
            corner, lock, support, mate = map(square, cells)
            table[corner, lock] = lock, support, mate
    roots = []
    with graph.open(encoding='utf-8') as stream:
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'node' and row[2] == '1':
                roots.append(row[5])
    rows = subprocess.check_output([str(binary), '--knight-push', 'finish-squares'],
                                   input='\n'.join(roots) + '\n', text=True).splitlines()
    assert len(rows) == len(roots) == 144508
    finals = 0
    for fen, row in zip(roots, rows):
        returned, raw = row.split(' |', 1)
        assert returned == fen
        actual = tuple(map(square, raw.split())) or None
        k, q, b = placement(fen)
        rect = rectangle(k, q, b)
        expected = table.get((rect[0], q)) if rect is not None else None
        assert actual == expected, (fen, actual, expected)
        finals += expected is not None
    assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == source_digest()
    return {'positions': len(roots), 'final_cages': finals, 'differences': 0,
            'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--graph', type=Path, required=True)
    parser.add_argument('--binary-dir', type=Path, help='Also check Knight Push finish-squares on every legal root')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a receipt'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = snapshot(commit)
    result = audit(args.graph)
    if args.binary_dir is not None:
        result['finish_definitions'] = finish_definitions(args.binary_dir.resolve() / 'kqk_daniel', args.graph)
    assert snapshot(commit) == hashes
    result.update(source_commit=commit, runtime_source_identity=source_digest(),
                  dependency_sha256_lf=hashes, graph_sha256=hashlib.sha256(args.graph.read_bytes()).hexdigest(),
                  scope='Geometric invariants and full-state symmetry; separate chess replay and document pairing required.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'dependency_sha256_lf'}, indent=2))


if __name__ == '__main__':
    main()
