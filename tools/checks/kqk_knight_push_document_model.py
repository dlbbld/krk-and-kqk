#!/usr/bin/env python3
"""Current check of the KQK knight push, from the method text alone.

The model describes docs/methods/kqk-knight-push-method.md as of the
five-phase method: C1-C3, A1, the rank/file selection with FR1-FR5 and
FF1-FF5, phase four's L1-L4 and phase five's M1-M2 (public 1.1 ... 5.2),
with each rule's written continuation. It was written
from the text and does not import the controller. The checker exports the
controller's complete graph and walks it from every legal start together
with the model's own continuation memory. In every reached pair it requires
the same set of (rule, White move) choices, and it follows every legal
Black reply. Where equal spans permit either direction, both directions'
choices are expected.

The same author wrote this model and the controller, so this is an alignment
check, not a blinded independent review. It does not measure human usability.

Usage: kqk_knight_push_document_model.py [--binary-dir DIR] [--output PATH]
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
from method_tools import checked_graph_source

ROOT = Path(__file__).resolve().parents[2]
DOCUMENT = ROOT / "docs/methods/kqk-knight-push-method.md"

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)
# Finishing table: corner -> [(cage lock square, support mating square)].
TABLE = {
    chess.A8: [(chess.D7, chess.B6), (chess.B5, chess.C7)],
    chess.H8: [(chess.E7, chess.G6), (chess.G5, chess.F7)],
    chess.A1: [(chess.D2, chess.B3), (chess.B4, chess.C2)],
    chess.H1: [(chess.E2, chess.G3), (chess.G4, chess.F2)],
}


def f(s):
    return chess.square_file(s)


def r(s):
    return chess.square_rank(s)


def dist(a, b):
    return chess.square_distance(a, b)


def knight(a, b):
    return sorted((abs(f(a) - f(b)), abs(r(a) - r(b)))) == [1, 2]


def guarded(k, s):
    """Square guarded by our king: a square next to our king."""
    return dist(k, s) == 1


def unattacked(b, s):
    """Not attacked by the black king."""
    return dist(b, s) > 1


class Cage:
    """Quarter cage: the block from the queen to a corner, with Black's
    king inside off the queen's lines, our king outside, and the queen not a
    knight's move from the block's corner."""

    def __init__(self, k, q, b):
        self.ok = False
        if f(b) == f(q) or r(b) == r(q):
            return
        cf = 0 if f(b) < f(q) else 7
        cr = 0 if r(b) < r(q) else 7
        self.corner = chess.square(cf, cr)
        self.files = range(min(cf, f(q)), max(cf, f(q)) + 1)
        self.ranks = range(min(cr, r(q)), max(cr, r(q)) + 1)
        if self.contains(k) or knight(q, self.corner):
            return
        self.q = q
        self.ok = True

    def contains(self, s):
        return f(s) in self.files and r(s) in self.ranks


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


def empty_edge_lines(k, b):
    lines = []
    for edge in (0, 7):
        if r(k) != edge and r(b) != edge:
            lines.append(("rank", edge))
        if f(k) != edge and f(b) != edge:
            lines.append(("file", edge))
    return lines


def on_line(s, line):
    kind, n = line
    return (r(s) if kind == "rank" else f(s)) == n


# ---------------------------------------------------------------- the rules
# A rule returns None when it supplies no candidate, else (moves, continuation).
# A continuation is a memory value, or a callable taking the position after
# White's move. Memory values: "start", "proceed2", "proceed3", "C1then",
# "C2then", a rule name, "FR1|final"/"FF1|final" (M1 if there is a final cage
# after Black's move, otherwise L1) or "FR1|line"/"FF1|line" (L1 if there is a
# one-line quarter cage after Black's move, otherwise FR1/FF1). FR1/FF1
# reach knight distance; FR2/FF2 make the one-rank/one-file cage.


def spans(c, direction):
    """Number of ranks (rank play) or files (file play) the cage spans."""
    return len(c.ranks) if direction == "R" else len(c.files)


def one_line(c):
    """One-line quarter cage: its squares lie on exactly two ranks or files."""
    return len(c.ranks) == 2 or len(c.files) == 2


def line_lock(c, q):
    """Cage lock square of a one-line quarter cage and its support mating
    square: the corner's table row on the queen's rank (one-rank) or file (one-file)."""
    for lock, support in TABLE[c.corner]:
        if (len(c.ranks) == 2 and r(lock) == r(q)) or (len(c.files) == 2 and f(lock) == f(q)):
            return lock, support
    return None


def direction_cage(c, direction):
    """The one-rank quarter cage in rank play, one-file in file play."""
    return spans(c, direction) == 2


def waiting_move_target(c, q):
    """Of the diagonal squares next to the queen, the one opposite the one in the cage."""
    for df in (-1, 1):
        for dr in (-1, 1):
            fi, ri = f(q) + df, r(q) + dr
            if 0 <= fi < 8 and 0 <= ri < 8 and c.contains(chess.square(fi, ri)):
                fo, ro = f(q) - df, r(q) - dr
                return chess.square(fo, ro) if 0 <= fo < 8 and 0 <= ro < 8 else None
    return None


def safe(k, b, s):
    """A square guarded by our king or a square not attacked by Black."""
    return guarded(k, s) or unattacked(b, s)


def rule(name, k, q, b):
    if name == "C1":
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if safe(k, b, m.to_square) and cage(k, m.to_square, b)]
        return (moves, "C1then") if moves else None
    if name == "C2":
        lines = empty_edge_lines(k, b)
        if q in CORNERS or any(on_line(q, line) for line in lines):
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if any(on_line(m.to_square, line) for line in lines)
                 and unattacked(b, m.to_square)]
        return (moves, "C2then") if moves else None
    if name == "C3":
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if m.to_square in CORNERS and unattacked(b, m.to_square)]
        return (moves, "C1") if moves else None
    if name == "A1":
        here = cage(k, q, b)
        options = [(m, c) for m in queen_moves(k, q, b)
                   if safe(k, b, m.to_square) and (c := cage(k, m.to_square, b))
                   and c.corner == here.corner and size(c) < size(here)]
        if not options:
            return None
        smallest = min(size(c) for _, c in options)
        return [m.uci() for m, c in options if size(c) == smallest], "proceed3"
    direction, number = name[1], name[2:]
    if name[0] == "F" and direction in "RF":
        here = cage(k, q, b)
        if here is None:
            return None
        first = "F" + direction + "1"
        if number == "2":
            options = [(m, c) for m in queen_moves(k, q, b)
                       if dist(q, m.to_square) == 1 and safe(k, b, m.to_square)
                       and (c := cage(k, m.to_square, b)) and direction_cage(c, direction)]
            if not options:
                return None
            smallest = min(size(c) for _, c in options)
            return [m.uci() for m, c in options if size(c) == smallest], first + "|final"
        if number == "1":
            moves = [m.uci() for m in queen_moves(k, q, b)
                     if knight(m.to_square, b) and (c := cage(k, m.to_square, b))
                     and c.corner == here.corner
                     and spans(c, direction) <= spans(here, direction)]
            return (moves, lambda k2, q2, b2: "M1" if final_cage(k2, q2, b2) else first + "|line") \
                if moves else None
        if number == "3":
            edge = f(q) if direction == "R" else r(q)
            along = r if direction == "R" else f
            if edge not in (0, 7) or not knight(q, b):
                return None
            moves = [m.uci() for m in queen_moves(k, q, b)
                     if along(m.to_square) == along(q) and knight(m.to_square, b)]
            return (moves, first) if moves else None
        target = waiting_move_target(here, q)
        outside = [m for m in king_moves(k, q, b) if not here.contains(m.to_square)]
        if number == "4":
            if k == target:
                return None
            moves = [m.uci() for m in outside
                     if target is not None and dist(m.to_square, target) < dist(k, target)]
            return (moves, first) if moves else None
        if number == "5":
            moves = [m.uci() for m in outside if dist(m.to_square, q) == 1]
            return (moves, first) if moves else None
    if name[0] == "L":
        here = cage(k, q, b)
        if here is None or not one_line(here) or line_lock(here, q) is None:
            return None
        lock, support = line_lock(here, q)

        def keeps(to):
            c = cage(k, to, b)
            return c is not None and one_line(c) and c.corner == here.corner

        if name == "L1":
            # "... the square is guarded by our king or not attacked by Black,
            # and the move makes the final cage".
            moves = [m.uci() for m in queen_moves(k, q, b)
                     if m.to_square == lock and safe(k, b, lock) and final_cage(k, lock, b)]
            return (moves, "M1") if moves else None
        if name == "L2":
            # The line is the queen's rank for a one-rank cage, otherwise its file.
            on_the_line = (lambda s: r(s) == r(q)) if len(here.ranks) == 2 else (lambda s: f(s) == f(q))

            def same_corner(to):
                c = cage(k, to, b)
                return c is not None and c.corner == here.corner

            options = [m for m in queen_moves(k, q, b)
                       if on_the_line(m.to_square) and dist(m.to_square, lock) < dist(q, lock)
                       and same_corner(m.to_square) and safe(k, b, m.to_square)]
            if not options:
                return None
            best = min(dist(m.to_square, lock) for m in options)
            return [m.uci() for m in options if dist(m.to_square, lock) == best], "L1"
        outside = [m for m in king_moves(k, q, b) if not here.contains(m.to_square)]
        if name == "L3":
            if k == support or not outside:
                return None
            best = min(dist(m.to_square, support) for m in outside)
            return [m.uci() for m in outside if dist(m.to_square, support) == best], "L1"
        if name == "L4":
            moves = [m.uci() for m in outside if dist(m.to_square, support) == 1]
            return (moves, "L1") if moves else None
    if name == "M1":
        here = final_cage(k, q, b)
        support = dict(TABLE[here.corner])[q]
        if k == support:
            return None
        options = [m for m in king_moves(k, q, b) if not here.contains(m.to_square)]
        if not options:
            return None
        best = min(dist(m.to_square, support) for m in options)
        return [m.uci() for m in options if dist(m.to_square, support) == best], "M1"
    if name == "M2":
        here = final_cage(k, q, b)
        mating = chess.square(f(here.corner) + (1 if f(here.corner) == 0 else -1),
                              r(here.corner) + (1 if r(here.corner) == 0 else -1))
        moves = [m.uci() for m in queen_moves(k, q, b) if m.to_square == mating]
        return (moves, "end") if moves else None
    raise ValueError(name)


def size(c):
    return len(c.files) * len(c.ranks)


def shrink_possible(k, q, b):
    """Phase two's entry: a safe queen move makes a smaller cage with the same corner."""
    here = cage(k, q, b)
    return here is not None and any(
        safe(k, b, m.to_square) and (c := cage(k, m.to_square, b))
        and c.corner == here.corner and size(c) < size(here)
        for m in queen_moves(k, q, b))


