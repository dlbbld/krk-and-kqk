#!/usr/bin/env python3
"""Current check of the KQK knight follow, from the method text alone.

The model below is written from docs/methods/kqk-knight-follow-method.md: its
definitions, phase entries, rules and continuations. It does not import the
controller or any older model. The checker exports the controller's complete
graph and walks it from every legal start together with the model's own
continuation memory. In every reached pair it requires the same rule and the
same set of White moves, and it follows every legal Black reply.

This is an alignment check between the controller and an independent reading
of the current text. It is not a blinded independent review and does not
measure human usability. The band-era comparison in kqk_current_rule_check.py
is historical.

Usage: kqk_knight_document_model.py [--binary-dir DIR] [--output PATH]
"""
# Cage predicates retain the existing valid-cage meaning after the
# 2026-10-31 terminology refinement; broad geometry does not add candidates.

import argparse
from collections import Counter, defaultdict, deque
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
DOCUMENT = ROOT / "docs/methods/kqk-knight-follow-method.md"

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)
# Finishing table: corner -> [(cage lock square, support mating square)].
TABLE = {
    chess.A8: [(chess.D7, chess.C6), (chess.B5, chess.C6)],
    chess.H8: [(chess.E7, chess.F6), (chess.G5, chess.F6)],
    chess.A1: [(chess.D2, chess.C3), (chess.B4, chess.C3)],
    chess.H1: [(chess.E2, chess.F3), (chess.G4, chess.F3)],
}


def support_square(corner):
    """Support mating square: two diagonal steps from the quarter cage corner."""
    return chess.square(f(corner) + (2 if f(corner) == 0 else -2),
                        r(corner) + (2 if r(corner) == 0 else -2))


def f(s):
    return chess.square_file(s)


def r(s):
    return chess.square_rank(s)


def dist(a, b):
    return chess.square_distance(a, b)


def knight(a, b):
    return sorted((abs(f(a) - f(b)), abs(r(a) - r(b)))) == [1, 2]


def on_edge(s):
    return f(s) in (0, 7) or r(s) in (0, 7)


def guarded(k, s):
    """Square guarded by our king: a square next to our king."""
    return dist(k, s) == 1


def unattacked(b, s):
    """Not attacked by the black king."""
    return dist(b, s) > 1


class Cage:
    """Valid quarter cage: the block from the queen to a corner, with Black's
    king inside off the queen's lines, our king outside, and the queen neither
    diagonally next to the block's corner nor a knight's move from it."""

    def __init__(self, k, q, b):
        self.ok = False
        if f(b) == f(q) or r(b) == r(q):
            return
        cf = 0 if f(b) < f(q) else 7
        cr = 0 if r(b) < r(q) else 7
        self.corner = chess.square(cf, cr)
        self.files = range(min(cf, f(q)), max(cf, f(q)) + 1)
        self.ranks = range(min(cr, r(q)), max(cr, r(q)) + 1)
        self.interior_files, self.interior_ranks = abs(cf - f(q)), abs(cr - r(q))
        if self.contains(k) or knight(q, self.corner) or q == diagonal_neighbour(self.corner):
            return
        self.q = q
        self.ok = True

    def contains(self, s):
        return f(s) in self.files and r(s) in self.ranks

    def one_line(self):
        return self.interior_files == 1 or self.interior_ranks == 1

    def lock(self):
        """Cage lock square of a one-line cage: the corner's lock square on the
        queen's rank (one-rank cage) or file (one-file cage)."""
        found = []
        for lock, _ in TABLE[self.corner]:
            if self.interior_ranks == 1 and r(lock) == r(self.q):
                found.append(lock)
            if self.interior_files == 1 and f(lock) == f(self.q):
                found.append(lock)
        return found[0] if len(set(found)) == 1 else None


def diagonal_neighbour(corner):
    """The square diagonally next to a board corner."""
    return chess.square(f(corner) + (1 if f(corner) == 0 else -1),
                        r(corner) + (1 if r(corner) == 0 else -1))


