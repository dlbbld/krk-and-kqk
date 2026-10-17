"""KRK half-board phase one, read from the text, against the controller.

Daniel decided on 2026-10-15 that the cage is turn-dependent: with White to
move the geometric conditions are all; with Black to move, after our move, it
is a cage only if the black king cannot capture the rook. B1 reads "If the rook
can make a cage, move it to make the smallest rank cage or the smallest file
cage"; B2 and B3 lost their "No cage can be made" conditions, and B3 was split:
B3 for a rook not in a corner, B4 for a rook in a corner.

For every phase-one state of `krk_daniel --half graph` this checker computes
B1-B3 from that wording with python-chess legality and compares rule and move
set with the controller. As a negative control it applies the former wording,
where "a cage can be made" was geometric and B2/B3 required that no cage could
be made, and requires exactly the recorded states without any rule. It also
counts states where a king move, but no rook move, could make a cage: there
"If a cage can be made" without "the rook" would leave B1 without a move.

Usage: python tools/checks/krk_half_phase_one_check.py [--binary-dir DIR]
       [--output PATH]   (default target/krk-half-phase-one.json)
"""
import argparse
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path

import chess

ROOT = Path(__file__).resolve().parents[2]
FORMER_WORDING_DEAD_ENDS = 1828
KING_ONLY_CAGES = 1920  # why B1 says "If the rook can make a cage"
# Graph payload before the B3/B4 split (runtime source 75e2d951dee7d353),
# as recorded in explicit-continuations-body-symmetry-results.json.
PAYLOAD_BEFORE_SPLIT = "8ff78d178a04803d253386731404e1d0221e5362f672c5bd51d9795e38d3937b"
CORNERS = {chess.A1, chess.H1, chess.A8, chess.H8}


def separates(k, r, b, axis):
    """Depth of the geometric rank (axis 1) or file (axis 0) cage, or None."""
    c = (lambda s: s // 8) if axis else (lambda s: s % 8)
    if c(k) < c(r) < c(b):
        return 7 - c(r)
    if c(b) < c(r) < c(k):
        return c(r)
    return None


def adjacent(a, b):
    return a != b and chess.square_distance(a, b) == 1


def black_to_move_cage(k, r, b, axis):
    """The cage after our move: geometric, and the rook cannot be captured."""
    depth = separates(k, r, b, axis)
    if depth is None or (adjacent(r, b) and not adjacent(r, k)):
        return None
    return depth


def on_empty_edge(s, k, b):
    f, r = chess.square_file(s), chess.square_rank(s)
    return any((f == e and chess.square_file(k) != e and chess.square_file(b) != e)
               or (r == e and chess.square_rank(k) != e and chess.square_rank(b) != e)
               for e in (0, 7))


def phase_one(board, former=False):
    """(rule, sorted uci moves) from the text, or (None, []) if no rule applies."""
    k, b = board.king(chess.WHITE), board.king(chess.BLACK)
    r = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    rook = [m for m in board.legal_moves if m.from_square == r]
    cage_moves = []
    for axis in (1, 0):
        depths = {m: black_to_move_cage(k, m.to_square, b, axis) for m in rook}
        have = [d for d in depths.values() if d is not None]
        cage_moves += [m for m, d in depths.items() if have and d == min(have) and m not in cage_moves]
    if former:
        geometric = any(separates(k, m.to_square, b, a) is not None for m in rook for a in (0, 1))
        if geometric:  # B1 applies; its moves must be uncapturable cages
            return ("B1", sorted(m.uci() for m in cage_moves)) if cage_moves else (None, [])
    elif cage_moves:
        return "B1", sorted(m.uci() for m in cage_moves)
    if not on_empty_edge(r, k, b) and not (former and r in CORNERS):
        moves = [m for m in rook if on_empty_edge(m.to_square, k, b) and not adjacent(m.to_square, b)]
        return "B2", sorted(m.uci() for m in moves)
    moves = [m for m in rook if m.to_square in CORNERS and not adjacent(m.to_square, b)]
    if former or r not in CORNERS:
        return "B3", sorted(m.uci() for m in moves)
    return "B4", sorted(m.uci() for m in moves)


def king_only_cage(board):
    """No rook move makes a cage, but a king move would."""
    k, b = board.king(chess.WHITE), board.king(chess.BLACK)
    r = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    rook = any(black_to_move_cage(k, m.to_square, b, a) is not None
               for m in board.legal_moves if m.from_square == r for a in (0, 1))
    king = any(black_to_move_cage(m.to_square, r, b, a) is not None
               for m in board.legal_moves if m.from_square == k for a in (0, 1))
    return king and not rook


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--output", type=Path, default=ROOT / "target" / "krk-half-phase-one.json")
    args = parser.parse_args()
    graph = subprocess.run([str(args.binary_dir / "krk_daniel"), "--half", "graph"],
                           check=True, capture_output=True, text=True).stdout
    source, payload = graph.split("\n", 1)[0].split("\t")[1], graph.split("\n", 1)[1]
    relabelled = payload.replace("\tB4 Go to another corner", "\tB3 Go to a corner")
    same_graph = hashlib.sha256(relabelled.encode()).hexdigest() == PAYLOAD_BEFORE_SPLIT
    fens, played = {}, defaultdict(set)
    for line in graph.splitlines():
        p = line.split("\t")
        if p[0] == "node":
            fens[p[1]] = p[5]
        elif p[0] == "edge" and p[6].split()[0] in ("B1", "B2", "B3", "B4"):
            played[p[1]].add((p[6].split()[0], p[3]))
    mismatches, dead_ends, king_only, examples = 0, 0, 0, []
    result_king_example = None
    for node, moves in played.items():
        board = chess.Board(fens[node])
        rule, text = phase_one(board)
        actual = sorted(m for _, m in moves)
        if {(rule, m) for m in text} != moves:
            mismatches += 1
            if len(examples) < 5:
                examples.append({"fen": fens[node], "text": [rule, text], "controller": sorted(moves)})
        if phase_one(board, former=True)[0] is None:
            dead_ends += 1
        if king_only_cage(board):
            king_only += 1
            if king_only == 1:
                result_king_example = fens[node]
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {
        "checker_sha256_lf": hashlib.sha256(checker).hexdigest(),
        "source": source,
        "graph_payload_sha256": hashlib.sha256(payload.encode()).hexdigest(),
        "graph_equals_previous_with_B4_read_as_B3": same_graph,
        "phase_one_states": len(played),
        "rule_or_move_mismatches": mismatches,
        "mismatch_examples": examples,
        "former_wording_states_without_rule": dead_ends,
        "states_where_only_a_king_move_makes_a_cage": king_only,
        "king_only_example": result_king_example,
    }
    result["passed"] = (mismatches == 0 and dead_ends == FORMER_WORDING_DEAD_ENDS
                        and king_only == KING_ONLY_CAGES and same_graph)
    print(json.dumps(result, indent=1))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
