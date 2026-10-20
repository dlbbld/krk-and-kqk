from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Callable, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

import chess
import kqk_half_board as kqk
from kqk_half_board import Candidate, MethodState


BoardKey = Tuple[str, int, int, int]  # ('W' or 'B', wk, wq, bk)
WNodeKey = Tuple[int, int, int, MethodState]
BNodeKey = Tuple[int, int, int, MethodState]


@dataclass(frozen=True)
class SubtreeSummary:
    ok: bool
    failures: FrozenSet[str]
    max_white_moves: int  # From this node to mate (if ok)
    wk_mask: int
    wq_mask: int
    bk_mask: int
    has_internal_repeat: bool
    fail_example: Optional[Tuple[str, str]] = None  # (failure_type, detail)


@dataclass
class StartEvalResult:
    fen: str
    ok: bool
    failures: Set[str]
    longest_white_moves: Optional[int]
    fail_detail: Optional[Tuple[str, str]] = None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def is_queen_attacking_bk(wk: int, wq: int, bk: int) -> bool:
    """Independent geometric check for whether White's queen at wq attacks Black's king at bk (with wk blocking)."""
    f_wk, r_wk = wk & 7, wk >> 3
    f_wq, r_wq = wq & 7, wq >> 3
    f_bk, r_bk = bk & 7, bk >> 3

    df = f_bk - f_wq
    dr = r_bk - r_wq
    if df != 0 and dr != 0 and abs(df) != abs(dr):
        return False

    step_f = 0 if df == 0 else (1 if df > 0 else -1)
    step_r = 0 if dr == 0 else (1 if dr > 0 else -1)

    curr_f, curr_r = f_wq + step_f, r_wq + step_r
    while (curr_f, curr_r) != (f_bk, r_bk):
        if (curr_f, curr_r) == (f_wk, r_wk):
            return False
        curr_f += step_f
        curr_r += step_r
    return True


def make_board(wk: int, wq: int, bk: int, turn: chess.Color = chess.WHITE) -> chess.Board:
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    board.turn = turn
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board


def enumerate_legal_starts() -> Tuple[List[Tuple[int, int, int]], Dict[str, int]]:
    """Independently derive and cross-check all legal KQK starting positions with White to move."""
    total_ordered_distinct = 0
    adjacent_kings_excluded = 0
    black_in_check_excluded = 0
    legal_starts: List[Tuple[int, int, int]] = []

    for wk in range(64):
        f_wk, r_wk = wk & 7, wk >> 3
        for wq in range(64):
            if wq == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wq:
                    continue
                total_ordered_distinct += 1
                f_bk, r_bk = bk & 7, bk >> 3
                if max(abs(f_wk - f_bk), abs(r_wk - r_bk)) <= 1:
                    adjacent_kings_excluded += 1
                    continue
                if is_queen_attacking_bk(wk, wq, bk):
                    black_in_check_excluded += 1
                    continue
                board = make_board(wk, wq, bk, chess.WHITE)
                if not board.is_valid():
                    raise RuntimeError(
                        f"Discrepancy between geometric legality and python-chess in {board.fen()}"
                    )
                legal_starts.append((wk, wq, bk))

    stats = {
        "total_ordered_distinct_triples": total_ordered_distinct,
        "adjacent_kings_excluded": adjacent_kings_excluded,
        "black_in_check_excluded": black_in_check_excluded,
        "legal_starts": len(legal_starts),
    }
    return legal_starts, stats


