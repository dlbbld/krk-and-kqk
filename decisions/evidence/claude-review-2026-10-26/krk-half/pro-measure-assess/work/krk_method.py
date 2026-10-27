#!/usr/bin/env python3
"""Literal implementation of 'KRK half-board' (instructions.md).

python-chess is used ONLY for ordinary chess mechanics: move legality,
check/checkmate/stalemate detection, FEN handling.  Every move choice is made
by the written rules below.  Where the written rules do not determine the
candidate set, an InstructionGap is raised naming the rule; there is no
fallback move.

Coordinates: file 0..7 = a..h, rank 0..7 = 1..8.
"""
from __future__ import annotations

import argparse
import random
import sys
from dataclasses import dataclass, field, replace
from typing import List, Optional

import chess

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)


# ----------------------------------------------------------------- results
class InstructionGap(Exception):
    """The written instructions do not determine the candidates here."""

    def __init__(self, rule: str, reason: str, fen: str = "", memory=None):
        self.rule, self.reason, self.fen, self.memory = rule, reason, fen, memory
        super().__init__(f"INSTRUCTION GAP [{rule}] {reason} | FEN {fen} | memory {memory}")


@dataclass(frozen=True)
class Memory:
    """Facts the method requires the player to remember between turns."""
    phase: str = "start"          # start | zero | one | two
    next_rule: Optional[str] = None   # rule to continue at, e.g. 'B1', 'FR1', 'Z1.2'
    proceed_to: Optional[str] = None  # 'two' after B1 ("proceed to phase two")
    direction: Optional[str] = None   # 'rank' | 'file' (phase two)

    def __str__(self):
        parts = [f"phase={self.phase}"]
        if self.direction:
            parts.append(f"play={self.direction}")
        if self.next_rule:
            parts.append(f"continue_at={self.next_rule}")
        if self.proceed_to:
            parts.append(f"proceed_to=phase {self.proceed_to}")
        return " ".join(parts)


@dataclass
class Candidate:
    move: chess.Move
    rule: str                     # selecting rule label
    memory_after: Memory          # memory carried into the next White turn
    starred: bool = False         # rule marked (*) "allows exactly one move"
    terminal_authorized: bool = False  # text explicitly says this move ends the game (mate)
    note: str = ""


# ----------------------------------------------------------------- geometry
def F(s):
    return chess.square_file(s)


def R(s):
    return chess.square_rank(s)


def cheb(a, b):
    """King distance (Chebyshev)."""
    return chess.square_distance(a, b)


def bk_attacks(sq, bk):
    """'The black king attacks' sq: sq is next to the black king (incl. diagonally).
    Inference: geometric adjacency, regardless of protection (see reading.md)."""
    return cheb(sq, bk) == 1


def wk_guards(sq, wk):
    """'Square guarded by our king': next to our king, including diagonally."""
    return cheb(sq, wk) == 1


def sign(x):
    return (x > 0) - (x < 0)


# Orientation: in 'rank' play the cage is measured across ranks (u = rank,
# v = file); in 'file' play u = file, v = rank.
def U(s, d):
    return R(s) if d == "rank" else F(s)


def V(s, d):
    return F(s) if d == "rank" else R(s)


def SQ(u, v, d):
    if not (0 <= u <= 7 and 0 <= v <= 7):
        return None
    return chess.square(v, u) if d == "rank" else chess.square(u, v)


def cage_depth(rook, bk, wk, d):
    """Depth of the rank cage (d='rank') or file cage (d='file'), or None if
    no such cage: black king strictly on one side of the rook's line, our king
    strictly on the other side.  Depth = number of lines on Black's side, not
    counting the rook's line."""
    ru, bu, wu = U(rook, d), U(bk, d), U(wk, d)
    if (bu - ru) * (wu - ru) >= 0:
        return None
    return (7 - ru) if bu > ru else ru


