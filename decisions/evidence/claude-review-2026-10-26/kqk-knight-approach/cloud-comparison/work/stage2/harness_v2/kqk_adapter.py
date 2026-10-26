"""Adapter: the FROZEN first-stage selector (src/, commit dc10c35) as an engine game.

Nothing here chooses a move or adds a condition: White edges are exactly the
candidates returned by kqk_method.Method.choose, Black edges are every legal
reply. Method memory is carried in the state key, reproducing what src/play.py
keeps in its Method object between moves.

White-node memory: (phase, mode, last_rule-if-mode-is-end)
Black-node memory: (phase, pending continuation, rule just used, piece moved)
The Black-node memory holds what Method.after_black reads (phase, pending,
last move piece/square, position after White's move).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "src"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import kqk_mechanics as M          # noqa: E402  (frozen)
import kqk_method as K             # noqa: E402  (frozen)
from engine import (Edge, Expansion, MATE, STALEMATE, QUEEN_LOST, F_GAP, F_STAR,  # noqa: E402
                    F_DEEPRED, F_MATECLAIM, F_EXIT, F_INFO, F_ERROR)

MEMBITS = 16


def sqi(s):
    return s[0] + 8 * s[1]


def sqt(i):
    return (i % 8, i // 8)


class KQKAdapter:
    def __init__(self, strict_star=False, start_positions=None):
        """start_positions: optional list of (fen, phase, mode) for controls; default = all
        legal White-to-move KQK positions with the method at its start."""
        self.strict = strict_star
        self.mem_index, self.mem_table = {}, []
        self.custom_starts = start_positions

    # ---------------------------------------------------------------- keys
    def _mem(self, m):
        i = self.mem_index.get(m)
        if i is None:
            i = len(self.mem_table)
            assert i < (1 << MEMBITS)
            self.mem_index[m] = i
            self.mem_table.append(m)
        return i

    def key(self, side, wk, wq, bk, mem):
        b = (((side * 64 + sqi(wk)) * 64 + sqi(wq)) * 64 + sqi(bk))
        return (b << MEMBITS) | self._mem(mem)

    def decode(self, key):
        mem = self.mem_table[key & ((1 << MEMBITS) - 1)]
        b = key >> MEMBITS
        bk, b = b % 64, b // 64
        wq, b = b % 64, b // 64
        wk, side = b % 64, b // 64
        return side, sqt(wk), sqt(wq), sqt(bk), mem

    def board(self, key):
        return key >> MEMBITS          # piece squares + side to move

    def pos(self, key, halfmove=0, fullmove=1):
        side, wk, wq, bk, mem = self.decode(key)
        return M.Pos(wk, wq, bk, side == 0, halfmove, fullmove)

    # ---------------------------------------------------------------- starts
    @staticmethod
    def all_start_positions():
        out = []
        for wk in range(64):
            for wq in range(64):
                for bk in range(64):
                    if len({wk, wq, bk}) < 3:
                        continue
                    p = M.Pos(sqt(wk), sqt(wq), sqt(bk), True, 0, 1)
                    if M.is_legal_white_to_move(p):
                        out.append(p)
        return out

    def starts(self):
        if self.custom_starts is None:
            return [self.key(0, p.wk, p.wq, p.bk, (None, ("start",), None))
                    for p in self.all_start_positions()]
        keys = []
        for fen, phase, mode in self.custom_starts:
            p = M.from_fen(fen)
            keys.append(self.key(0, p.wk, p.wq, p.bk, (phase, tuple(mode), None)))
        return keys

    # ---------------------------------------------------------------- expansion
    def expand(self, key):
        side, wk, wq, bk, mem = self.decode(key)
        if side == 0:
            return self._expand_white(M.Pos(wk, wq, bk, True), mem)
        return self._expand_black(M.Pos(wk, wq, bk, False), mem)

    def _method(self):
        return K.Method(strict_star=self.strict)

    def _expand_white(self, p, mem):
        phase, mode, last_rule = mem
        m = self._method()
        m.phase, m.mode = phase, mode
        if last_rule is not None:
            m.last_rule = last_rule
        try:
            d = m.choose(p)
        except K.InstructionGap as g:
            flags = F_GAP | (F_STAR if m.findings else 0)
            # v2: the frozen selector returns no trace when it raises. K1 is evaluated at a
            # raising node only when continuing at K1 (entering phase two needs the queen NOT
            # at knight distance), so the R-13 note is recomputed here from the position.
            if tuple(mode) == ("rule", "K1") and K.at_knight_distance(p.wq, p.bk):
                flags |= F_INFO
            return Expansion("W", rule=g.rule, flags=flags, note=str(g))
        flags = F_STAR if d.star_findings else 0
        if any("ALREADY" in t for t in d.trace):
            flags |= F_INFO
        note = "; ".join(d.star_findings)
        edges = []
        for mv in d.candidates:
            m2 = self._method()
            m2.phase, m2.last_rule = m.phase, d.rule
            pa = M.apply_white(p, mv)
            try:
                notes = m2.after_white(d, mv, p, pa)
            except Exception as e:      # play.py would crash here: record, do not hide
                return Expansion("W", rule=d.rule, flags=F_ERROR, note=f"after_white: {e}")
            ef = 0
            for n in notes:
                if n.startswith("DEEP RED"):
                    ef |= F_DEEPRED
                elif "states mate" in n:
                    ef |= F_MATECLAIM
            status = M.black_status(pa)
            lab = (0 if mv.piece == "Q" else 64) + sqi(mv.to)
            if status == "mate":
                child = MATE
            elif status == "stalemate":
                child = STALEMATE
            else:
                child = self.key(1, pa.wk, pa.wq, pa.bk, (m2.phase, m2.pending, d.rule, mv.piece))
            edges.append(Edge(lab, child, ef, "; ".join(notes)))
        return Expansion("W", rule=d.rule, flags=flags, note=note, edges=edges)

    def _expand_black(self, p, mem):
        phase, pending, rule, piece = mem
        edges = []
        for to in sorted(M.black_king_destinations(p), key=M.name):
            pb = M.apply_black(p, to)
            if pb.wq is None:
                edges.append(Edge(sqi(to), QUEEN_LOST, 0, "Black captures the queen"))
                continue
            m = self._method()
            m.phase, m.pending, m.last_rule = phase, pending, rule
            m.last_move = M.Move(piece, None, p.wq if piece == "Q" else p.wk)
            m.last_after_white = p
            try:
                notes = m.after_black(pb)
            except Exception as e:
                return Expansion("B", flags=F_ERROR, note=f"after_black: {e}")
            ef = F_EXIT if any(n.startswith("FINDING: left") for n in notes) else 0
            last = rule if m.mode[0] == "end" else None
            child = self.key(0, pb.wk, pb.wq, pb.bk, (m.phase, m.mode, last))
            edges.append(Edge(sqi(to), child, ef, "; ".join(notes)))
        return Expansion("B", edges=edges)

    # ---------------------------------------------------------------- text
    def memory_text(self, key):
        side, wk, wq, bk, mem = self.decode(key)
        if side == 0:
            phase, mode, last = mem
            return f"phase={phase or '-'}; next={K.describe_mode(mode)}"
        phase, pending, rule, piece = mem
        return f"phase={phase}; after {rule}: pending={K.describe_mode(pending)}"

    def edge_text(self, key, label, halfmove=0):
        p = self.pos(key)
        side = key >> MEMBITS >> 18
        if side == 0:
            piece = "Q" if label < 64 else "K"
            mv = M.Move(piece, p.wq if piece == "Q" else p.wk, sqt(label % 64))
            return M.white_san(p, mv)
        return M.black_san(p, sqt(label))

    def describe(self, key, halfmove=0, fullmove=1):
        return {"fen": self.pos(key, halfmove, fullmove).fen(), "memory": self.memory_text(key)}