class HarnessEvaluator:
    """
    Exhaustive game-graph evaluator with full board-history repetition checking on both turns,
    cycle detection on full state (board + method state), 50-move limit checking, and DAG memoization
    guarded by piece-square bitmasks so history-sensitive paths are always expanded with exact history.
    """

    def __init__(
        self,
        selector_fn: Callable[[chess.Board, MethodState], List[Candidate]],
        max_white_moves: int = 50,
    ) -> None:
        self.selector_fn = selector_fn
        self.max_white_moves = max_white_moves

        # Transition caches
        self._white_cand_cache: Dict[WNodeKey, Tuple[Optional[str], List[Tuple[chess.Move, int, int, str, Tuple[str, ...], MethodState]]]] = {}
        self._black_reply_cache: Dict[Tuple[int, int, int], Tuple[bool, bool, List[Tuple[chess.Move, bool, int]]]] = {}

        # History-free subtree summary caches (used only when prefix bitmasks are disjoint from subtree)
        self._w_summary_cache: Dict[WNodeKey, SubtreeSummary] = {}
        self._b_summary_cache: Dict[BNodeKey, SubtreeSummary] = {}

    def _get_white_transitions(
        self, wk: int, wq: int, bk: int, state: MethodState
    ) -> Tuple[Optional[str], List[Tuple[chess.Move, int, int, str, Tuple[str, ...], MethodState]]]:
        key = (wk, wq, bk, state)
        if state.continuation != "START" and key in self._white_cand_cache:
            return self._white_cand_cache[key]

        board = make_board(wk, wq, bk, chess.WHITE)
        try:
            cands = self.selector_fn(board, state)
        except Exception as exc:
            res = (f"selector_exception: {exc}", [])
            if state.continuation != "START":
                self._white_cand_cache[key] = res
            return res

        if not cands:
            res = ("no_candidates_returned", [])
            if state.continuation != "START":
                self._white_cand_cache[key] = res
            return res

        legal_set = set(board.legal_moves)
        transitions: List[Tuple[chess.Move, int, int, str, Tuple[str, ...], MethodState]] = []
        for c in cands:
            if c.move not in legal_set:
                res = (f"illegal_move: {c.move.uci()} ({c.rule})", [])
                if state.continuation != "START":
                    self._white_cand_cache[key] = res
                return res
            if c.move.from_square == wk:
                n_wk, n_wq = c.move.to_square, wq
            elif c.move.from_square == wq:
                n_wk, n_wq = wk, c.move.to_square
            else:
                res = (f"invalid_from_square: {c.move.uci()}", [])
                if state.continuation != "START":
                    self._white_cand_cache[key] = res
                return res
            transitions.append((c.move, n_wk, n_wq, c.rule, c.trace, c.next_state))

        res = (None, transitions)
        if state.continuation != "START":
            self._white_cand_cache[key] = res
        return res

    def _get_black_transitions(
        self, wk: int, wq: int, bk: int
    ) -> Tuple[bool, bool, List[Tuple[chess.Move, bool, int]]]:
        """Returns (is_checkmate, is_stalemate, [(move, captures_queen, next_bk), ...])."""
        key = (wk, wq, bk)
        cached = self._black_reply_cache.get(key)
        if cached is not None:
            return cached

        board = make_board(wk, wq, bk, chess.BLACK)
        legal = list(board.legal_moves)
        if not legal:
            in_chk = board.is_check()
            res = (in_chk, not in_chk, [])
            self._black_reply_cache[key] = res
            return res

        replies: List[Tuple[chess.Move, bool, int]] = []
        for m in legal:
            captures_q = m.to_square == wq
            replies.append((m, captures_q, m.to_square))
        res = (False, False, replies)
        self._black_reply_cache[key] = res
        return res

    def _prefix_overlaps_subtree(
        self,
        board_counts: Dict[BoardKey, int],
        sub: SubtreeSummary,
    ) -> bool:
        if sub.has_internal_repeat:
            return True
        for (_turn, p_wk, p_wq, p_bk), cnt in board_counts.items():
            if cnt > 0:
                if (
                    (sub.wk_mask & (1 << p_wk))
                    and (sub.wq_mask & (1 << p_wq))
                    and (sub.bk_mask & (1 << p_bk))
                ):
                    return True
        return False

    def _eval_white(
        self,
        wk: int,
        wq: int,
        bk: int,
        state: MethodState,
        white_moves_done: int,
        board_counts: Dict[BoardKey, int],
        state_stack: Set[Tuple[str, int, int, int, MethodState]],
        can_populate_cache: bool,
    ) -> SubtreeSummary:
        b_key: BoardKey = ("W", wk, wq, bk)
        s_key = ("W", wk, wq, bk, state)

        # Check cached summary if available (before pushing b_key)
        w_cache_key: WNodeKey = (wk, wq, bk, state)
        if state.continuation != "START":
            cached = self._w_summary_cache.get(w_cache_key)
            if cached is not None and not self._prefix_overlaps_subtree(board_counts, cached):
                if cached.ok and (white_moves_done + cached.max_white_moves <= self.max_white_moves):
                    return cached

        new_count = board_counts.get(b_key, 0) + 1
        if new_count >= 3:
            fen = make_board(wk, wq, bk, chess.WHITE).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("threefold_repetition",)),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=True,
                fail_example=("threefold_repetition", f"White turn 3rd occurrence at {fen} state={state}"),
            )

        if s_key in state_stack:
            fen = make_board(wk, wq, bk, chess.WHITE).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("cycle_non_terminating", "threefold_repetition")),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=True,
                fail_example=("cycle_non_terminating", f"White cycle at {fen} state={state}"),
            )

        if white_moves_done >= self.max_white_moves:
            fen = make_board(wk, wq, bk, chess.WHITE).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("fifty_move_limit",)),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=(new_count > 1),
                fail_example=("fifty_move_limit", f"Exceeded {self.max_white_moves} White moves at {fen} state={state}"),
            )

        err, transitions = self._get_white_transitions(wk, wq, bk, state)
        if err is not None:
            fen = make_board(wk, wq, bk, chess.WHITE).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("missing_or_illegal_move",)),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=(new_count > 1),
                fail_example=("missing_or_illegal_move", f"{err} at {fen} state={state}"),
            )

        board_counts[b_key] = new_count
        state_stack.add(s_key)

        all_ok = True
        failures: Set[str] = set()
        max_rem = 0
        wk_mask = 1 << wk
        wq_mask = 1 << wq
        bk_mask = 1 << bk
        has_repeat = new_count > 1
        first_fail: Optional[Tuple[str, str]] = None

        for move, n_wk, n_wq, rule, _trace, next_state in transitions:
            child_sub = self._eval_black(
                n_wk,
                n_wq,
                bk,
                next_state,
                white_moves_done + 1,
                board_counts,
                state_stack,
                can_populate_cache and (new_count == 1),
            )
            wk_mask |= child_sub.wk_mask
            wq_mask |= child_sub.wq_mask
            bk_mask |= child_sub.bk_mask
            if child_sub.has_internal_repeat or (
                (child_sub.wk_mask & (1 << wk))
                and (child_sub.wq_mask & (1 << wq))
                and (child_sub.bk_mask & (1 << bk))
            ):
                # Check if b_key itself could have repeated inside child
                if child_sub.has_internal_repeat:
                    has_repeat = True
            if not child_sub.ok:
                all_ok = False
                failures.update(child_sub.failures)
                if first_fail is None and child_sub.fail_example is not None:
                    first_fail = (
                        child_sub.fail_example[0],
                        f"{move.uci()}[{rule}] -> {child_sub.fail_example[1]}",
                    )
            else:
                if 1 + child_sub.max_white_moves > max_rem:
                    max_rem = 1 + child_sub.max_white_moves

        state_stack.remove(s_key)
        if new_count == 1:
            del board_counts[b_key]
        else:
            board_counts[b_key] = new_count - 1

        summary = SubtreeSummary(
            ok=all_ok,
            failures=frozenset(failures),
            max_white_moves=max_rem if all_ok else 0,
            wk_mask=wk_mask,
            wq_mask=wq_mask,
            bk_mask=bk_mask,
            has_internal_repeat=has_repeat,
            fail_example=first_fail,
        )

        if (
            can_populate_cache
            and state.continuation != "START"
            and all_ok
            and not has_repeat
        ):
            self._w_summary_cache[w_cache_key] = summary

        return summary

    def _eval_black(
        self,
        wk: int,
        wq: int,
        bk: int,
        state: MethodState,
        white_moves_done: int,
        board_counts: Dict[BoardKey, int],
        state_stack: Set[Tuple[str, int, int, int, MethodState]],
        can_populate_cache: bool,
    ) -> SubtreeSummary:
        is_mate, is_stale, replies = self._get_black_transitions(wk, wq, bk)
        if is_mate:
            return SubtreeSummary(
                ok=True,
                failures=frozenset(),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=False,
            )

        if is_stale:
            fen = make_board(wk, wq, bk, chess.BLACK).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("stalemate",)),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=False,
                fail_example=("stalemate", f"Stalemate at {fen} state={state}"),
            )

        b_key: BoardKey = ("B", wk, wq, bk)
        s_key = ("B", wk, wq, bk, state)
        b_cache_key: BNodeKey = (wk, wq, bk, state)

        cached = self._b_summary_cache.get(b_cache_key)
        if cached is not None and not self._prefix_overlaps_subtree(board_counts, cached):
            if cached.ok and (white_moves_done + cached.max_white_moves <= self.max_white_moves):
                return cached

        new_count = board_counts.get(b_key, 0) + 1
        if new_count >= 3:
            fen = make_board(wk, wq, bk, chess.BLACK).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("threefold_repetition",)),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=True,
                fail_example=("threefold_repetition", f"Black turn 3rd occurrence at {fen} state={state}"),
            )

        if s_key in state_stack:
            fen = make_board(wk, wq, bk, chess.BLACK).fen()
            return SubtreeSummary(
                ok=False,
                failures=frozenset(("cycle_non_terminating", "threefold_repetition")),
                max_white_moves=0,
                wk_mask=1 << wk,
                wq_mask=1 << wq,
                bk_mask=1 << bk,
                has_internal_repeat=True,
                fail_example=("cycle_non_terminating", f"Black cycle at {fen} state={state}"),
            )

        # Check queen loss first across all legal Black replies
        for m, captures_q, _next_bk in replies:
            if captures_q:
                fen = make_board(wk, wq, bk, chess.BLACK).fen()
                return SubtreeSummary(
                    ok=False,
                    failures=frozenset(("queen_lost",)),
                    max_white_moves=0,
                    wk_mask=1 << wk,
                    wq_mask=1 << wq,
                    bk_mask=1 << bk,
                    has_internal_repeat=(new_count > 1),
                    fail_example=("queen_lost", f"Black captures queen with {m.uci()} at {fen}"),
                )

        board_counts[b_key] = new_count
        state_stack.add(s_key)

        all_ok = True
        failures: Set[str] = set()
        max_rem = 0
        wk_mask = 1 << wk
        wq_mask = 1 << wq
        bk_mask = 1 << bk
        has_repeat = new_count > 1
        first_fail: Optional[Tuple[str, str]] = None

        for m, _captures_q, next_bk in replies:
            child_sub = self._eval_white(
                wk,
                wq,
                next_bk,
                state,
                white_moves_done,
                board_counts,
                state_stack,
                can_populate_cache and (new_count == 1),
            )
            wk_mask |= child_sub.wk_mask
            wq_mask |= child_sub.wq_mask
            bk_mask |= child_sub.bk_mask
            if child_sub.has_internal_repeat:
                has_repeat = True
            if not child_sub.ok:
                all_ok = False
                failures.update(child_sub.failures)
                if first_fail is None and child_sub.fail_example is not None:
                    first_fail = (
                        child_sub.fail_example[0],
                        f"{m.uci()} -> {child_sub.fail_example[1]}",
                    )
            else:
                if child_sub.max_white_moves > max_rem:
                    max_rem = child_sub.max_white_moves

        state_stack.remove(s_key)
        if new_count == 1:
            del board_counts[b_key]
        else:
            board_counts[b_key] = new_count - 1

        summary = SubtreeSummary(
            ok=all_ok,
            failures=frozenset(failures),
            max_white_moves=max_rem if all_ok else 0,
            wk_mask=wk_mask,
            wq_mask=wq_mask,
            bk_mask=bk_mask,
            has_internal_repeat=has_repeat,
            fail_example=first_fail,
        )

        if can_populate_cache and all_ok and not has_repeat:
            self._b_summary_cache[b_cache_key] = summary

        return summary

    def evaluate_start(
        self, wk: int, wq: int, bk: int, initial_state: Optional[MethodState] = None
    ) -> StartEvalResult:
        if initial_state is None:
            initial_state = MethodState()
        board = make_board(wk, wq, bk, chess.WHITE)
        board_counts: Dict[BoardKey, int] = {}
        state_stack: Set[Tuple[str, int, int, int, MethodState]] = set()
        sub = self._eval_white(
            wk,
            wq,
            bk,
            initial_state,
            white_moves_done=0,
            board_counts=board_counts,
            state_stack=state_stack,
            can_populate_cache=True,
        )
        return StartEvalResult(
            fen=board.fen(),
            ok=sub.ok,
            failures=set(sub.failures),
            longest_white_moves=sub.max_white_moves if sub.ok else None,
            fail_detail=sub.fail_example,
        )

    def extract_longest_line(
        self, wk: int, wq: int, bk: int, initial_state: Optional[MethodState] = None
    ) -> Tuple[str, List[Dict[str, str]]]:
        """Reconstruct a complete longest permitted mating line (PGN + per-move rule trace) for a successful start."""
        if initial_state is None:
            initial_state = MethodState()
        state = initial_state
        curr_wk, curr_wq, curr_bk = wk, wq, bk
        board = make_board(curr_wk, curr_wq, curr_bk, chess.WHITE)
        board_counts: Dict[BoardKey, int] = {}
        state_stack: Set[Tuple[str, int, int, int, MethodState]] = set()
        steps: List[Dict[str, str]] = []
        pgn_tokens: List[str] = []
        white_move_no = 0

        while True:
            b_key_w: BoardKey = ("W", curr_wk, curr_wq, curr_bk)
            board_counts[b_key_w] = board_counts.get(b_key_w, 0) + 1
            state_stack.add(("W", curr_wk, curr_wq, curr_bk, state))

            _err, transitions = self._get_white_transitions(curr_wk, curr_wq, curr_bk, state)
            best_choice = None
            best_rem = -1
            for move, n_wk, n_wq, rule, trace, next_state in transitions:
                sub_b = self._eval_black(
                    n_wk,
                    n_wq,
                    curr_bk,
                    next_state,
                    white_move_no + 1,
                    board_counts,
                    state_stack,
                    can_populate_cache=False,
                )
                if sub_b.ok and sub_b.max_white_moves > best_rem:
                    best_rem = sub_b.max_white_moves
                    best_choice = (move, n_wk, n_wq, rule, trace, next_state)

            assert best_choice is not None
            move, n_wk, n_wq, rule, trace, next_state = best_choice
            white_move_no += 1
            w_san = board.san(move)
            board.push(move)
            curr_wk, curr_wq = n_wk, n_wq
            state = next_state
            trace_str = " -> ".join(trace)

            is_mate, _is_stale, replies = self._get_black_transitions(curr_wk, curr_wq, curr_bk)
            if is_mate:
                pgn_tokens.append(f"{white_move_no}. {w_san} {{{rule}}}")
                steps.append(
                    {
                        "move_number": str(white_move_no),
                        "white_san": w_san,
                        "white_uci": move.uci(),
                        "rule": rule,
                        "trace": trace_str,
                        "black_san": "",
                        "black_uci": "",
                    }
                )
                break

            b_key_b: BoardKey = ("B", curr_wk, curr_wq, curr_bk)
            board_counts[b_key_b] = board_counts.get(b_key_b, 0) + 1
            state_stack.add(("B", curr_wk, curr_wq, curr_bk, state))

            best_reply = None
            best_w_rem = -1
            for b_move, _cap, next_bk in replies:
                sub_w = self._eval_white(
                    curr_wk,
                    curr_wq,
                    next_bk,
                    state,
                    white_move_no,
                    board_counts,
                    state_stack,
                    can_populate_cache=False,
                )
                if sub_w.ok and sub_w.max_white_moves > best_w_rem:
                    best_w_rem = sub_w.max_white_moves
                    best_reply = (b_move, next_bk)

            assert best_reply is not None
            b_move, next_bk = best_reply
            b_san = board.san(b_move)
            board.push(b_move)
            curr_bk = next_bk

            pgn_tokens.append(f"{white_move_no}. {w_san} {{{rule}}} {b_san}")
            steps.append(
                {
                    "move_number": str(white_move_no),
                    "white_san": w_san,
                    "white_uci": move.uci(),
                    "rule": rule,
                    "trace": trace_str,
                    "black_san": b_san,
                    "black_uci": b_move.uci(),
                }
            )

        pgn = " ".join(pgn_tokens) + " 1-0"
        return pgn, steps