def edge_lines_of(sq):
    out = set()
    if R(sq) == 0: out.add("rank1")
    if R(sq) == 7: out.add("rank8")
    if F(sq) == 0: out.add("a-file")
    if F(sq) == 7: out.add("h-file")
    return out


def empty_edge_lines(bk, wk):
    return {"rank1", "rank8", "a-file", "h-file"} - edge_lines_of(bk) - edge_lines_of(wk)


def pieces(board):
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1 or len(board.piece_map()) != 3:
        raise ValueError("not a KRK position: " + board.fen())
    return wk, rooks[0], bk


def rook_moves(board, rook):
    return [m for m in board.legal_moves if m.from_square == rook]


def legal_or_none(board, frm, to):
    if to is None:
        return None
    m = chess.Move(frm, to)
    return m if m in board.legal_moves else None


def sq(s):
    return chess.square_name(s) if s is not None else "off-board"


# ----------------------------------------------------------------- phase zero
def phase_zero_entry(board):
    """Returns 'Z1' / 'Z2' if the phase-zero entry condition holds, else None."""
    wk, rook, bk = pieces(board)
    if bk not in CORNERS:
        return None
    # Opposition: kings share a rank or file with one square between them.
    if R(wk) == R(bk) and abs(F(wk) - F(bk)) == 2:
        edge_rank = R(bk)              # shared line is rank 1/8: a bordering edge
        neighbour = 1 if edge_rank == 0 else 6
        return "Z1" if R(rook) == neighbour else None
    if F(wk) == F(bk) and abs(R(wk) - R(bk)) == 2:
        edge_file = F(bk)
        neighbour = 1 if edge_file == 0 else 6
        return "Z2" if F(rook) == neighbour else None
    return None


def phase_zero_step(board, mem: Memory):
    wk, rook, bk = pieces(board)
    rule, step = mem.next_rule.split(".")
    step = int(step)
    fen = board.fen()
    # Z1: kings share a rank (u=rank direction of "rank"); Z2: kings share a file.
    # Generic: 'line' coordinate L = rank for Z1, file for Z2; 'along' A = the other.
    d = "rank" if rule == "Z1" else "file"
    if step == 1:
        # "Move the rook along its file one rank farther from the rank on which
        # the two kings stand" (Z1) / along its rank one file farther from the
        # file on which the kings stand (Z2).
        if (d == "rank" and R(wk) != R(bk)) or (d == "file" and F(wk) != F(bk)):
            raise InstructionGap(f"{rule}.1", "kings no longer share the line named by the step", fen, mem)
        kline = U(bk, d)
        ru = U(rook, d)
        if ru == kline:
            raise InstructionGap(f"{rule}.1", "'farther from' undefined: rook on the kings' line", fen, mem)
        target = SQ(ru + sign(ru - kline), V(rook, d), d)
        if target is None:
            raise InstructionGap(f"{rule}.1", "step leaves the board and no alternative is given", fen, mem)
    elif step == 2:
        # "Move the rook along its rank one file farther from the black king's
        # file. If that would leave the board, move it one file the other way."
        rv, bv = V(rook, d), V(bk, d)
        if rv == bv:
            raise InstructionGap(f"{rule}.2", "'farther from the black king's file/rank' undefined: same line", fen, mem)
        nv = rv + sign(rv - bv)
        if not 0 <= nv <= 7:
            nv = rv - sign(rv - bv)
        target = SQ(U(rook, d), nv, d)
    else:
        # "Move the rook along its rank onto the black king's file. That is mate."
        target = SQ(U(rook, d), V(bk, d), d)
    m = legal_or_none(board, rook, target)
    if m is None:
        raise InstructionGap(f"{rule}.{step}", f"prescribed rook move to {sq(target)} is not legal", fen, mem)
    if step < 3:
        after = Memory(phase="zero", next_rule=f"{rule}.{step + 1}")
        return [Candidate(m, f"{rule}.{step}", after, starred=True)]
    return [Candidate(m, f"{rule}.3", Memory(phase="zero", next_rule="(mate)"),
                      starred=True, terminal_authorized=True)]