def cage(k, q, b):
    c = Cage(k, q, b)
    return c if c.ok else None


def final_cage(k, q, b):
    """A quarter cage with our queen on a cage lock square of its corner."""
    c = cage(k, q, b)
    return c if c and q in [lock for lock, _ in TABLE[c.corner]] else None


def board(k, q, b):
    bd = chess.Board(None)
    bd.set_piece_at(k, chess.Piece(chess.KING, chess.WHITE))
    bd.set_piece_at(q, chess.Piece(chess.QUEEN, chess.WHITE))
    bd.set_piece_at(b, chess.Piece(chess.KING, chess.BLACK))
    bd.turn = chess.WHITE
    return bd


def queen_moves(k, q, b):
    return [m for m in board(k, q, b).legal_moves if m.from_square == q]


def king_moves(k, q, b):
    return [m for m in board(k, q, b).legal_moves if m.from_square == k]


def on_edge(s):
    """Rank 1, rank 8, the a-file or the h-file."""
    return r(s) in (0, 7) or f(s) in (0, 7)


def bordering_edges(corner):
    return [("rank", r(corner)), ("file", f(corner))]


# ---------------------------------------------------------------- the rules
# Each rule returns None when its condition is false, else (moves, next memory)
# where next memory is a function of the position after White's move.

def corner_mate_moves(k, q, b):
    """Phase zero's entry: Black's king in a corner, our king guards the square
    diagonally next to that corner, and the queen can move to that square."""
    if b not in CORNERS or not guarded(k, diagonal_neighbour(b)):
        return []
    return [m.uci() for m in queen_moves(k, q, b) if m.to_square == diagonal_neighbour(b)]


def entry(phase, k, q, b):
    if phase == "0":
        return bool(corner_mate_moves(k, q, b))
    if phase == "1":
        return cage(k, q, b) is None
    if phase == "2":
        return (cage(k, q, b) is not None and final_cage(k, q, b) is None
                and not knight(q, b))
    if phase == "3":
        return final_cage(k, q, b) is None
    if phase == "4":
        return final_cage(k, q, b) is not None
    raise ValueError(phase)


PHASES = ["0", "1", "2", "3", "4"]  # phase zero returned 2026-11-25 as the corner mate
# Stable identifiers (tools/rule_labels.py): 4.1 Mate is M2; the king's walk
# 4.2, 4.3 and 4.4 is M1, M3 and M4.
FIRST_RULE = {"0": "Z1", "1": "C1", "2": "A1", "3": "F1", "4": "M2"}
SCAN = {
    "Z1": ["Z1"],
    "C1": ["C1", "C2", "C3", "C4"],
    "A1": ["A1", "A2"],
    "F1": ["F1", "F2", "F3", "F4", "F5"],
    "M2": ["M2", "M1", "M3", "M4"],
}


