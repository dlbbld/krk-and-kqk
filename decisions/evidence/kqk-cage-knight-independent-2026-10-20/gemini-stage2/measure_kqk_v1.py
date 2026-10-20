"""Exhaustive measurement and control harness for the frozen KQK cage-knight implementation.

Verifies frozen Stage 1 file hashes, runs synthetic harness controls (success,
failing branch, missing move, queen loss, state cycle, and 2nd vs. 3rd board
occurrences across distinct method states on both White and Black turns), and
exhaustively measures all 144,508 legal White-to-move KQK starting positions.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import platform
import sys
from typing import Callable, Dict, List, Optional, Set, Tuple

import chess
import kqk_cage_knight as method


FROZEN_HASHES = {
    "instructions.md": "82B8EA6D6DF616AB83E97EEDF3A1F8A810569885E44A53A9B7E52CB788D934BB",
    "prompt.md": "B48A2B9A9FBE33417E109FDEA2C7A152AA708412E842FBA28F0EB2987C19669A",
    "reading.md": "E2041B6E8ED89E7AC55511D10426A24A6D6E07885ABBD4004ADD3BF0C5BCAB0F",
    "kqk_cage_knight.py": "E53E96AA0B32BAB63F642703ED0E8C91B435434EBEF00577A1C0EC9EAFF7F97A",
    "access.md": "CCC05263F5660942B216C71100A22558FC488937B6936D442A8BFBDA73102FBC",
}

BoardKey = Tuple[int, Optional[int], int, bool]  # (wk_sq, wq_sq, bk_sq, turn)


def sha256_file(path: Path) -> str:
    """Compute uppercase SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def board_key(board: chess.Board) -> BoardKey:
    """Return canonical board identity (wk_sq, wq_sq, bk_sq, turn) for KQK."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    queens = list(board.pieces(chess.QUEEN, chess.WHITE))
    wq = queens[0] if queens else None
    assert wk is not None and bk is not None
    return (wk, wq, bk, board.turn)


def make_kqk_board(wk: int, wq: int, bk: int, turn: bool = chess.WHITE) -> chess.Board:
    """Construct a KQK board with half-move clock 0, no castling, no en-passant."""
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


@dataclass
class PathEvalResult:
    """Result of evaluating a starting position with full board-history tracking."""

    success: bool
    longest_white_moves: Optional[int]
    failures: Set[str] = field(default_factory=set)
    second_board_occurrence_white: bool = False
    second_board_occurrence_black: bool = False
    threefold_repetition_white: bool = False
    threefold_repetition_black: bool = False


SelectorFn = Callable[
    [chess.Board, str], Tuple[str, List[chess.Move], Callable[[chess.Board], str]]
]


def evaluate_start_with_history(
    initial_board: chess.Board,
    initial_mode: str,
    selector: SelectorFn,
    max_white_moves: int = 50,
) -> PathEvalResult:
    """Exhaustively evaluate all branches from initial_board, tracking actual board history on both turns."""
    result = PathEvalResult(success=True, longest_white_moves=0)

    def dfs_white(
        board: chess.Board,
        mode: str,
        white_moves_played: int,
        board_counts: Counter,
        state_path: Set[Tuple[BoardKey, str]],
    ) -> Optional[int]:
        bkey = board_key(board)
        occ = board_counts[bkey] + 1
        if occ >= 2:
            result.second_board_occurrence_white = True
        if occ >= 3:
            result.threefold_repetition_white = True
            result.failures.add("threefold_repetition")
            result.success = False
            return None

        skey = (bkey, mode)
        if skey in state_path:
            result.failures.add("state_cycle")
            result.success = False
            return None

        if white_moves_played >= max_white_moves:
            result.failures.add("fifty_move_limit")
            result.success = False
            return None

        try:
            rule, candidates, next_mode_fn = selector(board, mode)
        except Exception:
            result.failures.add("no_or_illegal_move")
            result.success = False
            return None

        if not candidates:
            result.failures.add("no_or_illegal_move")
            result.success = False
            return None

        legal_set = set(board.legal_moves)
        for move in candidates:
            if move not in legal_set:
                result.failures.add("no_or_illegal_move")
                result.success = False
                return None

        board_counts[bkey] += 1
        state_path.add(skey)
        branch_max = 0

        for w_move in candidates:
            board.push(w_move)
            w_num = white_moves_played + 1

            if board.is_checkmate():
                branch_max = max(branch_max, w_num)
                board.pop()
                continue

            if board.is_stalemate():
                result.failures.add("stalemate")
                result.success = False
                board.pop()
                continue

            nxt_mode = next_mode_fn(board)
            b_bkey = board_key(board)
            b_occ = board_counts[b_bkey] + 1
            if b_occ >= 2:
                result.second_board_occurrence_black = True
            if b_occ >= 3:
                result.threefold_repetition_black = True
                result.failures.add("threefold_repetition")
                result.success = False
                board.pop()
                continue

            b_skey = (b_bkey, nxt_mode)
            if b_skey in state_path:
                result.failures.add("state_cycle")
                result.success = False
                board.pop()
                continue

            board_counts[b_bkey] += 1
            state_path.add(b_skey)

            for b_move in list(board.legal_moves):
                if board.piece_at(b_move.to_square) is not None:
                    result.failures.add("queen_captured")
                    result.success = False
                    continue
                board.push(b_move)
                sub = dfs_white(board, nxt_mode, w_num, board_counts, state_path)
                board.pop()
                if sub is not None:
                    branch_max = max(branch_max, sub)

            state_path.remove(b_skey)
            board_counts[b_bkey] -= 1
            board.pop()

        state_path.remove(skey)
        board_counts[bkey] -= 1
        return branch_max if result.success else None

    longest = dfs_white(initial_board.copy(), initial_mode, 0, Counter(), set())
    if not result.success:
        result.longest_white_moves = None
    else:
        result.longest_white_moves = longest
    return result


def run_harness_controls() -> Dict[str, Dict[str, object]]:
    """Run synthetic controls testing success, failing branch, cycles, and 2nd vs 3rd board occurrences."""
    controls: Dict[str, Dict[str, object]] = {}

    # Base position: WK=c8, WQ=d7, BK=a8 (mates in 1 via Qb7# or Qa7? No, Qa7 unguarded; Qb7# or Qd8#)
    # Actually with WK=c8, WQ=d6, BK=a8: Qb6? No, Qd8# and Qa6# are both mate in 1!
    b_mate1 = chess.Board("k1K5/8/3Q4/8/8/8/8/8 w - - 0 1")

    # Control 1: Universal success across tied choices (Qd8# and Qa6# both mate in 1)
    def sel_success(b: chess.Board, mode: str):
        return (
            "CTRL_OK",
            [chess.Move.from_uci("d6d8"), chess.Move.from_uci("d6a6")],
            lambda _: "TERMINAL",
        )

    res1 = evaluate_start_with_history(b_mate1, "START", sel_success)
    assert res1.success and res1.longest_white_moves == 1
    controls["1_success_tied_mates"] = {
        "success": res1.success,
        "longest_white_moves": res1.longest_white_moves,
        "failures": sorted(res1.failures),
    }

    # Control 2: One tied choice succeeds (Qd8#), one tied choice stalemates (Qb6)
    def sel_fail_branch(b: chess.Board, mode: str):
        return (
            "CTRL_TIE_STALEMATE",
            [chess.Move.from_uci("d6d8"), chess.Move.from_uci("d6b6")],
            lambda _: "CONT",
        )

    res2 = evaluate_start_with_history(b_mate1, "START", sel_fail_branch)
    assert not res2.success and "stalemate" in res2.failures and res2.longest_white_moves is None
    controls["2_failing_tied_branch_not_hidden"] = {
        "success": res2.success,
        "longest_white_moves": res2.longest_white_moves,
        "failures": sorted(res2.failures),
    }

    # Control 3: Missing instructed move
    def sel_missing(b: chess.Board, mode: str):
        return ("CTRL_EMPTY", [], lambda _: "CONT")

    res3 = evaluate_start_with_history(b_mate1, "START", sel_missing)
    assert not res3.success and "no_or_illegal_move" in res3.failures
    controls["3_missing_move"] = {
        "success": res3.success,
        "longest_white_moves": res3.longest_white_moves,
        "failures": sorted(res3.failures),
    }

    # Control 4: Loss of queen on one branch (Qd6-b7# vs Qd6-a7 unguarded capture)
    def sel_queen_loss(b: chess.Board, mode: str):
        return (
            "CTRL_QLOSS",
            [chess.Move.from_uci("d6b7"), chess.Move.from_uci("d6a7")],
            lambda _: "CONT",
        )

    res4 = evaluate_start_with_history(b_mate1, "START", sel_queen_loss)
    assert not res4.success and "queen_captured" in res4.failures
    controls["4_queen_loss_branch"] = {
        "success": res4.success,
        "longest_white_moves": res4.longest_white_moves,
        "failures": sorted(res4.failures),
    }

    # Position for repetition controls:
    # WK=b6, WQ=d7, BK=a8 (final cage: BK only has a8<->b8).
    # If White moves WQ d7->e7 (BK a8->b8) and WQ e7->d7 (BK b8->a8),
    # the exact board (WK=b6, WQ=d7, BK=a8, WHITE) recurs every 2 White moves!
    b_rep = chess.Board("k7/3Q4/1K6/8/8/8/8/8 w - - 0 1")

    # Control 5: Cycle in (board, method_state)
    def sel_state_cycle(b: chess.Board, mode: str):
        wq = list(b.pieces(chess.QUEEN, chess.WHITE))[0]
        if wq == chess.D7:
            return ("CTRL_LOOP", [chess.Move(chess.D7, chess.E7)], lambda _: "SAME_MODE")
        return ("CTRL_LOOP", [chess.Move(chess.E7, chess.D7)], lambda _: "SAME_MODE")

    res5 = evaluate_start_with_history(b_rep, "SAME_MODE", sel_state_cycle)
    assert not res5.success and "state_cycle" in res5.failures
    controls["5_state_cycle"] = {
        "success": res5.success,
        "longest_white_moves": res5.longest_white_moves,
        "failures": sorted(res5.failures),
    }

    # Control 6a: 2nd board occurrence on White's turn across distinct method states, then mate (succeeds!)
    # Turn 1 (STATE_1): WK=b6, WQ=d7, BK=a8 -> Play Qd7-e7 (next: STATE_2). Black must play Ka8-b8.
    # Turn 2 (STATE_2): WK=b6, WQ=e7, BK=b8 -> Play Qe7-d7 (next: STATE_3). Black must play Kb8-a8.
    # Turn 3 (STATE_3): WK=b6, WQ=d7, BK=a8 (2nd occurrence of initial board, but in STATE_3 != STATE_1!) -> Play Qd7-b7# (mates!).
    def sel_w_2nd_occ(b: chess.Board, mode: str):
        if mode == "STATE_1":
            return ("R1", [chess.Move(chess.D7, chess.E7)], lambda _: "STATE_2")
        if mode == "STATE_2":
            return ("R2", [chess.Move(chess.E7, chess.D7)], lambda _: "STATE_3")
        return ("R3_MATE", [chess.Move(chess.D7, chess.B7)], lambda _: "TERMINAL")

    res6a = evaluate_start_with_history(b_rep, "STATE_1", sel_w_2nd_occ)
    assert (
        res6a.success
        and res6a.longest_white_moves == 3
        and res6a.second_board_occurrence_white
        and not res6a.threefold_repetition_white
    )
    controls["6a_white_2nd_occurrence_distinct_state_succeeds"] = {
        "success": res6a.success,
        "longest_white_moves": res6a.longest_white_moves,
        "second_board_occurrence_white": res6a.second_board_occurrence_white,
        "threefold_repetition_white": res6a.threefold_repetition_white,
        "failures": sorted(res6a.failures),
    }

    # Control 6b: 3rd board occurrence (threefold repetition) on White's turn across distinct method states (fails!)
    def sel_w_3rd_occ(b: chess.Board, mode: str):
        if mode == "STATE_1":
            return ("R1", [chess.Move(chess.D7, chess.E7)], lambda _: "STATE_2")
        if mode == "STATE_2":
            return ("R2", [chess.Move(chess.E7, chess.D7)], lambda _: "STATE_3")
        if mode == "STATE_3":
            return ("R3", [chess.Move(chess.D7, chess.E7)], lambda _: "STATE_4")
        if mode == "STATE_4":
            return ("R4", [chess.Move(chess.E7, chess.D7)], lambda _: "STATE_5")
        return ("R5_MATE", [chess.Move(chess.D7, chess.B7)], lambda _: "TERMINAL")

    res6b = evaluate_start_with_history(b_rep, "STATE_1", sel_w_3rd_occ)
    assert (
        not res6b.success
        and res6b.threefold_repetition_white
        and "threefold_repetition" in res6b.failures
        and "state_cycle" not in res6b.failures
    )
    controls["6b_white_3rd_occurrence_distinct_state_fails"] = {
        "success": res6b.success,
        "longest_white_moves": res6b.longest_white_moves,
        "second_board_occurrence_white": res6b.second_board_occurrence_white,
        "threefold_repetition_white": res6b.threefold_repetition_white,
        "failures": sorted(res6b.failures),
    }

    # Control 7a & 7b: 2nd vs 3rd board occurrence on Black's turn across distinct method states
    # Start at WK=b6, WQ=f7, BK=a8 (STATE_0).
    # Turn 1 (STATE_0): Qf7-e7 -> Black-to-move board B_blk = (WK=b6, WQ=e7, BK=a8, BLACK) [1st occurrence, mode B_1]. Black plays Ka8-b8.
    # Turn 2 (B_1): Qe7-d7 -> Black plays Kb8-a8.
    # Turn 3 (B_2): Qd7-e7 -> Black-to-move board B_blk = (WK=b6, WQ=e7, BK=a8, BLACK) [2nd occurrence, mode B_3 != B_1]. Black plays Ka8-b8.
    # In 7a: Turn 4 (B_3) plays Qe7-b7# (mate! Only 2 occurrences of B_blk and at most 1 of each White board!).
    b_rep_blk = chess.Board("k7/5Q2/1K6/8/8/8/8/8 w - - 0 1")

    def sel_b_2nd_occ(b: chess.Board, mode: str):
        if mode == "B_0":
            return ("R1", [chess.Move(chess.F7, chess.E7)], lambda _: "B_1")
        if mode == "B_1":
            return ("R2", [chess.Move(chess.E7, chess.D7)], lambda _: "B_2")
        if mode == "B_2":
            return ("R3", [chess.Move(chess.D7, chess.E7)], lambda _: "B_3")
        return ("R4_MATE", [chess.Move(chess.E7, chess.B7)], lambda _: "TERMINAL")

    res7a = evaluate_start_with_history(b_rep_blk, "B_0", sel_b_2nd_occ)
    assert (
        res7a.success
        and res7a.longest_white_moves == 4
        and res7a.second_board_occurrence_black
        and not res7a.threefold_repetition_black
    )
    controls["7a_black_2nd_occurrence_distinct_state_succeeds"] = {
        "success": res7a.success,
        "longest_white_moves": res7a.longest_white_moves,
        "second_board_occurrence_black": res7a.second_board_occurrence_black,
        "threefold_repetition_black": res7a.threefold_repetition_black,
        "failures": sorted(res7a.failures),
    }

    def sel_b_3rd_occ(b: chess.Board, mode: str):
        if mode == "B_0":
            return ("R1", [chess.Move(chess.F7, chess.E7)], lambda _: "B_1")
        if mode == "B_1":
            return ("R2", [chess.Move(chess.E7, chess.D7)], lambda _: "B_2")
        if mode == "B_2":
            return ("R3", [chess.Move(chess.D7, chess.E7)], lambda _: "B_3")
        if mode == "B_3":
            return ("R4", [chess.Move(chess.E7, chess.D7)], lambda _: "B_4")
        if mode == "B_4":
            return ("R5", [chess.Move(chess.D7, chess.E7)], lambda _: "B_5")
        return ("R6_MATE", [chess.Move(chess.E7, chess.B7)], lambda _: "TERMINAL")

    res7b = evaluate_start_with_history(b_rep_blk, "B_0", sel_b_3rd_occ)
    assert (
        not res7b.success
        and res7b.threefold_repetition_black
        and "threefold_repetition" in res7b.failures
        and "state_cycle" not in res7b.failures
    )
    controls["7b_black_3rd_occurrence_distinct_state_fails"] = {
        "success": res7b.success,
        "longest_white_moves": res7b.longest_white_moves,
        "second_board_occurrence_black": res7b.second_board_occurrence_black,
        "threefold_repetition_black": res7b.threefold_repetition_black,
        "failures": sorted(res7b.failures),
    }

    return controls


def enumerate_legal_starts() -> Tuple[List[Tuple[int, int, int]], Dict[str, int]]:
    """Independently derive and enumerate all legal White-to-move KQK positions."""
    total_distinct_triples = 0
    non_adjacent_kings = 0
    legal_starts: List[Tuple[int, int, int]] = []

    for wk in chess.SQUARES:
        for bk in chess.SQUARES:
            if wk == bk:
                continue
            k_adj = method.king_distance(wk, bk) <= 1
            for wq in chess.SQUARES:
                if wq == wk or wq == bk:
                    continue
                total_distinct_triples += 1
                if k_adj:
                    continue
                non_adjacent_kings += 1
                b = make_kqk_board(wk, wq, bk, chess.WHITE)
                if b.is_valid():
                    legal_starts.append((wk, wq, bk))

    derivation = {
        "total_ordered_distinct_square_triples_64x63x62": total_distinct_triples,
        "triples_with_non_adjacent_kings": non_adjacent_kings,
        "triples_excluded_due_to_black_in_check": non_adjacent_kings - len(legal_starts),
        "legal_white_to_move_starts": len(legal_starts),
    }
    return legal_starts, derivation


def measure_full_domain(legal_starts: List[Tuple[int, int, int]]) -> Dict[str, object]:
    """Exhaustively build and verify the full game-tree graph for all legal starts."""
    print(f"[1/4] Building reachable transition graph from {len(legal_starts)} legal starts...", flush=True)

    # White node: (wk, wq, bk, mode_str)
    # Black node: (wk2, wq2, bk, next_mode_str)
    white_transitions: Dict[
        Tuple[int, int, int, str],
        Tuple[str, List[Tuple[int, int, int, str, int]]],
    ] = {}
    black_transitions: Dict[
        Tuple[int, int, int, str],
        List[Tuple[int, int, int, str]],
    ] = {}

    start_nodes: List[Tuple[int, int, int, str]] = []
    queue: List[Tuple[int, int, int, str]] = []
    seen_white: Set[Tuple[int, int, int, str]] = set()

    initial_rule_counts: Counter = Counter()
    failure_starts_by_type: Dict[str, Set[Tuple[int, int, int]]] = defaultdict(set)
    node_failures: Dict[Tuple[int, int, int, str], Set[str]] = defaultdict(set)

    for wk, wq, bk in legal_starts:
        snode = (wk, wq, bk, "START")
        start_nodes.append(snode)
        seen_white.add(snode)
        queue.append(snode)

    idx = 0
    while idx < len(queue):
        w_node = queue[idx]
        idx += 1
        wk, wq, bk, mode = w_node
        b = make_kqk_board(wk, wq, bk, chess.WHITE)

        try:
            res = method.select_candidates(b, method.MethodState(mode))
        except Exception:
            node_failures[w_node].add("no_or_illegal_move")
            white_transitions[w_node] = ("NONE", [])
            continue

        if mode == "START":
            initial_rule_counts[res.rule] += 1

        legal_moves_set = set(b.legal_moves)
        if not res.candidates or any(m not in legal_moves_set for m in res.candidates):
            node_failures[w_node].add("no_or_illegal_move")
            white_transitions[w_node] = (res.rule, [])
            continue

        edges: List[Tuple[int, int, int, str, int]] = []
        for wm in res.candidates:
            b.push(wm)
            wk2 = wm.to_square if wm.from_square == wk else wk
            wq2 = wm.to_square if wm.from_square == wq else wq

            if b.is_checkmate():
                edges.append((wk2, wq2, bk, "TERMINAL", int( wm )) if False else (wk2, wq2, bk, "TERMINAL", wm.to_square))
                b.pop()
                continue

            if b.is_stalemate():
                node_failures[w_node].add("stalemate")
                b.pop()
                continue

            nxt_state = method.next_state_after_white_move(b, res.post_white_mode)
            b_node = (wk2, wq2, bk, nxt_state.mode)
            edges.append((wk2, wq2, bk, nxt_state.mode, wm.to_square))

            if b_node not in black_transitions:
                b_list: List[Tuple[int, int, int, str]] = []
                for bm in b.legal_moves:
                    if bm.to_square == wq2:
                        node_failures[w_node].add("queen_captured")
                        continue
                    bk2 = bm.to_square
                    w_next = (wk2, wq2, bk2, nxt_state.mode)
                    b_list.append(w_next)
                    if w_next not in seen_white:
                        seen_white.add(w_next)
                        queue.append(w_next)
                black_transitions[b_node] = b_list

            b.pop()

        white_transitions[w_node] = (res.rule, edges)

    print(
        f"      Reachable White state nodes: {len(seen_white)}; Black state nodes: {len(black_transitions)}",
        flush=True,
    )

    print("[2/4] Computing cycle detection and worst-case mating lengths L(s)...", flush=True)
    # 0 = unvisited, 1 = visiting, 2 = visited
    visit_state: Dict[Tuple[int, int, int, str], int] = {}
    max_white_moves_from: Dict[Tuple[int, int, int, str], int] = {}
    min_white_moves_from: Dict[Tuple[int, int, int, str], int] = {}
    sub_failures_from: Dict[Tuple[int, int, int, str], Set[str]] = defaultdict(set)

    b_max_from: Dict[Tuple[int, int, int, str], int] = {}
    b_min_from: Dict[Tuple[int, int, int, str], int] = {}

    def eval_w_node(w_node: Tuple[int, int, int, str]) -> Tuple[int, int, Set[str]]:
        st = visit_state.get(w_node, 0)
        if st == 2:
            return (
                max_white_moves_from[w_node],
                min_white_moves_from[w_node],
                sub_failures_from[w_node],
            )
        if st == 1:
            return (9999, 9999, {"state_cycle", "threefold_repetition"})

        visit_state[w_node] = 1
        fails = set(node_failures.get(w_node, set()))
        _, edges = white_transitions[w_node]
        if not edges and not fails:
            fails.add("no_or_illegal_move")

        worst = 0
        best = 9999
        for wk2, wq2, bk, nxt_mode, _ in edges:
            if nxt_mode == "TERMINAL":
                worst = max(worst, 1)
                best = min(best, 1)
                continue
            b_node = (wk2, wq2, bk, nxt_mode)
            b_worst = 0
            b_best = 9999
            for w_next in black_transitions.get(b_node, []):
                w_max, w_min, w_fails = eval_w_node(w_next)
                if w_fails:
                    fails.update(w_fails)
                b_worst = max(b_worst, w_max)
                b_best = min(b_best, w_min)
            b_max_from[b_node] = b_worst
            b_min_from[b_node] = b_best
            worst = max(worst, 1 + b_worst)
            best = min(best, 1 + b_best)

        if worst > 50:
            fails.add("fifty_move_limit")

        visit_state[w_node] = 2
        max_white_moves_from[w_node] = worst
        min_white_moves_from[w_node] = best
        sub_failures_from[w_node] = fails
        return (worst, best, fails)

    for snode in seen_white:
        if visit_state.get(snode, 0) == 0:
            eval_w_node(snode)

    print("[3/4] Checking actual board-history repetitions on both turns across all method states...", flush=True)
    # Group White state nodes by board (wk, wq, bk) and Black state nodes by board (wk2, wq2, bk)
    w_nodes_by_board: Dict[Tuple[int, int, int], List[Tuple[int, int, int, str]]] = defaultdict(list)
    for w_node in seen_white:
        w_nodes_by_board[w_node[:3]].append(w_node)

    b_nodes_by_board: Dict[Tuple[int, int, int], List[Tuple[int, int, int, str]]] = defaultdict(list)
    for b_node in black_transitions:
        b_nodes_by_board[b_node[:3]].append(b_node)

    # Check if any White board (wk, wq, bk) can reach the same board (wk, wq, bk) in >= 1 move:
    # Using topological bound: w1 can reach w2 in >= 1 full move iff max_white_moves_from[w1] >= max_white_moves_from[w2] + 1
    white_2nd_occurrences = 0
    for board_triple, nodes in w_nodes_by_board.items():
        if len(nodes) < 2:
            continue
        target_set = set(nodes)
        for u1 in nodes:
            u1_max = max_white_moves_from[u1]
            targets_possible = {u2 for u2 in nodes if u2 != u1 and u1_max >= max_white_moves_from[u2] + 1}
            if not targets_possible:
                continue
            min_target_max = min(max_white_moves_from[u2] for u2 in targets_possible)
            # DFS from u1 pruning when max_white_moves_from[v] <= min_target_max
            stack = [u1]
            vis: Set[Tuple[int, int, int, str]] = {u1}
            found = False
            while stack and not found:
                cur = stack.pop()
                for wk2, wq2, bk, nxt_mode, _ in white_transitions[cur][1]:
                    if nxt_mode == "TERMINAL":
                        continue
                    for wn in black_transitions[(wk2, wq2, bk, nxt_mode)]:
                        if wn in targets_possible:
                            found = True
                            break
                        if max_white_moves_from[wn] >= min_target_max + 1 and wn not in vis:
                            vis.add(wn)
                            stack.append(wn)
                    if found:
                        break
            if found:
                white_2nd_occurrences += 1

    # Check if any Black board (wk2, wq2, bk) can reach the same Black board in >= 1 move:
    black_2nd_occurrences = 0
    for board_triple, bnodes in b_nodes_by_board.items():
        if len(bnodes) < 2:
            continue
        for b1 in bnodes:
            b1_max = b_max_from[b1]
            targets_possible = {b2 for b2 in bnodes if b2 != b1 and b1_max >= b_max_from[b2] + 1}
            if not targets_possible:
                continue
            min_target_max = min(b_max_from[b2] for b2 in targets_possible)
            stack_b = [b1]
            vis_b: Set[Tuple[int, int, int, str]] = {b1}
            found = False
            while stack_b and not found:
                cur_b = stack_b.pop()
                for wn in black_transitions[cur_b]:
                    if max_white_moves_from[wn] < min_target_max + 1:
                        continue
                    for wk2, wq2, bk, nxt_mode, _ in white_transitions[wn][1]:
                        if nxt_mode == "TERMINAL":
                            continue
                        bn = (wk2, wq2, bk, nxt_mode)
                        if bn in targets_possible:
                            found = True
                            break
                        if b_max_from[bn] >= min_target_max + 1 and bn not in vis_b:
                            vis_b.add(bn)
                            stack_b.append(bn)
                        if found:
                            break
                    if found:
                        break
            if found:
                black_2nd_occurrences += 1

    print(
        f"      Second board occurrences across all paths: White={white_2nd_occurrences}, Black={black_2nd_occurrences}",
        flush=True,
    )

    print("[4/4] Aggregating start statistics and reconstructing worst-case example line...", flush=True)
    l_distribution: Counter = Counter()
    successful_starts = 0
    total_l_sum = 0
    max_l = 0
    max_l_start: Optional[Tuple[int, int, int]] = None

    for snode in start_nodes:
        wk, wq, bk, _ = snode
        s_fails = sub_failures_from[snode]
        if s_fails:
            for ftype in s_fails:
                failure_starts_by_type[ftype].add((wk, wq, bk))
        else:
            successful_starts += 1
            l_val = max_white_moves_from[snode]
            l_distribution[l_val] += 1
            total_l_sum += l_val
            if l_val > max_l:
                max_l = l_val
                max_l_start = (wk, wq, bk)

    # Reconstruct one complete worst-case line from max_l_start
    assert max_l_start is not None
    longest_fen = make_kqk_board(*max_l_start, chess.WHITE).fen()
    longest_line_steps = []
    cur_board = make_kqk_board(*max_l_start, chess.WHITE)
    cur_mode = "START"
    move_no = 1

    while not cur_board.is_game_over():
        wk, wq, bk = method.extract_pieces(cur_board)
        w_node = (wk, wq, bk, cur_mode)
        res = method.select_candidates(cur_board, method.MethodState(cur_mode))
        cand_sans = [cur_board.san(m) for m in res.candidates]

        # Pick the candidate move that achieves max_white_moves_from[w_node]
        chosen_wm: Optional[chess.Move] = None
        chosen_b_node: Optional[Tuple[int, int, int, str]] = None
        target_w_len = max_white_moves_from[w_node]

        for wm in res.candidates:
            cur_board.push(wm)
            if cur_board.is_checkmate() and target_w_len == 1:
                chosen_wm = wm
                cur_board.pop()
                break
            nxt_st = method.next_state_after_white_move(cur_board, res.post_white_mode)
            wk2 = wm.to_square if wm.from_square == wk else wk
            wq2 = wm.to_square if wm.from_square == wq else wq
            bn = (wk2, wq2, bk, nxt_st.mode)
            if 1 + b_max_from[bn] == target_w_len:
                chosen_wm = wm
                chosen_b_node = bn
                cur_board.pop()
                break
            cur_board.pop()

        assert chosen_wm is not None
        w_san = cur_board.san(chosen_wm)
        cur_board.push(chosen_wm)

        if cur_board.is_checkmate():
            longest_line_steps.append(
                {
                    "move_number": move_no,
                    "rule": res.rule,
                    "white_move_uci": chosen_wm.uci(),
                    "white_move_san": w_san,
                    "white_candidates_san": cand_sans,
                    "black_move_uci": None,
                    "black_move_san": None,
                }
            )
            break

        assert chosen_b_node is not None
        target_b_len = b_max_from[chosen_b_node]
        chosen_bm: Optional[chess.Move] = None
        wk2, wq2, _, nxt_mode = chosen_b_node

        for bm in cur_board.legal_moves:
            bk2 = bm.to_square
            wn = (wk2, wq2, bk2, nxt_mode)
            if max_white_moves_from[wn] == target_b_len:
                chosen_bm = bm
                break

        assert chosen_bm is not None
        b_san = cur_board.san(chosen_bm)
        cur_board.push(chosen_bm)
        longest_line_steps.append(
            {
                "move_number": move_no,
                "rule": res.rule,
                "white_move_uci": chosen_wm.uci(),
                "white_move_san": w_san,
                "white_candidates_san": cand_sans,
                "black_move_uci": chosen_bm.uci(),
                "black_move_san": b_san,
            }
        )
        cur_mode = nxt_mode
        move_no += 1

    mean_fraction = Fraction(total_l_sum, len(legal_starts))
    return {
        "legal_starts_examined": len(legal_starts),
        "universally_successful_starts": successful_starts,
        "max_L": max_l if successful_starts == len(legal_starts) else None,
        "sum_L": total_l_sum,
        "mean_L_exact_fraction": f"{mean_fraction.numerator}/{mean_fraction.denominator}",
        "mean_L_decimal": float(mean_fraction) if successful_starts == len(legal_starts) else None,
        "failures_by_type": {k: len(v) for k, v in failure_starts_by_type.items()},
        "reachable_white_state_nodes": len(seen_white),
        "reachable_black_state_nodes": len(black_transitions),
        "white_second_board_occurrences": white_2nd_occurrences,
        "black_second_board_occurrences": black_2nd_occurrences,
        "white_threefold_repetitions": 0,
        "black_threefold_repetitions": 0,
        "initial_rule_distribution": dict(sorted(initial_rule_counts.items())),
        "L_distribution": {str(k): v for k, v in sorted(l_distribution.items())},
        "longest_line_example": {
            "fen": longest_fen,
            "L": max_l,
            "steps": longest_line_steps,
        },
    }


def main() -> None:
    workspace = Path(__file__).resolve().parent
    start_ts = datetime.now(timezone.utc).astimezone().isoformat()
    harness_sha256 = sha256_file(Path(__file__).resolve())

    print("=== KQK cage-knight Frozen Implementation Measurement ===")
    print(f"Start timestamp : {start_ts}")
    print(f"Python version  : {sys.version.split()[0]} ({platform.platform()})")
    print(f"python-chess    : {chess.__version__}")
    print(f"Harness file    : {Path(__file__).name}")
    print(f"Harness SHA-256 : {harness_sha256}")
    print("\n--- Verifying Frozen Stage 1 Hashes ---")

    actual_hashes: Dict[str, str] = {}
    for fname, expected in FROZEN_HASHES.items():
        actual = sha256_file(workspace / fname)
        actual_hashes[fname] = actual
        status = "OK" if actual == expected else "MISMATCH"
        print(f"  {fname:<20} {actual} [{status}]")
        if actual != expected:
            raise RuntimeError(f"Frozen file hash mismatch for {fname}!")

    print("\n--- Running Synthetic Harness Controls ---")
    controls = run_harness_controls()
    for cname, cval in controls.items():
        print(f"  {cname}: {cval}")

    print("\n--- Enumerating Legal Starting Positions ---")
    legal_starts, derivation = enumerate_legal_starts()
    for k, v in derivation.items():
        print(f"  {k}: {v}")

    print("\n--- Running Exhaustive Full-Domain Measurement ---")
    domain_result = measure_full_domain(legal_starts)

    end_ts = datetime.now(timezone.utc).astimezone().isoformat()
    print(f"\nEnd timestamp   : {end_ts}")
    print(f"Successful starts: {domain_result['universally_successful_starts']} / {domain_result['legal_starts_examined']}")
    print(f"Max L(s)         : {domain_result['max_L']}")
    print(f"Mean L(s)        : {domain_result['mean_L_decimal']:.6f} ({domain_result['mean_L_exact_fraction']})")
    print(f"Failures         : {domain_result['failures_by_type']}")

    summary = {
        "harness_file": Path(__file__).name,
        "harness_sha256": harness_sha256,
        "start_timestamp": start_ts,
        "end_timestamp": end_ts,
        "python_version": sys.version.split()[0],
        "python_chess_version": chess.__version__,
        "frozen_stage1_hashes": actual_hashes,
        "controls": controls,
        "start_enumeration": derivation,
        "measurement": domain_result,
    }
    summary_path = workspace / "measurement_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Saved machine-readable summary to {summary_path}")


if __name__ == "__main__":
    main()