# ----------------------------------------------------------------- phase one
def phase_one(board, mem: Memory):
    """Rules B1..B4 checked in order; first rule that supplies a candidate."""
    wk, rook, bk = pieces(board)
    fen = board.fen()
    # B1 Half cage now.
    rank_c, file_c = [], []
    for m in rook_moves(board, rook):
        t = m.to_square
        if not (not bk_attacks(t, bk) or wk_guards(t, wk)):
            continue
        dr = cage_depth(t, bk, wk, "rank")
        df = cage_depth(t, bk, wk, "file")
        if dr is not None:
            rank_c.append((m, dr))
        if df is not None:
            file_c.append((m, df))
    if rank_c or file_c:
        chosen = {}
        if rank_c and not file_c:
            pools = [("rank", rank_c)]
        elif file_c and not rank_c:
            pools = [("file", file_c)]
        else:
            pools = [("rank", rank_c), ("file", file_c)]
        for kind, pool in pools:
            dmin = min(x[1] for x in pool)
            for m, dd in pool:
                if dd == dmin:
                    chosen.setdefault(m, []).append(f"smallest {kind} cage, depth {dd}")
        after = Memory(phase="one", proceed_to="two")
        return [Candidate(m, "B1", after, note="; ".join(v)) for m, v in sorted(chosen.items(), key=lambda kv: kv[0].uci())]
    # B2 Enter an empty edge line.
    empties = empty_edge_lines(bk, wk)
    rook_on_empty = bool(edge_lines_of(rook) & empties)
    if not rook_on_empty:
        c = [m for m in rook_moves(board, rook)
             if (edge_lines_of(m.to_square) & empties) and not bk_attacks(m.to_square, bk)]
        if c:
            after = Memory(phase="one", next_rule="B1")
            return [Candidate(m, "B2", after, note="empty line(s): " + ",".join(sorted(edge_lines_of(m.to_square) & empties)))
                    for m in sorted(c, key=lambda m: m.uci())]
    # B3 Go to a corner.  "The rook is not in a corner:" read as the condition.
    if rook not in CORNERS:
        c = [m for m in rook_moves(board, rook) if m.to_square in CORNERS and not bk_attacks(m.to_square, bk)]
        if c:
            after = Memory(phase="one", next_rule="B1")
            return [Candidate(m, "B3", after) for m in sorted(c, key=lambda m: m.uci())]
        # B4 "another corner" has no referent when the rook is not in a corner;
        # under the reading 'any corner but the rook's square' the set equals
        # B3's, which is empty.  Either way: no candidate, no fallback.
        raise InstructionGap("B4", "rook not in a corner, so 'another corner' has no referent; "
                             "B3 found no safe reachable corner and no rule of phase one supplies a move", fen, mem)
    # B4 Go to another corner.
    c = [m for m in rook_moves(board, rook) if m.to_square in CORNERS and not bk_attacks(m.to_square, bk)]
    if c:
        after = Memory(phase="one", next_rule="B1")
        return [Candidate(m, "B4", after) for m in sorted(c, key=lambda m: m.uci())]
    raise InstructionGap("B4", "no rule of phase one supplies a candidate (B1-B4 all empty)", fen, mem)


# ----------------------------------------------------------------- phase two
def edge_far(bv):
    """Edge line farthest from the black king's file (rank): files a-d -> h, e-h -> a."""
    return 7 if bv <= 3 else 0


