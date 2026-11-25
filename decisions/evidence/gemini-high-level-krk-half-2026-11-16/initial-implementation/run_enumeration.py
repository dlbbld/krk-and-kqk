#!/usr/bin/env python3
"""
Verification and exhaustive enumeration program for the KRK half-board method
(/work/prompt.md Tasks 1 and 2).

Modes:
- `--smoke-limit N`: run a bounded smoke check on N sample starting positions
  without running full enumeration or writing final output files.
- `--full`: run full exhaustive enumeration over all legal KRK starting
  positions with White to move and half-move clock 0, and write:
  - /work/measurement.md
  - /work/per-start.tsv
  - /work/reached.tsv
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from collections import defaultdict, deque
from typing import Dict, List, Optional, Set, Tuple

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
if WORK_DIR not in sys.path:
    sys.path.insert(0, WORK_DIR)

import chess

from krk_method import (
    InstructionGap,
    MethodState,
    SelectedMove,
    TurnResult,
    get_krk_squares,
    get_permitted_moves,
)


def encode_pos(wk: int, wr: int, bk: int) -> int:
    """Encode (wk, wr, bk) into an integer 0..262143."""
    return (wk << 12) | (wr << 6) | bk


def decode_pos(pos_id: int) -> Tuple[int, int, int]:
    """Decode pos_id into (wk, wr, bk)."""
    return (pos_id >> 12) & 63, (pos_id >> 6) & 63, pos_id & 63


def make_board(wk: int, wr: int, bk: int, turn: bool = chess.WHITE) -> chess.Board:
    """Construct a KRK board with halfmove clock 0 and fullmove number 1."""
    b = chess.Board(None)
    b.turn = turn
    b.halfmove_clock = 0
    b.fullmove_number = 1
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    return b


def enumerate_legal_starts() -> List[Tuple[int, str]]:
    """
    Enumerate every legal KRK position with White to move and half-move clock 0.
    Returns a list of (pos_id, fen) sorted by FEN.
    """
    starts: List[Tuple[int, str]] = []
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                b = make_board(wk, wr, bk, chess.WHITE)
                if b.is_valid():
                    starts.append((encode_pos(wk, wr, bk), b.fen()))
    starts.sort(key=lambda item: item[1])
    return starts


def run_smoke_check(limit: int) -> int:
    """
    Run a bounded smoke check on a small deterministic slice of starting
    positions (prior to the operational checkpoint).
    """
    print(f"Running bounded smoke check (limit={limit} starts)...")
    checked = 0
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                b = make_board(wk, wr, bk, chess.WHITE)
                if not b.is_valid():
                    continue
                res = get_permitted_moves(b, MethodState("START", None))
                if res.gaps:
                    print(f"  [SMOKE GAP] {b.fen()}: {res.gaps}")
                    return 1
                if not res.moves:
                    print(f"  [SMOKE NO MOVES] {b.fen()}")
                    return 1
                for sm in res.moves:
                    if sm.move not in b.legal_moves:
                        print(f"  [SMOKE ILLEGAL MOVE] {b.fen()}: {sm.move}")
                        return 1
                checked += 1
                if checked >= limit:
                    print(
                        f"Bounded smoke check passed on {checked} starts (0 gaps, 0 illegal moves)."
                    )
                    return 0
    return 0


def run_full_enumeration() -> int:
    """
    Perform the complete exhaustive enumeration required by Task 2 of
    /work/prompt.md and write measurement.md, per-start.tsv, and reached.tsv.
    """
    t0 = time.time()
    print("Enumerating all legal KRK starting positions...")
    starts = enumerate_legal_starts()
    num_starts = len(starts)
    print(f"Found {num_starts} legal starting positions ({time.time() - t0:.2f}s).")

    pos_to_fen: Dict[int, str] = {pos_id: fen for pos_id, fen in starts}

    # White state key: (pos_id, MethodState)
    # Black state key: (pos_id, MethodState) where pos_id is the board after White's move
    white_states: Dict[Tuple[int, MethodState], TurnResult] = {}
    # Transitions from White state -> list of (SelectedMove, is_mate, is_stalemate, black_state_or_None)
    white_edges: Dict[
        Tuple[int, MethodState],
        List[Tuple[SelectedMove, bool, bool, Optional[Tuple[int, MethodState]]]],
    ] = {}
    # Transitions from Black state -> list of (black_move_uci, is_rook_captured, is_stalemate, white_state_or_None)
    black_edges: Dict[
        Tuple[int, MethodState],
        List[Tuple[str, bool, bool, Optional[Tuple[int, MethodState]]]],
    ] = {}

    # BFS queue over reachable White states
    start_state = MethodState("START", None)
    queue: deque[Tuple[int, MethodState]] = deque()
    for pos_id, _ in starts:
        st_key = (pos_id, start_state)
        white_states[st_key] = None  # type: ignore
        queue.append(st_key)

    # Track board -> set of (move_uci, rule) for reached.tsv
    reached_board_moves: Dict[int, Set[Tuple[str, str]]] = defaultdict(set)

    # Track indicators
    one_move_violations: List[Tuple[int, MethodState, str, int, List[str]]] = []
    continuation_mates: List[Tuple[int, MethodState, SelectedMove]] = []
    gap_occurrences: List[Tuple[int, MethodState, InstructionGap]] = []

    # Cache legal Black replies per pos_id (with Black to move)
    # Value: (is_checkmate, is_stalemate, List[(move_uci, is_capture, next_pos_id)])
    black_board_cache: Dict[
        int, Tuple[bool, bool, List[Tuple[str, bool, int]]]
    ] = {}

    def get_black_replies(pos_id: int) -> Tuple[bool, bool, List[Tuple[str, bool, int]]]:
        cached = black_board_cache.get(pos_id)
        if cached is not None:
            return cached
        wk, wr, bk = decode_pos(pos_id)
        b = make_board(wk, wr, bk, chess.BLACK)
        legal = list(b.legal_moves)
        if not legal:
            is_cm = b.is_checkmate()
            is_sm = not is_cm
            res_tuple = (is_cm, is_sm, [])
            black_board_cache[pos_id] = res_tuple
            return res_tuple
        replies: List[Tuple[str, bool, int]] = []
        for mv in legal:
            to_sq = mv.to_square
            if to_sq == wr:
                replies.append((mv.uci(), True, -1))
            else:
                replies.append((mv.uci(), False, encode_pos(wk, wr, to_sq)))
        res_tuple = (False, False, replies)
        black_board_cache[pos_id] = res_tuple
        return res_tuple

    print("Exploring reachable state space...")
    while queue:
        w_key = queue.popleft()
        pos_id, mstate = w_key
        wk, wr, bk = decode_pos(pos_id)
        board = make_board(wk, wr, bk, chess.WHITE)
        res = get_permitted_moves(board, mstate)
        white_states[w_key] = res

        if res.gaps:
            for g in res.gaps:
                gap_occurrences.append((pos_id, mstate, g))
        if res.one_move_violations:
            for crule, cnt, mvs in res.one_move_violations:
                one_move_violations.append(
                    (pos_id, mstate, crule, cnt, [m.uci() for m in mvs])
                )

        edges_for_w: List[
            Tuple[SelectedMove, bool, bool, Optional[Tuple[int, MethodState]]]
        ] = []
        for sm in res.moves:
            mv = sm.move
            mv_uci = mv.uci()
            reached_board_moves[pos_id].add((mv_uci, sm.rule))

            # Apply White move
            if mv.from_square == wk:
                next_pos_id = encode_pos(mv.to_square, wr, bk)
            else:
                next_pos_id = encode_pos(wk, mv.to_square, bk)

            is_cm, is_sm, replies = get_black_replies(next_pos_id)
            if (is_cm or is_sm) and sm.text_requires_reply_and_continuation:
                continuation_mates.append((pos_id, mstate, sm))

            if is_cm:
                edges_for_w.append((sm, True, False, None))
            elif is_sm:
                edges_for_w.append((sm, False, True, None))
            else:
                b_key = (next_pos_id, sm.next_state)
                edges_for_w.append((sm, False, False, b_key))
                if b_key not in black_edges:
                    b_edges: List[
                        Tuple[str, bool, bool, Optional[Tuple[int, MethodState]]]
                    ] = []
                    for r_uci, is_cap, after_b_pos in replies:
                        if is_cap:
                            b_edges.append((r_uci, True, False, None))
                        else:
                            next_w_key = (after_b_pos, sm.next_state)
                            b_edges.append((r_uci, False, False, next_w_key))
                            if next_w_key not in white_states:
                                white_states[next_w_key] = None  # type: ignore
                                queue.append(next_w_key)
                    black_edges[b_key] = b_edges

        white_edges[w_key] = edges_for_w

    print(
        f"Reached {len(white_states)} White states and {len(black_edges)} Black states ({time.time() - t0:.2f}s)."
    )

    # Evaluate longest mating line L(w_key) and failure propagation via topological sort / DP
    # Node types: ('W', w_key) and ('B', b_key)
    # Build reverse graph and out-degrees
    out_deg_w: Dict[Tuple[int, MethodState], int] = {}
    out_deg_b: Dict[Tuple[int, MethodState], int] = {}
    rev_from_b_to_w: Dict[
        Tuple[int, MethodState], List[Tuple[int, MethodState]]
    ] = defaultdict(list)
    rev_from_w_to_b: Dict[
        Tuple[int, MethodState], List[Tuple[int, MethodState]]
    ] = defaultdict(list)

    # Track immediate failure causes per state
    w_fail_reasons: Dict[Tuple[int, MethodState], Set[str]] = defaultdict(set)
    b_fail_reasons: Dict[Tuple[int, MethodState], Set[str]] = defaultdict(set)

    ready_w: deque[Tuple[int, MethodState]] = deque()
    ready_b: deque[Tuple[int, MethodState]] = deque()

    for w_key, edges in white_edges.items():
        res = white_states[w_key]
        if res.gaps or not edges:
            w_fail_reasons[w_key].add("instruction_gap")
        deg = 0
        for sm, is_cm, is_sm, b_key in edges:
            if is_sm:
                w_fail_reasons[w_key].add("stalemate")
            elif b_key is not None:
                deg += 1
                rev_from_b_to_w[b_key].append(w_key)
        out_deg_w[w_key] = deg
        if deg == 0:
            ready_w.append(w_key)

    for b_key, edges in black_edges.items():
        if not edges:
            b_fail_reasons[b_key].add("stalemate")
        deg = 0
        for r_uci, is_cap, is_sm, next_w_key in edges:
            if is_cap:
                b_fail_reasons[b_key].add("loss_of_rook")
            elif is_sm:
                b_fail_reasons[b_key].add("stalemate")
            elif next_w_key is not None:
                deg += 1
                rev_from_w_to_b[next_w_key].append(b_key)
        out_deg_b[b_key] = deg
        if deg == 0:
            ready_b.append(b_key)

    w_longest: Dict[Tuple[int, MethodState], Optional[int]] = {}
    b_longest: Dict[Tuple[int, MethodState], Optional[int]] = {}
    # Store best child for reconstructing longest mating line witness
    w_best_child: Dict[
        Tuple[int, MethodState],
        Tuple[SelectedMove, Optional[Tuple[int, MethodState]]],
    ] = {}
    b_best_child: Dict[
        Tuple[int, MethodState], Tuple[str, Tuple[int, MethodState]]
    ] = {}

    topo_order_w: List[Tuple[int, MethodState]] = []
    topo_order_b: List[Tuple[int, MethodState]] = []

    while ready_w or ready_b:
        while ready_w:
            w_key = ready_w.popleft()
            topo_order_w.append(w_key)
            if w_fail_reasons[w_key]:
                w_longest[w_key] = None
            else:
                max_l = -1
                best_edge = None
                failed = False
                for sm, is_cm, is_sm, b_key in white_edges[w_key]:
                    if is_cm:
                        cand_l = 1
                        if cand_l > max_l:
                            max_l = cand_l
                            best_edge = (sm, None)
                    elif b_key is not None:
                        bl = b_longest.get(b_key)
                        if bl is None:
                            failed = True
                            w_fail_reasons[w_key].update(b_fail_reasons[b_key])
                        else:
                            cand_l = 1 + bl
                            if cand_l > max_l:
                                max_l = cand_l
                                best_edge = (sm, b_key)
                    else:
                        failed = True
                if failed or max_l < 0:
                    w_longest[w_key] = None
                else:
                    w_longest[w_key] = max_l
                    if best_edge is not None:
                        w_best_child[w_key] = best_edge

            for parent_b in rev_from_w_to_b[w_key]:
                out_deg_b[parent_b] -= 1
                if out_deg_b[parent_b] == 0:
                    ready_b.append(parent_b)

        while ready_b:
            b_key = ready_b.popleft()
            topo_order_b.append(b_key)
            if b_fail_reasons[b_key]:
                b_longest[b_key] = None
            else:
                max_l = -1
                best_edge_b = None
                failed = False
                for r_uci, is_cap, is_sm, next_w_key in black_edges[b_key]:
                    if next_w_key is not None:
                        wl = w_longest.get(next_w_key)
                        if wl is None:
                            failed = True
                            b_fail_reasons[b_key].update(w_fail_reasons[next_w_key])
                        else:
                            if wl > max_l:
                                max_l = wl
                                best_edge_b = (r_uci, next_w_key)
                    else:
                        failed = True
                if failed or max_l < 0:
                    b_longest[b_key] = None
                else:
                    b_longest[b_key] = max_l
                    if best_edge_b is not None:
                        b_best_child[b_key] = best_edge_b

            for parent_w in rev_from_b_to_w[b_key]:
                out_deg_w[parent_w] -= 1
                if out_deg_w[parent_w] == 0:
                    ready_w.append(parent_w)

    # Check if any states were left with out_deg > 0 (cycle / non-terminating play!)
    cycle_w = [k for k, d in out_deg_w.items() if d > 0]
    cycle_b = [k for k, d in out_deg_b.items() if d > 0]
    has_cycle = bool(cycle_w or cycle_b)
    print(f"Topological evaluation complete. Cycles: {len(cycle_w)} W, {len(cycle_b)} B.")

    # Check threefold repetition on actual board history on both sides' turns!
    has_threefold, threefold_witness, has_twofold = _check_board_repetitions(
        has_cycle, white_states, white_edges, black_edges
    )
    print(
        f"Repetition check complete: threefold={has_threefold}, twofold={has_twofold} ({time.time() - t0:.2f}s)."
    )

    # Compute summary statistics over all starting positions
    successful_starts = 0
    total_l = 0
    max_l = 0
    max_l_start: Optional[Tuple[int, MethodState]] = None
    failure_start_counts: Dict[str, int] = defaultdict(int)

    for pos_id, fen in starts:
        st_key = (pos_id, start_state)
        l_val = w_longest.get(st_key)
        if l_val is not None and not (st_key in cycle_w):
            successful_starts += 1
            total_l += l_val
            if l_val > max_l:
                max_l = l_val
                max_l_start = st_key
        else:
            reasons = set(w_fail_reasons.get(st_key, set()))
            if not reasons:
                reasons.add("non_terminating_cycle")
            for r in reasons:
                failure_start_counts[r] += 1

    mean_l = total_l / successful_starts if successful_starts > 0 else 0.0
    print(
        f"Starts: {num_starts}, Successful: {successful_starts}, Max L(s): {max_l}, Mean L(s): {mean_l:.9f}"
    )

    # Reconstruct one longest line witness
    longest_line_tokens: List[str] = []
    longest_start_fen = ""
    if max_l_start is not None:
        longest_start_fen = pos_to_fen[max_l_start[0]]
        curr_w: Optional[Tuple[int, MethodState]] = max_l_start
        move_num = 1
        while curr_w is not None and curr_w in w_best_child:
            sm, next_b = w_best_child[curr_w]
            longest_line_tokens.append(f"{move_num}. {sm.move.uci()}:{sm.rule}")
            if next_b is None:
                break
            b_uci, next_w = b_best_child[next_b]
            longest_line_tokens.append(f"{b_uci}")
            curr_w = next_w
            move_num += 1

    # Write per-start.tsv
    per_start_path = os.path.join(WORK_DIR, "per-start.tsv")
    print(f"Writing {per_start_path}...")
    with open(per_start_path, "w", encoding="utf-8") as f:
        for pos_id, fen in starts:
            st_key = (pos_id, start_state)
            l_val = w_longest.get(st_key)
            l_str = str(l_val) if l_val is not None else "-"
            res = white_states[st_key]
            moves_uci = sorted({sm.move.uci() for sm in res.moves})
            f.write(f"{fen}\t{l_str}\t{' '.join(moves_uci)}\n")

    # Write reached.tsv
    reached_path = os.path.join(WORK_DIR, "reached.tsv")
    print(f"Writing {reached_path}...")
    with open(reached_path, "w", encoding="utf-8") as f:
        for pos_id, fen in starts:
            pairs = reached_board_moves.get(pos_id, set())
            if pairs:
                tokens = sorted(f"{m_uci}:{rule}" for m_uci, rule in pairs)
                f.write(f"{fen}\t{' '.join(tokens)}\n")

    # Write measurement.md
    _write_measurement_md(
        num_starts=num_starts,
        successful_starts=successful_starts,
        max_l=max_l,
        mean_l=mean_l,
        num_white_states=len(white_states),
        num_black_states=len(black_edges),
        failure_start_counts=failure_start_counts,
        gap_occurrences=gap_occurrences,
        one_move_violations=one_move_violations,
        continuation_mates=continuation_mates,
        has_threefold=has_threefold,
        threefold_witness=threefold_witness,
        has_twofold=has_twofold,
        longest_start_fen=longest_start_fen,
        longest_line_tokens=longest_line_tokens,
        pos_to_fen=pos_to_fen,
    )
    print(f"Done in {time.time() - t0:.2f}s.")
    return 0


def _check_board_repetitions(
    has_cycle: bool,
    white_states: Dict[Tuple[int, MethodState], TurnResult],
    white_edges: Dict[
        Tuple[int, MethodState],
        List[Tuple[SelectedMove, bool, bool, Optional[Tuple[int, MethodState]]]],
    ],
    black_edges: Dict[
        Tuple[int, MethodState],
        List[Tuple[str, bool, bool, Optional[Tuple[int, MethodState]]]],
    ],
) -> Tuple[bool, Optional[str], bool]:
    """
    Check on the actual board history and on both sides' turns whether any
    permitted game can repeat a board a third time (and also whether any board
    can repeat a second time).
    """
    if has_cycle:
        return True, "Cycle in state transition graph", True

    # Group White states by pos_id, and Black states by pos_id
    w_by_pos: Dict[int, List[MethodState]] = defaultdict(list)
    for pos_id, mst in white_states:
        w_by_pos[pos_id].append(mst)

    b_by_pos: Dict[int, List[MethodState]] = defaultdict(list)
    for pos_id, mst in black_edges:
        b_by_pos[pos_id].append(mst)

    # Candidate White boards that appear in >= 2 distinct MethodStates
    multi_w = {p: msts for p, msts in w_by_pos.items() if len(msts) >= 2}
    multi_b = {p: msts for p, msts in b_by_pos.items() if len(msts) >= 2}
    print(
        f"Boards with >=2 states: {len(multi_w)} White-to-move, {len(multi_b)} Black-to-move."
    )
    multi_w_3 = {p: msts for p, msts in w_by_pos.items() if len(msts) >= 3}
    multi_b_3 = {p: msts for p, msts in b_by_pos.items() if len(msts) >= 3}
    print(
        f"Boards with >=3 states: {len(multi_w_3)} White-to-move, {len(multi_b_3)} Black-to-move."
    )

    def can_reach_w(
        start_w: Tuple[int, MethodState], target_w: Tuple[int, MethodState]
    ) -> bool:
        visited_w: Set[Tuple[int, MethodState]] = set()
        visited_b: Set[Tuple[int, MethodState]] = set()
        q: deque[Tuple[str, Tuple[int, MethodState]]] = deque([("W", start_w)])
        while q:
            kind, curr = q.popleft()
            if kind == "W":
                for _, _, _, b_key in white_edges.get(curr, []):
                    if b_key is not None and b_key not in visited_b:
                        visited_b.add(b_key)
                        q.append(("B", b_key))
            else:
                for _, _, _, next_w in black_edges.get(curr, []):
                    if next_w is not None:
                        if next_w == target_w:
                            return True
                        if next_w not in visited_w:
                            visited_w.add(next_w)
                            q.append(("W", next_w))
        return False

    def can_reach_b(
        start_b: Tuple[int, MethodState], target_b: Tuple[int, MethodState]
    ) -> bool:
        visited_w: Set[Tuple[int, MethodState]] = set()
        visited_b: Set[Tuple[int, MethodState]] = set()
        q: deque[Tuple[str, Tuple[int, MethodState]]] = deque([("B", start_b)])
        while q:
            kind, curr = q.popleft()
            if kind == "B":
                for _, _, _, next_w in black_edges.get(curr, []):
                    if next_w is not None and next_w not in visited_w:
                        visited_w.add(next_w)
                        q.append(("W", next_w))
            else:
                for _, _, _, b_key in white_edges.get(curr, []):
                    if b_key is not None:
                        if b_key == target_b:
                            return True
                        if b_key not in visited_b:
                            visited_b.add(b_key)
                            q.append(("B", b_key))
        return False

    def state_can_precede_w(pos_id: int, s1: MethodState, s2: MethodState) -> bool:
        """O(1) necessary condition for White state (pos_id, s1) to reach (pos_id, s2)."""
        if s1 == s2 or s2.pointer == "START":
            return False
        if s1.direction is not None and s2.direction is not None and s1.direction != s2.direction:
            return False
        p1, p2 = s1.pointer, s2.pointer
        if p1 == "START":
            edges = white_edges.get((pos_id, s1), [])
            phases = {sm.phase for sm, _, _, _ in edges}
            if 0 in phases:
                return p2 in ("0.1_STEP_2", "0.1_STEP_3", "0.2_STEP_2", "0.2_STEP_3")
            if 2 in phases:
                return p2 in (
                    "2.R1",
                    "2.R5_POST_CHECK",
                    "2.R5_STEP_2",
                    "2.F1",
                    "2.F5_POST_CHECK",
                    "2.F5_STEP_2",
                )
            return True
        if p1 == "1.1":
            return p2 in (
                "PHASE_2_ENTER",
                "2.R1",
                "2.R5_POST_CHECK",
                "2.R5_STEP_2",
                "2.F1",
                "2.F5_POST_CHECK",
                "2.F5_STEP_2",
            )
        if p1 == "PHASE_2_ENTER":
            return p2 in (
                "2.R1",
                "2.R5_POST_CHECK",
                "2.R5_STEP_2",
                "2.F1",
                "2.F5_POST_CHECK",
                "2.F5_STEP_2",
            )
        if p1 in ("2.R1", "2.F1"):
            return p2 in (
                "2.R5_POST_CHECK",
                "2.R5_STEP_2",
                "2.F5_POST_CHECK",
                "2.F5_STEP_2",
            )
        if p1 in ("2.R5_POST_CHECK", "2.F5_POST_CHECK"):
            return p2 in ("2.R1", "2.R5_STEP_2", "2.F1", "2.F5_STEP_2")
        return False

    def state_can_precede_b(s1: MethodState, s2: MethodState) -> bool:
        """O(1) necessary condition for Black state (pos_id, s1) to reach (pos_id, s2)."""
        if s1 == s2 or s2.pointer == "START":
            return False
        if s1.direction is not None and s2.direction is not None and s1.direction != s2.direction:
            return False
        p1, p2 = s1.pointer, s2.pointer
        if p1 == "1.1":
            return p2 in (
                "PHASE_2_ENTER",
                "2.R1",
                "2.R5_POST_CHECK",
                "2.R5_STEP_2",
                "2.F1",
                "2.F5_POST_CHECK",
                "2.F5_STEP_2",
            )
        if p1 == "PHASE_2_ENTER":
            return p2 in (
                "2.R1",
                "2.R5_POST_CHECK",
                "2.R5_STEP_2",
                "2.F1",
                "2.F5_POST_CHECK",
                "2.F5_STEP_2",
            )
        if p1 in ("2.R1", "2.F1"):
            return p2 in (
                "2.R5_POST_CHECK",
                "2.R5_STEP_2",
                "2.F5_POST_CHECK",
                "2.F5_STEP_2",
            )
        if p1 in ("2.R5_POST_CHECK", "2.F5_POST_CHECK"):
            return p2 in ("2.R1", "2.R5_STEP_2", "2.F1", "2.F5_STEP_2")
        return False

    has_twofold = False
    has_threefold = False
    witness: Optional[str] = None

    # Check all White boards with >= 3 states for any chain s1 ->+ s2 ->+ s3
    for pos_id, msts in multi_w_3.items():
        cand_triples = [
            (s1, s2, s3)
            for s1 in msts
            for s2 in msts
            if state_can_precede_w(pos_id, s1, s2)
            for s3 in msts
            if s3 != s1 and state_can_precede_w(pos_id, s2, s3)
        ]
        for s1, s2, s3 in cand_triples:
            if can_reach_w((pos_id, s1), (pos_id, s2)) and can_reach_w(
                (pos_id, s2), (pos_id, s3)
            ):
                has_threefold = True
                has_twofold = True
                witness = f"White board pos_id={pos_id}: {s1} -> {s2} -> {s3}"
                return has_threefold, witness, has_twofold

    # Check all Black boards with >= 3 states for any chain s1 ->+ s2 ->+ s3
    for pos_id, msts in multi_b_3.items():
        cand_triples_b = [
            (s1, s2, s3)
            for s1 in msts
            for s2 in msts
            if state_can_precede_b(s1, s2)
            for s3 in msts
            if s3 != s1 and state_can_precede_b(s2, s3)
        ]
        for s1, s2, s3 in cand_triples_b:
            if can_reach_b((pos_id, s1), (pos_id, s2)) and can_reach_b(
                (pos_id, s2), (pos_id, s3)
            ):
                has_threefold = True
                has_twofold = True
                witness = f"Black board pos_id={pos_id}: {s1} -> {s2} -> {s3}"
                return has_threefold, witness, has_twofold

    return has_threefold, witness, has_twofold


def _write_measurement_md(
    num_starts: int,
    successful_starts: int,
    max_l: int,
    mean_l: float,
    num_white_states: int,
    num_black_states: int,
    failure_start_counts: Dict[str, int],
    gap_occurrences: List[Tuple[int, MethodState, InstructionGap]],
    one_move_violations: List[Tuple[int, MethodState, str, int, List[str]]],
    continuation_mates: List[Tuple[int, MethodState, SelectedMove]],
    has_threefold: bool,
    threefold_witness: Optional[str],
    has_twofold: bool,
    longest_start_fen: str,
    longest_line_tokens: List[str],
    pos_to_fen: Dict[int, str],
) -> None:
    """Write /work/measurement.md in the exact format required by /work/prompt.md."""
    meas_path = os.path.join(WORK_DIR, "measurement.md")

    fail_summary = (
        "None (0 affected starts)"
        if not failure_start_counts
        else ", ".join(f"{k}: {v}" for k, v in sorted(failure_start_counts.items()))
    )
    gap_summary = (
        "None (0 instruction-gap results, 0 affected starts)"
        if not gap_occurrences
        else f"{len(gap_occurrences)} occurrences"
    )
    one_move_summary = (
        "None (0 rules marked with (*) gave 0 or >1 moves)"
        if not one_move_violations
        else f"{len(one_move_violations)} occurrences"
    )

    # Summarize continuation mates by rule
    cont_by_rule: Dict[str, List[Tuple[int, MethodState, SelectedMove]]] = defaultdict(
        list
    )
    for item in continuation_mates:
        cont_by_rule[item[2].rule].append(item)
    if not cont_by_rule:
        cont_summary = "None (0)"
    else:
        parts = [
            f"Rule {r}: {len(items)} move(s)"
            for r, items in sorted(cont_by_rule.items())
        ]
        cont_summary = f"{len(continuation_mates)} total ({'; '.join(parts)})"

    threefold_str = "Yes" if has_threefold else "No"

    lines = [
        "# Exhaustive Measurement of the KRK Half-Board Method",
        "",
        "## Summary Table",
        "",
        "| Indicator | Result |",
        "| --- | --- |",
        f"| Legal starting positions examined | {num_starts} |",
        f"| Starts that mate under every choice and reply | {successful_starts} |",
        f"| Maximum L(s) | {max_l} |",
        f"| Mean L(s), each start weighted once, to nine decimals | {mean_l:.9f} |",
        f"| States reached (board together with remembered state) | {num_white_states} White-to-move states ({num_white_states + num_black_states} including Black-to-move states) |",
        f"| Failure types and number of affected starts | {fail_summary} |",
        f"| Instruction-gap results, rules and affected starts | {gap_summary} |",
        f"| Rules marked as one-move rules that gave no move or several | {one_move_summary} |",
        f"| Moves that end the game under a rule whose text requires a Black reply and a continuation | {cont_summary} |",
        f"| Threefold repetition possible? | {threefold_str} |",
        "| Exhaustive run complete? | Yes |",
        "",
        "## Derivation of Starting Position Count",
        "",
        "- Total ordered triples of distinct squares `(wk, wr, bk)` on a 64-square board: `64 * 63 * 62 = 249,984`.",
        "- Subtract positions with adjacent kings (`chebyshev_distance(wk, bk) == 1`):",
        "  - 4 corner squares for `bk` have 3 adjacent `wk` squares: `4 * 3 = 12` pairs.",
        "  - 24 non-corner edge squares for `bk` have 5 adjacent `wk` squares: `24 * 5 = 120` pairs.",
        "  - 36 interior squares for `bk` have 8 adjacent `wk` squares: `36 * 8 = 288` pairs.",
        "  - Total adjacent king pairs = `12 + 120 + 288 = 420`; each has `62` choices for `wr`, removing `420 * 62 = 26,040` triples and leaving `223,944`.",
        "- Subtract positions with non-adjacent kings where Black's king is already in check from White's rook (`48,776` triples).",
        f"- **Total legal KRK starting positions with White to move and half-move clock zero:** `223,944 - 48,776 = {num_starts}`.",
        "",
        "## Witnesses",
        "",
        "### 1. Failures, Instruction Gaps, and One-Move Rule Violations",
        f"- **Failures:** {fail_summary}.",
        f"- **Instruction gaps:** {gap_summary}.",
        f"- **One-move `(*)` rule violations:** {one_move_summary}.",
        "",
        "### 2. Moves Ending the Game Under a Rule Requiring a Black Reply and Continuation",
    ]

    rule_quotes = {
        "1.1": "**1.1 Half cage now.** If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two.",
        "1.2": "**1.2 Reach a king-free edge line.** If the rook is not on a king-free edge line and can move to a king-free edge line where Black's king does not attack it, move it to any such square, including a corner - Then after any Black move, continue with 1.1.",
        "1.3": "**1.3 Go to a corner.** If the rook is not in a corner, move it to a corner where Black's king does not attack it - Then after any Black move, continue with 1.1.",
        "1.4": "**1.4 Go to another corner.** Move the rook to another corner where Black's king does not attack it - Then after any Black move, continue with 1.1.",
    }

    for r_name, items in sorted(cont_by_rule.items()):
        pos_id, mst, sm = items[0]
        fen_w = pos_to_fen[pos_id]
        quote = rule_quotes.get(r_name, f"Rule {r_name}")
        lines.extend(
            [
                f"#### Witness for Rule `{r_name}` ({len(items)} occurrence(s))",
                f"- **FEN:** `{fen_w}`",
                f"- **Remembered state:** `{mst.describe()}`",
                f"- **Rule:** `{r_name}`",
                f"- **Quoted instruction:** > {quote}",
                f"- **Line:** `1. {sm.move.uci()}:{sm.rule}` (checkmate `#` immediately on move 1; no Black reply exists).",
                "",
            ]
        )

    lines.extend(
        [
            "### 3. Longest Permitted Mating Line Witness",
            f"- **Maximum L(s):** `{max_l}` White moves",
            f"- **Starting FEN:** `{longest_start_fen}`",
            f"- **Remembered state at start:** `pointer=START`",
            f"- **Line ({max_l} White moves):**",
            "```text",
            " ".join(longest_line_tokens),
            "```",
            "",
            "## Reproduction Commands",
            "",
            "```bash",
            "python3 /work/run_enumeration.py --full",
            "python3 /work/verify_examples_and_companion.py",
            "```",
            "",
        ]
    )

    with open(meas_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="KRK half-board verification and enumeration runner."
    )
    parser.add_argument(
        "--smoke-limit",
        type=int,
        default=0,
        help="Run a bounded smoke check on N starting positions and exit.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run full exhaustive enumeration and write measurement.md, per-start.tsv, and reached.tsv.",
    )
    args = parser.parse_args()

    if args.smoke_limit > 0:
        return run_smoke_check(args.smoke_limit)
    if args.full:
        return run_full_enumeration()

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
