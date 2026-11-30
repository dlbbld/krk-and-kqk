"""Audit every checking White choice in all three KQK controllers.

Scan all reached graph states and choices. A geometric queen-attack test
identifies every possible checkmate; independently replay those choices and
all reported terminal choices with python-chess, comparing every Black reply.
This is a controller audit, not a fresh independent reading or a rule change.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import METHODS, SOURCE_FILES, artifact_identity, command


def adjacent(a, b):
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8)) == 1


def placement(fen):
    pieces = {}
    for rank, row in zip(range(7, -1, -1), fen.split()[0].split('/')):
        file = 0
        for symbol in row:
            if symbol.isdigit():
                file += int(symbol)
            else:
                pieces[symbol] = rank * 8 + file
                file += 1
    return pieces['K'], pieces['Q'], pieces['k']


def queen_checks(king, queen, black):
    df, dr = black % 8 - queen % 8, black // 8 - queen // 8
    if df and dr and abs(df) != abs(dr):
        return False
    dx, dy = (df > 0) - (df < 0), (dr > 0) - (dr < 0)
    f, r = queen % 8 + dx, queen // 8 + dy
    while (f, r) != (black % 8, black // 8):
        if r * 8 + f == king:
            return False
        f, r = f + dx, r + dy
    return True


def cage_size(king, queen, black):
    if queen % 8 == black % 8 or queen // 8 == black // 8:
        return None
    cf, cr = (0 if black % 8 < queen % 8 else 7), (0 if black // 8 < queen // 8 else 7)
    if (min(cf, queen % 8) <= king % 8 <= max(cf, queen % 8)
            and min(cr, queen // 8) <= king // 8 <= max(cr, queen // 8)):
        return None
    return (abs(cf - queen % 8) + 1) * (abs(cr - queen // 8) + 1)


def verify_half_wait_endings(markdown):
    """Authorize check-push and wait-rule mates only while their adopted
    ending is written. Since 2026-11-01 check push is FR5/FF5; since
    2026-11-02 the wait is FR8/FF8."""
    from explicit_continuations_check import rule_bullets
    bodies = rule_bullets(markdown)
    for rule, restart in (('FR5', 'FR1'), ('FF5', 'FF1'), ('FR8', 'FR1'), ('FF8', 'FF1')):
        ending = ('Then if this move produces mate, we are finished. Otherwise, '
                  f'after any Black move, continue with {restart}.')
        assert ending in bodies.get(rule, ''), ('missing adopted wait-mate ending', rule)
    return True


def audit(method):
    source, binary = artifact_identity(method)
    if method == 'queen-half':
        verify_half_wait_endings((ROOT/'docs/methods/kqk-half-board-method.md').read_text(encoding='utf-8'))
    explicit_mating_rules = {
        # Knight Follow since 2026-11-25: the corner mate 0.1 (Z1) and the
        # mating rule of phase four (M2, numbered 4.1 since 2026-11-28) may
        # mate; 1.1 and phase two cannot. Since 2026-11-28 the text of 1.2
        # Reach the edge (C2) says its move can be checkmate.
        'queen': {'Z1', 'C2', 'M2'},
        'queen-push': {'C1', 'A1', 'L1', 'M2'},
        'queen-half': {'B1', 'FR4', 'FF4', 'FR5', 'FF5', 'FR8', 'FF8'},
        'queen-quarter': {'B1', 'A1', 'M2'},
    }[method]
    mates, sizes, examples = Counter(), {}, {}
    states = choices = checking = 0
    payload = hashlib.sha256()
    node = None
    groups = {}

    def finish():
        nonlocal choices, checking
        if node is None:
            return
        king, queen, black = placement(node[5])
        for white, label, replies in groups.values():
            choices += 1
            move = chess.Move.from_uci(white)
            assert move.from_square in (king, queen)
            nk, nq = (move.to_square, queen) if move.from_square == king else (king, move.to_square)
            assert len({nk, nq, black}) == 3 and not adjacent(nk, black)
            checks = queen_checks(nk, nq, black)
            if not checks and '-' not in replies:
                continue
            checking += int(checks)
            board = chess.Board(node[5])
            assert move in board.legal_moves, (node, white)
            san = board.san(move)
            board.push(move)
            assert board.is_check() == checks, (node, white)
            legal_replies = {m.uci() for m in board.legal_moves}
            assert replies == (legal_replies or {'-'}), (node, white, replies, legal_replies)
            if legal_replies:
                continue
            assert board.is_checkmate(), ('Non-mate terminal choice', node, white)
            rule = legacy(method, label.split()[0])
            mates[rule] += 1
            sizes.setdefault(rule, Counter())[str(cage_size(nk, nq, black))] += 1
            examples.setdefault(rule, dict(fen=node[5], memory=node[6], move=white, san=san))

    with subprocess.Popen(command(method, 'graph'), stdout=subprocess.PIPE) as process:
        assert process.stdout.readline().decode().strip() == 'source\t' + source
        assert process.stdout.readline().decode().strip() == 'method\t' + METHODS[method]
        for raw in process.stdout:
            raw = raw.replace(b'\r\n', b'\n')
            payload.update(raw)
            fields = raw.decode('utf-8').rstrip('\n').split('\t')
            if fields[0] == 'node':
                finish()
                assert int(fields[1]) == states and fields[3] == '0' and fields[4] != '-'
                states += 1
                node, groups = fields, {}
            else:
                assert fields[0] == 'edge' and fields[1] == node[1]
                if fields[2] not in groups:
                    groups[fields[2]] = (fields[3], fields[6], set())
                white, label, replies = groups[fields[2]]
                assert (white, label) == (fields[3], fields[6])
                assert fields[4] not in replies
                replies.add(fields[4])
                if fields[4] == '-':
                    assert fields[5] == '-'
        finish()
        assert process.wait() == 0
    assert states > 0 and choices > 0 and checking > 0 and mates
    unauthorized = sum(n for rule, n in mates.items() if rule not in explicit_mating_rules)
    assert unauthorized == 0, ('Mate without an explicit written ending', method, dict(mates))
    return dict(source=source, binary_sha256=binary, states=states,
                white_choices=choices, checking_choices_replayed=checking,
                graph_payload_sha256=payload.hexdigest(), mate_choices_by_rule=dict(mates),
                mate_cage_sizes_by_rule={rule: dict(c) for rule, c in sizes.items()},
                mate_choices_outside_explicit_mating_instructions=unauthorized,
                examples=examples)


def witnesses():
    c1_fen = 'k7/2Q5/2K5/8/8/8/8/8 w - - 0 1'
    board = chess.Board(c1_fen)
    move = chess.Move.from_uci('c7b7')
    assert board.is_valid() and move in board.legal_moves
    board.push(move)
    assert board.is_checkmate()
    king, queen, black = placement(board.fen())
    assert cage_size(king, queen, black) == 4 and adjacent(king, queen)
    selected = subprocess.check_output(command('queen', 'moves') + [c1_fen], text=True)
    # Knight Follow since 2026-11-25: this mate is phase zero's corner mate.
    assert 'c7b7 | 0.1 Corner mate' in selected
    fen = 'k7/8/2K5/8/8/8/1Q6/8 w - - 0 1'
    knight = subprocess.check_output(command('queen', 'moves') + [fen], text=True)
    quarter = subprocess.check_output(command('queen-quarter', 'moves') + [fen], text=True)
    assert 'b2b7 | 0.1' in knight and 'b2b7 | 2.1' in quarter
    return dict(z2_four_square_mate=dict(fen=c1_fen, move='c7b7', selected=selected.splitlines()),
                method_difference=dict(fen=fen, knight=knight.splitlines(), quarter=quarter.splitlines()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite an audit receipt'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    checker = Path(__file__).relative_to(ROOT).as_posix()
    dependencies = (*SOURCE_FILES, checker, 'tools/method_tools.py', 'tools/rule_labels.py',
                    'tools/checks/explicit_continuations_check.py', 'docs/methods/kqk-half-board-method.md')
    for name in dependencies:
        blob = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        assert blob.replace(b'\r\n', b'\n') == (ROOT / name).read_bytes().replace(b'\r\n', b'\n'), name
    result = dict(commit=commit, python_chess_version=chess.__version__,
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  dependency_sha256_lf={name: hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
                                        for name in dependencies},
                  methods={})
    for method in ('queen', 'queen-push', 'queen-half', 'queen-quarter'):
        result['methods'][method] = audit(method)
        print(method, result['methods'][method]['mate_choices_by_rule'], flush=True)
    result['witnesses'] = witnesses()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2, sort_keys=True) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
