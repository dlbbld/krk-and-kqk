"""Current quarter-board rules interpreted directly in board coordinates.

Build review/quarter_instruction_audit.rs as target/release/quarter_instruction_audit.
Run this with the project's Python environment. No production selector helpers
are used by the reference interpretation or the independent move generator.
Optionally pass --failures FILE to replay every failing witness in python-chess.
"""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import krk_graph as G


@lru_cache(None)
def bounded_mate_moves(k, r, b, n):
    choices = []
    for nk, nr in G.white_moves(k, r, b):
        replies = G.black_replies(nk, nr, b)
        if not replies:
            won = G.rook_hits(nr, b, nk)
        else:
            won = n > 1 and all(cr is not None and bounded_mate_moves(ck, cr, cb, n-1)
                               for ck, cr, cb in replies)
        if won:
            choices.append((nk, nr))
    return tuple(choices)


def corner_task_moves(k, r, b):
    for n in (1, 2, 3):
        moves = bounded_mate_moves(k, r, b, n)
        if moves:
            return set(moves)
    raise AssertionError((k, r, b, "corner task has no three-move mate"))


def distance(a, b):
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8))


def manhattan(a, b):
    return abs(a % 8 - b % 8) + abs(a // 8 - b // 8)


def quick_geometry(k, b):
    for cx, cy in [(0, 0), (7, 0), (0, 7), (7, 7)]:
        dx, dy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
        black = ((b % 8-cx)*dx, (b // 8-cy)*dy)
        king = ((k % 8-cx)*dx, (k // 8-cy)*dy)
        if ((black == (0, 0) and max(king) == 2)
                or (black == (1, 0) and king in [(1, 2), (2, 2)])
                or (black == (0, 1) and king in [(2, 1), (2, 2)])):
            return True
    return False


def rectangle(s, r, b):
    rx, ry = G.fxy(r)
    bx, by = G.fxy(b)
    if rx == bx or ry == by:
        return False
    x, y = G.fxy(s)
    return ((x <= rx if bx < rx else x >= rx)
            and (y <= ry if by < ry else y >= ry))


def cage(k, r, b):
    rx, ry = G.fxy(r)
    bx, by = G.fxy(b)
    if rx == bx or ry == by or rectangle(k, r, b):
        return None
    return (rx if bx < rx else 7-rx) * (ry if by < ry else 7-ry)


def smallest(choices, b):
    size = min(cage(k, r, b) for k, r in choices)
    return {m for m in choices if cage(*m, b) == size}


def finish(k, r, b, legal):
    # Write each corner and both cage axes directly, without Rust's transforms.
    for x, y in [(0, 0), (7, 0), (0, 7), (7, 7)]:
        dx, dy = (1 if x == 0 else -1), (1 if y == 0 else -1)
        for rank in [True, False]:
            def square(a, z):
                if not rank:
                    a, z = z, a
                return x + a*dx + 8*(y + z*dy)
            if k != square(1, 2):
                continue
            if r == square(2, 1) and b in (square(0, 0), square(1, 0)):
                mate = b == square(0, 0)
            elif r == square(2, 2) and b == square(0, 0):
                mate = True
            else:
                continue
            move = (k, square(2, 0 if mate else 2))
            return ("FR" if rank else "FF") + ("1" if mate else "2"), {move} & legal
    return None


def reference(k, r, b):
    legal = set(G.white_moves(k, r, b))
    rook = {m for m in legal if m[0] == k}
    king = {m for m in legal if m[1] == r}
    protected_rook = {m for m in rook if G.adjacent(*m)}
    protected_king = {m for m in king if G.adjacent(*m)}
    if not G.adjacent(k, r):
        if b % 8 in (0, 7) and b // 8 in (0, 7) and manhattan(k, b) == 2 and distance(k, b) == 2:
            return "CC", corner_task_moves(k, r, b)
        if protected_rook:
            boxes = {m for m in protected_rook if cage(*m, b) is not None}
            return "C1", smallest(boxes, b) if boxes else protected_rook
        protected_targets = [s for s in range(64) if G.adjacent(k, s) and s != b]
        preparations = set()
        for _, via in rook:
            if G.adjacent(via, b):
                continue
            for target in protected_targets:
                # Require a turn and an unobstructed second segment, independent
                # of how production discovers the protected target.
                turn = ((via % 8 == r % 8 and target // 8 == via // 8 and target != via)
                        or (via // 8 == r // 8 and target % 8 == via % 8 and target != via))
                black_blocks = ((via // 8 == b // 8 == target // 8 and
                                 min(via % 8, target % 8) < b % 8 < max(via % 8, target % 8))
                                or (via % 8 == b % 8 == target % 8 and
                                    min(via // 8, target // 8) < b // 8 < max(via // 8, target // 8)))
                if (turn and G.rook_hits(via, target, k)
                        and not black_blocks):
                    preparations.add((k, via))
        return "C2", preparations
    final = finish(k, r, b, legal)
    if final:
        return final
    size = cage(k, r, b)
    if size is None:
        if b % 8 in (0, 7) and b // 8 in (0, 7) and manhattan(k, b) == 2 and distance(k, b) == 2:
            return "BC", corner_task_moves(k, r, b)
        boxes = {m for m in protected_rook if cage(*m, b) is not None}
        if boxes:
            return "B1", boxes
        boxes = {m for m in protected_king if cage(*m, b) is not None}
        if boxes:
            return "B2", smallest(boxes, b)
        return "B3", {m for m in rook if
                      (k // 8 == r // 8 and m[1] % 8 == r % 8 and abs(m[1]-r) == 8)
                      or (k % 8 == r % 8 and m[1] // 8 == r // 8 and abs(m[1]-r) == 1)}
    rx, ry = G.fxy(r)
    bx, by = G.fxy(b)
    width, height = (rx if bx < rx else 7-rx), (ry if by < ry else 7-ry)
    if width > 1 and height > 1:
        shrinks = {m for m in protected_rook if cage(*m, b) is not None and cage(*m, b) < size}
        if shrinks:
            return "R1", shrinks
        targets = [r + (8 if by > ry else -8), r + (1 if bx > rx else -1)]
        nearest = min(distance(k, t) for t in targets)
        result = set()
        for target in targets:
            if distance(k, target) != nearest:
                continue
            if abs(k % 8-target % 8) == abs(k // 8-target // 8) == 1 and G.adjacent(target, b):
                result.update(m for m in protected_king if manhattan(k, m[0]) == manhattan(m[0], target) == 1)
            elif protected_king:
                best = min(distance(m[0], target) for m in protected_king)
                result.update(m for m in protected_king if distance(m[0], target) == best)
        return "R2", result
    rank = height == 1
    axis = 0 if rank else 1
    direction = 1 if (bx if rank else by) > (rx if rank else ry) else -1
    shrinks = set()
    for move in protected_rook:
        p = G.fxy(move[1])
        q = (rx, ry)
        black = (bx, by)
        a = cage(*move, b)
        if (p[1-axis] == q[1-axis] and (p[axis]-q[axis])*direction > 0
                and (black[axis]-p[axis])*direction > 0 and a is not None and 2 <= a < size):
            shrinks.add(move)
    prefix = "PR" if rank else "PF"
    if shrinks:
        return prefix+"1", smallest(shrinks, b)
    cx, cy = (0 if bx < rx else 7), (0 if by < ry else 7)
    dx, dy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
    target = cx + dx*(1 if rank else 2) + 8*(cy + dy*(2 if rank else 1))
    if k == target:
        return prefix+"2", set()
    candidates = {m for m in protected_king if not rectangle(m[0], r, b)}
    best = min((distance(m[0], target) for m in candidates), default=None)
    return prefix+"2", {m for m in candidates if distance(m[0], target) == best}


def check_set(k, r, b, rule, allowed):
    expected_rule, expected = reference(k, r, b)
    assert (rule, allowed) == (expected_rule, expected), (G.fen_of(k, r, b), rule, allowed, expected_rule, expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--failures", type=Path)
    parser.add_argument("--expected-failures", type=int)
    args = parser.parse_args()
    binary = ROOT / "target/release/quarter_instruction_audit"
    run = subprocess.run([str(binary), "--export"], text=True, capture_output=True, check=True)
    actual = {}
    rule_counts = Counter()
    for row in run.stdout.splitlines():
        fields = row.split(maxsplit=5)
        i, k, r, b = map(int, fields[:4])
        rule = fields[4]
        allowed = {tuple(map(int, pair.split(":"))) for pair in fields[5].split(",")} if len(fields) == 6 else set()
        assert i not in actual
        check_set(k, r, b, rule, allowed)
        actual[i] = allowed
        rule_counts[rule] += 1
    assert set(actual) == set(G.roots()), "legal root populations differ"
    print(f"PASS independent instruction sets: {len(actual)} legal positions; {dict(sorted(rule_counts.items()))}", flush=True)
    # Negative controls: legality alone must not accept a missing permitted
    # choice, and a checker must not accept an added choice or a wrong label.
    controls = 0
    for desired in ["B1", "C2", "R1", "R2"]:
        for i, choices in actual.items():
            k, r, b = i//4096, (i//64)%64, i%64
            rule, expected = reference(k, r, b)
            if rule != desired or len(expected) < 2:
                continue
            for label, mutated in [(rule, choices-{min(choices)}),
                                   (rule, choices | {(k, r)}),
                                   ("FAKE", choices)]:
                try:
                    check_set(k, r, b, label, mutated)
                except AssertionError:
                    controls += 1
                else:
                    raise AssertionError("a deliberately corrupted allowed set passed")
            break
    assert controls == 12
    print("PASS 12 corrupted-set controls: dropped choices, added non-moves and forged rule labels rejected", flush=True)
    single_cages = 0
    single_incoming = 0
    for i, choices in actual.items():
        k, r, b = i//4096, (i//64)%64, i%64
        if G.adjacent(k, r) and cage(k, r, b) == 1:
            single_cages += 1
            assert quick_geometry(k, b)
        for nk, nr in choices:
            # A one-square rectangle requires the rook one step from both edges.
            if nr % 8 not in (1, 6) or nr // 8 not in (1, 6) or not G.adjacent(nk, nr):
                continue
            for _, remaining_rook, d in G.black_replies(nk, nr, b):
                if remaining_rook is not None and cage(nk, nr, d) == 1:
                    single_incoming += 1
    assert single_cages == 20 and single_incoming == 0
    print("PASS single-square-cage boundary: 20 connected starts, all Quick; no allowed ordinary transition after Black enters one", flush=True)
    if args.failures:
        failures = Counter()
        ending_rules = Counter()
        quick_endings = 0
        edge_corner_endings = 0
        count = 0
        for row in args.failures.read_text().splitlines():
            fen, text, why = map(str.strip, row.split("|"))
            board = chess.Board(fen)
            assert board.is_valid() and board.turn == chess.WHITE
            assert not quick_geometry(board.king(chess.WHITE), board.king(chess.BLACK))
            for uci in text.split():
                move = chess.Move.from_uci(uci)
                assert move in board.legal_moves, (fen, uci, board.fen())
                if board.turn == chess.WHITE:
                    k, r, b = board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)
                    pair = (move.to_square if move.from_square == k else k,
                            move.to_square if move.from_square == r else r)
                    assert pair in actual[k*4096+r*64+b], (fen, uci, "not an allowed instruction move")
                    last_rule = reference(k, r, b)[0]
                    last_quick = quick_geometry(k, b)
                    last_edge_corner = (b % 8 in (0, 7) and b // 8 in (0, 7)
                                        and manhattan(k, b) == distance(k, b) == 2)
                board.push(move)
            assert why == "stalemate" and board.is_stalemate(), (fen, why, board.fen())
            failures[why] += 1
            ending_rules[last_rule] += 1
            quick_endings += last_quick
            edge_corner_endings += last_edge_corner
            count += 1
        if args.expected_failures is not None:
            assert count == args.expected_failures
        print(f"PASS python-chess failure replay: {dict(failures)}; terminal instructions {dict(sorted(ending_rules.items()))}; {quick_endings} terminal moves start from Quick geometry reached during play", flush=True)
        print(f"Remaining witnesses with Black in a corner and our king two squares along an edge: {edge_corner_endings}/{count}", flush=True)


if __name__ == "__main__":
    main()
