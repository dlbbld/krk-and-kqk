"""Check the phase-zero presentation and C2/C3/C4 connection split.

Compare complete before/after graphs: all moves, replies, states and bounds
must be unchanged except the connection rule labels. Check the scope of
the C1 opposition test after each kind of rook move using python-chess.
"""
from historical_scope import require_checkout_source, require_source
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity, command


@lru_cache(None)
def cage_size(king, rook, black):
    rx, ry, bx, by = rook % 8, rook // 8, black % 8, black // 8
    if rx == bx or ry == by:
        return None
    left, right = (0, rx) if bx < rx else (rx, 7)
    bottom, top = (0, ry) if by < ry else (ry, 7)
    if left <= king % 8 <= right and bottom <= king // 8 <= top:
        return None
    return (right-left+1)*(top-bottom+1)


def board_at(king, rook, black):
    b = chess.Board(None)
    for s, kind, color in ((king, chess.KING, True), (rook, chess.ROOK, True), (black, chess.KING, False)):
        b.set_piece_at(s, chess.Piece(kind, color))
    b.turn = True
    return b


def opposition(king, black):
    return (black % 8 in (0, 7) and black // 8 in (0, 7)
            and ((king % 8 == black % 8 and abs(king // 8-black // 8) == 2)
                 or (king // 8 == black // 8 and abs(king % 8-black % 8) == 2)))


def main():
    require_checkout_source('b7a958e86f1a9c91', 'quarter phase-zero connection', commit='de8e0d6')
    source, binary_hash = artifact_identity('quarter')
    require_source(source, 'b7a958e86f1a9c91', 'quarter phase-zero connection', commit='de8e0d6')
    scratch = ROOT/'target/quarter-phase-zero-connection'
    old, new = scratch/'baseline.tsv', scratch/'current.tsv'
    with new.open('w', encoding='utf-8') as out:
        subprocess.run(command('quarter', 'graph'), stdout=out, check=True)
    nodes, labels, connections, roots = [], [], [], []
    old_source, choice_keys = None, set()
    with old.open(encoding='utf-8') as before, new.open(encoding='utf-8') as after:
        for old_row, new_row in zip_longest(before, after):
            assert old_row is not None and new_row is not None
            a, b = old_row.rstrip('\n').split('\t'), new_row.rstrip('\n').split('\t')
            if a[0] == 'source':
                old_source = a[1]
                assert old_source == '4551d43e2955e6a7' and b == ['source', source]
            elif a[0] == 'edge':
                assert a[:6] == b[:6]
                i = int(a[1])
                old_label = a[6].split()[0]
                new_label = b[6].split()[0]
                k, r, black = nodes[i][:3]
                move = chess.Move.from_uci(a[3])
                if old_label == 'C2':
                    expected = 'C2' if cage_size(k, move.to_square, black) is not None else 'C3'
                elif old_label == 'C3':
                    expected = 'C4'
                else:
                    expected = old_label
                    assert a[6] == b[6]
                assert expected == new_label
                assert labels[i] in (None, new_label)
                labels[i] = new_label
                choice_keys.add((i, int(a[2])))
                if new_label in ('C2', 'C3', 'C4'):
                    assert move.from_square == r
                    connections.append((i, new_label, a[3], a[4], None if a[5] == '-' else int(a[5])))
            else:
                assert a == b
                if a[0] == 'node':
                    assert int(a[1]) == len(nodes) and a[3] == '0' and a[4] != '-'
                    board = chess.Board(a[5])
                    nodes.append((board.king(True), next(iter(board.pieces(chess.ROOK, True))), board.king(False), int(a[4])))
                    labels.append(None)
                    if a[2] == '1':
                        roots.append(len(nodes)-1)
    assert len(roots) == 175168
    next_rules, opposition_edges = {}, Counter()
    c4_opposition_states = set()
    for i, label, white, reply, child in connections:
        next_rules.setdefault(label, Counter())['terminal' if child is None else labels[child]] += 1
        k, r, b, _ = nodes[i]
        nr = chess.Move.from_uci(white).to_square
        if label in ('C2', 'C3'):
            assert chess.square_distance(k, nr) == 1
        if label == 'C2':
            assert cage_size(k, nr, b) is not None
            if child is not None:
                assert cage_size(*nodes[child][:3]) is not None
        if label == 'C3':
            assert cage_size(k, nr, b) is None
        if child is not None and opposition(nodes[child][0], nodes[child][2]):
            opposition_edges[label] += 1
            if label == 'C4':
                assert labels[child] == 'C1'
                c4_opposition_states.add(child)

    stale_choices, unsafe_states = 0, 0
    for i in c4_opposition_states:
        k, r, b, _ = nodes[i]
        board = board_at(k, r, b)
        guarded = [v for v in board.legal_moves if v.from_square == r and chess.square_distance(k, v.to_square) == 1]
        cages = [v for v in guarded if cage_size(k, v.to_square, b) is not None]
        if cages:
            minimum = min(cage_size(k, v.to_square, b) for v in cages)
            guarded = [v for v in cages if cage_size(k, v.to_square, b) == minimum]
        bad = 0
        for v in guarded:
            board.push(v)
            bad += board.is_stalemate()
            board.pop()
        stale_choices += bad
        unsafe_states += bool(bad)

    board = board_at(chess.C1, chess.E3, chess.A2)
    start = board.fen()
    board.push_san('Re2+')
    board.push_san('Ka1')
    assert opposition(board.king(True), board.king(False))
    board.push_san('Rb2')
    assert board.is_stalemate()

    data = {'baseline_source': old_source, 'source': source, 'executable_sha256': binary_hash,
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'legal_starts': len(roots), 'mating_starts': len(roots), 'states': len(nodes),
        'white_choices': len(choice_keys), 'longest': max(nodes[i][3] for i in roots),
        'all_moves_replies_memory_and_values_preserved': True,
        'connection_next_rule_reply_edges': {k: dict(v) for k,v in next_rules.items()},
        'opposition_after_connection_reply_edges': dict(opposition_edges),
        'c4_reply_opposition_unique_states': len(c4_opposition_states),
        'skipping_c1_states_allowing_stalemate': unsafe_states,
        'skipping_c1_stalemating_choices_across_unique_states': stale_choices,
        'skip_c1_failure': {'fen': start, 'line': '1. Re2+ Ka1 2. Rb2', 'result': 'stalemate'}}
    output = ROOT/'decisions/evidence/krk-quarter-phase-zero-connection-results.json'
    output.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(data, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