def rule(name, k, q, b):
    """Return (moves, continuation) or None. A continuation is a memory value,
    or a callable taking the position after White's move."""
    if name == "Z1":
        return corner_mate_moves(k, q, b), "end"
    if name == "C1":
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if (guarded(k, m.to_square) or unattacked(b, m.to_square))
                 and cage(k, m.to_square, b)]
        return (moves, "proceed2") if moves else None
    if name == "C2":
        # 1.2: the queen is off the edge; any edge square that Black's king
        # does not attack, including a corner.
        if on_edge(q):
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if on_edge(m.to_square) and unattacked(b, m.to_square)]
        return moves, "C2then"
    if name in ("C3", "C4"):
        # 1.3: the queen is not in a corner. 1.4: another corner.
        if name == "C3" and q in CORNERS:
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if m.to_square in CORNERS and unattacked(b, m.to_square)]
        return moves, "C1"
    if name == "A1":
        # 2.1: a square at knight distance, keeping a valid quarter cage with
        # the same quarter cage corner.
        here = cage(k, q, b)
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if knight(m.to_square, b) and (c := cage(k, m.to_square, b))
                 and c.corner == here.corner]
        return (moves, "proceed3") if moves else None
    if name == "A2":
        # 2.2: a rank or file next to that of Black's king, on a square guarded
        # by our king or not attacked by Black's king.
        here = cage(k, q, b)
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if (abs(r(m.to_square) - r(b)) == 1 or abs(f(m.to_square) - f(b)) == 1)
                 and (guarded(k, m.to_square) or unattacked(b, m.to_square))
                 and (c := cage(k, m.to_square, b)) and c.corner == here.corner]
        return moves, "A2then"
    if name == "F1":
        if b not in CORNERS:
            return None
        locks = [lock for lock, _ in TABLE[b]]
        return [m.uci() for m in queen_moves(k, q, b) if m.to_square in locks], "M2"
    if name in ("F2", "F3"):
        coordinate = r if name == "F2" else f
        along = f if name == "F2" else r
        if coordinate(q) not in (0, 7) or not knight(q, b):
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if along(m.to_square) == along(q) and knight(m.to_square, b)]
        return moves, "F1"
    if name == "F4":
        # 3.4 Follow: also if the queen is already at knight distance.
        here = cage(k, q, b)
        if here is None:
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if knight(m.to_square, b) and (c := cage(k, m.to_square, b))
                 and c.corner == here.corner]
        return (moves, ("M2-if-final", "F1")) if moves else None
    if name == "F5":
        here = cage(k, q, b)
        return [m.uci() for m in king_moves(k, q, b) if not here.contains(m.to_square)], "F1"
    if name in ("M2", "M1", "M3", "M4"):
        here = final_cage(k, q, b)
        support = support_square(here.corner)
        assert support == dict(TABLE[here.corner])[q], 'definition and table differ'
        kf, kr = f(k), r(k)
        sf, sr = f(support), r(support)
        towards = chess.square(kf + (sf > kf) - (sf < kf), kr + (sr > kr) - (sr < kr))
        if name == "M2":
            # 4.1: our king is on the support mating square.
            if k != support:
                return None
            mating = chess.square(f(here.corner) + (1 if f(here.corner) == 0 else -1),
                                  r(here.corner) + (1 if r(here.corner) == 0 else -1))
            return [m.uci() for m in queen_moves(k, q, b) if m.to_square == mating], "end"
        if name == "M1":
            # 4.2: one square along the shared rank or file.
            if kf != sf and kr != sr:
                return None
            destinations = {towards}
        elif name == "M3":
            # 4.3: on the edge and diagonally next to the queen; one square
            # straight off that edge. Marked as allowing exactly one move.
            if not (on_edge(k) and abs(kf - f(q)) == 1 and abs(kr - r(q)) == 1):
                return None
            off = ([chess.square(kf, 1)] if kr == 0 else []) + ([chess.square(kf, 6)] if kr == 7 else []) \
                + ([chess.square(1, kr)] if kf == 0 else []) + ([chess.square(6, kr)] if kf == 7 else [])
            destinations = set(off) if len(off) == 1 else set()
        else:
            # 4.4: one square diagonally, closer to the square's rank and file.
            destinations = {towards}
        return [m.uci() for m in king_moves(k, q, b) if m.to_square in destinations], "M2"
    raise ValueError(name)


def enter(phases, k, q, b):
    """Check the listed phases' entries in order; return the first rule."""
    for phase in phases:
        if entry(phase, k, q, b):
            return FIRST_RULE[phase]
    return None


def start_rule(memory, k, q, b):
    """Where the scan starts, given the remembered continuation."""
    if memory == "start":
        return enter(PHASES, k, q, b)
    if memory == "proceed2":
        return enter(["2", "3", "4"], k, q, b)
    if memory == "proceed3":
        return enter(["3", "4"], k, q, b)
    if memory == "C2then":
        return enter(["2", "3", "4"], k, q, b) if cage(k, q, b) else "C1"
    if memory == "A2then":
        # After any Black move: phase three if the queen is at knight distance,
        # otherwise 2.1 without rechecking phase two's entry condition.
        return enter(["3", "4"], k, q, b) if knight(q, b) else "A1"
    return memory


