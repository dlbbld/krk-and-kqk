"""Exhaustive measurement of the R3-to-R2 restoration selector.

The selector in krk_quarter_r3r2.py is imported and not modified during the
run. krk_quarter.py, the original harness, the original report, and the
original result stay frozen; this file checks their hashes and writes only
its own log and result. Every permitted White candidate and every legal
Black reply is explored. A start succeeds only when every such continuation
ends in checkmate before a claimable draw.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from array import array
from collections import Counter, defaultdict, deque

import chess
import chess.pgn

from krk_quarter_r3r2 import GLOSS, initial_state, name_of, parse_sq, resolve

EXPECTED_HASHES = {
    r"C:\temp\krk-quarter-independent-2026-10-19\instructions.md":
        "EC7DEBE53851C4613ED3592B943A5A124353EE20F78EC40A8247CC1782497C84",
    r"C:\temp\krk-quarter-independent-2026-10-19\prompt.md":
        "A3570FB62EA6F8A2B273ACC24AAA398A9E43A3846E1894F324F9A836B339C54B",
    r"C:\temp\grok-krk-quarter\reading.md":
        "ADF668265F507C13F58F9CE9706F1982986466FCB3402C2CE5D6B94390B997AA",
    r"C:\temp\grok-krk-quarter\krk_quarter.py":
        "E04D0A779F502ADBED769D52695DD179FF7C9A785817E2DC0324822CF523FB4B",
    r"C:\temp\grok-krk-quarter\krk_quarter_r3r2.py":
        "4E11B3FB8ED194B7197F16D4DDE73DA7E3D5294EF8E1BB337E7B0BEE5C31CC7A",
    r"C:\temp\grok-krk-quarter\measure_krk.py":
        "BCA5DCF8610D271DE07C9965C39A78E74B673918CBFA2F6070CB8BEAF1C60794",
    r"C:\temp\grok-krk-quarter\measurement.md":
        "5ACDA5239CD4A558C9D15294DF4F410587FA0A6D0CA895CFAF899595D4999831",
    r"C:\temp\grok-krk-quarter\measure_result.json":
        "017669E0E579383845A2974E84F91FF753B279F65682DF436F99F67144E0D970",
    r"C:\temp\grok-krk-quarter\access.md":
        "5F85BB681DC97A593DA56A869575B659E0BF0A0FB82277A8DA00246A81783AC9",
    r"C:\temp\grok-krk-quarter\measure_progress.log":
        "6001EFCEC83FCBFDE14F12F9604A06C665C8CCFCB589AA1E5EC9003B0BD30D5C",
    r"C:\temp\grok-krk-quarter\measure_stdout.log":
        "797D0E540E1672A53A4A59FB8E1F1C4A32A00754B7BE25A51BF4A6FCD827D1AB",
}

LOG_PATH = r"C:\temp\grok-krk-quarter\measure_r3r2_progress.log"

# White move k is played at half-move clock 2*(k-1). The frozen mate search
# changes at clock 96 and 98, so White moves 49 and 50 are the clock-sensitive
# ones. Move 51 would be played at clock 100, which is already a fifty-move draw.
CLOCK_SAFE_ARRIVAL = 47
FIFTY_MOVES = 51

MODE_NAMES = ["start", "proceed", "continue", "mate", "b4_after", "done", "no_continuation"]
MODE_ID = {name: i for i, name in enumerate(MODE_NAMES)}
RULE_NAMES = [
    "",
    "Q1", "Q2", "Q3",
    "C1", "C2", "C3", "C4",
    "B1", "B2", "B3", "B4",
    "R1", "R2", "R3", "R4", "R5",
    "FR1", "FR2", "FR3", "FR4",
    "FF1", "FF2", "FF3", "FF4",
    "MR1", "MR2", "MF1", "MF2",
    "mate",
]
RULE_ID = {name: i for i, name in enumerate(RULE_NAMES)}
RULE_ID[None] = 0
MATE_RULES = {RULE_ID[name] for name in ("Q1", "Q2", "Q3", "C1", "B1", "mate")}
STATE_FIELDS = {"mode", "phase", "rule", "mate_remaining", "targets", "had_cage"}
TARGET_FIELDS = {"kind", "corner", "rook", "king", "edges", "ambiguous_both"}

T_MATE = 0
T_GOTO = 1
T_STALEMATE = 2
T_ROOK = 3
T_MISSING = 4
T_ILLEGAL = 5
T_ERROR = 6
T_WHITE_MATED = 7

R_MISSING = 1 << 0
R_ILLEGAL = 1 << 1
R_STALEMATE = 1 << 2
R_ROOK = 1 << 3
R_REPEAT = 1 << 4
R_FIFTY = 1 << 5
R_NONTERM = 1 << 6
R_ERROR = 1 << 7
R_WHITE_MATED = 1 << 8

REASON_NAME = [
    (R_MISSING, "missing_move"),
    (R_ILLEGAL, "illegal_move"),
    (R_STALEMATE, "stalemate"),
    (R_ROOK, "rook_lost"),
    (R_REPEAT, "repetition"),
    (R_FIFTY, "fifty_move"),
    (R_NONTERM, "non_terminating"),
    (R_ERROR, "selector_error"),
    (R_WHITE_MATED, "white_checkmated"),
]
EDGE_REASON = {
    T_STALEMATE: R_STALEMATE,
    T_ROOK: R_ROOK,
    T_MISSING: R_MISSING,
    T_ILLEGAL: R_ILLEGAL,
    T_ERROR: R_ERROR,
    T_WHITE_MATED: R_WHITE_MATED,
}
FAIL_KIND = {
    T_STALEMATE: "stalemate",
    T_ROOK: "rook_lost",
    T_MISSING: "missing_move",
    T_ILLEGAL: "illegal_move",
    T_ERROR: "selector_error",
    T_WHITE_MATED: "white_checkmated",
}

WK_PIECE = chess.Piece(chess.KING, chess.WHITE)
WR_PIECE = chess.Piece(chess.ROOK, chess.WHITE)
BK_PIECE = chess.Piece(chess.KING, chess.BLACK)
INF = 10 ** 9


def log(msg: str) -> None:
    line = time.strftime("%H:%M:%S") + " " + msg
    with open(LOG_PATH, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    print(line, flush=True)


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def check_frozen_hashes() -> dict[str, str]:
    found = {}
    for path, expected in EXPECTED_HASHES.items():
        actual = sha256_file(path)
        if actual != expected:
            raise SystemExit(f"frozen hash mismatch for {path}: {actual}")
        found[path] = actual
    return found


def chebyshev(a: int, b: int) -> int:
    return max(abs((a % 8) - (b % 8)), abs((a // 8) - (b // 8)))


def rook_attacks(rook: int, target: int, blocker: int) -> bool:
    rook_file, rook_rank = rook % 8, rook // 8
    target_file, target_rank = target % 8, target // 8
    block_file, block_rank = blocker % 8, blocker // 8
    if rook_file == target_file:
        if rook_rank == target_rank:
            return False
        step = 1 if target_rank > rook_rank else -1
        rank = rook_rank + step
        while rank != target_rank:
            if block_file == rook_file and block_rank == rank:
                return False
            rank += step
        return True
    if rook_rank == target_rank:
        step = 1 if target_file > rook_file else -1
        file = rook_file + step
        while file != target_file:
            if block_rank == rook_rank and block_file == file:
                return False
            file += step
        return True
    return False


def place_id(wk: int, wr: int, bk: int) -> int:
    return wk | (wr << 6) | (bk << 12)


def unpid(pid: int) -> tuple[int, int, int]:
    return pid & 63, (pid >> 6) & 63, (pid >> 12) & 63


def pack_state(state: dict) -> tuple:
    extra = set(state) - STATE_FIELDS
    if extra:
        raise RuntimeError(f"unexpected state fields: {sorted(extra)}")
    targets = state.get("targets")
    if targets is None:
        target_part = (0, -1, -1, -1, -1, -1, 0)
    else:
        extra_targets = set(targets) - TARGET_FIELDS
        if extra_targets:
            raise RuntimeError(f"unexpected target fields: {sorted(extra_targets)}")
        edges = list(targets.get("edges") or [])
        if len(edges) != 2:
            raise RuntimeError(f"expected two edge squares, got {edges!r}")
        named = sorted(edges)
        kind = {"rank": 1, "file": 2}.get(targets.get("kind"), 0)
        if kind == 0:
            raise RuntimeError(f"unexpected cage kind {targets.get('kind')!r}")
        target_part = (
            kind,
            parse_sq(targets["corner"]),
            parse_sq(targets["rook"]),
            parse_sq(targets["king"]),
            parse_sq(named[0]),
            parse_sq(named[1]),
            1 if targets.get("ambiguous_both") else 0,
        )
    phase = state.get("phase")
    remaining = state.get("mate_remaining")
    mode = state.get("mode") or "start"
    rule = state.get("rule")
    if mode not in MODE_ID:
        raise RuntimeError(f"unexpected mode {mode!r}")
    if rule not in RULE_ID:
        raise RuntimeError(f"unexpected rule {rule!r}")
    return (
        MODE_ID[mode],
        -1 if phase is None else int(phase),
        RULE_ID[rule],
        -1 if remaining is None else int(remaining),
        1 if state.get("had_cage") else 0,
    ) + target_part


def unpack_state(key: tuple) -> dict:
    mode, phase, rule, remaining, had, kind, corner, rook, king, edge0, edge1, ambiguous = key
    state = {
        "mode": MODE_NAMES[mode],
        "phase": None if phase < 0 else phase,
        "rule": None if rule == 0 else RULE_NAMES[rule],
        "mate_remaining": None if remaining < 0 else remaining,
        "had_cage": bool(had),
        "targets": None,
    }
    if kind:
        state["targets"] = {
            "kind": "rank" if kind == 1 else "file",
            "corner": name_of(corner),
            "rook": name_of(rook),
            "king": name_of(king),
            "edges": sorted((name_of(edge0), name_of(edge1))),
            "ambiguous_both": bool(ambiguous),
        }
    return state


def placement_board(wk: int, wr: int, bk: int, clock: int = 0) -> chess.Board:
    board = chess.Board(None)
    board.set_piece_at(wk, WK_PIECE)
    board.set_piece_at(wr, WR_PIECE)
    board.set_piece_at(bk, BK_PIECE)
    board.turn = chess.WHITE
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = clock
    board.fullmove_number = 1 + clock // 2
    return board


def fen_of(pid: int, clock: int = 0) -> str:
    wk, wr, bk = unpid(pid)
    return placement_board(wk, wr, bk, clock).fen()


def count_geometric() -> dict:
    distinct = 0
    kings_adjacent = 0
    black_in_check = 0
    legal = 0
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                distinct += 1
                if chebyshev(wk, bk) == 1:
                    kings_adjacent += 1
                    continue
                if rook_attacks(wr, bk, wk):
                    black_in_check += 1
                    continue
                legal += 1
    return {
        "distinct_placements": distinct,
        "kings_adjacent": kings_adjacent,
        "black_in_check_and_kings_apart": black_in_check,
        "legal": legal,
    }


def count_python_chess() -> dict:
    """Count legal White-to-move KRK positions from python-chess status flags."""
    board = chess.Board(None)
    legal = 0
    opposite = 0
    other = 0
    distinct = 0
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                distinct += 1
                board.clear_board()
                board.set_piece_at(wk, WK_PIECE)
                board.set_piece_at(wr, WR_PIECE)
                board.set_piece_at(bk, BK_PIECE)
                board.turn = chess.WHITE
                board.castling_rights = 0
                board.ep_square = None
                board.halfmove_clock = 0
                status = board.status()
                if status == 0:
                    legal += 1
                elif status & chess.STATUS_OPPOSITE_CHECK:
                    opposite += 1
                else:
                    other += 1
    return {
        "distinct_placements": distinct,
        "legal": legal,
        "opposite_check": opposite,
        "other_status": other,
    }


def iter_legal_starts():
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                if chebyshev(wk, bk) == 1 or rook_attacks(wr, bk, wk):
                    continue
                yield wk, wr, bk


def reason_names(mask: int) -> list[str]:
    return [name for bit, name in REASON_NAME if mask & bit]


class Graph:
    def __init__(self) -> None:
        self.index: dict[tuple, int] = {}
        self.place: list[int] = []
        self.state: list[tuple] = []
        self.span: list[tuple[int, int] | None] = []
        self.nrule = array("B")
        self.erule = array("B")
        self.efr = array("B")
        self.eto = array("B")
        self.etype = array("B")
        self.echild = array("i")
        self.eblack = array("i")
        self.roots: list[int] = []
        self.notes: list[str] = []
        self.note_count = 0
        self.mate_calls = 0
        self.mate_seconds = 0.0
        self.comp: list[int] = []
        self.cyclic = bytearray()
        self.reasons: list[int] = []
        self.max_len: list[int] = []
        self.children: list[list[int]] = []
        self._initial = pack_state(initial_state())
        if pack_state(unpack_state(self._initial)) != self._initial:
            raise RuntimeError("initial state does not round-trip")

    def note(self, msg: str) -> None:
        self.note_count += 1
        if len(self.notes) < 40:
            self.notes.append(msg)

    def node(self, pid: int, state: tuple) -> tuple[int, bool]:
        key = (pid,) + state
        found = self.index.get(key)
        if found is not None:
            return found, False
        found = len(self.place)
        self.index[key] = found
        self.place.append(pid)
        self.state.append(state)
        self.span.append(None)
        self.nrule.append(0)
        return found, True

    def add_root(self, wk: int, wr: int, bk: int) -> int:
        vid, _created = self.node(place_id(wk, wr, bk), self._initial)
        self.roots.append(vid)
        return vid

    def _edge(self, rule: int, fr: int, to: int, etype: int, child: int, black: int) -> None:
        self.erule.append(rule)
        self.efr.append(fr)
        self.eto.append(to)
        self.etype.append(etype)
        self.echild.append(child)
        self.eblack.append(black)

    def set_edges(self, vid: int, edges: list[tuple]) -> None:
        start = len(self.erule)
        for edge in edges:
            self._edge(*edge)
        self.span[vid] = (start, len(self.erule))
        self.nrule[vid] = edges[0][0] if edges else 0

    def expand_all(self, progress_every: int = 2000) -> None:
        board = chess.Board(None)
        queue = deque(self.roots)
        queued = bytearray(len(self.place))
        for root in self.roots:
            queued[root] = 1
        expanded = 0
        started = time.perf_counter()
        last_log = started
        while queue:
            vid = queue.popleft()
            if self.span[vid] is not None:
                continue
            created = self._expand_one(board, vid)
            expanded += 1
            for child in created:
                if child >= len(queued):
                    queued.extend(bytearray(child + 1 - len(queued)))
                if not queued[child]:
                    queued[child] = 1
                    queue.append(child)
            now = time.perf_counter()
            if expanded % progress_every == 0 or now - last_log >= 30:
                rate = expanded / max(now - started, 1e-9)
                log(
                    f"expanded {expanded} nodes, discovered {len(self.place)}, "
                    f"queued {len(queue)}, edges {len(self.erule)}, "
                    f"mate_calls {self.mate_calls}, {rate:.1f} nodes/s"
                )
                last_log = now
        elapsed = time.perf_counter() - started
        log(
            f"expand done: nodes {len(self.place)} edges {len(self.erule)} "
            f"mate_calls {self.mate_calls} mate_seconds {self.mate_seconds:.1f} "
            f"elapsed {elapsed:.1f}s"
        )
        self.index.clear()

    def _expand_one(self, board: chess.Board, vid: int) -> list[int]:
        wk, wr, bk = unpid(self.place[vid])
        board.clear_board()
        board.set_piece_at(wk, WK_PIECE)
        board.set_piece_at(wr, WR_PIECE)
        board.set_piece_at(bk, BK_PIECE)
        board.turn = chess.WHITE
        board.castling_rights = 0
        board.ep_square = None
        board.halfmove_clock = 0
        board.fullmove_number = 1
        start = len(self.erule)
        created: list[int] = []
        try:
            t0 = time.perf_counter()
            result = resolve(board, unpack_state(self.state[vid]))
            dt = time.perf_counter() - t0
        except Exception as exc:
            self.note(f"selector error at {board.fen()}: {exc!r}")
            self._edge(0, 0, 0, T_ERROR, -1, -1)
            self.span[vid] = (start, len(self.erule))
            return created
        if board.move_stack:
            raise RuntimeError(f"selector left a move on the stack at {board.fen()}")
        rule_name = result.get("rule")
        rule_id = RULE_ID[rule_name] if rule_name in RULE_ID else 0
        self.nrule[vid] = rule_id
        if rule_id in MATE_RULES:
            self.mate_calls += 1
            self.mate_seconds += dt
            if dt > 5:
                self.note(f"slow mate {dt:.1f}s {rule_name} {board.fen()}")
        terminal = result.get("terminal")
        if terminal == "stalemate":
            self._edge(rule_id, 0, 0, T_STALEMATE, -1, -1)
            self.span[vid] = (start, len(self.erule))
            return created
        if terminal == "checkmate":
            self._edge(rule_id, 0, 0, T_WHITE_MATED, -1, -1)
            self.span[vid] = (start, len(self.erule))
            return created
        candidates = result.get("candidates") or []
        if not candidates:
            self._edge(rule_id, 0, 0, T_MISSING, -1, -1)
            self.span[vid] = (start, len(self.erule))
            return created
        legal = set(board.legal_moves)
        for cand in candidates:
            cand_rule = cand.get("rule")
            if cand_rule not in RULE_ID:
                raise RuntimeError(f"unexpected candidate rule {cand_rule!r}")
            rid = RULE_ID[cand_rule]
            try:
                move = chess.Move.from_uci(cand["uci"])
            except ValueError:
                self._edge(rid, 0, 0, T_ILLEGAL, -1, -1)
                continue
            if move not in legal:
                self._edge(rid, move.from_square, move.to_square, T_ILLEGAL, -1, -1)
                continue
            board.push(move)
            claimed = bool(cand.get("checkmate"))
            actual_mate = board.is_checkmate()
            if claimed != actual_mate:
                self.note(
                    f"checkmate flag {claimed} board {actual_mate} "
                    f"{cand['uci']} {board.fen()}"
                )
            if actual_mate:
                self._edge(rid, move.from_square, move.to_square, T_MATE, -1, -1)
                board.pop()
                continue
            replies = sorted(board.legal_moves, key=lambda item: item.uci())
            if not replies:
                self._edge(rid, move.from_square, move.to_square, T_STALEMATE, -1, -1)
                board.pop()
                continue
            after_wk = board.king(chess.WHITE)
            after_bk = board.king(chess.BLACK)
            rook_squares = list(board.pieces(chess.ROOK, chess.WHITE))
            if after_wk is None or after_bk is None or len(rook_squares) != 1:
                self._edge(rid, move.from_square, move.to_square, T_ROOK, -1, -1)
                board.pop()
                continue
            black_pid = place_id(after_wk, rook_squares[0], after_bk)
            child_key = pack_state(cand["state"])
            if pack_state(unpack_state(child_key)) != child_key:
                raise RuntimeError(f"state does not round-trip after {cand['uci']}")
            for reply in replies:
                captured = board.piece_at(reply.to_square) if board.is_capture(reply) else None
                if (
                    captured is not None
                    and captured.piece_type == chess.ROOK
                    and captured.color == chess.WHITE
                ):
                    self._edge(rid, move.from_square, move.to_square, T_ROOK, -1, -1)
                    continue
                board.push(reply)
                next_wk = board.king(chess.WHITE)
                next_bk = board.king(chess.BLACK)
                next_rooks = list(board.pieces(chess.ROOK, chess.WHITE))
                board.pop()
                if next_wk is None or next_bk is None or len(next_rooks) != 1:
                    self._edge(rid, move.from_square, move.to_square, T_ROOK, -1, -1)
                    continue
                child, was_new = self.node(place_id(next_wk, next_rooks[0], next_bk), child_key)
                self._edge(rid, move.from_square, move.to_square, T_GOTO, child, black_pid)
                if was_new:
                    created.append(child)
            board.pop()
        if board.move_stack:
            raise RuntimeError("expand left a move on the stack")
        self.span[vid] = (start, len(self.erule))
        return created

    def analyze(self) -> None:
        n = len(self.place)
        children: list[list[int]] = [[] for _ in range(n)]
        for vid in range(n):
            span = self.span[vid]
            if span is None:
                raise RuntimeError(f"node {vid} was never expanded")
            start, stop = span
            for index in range(start, stop):
                if self.etype[index] == T_GOTO:
                    children[vid].append(self.echild[index])
        self.children = children
        order, comp = self._scc(children)
        self.comp = comp
        bad_comp = bytearray(max(comp) + 1 if comp else 0)
        for vid, kids in enumerate(children):
            cid = comp[vid]
            for child in kids:
                if comp[child] == cid:
                    bad_comp[cid] = 1
                    break
        cyclic = bytearray(n)
        for vid in range(n):
            if bad_comp[comp[vid]]:
                cyclic[vid] = 1
        self.cyclic = cyclic
        reasons = [0] * n
        max_len = [0] * n
        for vid in range(n):
            if cyclic[vid]:
                reasons[vid] = R_NONTERM | R_REPEAT | R_FIFTY
        for vid in order:
            if cyclic[vid]:
                continue
            mask = 0
            best = 0
            start, stop = self.span[vid]  # type: ignore[misc]
            if start == stop:
                mask |= R_MISSING
            for index in range(start, stop):
                etype = self.etype[index]
                if etype == T_MATE:
                    if best < 1:
                        best = 1
                elif etype == T_GOTO:
                    child = self.echild[index]
                    mask |= reasons[child]
                    if reasons[child] == 0:
                        length = 1 + max_len[child]
                        if length > best:
                            best = length
                else:
                    mask |= EDGE_REASON[etype]
            if mask == 0 and best >= FIFTY_MOVES:
                mask |= R_FIFTY
            reasons[vid] = mask
            max_len[vid] = best if mask == 0 else 0
        self._mark_repetitions(order, cyclic, reasons, max_len)
        for root in self.roots:
            if reasons[root] == 0 and max_len[root] < 1:
                raise RuntimeError("successful start has no mating line")
        self.reasons = reasons
        self.max_len = max_len

    def _scc(self, children: list[list[int]]) -> tuple[list[int], list[int]]:
        n = len(children)
        seen = bytearray(n)
        order: list[int] = []
        for start in range(n):
            if seen[start]:
                continue
            stack = [(start, 0)]
            seen[start] = 1
            while stack:
                vid, cursor = stack[-1]
                kids = children[vid]
                if cursor < len(kids):
                    stack[-1] = (vid, cursor + 1)
                    child = kids[cursor]
                    if not seen[child]:
                        seen[child] = 1
                        stack.append((child, 0))
                else:
                    stack.pop()
                    order.append(vid)
        reverse: list[list[int]] = [[] for _ in range(n)]
        for vid, kids in enumerate(children):
            for child in kids:
                reverse[child].append(vid)
        comp = [-1] * n
        cid = 0
        for start in reversed(order):
            if comp[start] != -1:
                continue
            stack = [start]
            comp[start] = cid
            while stack:
                vid = stack.pop()
                for child in reverse[vid]:
                    if comp[child] == -1:
                        comp[child] = cid
                        stack.append(child)
            cid += 1
        return order, comp

    def _mark_repetitions(self, order: list[int], cyclic: bytearray, reasons: list[int], max_len: list[int]) -> None:
        """Mark a start when some simple path repeats a board position three times.

        White-to-move identity is the piece placement of a graph node. Black-to-move
        identity is the placement after a White move, stored on the edge. Cycles are
        already marked. This pass covers a placement reached through distinct method states.
        """
        n = len(self.place)
        groups: dict[int, list[int]] = defaultdict(list)
        for vid, pid in enumerate(self.place):
            if not cyclic[vid]:
                groups[pid].append(vid)
        hot_white = [nodes for nodes in groups.values() if len(nodes) >= 3]
        black_edges: dict[int, list[int]] = defaultdict(list)
        black_parents: dict[int, set[int]] = defaultdict(set)
        for vid in range(n):
            if cyclic[vid]:
                continue
            start, stop = self.span[vid]  # type: ignore[misc]
            seen_labels: set[int] = set()
            for index in range(start, stop):
                if self.etype[index] != T_GOTO or cyclic[self.echild[index]]:
                    continue
                label = self.eblack[index]
                black_edges[label].append(index)
                if label not in seen_labels:
                    seen_labels.add(label)
                    black_parents[label].add(vid)
        hot_black = [label for label, parents in black_parents.items() if len(parents) >= 3]
        log(
            f"repetition groups: white {len(hot_white)} black {len(hot_black)} "
            f"dag nodes {sum(1 for bit in cyclic if not bit)}"
        )
        if not hot_white and not hot_black:
            return
        reverse: list[list[int]] = [[] for _ in range(n)]
        for vid, kids in enumerate(self.children):
            if cyclic[vid]:
                continue
            for child in kids:
                if not cyclic[child]:
                    reverse[child].append(vid)
        order_at = array("I", [0]) * n
        for index, vid in enumerate(order):
            order_at[vid] = index
        root_flag = bytearray(n)
        for root in self.roots:
            root_flag[root] = 1
        seen = bytearray(n)
        is_p = bytearray(n)
        dstore = array("I", [0]) * n
        marked = 0
        started = time.perf_counter()
        for count, group in enumerate(hot_white, start=1):
            cone, hit_roots = self._ancestor_cone(group, reverse, seen, root_flag)
            for vid in group:
                is_p[vid] = 1
            cone.sort(key=lambda item: order_at[item])
            for vid in cone:
                best = 0
                for child in self.children[vid]:
                    if seen[child]:
                        value = dstore[child]
                        if value > best:
                            best = value
                dstore[vid] = best + is_p[vid]
            for root in hit_roots:
                if dstore[root] >= 3 and reasons[root] & R_REPEAT == 0:
                    reasons[root] |= R_REPEAT
                    max_len[root] = 0
                    marked += 1
            for vid in cone:
                seen[vid] = 0
                is_p[vid] = 0
            if count % 200 == 0 or count == len(hot_white):
                elapsed = time.perf_counter() - started
                log(f"white repetition {count}/{len(hot_white)} in {elapsed:.1f}s marked {marked}")
        edge_hot = bytearray(len(self.erule))
        for count, label in enumerate(hot_black, start=1):
            indexes = black_edges[label]
            parents = list(black_parents[label])
            cone, hit_roots = self._ancestor_cone(parents, reverse, seen, root_flag)
            for index in indexes:
                edge_hot[index] = 1
            cone.sort(key=lambda item: order_at[item])
            for vid in cone:
                best = 0
                start, stop = self.span[vid]  # type: ignore[misc]
                for index in range(start, stop):
                    add = 1 if edge_hot[index] else 0
                    child = self.echild[index]
                    if self.etype[index] == T_GOTO and child >= 0 and seen[child]:
                        value = add + dstore[child]
                    else:
                        value = add
                    if value > best:
                        best = value
                dstore[vid] = best
            for root in hit_roots:
                if dstore[root] >= 3 and reasons[root] & R_REPEAT == 0:
                    reasons[root] |= R_REPEAT
                    max_len[root] = 0
                    marked += 1
            for vid in cone:
                seen[vid] = 0
            for index in indexes:
                edge_hot[index] = 0
            if count % 200 == 0 or count == len(hot_black):
                elapsed = time.perf_counter() - started
                log(f"black repetition {count}/{len(hot_black)} in {elapsed:.1f}s marked {marked}")

    def _ancestor_cone(
        self,
        seeds: list[int],
        reverse: list[list[int]],
        seen: bytearray,
        root_flag: bytearray,
    ) -> tuple[list[int], list[int]]:
        cone: list[int] = []
        hit_roots: list[int] = []
        stack: list[int] = []
        for seed in seeds:
            if not seen[seed]:
                seen[seed] = 1
                stack.append(seed)
        while stack:
            vid = stack.pop()
            cone.append(vid)
            if root_flag[vid]:
                hit_roots.append(vid)
            for parent in reverse[vid]:
                if not seen[parent]:
                    seen[parent] = 1
                    stack.append(parent)
        return cone, hit_roots

    def arrival_bands(self) -> dict:
        """Shortest arrival, longest simple arrival, and whether a cycle can delay arrival."""
        n = len(self.place)
        arr_min = array("I", [INF]) * n
        seen = bytearray(n)
        queue: deque[int] = deque()
        for root in self.roots:
            if not seen[root]:
                seen[root] = 1
                arr_min[root] = 0
                queue.append(root)
        while queue:
            vid = queue.popleft()
            nxt = arr_min[vid] + 1
            for child in self.children[vid]:
                if not seen[child]:
                    seen[child] = 1
                    arr_min[child] = nxt
                    queue.append(child)
        from_cycle = bytearray(n)
        queue = deque(vid for vid in range(n) if self.cyclic[vid] and seen[vid])
        for vid in queue:
            from_cycle[vid] = 1
        while queue:
            vid = queue.popleft()
            for child in self.children[vid]:
                if not from_cycle[child]:
                    from_cycle[child] = 1
                    queue.append(child)
        order = self._finish_order()
        arr_max = array("i", [-1]) * n
        for root in self.roots:
            if seen[root] and not from_cycle[root]:
                arr_max[root] = 0
        for vid in reversed(order):
            if from_cycle[vid] or arr_max[vid] < 0:
                continue
            nxt = arr_max[vid] + 1
            for child in self.children[vid]:
                if from_cycle[child]:
                    continue
                if nxt > arr_max[child]:
                    arr_max[child] = nxt
        deep = []
        finite_max = 0
        for vid in range(n):
            if not seen[vid] or from_cycle[vid] or arr_max[vid] < 0:
                continue
            if arr_max[vid] > finite_max:
                finite_max = arr_max[vid]
        for vid in range(n):
            if self.nrule[vid] not in MATE_RULES or not seen[vid]:
                continue
            if arr_min[vid] >= 50:
                continue
            delayed = from_cycle[vid] or arr_max[vid] >= 48
            if delayed and arr_min[vid] <= 49:
                deep.append(vid)
        return {
            "arr_min": arr_min,
            "arr_max": arr_max,
            "from_cycle": from_cycle,
            "seen": seen,
            "finite_max_arrival": finite_max,
            "deep_mate_nodes": deep,
            "reachable_cycles": sum(from_cycle),
        }

    def _finish_order(self) -> list[int]:
        n = len(self.place)
        seen = bytearray(n)
        order: list[int] = []
        for start in range(n):
            if seen[start]:
                continue
            stack = [(start, 0)]
            seen[start] = 1
            while stack:
                vid, cursor = stack[-1]
                kids = self.children[vid]
                if cursor < len(kids):
                    stack[-1] = (vid, cursor + 1)
                    child = kids[cursor]
                    if not seen[child]:
                        seen[child] = 1
                        stack.append((child, 0))
                else:
                    stack.pop()
                    order.append(vid)
        return order

    def clock_audit(self, bands: dict) -> dict:
        """Re-resolve mate-task nodes that a path can reach at clock 96 or 98."""
        deep = bands["deep_mate_nodes"]
        mismatches = []
        checked = 0
        for vid in deep:
            sets = []
            for clock in (0, 96, 98):
                wk, wr, bk = unpid(self.place[vid])
                board = placement_board(wk, wr, bk, clock)
                result = resolve(board, unpack_state(self.state[vid]))
                sets.append(tuple(sorted(cand["uci"] for cand in result.get("candidates") or [])))
            checked += 1
            if len(set(sets)) != 1:
                mismatches.append({
                    "fen": fen_of(self.place[vid]),
                    "rule": RULE_NAMES[self.nrule[vid]],
                    "state": unpack_state(self.state[vid]),
                    "clock_0": list(sets[0]),
                    "clock_96": list(sets[1]),
                    "clock_98": list(sets[2]),
                    "arrival_min": int(bands["arr_min"][vid]),
                    "arrival_max": None if bands["from_cycle"][vid] else int(bands["arr_max"][vid]),
                })
                if len(mismatches) >= 20:
                    break
        sample = []
        sample_mismatch = 0
        seen = 0
        for vid in range(len(self.place)):
            if self.nrule[vid] not in MATE_RULES:
                continue
            if bands["from_cycle"][vid] or bands["arr_max"][vid] > CLOCK_SAFE_ARRIVAL:
                continue
            if bands["arr_max"][vid] < 0:
                continue
            seen += 1
            if seen > 30:
                break
            wk, wr, bk = unpid(self.place[vid])
            left = resolve(placement_board(wk, wr, bk, 0), unpack_state(self.state[vid]))
            right = resolve(placement_board(wk, wr, bk, 94), unpack_state(self.state[vid]))
            a = tuple(sorted(cand["uci"] for cand in left.get("candidates") or []))
            b = tuple(sorted(cand["uci"] for cand in right.get("candidates") or []))
            if a != b:
                sample_mismatch += 1
            sample.append(RULE_NAMES[self.nrule[vid]])
        return {
            "deep_mate_nodes": len(deep),
            "deep_checked": checked,
            "deep_mismatches": mismatches,
            "clock94_sample": len(sample),
            "clock94_mismatches": sample_mismatch,
            "finite_max_arrival": bands["finite_max_arrival"],
            "nodes_downstream_of_a_cycle": int(bands["reachable_cycles"]),
            "consistent": not mismatches and sample_mismatch == 0,
        }

    def indicators(self) -> dict:
        examined = len(self.roots)
        success = []
        counts = {name: 0 for _bit, name in REASON_NAME}
        for root in self.roots:
            mask = self.reasons[root]
            if mask == 0:
                success.append(self.max_len[root])
            for bit, name in REASON_NAME:
                if mask & bit:
                    counts[name] += 1
        cohort = None
        if success:
            total = sum(success)
            cohort = {
                "starts": len(success),
                "denominator": examined,
                "maximum_L": max(success),
                "sum_L": total,
                "mean_L": total / len(success),
                "minimum_L": min(success),
            }
        all_defined = len(success) == examined and examined > 0
        return {
            "legal_starting_positions_examined": examined,
            "starts_that_mate_under_every_choice_and_reply": len(success),
            "maximum_L": max(success) if all_defined else None,
            "mean_L": (sum(success) / len(success)) if all_defined else None,
            "failure_counts": counts,
            "cohort": cohort,
            "all_starts_succeed": all_defined,
        }

    def failure_example(self) -> dict | None:
        failing = [root for root in self.roots if self.reasons[root] != 0]
        if not failing:
            return None
        failing.sort(key=lambda vid: (self.place[vid], vid))
        for root in failing:
            edge = self._first_terminal_edge(root)
            if edge is not None and not self.cyclic[root]:
                return self._example_from_steps([(root, edge)], cycle=None)
        parent: dict[int, tuple[int, int]] = {}
        seen = bytearray(len(self.place))
        queue: deque[int] = deque()
        for root in failing:
            if not seen[root]:
                seen[root] = 1
                queue.append(root)
        while queue:
            vid = queue.popleft()
            if self.cyclic[vid]:
                prefix = self._walk_parents(vid, parent)
                return self._example_from_steps(prefix, cycle=self._cycle_from(vid))
            start, stop = self.span[vid]  # type: ignore[misc]
            for index in range(start, stop):
                etype = self.etype[index]
                if etype != T_GOTO:
                    prefix = self._walk_parents(vid, parent)
                    prefix.append((vid, index))
                    return self._example_from_steps(prefix, cycle=None)
                child = self.echild[index]
                if self.cyclic[child]:
                    prefix = self._walk_parents(vid, parent)
                    prefix.append((vid, index))
                    return self._example_from_steps(prefix, cycle=self._cycle_from(child))
                if not seen[child]:
                    seen[child] = 1
                    parent[child] = (vid, index)
                    queue.append(child)
        raise RuntimeError("failing start has no failure edge")

    def success_example(self) -> dict | None:
        best_root = None
        best_len = -1
        for root in self.roots:
            if self.reasons[root] == 0 and self.max_len[root] > best_len:
                best_len = self.max_len[root]
                best_root = root
        if best_root is None:
            return None
        steps = []
        vid = best_root
        seen = set()
        while vid not in seen:
            seen.add(vid)
            choice = self._best_edge(vid)
            if choice is None:
                break
            _index, etype = choice
            steps.append((vid, choice[0]))
            if etype != T_GOTO:
                break
            vid = self.echild[choice[0]]
        return self._example_from_steps(steps, cycle=None)

    def _best_edge(self, vid: int) -> tuple[int, int] | None:
        start, stop = self.span[vid]  # type: ignore[misc]
        best = None
        for index in range(start, stop):
            etype = self.etype[index]
            if etype == T_MATE:
                length = 1
                black = ""
            elif etype == T_GOTO and self.reasons[self.echild[index]] == 0:
                length = 1 + self.max_len[self.echild[index]]
                black = self._black_uci(vid, index)
            else:
                continue
            key = (
                length,
                RULE_NAMES[self.erule[index]],
                chess.square_name(self.efr[index]) + chess.square_name(self.eto[index]),
                black,
            )
            # Longest line, then lexicographic rule / White uci / Black uci.
            rank = (-length, key[1], key[2], key[3])
            if best is None or rank < best[0]:
                best = (rank, index, etype)
        if best is None:
            return None
        return best[1], best[2]

    def _black_uci(self, vid: int, index: int) -> str:
        if self.etype[index] != T_GOTO:
            return ""
        move = self._matching_reply(vid, index)
        return "" if move is None else move.uci()

    def _first_terminal_edge(self, vid: int) -> int | None:
        start, stop = self.span[vid]  # type: ignore[misc]
        for index in range(start, stop):
            if self.etype[index] != T_GOTO and self.etype[index] != T_MATE:
                return index
        return None

    def _walk_parents(self, vid: int, parent: dict[int, tuple[int, int]]) -> list[tuple[int, int]]:
        steps = []
        while vid in parent:
            prev, index = parent[vid]
            steps.append((prev, index))
            vid = prev
        steps.reverse()
        return steps

    def _cycle_from(self, start: int) -> list[tuple[int, int]]:
        """Shortest directed cycle through `start`, as (source node, edge) pairs."""
        cid = self.comp[start]
        parent: dict[int, tuple[int, int]] = {}
        queue: deque[int] = deque([start])
        seen = {start}
        while queue:
            vid = queue.popleft()
            for index in self._internal_edges(vid, cid):
                child = self.echild[index]
                if child == start:
                    steps = [(vid, index)]
                    while vid != start:
                        vid, pred = parent[vid]
                        steps.append((vid, pred))
                    steps.reverse()
                    return steps
                if child not in seen:
                    seen.add(child)
                    parent[child] = (vid, index)
                    queue.append(child)
        raise RuntimeError("cyclic component did not yield a cycle")

    def _internal_edges(self, vid: int, cid: int) -> list[int]:
        start, stop = self.span[vid]  # type: ignore[misc]
        found = []
        for index in range(start, stop):
            if self.etype[index] == T_GOTO and self.comp[self.echild[index]] == cid:
                found.append(index)
        return found

    def _matching_reply(self, vid: int, index: int) -> chess.Move | None:
        wk, wr, bk = unpid(self.place[vid])
        board = placement_board(wk, wr, bk)
        move = chess.Move(self.efr[index], self.eto[index])
        if move not in board.legal_moves:
            return None
        board.push(move)
        target = self.place[self.echild[index]]
        twk, twr, tbk = unpid(target)
        found = None
        for reply in sorted(board.legal_moves, key=lambda item: item.uci()):
            board.push(reply)
            rooks = list(board.pieces(chess.ROOK, chess.WHITE))
            ok = (
                board.king(chess.WHITE) == twk
                and board.king(chess.BLACK) == tbk
                and len(rooks) == 1
                and rooks[0] == twr
            )
            board.pop()
            if ok:
                found = reply
                break
        board.pop()
        return found

    def _example_from_steps(
        self,
        steps: list[tuple[int, int]],
        cycle: list[tuple[int, int]] | None,
    ) -> dict:
        return self._replay(steps, cycle)

    def _replay(self, steps: list[tuple[int, int]], cycle: list[tuple[int, int]] | None) -> dict:
        if cycle:
            origin = steps[0][0] if steps else cycle[0][0]
        elif steps:
            origin = steps[0][0]
        else:
            raise RuntimeError("empty example")
        wk, wr, bk = unpid(self.place[origin])
        board = placement_board(wk, wr, bk)
        state = unpack_state(self.state[origin])
        start_fen = board.fen()
        game = chess.pgn.Game()
        game.setup(board)
        cursor = game
        recorded = []
        failure = None
        for vid, index in steps:
            failure = self._push_example_edge(board, state, vid, index, recorded, cursor)
            cursor = failure["cursor"]
            state = failure["state"]
            if failure["stop"]:
                break
        repeated = None
        if cycle is not None and failure is not None and not failure["stop"]:
            repeated = self._push_cycle(board, state, cycle, recorded, cursor)
        elif cycle is not None and failure is None:
            repeated = self._push_cycle(board, state, cycle, recorded, cursor)
        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=True)
        pgn = game.accept(exporter)
        kind = recorded[-1]["kind"] if recorded else "non_terminating"
        if repeated is not None:
            kind = "non_terminating"
        return {
            "fen": start_fen,
            "state": unpack_state(self.state[origin]),
            "root_reasons": reason_names(self.reasons[origin]) if origin < len(self.reasons) else [],
            "steps": [{k: v for k, v in step.items() if k != "cursor"} for step in recorded],
            "pgn": pgn,
            "failure": kind,
            "repeated": repeated,
        }

    def _push_example_edge(self, board, state, vid, index, recorded, cursor):
        etype = self.etype[index]
        rule = RULE_NAMES[self.erule[index]]
        if etype in (T_MISSING, T_ERROR, T_WHITE_MATED):
            recorded.append({
                "kind": FAIL_KIND[etype],
                "fen": board.fen(),
                "rule": rule,
                "uci": None,
                "san": None,
            })
            return {"cursor": cursor, "state": state, "stop": True}
        move = chess.Move(self.efr[index], self.eto[index])
        if etype == T_ILLEGAL:
            recorded.append({
                "kind": "illegal_move",
                "fen": board.fen(),
                "rule": rule,
                "uci": move.uci(),
                "san": None,
            })
            return {"cursor": cursor, "state": state, "stop": True}
        san = board.san(move)
        cursor = cursor.add_variation(move)
        cursor.comment = rule + ((" " + GLOSS.get(rule, "")) if rule in GLOSS else "")
        board.push(move)
        step = {
            "kind": "goto",
            "fen": board.fen(),
            "rule": rule,
            "uci": move.uci(),
            "san": san,
        }
        if etype == T_MATE:
            step["kind"] = "mate"
            recorded.append(step)
            return {"cursor": cursor, "state": state, "stop": True}
        if etype == T_STALEMATE:
            step["kind"] = "stalemate"
            recorded.append(step)
            return {"cursor": cursor, "state": state, "stop": True}
        if etype == T_ROOK:
            reply = self._smallest_capture(board)
            step["kind"] = "rook_lost"
            step["black_uci"] = None if reply is None else reply.uci()
            step["black_san"] = None if reply is None else board.san(reply)
            if reply is not None:
                cursor = cursor.add_variation(reply)
                board.push(reply)
            step["fen_after_black"] = board.fen()
            recorded.append(step)
            return {"cursor": cursor, "state": state, "stop": True}
        reply = self._matching_reply_on(board, self.place[self.echild[index]])
        if reply is None:
            raise RuntimeError(f"no Black reply reconstructs edge {move.uci()}")
        step["black_uci"] = reply.uci()
        step["black_san"] = board.san(reply)
        result = resolve(placement_board(*unpid(self.place[vid])), state)
        chosen = next(cand for cand in result["candidates"] if cand["uci"] == move.uci())
        cursor = cursor.add_variation(reply)
        board.push(reply)
        step["fen_after_black"] = board.fen()
        recorded.append(step)
        return {"cursor": cursor, "state": chosen["state"], "stop": False}

    def _smallest_capture(self, board: chess.Board) -> chess.Move | None:
        found = []
        for reply in board.legal_moves:
            captured = board.piece_at(reply.to_square) if board.is_capture(reply) else None
            if captured and captured.piece_type == chess.ROOK and captured.color == chess.WHITE:
                found.append(reply)
        if not found:
            return None
        found.sort(key=lambda item: item.uci())
        return found[0]

    def _matching_reply_on(self, board: chess.Board, target: int) -> chess.Move | None:
        twk, twr, tbk = unpid(target)
        for reply in sorted(board.legal_moves, key=lambda item: item.uci()):
            board.push(reply)
            rooks = list(board.pieces(chess.ROOK, chess.WHITE))
            ok = (
                board.king(chess.WHITE) == twk
                and board.king(chess.BLACK) == tbk
                and len(rooks) == 1
                and rooks[0] == twr
            )
            board.pop()
            if ok:
                return reply
        return None

    def _push_cycle(self, board, state, cycle, recorded, cursor) -> dict:
        start_fen = board.fen()
        start_state = json.loads(json.dumps(state))
        for vid, index in cycle:
            self._expect_node(board, state, vid)
            outcome = self._push_example_edge(board, state, vid, index, recorded, cursor)
            cursor = outcome["cursor"]
            state = outcome["state"]
            if outcome["stop"]:
                break
        return {
            "fen": start_fen,
            "state": start_state,
            "return_fen": board.fen(),
            "return_state": state,
        }

    def _expect_node(self, board: chess.Board, state: dict, vid: int) -> None:
        wk, wr, bk = unpid(self.place[vid])
        rooks = list(board.pieces(chess.ROOK, chess.WHITE))
        if board.king(chess.WHITE) != wk or board.king(chess.BLACK) != bk or rooks != [wr]:
            raise RuntimeError(
                f"replay placement {board.fen()} does not match node {fen_of(self.place[vid])}"
            )
        if pack_state(state) != self.state[vid]:
            raise RuntimeError("replay method state diverged from the stored node")


def dummy_state(tag: int) -> tuple:
    return (tag, 0, 0, 0, 0, 0, -1, -1, -1, -1, -1, 0)


def make_chain(moves: int) -> tuple[Graph, int]:
    graph = Graph()
    ids = []
    for index in range(moves):
        ids.append(graph.node(1000 + index, dummy_state(index))[0])
    graph.roots = [ids[0]]
    for index in range(moves - 1):
        graph.set_edges(ids[index], [(1, 0, 1, T_GOTO, ids[index + 1], 5000 + index)])
    graph.set_edges(ids[-1], [(1, 0, 1, T_MATE, -1, -1)])
    return graph, ids[0]


def self_test() -> None:
    assert place_id(1, 2, 3) == 1 | (2 << 6) | (3 << 12)
    assert unpid(place_id(4, 5, 6)) == (4, 5, 6)
    initial = pack_state(initial_state())
    assert pack_state(unpack_state(initial)) == initial
    sample = pack_state({
        "mode": "continue",
        "phase": None,
        "rule": "FR1",
        "mate_remaining": None,
        "had_cage": True,
        "targets": {
            "kind": "rank",
            "corner": "a1",
            "rook": "c2",
            "king": "b3",
            "edges": ["b1", "a1"],
            "ambiguous_both": True,
        },
    })
    assert pack_state(unpack_state(sample)) == sample

    adjacent = placement_board(chess.E1, chess.A1, chess.D2)
    assert adjacent.status() & chess.STATUS_OPPOSITE_CHECK
    checking = placement_board(chess.E1, chess.H4, chess.H8)
    assert checking.status() & chess.STATUS_OPPOSITE_CHECK
    legal = placement_board(chess.E1, chess.A1, chess.E8)
    assert legal.status() == 0

    short, root = make_chain(50)
    short.analyze()
    assert short.reasons[root] == 0, reason_names(short.reasons[root])
    assert short.max_len[root] == 50

    long, root = make_chain(51)
    long.analyze()
    assert long.reasons[root] == R_FIFTY, reason_names(long.reasons[root])

    graph = Graph()
    a = graph.node(7, dummy_state(1))[0]
    b = graph.node(7, dummy_state(2))[0]
    c = graph.node(8, dummy_state(3))[0]
    graph.roots = [a]
    graph.set_edges(a, [(1, 0, 1, T_GOTO, b, 10)])
    graph.set_edges(b, [(1, 0, 1, T_MATE, -1, -1)])
    graph.set_edges(c, [(1, 0, 1, T_MATE, -1, -1)])
    graph.analyze()
    assert graph.reasons[a] == 0
    assert graph.max_len[a] == 2

    graph = Graph()
    nodes = [graph.node(9, dummy_state(i))[0] for i in range(3)]
    graph.roots = [nodes[0]]
    graph.set_edges(nodes[0], [(1, 0, 1, T_GOTO, nodes[1], 11)])
    graph.set_edges(nodes[1], [(1, 0, 1, T_GOTO, nodes[2], 12)])
    graph.set_edges(nodes[2], [(1, 0, 1, T_MATE, -1, -1)])
    graph.analyze()
    assert graph.reasons[nodes[0]] & R_REPEAT

    graph = Graph()
    nodes = [graph.node(20 + i, dummy_state(i))[0] for i in range(4)]
    graph.roots = [nodes[0]]
    graph.set_edges(nodes[0], [(1, 0, 1, T_GOTO, nodes[1], 42)])
    graph.set_edges(nodes[1], [(1, 0, 1, T_GOTO, nodes[2], 42)])
    graph.set_edges(nodes[2], [(1, 0, 1, T_GOTO, nodes[3], 42)])
    graph.set_edges(nodes[3], [(1, 0, 1, T_MATE, -1, -1)])
    graph.analyze()
    assert graph.reasons[nodes[0]] & R_REPEAT

    graph = Graph()
    left = graph.node(30, dummy_state(1))[0]
    right = graph.node(31, dummy_state(2))[0]
    graph.roots = [left]
    graph.set_edges(left, [(1, 0, 1, T_GOTO, right, 1), (1, 1, 2, T_ROOK, -1, -1)])
    graph.set_edges(right, [(1, 0, 1, T_MATE, -1, -1)])
    graph.analyze()
    assert graph.reasons[left] & R_ROOK
    assert graph.reasons[left] & R_REPEAT == 0

    graph = Graph()
    a = graph.node(40, dummy_state(1))[0]
    b = graph.node(41, dummy_state(2))[0]
    graph.roots = [a]
    graph.set_edges(a, [(1, 0, 1, T_GOTO, b, 2)])
    graph.set_edges(b, [(1, 0, 1, T_GOTO, a, 3)])
    graph.analyze()
    assert graph.reasons[a] & R_NONTERM
    assert graph.reasons[a] & R_REPEAT
    assert graph.reasons[a] & R_FIFTY
    cycle = graph._cycle_from(a)
    assert cycle[0][0] == a
    assert graph.echild[cycle[-1][1]] == a

    poisoned = Graph()
    root = poisoned.node(50, dummy_state(1))[0]
    mate = poisoned.node(51, dummy_state(2))[0]
    chain = [poisoned.node(60, dummy_state(10 + i))[0] for i in range(3)]
    poisoned.roots = [root]
    poisoned.set_edges(root, [
        (1, 0, 1, T_MATE, -1, -1),
        (2, 2, 3, T_GOTO, chain[0], 70),
    ])
    poisoned.set_edges(chain[0], [(2, 0, 1, T_GOTO, chain[1], 71)])
    poisoned.set_edges(chain[1], [(2, 0, 1, T_GOTO, chain[2], 72)])
    poisoned.set_edges(chain[2], [(2, 0, 1, T_MATE, -1, -1)])
    poisoned.set_edges(mate, [(1, 0, 1, T_MATE, -1, -1)])
    poisoned.analyze()
    assert poisoned.reasons[root] & R_REPEAT
    assert poisoned.max_len[root] == 0
    print("self-test ok")


def verify_example(example: dict) -> None:
    board = chess.Board(example["fen"])
    state = example["state"]
    if not example["steps"] and example.get("repeated"):
        return
    for step in example["steps"]:
        kind = step["kind"]
        if kind in ("missing_move", "selector_error", "white_checkmated"):
            result = resolve(board, state)
            assert not result.get("candidates"), step
            return
        if kind == "illegal_move":
            result = resolve(board, state)
            assert any(cand["uci"] == step["uci"] for cand in result.get("candidates") or [])
            assert chess.Move.from_uci(step["uci"]) not in board.legal_moves
            return
        result = resolve(board, state)
        chosen = [cand for cand in result.get("candidates") or [] if cand["uci"] == step["uci"]]
        assert chosen, (step, result.get("rule"), result.get("observations"))
        assert chosen[0]["rule"] == step["rule"], (chosen[0]["rule"], step["rule"])
        move = chess.Move.from_uci(step["uci"])
        board.push(move)
        if kind == "mate":
            assert board.is_checkmate()
            return
        if kind == "stalemate":
            assert board.is_stalemate()
            return
        if kind == "rook_lost":
            reply = chess.Move.from_uci(step["black_uci"])
            assert reply in board.legal_moves
            board.push(reply)
            assert not list(board.pieces(chess.ROOK, chess.WHITE))
            return
        reply = chess.Move.from_uci(step["black_uci"])
        assert reply in board.legal_moves
        board.push(reply)
        state = chosen[0]["state"]
    if example.get("repeated"):
        assert board.fen().split(" ")[0] == example["repeated"]["fen"].split(" ")[0]


def explore(limit: int | None, cross_check: bool) -> dict:
    hashes = check_frozen_hashes()
    log("frozen hashes match")
    geo = count_geometric()
    log(f"geometric {json.dumps(geo)}")
    chess_count = None
    if cross_check:
        t0 = time.perf_counter()
        chess_count = count_python_chess()
        chess_count["seconds"] = round(time.perf_counter() - t0, 3)
        log(f"python-chess {json.dumps(chess_count)}")
        if chess_count["legal"] != geo["legal"] or chess_count["other_status"]:
            raise SystemExit("legal-start counts disagree")
    graph = Graph()
    for count, (wk, wr, bk) in enumerate(iter_legal_starts()):
        if limit is not None and count >= limit:
            break
        graph.add_root(wk, wr, bk)
    if limit is None and len(graph.roots) != geo["legal"]:
        raise SystemExit(f"root count {len(graph.roots)} != {geo['legal']}")
    log(f"roots {len(graph.roots)}")
    t0 = time.perf_counter()
    graph.expand_all()
    expand_seconds = time.perf_counter() - t0
    t1 = time.perf_counter()
    graph.analyze()
    analyze_seconds = time.perf_counter() - t1
    log("analyze done")
    bands = graph.arrival_bands()
    log(
        f"arrival finite max {bands['finite_max_arrival']} "
        f"deep mate nodes {len(bands['deep_mate_nodes'])} "
        f"downstream of cycle {bands['reachable_cycles']}"
    )
    audit = graph.clock_audit(bands)
    log(
        f"clock audit consistent {audit['consistent']} "
        f"deep {audit['deep_checked']} mismatches {len(audit['deep_mismatches'])} "
        f"clock94 mismatches {audit['clock94_mismatches']}"
    )
    stats = graph.indicators()
    example = None
    if stats["starts_that_mate_under_every_choice_and_reply"] != len(graph.roots):
        example = graph.failure_example()
        verify_example(example)
        log(f"failure example {example['failure']} {example['fen']}")
    else:
        example = graph.success_example()
        verify_example(example)
        log(f"success example L check {example['fen']}")
    cohort_example = None
    if stats["cohort"] and not stats["all_starts_succeed"]:
        cohort_example = graph.success_example()
        if cohort_example is not None:
            verify_example(cohort_example)
    complete = bool(audit["consistent"])
    payload = {
        "hashes": hashes,
        "harness_sha256": sha256_file(__file__),
        "python": sys.version,
        "python_chess": chess.__version__,
        "geometric": geo,
        "python_chess_count": chess_count,
        "limit": limit,
        "nodes": len(graph.place),
        "edges": len(graph.erule),
        "mate_calls": graph.mate_calls,
        "mate_seconds": round(graph.mate_seconds, 3),
        "expand_seconds": round(expand_seconds, 3),
        "analyze_seconds": round(analyze_seconds, 3),
        "notes": graph.notes,
        "note_count": graph.note_count,
        "clock_audit": {key: value for key, value in audit.items() if key != "deep_mismatches"}
        | {"deep_mismatch_examples": audit["deep_mismatches"][:5]},
        "indicators": stats,
        "example": example,
        "cohort_longest_example": cohort_example,
        "repetition_checked": True,
        "fifty_move_checked": True,
        "exhaustive": limit is None,
        "complete": complete and limit is None,
    }
    return payload


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--cross-check", action="store_true")
    parser.add_argument("--explore", action="store_true")
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    if args.count or args.cross_check:
        check_frozen_hashes()
        if args.count:
            t0 = time.perf_counter()
            geo = count_geometric()
            geo["seconds"] = round(time.perf_counter() - t0, 3)
            print(json.dumps(geo, indent=2))
        if args.cross_check:
            t0 = time.perf_counter()
            found = count_python_chess()
            found["seconds"] = round(time.perf_counter() - t0, 3)
            print(json.dumps(found, indent=2))
        return 0
    if args.pilot or args.explore:
        limit = args.pilot if args.pilot else None
        payload = explore(limit, cross_check=bool(args.explore))
        output = args.output
        if not output:
            output = (
                r"C:\temp\grok-krk-quarter\measure_r3r2_result.json"
                if args.explore
                else r"C:\temp\grok-krk-quarter\measure_r3r2_pilot.json"
            )
        with open(output, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
        log(f"wrote {output}")
        indicators = payload["indicators"]
        print(json.dumps({
            "examined": indicators["legal_starting_positions_examined"],
            "success": indicators["starts_that_mate_under_every_choice_and_reply"],
            "maximum_L": indicators["maximum_L"],
            "mean_L": indicators["mean_L"],
            "failures": indicators["failure_counts"],
            "complete": payload["complete"],
            "nodes": payload["nodes"],
            "edges": payload["edges"],
        }, indent=2))
        return 0 if payload["clock_audit"]["consistent"] else 2
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
