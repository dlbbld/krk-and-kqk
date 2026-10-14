"""Research: adjacent-wall C1, then a phase containing only K1.

Retain the original F1 and every permitted choice and Black reply. Phase two
is skipped if the queen is already at knight distance or a final cage exists.
Requires the pre-adoption baseline graph at target/kqk-adjacent-cage/baseline.tsv.
"""
from historical_scope import require_checkout_source, require_source
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import artifact_identity
from kqk_f4_check import instruction_model, solve
from kqk_adjacent_cage_check import adjacent_wall


def main():
    require_checkout_source('296768064c0f1e99', 'kqk adjacent k1', commit='ce03656')
    identity, _ = artifact_identity('queen')
    require_source(identity, '296768064c0f1e99', 'kqk adjacent k1', commit='ce03656')
    m = instruction_model()
    expected, board_at, cage, band = (m[n] for n in ('expected', 'board_at', 'cage', 'band'))
    positions, baseline = [], []
    for row in (ROOT / 'target/kqk-adjacent-cage/baseline.tsv').open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == identity
        elif f[0] == 'node' and f[2] == '1':
            b = chess.Board(f[5])
            positions.append((b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False)))
            baseline.append(int(f[4]))
    assert len(positions) == 144508

    def prepared(k, q, b):
        return cage(k, q, b) is not None and adjacent_wall(q, b)

    def ordinary(k, q, b):
        target = band(k, q, b)
        if target:
            return 'Mate' if k in target else 'ReachBand'
        if not prepared(k, q, b):
            return 'BuildCage'
        return 'ReachFinalCage' if m['knight'](q, b) else 'ReachKnightDistance'

    def initial(k, q, b):
        return 'Quick' if m['opposition'](k, b) else ordinary(k, q, b)

    def moves_at(k, q, b, phase):
        if phase == 'Quick' or band(k, q, b):
            return expected(k, q, b, phase)
        if phase == 'BuildCage':
            legal = list(board_at(k, q, b).legal_moves)

            def result(label, moves, following):
                options = {}
                for move in moves:
                    target = band(k, move.to_square, b)
                    options[move.uci()] = ('Mate' if k in target else 'ReachBand') if target else following
                return label, options

            builds = [v for v in legal if v.from_square == q and prepared(k, v.to_square, b)]
            if builds:
                return result('C1', builds, 'ReachKnightDistance')

            def empty(s):
                return any((s % 8 == e and k % 8 != e and b % 8 != e)
                           or (s // 8 == e and k // 8 != e and b // 8 != e) for e in (0, 7))

            corner = m['corner'](q) or empty(q)
            moves = [v for v in legal if v.from_square == q and m['kingdist'](v.to_square, b) != 1
                     and (m['corner'](v.to_square) if corner else empty(v.to_square))]
            return result('C3' if corner else 'C2', moves, 'BuildCage')
        if phase == 'ReachKnightDistance' and not m['knight'](q, b):
            options = {}
            for move in board_at(k, q, b).legal_moves:
                d = move.to_square
                if (move.from_square == q and m['same_side'](q, d, b)
                        and m['knight'](d, b) and cage(k, d, b) is not None):
                    target = band(k, d, b)
                    options[move.uci()] = ('Mate' if k in target else 'ReachBand') if target else 'ReachFinalCage'
            return 'K1', options
        return expected(k, q, b, phase)

    def geometric_knight_destinations(q, b):
        """Candidates with queen movement/cage geometry, ignoring White's king."""
        options = []
        for d in range(64):
            if d == q or not m['knight'](d, b) or not m['same_side'](q, d, b):
                continue
            dx, dy = abs(d % 8 - q % 8), abs(d // 8 - q // 8)
            if dx and dy and dx != dy:
                continue
            rect = m['rectangle'](d, b)
            if rect and (rect[0][1] - rect[0][0]) * (rect[1][1] - rect[1][0]) > 2:
                options.append(d)
        return options

    nodes, index, edges, failed, labels, parents = [], {}, [], [], [], []
    reasons, examples, origins = Counter(), {}, Counter()

    def intern(state, parent=None):
        if state not in index:
            index[state] = len(nodes)
            nodes.append(state)
            edges.append([])
            failed.append(False)
            labels.append(None)
            parents.append(parent)
        return index[state]

    roots = [intern((*p, initial(*p))) for p in positions]
    cursor = 0
    while cursor < len(nodes):
        k, q, b, phase = nodes[cursor]
        try:
            label, options = moves_at(k, q, b, phase)
        except AssertionError as error:
            label, options = 'Invalid-F1', {}
            reason = str(error.args[0][0]) if error.args and isinstance(error.args[0], tuple) else str(error)
            reasons[reason] += 1
            examples.setdefault(reason, cursor)
        labels[cursor] = label
        if not options:
            failed[cursor] = True
            if label == 'K1':
                reason = ('K1 unavailable with Black in a corner' if m['corner'](b)
                          else 'K1 blocked by White king' if geometric_knight_destinations(q, b)
                          else 'K1 unavailable by queen/cage geometry')
                reasons[reason] += 1
                examples.setdefault(reason, cursor)
            elif label != 'Invalid-F1':
                reason = 'No instructed ' + label + ' move'
                reasons[reason] += 1
                examples.setdefault(reason, cursor)
        legal = {v.uci() for v in board_at(k, q, b).legal_moves}
        for white, following in options.items():
            assert white in legal
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            replies, check = m['black_options'](nk, nq, b)
            if not replies:
                if not check:
                    failed[cursor] = True
                    reasons['Stalemate'] += 1
                edges[cursor].append((white, '-', None))
            for nb, capture in replies:
                reply = chess.square_name(b) + chess.square_name(nb)
                if capture:
                    failed[cursor] = True
                    reasons['Queen capture'] += 1
                    edges[cursor].append((white, reply, None))
                else:
                    child = intern((nk, nq, nb, following), (cursor, white, reply))
                    edges[cursor].append((white, reply, child))
                    if label == 'C1' and following == 'ReachKnightDistance':
                        if band(nk, nq, nb):
                            status = 'final cage'
                        elif m['knight'](nq, nb):
                            status = 'already at knight distance'
                        else:
                            _, next_options = moves_at(nk, nq, nb, following)
                            status = 'K1 available' if next_options else ('K1 unavailable: corner' if m['corner'](nb)
                                      else 'K1 unavailable: king obstruction' if geometric_knight_destinations(nq, nb)
                                      else 'K1 unavailable: geometry')
                            if not next_options:
                                examples.setdefault(status, child)
                        origins[status] += 1
        cursor += 1
        if cursor % 30000 == 0:
            print(f'Adjacent C1 + K1: {cursor}/{len(nodes)} states', flush=True)

    def prefix(i):
        path, start = [], i
        while parents[start] is not None:
            parent, white, reply = parents[start]
            path.append((white, reply))
            start = parent
        board = board_at(*nodes[start][:3])
        tokens = []
        for white, reply in reversed(path):
            for uci in (white, reply):
                move = chess.Move.from_uci(uci)
                assert move in board.legal_moves
                tokens.append(board.san(move))
                board.push(move)
        return {'start_fen': board_at(*nodes[start][:3]).fen(), 'moves': tokens,
                'at_fen': board.fen(), 'phase': nodes[i][3]}

    values = solve(edges, failed)
    good = [i for i in roots if values[i] is not None]
    data = {'identity': {'runtime_source': identity,
                        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
            'legal_starts': len(roots), 'mating_starts': len(good), 'failing_starts': len(roots) - len(good),
            'states': len(nodes), 'white_choices': sum(len({w for w, _, _ in row}) for row in edges),
            'reply_edges': sum(map(len, edges)), 'failure_reasons_states': dict(reasons),
            'failure_examples': {reason: prefix(i) for reason, i in examples.items()},
            'after_c1_reply_edges': dict(origins),
            'phase_two_longest_among_resolved_states': max((v for v in solve(edges, failed,
                active=[s[3] == 'ReachKnightDistance' for s in nodes]) if v is not None), default=None),
            'longest_among_successful_starts': max((values[i] for i in good), default=None)}
    (ROOT / 'decisions/evidence/kqk-adjacent-k1-results.json').write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(data, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
