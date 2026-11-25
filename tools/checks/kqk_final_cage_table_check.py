"""Check the two KQK table definitions against all legal White-turn positions.

Read each document's corner-level table independently of the controller, select
each cage's lock square from the table (on the queen's rank for a rank cage,
on the queen's file for a file cage; the quarter-board document states this
rule for one-line cages, Knight Follow names the lock squares of the corner),
compare
Knight Follow's production finish detector with the Knight Follow table on the
complete domain, then check the knight follow rules that explicitly test the
final cage after White's move.

Since 2026-11-23 Knight Follow has one support mating square per corner. The
frozen quarter-board method keeps the earlier one, so the two tables are
required to agree only on the lock squares and the mating squares; the
quarter-board support mating squares are no longer compared here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, command
from rule_labels import legacy
from kqk_terminal_choices_check import adjacent, placement, queen_checks

DOCUMENTS = ('kqk-quarter-board-method.md', 'kqk-knight-follow-method.md')
FINAL = 'Final cage. A valid quarter cage with our queen on a cage lock square of its corner.'
LOCK = ("Cage lock square of a one-line quarter cage. For a one-rank quarter cage, "
        "the cage lock square of its corner on the queen's rank. For a one-file quarter "
        "cage, the one on the queen's file.")


def square(name):
    return ord(name[0]) - ord('a') + 8 * (int(name[1]) - 1)


def name(s):
    return chr(ord('a') + s % 8) + str(s // 8 + 1)


def read_table(document):
    words = document.replace('## How to follow the instructions', '## How to play').split('## How to play')[0]
    plain = ' '.join(words.replace('**', '').split())
    if '### Finishing squares and cages' in words:
        final = FINAL.replace('its corner', 'its quarter cage corner')
        lock = LOCK.replace('its corner', 'its quarter cage corner').replace(
            "cage, the one on the queen's file.",
            "cage, the cage lock square of its quarter cage corner on the queen's file.")
    else:
        final, lock = FINAL, LOCK
    if '**Target cage.**' in words:
        # Knight Follow defines the target cage by the queen cage lock squares
        # of its corner alone. Since 2026-11-23 it no longer defines a
        # one-line quarter cage or that cage's lock square.
        final = final.replace('Final cage', 'Target cage').replace('cage lock square', 'queen cage lock square')
        assert plain.count(final) == 1
        assert 'One-line quarter cage' not in plain
    else:
        assert plain.count(final) == plain.count(lock) == 1
        assert '**One-line quarter cage.**' in words
    table = {}
    for line in words.splitlines():
        # Since 2026-10-25 one corner-level table: two cage lock squares per corner.
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) == 4 and all(re.fullmatch('[a-h][1-8]', c) for c in cells):
            corner, lock, support, mating = map(square, cells)
            # The rank cage's queen stands on the rank next to the corner's edge
            # rank, so its lock square is the one on that rank; likewise files.
            on_rank = abs(lock // 8 - corner // 8) == 1
            on_file = abs(lock % 8 - corner % 8) == 1
            assert on_rank != on_file
            orientation = 'rank' if on_rank else 'file'
            key = (corner, orientation)
            assert key not in table
            table[key] = (lock, support, mating)
    assert set(table) == {(c, axis) for c in (0, 7, 56, 63) for axis in ('rank', 'file')}
    return table


def table_finish(king, queen, black, table):
    qf, qr, bf, br = queen % 8, queen // 8, black % 8, black // 8
    if qf == bf or qr == br:
        return None
    cf, cr = (0 if bf < qf else 7), (0 if br < qr else 7)
    if (min(cf, qf) <= king % 8 <= max(cf, qf)
            and min(cr, qr) <= king // 8 <= max(cr, qr)):
        return None
    axes = []
    if abs(qr - cr) == 1:
        axes.append('rank')
    if abs(qf - cf) == 1:
        axes.append('file')
    matches = [table[(cr * 8 + cf, axis)] for axis in axes
               if table[(cr * 8 + cf, axis)][0] == queen]
    assert len(matches) <= 1
    return matches[0] if matches else None


def fen(king, queen, black):
    pieces = {king: 'K', queen: 'Q', black: 'k'}
    rows = []
    for rank in range(7, -1, -1):
        row, empty = '', 0
        for file in range(8):
            piece = pieces.get(rank * 8 + file)
            if piece:
                row += (str(empty) if empty else '') + piece
                empty = 0
            else:
                empty += 1
        rows.append(row + (str(empty) if empty else ''))
    return '/'.join(rows) + ' w - - 0 1'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a receipt'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    checker = Path(__file__).relative_to(ROOT).as_posix()
    dependencies = (*SOURCE_FILES, checker, 'tools/method_tools.py',
                    'tools/checks/kqk_terminal_choices_check.py',
                    *(f'docs/methods/{n}' for n in DOCUMENTS))
    hashes = {}
    for path in dependencies:
        raw = (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
        retained = subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)
        assert retained.replace(b'\r\n', b'\n') == raw, path
        hashes[path] = hashlib.sha256(raw).hexdigest()
    tables = [read_table((ROOT / 'docs/methods' / n).read_text(encoding='utf-8')) for n in DOCUMENTS]
    locks_and_mates = [{key: (row[0], row[2]) for key, row in t.items()} for t in tables]
    assert locks_and_mates[0] == locks_and_mates[1]
    table = tables[DOCUMENTS.index('kqk-knight-follow-method.md')]
    source, binary_hash = artifact_identity('queen')
    positions = [(k, q, b) for k in range(64) for q in range(64) for b in range(64)
                 if len({k, q, b}) == 3 and not adjacent(k, b) and not queen_checks(k, q, b)]
    assert len(positions) == 144508
    fens = [fen(*position) for position in positions]
    output = subprocess.check_output(command('queen', 'finish-squares'), input='\n'.join(fens) + '\n', text=True)
    rows = output.splitlines()
    assert len(rows) == len(positions)
    finals = set()
    for position, expected_fen, row in zip(positions, fens, rows):
        actual_fen, raw_squares = row.split(' |', 1)
        assert actual_fen == expected_fen
        actual = tuple(map(square, raw_squares.split())) or None
        expected = table_finish(*position, table)
        assert actual == expected, (position, actual, expected)
        if actual:
            finals.add(position)
    assert len(finals) == 896
    checked, node, seen = {}, None, set()
    with subprocess.Popen(command('queen', 'graph'), stdout=subprocess.PIPE, text=True) as process:
        assert process.stdout.readline().strip() == 'source\t' + source
        assert process.stdout.readline().strip() == 'method\tKQK knight follow method'
        for line in process.stdout:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                node, seen = placement(f[5]), set()
            elif f[0] == 'edge' and legacy("kqk-knight-follow", f[6].split()[0]) in ('F4',) and f[2] not in seen:
                seen.add(f[2])
                k, q, b = node
                move_from, move_to = square(f[3][:2]), square(f[3][2:])
                after = (move_to, q, b) if move_from == k else (k, move_to, b)
                # The old detector requires Black to be on an unattacked
                # square. The complete White-turn comparison covers all
                # such positions; checked-Black placements cannot qualify.
                previous = after in finals if not queen_checks(*after) else False
                assert bool(table_finish(*after, table)) == previous, (f[6], node, f[3])
                rule = legacy("kqk-knight-follow", f[6].split()[0])
                checked[rule] = checked.get(rule, 0) + 1
        assert process.wait() == 0
    assert set(checked) == {'F4'}
    result = dict(commit=commit, runtime_source_identity=source, binary_sha256=binary_hash,
                  dependency_sha256_lf=hashes, legal_white_turn_positions=len(positions),
                  final_cages=len(finals), differences=0, finishing_square_differences=0,
                  lock_and_mating_squares_identical=True, after_white_checks=checked,
                  after_white_differences=0, scope='White-turn definitions and reached F4 after-White tests')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2, sort_keys=True) + '\n').encode())
    print(f'Knight Follow table agrees: 144508 positions, 896 final cages, no differences; '
          f'both tables share lock and mating squares; after-White checks {checked}.')


if __name__ == '__main__':
    main()
