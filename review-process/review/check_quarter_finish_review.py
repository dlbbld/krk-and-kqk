"""Review phase-four move sets against the written four-rule instructions.

Uses python-chess for legal moves, not the production move selector or its cage
helpers. The reviewer has seen project code: this is NOT the isolated,
instruction-only publication review. Pinned to the reviewed source snapshot.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest
sys.path.insert(0, str(ROOT / 'tools/checks'))
from explicit_continuations_check import read_graph, run

REVIEWED = 'f07f3bf'
IDENTITY = '5bf96762309afaca'


def adjacent(a, b):
    return a != b and chess.square_distance(a, b) == 1


def cage(k, r, b):
    if r % 8 == b % 8 or r // 8 == b // 8 or not adjacent(k, r):
        return False
    xs = range(r % 8 + 1) if b % 8 < r % 8 else range(r % 8, 8)
    ys = range(r // 8 + 1) if b // 8 < r // 8 else range(r // 8, 8)
    return not (k % 8 in xs and k // 8 in ys)


def area(r, b):
    w = r % 8 + 1 if b % 8 < r % 8 else 8 - r % 8
    h = r // 8 + 1 if b // 8 < r // 8 else 8 - r // 8
    return w * h


def targets(r, b):
    height = r // 8 if b // 8 < r // 8 else 7 - r // 8
    width = r % 8 if b % 8 < r % 8 else 7 - r % 8
    assert height == 1 or width == 1
    rank = height == 1
    x, y = (0 if b % 8 < r % 8 else 7), (0 if b // 8 < r // 8 else 7)
    dx, dy = (1 if x == 0 else -1), (1 if y == 0 else -1)
    a, z = chess.square(x + 2 * dx, y + dy), chess.square(x + dx, y + 2 * dy)
    return rank, (a if rank else z), (z if rank else a)


def actions(board, keep_black_side):
    k, r, b = board.king(True), next(iter(board.pieces(chess.ROOK, True))), board.king(False)
    assert cage(k, r, b)
    rank, rt, kt = targets(r, b)
    prefix = 'FR' if rank else 'FF'
    moves = []
    for m in board.legal_moves:
        moves.append((m.to_square, r) if m.from_square == k else (k, m.to_square))
    coordinate = (lambda s: s % 8) if rank else (lambda s: s // 8)
    other = (lambda s: s // 8) if rank else (lambda s: s % 8)
    direction = 1 if coordinate(b) > coordinate(r) else -1
    shrinks = [(nk, nr) for nk, nr in moves if nk == k and nr != r
               and r != rt and other(nr) == other(r)
               and direction * (coordinate(nr) - coordinate(r)) > 0
               and direction * (coordinate(rt) - coordinate(nr)) >= 0
               and (not keep_black_side or direction * (coordinate(b) - coordinate(nr)) > 0)
               and cage(nk, nr, b) and area(nr, b) < area(r, b)]
    if shrinks:
        smallest = min(area(nr, b) for _, nr in shrinks)
        return prefix + '1', {mv for mv in shrinks if area(mv[1], b) == smallest}, kt
    if r == rt and (kt, r) in moves:
        return prefix + '2', {(kt, r)}, kt
    opposition = coordinate(k) == coordinate(b) and abs(other(k) - other(b)) == 2
    if opposition:
        available = {(nk, nr) for nk, nr in moves if nr == r and nk != k
                     and coordinate(nk) == coordinate(r) and adjacent(nk, r)}
        assert len(available) == 1, ('opposition instruction not unique', board.fen(), available)
        assert all(cage(nk, nr, b) for nk, nr in available)
        return prefix + '3', available, kt
    available = {(nk, nr) for nk, nr in moves if nr == r and nk != k and cage(nk, nr, b)}
    assert available, ('approach has no move', board.fen())
    distance = min(chess.square_distance(nk, kt) for nk, _ in available)
    return prefix + '4', {mv for mv in available if chess.square_distance(mv[0], kt) == distance}, kt


def main():
    commit = subprocess.check_output(['git', 'rev-parse', REVIEWED], cwd=ROOT, text=True).strip()
    for p in SOURCE_FILES:
        old = subprocess.check_output(['git', 'show', f'{commit}:{p}'], cwd=ROOT)
        assert (ROOT / p).read_bytes().replace(b'\r\n', b'\n') == old.replace(b'\r\n', b'\n')
    assert source_digest() == IDENTITY
    binary = ROOT / 'target/wsl-tests/release/krk_daniel'
    assert run(binary, 'build-id').strip() == IDENTITY
    graph = run(binary, '--quarter', 'graph')
    identity, fens, labels, edges = read_graph(graph)
    assert identity == IDENTITY
    phase = {node for node, labs in labels.items() if any(l.startswith(('FR', 'FF')) for l in labs)}
    selected = {node: [] for node in phase}
    for e in edges:
        if e[0] in phase:
            selected[e[0]].append(e)
    counts, directions, arrivals, continuations = Counter(), Counter(), Counter(), Counter()
    directional_mismatches, examples = Counter(), []
    for node in phase:
        board = chess.Board(fens[node])
        k, r, b = board.king(True), next(iter(board.pieces(chess.ROOK, True))), board.king(False)
        literal_rule, literal_moves, _ = actions(board, False)
        rule, permitted, kt = actions(board, True)
        actual = set()
        for _, white, black, target, label in selected[node]:
            m = chess.Move.from_uci(white)
            actual.add((m.to_square, r) if m.from_square == k else (k, m.to_square))
            assert label == rule, (fens[node], label, rule)
            if target != '-':
                next_labels = labels[target]
                if rule.endswith('2'):
                    assert next_labels <= {'MR1', 'MR2', 'MF1', 'MF2'}
                else:
                    assert all(s.startswith(rule[:2]) for s in next_labels)
                child = chess.Board(fens[target])
                cr = next(iter(child.pieces(chess.ROOK, True)))
                assert targets(cr, child.king(False)) == targets(r, b), ('fixed targets changed', fens[node])
                continuations[rule] += 1
        assert actual == permitted, (fens[node], rule, actual, permitted)
        if literal_rule != rule or literal_moves != actual:
            directional_mismatches[rule] += 1
            if len(examples) < 6:
                def uci(mv):
                    return chess.square_name(k) + chess.square_name(mv[0]) if mv[0] != k else chess.square_name(r) + chess.square_name(mv[1])
                examples.append(dict(fen=fens[node], directional_rule=literal_rule,
                                     directional_moves=sorted(uci(mv) for mv in literal_moves),
                                     actual_rule=rule, actual_moves=sorted(uci(mv) for mv in actual)))
        counts[rule] += 1
        for nk, nr in permitted:
            if nk != k:
                delta = chess.square_distance(nk, kt) - chess.square_distance(k, kt)
                directions[rule + (' farther' if delta > 0 else ' equal' if delta == 0 else ' nearer')] += 1
                arrivals[rule] += nk == kt
                if rule.endswith('3'):
                    assert delta > 0
                if rule.endswith('4'):
                    assert delta <= 0 and nk != kt
            assert (nk == kt and nr == targets(r, b)[1]) == rule.endswith('2')
    result = dict(reviewed_commit=commit, runtime_source_identity=IDENTITY,
                  graph_payload_sha256=hashlib.sha256(graph.split('\n', 1)[1].encode()).hexdigest(),
                  phase_four_states=len(phase), rule_source_states=dict(sorted(counts.items())),
                  king_step_directions=dict(sorted(directions.items())),
                  king_target_arrivals=dict(sorted(arrivals.items())),
                  continuation_edges=dict(sorted(continuations.items())),
                  directional_reading_mismatch_states=dict(sorted(directional_mismatches.items())),
                  directional_reading_examples=examples,
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest())
    output = ROOT / 'target/review-latest/quarter-finish-review.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
