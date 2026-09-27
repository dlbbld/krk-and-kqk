"""Reviewer check: direct board-coordinate rules, independent of Rust helpers.

No controller edits. Compares action sets via the public stateful-acts command.
Uses python-chess separately to verify Q1's complete three-move series.
"""
import collections
import json
import os
import subprocess
import sys
from pathlib import Path

import chess

REPO = Path(__file__).resolve().parents[1]
BIN = REPO / 'target' / 'release' / ('krk_multi.exe' if os.name == 'nt' else 'krk_multi')
SQUARES = [(i % 8, i // 8) for i in range(64)]
COUNTS = collections.Counter()


def sign(n):
    return (n > 0) - (n < 0)


def adjacent(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1


def rook_moves(k, r, b):
    result = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = r[0] + dx, r[1] + dy
        while 0 <= x < 8 and 0 <= y < 8:
            p = (x, y)
            if p in (k, b):
                break
            result.append(p)
            x, y = x + dx, y + dy
    return result


def checked(k, r, b):
    for axis in (0, 1):
        if r[1-axis] == b[1-axis]:
            return not (k[1-axis] == r[1-axis] and
                        min(r[axis], b[axis]) < k[axis] < max(r[axis], b[axis]))
    return False


def depths(k, r, b):
    # Index 0 = rank play (compare y); index 1 = file play (compare x).
    return tuple((7-r[c] if b[c] > r[c] else r[c])
                 if (k[c]-r[c]) * (b[c]-r[c]) < 0 else None
                 for c in (1, 0))


def q1_shape(k, r, b):
    if b[0] not in (0, 7) or b[1] not in (0, 7):
        return None
    for c in (0, 1):
        d = 1-c
        inward = 1 if b[c] == 0 else -1
        along = 1 if b[d] == 0 else -1
        if (k[c] == b[c] and k[d] == b[d] + 2*along and
                r[c] == b[c]+inward and (r[d]-b[d])*along >= 2):
            return c, d, inward
    return None


def name(p):
    return chr(97+p[0]) + str(p[1]+1)


def fen(k, r, b):
    ranks = []
    for y in range(7, -1, -1):
        row, empty = '', 0
        for x in range(8):
            piece = 'K' if (x, y) == k else 'R' if (x, y) == r else 'k' if (x, y) == b else ''
            if piece:
                row += (str(empty) if empty else '') + piece
                empty = 0
            else:
                empty += 1
        ranks.append(row + (str(empty) if empty else ''))
    return '/'.join(ranks) + ' w - - 0 1'


def token(piece, p, hold):
    return piece + name(p) + '->' + ('none', 'ranks', 'files')[hold]


def expected(k, r, b, hold, cg, moves, md):
    safe = lambda p: not adjacent(p, b) or adjacent(p, k)
    if cg == (None, None):
        best = [min((md[p][a] for p in moves if safe(p) and md[p][a] is not None), default=99)
                for a in (0, 1)]
        out = {token('R', p, 0) for p in moves if safe(p) and
               any(md[p][a] == best[a] for a in (0, 1))}
        if out:
            COUNTS['P3'] += 1
            return out
        empty_edge = lambda p: any(p[c] in (0, 7) and k[c] != p[c] and b[c] != p[c]
                                   for c in (0, 1))
        corner = lambda p: p[0] in (0, 7) and p[1] in (0, 7)
        p2 = empty_edge(r) or corner(r)
        COUNTS['P2' if p2 else 'P1'] += 1
        return {token('R', p, 0) for p in moves if not adjacent(p, b) and
                (corner(p) if p2 else empty_edge(p))}
    axes = [hold-1] if hold else [a for a in (0, 1) if cg[a] is not None]
    out = set()
    for a in axes:
        c, d = 1-a, a
        direction = sign(b[c]-r[c])
        same = [p for p in moves if not adjacent(p, b) and md[p][a] is not None and md[p][a] < cg[a]]
        best = min((md[p][a] for p in same), default=cg[a])
        cross = [p for p in moves if safe(p) and md[p][1-a] is not None and
                 md[p][1-a] < best and (cg[1-a] is None or md[p][1-a] < cg[1-a])]
        if cross:
            cbest = min(md[p][1-a] for p in cross)
            out.update(token('R', p, 2-a) for p in cross if md[p][1-a] == cbest)
            COUNTS['switch_offered'] += 1
        if same:
            out.update(token('R', p, a+1) for p in same if md[p][a] == best)
            COUNTS['C1_same'] += 1
            continue
        forward = list(r)
        forward[c] += direction
        forward = tuple(forward)
        c2 = abs(b[c]-r[c]) > 1 and adjacent(forward, b)
        along = [p for p in moves if p[c] == r[c]]
        if c2 or adjacent(r, b):
            destination = list(r)
            destination[d] = 7 if b[d] <= 3 else 0
            destination = tuple(destination)
            assert destination in along
            out.add(token('R', destination, a+1))
            COUNTS['C2' if c2 else 'C3'] += 1
            continue
        if k[d] == b[d] and abs(k[c]-b[c]) == 2:
            destination = list(r)
            destination[c] = b[c]
            destination = tuple(destination)
            assert destination in moves
            out.add(token('R', destination, a+1))
            COUNTS['C4'] += 1
            continue
        assert abs(b[c]-r[c]) == 1, ('knight target absent', k, r, b, a)
        target = list(r)
        target[c] -= direction
        target[d] = b[d] + (1 if b[d] <= 3 else -1)
        target = tuple(target)
        if k != target:
            p = tuple(k[j] + sign(target[j]-k[j]) for j in (0, 1))
            assert p not in (r, b) and not adjacent(p, b)
            assert (p[c]-r[c]) * direction < 0
            assert not adjacent(r, b) or adjacent(r, p)
            out.add(token('K', p, a+1))
            COUNTS['C5'] += 1
        else:
            between = min(r[d], b[d]) < k[d] < max(r[d], b[d])
            if between:
                along = [p for p in along if sign(p[d]-b[d]) == sign(k[d]-b[d])]
            far = max(abs(p[d]-b[d]) for p in along)
            wait = [p for p in along if abs(p[d]-b[d]) == far]
            assert all(safe(p) for p in wait)
            out.update(token('R', p, a+1) for p in wait)
            COUNTS['C6'] += 1
    return out


def verify_q1(k, r, b):
    c, d, inward = q1_shape(k, r, b)
    board = chess.Board(fen(k, r, b))
    destinations = []
    p = list(r)
    p[c] += 2*inward
    destinations.append(tuple(p))
    p[c] -= inward
    destinations.append(tuple(p))
    p[d] = b[d]
    destinations.append(tuple(p))
    for i, destination in enumerate(destinations):
        origin = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        if i == 2:
            # Q1's words "black king's line, at the edge" could also mean
            # the edge shared by both kings. Check that alternative literally.
            alternative = [chess.square_file(origin), chess.square_rank(origin)]
            alternative[c] = b[c]
            other = chess.Move(origin, chess.parse_square(name(alternative)))
            if other in board.legal_moves:
                probe = board.copy()
                probe.push(other)
                assert not probe.is_checkmate()
                COUNTS['Q1_final_other_edge_legal_but_not_mate'] += 1
        mv = chess.Move(origin, chess.parse_square(name(destination)))
        assert mv in board.legal_moves, ('Q1 illegal', board.fen(), mv)
        board.push(mv)
        replies = list(board.legal_moves)
        assert len(replies) == (0 if i == 2 else 1)
        if i < 2:
            board.push(replies[0])
        else:
            assert board.is_checkmate()
    COUNTS['Q1_python_chess_mates'] += 1


def main():
    batches = [[], [], []]
    for k in SQUARES:
        for b in SQUARES:
            if k == b or adjacent(k, b):
                continue
            for r in SQUARES:
                if r in (k, b) or checked(k, r, b):
                    continue
                COUNTS['legal_positions'] += 1
                if q1_shape(k, r, b):
                    verify_q1(k, r, b)
                    continue
                cg = depths(k, r, b)
                moves = rook_moves(k, r, b)
                md = {p: depths(k, p, b) for p in moves}
                f = fen(k, r, b)
                for hold in range(3):
                    if hold and cg[hold-1] is None:
                        continue
                    want = expected(k, r, b, hold, cg, moves, md)
                    assert want, ('no written move', f, hold)
                    batches[hold].append((f, want))
    print('Independent rule sets generated; all target/legality assertions passed.', flush=True)
    mismatches = []
    total_diff = 0
    for hold, batch in enumerate(batches):
        p = subprocess.run([str(BIN), 'stateful-acts', str(hold)],
                           input='\n'.join(f for f, _ in batch)+'\n',
                           text=True, capture_output=True, cwd=REPO, check=True)
        lines = p.stdout.splitlines()
        assert len(lines) == len(batch)
        for (f, want), line in zip(batch, lines):
            assert line.startswith(f+' |')
            actual = set(line.rsplit('|', 1)[1].split())
            if actual != want:
                total_diff += 1
                if len(mismatches) < 8:
                    mismatches.append({'fen': f, 'hold': hold, 'expected': sorted(want), 'actual': sorted(actual)})
        COUNTS['compared_states'] += len(batch)
        print(f'Compared hold {hold}: {len(batch)} states', flush=True)
    print(json.dumps({'counts': dict(COUNTS), 'differences': total_diff, 'examples': mismatches}, indent=2))
    assert total_diff == 0


if __name__ == '__main__':
    main()
