"""KRK half-board: White's king and rook versus Black's king.

Literal reading of the supplied instructions. Chess legality and terminal
positions come from python-chess. The library does not choose method moves.

Run one position (White to move):

    python krk_half.py "5K1k/R7/8/8/8/8/8/8 w - - 0 1"

Remembered state is printed with each candidate. Pass it back after Black replies:

    python krk_half.py "FEN" --state q1:2

States: start, q1:2, q1:3, q2:2, q2:3, b1, phase2, rank, rank:FR3, file,
file:FF3, done, gap. A JSON object with phase, rule, play, sequence_step
is also accepted. --self-check runs the instruction examples and a census.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Callable

import chess

RANK = 1
FILE = 0
CORNERS = (chess.A1, chess.A8, chess.H1, chess.H8)
CORNER_SET = set(CORNERS)
KNIGHT_DELTAS = (
    (1, 2),
    (1, -2),
    (-1, 2),
    (-1, -2),
    (2, 1),
    (2, -1),
    (-2, 1),
    (-2, -1),
)
START_STATE = {
    "phase": "zero",
    "rule": "Q1",
    "play": None,
    "sequence_step": None,
}
BARRIER = {"rank": RANK, "file": FILE}
SLIDE = {"rank": FILE, "file": RANK}  # axis the rook travels along for "end of the line"
RANK_RULES = ("FR1", "FR2", "FR3", "FR4", "FR5", "FR6")
FILE_RULES = ("FF1", "FF2", "FF3", "FF4", "FF5", "FF6")


class MethodError(Exception):
    """The position is outside the method, or the state is not usable."""


class Ctx:
    def __init__(self, board: chess.Board, wk: int, bk: int, rook: int, explain: bool):
        self.board = board
        self.wk = wk
        self.bk = bk
        self.rook = rook
        self.explain = explain
        self.trace: list[str] = []

    def say(self, text: str) -> None:
        if self.explain:
            self.trace.append(text)

    def rook_moves(self) -> list[chess.Move]:
        return [
            m
            for m in self.board.legal_moves
            if m.from_square == self.rook and m.promotion is None
        ]

    def move_to(self, origin: int, dest: int) -> chess.Move | None:
        for m in self.board.legal_moves:
            if m.from_square == origin and m.to_square == dest and m.promotion is None:
                return m
        return None


def coord(sq: int, axis: int) -> int:
    return chess.square_file(sq) if axis == FILE else chess.square_rank(sq)


def set_coord(sq: int, axis: int, value: int) -> int:
    f = chess.square_file(sq)
    r = chess.square_rank(sq)
    if axis == FILE:
        f = value
    else:
        r = value
    return chess.square(f, r)


def cage_depth(wk: int, bk: int, rook: int, barrier: int) -> int | None:
    """Depth of the cage cut by `barrier` (RANK or FILE), or None if there is no cage.

    White-to-move definition: kings strictly on opposite sides of the rook's
    line. Depth is the number of board lines on Black's side, excluding the
    rook's line. Capture safety is applied by the caller when it is Black's turn.
    """
    rc = coord(rook, barrier)
    bc = coord(bk, barrier)
    wc = coord(wk, barrier)
    if bc == rc or wc == rc:
        return None
    if (bc > rc) == (wc > rc):
        return None
    if bc > rc:
        return 7 - rc
    return rc


def black_can_capture_rook(wk: int, bk: int, rook: int) -> bool:
    """True when Black to move could legally take the rook with the king."""
    if chess.square_distance(bk, rook) != 1:
        return False
    # Landing on the rook would stand next to our king, so the capture is illegal.
    if chess.square_distance(wk, rook) == 1:
        return False
    return True


def cage_after_our_move(wk: int, bk: int, rook: int, barrier: int) -> int | None:
    """Cage depth in the position after our move, when it is Black to move."""
    if black_can_capture_rook(wk, bk, rook):
        return None
    return cage_depth(wk, bk, rook, barrier)


def attacked_by_king(king: int, sq: int) -> bool:
    return chess.square_distance(king, sq) == 1


def kings_off_rank(wk: int, bk: int, rank: int) -> bool:
    return chess.square_rank(wk) != rank and chess.square_rank(bk) != rank


def kings_off_file(wk: int, bk: int, file: int) -> bool:
    return chess.square_file(wk) != file and chess.square_file(bk) != file


def on_empty_edge(wk: int, bk: int, rook: int) -> bool:
    rf = chess.square_file(rook)
    rr = chess.square_rank(rook)
    if rr in (0, 7) and kings_off_rank(wk, bk, rr):
        return True
    if rf in (0, 7) and kings_off_file(wk, bk, rf):
        return True
    return False


def empty_edge_squares(wk: int, bk: int) -> set[int]:
    squares: set[int] = set()
    for rank in (0, 7):
        if kings_off_rank(wk, bk, rank):
            for file in range(8):
                squares.add(chess.square(file, rank))
    for file in (0, 7):
        if kings_off_file(wk, bk, file):
            for rank in range(8):
                squares.add(chess.square(file, rank))
    return squares


def farther_edges(bk: int, slide_axis: int) -> list[int]:
    """Edge coordinates on slide_axis farther from the black king.

    Distance is the difference on that axis alone (file difference along a
    rank, rank difference along a file). A tie returns both edges.
    """
    bc = coord(bk, slide_axis)
    d0 = abs(bc - 0)
    d7 = abs(bc - 7)
    if d0 > d7:
        return [0]
    if d7 > d0:
        return [7]
    return [0, 7]


def step_farther(origin: int, away_from: int) -> list[int]:
    """One step that increases distance from away_from. Off-board steps reverse.

    If origin equals away_from, both directions are equally farther.
    """
    if origin == away_from:
        return [n for n in (origin - 1, origin + 1) if 0 <= n <= 7]
    preferred = origin + 1 if origin > away_from else origin - 1
    if 0 <= preferred <= 7:
        return [preferred]
    other = origin - 1 if preferred > 7 else origin + 1
    if 0 <= other <= 7:
        return [other]
    return []


def step_towards(src: int, dst: int) -> int | None:
    """One king step that reduces Chebyshev distance: orthogonal or diagonal."""
    if src == dst:
        return None
    sf, sr = chess.square_file(src), chess.square_rank(src)
    df = chess.square_file(dst) - sf
    dr = chess.square_rank(dst) - sr
    sf += 0 if df == 0 else (1 if df > 0 else -1)
    sr += 0 if dr == 0 else (1 if dr > 0 else -1)
    return chess.square(sf, sr)


def king_targets(wk: int, bk: int, rook: int, play: str) -> list[int]:
    """Squares matching the written king-target definition. Empty if none do.

    The target must sit on the line next to the rook on our king's side and
    be a knight move from the black king, in the written wing direction.
    """
    barrier = BARRIER[play]
    wr = coord(wk, barrier)
    rr = coord(rook, barrier)
    if wr == rr:
        return []
    target_b = rr - 1 if wr < rr else rr + 1
    if not 0 <= target_b <= 7:
        return []
    slide = SLIDE[play]
    bk_slide = coord(bk, slide)
    towards_high = bk_slide <= 3  # a–d, or ranks 1–4
    found: list[int] = []
    bf = chess.square_file(bk)
    br = chess.square_rank(bk)
    for df, dr in KNIGHT_DELTAS:
        sf, sr = bf + df, br + dr
        if not (0 <= sf <= 7 and 0 <= sr <= 7):
            continue
        dest = chess.square(sf, sr)
        if coord(dest, barrier) != target_b:
            continue
        dest_slide = coord(dest, slide)
        if towards_high and dest_slide > bk_slide:
            found.append(dest)
        elif (not towards_high) and dest_slide < bk_slide:
            found.append(dest)
    return found


def keeps_own_side(wk: int, dest: int, rook: int, bk: int, play: str) -> bool:
    """The king step stays on our king's side of the rook line, outside the cage.

    The line is the rook's rank in rank play and the rook's file in file play.
    """
    barrier = BARRIER[play]
    wr = coord(wk, barrier)
    rr = coord(rook, barrier)
    dr = coord(dest, barrier)
    br = coord(bk, barrier)
    if wr == rr or dr == rr:
        return False
    if (wr > rr) != (dr > rr):
        return False
    # On Black's side of the cutting line the king would be inside the cage.
    if (dr > rr) == (br > rr):
        return False
    return True


def in_opposition(wk: int, bk: int, play: str) -> bool:
    """Rank play: same file, one square between. File play: same rank, one between."""
    if play == "rank":
        return (
            chess.square_file(wk) == chess.square_file(bk)
            and abs(chess.square_rank(wk) - chess.square_rank(bk)) == 2
        )
    return (
        chess.square_rank(wk) == chess.square_rank(bk)
        and abs(chess.square_file(wk) - chess.square_file(bk)) == 2
    )


def one_square_tighten(ctx: Ctx, play: str) -> int | None:
    """The adjacent square in the tightening direction, if that square is a tighter cage."""
    barrier = BARRIER[play]
    old = cage_depth(ctx.wk, ctx.bk, ctx.rook, barrier)
    if old is None:
        return None
    rr = coord(ctx.rook, barrier)
    br = coord(ctx.bk, barrier)
    nr = rr + (1 if br > rr else -1)
    if not 0 <= nr <= 7:
        return None
    dest = set_coord(ctx.rook, barrier, nr)
    if dest in (ctx.wk, ctx.bk):
        return None
    nd = cage_depth(ctx.wk, ctx.bk, dest, barrier)
    if nd is None or nd >= old:
        return None
    return dest


def farther_end_squares(ctx: Ctx, play: str) -> list[int]:
    """End of the rank (rank play) or file (file play) farther from the black king."""
    slide = SLIDE[play]
    squares = []
    for edge in farther_edges(ctx.bk, slide):
        squares.append(set_coord(ctx.rook, slide, edge))
    return squares


def wait_squares(ctx: Ctx, play: str) -> list[int]:
    """FR6/FF6 square: farther edge, or one square inward if the rook is already there."""
    slide = SLIDE[play]
    rc = coord(ctx.rook, slide)
    squares = []
    for edge in farther_edges(ctx.bk, slide):
        if rc == edge:
            inward = 1 if edge == 0 else 6
            squares.append(set_coord(ctx.rook, slide, inward))
        else:
            squares.append(set_coord(ctx.rook, slide, edge))
    return squares


def check_square(ctx: Ctx, play: str) -> int:
    if play == "rank":
        return chess.square(chess.square_file(ctx.rook), chess.square_rank(ctx.bk))
    return chess.square(chess.square_file(ctx.bk), chess.square_rank(ctx.rook))


def edge_mate(dest: int, play: str) -> bool:
    if play == "rank":
        return chess.square_rank(dest) in (0, 7)
    return chess.square_file(dest) in (0, 7)


def normalize_state(state: dict | None) -> dict:
    if state is None:
        return dict(START_STATE)
    phase = state.get("phase", "zero")
    known = {"zero", "one", "two", "three", "q1", "q2", "done", "gap"}
    if phase not in known:
        raise MethodError(f"Unknown phase {phase!r}.")
    play = state.get("play")
    if play not in (None, "rank", "file"):
        raise MethodError(f"Unknown play {play!r}.")
    step = state.get("sequence_step")
    if step is not None and step not in (1, 2, 3):
        raise MethodError(f"Unknown sequence step {step!r}.")
    out = {
        "phase": phase,
        "rule": state.get("rule"),
        "play": play,
        "sequence_step": step,
    }
    if state.get("reason"):
        out["reason"] = state["reason"]
    return out


def parse_state(text: str) -> dict:
    raw = text.strip()
    if not raw:
        return dict(START_STATE)
    if raw.startswith("{"):
        try:
            loaded = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise MethodError(f"State JSON could not be read: {exc}") from exc
        if not isinstance(loaded, dict):
            raise MethodError("State JSON must be an object.")
        return normalize_state(loaded)
    t = raw.lower()
    if t == "start":
        return dict(START_STATE)
    if t == "b1":
        return {"phase": "one", "rule": "B1", "play": None, "sequence_step": None}
    if t == "phase2":
        return {"phase": "two", "rule": "S1", "play": None, "sequence_step": None}
    if t == "done":
        return {"phase": "done", "rule": None, "play": None, "sequence_step": None}
    if t == "gap":
        return {"phase": "gap", "rule": None, "play": None, "sequence_step": None}
    if t in ("rank", "file"):
        rule = "FR1" if t == "rank" else "FF1"
        return {"phase": "three", "rule": rule, "play": t, "sequence_step": None}
    if t.startswith("q1:") or t.startswith("q2:"):
        kind, _, step_s = t.partition(":")
        try:
            step = int(step_s)
        except ValueError as exc:
            raise MethodError(f"Bad sequence state {raw!r}.") from exc
        phase = "q1" if kind == "q1" else "q2"
        rule = "Q1" if kind == "q1" else "Q2"
        return {"phase": phase, "rule": rule, "play": None, "sequence_step": step}
    if ":" in t:
        play, _, rule = t.partition(":")
        if play in ("rank", "file"):
            return {
                "phase": "three",
                "rule": rule.upper(),
                "play": play,
                "sequence_step": None,
            }
    raise MethodError(f"Unrecognised state {raw!r}.")


def state_compact(state: dict) -> str:
    phase = state.get("phase")
    if phase == "zero":
        return "start"
    if phase == "q1":
        return f"q1:{state.get('sequence_step')}"
    if phase == "q2":
        return f"q2:{state.get('sequence_step')}"
    if phase == "one":
        return "b1"
    if phase == "two":
        return "phase2"
    if phase == "three":
        play = state.get("play")
        rule = state.get("rule")
        default = "FR1" if play == "rank" else "FF1"
        if rule == default:
            return str(play)
        return f"{play}:{rule}"
    if phase == "done":
        return "done"
    if phase == "gap":
        return "gap"
    return json.dumps(state, sort_keys=True)


def blank_result(board: chess.Board, state: dict) -> dict:
    return {
        "fen": board.fen(),
        "state": state_compact(state),
        "candidates": [],
        "gaps": [],
        "trace": [],
        "terminal": None,
    }


def locate(board: chess.Board) -> tuple[int, int, int]:
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    other = False
    for piece in board.piece_map().values():
        if piece.piece_type == chess.KING:
            continue
        if piece.color == chess.WHITE and piece.piece_type == chess.ROOK:
            continue
        other = True
        break
    if wk is None or bk is None or len(rooks) != 1 or other:
        raise MethodError(
            "The method is White's king and rook against Black's king. "
            "This position has different material."
        )
    return wk, bk, rooks[0]


def make_candidate(
    ctx: Ctx,
    move: chess.Move,
    rule: str,
    play: str | None,
    phase2_rule: str | None,
    next_state: dict,
    note: str,
) -> dict:
    return {
        "uci": move.uci(),
        "san": ctx.board.san(move),
        "rule": rule,
        "play": play,
        "phase2_rule": phase2_rule,
        "next_state": next_state,
        "next": state_compact(next_state),
        "note": note,
    }


def finish(ctx: Ctx, state: dict, candidates: list[dict], gaps: list[str]) -> dict:
    result = blank_result(ctx.board, state)
    result["candidates"] = candidates
    result["gaps"] = gaps
    result["trace"] = ctx.trace
    return result


def q_condition(ctx: Ctx, kind: str) -> bool:
    wk, bk, rook = ctx.wk, ctx.bk, ctx.rook
    if bk not in CORNER_SET:
        return False
    if kind == "Q1":
        if chess.square_rank(wk) != chess.square_rank(bk):
            return False
        if abs(chess.square_file(wk) - chess.square_file(bk)) != 2:
            return False
        return abs(chess.square_rank(rook) - chess.square_rank(bk)) == 1
    if chess.square_file(wk) != chess.square_file(bk):
        return False
    if abs(chess.square_rank(wk) - chess.square_rank(bk)) != 2:
        return False
    return abs(chess.square_file(rook) - chess.square_file(bk)) == 1


def q_squares(ctx: Ctx, kind: str, step: int) -> list[int]:
    bk, rook = ctx.bk, ctx.rook
    if kind == "Q1":
        if step == 1:
            kr = chess.square_rank(bk)
            rr = chess.square_rank(rook)
            nr = rr + (1 if rr > kr else -1)
            if not 0 <= nr <= 7:
                return []
            return [chess.square(chess.square_file(rook), nr)]
        if step == 2:
            return [
                chess.square(f, chess.square_rank(rook))
                for f in step_farther(chess.square_file(rook), chess.square_file(bk))
            ]
        return [chess.square(chess.square_file(bk), chess.square_rank(rook))]
    if step == 1:
        kf = chess.square_file(bk)
        rf = chess.square_file(rook)
        nf = rf + (1 if rf > kf else -1)
        if not 0 <= nf <= 7:
            return []
        return [chess.square(nf, chess.square_rank(rook))]
    if step == 2:
        return [
            chess.square(chess.square_file(rook), r)
            for r in step_farther(chess.square_rank(rook), chess.square_rank(bk))
        ]
    return [chess.square(chess.square_file(rook), chess.square_rank(bk))]


SEQUENCE_NOTE = {
    ("Q1", 1): "rook along its file, one rank farther from the kings' rank",
    ("Q1", 2): "rook along its rank, one file farther from the black king",
    ("Q1", 3): "rook along its rank onto the black king's file; prescribed mate",
    ("Q2", 1): "rook along its rank, one file farther from the kings' file",
    ("Q2", 2): "rook along its file, one rank farther from the black king",
    ("Q2", 3): "rook along its file onto the black king's rank; prescribed mate",
}


def sequence_next(kind: str, step: int, ctx: Ctx, move: chess.Move) -> tuple[dict, str]:
    phase = "q1" if kind == "Q1" else "q2"
    note = SEQUENCE_NOTE[(kind, step)]
    if step < 3:
        nxt = {
            "phase": phase,
            "rule": kind,
            "play": None,
            "sequence_step": step + 1,
        }
        return nxt, note
    probe = ctx.board.copy(stack=False)
    probe.push(move)
    if probe.is_checkmate():
        nxt = {"phase": "done", "rule": None, "play": None, "sequence_step": None}
        return nxt, note + ", and it is checkmate"
    reason = (
        f"{kind}.3 is prescribed as mate, but after {move.uci()} "
        "the position is not checkmate. No continuation is written."
    )
    nxt = {
        "phase": "gap",
        "rule": None,
        "play": None,
        "sequence_step": None,
        "reason": reason,
    }
    return nxt, reason


def play_sequence(ctx: Ctx, kind: str, step: int) -> list[dict]:
    if step not in (1, 2, 3):
        raise MethodError(f"{kind} has no step {step}.")
    squares = q_squares(ctx, kind, step)
    out = []
    for dest in squares:
        move = ctx.move_to(ctx.rook, dest)
        if move is None:
            ctx.say(
                f"{kind}.{step} square {chess.square_name(dest)} is not a legal rook move"
            )
            continue
        nxt, note = sequence_next(kind, step, ctx, move)
        out.append(
            make_candidate(ctx, move, f"{kind}.{step}", None, None, nxt, note)
        )
    out.sort(key=lambda c: c["uci"])
    return out


def rule_b1(ctx: Ctx) -> list[tuple[chess.Move, str]]:
    best_rank: tuple[int, list[chess.Move]] | None = None
    best_file: tuple[int, list[chess.Move]] | None = None
    for move in ctx.rook_moves():
        dest = move.to_square
        rd = cage_after_our_move(ctx.wk, ctx.bk, dest, RANK)
        fd = cage_after_our_move(ctx.wk, ctx.bk, dest, FILE)
        if rd is not None:
            if best_rank is None or rd < best_rank[0]:
                best_rank = (rd, [move])
            elif rd == best_rank[0]:
                best_rank[1].append(move)
        if fd is not None:
            if best_file is None or fd < best_file[0]:
                best_file = (fd, [move])
            elif fd == best_file[0]:
                best_file[1].append(move)
    found: list[tuple[chess.Move, str]] = []
    seen: set[str] = set()
    if best_rank is not None:
        depth, moves = best_rank
        for move in moves:
            seen.add(move.uci())
            found.append((move, f"smallest rank cage, depth {depth}"))
    if best_file is not None:
        depth, moves = best_file
        for move in moves:
            if move.uci() in seen:
                continue
            found.append((move, f"smallest file cage, depth {depth}"))
    return found


def rule_b2(ctx: Ctx) -> list[tuple[chess.Move, str]]:
    targets = empty_edge_squares(ctx.wk, ctx.bk)
    found = []
    for move in ctx.rook_moves():
        dest = move.to_square
        if dest not in targets:
            continue
        if attacked_by_king(ctx.bk, dest):
            continue
        found.append((move, f"empty edge square {chess.square_name(dest)}"))
    return found


def b2_condition(ctx: Ctx) -> bool:
    return (not on_empty_edge(ctx.wk, ctx.bk, ctx.rook)) and ctx.rook not in CORNER_SET


def rule_corners(ctx: Ctx, other_only: bool) -> list[tuple[chess.Move, str]]:
    found = []
    for move in ctx.rook_moves():
        dest = move.to_square
        if dest not in CORNER_SET:
            continue
        if other_only and dest == ctx.rook:
            continue
        if attacked_by_king(ctx.bk, dest):
            continue
        found.append((move, f"corner {chess.square_name(dest)}"))
    return found


def b3_condition(ctx: Ctx) -> bool:
    return ctx.rook not in CORNER_SET


def pack_build(
    ctx: Ctx,
    rule: str,
    pairs: list[tuple[chess.Move, str]],
    play: str | None,
    phase2_rule: str | None,
    next_of: Callable[[chess.Move], dict],
) -> list[dict]:
    out = []
    for move, note in pairs:
        out.append(
            make_candidate(ctx, move, rule, play, phase2_rule, next_of(move), note)
        )
    out.sort(key=lambda c: c["uci"])
    return out


def phase_one_state() -> dict:
    return {"phase": "one", "rule": "B1", "play": None, "sequence_step": None}


def phase_two_state() -> dict:
    return {"phase": "two", "rule": "S1", "play": None, "sequence_step": None}


def run_phase_one(ctx: Ctx, state: dict) -> list[dict]:
    start = state.get("rule") or "B1"
    spec = (
        ("B1", None, rule_b1, phase_two_state),
        ("B2", b2_condition, rule_b2, phase_one_state),
        ("B3", b3_condition, lambda c: rule_corners(c, False), phase_one_state),
        ("B4", None, lambda c: rule_corners(c, True), phase_one_state),
    )
    started = False
    for name, cond, fn, nxt_fn in spec:
        if name == start:
            started = True
        if not started:
            continue
        if cond is not None and not cond(ctx):
            ctx.say(f"{name} skipped: its condition does not hold")
            continue
        pairs = fn(ctx)
        if not pairs:
            ctx.say(f"{name} supplies no candidate")
            continue
        ctx.say(f"{name} supplies {len(pairs)} candidate(s)")

        def next_of(move: chess.Move, factory=nxt_fn) -> dict:
            return factory()

        return pack_build(ctx, name, pairs, None, None, next_of)
    if not started:
        raise MethodError(f"Phase one cannot resume at {start!r}.")
    return []


def rule_tighten(ctx: Ctx, play: str) -> list[tuple[chess.Move, str]]:
    barrier = BARRIER[play]
    old = cage_depth(ctx.wk, ctx.bk, ctx.rook, barrier)
    if old is None:
        return []
    best: tuple[int, list[chess.Move]] | None = None
    for move in ctx.rook_moves():
        dest = move.to_square
        if attacked_by_king(ctx.bk, dest):
            continue
        nd = cage_depth(ctx.wk, ctx.bk, dest, barrier)
        if nd is None or nd >= old:
            continue
        if best is None or nd < best[0]:
            best = (nd, [move])
        elif nd == best[0]:
            best[1].append(move)
    if best is None:
        return []
    depth, moves = best
    return [(m, f"tighten the {play} cage to depth {depth}") for m in moves]


def rule_tighten_attacked(ctx: Ctx, play: str) -> list[tuple[chess.Move, str]]:
    dest = one_square_tighten(ctx, play)
    if dest is None or not attacked_by_king(ctx.bk, dest):
        return []
    if ctx.move_to(ctx.rook, dest) is None:
        return []
    found = []
    for sq in farther_end_squares(ctx, play):
        move = ctx.move_to(ctx.rook, sq)
        if move is None:
            continue
        found.append(
            (
                move,
                "the one-square tightening square is attacked; "
                f"rook to {chess.square_name(sq)}",
            )
        )
    return found


def rule_evade(ctx: Ctx, play: str) -> list[tuple[chess.Move, str]]:
    if not attacked_by_king(ctx.bk, ctx.rook):
        return []
    line = "rank" if play == "rank" else "file"
    found = []
    for sq in farther_end_squares(ctx, play):
        move = ctx.move_to(ctx.rook, sq)
        if move is None:
            continue
        found.append(
            (move, f"black king attacks the rook; end of the {line} {chess.square_name(sq)}")
        )
    return found


def rule_check(ctx: Ctx, play: str) -> list[tuple[chess.Move, str]]:
    if not in_opposition(ctx.wk, ctx.bk, play):
        return []
    dest = check_square(ctx, play)
    move = ctx.move_to(ctx.rook, dest)
    if move is None or not ctx.board.gives_check(move):
        return []
    if edge_mate(dest, play):
        note = f"opposition check on {chess.square_name(dest)}; prescribed as mate"
    else:
        resume = "FR3" if play == "rank" else "FF3"
        note = (
            f"opposition check on {chess.square_name(dest)}; "
            f"not an edge mate, resume at {resume}"
        )
    return [(move, note)]


def rule_approach(ctx: Ctx, play: str) -> list[tuple[chess.Move, str]]:
    targets = king_targets(ctx.wk, ctx.bk, ctx.rook, play)
    if not targets:
        return []
    found = []
    for target in targets:
        if ctx.wk == target:
            continue
        step = step_towards(ctx.wk, target)
        if step is None or not keeps_own_side(ctx.wk, step, ctx.rook, ctx.bk, play):
            continue
        move = ctx.move_to(ctx.wk, step)
        if move is None:
            continue
        found.append(
            (
                move,
                f"king toward {chess.square_name(target)} "
                f"by stepping to {chess.square_name(step)}",
            )
        )
    return found


def rule_wait(ctx: Ctx, play: str) -> list[tuple[chess.Move, str]]:
    found = []
    for sq in wait_squares(ctx, play):
        move = ctx.move_to(ctx.rook, sq)
        if move is None:
            continue
        found.append((move, f"wait, rook to {chess.square_name(sq)}"))
    return found


LINE_FNS = {
    "FR1": rule_tighten,
    "FR2": rule_tighten_attacked,
    "FR3": rule_evade,
    "FR4": rule_check,
    "FR5": rule_approach,
    "FR6": rule_wait,
    "FF1": rule_tighten,
    "FF2": rule_tighten_attacked,
    "FF3": rule_evade,
    "FF4": rule_check,
    "FF5": rule_approach,
    "FF6": rule_wait,
}


def line_next(rule: str, play: str, ctx: Ctx, move: chess.Move) -> dict:
    if rule in ("FR4", "FF4"):
        if edge_mate(move.to_square, play):
            probe = ctx.board.copy(stack=False)
            probe.push(move)
            if probe.is_checkmate():
                return {"phase": "done", "rule": None, "play": play, "sequence_step": None}
            reason = (
                f"{rule} prescribes mate on the edge, but after {move.uci()} "
                "the position is not checkmate. No continuation is written."
            )
            return {
                "phase": "gap",
                "rule": None,
                "play": play,
                "sequence_step": None,
                "reason": reason,
            }
        resume = "FR3" if rule == "FR4" else "FF3"
        return {"phase": "three", "rule": resume, "play": play, "sequence_step": None}
    resume = "FR1" if play == "rank" else "FF1"
    return {"phase": "three", "rule": resume, "play": play, "sequence_step": None}


def run_line(ctx: Ctx, play: str, start: str, phase2_rule: str | None) -> list[dict]:
    order = RANK_RULES if play == "rank" else FILE_RULES
    if start not in order:
        raise MethodError(f"Cannot resume {play} play at {start!r}.")
    started = False
    for name in order:
        if name == start:
            started = True
        if not started:
            continue
        pairs = LINE_FNS[name](ctx, play)
        if not pairs:
            ctx.say(f"{name} supplies no candidate")
            continue
        ctx.say(f"{name} supplies {len(pairs)} candidate(s)")

        def next_of(move: chess.Move, rule_name=name) -> dict:
            return line_next(rule_name, play, ctx, move)

        return pack_build(ctx, name, pairs, play, phase2_rule, next_of)
    return []


def cages_now(ctx: Ctx) -> tuple[int | None, int | None]:
    return (
        cage_depth(ctx.wk, ctx.bk, ctx.rook, RANK),
        cage_depth(ctx.wk, ctx.bk, ctx.rook, FILE),
    )


def run_phase_two(ctx: Ctx) -> tuple[list[dict], list[str]]:
    rd, fd = cages_now(ctx)
    if rd is None and fd is None:
        return [], [
            "Phase two was reached and there is no cage. No recovery is written."
        ]
    if rd is not None and fd is None:
        branches = [("S1", "rank")]
        ctx.say(f"S1: only a rank cage, depth {rd}")
    elif fd is not None and rd is None:
        branches = [("S2", "file")]
        ctx.say(f"S2: only a file cage, depth {fd}")
    else:
        branches = [("S3", "rank"), ("S3", "file")]
        ctx.say(f"S3: both cages, rank depth {rd}, file depth {fd}; either play is free")
    found: list[dict] = []
    gaps: list[str] = []
    for srule, play in branches:
        start = "FR1" if play == "rank" else "FF1"
        ctx.say(f"phase three, {play} play, from {start}")
        batch = run_line(ctx, play, start, srule)
        if not batch:
            gaps.append(
                f"{srule} chose {play} play, and the {play} rules supplied no move."
            )
            continue
        found.extend(batch)
    return found, gaps


def run_phase_zero(ctx: Ctx) -> tuple[list[dict], list[str]]:
    if q_condition(ctx, "Q1"):
        ctx.say("Q1 condition holds: corner, kings share a rank, rook on the neighbouring rank")
        found = play_sequence(ctx, "Q1", 1)
        if not found:
            return [], [
                "Q1's position condition holds, but step 1 is not a legal move. "
                "The instructions say to check Q2 only when the Q1 condition does not hold."
            ]
        return found, []
    ctx.say("Q1 does not apply")
    if q_condition(ctx, "Q2"):
        ctx.say("Q2 condition holds: corner, kings share a file, rook on the neighbouring file")
        found = play_sequence(ctx, "Q2", 1)
        if not found:
            return [], [
                "Q2's position condition holds, but step 1 is not a legal move. "
                "No fallback after a failed Q2 step is written."
            ]
        return found, []
    ctx.say("Q2 does not apply; proceed to phase one")
    return drive(ctx, phase_one_state())


def drive(ctx: Ctx, state: dict) -> tuple[list[dict], list[str]]:
    phase = state["phase"]
    if phase == "done":
        return [], ["The remembered state is done. The mating move was already chosen."]
    if phase == "gap":
        reason = state.get("reason") or (
            "The previous move has no written continuation, so no next move is chosen."
        )
        return [], [reason]
    if phase == "zero":
        return run_phase_zero(ctx)
    if phase == "q1":
        step = state.get("sequence_step")
        ctx.say(f"continuing Q1 at step {step}; the corner condition is not rechecked")
        found = play_sequence(ctx, "Q1", step)
        if not found:
            return [], [
                f"Q1 step {step} has no legal move. The sequence does not name a fallback."
            ]
        return found, []
    if phase == "q2":
        step = state.get("sequence_step")
        ctx.say(f"continuing Q2 at step {step}; the corner condition is not rechecked")
        found = play_sequence(ctx, "Q2", step)
        if not found:
            return [], [
                f"Q2 step {step} has no legal move. The sequence does not name a fallback."
            ]
        return found, []
    if phase == "one":
        rd, fd = cages_now(ctx)
        if rd is not None or fd is not None:
            ctx.say(
                "Phase one entry fails because a cage exists "
                f"(rank depth {rd}, file depth {fd}). "
                "That result can be Black's reply. Skip to phase two."
            )
            return run_phase_two(ctx)
        ctx.say("Phase one: there is no cage")
        found = run_phase_one(ctx, state)
        if not found:
            return [], ["Phase one rules B1–B4 supplied no move."]
        return found, []
    if phase == "two":
        return run_phase_two(ctx)
    if phase == "three":
        play = state.get("play")
        if play not in ("rank", "file"):
            return [], [
                "Phase three requires rank or file play to have been chosen. It has not."
            ]
        start = state.get("rule") or ("FR1" if play == "rank" else "FF1")
        ctx.say(f"phase three kept {play} play, resuming at {start}")
        found = run_line(ctx, play, start, None)
        if not found:
            return [], [
                f"Phase three ({play} play) from {start} supplied no move. "
                "No change of phase is written."
            ]
        return found, []
    raise MethodError(f"Unhandled phase {phase!r}.")


def select(board: chess.Board, state: dict | None = None, explain: bool = True) -> dict:
    """Return every candidate of the first applicable rule, with remembered state."""
    state = normalize_state(state)
    if board.turn != chess.WHITE:
        raise MethodError("The method chooses a move only when White is to move.")
    wk, bk, rook = locate(board)
    if board.status() != chess.STATUS_VALID:
        raise MethodError(
            "This is not a legal chess position. "
            f"python-chess status flags: {int(board.status())}."
        )
    result = blank_result(board, state)
    if board.is_checkmate():
        result["terminal"] = "checkmate"
        result["gaps"] = ["The side to move is already checkmated."]
        return result
    if board.is_stalemate():
        result["terminal"] = "stalemate"
        result["gaps"] = ["The side to move is already stalemated."]
        return result
    ctx = Ctx(board, wk, bk, rook, explain)
    if board.halfmove_clock:
        ctx.say(
            "The half-move clock is not zero. The instructions assume it is zero; "
            "it is not used to select or reject a move."
        )
    candidates, gaps = drive(ctx, state)
    result["candidates"] = candidates
    result["gaps"] = gaps
    result["trace"] = ctx.trace
    return result


def select_fen(fen: str, state: dict | None = None, explain: bool = True) -> dict:
    try:
        board = chess.Board(fen)
    except ValueError as exc:
        raise MethodError(f"Could not parse FEN: {exc}") from exc
    return select(board, state, explain=explain)


def format_result(result: dict) -> str:
    lines = [
        f"fen: {result['fen']}",
        f"state: {result['state']}",
    ]
    if result["terminal"]:
        lines.append(f"terminal: {result['terminal']}")
    candidates = result["candidates"]
    lines.append(f"candidates: {len(candidates)}")
    for i, cand in enumerate(candidates, 1):
        via = f" via {cand['phase2_rule']}" if cand.get("phase2_rule") else ""
        play = f" play={cand['play']}" if cand.get("play") else ""
        lines.append(
            f"  {i}. {cand['uci']}  {cand['san']}  rule={cand['rule']}{via}{play}  next={cand['next']}"
        )
        lines.append(f"     {cand['note']}")
    if result["gaps"]:
        lines.append("gaps:")
        for gap in result["gaps"]:
            lines.append(f"  - {gap}")
    if result["trace"]:
        lines.append("trace:")
        for row in result["trace"]:
            lines.append(f"  - {row}")
    return "\n".join(lines)


def place(wk: str | int, bk: str | int, rook: str | int) -> chess.Board:
    board = chess.Board("8/8/8/8/8/8/8/8 w - - 0 1")
    wks = wk if isinstance(wk, int) else chess.parse_square(wk)
    bks = bk if isinstance(bk, int) else chess.parse_square(bk)
    rks = rook if isinstance(rook, int) else chess.parse_square(rook)
    board.set_piece_at(wks, chess.Piece.from_symbol("K"))
    board.set_piece_at(bks, chess.Piece.from_symbol("k"))
    board.set_piece_at(rks, chess.Piece.from_symbol("R"))
    return board


def _ucis(result: dict) -> list[str]:
    return sorted(c["uci"] for c in result["candidates"])


def _rules(result: dict) -> list[str]:
    return [c["rule"] for c in result["candidates"]]


def check_examples() -> None:
    # Instruction examples: rook rank 7, black king rank 8, depth one.
    depth = cage_depth(chess.E1, chess.E8, chess.E7, RANK)
    assert depth == 1, depth
    depth = cage_depth(chess.A4, chess.H4, chess.G4, FILE)
    assert depth == 1, depth
    assert cage_depth(chess.E8, chess.E8, chess.E7, RANK) is None
    assert cage_depth(chess.E6, chess.E8, chess.E4, RANK) is None  # same side
    assert cage_depth(chess.E4, chess.E8, chess.E4, RANK) is None  # our king on the line

    # Hanging rook is not a cage once it is Black to move; a protected rook is.
    assert black_can_capture_rook(chess.A1, chess.E8, chess.D7)
    assert cage_after_our_move(chess.A1, chess.E8, chess.D7, RANK) is None
    assert not black_can_capture_rook(chess.E6, chess.E8, chess.D7)
    assert cage_after_our_move(chess.E6, chess.E8, chess.D7, RANK) == 1

    # B1 drops an unprotected attacked square and keeps the next-smallest cage.
    hanging = select(place("f5", "e8", "d4"))
    assert _ucis(hanging) == ["d4d6"], hanging
    assert hanging["candidates"][0]["rule"] == "B1"
    assert "rank" in hanging["candidates"][0]["note"]
    assert "depth 2" in hanging["candidates"][0]["note"]

    protected = select(place("e6", "e8", "d4"))
    assert _ucis(protected) == ["d4d7"], protected
    assert "depth 1" in protected["candidates"][0]["note"]

    # Both orientations are free even when their depths differ.
    both = select(place("e6", "g8", "d4"))
    both_map = {c["uci"]: c["note"] for c in both["candidates"]}
    assert both_map == {
        "d4d7": "smallest rank cage, depth 1",
        "d4f4": "smallest file cage, depth 2",
    }, both_map

    # B2: the only cage square is an unprotected capture, so the rook goes to an empty edge.
    # The kings have one rank between them and no file between them.
    edges = select(place("b4", "c6", "d2"))
    assert _ucis(edges) == ["d2a2", "d2d1", "d2d8", "d2h2"], edges
    assert {c["rule"] for c in edges["candidates"]} == {"B2"}

    # Rook already on an empty edge, and the only cage square can be captured.
    corners = select(place("c4", "b6", "a2"))
    assert _ucis(corners) == ["a2a1", "a2a8"], corners
    assert {c["rule"] for c in corners["candidates"]} == {"B3"}

    # A cage already present at a phase-one resume is Black's goal: skip to phase two.
    boarded = place("b2", "f8", "d4")
    skipped = select(boarded, parse_state("b1"))
    assert "B1" not in _rules(skipped), skipped
    kinds = {(c["rule"], c["play"], c["phase2_rule"]) for c in skipped["candidates"]}
    assert ("FR1", "rank", "S3") in kinds, skipped
    assert ("FF1", "file", "S3") in kinds, skipped

    # FR3 before the later rank rules when the black king attacks the rook.
    # The king stands diagonally so the rook is attacked and is not giving check.
    evade = select(place("e5", "f8", "e7"))
    assert _rules(evade) == ["FR3"], evade
    assert _ucis(evade) == ["e7a7"], evade
    assert evade["candidates"][0]["next"] == "rank"

    # FR4 opposition check is not on an edge rank, so the resume is FR3.
    check = select(place("e3", "e5", "a4"))
    assert _rules(check) == ["FR4"], check
    assert _ucis(check) == ["a4a5"], check
    assert check["candidates"][0]["next"] == "rank:FR3"

    # File-play mirror of that opposition check.
    mirrored = select(place("c5", "e5", "d1"))
    assert _rules(mirrored) == ["FF4"], mirrored
    assert _ucis(mirrored) == ["d1e1"], mirrored
    assert mirrored["candidates"][0]["next"] == "file:FF3"

    # FR5 steps toward the knight-move target.
    approach = select(place("a5", "e8", "a7"))
    assert _rules(approach) == ["FR5"], approach
    assert _ucis(approach) == ["a5b6"], approach
    assert "d6" in approach["candidates"][0]["note"]

    # Already on the target: FR5 does not apply; FR6 waits.
    waiting = select(place("d6", "e8", "a7"))
    assert _rules(waiting) == ["FR6"], waiting
    assert _ucis(waiting) == ["a7b7"], waiting

    # Canonical Q1 line. Step 2 reverses because the farther file would leave the board.
    q1 = select(place("f8", "h8", "a7"))
    assert _ucis(q1) == ["a7a6"], q1
    assert q1["candidates"][0]["rule"] == "Q1.1"
    assert q1["candidates"][0]["next"] == "q1:2"
    board = place("f8", "h8", "a7")
    board.push(chess.Move.from_uci("a7a6"))
    black = list(board.legal_moves)
    assert [m.uci() for m in black] == ["h8h7"], [m.uci() for m in black]
    board.push(black[0])
    q1b = select(board, parse_state("q1:2"))
    assert _ucis(q1b) == ["a6b6"], q1b
    board.push(chess.Move.from_uci("a6b6"))
    replies = list(board.legal_moves)
    assert replies, "Black has no reply before Q1 step 3"
    mates = 0
    for reply in replies:
        probe = board.copy(stack=False)
        probe.push(reply)
        step3 = select(probe, parse_state("q1:3"))
        assert _rules(step3) == ["Q1.3"], step3
        assert len(step3["candidates"]) == 1
        played = probe.copy(stack=False)
        played.push(chess.Move.from_uci(step3["candidates"][0]["uci"]))
        if played.is_checkmate():
            mates += 1
            assert step3["candidates"][0]["next"] == "done"
    assert mates == len(replies)


def _valid_krk(wk: int, bk: int, rook: int) -> chess.Board | None:
    if len({wk, bk, rook}) < 3:
        return None
    if chess.square_distance(wk, bk) <= 1:
        return None
    board = place(wk, bk, rook)
    # A rook check with White to move is an illegal position.
    if board.status() != chess.STATUS_VALID:
        return None
    return board


def census() -> dict:
    """Count positions in which a phase that should move supplies none."""
    summary = {
        "valid": 0,
        "start_gaps": [],
        "phase_one_gaps": [],
        "rank_gaps": [],
        "file_gaps": [],
        "rank_from_fr3_gaps": [],
        "target_missing_when_fr5_or_later": [],
        "rank_rule_hist": {},
        "q": {},
    }
    for wk in chess.SQUARES:
        for bk in chess.SQUARES:
            for rook in chess.SQUARES:
                board = _valid_krk(wk, bk, rook)
                if board is None:
                    continue
                summary["valid"] += 1
                fen = board.fen()
                started = select(board, explain=False)
                if not started["candidates"]:
                    if len(summary["start_gaps"]) < 8:
                        summary["start_gaps"].append({"fen": fen, "gaps": started["gaps"]})
                rd = cage_depth(wk, bk, rook, RANK)
                fd = cage_depth(wk, bk, rook, FILE)
                if rd is None and fd is None and not q_condition_squares(wk, bk, rook):
                    phase_one = select(board, parse_state("b1"), explain=False)
                    if not phase_one["candidates"]:
                        if len(summary["phase_one_gaps"]) < 8:
                            summary["phase_one_gaps"].append(
                                {"fen": fen, "gaps": phase_one["gaps"]}
                            )
                if rd is not None:
                    ranked = select(board, parse_state("rank"), explain=False)
                    rule = ranked["candidates"][0]["rule"] if ranked["candidates"] else "NONE"
                    summary["rank_rule_hist"][rule] = summary["rank_rule_hist"].get(rule, 0) + 1
                    if not ranked["candidates"] and len(summary["rank_gaps"]) < 8:
                        summary["rank_gaps"].append({"fen": fen, "gaps": ranked["gaps"]})
                    if rule in ("FR5", "FR6", "NONE"):
                        targets = king_targets(wk, bk, rook, "rank")
                        if not targets and len(summary["target_missing_when_fr5_or_later"]) < 8:
                            summary["target_missing_when_fr5_or_later"].append(fen)
                    resumed = select(board, parse_state("rank:FR3"), explain=False)
                    if not resumed["candidates"] and len(summary["rank_from_fr3_gaps"]) < 8:
                        summary["rank_from_fr3_gaps"].append(fen)
                if fd is not None:
                    filed = select(board, parse_state("file"), explain=False)
                    if not filed["candidates"] and len(summary["file_gaps"]) < 8:
                        summary["file_gaps"].append({"fen": fen, "gaps": filed["gaps"]})
    summary["q"] = enumerate_corner_sequences()
    return summary


def q_condition_squares(wk: int, bk: int, rook: int) -> bool:
    if bk not in CORNER_SET:
        return False
    rank_share = (
        chess.square_rank(wk) == chess.square_rank(bk)
        and abs(chess.square_file(wk) - chess.square_file(bk)) == 2
        and abs(chess.square_rank(rook) - chess.square_rank(bk)) == 1
    )
    file_share = (
        chess.square_file(wk) == chess.square_file(bk)
        and abs(chess.square_rank(wk) - chess.square_rank(bk)) == 2
        and abs(chess.square_file(rook) - chess.square_file(bk)) == 1
    )
    return rank_share or file_share


def enumerate_corner_sequences() -> dict:
    """Play every legal Q1 and Q2 tree. Black plays every legal reply."""
    report = {}
    for kind in ("Q1", "Q2"):
        leaves = {"checkmate": 0, "not_mate": 0, "no_white_move": 0, "stalemate_before_step3": 0}
        examples = []
        roots = 0
        for wk in chess.SQUARES:
            for bk in CORNERS:
                for rook in chess.SQUARES:
                    board = _valid_krk(wk, bk, rook)
                    if board is None:
                        continue
                    ctx = Ctx(board, wk, bk, rook, False)
                    if not q_condition(ctx, kind):
                        continue
                    roots += 1
                    _walk_sequence(board, kind, 1, leaves, examples)
        report[kind] = {"roots": roots, "leaves": leaves, "examples": examples[:6]}
    return report


def _walk_sequence(
    board: chess.Board,
    kind: str,
    step: int,
    leaves: dict,
    examples: list,
) -> None:
    state = {
        "phase": "q1" if kind == "Q1" else "q2",
        "rule": kind,
        "play": None,
        "sequence_step": step,
    }
    # Step 1 is also what `start` selects; call the sequence directly so Q2 is
    # not skipped when a position somehow met both conditions (it cannot).
    if step == 1:
        result = select(board, {"phase": "zero", "rule": "Q1", "play": None, "sequence_step": None}, explain=False)
        result = {
            "candidates": [c for c in result["candidates"] if c["rule"].startswith(kind)]
        }
    else:
        result = select(board, state, explain=False)
    if not result["candidates"]:
        leaves["no_white_move"] += 1
        if len(examples) < 6:
            examples.append({"fen": board.fen(), "step": step, "event": "no white move"})
        return
    for cand in result["candidates"]:
        nxt = board.copy(stack=False)
        nxt.push(chess.Move.from_uci(cand["uci"]))
        if step == 3:
            if nxt.is_checkmate():
                leaves["checkmate"] += 1
            else:
                leaves["not_mate"] += 1
                if len(examples) < 6:
                    examples.append(
                        {
                            "fen": board.fen(),
                            "move": cand["uci"],
                            "event": "step 3 is not mate",
                            "child": nxt.fen(),
                        }
                    )
            continue
        if nxt.is_stalemate():
            leaves["stalemate_before_step3"] += 1
            if len(examples) < 6:
                examples.append({"fen": nxt.fen(), "step": step, "event": "stalemate"})
            continue
        for reply in list(nxt.legal_moves):
            after = nxt.copy(stack=False)
            after.push(reply)
            _walk_sequence(after, kind, step + 1, leaves, examples)


def run_self_check() -> dict:
    check_examples()
    print("example checks passed")
    print("running census of legal king-rook-king positions...")
    summary = census()
    brief = {
        "valid": summary["valid"],
        "start_gap_examples": summary["start_gaps"],
        "phase_one_gap_examples": summary["phase_one_gaps"],
        "rank_gap_examples": summary["rank_gaps"],
        "file_gap_examples": summary["file_gaps"],
        "rank_from_fr3_gap_examples": summary["rank_from_fr3_gaps"],
        "target_missing_examples": summary["target_missing_when_fr5_or_later"],
        "rank_rule_hist": summary["rank_rule_hist"],
        "q": summary["q"],
    }
    print(json.dumps(brief, indent=2))
    return brief


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Select KRK half-board moves.")
    parser.add_argument("fen", nargs="?", help="Position in FEN, White to move.")
    parser.add_argument(
        "--state",
        default="start",
        help="Remembered phase state. Default: start.",
    )
    parser.add_argument("--json", action="store_true", help="Print the result as JSON.")
    parser.add_argument(
        "--self-check",
        action="store_true",
        help="Run the instruction examples and a position census.",
    )
    args = parser.parse_args(argv)
    if args.self_check:
        run_self_check()
        return 0
    if not args.fen:
        parser.error("a FEN is required unless --self-check is set")
    try:
        result = select_fen(args.fen, parse_state(args.state))
    except MethodError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
