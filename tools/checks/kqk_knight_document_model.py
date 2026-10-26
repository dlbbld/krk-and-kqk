#!/usr/bin/env python3
"""Current check of the KQK knight approach, from the method text alone.

The model below is written from docs/methods/kqk-knight-approach-method.md: its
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
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
DOCUMENT = ROOT / "docs/methods/kqk-knight-approach-method.md"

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


def on_edge(s):
    return f(s) in (0, 7) or r(s) in (0, 7)


def guarded(k, s):
    """Square guarded by our king: a square next to our king."""
    return dist(k, s) == 1


def unattacked(b, s):
    """Not attacked by the black king."""
    return dist(b, s) > 1


class Cage:
    """Queen quarter cage: the block from the queen to a corner, with Black's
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
        self.interior_files, self.interior_ranks = abs(cf - f(q)), abs(cr - r(q))
        if self.contains(k) or knight(q, self.corner):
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


def cage(k, q, b):
    c = Cage(k, q, b)
    return c if c.ok else None


def final_cage(k, q, b):
    """A queen quarter cage with our queen on a cage lock square of its corner."""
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


def bordering_edges(corner):
    return [("rank", r(corner)), ("file", f(corner))]


# ---------------------------------------------------------------- the rules
# Each rule returns None when its condition is false, else (moves, next memory)
# where next memory is a function of the position after White's move.

def za1(k, q, b):
    bd = board(k, q, b)
    mates = []
    for m in bd.legal_moves:
        bd.push(m)
        if bd.is_checkmate():
            mates.append(m.uci())
        bd.pop()
    return mates


def zb1(k, q, b):
    inner = chess.square(f(b) + (1 if f(b) == 0 else -1), r(b) + (1 if r(b) == 0 else -1))
    return [m.uci() for m in queen_moves(k, q, b) if m.to_square == inner]


def entry(phase, k, q, b):
    if phase == "0A":
        if b not in CORNERS:
            return False
        return any(on_line(k, line) and on_line(b, line) and dist(k, b) == 2
                   for line in bordering_edges(b))
    if phase == "0B":
        if b not in CORNERS or not knight(q, b):
            return False
        inner = chess.square(f(b) + (1 if f(b) == 0 else -1), r(b) + (1 if r(b) == 0 else -1))
        return guarded(k, inner)
    if phase == "1":
        return cage(k, q, b) is None
    if phase == "2":
        return final_cage(k, q, b) is None and not knight(q, b)
    if phase == "3":
        return final_cage(k, q, b) is None
    if phase == "4":
        return final_cage(k, q, b) is not None
    raise ValueError(phase)


PHASES = ["0A", "0B", "1", "2", "3", "4"]
FIRST_RULE = {"0A": "ZA1", "0B": "ZB1", "1": "C1", "2": "K1", "3": "F1", "4": "M1"}
SCAN = {
    "C1": ["C1", "C2", "C3"],
    "K1": ["K1", "K2", "K3"],
    "F1": ["F1", "F2", "F3", "F4"],
    "M1": ["M1", "M2"],
    "ZA1": ["ZA1"],
    "ZB1": ["ZB1"],
}


def rule(name, k, q, b):
    """Return (moves, continuation) or None. A continuation is a memory value,
    or a callable taking the position after White's move."""
    if name == "ZA1":
        return za1(k, q, b), "end"
    if name == "ZB1":
        return zb1(k, q, b), "end"
    if name == "C1":
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if (guarded(k, m.to_square) or unattacked(b, m.to_square))
                 and cage(k, m.to_square, b)]
        return (moves, "proceed2") if moves else None
    if name == "C2":
        lines = empty_edge_lines(k, b)
        if q in CORNERS or any(on_line(q, line) for line in lines):
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if any(on_line(m.to_square, line) for line in lines)
                 and unattacked(b, m.to_square)]
        return moves, "C2then"
    if name == "C3":
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if m.to_square in CORNERS and unattacked(b, m.to_square)]
        return moves, "C1"
    if name == "K1":
        here = cage(k, q, b)
        if here is None:
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if knight(m.to_square, b) and (c := cage(k, m.to_square, b))
                 and c.corner == here.corner]
        return (moves, "proceed3") if moves else None
    if name == "K2":
        here = cage(k, q, b)
        if abs(r(b) - r(q)) == 1 or abs(f(b) - f(q)) == 1 or here is None:
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if (guarded(k, m.to_square) or unattacked(b, m.to_square))
                 and (c := cage(k, m.to_square, b)) and c.corner == here.corner
                 and (abs(r(b) - r(m.to_square)) == 1 or abs(f(b) - f(m.to_square)) == 1)]
        return moves, ("M1-if-final", "K2then")
    if name == "K3":
        here = cage(k, q, b)
        if here is None or not here.one_line():
            return None
        lock = here.lock()
        return [m.uci() for m in queen_moves(k, q, b) if m.to_square == lock], "M1"
    if name == "F1":
        if b not in CORNERS:
            return None
        locks = [lock for lock, _ in TABLE[b]]
        return [m.uci() for m in queen_moves(k, q, b) if m.to_square in locks], "M1"
    if name == "F2":
        if not on_edge(q) or not knight(q, b):
            return None
        moves = []
        for m in queen_moves(k, q, b):
            s = m.to_square
            # Orthogonally inward: along the queen's file away from an edge
            # rank it stands on, or along its rank away from an edge file.
            inward = ((r(q) in (0, 7) and f(s) == f(q) and abs(r(s) - 3.5) < abs(r(q) - 3.5))
                      or (f(q) in (0, 7) and r(s) == r(q) and abs(f(s) - 3.5) < abs(f(q) - 3.5)))
            if inward and knight(s, b):
                moves.append(m.uci())
        return moves, "F1"
    if name == "F3":
        here = cage(k, q, b)
        if here is None:
            return None
        moves = [m.uci() for m in queen_moves(k, q, b)
                 if knight(m.to_square, b) and (c := cage(k, m.to_square, b))
                 and c.corner == here.corner]
        return (moves, ("M1-if-final", "F1")) if moves else None
    if name == "F4":
        here = cage(k, q, b)
        return [m.uci() for m in king_moves(k, q, b) if not here.contains(m.to_square)], "F1"
    if name == "M1":
        here = final_cage(k, q, b)
        support = dict(TABLE[here.corner])[q]
        if k == support:
            return None
        options = [m for m in king_moves(k, q, b) if not here.contains(m.to_square)]
        best = min(dist(m.to_square, support) for m in options)
        return [m.uci() for m in options if dist(m.to_square, support) == best], "M1"
    if name == "M2":
        here = final_cage(k, q, b)
        mating = chess.square(f(here.corner) + (1 if f(here.corner) == 0 else -1),
                              r(here.corner) + (1 if r(here.corner) == 0 else -1))
        return [m.uci() for m in queen_moves(k, q, b) if m.to_square == mating], "end"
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
    if memory == "K2then":
        return enter(["3", "4"], k, q, b) if knight(q, b) else "K1"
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
        return "M1" if final_cage(k, q, b) else otherwise
    return continuation


def load_graph(binary):
    out = subprocess.run([str(binary), "--knight-approach", "graph"], check=True,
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
            edges[p[1]].append((p[3], p[4], p[5], p[6].split()[0]))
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
    source, nodes, edges, roots, graph_hash = load_graph(args.binary_dir / "kqk_daniel")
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