def entry(phase, k, q, b):
    if phase == "1":
        return cage(k, q, b) is None
    if phase == "2":
        return shrink_possible(k, q, b)
    if phase == "3":
        # "no playing direction has been chosen" holds whenever phase three is entered.
        return cage(k, q, b) is not None and not one_line(cage(k, q, b))
    if phase == "4":
        c = cage(k, q, b)
        return c is not None and one_line(c) and final_cage(k, q, b) is None
    if phase == "5":
        return final_cage(k, q, b) is not None
    raise ValueError(phase)


PHASES = ["1", "2", "3", "4", "5"]
SCAN = {
    "1": ["C1", "C2", "C3"],
    "2": ["A1"],
    "R": ["FR1", "FR2", "FR3", "FR4", "FR5"],
    "F": ["FF1", "FF2", "FF3", "FF4", "FF5"],
    "4": ["L1", "L2", "L3", "L4"],
    "5": ["M1", "M2"],
}


def scan(names, k, q, b):
    """Check the rules in order and use the first one that supplies a candidate."""
    for name in names:
        result = rule(name, k, q, b)
        if result is not None:
            moves, continuation = result
            return [(name, move, continuation) for move in moves]
    return []


def from_rule(name, k, q, b):
    group = next(g for g, names in SCAN.items() if name in names)
    names = SCAN[group]
    return scan(names[names.index(name):], k, q, b)