def phase_two_rules(board, d, mem: Memory):
    """Rank (d='rank', FR*) or file (d='file', FF*) instructions, checked in order."""
    P = "FR" if d == "rank" else "FF"
    wk, rook, bk = pieces(board)
    fen = board.fen()
    ru, rv = U(rook, d), V(rook, d)
    bu, bv = U(bk, d), V(bk, d)
    wu, wv = U(wk, d), V(wk, d)
    cont = Memory(phase="two", direction=d, next_rule=f"{P}1")
    d0 = cage_depth(rook, bk, wk, d)
    if d0 is None:
        raise InstructionGap(f"{P}1", f"no {d} cage exists, so '{d} cage' instructions have no object", fen, mem)
    s = sign(bu - ru)

    def one(rule, target, why):
        m = legal_or_none(board, rook if rule[-1] != "5" else wk, target)
        if m is None:
            raise InstructionGap(rule, f"prescribed move to {sq(target)} is not a legal move ({why})", fen, mem)
        return m

    # 1 Tighten the half cage.
    c = []
    for m in rook_moves(board, rook):
        t = m.to_square
        dd = cage_depth(t, bk, wk, d)
        if dd is not None and dd < d0 and not bk_attacks(t, bk):
            c.append((m, dd))
    if c:
        dmin = min(x[1] for x in c)
        best = [m for m, dd in c if dd == dmin]
        return [Candidate(m, f"{P}1", cont, starred=True, note=f"depth {d0}->{dmin}") for m in best]
    # 2 Half-cage tightening square attacked.
    t1 = SQ(ru + s, rv, d)
    if t1 is not None and board.piece_at(t1) is None:
        dd = cage_depth(t1, bk, wk, d)
        if dd is not None and dd < d0 and bk_attacks(t1, bk):
            target = SQ(ru, edge_far(bv), d)
            if target == rook:
                raise InstructionGap(f"{P}2", "rook already on the farthest edge line; rule gives no move", fen, mem)
            return [Candidate(one(f"{P}2", target, "along its line to far edge"), f"{P}2", cont, starred=True)]
    # 3 Evade rook.
    if bk_attacks(rook, bk):
        target = SQ(ru, edge_far(bv), d)
        if target == rook:
            raise InstructionGap(f"{P}3", "rook already on the farthest edge line; rule gives no move", fen, mem)
        return [Candidate(one(f"{P}3", target, "evade to far edge"), f"{P}3", cont, starred=True)]
    # 4 Check.  Opposition: in rank play the kings share a file (v equal), one square between.
    if bv == wv and abs(bu - wu) == 2:
        target = SQ(bu, rv, d)
        on_edge = bu in (0, 7)
        m = one(f"{P}4", target, "check on black king's line")
        if on_edge:
            return [Candidate(m, f"{P}4", Memory(phase="two", direction=d, next_rule="(mate)"),
                              starred=True, terminal_authorized=True, note="text: 'is mate'")]
        return [Candidate(m, f"{P}4", cont, starred=True, note="check on non-edge line")]
    # 5 King approach.
    if abs(bu - ru) != 1:
        raise InstructionGap(f"{P}5", "king approach square undefined (Black not on the line next to the rook's line), "
                             "so 'if our king is not on the king approach square' cannot be evaluated", fen, mem)
    a = SQ(ru - s, bv + 1 if bv <= 3 else bv - 1, d)
    if wk != a:
        wf, wr, af, ar = F(wk), R(wk), F(a), R(a)
        if wr == ar:
            step = chess.square(wf + sign(af - wf), wr)
        elif wf == af:
            step = chess.square(wf, wr + sign(ar - wr))
        else:
            step = chess.square(wf + sign(af - wf), wr + sign(ar - wr))
        return [Candidate(one(f"{P}5", step, "king step towards approach square"), f"{P}5", cont,
                          starred=True, note=f"approach square {sq(a)}")]
    # 6 Wait.
    e = edge_far(bv)
    if rv != e:
        target = SQ(ru, e, d)
        note = "to far edge"
    else:
        target = SQ(ru, 1 if e == 0 else 6, d)  # one square inward, away from that edge line
        note = "already on far edge: one square inward"
    return [Candidate(one(f"{P}6", target, note), f"{P}6", cont, starred=True, note=note)]