def run_harness_controls() -> Dict[str, Dict[str, object]]:
    """
    Small synthetic controls testing the measurement harness for:
    1. Success across tied choices and Black replies (computing longest line L(s))
    2. A failing choice among tied candidates (must fail, not hidden by successful choice)
    3. Cycles in full (board, method_state)
    4. Second board occurrence across distinct method states (must succeed)
    5. Claimable threefold repetition on White's turn across distinct method states (must fail)
    6. Claimable threefold repetition on Black's turn across distinct method states (must fail)
    """
    results: Dict[str, Dict[str, object]] = {}

    # Base position: BK on a8, WK on b6, WQ on d7 (White can mate in 1 with Qb7#, or wait with Qe7 then Qb7#)
    wk0, wq0, bk0 = chess.B6, chess.D7, chess.A8

    # Control 1: Universal success with two tied choices (1-move mate vs 2-move mate)
    def sel_success(board: chess.Board, state: MethodState) -> List[Candidate]:
        if state.continuation == "START":
            return [
                Candidate(chess.Move(chess.D7, chess.B7), "C_MATE1", ("C_MATE1",), MethodState("DONE")),
                Candidate(chess.Move(chess.D7, chess.E7), "C_WAIT", ("C_WAIT",), MethodState("STEP2")),
            ]
        return [Candidate(chess.Move(chess.E7, chess.B7), "C_MATE2", ("C_MATE2",), MethodState("DONE"))]

    ev1 = HarnessEvaluator(sel_success)
    r1 = ev1.evaluate_start(wk0, wq0, bk0)
    assert r1.ok and r1.longest_white_moves == 2, f"Control 1 failed: {r1}"
    results["control_1_success_longest_line"] = {
        "ok": r1.ok,
        "longest_white_moves": r1.longest_white_moves,
        "failures": sorted(r1.failures),
    }

    # Control 2: Failing choice (one branch mates in 1, tied branch stalemates with Qc7)
    def sel_failing_choice(board: chess.Board, state: MethodState) -> List[Candidate]:
        return [
            Candidate(chess.Move(chess.D7, chess.B7), "C_GOOD", ("C_GOOD",), MethodState("DONE")),
            Candidate(chess.Move(chess.D7, chess.C7), "C_STALE", ("C_STALE",), MethodState("DONE")),
        ]

    ev2 = HarnessEvaluator(sel_failing_choice)
    r2 = ev2.evaluate_start(wk0, wq0, bk0)
    assert (not r2.ok) and ("stalemate" in r2.failures), f"Control 2 failed: {r2}"
    results["control_2_failing_choice_not_hidden"] = {
        "ok": r2.ok,
        "failures": sorted(r2.failures),
        "detail": r2.fail_detail,
    }

    # Control 3: Cycle in full (board, method_state)
    def sel_cycle(board: chess.Board, state: MethodState) -> List[Candidate]:
        wq = list(board.pieces(chess.QUEEN, chess.WHITE))[0]
        target = chess.E7 if wq == chess.D7 else chess.D7
        return [Candidate(chess.Move(wq, target), "C_LOOP", ("C_LOOP",), MethodState("LOOP"))]

    ev3 = HarnessEvaluator(sel_cycle)
    r3 = ev3.evaluate_start(wk0, wq0, bk0, MethodState("LOOP"))
    assert (not r3.ok) and ("cycle_non_terminating" in r3.failures), f"Control 3 failed: {r3}"
    results["control_3_full_state_cycle"] = {
        "ok": r3.ok,
        "failures": sorted(r3.failures),
        "detail": r3.fail_detail,
    }

    # Control 4: Second board occurrence across distinct method states (2 occurrences < 3 -> must SUCCEED)
    # Start: BK=a8, WK=b6, WQ=d7 (state START).
    # Move 1 (START->S1): Qd7-e7 (BK forced Ka8-b8)
    # Move 2 (S1->S2): Qe7-d7 (BK forced Kb8-a8) -> Board (W, b6, d7, a8) occurs a 2nd time on White's turn in state S2!
    # Move 3 (S2->DONE): Qd7-b7# (checkmate in 3 White moves!)
    def sel_second_occurrence_ok(board: chess.Board, state: MethodState) -> List[Candidate]:
        if state.continuation == "START":
            return [Candidate(chess.Move(chess.D7, chess.E7), "S0", ("S0",), MethodState("S1"))]
        if state.continuation == "S1":
            return [Candidate(chess.Move(chess.E7, chess.D7), "S1", ("S1",), MethodState("S2"))]
        return [Candidate(chess.Move(chess.D7, chess.B7), "S2_MATE", ("S2_MATE",), MethodState("DONE"))]

    ev4 = HarnessEvaluator(sel_second_occurrence_ok)
    r4 = ev4.evaluate_start(wk0, wq0, bk0)
    assert r4.ok and r4.longest_white_moves == 3, f"Control 4 failed: {r4}"
    results["control_4_second_occurrence_distinct_state_succeeds"] = {
        "ok": r4.ok,
        "longest_white_moves": r4.longest_white_moves,
        "failures": sorted(r4.failures),
    }

    # Control 5: Claimable threefold repetition on White's turn across distinct method states (START, S2, S4)
    # No (board, state) pair ever repeats, but (W, b6, d7, a8) occurs 3 times on White's turn!
    def sel_threefold_white_distinct(board: chess.Board, state: MethodState) -> List[Candidate]:
        c = state.continuation
        if c == "START":
            return [Candidate(chess.Move(chess.D7, chess.E7), "R1", ("R1",), MethodState("S1"))]
        if c == "S1":
            return [Candidate(chess.Move(chess.E7, chess.D7), "R2", ("R2",), MethodState("S2"))]
        if c == "S2":
            return [Candidate(chess.Move(chess.D7, chess.E7), "R3", ("R3",), MethodState("S3"))]
        if c == "S3":
            return [Candidate(chess.Move(chess.E7, chess.D7), "R4", ("R4",), MethodState("S4"))]
        return [Candidate(chess.Move(chess.D7, chess.B7), "R5", ("R5",), MethodState("DONE"))]

    ev5 = HarnessEvaluator(sel_threefold_white_distinct)
    r5 = ev5.evaluate_start(wk0, wq0, bk0)
    assert (
        (not r5.ok)
        and ("threefold_repetition" in r5.failures)
        and ("cycle_non_terminating" not in r5.failures)
    ), f"Control 5 failed: {r5}"
    results["control_5_threefold_white_turn_distinct_states_fails"] = {
        "ok": r5.ok,
        "failures": sorted(r5.failures),
        "detail": r5.fail_detail,
    }

    # Control 6: Claimable threefold repetition on Black's turn across distinct method states
    # Start: BK=a8, WK=b6, WQ=f7 (state START).
    # Move 1 (START->T1): Qf7-e7 -> Black-to-move position B_target = (B, b6, e7, a8) #1; BK forced Ka8-b8.
    # Move 2 (T1->T2): Qe7-d7 -> BK forced Kb8-a8.
    # Move 3 (T2->T3): Qd7-e7 -> Black-to-move position B_target = (B, b6, e7, a8) #2; BK forced Ka8-b8.
    # Move 4 (T3->T4): Qe7-d7 -> BK forced Kb8-a8.
    # Move 5 (T4->T5): Qd7-e7 -> Black-to-move position B_target = (B, b6, e7, a8) #3 on Black's turn!
    # Notice on White's turn, (W, b6, f7, a8) occurred once and (W, b6, d7, a8) occurred only twice!
    # So the 3rd occurrence happens FIRST on Black's turn across distinct states T1, T3, T5!
    def sel_threefold_black_distinct(board: chess.Board, state: MethodState) -> List[Candidate]:
        c = state.continuation
        if c == "START":
            return [Candidate(chess.Move(chess.F7, chess.E7), "B_R1", ("B_R1",), MethodState("T1"))]
        if c == "T1":
            return [Candidate(chess.Move(chess.E7, chess.D7), "B_R2", ("B_R2",), MethodState("T2"))]
        if c == "T2":
            return [Candidate(chess.Move(chess.D7, chess.E7), "B_R3", ("B_R3",), MethodState("T3"))]
        if c == "T3":
            return [Candidate(chess.Move(chess.E7, chess.D7), "B_R4", ("B_R4",), MethodState("T4"))]
        if c == "T4":
            return [Candidate(chess.Move(chess.D7, chess.E7), "B_R5", ("B_R5",), MethodState("T5"))]
        return [Candidate(chess.Move(chess.E7, chess.B7), "B_MATE", ("B_MATE",), MethodState("DONE"))]

    ev6 = HarnessEvaluator(sel_threefold_black_distinct)
    r6 = ev6.evaluate_start(chess.B6, chess.F7, chess.A8)
    assert (
        (not r6.ok)
        and ("threefold_repetition" in r6.failures)
        and ("cycle_non_terminating" not in r6.failures)
        and r6.fail_detail is not None
        and "Black turn 3rd occurrence" in r6.fail_detail[1]
    ), f"Control 6 failed: {r6}"
    results["control_6_threefold_black_turn_distinct_states_fails"] = {
        "ok": r6.ok,
        "failures": sorted(r6.failures),
        "detail": r6.fail_detail,
    }

    return results


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Exhaustive measurement harness for KQK half-board.")
    parser.add_argument(
        "--summary-json",
        default="measurement_summary.json",
        help="Path to write machine-readable summary JSON.",
    )
    args = parser.parse_args(argv)

    workspace = Path(__file__).resolve().parent
    input_dir = Path(r"C:\temp\kqk-half-review-2026-10-20")

    hashes = {
        "prompt_01_md": sha256_file(input_dir / "01-initial" / "prompt.md"),
        "instructions_md": sha256_file(input_dir / "01-initial" / "instructions.md"),
        "measure_02_md": sha256_file(input_dir / "02-measure.md"),
        "reading_md": sha256_file(workspace / "reading.md"),
        "kqk_half_board_py": sha256_file(workspace / "kqk_half_board.py"),
        "access_md": sha256_file(workspace / "access.md"),
        "measure_kqk_py": sha256_file(Path(__file__).resolve()),
    }

    start_wall = datetime.now(timezone.utc).astimezone()
    t0 = time.perf_counter()

    print(f"=== KQK Half-Board Exhaustive Measurement ===")
    print(f"Start timestamp: {start_wall.isoformat()}")
    print("Frozen SHA-256 hashes:")
    for k, v in hashes.items():
        print(f"  {k}: {v}")

    print("\n[1/3] Running harness controls...")
    control_results = run_harness_controls()
    for name, info in control_results.items():
        print(f"  PASS {name}: {info}")

    print("\n[2/3] Enumerating legal KQK starting positions (White to move)...")
    legal_starts, enum_stats = enumerate_legal_starts()
    for k, v in enum_stats.items():
        print(f"  {k}: {v}")

    print("\n[3/3] Evaluating all legal starting positions across all permitted candidates and Black replies...")
    evaluator = HarnessEvaluator(kqk.select_candidates, max_white_moves=50)

    total_starts = len(legal_starts)
    success_count = 0
    l_sum = 0
    max_l = -1
    max_l_start: Optional[Tuple[int, int, int]] = None
    l_histogram: Dict[int, int] = {}

    failure_counts: Dict[str, int] = {
        "missing_or_illegal_move": 0,
        "stalemate": 0,
        "queen_lost": 0,
        "threefold_repetition": 0,
        "cycle_non_terminating": 0,
        "fifty_move_limit": 0,
    }
    failure_examples: Dict[str, Dict[str, str]] = {}

    for idx, (wk, wq, bk) in enumerate(legal_starts, start=1):
        res = evaluator.evaluate_start(wk, wq, bk)
        if res.ok:
            assert res.longest_white_moves is not None
            success_count += 1
            l_val = res.longest_white_moves
            l_sum += l_val
            l_histogram[l_val] = l_histogram.get(l_val, 0) + 1
            if l_val > max_l:
                max_l = l_val
                max_l_start = (wk, wq, bk)
        else:
            for f_type in res.failures:
                failure_counts[f_type] = failure_counts.get(f_type, 0) + 1
                if f_type not in failure_examples and res.fail_detail is not None:
                    failure_examples[f_type] = {
                        "start_fen": res.fen,
                        "failure_type": res.fail_detail[0],
                        "line": res.fail_detail[1],
                    }

        if idx % 25000 == 0 or idx == total_starts:
            elapsed = time.perf_counter() - t0
            print(
                f"  Progress: {idx}/{total_starts} ({100.0 * idx / total_starts:.1f}%) "
                f"| universal_success={success_count} | failed={idx - success_count} "
                f"| current_max_L={max_l if max_l >= 0 else 'N/A'} | elapsed={elapsed:.2f}s",
                flush=True,
            )

    longest_example: Optional[Dict[str, object]] = None
    if max_l_start is not None:
        s_wk, s_wq, s_bk = max_l_start
        start_fen = make_board(s_wk, s_wq, s_bk, chess.WHITE).fen()
        pgn, steps = evaluator.extract_longest_line(s_wk, s_wq, s_bk)
        longest_example = {
            "start_fen": start_fen,
            "L_white_moves": max_l,
            "pgn": pgn,
            "steps": steps,
        }

    end_wall = datetime.now(timezone.utc).astimezone()
    total_seconds = time.perf_counter() - t0

    all_succeeded = success_count == total_starts
    mean_fraction_str = f"{l_sum}/{success_count}" if success_count > 0 else "undefined"
    mean_float = (l_sum / success_count) if success_count > 0 else None

    print("\n=== Summary ===")
    print(f"End timestamp: {end_wall.isoformat()}")
    print(f"Total elapsed seconds: {total_seconds:.2f}")
    print(f"Legal starting positions examined: {total_starts}")
    print(f"Starts that mate under every choice and reply: {success_count}")
    if all_succeeded:
        print(f"Maximum L(s) across all starts: {max_l}")
        print(
            f"Mean L(s) across all starts: {mean_float:.6f} (exact: {l_sum}/{total_starts} = {Fraction(l_sum, total_starts)})"
        )
    else:
        print("Maximum L(s) across all starts: undefined (not all starts succeeded)")
        print("Mean L(s) across all starts: undefined (not all starts succeeded)")
        if success_count > 0:
            print(
                f"Universal-success cohort ({success_count}/{total_starts}) max L(s): {max_l}, "
                f"mean L(s): {mean_float:.6f} (exact: {mean_fraction_str})"
            )
    print(f"Failure counts by type: {failure_counts}")
    if longest_example is not None:
        print(f"Longest-line example FEN (L={max_l}): {longest_example['start_fen']}")
        print(f"Longest-line PGN: {longest_example['pgn']}")
    if failure_examples:
        print(f"Failure examples: {json.dumps(failure_examples, indent=2)}")

    summary_payload = {
        "harness_version": "v1",
        "command": " ".join(sys.argv),
        "start_timestamp": start_wall.isoformat(),
        "end_timestamp": end_wall.isoformat(),
        "elapsed_seconds": round(total_seconds, 3),
        "exit_status": 0,
        "hashes_sha256": hashes,
        "controls": control_results,
        "enumeration": enum_stats,
        "results": {
            "legal_starting_positions_examined": total_starts,
            "starts_that_mate_under_every_choice_and_reply": success_count,
            "failed_starts_count": total_starts - success_count,
            "all_starts_succeeded": all_succeeded,
            "max_L_all_starts": max_l if all_succeeded else None,
            "mean_L_all_starts_float": mean_float if all_succeeded else None,
            "mean_L_all_starts_exact": f"{l_sum}/{total_starts}" if all_succeeded else None,
            "universal_success_cohort": {
                "cohort_name": "universally_successful_starts",
                "denominator": success_count,
                "sum_L": l_sum,
                "max_L": max_l if success_count > 0 else None,
                "mean_L_float": mean_float,
                "mean_L_exact": mean_fraction_str,
                "L_histogram": {str(k): l_histogram[k] for k in sorted(l_histogram)},
            },
            "failure_types_and_affected_starts": failure_counts,
            "failure_examples": failure_examples,
            "exhaustive_run_and_draw_checks_complete": True,
            "longest_line_example": longest_example,
        },
    }

    out_path = workspace / args.summary_json
    out_path.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    print(f"\nWrote machine-readable summary to: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