def selection(k, q, b):
    """Phase three's selection: rank play, file play, or either when equal."""
    here = cage(k, q, b)
    ranks, files = len(here.ranks), len(here.files)
    choices = []
    if ranks <= files:
        choices += scan(SCAN["R"], k, q, b)
    if files <= ranks:
        choices += scan(SCAN["F"], k, q, b)
    return choices


def enter(phases, k, q, b):
    """Enter the first listed phase whose entry condition holds."""
    for phase in phases:
        if entry(phase, k, q, b):
            return selection(k, q, b) if phase == "3" else scan(SCAN[phase], k, q, b)
    return []


def decide(memory, k, q, b):
    """Every (rule, move, continuation) choice the text permits."""
    if memory == "start":
        return enter(PHASES, k, q, b)
    if memory == "proceed2":
        return enter(["2", "3", "4", "5"], k, q, b)
    if memory == "proceed3":
        return enter(["3", "4", "5"], k, q, b)
    if memory == "C1then":
        c = cage(k, q, b)
        return enter(["4", "5"] if c is not None and one_line(c) else ["2", "3", "4", "5"], k, q, b)
    if memory == "C2then":
        return enter(["2", "3", "4", "5"], k, q, b) if cage(k, q, b) else from_rule("C1", k, q, b)
    if memory.endswith("|final"):
        return from_rule("M1" if final_cage(k, q, b) else "L1", k, q, b)
    if memory.endswith("|line"):
        c = cage(k, q, b)
        return from_rule("L1" if c is not None and one_line(c) else memory[:3], k, q, b)
    return from_rule(memory, k, q, b)