def decide(memory, k, q, b):
    first = start_rule(memory, k, q, b)
    if first is None:
        return None, [], None
    names = SCAN[first] if first in SCAN else SCAN[next(s for s in SCAN if first in SCAN[s])]
    names = names[names.index(first):]
    for name in names:
        result = rule(name, k, q, b)
        if result is None:
            continue
        moves, continuation = result
        if moves:
            return name, sorted(moves), continuation
        # A true condition without a move is a gap; report it as such.
        return name, [], continuation
    return "gap", [], None


def after_white(continuation, k, q, b):
    if isinstance(continuation, tuple):
        on_final, otherwise = continuation
        return "M2" if final_cage(k, q, b) else otherwise
    return continuation


def load_graph(binary):
    out = subprocess.run([str(binary), "--knight-follow", "graph"], check=True,
                         capture_output=True, text=True).stdout
    lines = out.splitlines()
    source = lines[0].split("\t")[1]
    nodes, edges, roots = {}, defaultdict(list), []
    for line in lines:
        p = line.split("\t")
        if p[0] == "node":
            nodes[p[1]] = p[5]
            if p[2] == "1":
                roots.append(p[1])
        elif p[0] == "edge":
            edges[p[1]].append((p[3], p[4], p[5], legacy("kqk-knight-follow", p[6].split()[0])))
    return source, nodes, edges, roots, hashlib.sha256(out.encode()).hexdigest()


def squares(fen):
    bd = chess.Board(fen)
    return (bd.king(chess.WHITE), next(iter(bd.pieces(chess.QUEEN, chess.WHITE))),
            bd.king(chess.BLACK))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--binary-dir", type=Path, default=ROOT / "target/release")
    ap.add_argument("--output", type=Path, default=ROOT / "target/kqk-knight-document-model.json")
    args = ap.parse_args()
    from method_tools import source_digest
    source, nodes, edges, roots, graph_hash = load_graph(args.binary_dir / "kqk_daniel")
    assert source == source_digest(), 'stale executable: rebuild the selected binary directory'
    seen, queue = set(), deque((node, "start") for node in roots)
    mismatches, examples, rules, gaps = 0, [], Counter(), 0
    while queue:
        node, memory = queue.popleft()
        if (node, memory) in seen:
            continue
        seen.add((node, memory))
        k, q, b = squares(nodes[node])
        name, moves, continuation = decide(memory, k, q, b)
        controller = edges[node]
        c_rules = {label for _, _, _, label in controller}
        c_moves = sorted({w for w, _, _, _ in controller})
        rules[name] += 1
        if name == "gap" or not moves:
            gaps += 1
        if {name} != c_rules or moves != c_moves:
            mismatches += 1
            if len(examples) < 10:
                examples.append({"fen": nodes[node], "memory": memory, "model": [name, moves],
                                 "controller": [sorted(c_rules), c_moves]})
            continue
        for white, black, target, _ in controller:
            if black == "-":
                continue
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            queue.append((target, after_white(continuation, nk, nq, b)))
    text = DOCUMENT.read_bytes().replace(b"\r\n", b"\n")
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {
        "source": source,
        "graph_sha256": graph_hash,
        "document_sha256_lf": hashlib.sha256(text).hexdigest(),
        "checker_sha256_lf": hashlib.sha256(checker).hexdigest(),
        "legal_starts": len(roots),
        "paired_states": len(seen),
        "decisions_by_rule": dict(sorted(rules.items())),
        "gaps": gaps,
        "mismatches": mismatches,
        "mismatch_examples": examples,
        "passed": mismatches == 0 and gaps == 0 and len(roots) == 144508,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "mismatch_examples"}, indent=1))
    for e in examples[:5]:
        print("mismatch:", e)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