def phase_two_enter(board, mem: Memory):
    """Select rank or file (both allowed if both cages exist), then play."""
    wk, rook, bk = pieces(board)
    dirs = [d for d in ("rank", "file") if cage_depth(rook, bk, wk, d) is not None]
    out = []
    for d in dirs:
        out += phase_two_rules(board, d, Memory(phase="two", direction=d))
    return out


# ----------------------------------------------------------------- driver
def half_cage_exists(board):
    wk, rook, bk = pieces(board)
    return cage_depth(rook, bk, wk, "rank") is not None or cage_depth(rook, bk, wk, "file") is not None


def candidates(board: chess.Board, mem: Memory) -> List[Candidate]:
    """All candidates the instructions allow for White in this position given
    the remembered state.  Raises InstructionGap where undetermined."""
    if board.turn != chess.WHITE:
        raise ValueError("White to move expected")
    fen = board.fen()
    if mem.phase == "start":
        z = phase_zero_entry(board)
        if z:
            return phase_zero_step(board, Memory(phase="zero", next_rule=f"{z}.1"))
        if not half_cage_exists(board):        # phase one entry
            return phase_one(board, Memory(phase="one"))
        return phase_two_enter(board, Memory(phase="two"))  # phase two entry
    if mem.phase == "zero":
        if mem.next_rule == "(mate)":
            raise InstructionGap("Z", "game continues after the sequence said 'That is mate'", fen, mem)
        return phase_zero_step(board, mem)
    if mem.phase == "one":
        if mem.proceed_to == "two":
            if half_cage_exists(board):
                return phase_two_enter(board, Memory(phase="two"))
            raise InstructionGap("B1", "told to proceed to phase two but its entry condition fails and "
                                 "there is no later phase", fen, mem)
        return phase_one(board, mem)        # continue with B1 (no entry recheck)
    if mem.phase == "two":
        if mem.next_rule == "(mate)":
            raise InstructionGap(mem.direction, "game continues after a move the text called mate", fen, mem)
        return phase_two_rules(board, mem.direction, mem)
    raise ValueError(mem)


# ----------------------------------------------------------------- black replies
def black_reply(board, policy, rng):
    moves = sorted(board.legal_moves, key=lambda m: m.uci())
    if policy == "random":
        return rng.choice(moves)
    caps = [m for m in moves if board.is_capture(m)]
    if caps:
        return caps[0]
    wk = board.king(chess.WHITE)

    def score(m):
        t = m.to_square
        edge = min(F(t), 7 - F(t), R(t), 7 - R(t))
        corner = min(cheb(t, c) for c in CORNERS)
        if policy == "corner":
            return (-corner, cheb(t, wk))
        # 'centre': stay far from the edges, then far from our king; then random
        return (edge, cheb(t, wk), rng.random())
    return max(moves, key=score)


def pick(cands, policy, rng):
    if policy == "first":
        return cands[0]
    if policy == "last":
        return cands[-1]
    if policy.startswith("prefer:"):
        pref = policy.split(":", 1)[1]
        for c in cands:
            if c.memory_after.direction == pref or c.move.uci() == pref:
                return c
        return cands[0]
    return rng.choice(cands)


@dataclass
class Ply:
    n: int
    fen: str
    mem: Memory
    cands: List[Candidate]
    chosen: Candidate
    black: Optional[chess.Move] = None
    flags: List[str] = field(default_factory=list)