def after_white(continuation, k, q, b):
    return continuation(k, q, b) if callable(continuation) else continuation


def load_graph(binary):
    out = subprocess.run([str(binary), "--knight-push", "graph"], check=True,
                         capture_output=True, text=True).stdout
    source = checked_graph_source(out, 'queen-push')
    lines = out.splitlines()
    nodes, edges, roots = {}, defaultdict(list), []
    for line in lines:
        p = line.split("\t")
        if p[0] == "node":
            nodes[p[1]] = p[5]
            if p[2] == "1":
                roots.append(p[1])
        elif p[0] == "edge":
            edges[p[1]].append((p[3], p[4], p[5], legacy("kqk-knight-push", p[6].split()[0])))
    return source, nodes, edges, roots, hashlib.sha256(out.encode()).hexdigest()


def squares(fen):
    bd = chess.Board(fen)
    return (bd.king(chess.WHITE), next(iter(bd.pieces(chess.QUEEN, chess.WHITE))),
            bd.king(chess.BLACK))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--binary-dir", type=Path, default=ROOT / "target/release")
    ap.add_argument("--output", type=Path, default=ROOT / "target/kqk-knight-push-document-model.json")
    args = ap.parse_args()
    source, nodes, edges, roots, graph_hash = load_graph(args.binary_dir / "kqk_daniel")
    seen, queue = set(), deque((node, "start") for node in roots)
    mismatches, examples, rules, gaps = 0, [], Counter(), 0
    while queue:
        node, memory = queue.popleft()
        if (node, memory) in seen:
            continue
        seen.add((node, memory))
        k, q, b = squares(nodes[node])
        choices = decide(memory, k, q, b)
        model = {(name, move) for name, move, _ in choices}
        controller = edges[node]
        c_pairs = {(label, white) for white, _, _, label in controller}
        for name in {name for name, _ in model}:
            rules[name] += 1
        if not choices:
            gaps += 1
        if model != c_pairs:
            mismatches += 1
            if len(examples) < 10:
                examples.append({"fen": nodes[node], "memory": memory,
                                 "model": sorted(model), "controller": sorted(c_pairs)})
            continue
        continuation = {(name, move): c for name, move, c in choices}
        for white, black, target, label in controller:
            if black == "-":
                continue
            move = chess.Move.from_uci(white)
            nk, nq = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            queue.append((target, after_white(continuation[(label, white)], nk, nq, b)))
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