def play(fen, black="centre", tie="first", seed=0, max_moves=120, black_script=None, verbose=False):
    rng = random.Random(seed)
    board = chess.Board(fen)
    mem = Memory()
    plies, findings = [], []
    result = None
    script = list(black_script or [])
    for n in range(1, max_moves + 1):
        try:
            cands = candidates(board, mem)
        except InstructionGap as g:
            result = f"INSTRUCTION GAP at White move {n}: {g}"
            break
        if not cands:
            result = f"INSTRUCTION GAP at White move {n}: empty candidate set (mem {mem})"
            break
        flags = []
        by_rule = {}
        for c in cands:
            by_rule.setdefault(c.rule, []).append(c)
        for r, cs in by_rule.items():
            if cs[0].starred and len(cs) != 1:
                flags.append(f"(*) CLAIM VIOLATED: rule {r} supplies {len(cs)} moves")
        ch = pick(cands, tie, rng)
        p = Ply(n, board.fen(), mem, cands, ch, flags=flags)
        plies.append(p)
        board.push(ch.move)
        if board.is_checkmate():
            if not ch.terminal_authorized:
                p.flags.append(f"RED: {ch.rule} continuation 'after any Black move' cannot occur - checkmate")
            result = f"checkmate by White move {n} ({ch.rule})"
            break
        if board.is_stalemate():
            p.flags.append(f"RED: {ch.rule} led to stalemate; continuation cannot occur; chess failure (draw)")
            result = f"STALEMATE after White move {n} ({ch.rule})"
            break
        if ch.terminal_authorized:
            p.flags.append(f"CLAIM FAILED: {ch.rule} text says mate but position is not mate")
        if board.is_insufficient_material():
            result = "rook lost - draw"
            break
        if script:
            bm = chess.Move.from_uci(script.pop(0))
            if bm not in board.legal_moves:
                raise ValueError(f"scripted black move {bm} illegal in {board.fen()}")
        else:
            bm = black_reply(board, black, rng)
        p.black = bm
        board.push(bm)
        if len(board.piece_map()) < 3:
            result = "rook captured - draw"
            break
        # exit-state check after B1 + Black reply
        if ch.rule == "B1" and not half_cage_exists(board):
            p.flags.append("EXIT-STATE CLAIM FAILED: phase one exit without half cage")
        mem = ch.memory_after
        if board.halfmove_clock >= 100:
            p.flags.append("50-move rule reached")
    else:
        result = f"no result within {max_moves} White moves"
    return plies, result, board


def fmt_game(plies, result, final_board):
    out = []
    for p in plies:
        alts = ", ".join(f"{c.move.uci()}[{c.rule}{(' ' + c.memory_after.direction) if c.memory_after.direction and p.mem.phase != 'two' else ''}]" for c in p.cands)
        b = chess.Board(p.fen)
        line = (f"{p.n}. FEN `{p.fen}` | memory before: {p.mem} | candidates: {alts} | "
                f"played **{b.san(p.chosen.move)}** ({p.chosen.rule}{'; ' + p.chosen.note if p.chosen.note else ''}) | "
                f"memory after: {p.chosen.memory_after}")
        if p.black:
            b.push(p.chosen.move)
            line += f" | Black: {b.san(p.black)}"
        for f in p.flags:
            line += f" | **{f}**"
        out.append(line)
    out.append(f"Result: {result}. Final FEN `{final_board.fen()}`")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fen", help="start FEN (White to move, KRK)")
    ap.add_argument("--candidates", action="store_true", help="only list candidates at the start")
    ap.add_argument("--black", default="centre", choices=["centre", "corner", "random"])
    ap.add_argument("--black-script", default="", help="comma-separated UCI Black replies")
    ap.add_argument("--tie", default="first", help="first|last|random|prefer:rank|prefer:file|prefer:<uci>")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    if a.candidates:
        b = chess.Board(a.fen)
        try:
            for c in candidates(b, Memory()):
                print(c.move.uci(), c.rule, c.note, "->", c.memory_after)
        except InstructionGap as g:
            print(g)
        return
    plies, res, fb = play(a.fen, a.black, a.tie, a.seed,
                          black_script=[x for x in a.black_script.split(",") if x])
    print(fmt_game(plies, res, fb))


if __name__ == "__main__":
    main()
