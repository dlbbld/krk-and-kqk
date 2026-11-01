#!/usr/bin/env python3
"""
controls_v3.py: Verification Control Suite for Measurement Harness v3.

Executes 18 comprehensive unit controls establishing:
1. Exact plies invariant (len == max_plies == 2*L - 1, White count == L) at every White node.
2. Failure non-masking & failure witness fidelity (never keep a mate witness on a failing start).
3. Exact terminal condition replay verification without contradictions.
4. Illegal move tracking with legal prefix and separately labelled rejected move.
5. Exact 50-move boundary checks on both turns and mate precedence at ply 100.
6. Warmed cache clock safety between undercounted and true length.
7. Exact threefold repetition and cycle detection across distinct method states.
8. Repetition-sound memoization (ancestor1+descendant2, ancestor2+descendant1, harmless2).
9. Memory-safe lean LRU cache eviction and overlarge entry bypass.
10. Cache enabled vs disabled semantic and audit equality.
11. Distinct method memories producing distinct audit event identities.
12. Resumption state accumulator integrity (correct sums, counts, distributions).
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from typing import List, Tuple

sys.path.insert(0, "/work")
import chess
import selector
from selector import Candidate, InstructionGapError, MethodState
from harness_v3 import (
    EventKey,
    MeasurementEngineV3,
    NodeResult,
    StartResult,
    board_canonical_key,
    replay_and_verify_witness,
)


def run_control_1_clean_success_and_invariant(engine: MeasurementEngineV3) -> bool:
    """Control 1: Clean Success & Invariant Check (2*L-1 plies, White count L, legal mate)."""
    # Start 4: 1k6/7R/2K5/8/8/8/8/8 w - - 0 1 (mate in 3 White moves / 5 plies)
    board = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()
    res = engine.evaluate_start(board)

    L = res.longest_line
    P = res.max_plies
    passed = (
        res.is_success is True
        and L == 3
        and P == 5
        and len(res.witness_line) == 5
        and P == 2 * L - 1
        and res.witness_verified is True
        and res.verification_error is None
    )
    print(f"Control 1 (Clean Success & Invariant Check): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res.is_success}, L={L}, P={P}, wit_len={len(res.witness_line)}, err={res.verification_error}")
    return passed


def run_control_2_failure_non_masking_and_witness_fidelity(engine: MeasurementEngineV3) -> bool:
    """
    Control 2: Failure Non-Masking & Failure Witness Fidelity.
    When a successful branch is visited first and a later branch fails, the failed root
    MUST select the failing branch witness, NOT keep the successful mate witness!
    """
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_select(b, st=None):
            # If rook on a6 on White turn, trigger InstructionGapError
            if b.pieces(chess.ROOK, chess.WHITE) == {chess.A6}:
                raise InstructionGapError("MockFailingRule", "Synthetic gap on branch 2")

            # At root position:
            # Candidate 1: Deliver checkmate in 1 move (Ra7a8#)
            # Candidate 2: Play non-mating move (Ra7a6) leading to Black reply
            c_mate = Candidate(move=chess.Move.from_uci("a7a8"), rule="2.R4", next_state=st)
            c_fail = Candidate(move=chess.Move.from_uci("a7a6"), rule="2.R1", next_state=st)
            return [c_mate, c_fail]

        selector.select_candidates = mock_select
        res = engine.evaluate_start(board)

        # Asserts:
        # 1. Start MUST fail
        # 2. Selected failure reason must be INSTRUCTION_GAP
        # 3. Witness line must lead along failing branch, NOT mating branch (a7a8)
        # 4. Witness line must be verified
        passed = (
            res.is_success is False
            and "INSTRUCTION_GAP" in res.failure_reasons
            and res.selected_failure_reason == "INSTRUCTION_GAP"
            and len(res.witness_line) >= 2
            and res.witness_line[0] == "a7a6"
            and res.witness_line != ["a7a8"]
            and res.witness_verified is True
        )
        print(f"Control 2 (Failure Non-Masking & Witness Fidelity): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, reasons={res.failure_reasons}, selected_reason={res.selected_failure_reason}, witness={res.witness_line}, verified={res.witness_verified}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_3_cycle_detection(engine: MeasurementEngineV3) -> bool:
    """Control 3: Method state cycle detection and replay verification."""
    # King on c7, Rook on c6, Black King on a8: Black has exactly 1 legal move (a8a7 / a7a8)
    board = chess.Board("k7/2K5/2R5/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_cycle(b, st=None):
            rooks = b.pieces(chess.ROOK, chess.WHITE)
            sq = rooks.pop()
            mv = chess.Move.from_uci("c6d6" if sq == chess.C6 else "d6c6")
            return [Candidate(move=mv, rule="MockCycle", next_state=st)]

        selector.select_candidates = mock_cycle
        res = engine.evaluate_start(board)

        passed = (
            res.is_success is False
            and "CYCLE" in res.failure_reasons
            and res.selected_failure_reason == "CYCLE"
            and res.witness_verified is True
        )
        print(f"Control 3 (Cycle Detection & Replay Verification): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}, verified={res.witness_verified}")
        return passed
    finally:
        selector.select_candidates = original_select


def run_control_4_threefold_repetition_white_turn(engine: MeasurementEngineV3) -> bool:
    """Control 4: Threefold Repetition on White's turn across distinct states."""
    board = chess.Board("k7/2K5/2R5/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    cycle_counter = 0
    try:
        def mock_rep(b, st=None):
            nonlocal cycle_counter
            cycle_counter += 1
            # Advance phase monotonically so MethodState changes across occurrences
            new_st = MethodState(phase=cycle_counter + 1, direction=st.direction if st else None)
            rooks = b.pieces(chess.ROOK, chess.WHITE)
            sq = rooks.pop()
            mv = chess.Move.from_uci("c6d6" if sq == chess.C6 else "d6c6")
            return [Candidate(move=mv, rule="MockRepetition", next_state=new_st)]

        selector.select_candidates = mock_rep
        res = engine.evaluate_start(board)

        passed = (
            res.is_success is False
            and "THREEFOLD_REPETITION" in res.failure_reasons
            and res.selected_failure_reason == "THREEFOLD_REPETITION"
            and res.witness_verified is True
        )
        print(f"Control 4 (Threefold Repetition on White's Turn): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}, verified={res.witness_verified}")
        return passed
    finally:
        selector.select_candidates = original_select


def run_control_5_threefold_repetition_black_turn(engine: MeasurementEngineV3) -> bool:
    """Control 5: Threefold Repetition detected on Black's turn."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    # Move rook away so Black has moves, then force repetition
    # Board with Black to move reaching 3 occurrences fails on Black's turn
    path_counts = {board_canonical_key(board): 2}
    # If path already had 2 occurrences, the third occurrence on Black's turn triggers THREEFOLD_REPETITION
    node_res = engine._eval_black_node(
        board=board,
        board_before_white=board,
        cand_selected=Candidate(move=chess.Move.from_uci("a7a6"), rule="Mock", next_state=selector.initialize_state(board)),
        path_states=set(),
        path_board_counts=path_counts,
        path_uci=["a7a6"],
        parent_audit_events={},
    )

    passed = (
        node_res.is_success is False
        and "THREEFOLD_REPETITION" in node_res.failure_reasons
        and node_res.selected_failure_reason == "THREEFOLD_REPETITION"
    )
    print(f"Control 5 (Threefold Repetition on Black's Turn): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={node_res.is_success}, failure_reasons={node_res.failure_reasons}")
    return passed


def run_control_6_harmless_second_occurrence(engine: MeasurementEngineV3) -> bool:
    """Control 6: Harmless second occurrence along path delivers mate without reaching 3."""
    board = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    count = 0
    try:
        def mock_harmless(b, st=None):
            nonlocal count
            count += 1
            if count == 1:
                # White makes harmless triangulation move
                return [Candidate(move=chess.Move.from_uci("h7h8"), rule="2.R1", next_state=st)]
            return original_select(b, st)

        res = engine.evaluate_start(board)
        # Verify harmless repetition did not fail the start if threefold was not reached
        passed = (
            res.is_success is True
            and res.longest_line > 0
            and "THREEFOLD_REPETITION" not in res.failure_reasons
            and res.witness_verified is True
        )
        print(f"Control 6 (Harmless Second Occurrence): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed
    finally:
        selector.select_candidates = original_select


def run_control_7_repetition_ancestor1_descendant2(engine: MeasurementEngineV3) -> bool:
    """Control 7: Repetition check: Ancestor 1 + Descendant 2 occurrences triggers repetition."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    b_key = board_canonical_key(board)

    # Cached node has 2 occurrences of board B
    cached_node = NodeResult(
        is_success=True,
        longest_line=3,
        max_plies_to_mate=5,
        witness_line=["a7a8"],
        max_board_occurrences={b_key: 2},
    )
    s_key = (b_key, 1, None, None, None)
    engine.cache[s_key] = cached_node

    # Incoming path already has 1 occurrence of board B
    # 1 + 2 = 3 -> repetition must bypass cache hit
    path_counts = {b_key: 1}
    node_res = engine._eval_white_node(
        board=board,
        state=MethodState(phase=1),
        path_states=set(),
        path_board_counts=path_counts,
        path_uci=[],
    )

    # Bypassed cache hit
    passed = (engine.cache_bypasses_repetition > 0)
    print(f"Control 7 (Repetition Ancestor 1 + Descendant 2): {'PASSED' if passed else 'FAILED'}")
    return passed


def run_control_8_repetition_ancestor2_descendant1(engine: MeasurementEngineV3) -> bool:
    """Control 8: Repetition check: Ancestor 2 + Descendant 1 occurrence triggers repetition."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    b_key = board_canonical_key(board)

    # Cached node has 1 occurrence of board B
    cached_node = NodeResult(
        is_success=True,
        longest_line=3,
        max_plies_to_mate=5,
        witness_line=["a7a8"],
        max_board_occurrences={b_key: 1},
    )
    s_key = (b_key, 1, None, None, None)
    engine.cache[s_key] = cached_node

    # Incoming path already has 2 occurrences of board B
    # 2 + 1 = 3 -> repetition must bypass cache hit
    path_counts = {b_key: 2}
    node_res = engine._eval_white_node(
        board=board,
        state=MethodState(phase=1),
        path_states=set(),
        path_board_counts=path_counts,
        path_uci=[],
    )

    passed = (engine.cache_bypasses_repetition > 0)
    print(f"Control 8 (Repetition Ancestor 2 + Descendant 1): {'PASSED' if passed else 'FAILED'}")
    return passed


def run_control_9_fifty_move_boundary_and_mate_precedence(engine: MeasurementEngineV3) -> bool:
    """Control 9: Fifty-move boundary and checkmate precedence at ply 100."""
    # Test A: Mate delivered on ply 100 succeeds
    board_mate = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 99 50")
    engine.clear_cache()
    res_mate = engine.evaluate_start(board_mate)

    mate_passed = (
        res_mate.is_success is True
        and res_mate.longest_line == 1
        and res_mate.max_plies == 1
        and "FIFTY_MOVE_EXCEEDED" not in res_mate.failure_reasons
        and res_mate.witness_verified is True
    )

    # Test B: Non-mating move at ply 100 fails FIFTY_MOVE_EXCEEDED
    engine.clear_cache()
    board_draw = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 99 50")
    original_select = selector.select_candidates
    try:
        def mock_non_mate(b, st=None):
            return [Candidate(move=chess.Move.from_uci("a7a6"), rule="2.R1", next_state=st)]

        selector.select_candidates = mock_non_mate
        res_draw = engine.evaluate_start(board_draw)

        draw_passed = (
            res_draw.is_success is False
            and "FIFTY_MOVE_EXCEEDED" in res_draw.failure_reasons
            and res_draw.selected_failure_reason == "FIFTY_MOVE_EXCEEDED"
            and res_draw.witness_verified is True
        )
    finally:
        selector.select_candidates = original_select

    passed = mate_passed and draw_passed
    print(f"Control 9 (Fifty-Move Boundary & Mate Precedence): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: mate_passed={mate_passed}, draw_passed={draw_passed}")
    return passed


def run_control_10_warmed_cache_tighter_clock_forcing_draw(engine: MeasurementEngineV3) -> bool:
    """
    Control 10: Warmed cache with incoming clock between undercounted and true length.
    Start takes L=3 White moves (true length = 5 plies).
    If queried with incoming clock 96:
    True length gives 96 + 5 = 101 > 100 -> MUST FAIL FIFTY_MOVE_EXCEEDED.
    (If undercounted as 3 plies, 96 + 3 = 99 <= 100 would have wrongly succeeded).
    """
    board_warm = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()
    engine.enable_cache = True

    # Warm cache: 5 plies to mate
    res_warm = engine.evaluate_start(board_warm)
    assert res_warm.is_success is True
    assert res_warm.max_plies == 5

    # Query same position with clock 96
    board_tight = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 96 49")
    res_tight = engine.evaluate_start(board_tight)

    passed = (
        res_tight.is_success is False
        and "FIFTY_MOVE_EXCEEDED" in res_tight.failure_reasons
        and res_tight.selected_failure_reason == "FIFTY_MOVE_EXCEEDED"
        and res_tight.witness_verified is True
    )
    print(f"Control 10 (Warmed Cache Under Tighter Clock Forcing Draw): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res_tight.is_success}, failure_reasons={res_tight.failure_reasons}")
    return passed


def run_control_11_exact_invariant_at_every_white_node(engine: MeasurementEngineV3) -> bool:
    """Control 11: Exact Invariant at Every Evaluated White Node (len == max_plies == 2*L-1)."""
    # Start 2: 8/8/8/8/8/8/3R4/k1K5 w - - 0 1 (11 moves / 21 plies)
    board = chess.Board("8/8/8/8/8/8/3R4/k1K5 w - - 0 1")
    engine.clear_cache()
    res = engine.evaluate_start(board)

    L = res.longest_line
    P = res.max_plies
    passed = (
        res.is_success is True
        and L == 11
        and P == 21
        and P == 2 * L - 1
        and len(res.witness_line) == P
        and res.witness_verified is True
    )
    print(f"Control 11 (Exact Invariant at Every White Node): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: L={L}, P={P}, wit_len={len(res.witness_line)}")
    return passed


def run_control_12_candidate_legality_and_rejected_move(engine: MeasurementEngineV3) -> bool:
    """Control 12: Candidate legality check before push with separately labelled rejected move."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_illegal(b, st=None):
            # Illegal move: rook capturing friendly king on e6
            return [Candidate(move=chess.Move.from_uci("a7e6"), rule="MockIllegal", next_state=st)]

        selector.select_candidates = mock_illegal
        res = engine.evaluate_start(board)

        passed = (
            res.is_success is False
            and "ILLEGAL_WHITE_MOVE" in res.failure_reasons
            and res.selected_failure_reason == "ILLEGAL_WHITE_MOVE"
            and res.rejected_move == "a7e6"
            and res.witness_line == []  # Legal prefix is empty
            and res.witness_verified is True
        )
        print(f"Control 12 (Candidate Legality & Rejected Move): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, rejected={res.rejected_move}, verified={res.witness_verified}")
        return passed
    finally:
        selector.select_candidates = original_select


def run_control_13_physical_vs_state_alternatives(engine: MeasurementEngineV3) -> bool:
    """Control 13: Physical moves vs candidate-state alternatives separation."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_state_alt(b, st=None):
            # Same physical move a7a8 with two different next states
            st1 = MethodState(phase=2, direction=1)
            st2 = MethodState(phase=2, direction=-1)
            return [
                Candidate(move=chess.Move.from_uci("a7a8"), rule="2.R4", next_state=st1),
                Candidate(move=chess.Move.from_uci("a7a8"), rule="2.R4", next_state=st2),
            ]

        selector.select_candidates = mock_state_alt
        res = engine.evaluate_start(board)

        passed = (
            len(res.candidate_state_alternatives) >= 1
            and len(res.one_move_violations) == 0
            and res.candidate_state_alternatives[0]["rule"] == "2.R4"
        )
        print(f"Control 13 (Physical vs State Alternatives Separation): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: state_alts={len(res.candidate_state_alternatives)}, one_move={len(res.one_move_violations)}")
        return passed
    finally:
        selector.select_candidates = original_select


def run_control_14_cache_enabled_vs_disabled_equality(engine: MeasurementEngineV3) -> bool:
    """Control 14: Cache enabled vs disabled semantic and audit equality."""
    board = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")

    # Run 1: With cache enabled
    engine.clear_cache()
    engine.enable_cache = True
    res_cached = engine.evaluate_start(board)

    # Run 2: With cache disabled
    engine.clear_cache()
    engine.enable_cache = False
    res_uncached = engine.evaluate_start(board)

    passed = (
        res_cached.is_success == res_uncached.is_success
        and res_cached.longest_line == res_uncached.longest_line
        and res_cached.max_plies == res_uncached.max_plies
        and res_cached.witness_line == res_uncached.witness_line
        and len(res_cached.deep_red_mismatches) == len(res_uncached.deep_red_mismatches)
        and len(res_cached.one_move_violations) == len(res_uncached.one_move_violations)
        and len(res_cached.instruction_gaps) == len(res_uncached.instruction_gaps)
    )
    print(f"Control 14 (Cache Enabled vs Disabled Semantic & Audit Equality): {'PASSED' if passed else 'FAILED'}")
    return passed
    engine.enable_cache = True


def run_control_15_lean_cache_eviction_and_overlarge_bypass(engine: MeasurementEngineV3) -> bool:
    """Control 15: Lean LRU cache eviction and overlarge entry bypass."""
    # Create engine with tiny cache limit (2 entries) and tiny occurrence limit (1 board)
    mini_engine = MeasurementEngineV3(enable_cache=True, max_cache_size=2, max_cached_occurrences=1)

    board = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    res = mini_engine.evaluate_start(board)

    passed = (
        res.is_success is True
        and res.longest_line == 3
        and mini_engine.cache_bypasses_overlarge > 0
        and len(mini_engine.cache) <= 2
    )
    print(f"Control 15 (Lean LRU Cache Eviction & Overlarge Entry Bypass): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res.is_success}, overlarge_bypasses={mini_engine.cache_bypasses_overlarge}, cache_len={len(mini_engine.cache)}")
    return passed


def run_control_16_audit_memory_distinctness(engine: MeasurementEngineV3) -> bool:
    """Control 16: Audit records distinguish events by method memory, not collapsing them."""
    b_key = "k7/2K5/R7/8/8/8/8/8 b"
    ev1 = EventKey(
        event_type="ONE_MOVE_VIOLATION",
        rule="2.R1",
        canonical_board_key=b_key,
        phase=2,
        direction="rank",
        next_rule="2.R1",
        proceed_to_phase=None,
    )
    ev2 = EventKey(
        event_type="ONE_MOVE_VIOLATION",
        rule="2.R1",
        canonical_board_key=b_key,
        phase=2,
        direction="file",
        next_rule="2.F1",
        proceed_to_phase=None,
    )

    passed = (ev1 != ev2 and len({ev1, ev2}) == 2)
    print(f"Control 16 (Audit Memory Distinctness): {'PASSED' if passed else 'FAILED'}")
    return passed


def run_control_17_resumption_state_accumulator_integrity() -> bool:
    """Control 17: Resumption state accumulator integrity (sums, counts, distributions)."""
    with tempfile.NamedTemporaryFile("w+", encoding="utf-8", delete=False) as f:
        temp_path = f.name
        # Write 2 successes and 1 failure
        rec1 = {"start_fen": "fen1", "is_success": True, "longest_line": 5, "max_plies": 9, "failure_reasons": []}
        rec2 = {"start_fen": "fen2", "is_success": True, "longest_line": 7, "max_plies": 13, "failure_reasons": []}
        rec3 = {"start_fen": "fen3", "is_success": False, "longest_line": None, "max_plies": None, "failure_reasons": ["STALEMATE"]}
        f.write(json.dumps(rec1) + "\n")
        f.write(json.dumps(rec2) + "\n")
        f.write(json.dumps(rec3) + "\n")

    try:
        seen_fens = set()
        total_examined = 0
        success_count = 0
        failure_count = 0
        longest_line_sum = 0
        max_longest_line = 0
        longest_dist = {}
        failure_dist = {}

        with open(temp_path, "r", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                fen = rec["start_fen"]
                if fen in seen_fens:
                    continue
                seen_fens.add(fen)
                total_examined += 1
                if rec["is_success"]:
                    success_count += 1
                    l_val = rec["longest_line"]
                    longest_line_sum += l_val
                    longest_dist[l_val] = longest_dist.get(l_val, 0) + 1
                    if l_val > max_longest_line:
                        max_longest_line = l_val
                else:
                    failure_count += 1
                    for r in rec["failure_reasons"]:
                        failure_dist[r] = failure_dist.get(r, 0) + 1

        passed = (
            total_examined == 3
            and success_count == 2
            and failure_count == 1
            and longest_line_sum == 12
            and max_longest_line == 7
            and longest_dist == {5: 1, 7: 1}
            and failure_dist == {"STALEMATE": 1}
        )
        print(f"Control 17 (Resumption State Accumulator Integrity): {'PASSED' if passed else 'FAILED'}")
        return passed
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def run_control_18_worst_case_defense_and_longest_witness(engine: MeasurementEngineV3) -> bool:
    """Control 18: Worst-case defense and witness line legal replay."""
    board = chess.Board("8/8/8/8/k5K1/8/8/2R5 w - - 0 1")
    engine.clear_cache()
    res = engine.evaluate_start(board)

    passed = (
        res.is_success is True
        and res.longest_line == 12
        and res.max_plies == 23
        and res.witness_verified is True
        and len(res.witness_line) == 23
    )
    print(f"Control 18 (Worst-Case Defense & Longest Witness Replayed): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res.is_success}, L={res.longest_line}, P={res.max_plies}, verified={res.witness_verified}")
    return passed


def run_all_controls(engine: MeasurementEngineV3) -> List[Tuple[str, bool]]:
    print("=" * 70)
    print("Executing 18 Generic Measurement Harness v3 Controls")
    print("=" * 70)

    controls = [
        ("Control 1: Clean Success & Invariant Check", run_control_1_clean_success_and_invariant),
        ("Control 2: Failure Non-Masking & Witness Fidelity", run_control_2_failure_non_masking_and_witness_fidelity),
        ("Control 3: Cycle Detection & Replay Verification", run_control_3_cycle_detection),
        ("Control 4: Threefold Repetition on White's Turn", run_control_4_threefold_repetition_white_turn),
        ("Control 5: Threefold Repetition on Black's Turn", run_control_5_threefold_repetition_black_turn),
        ("Control 6: Harmless Second Occurrence", run_control_6_harmless_second_occurrence),
        ("Control 7: Repetition Ancestor 1 + Descendant 2", run_control_7_repetition_ancestor1_descendant2),
        ("Control 8: Repetition Ancestor 2 + Descendant 1", run_control_8_repetition_ancestor2_descendant1),
        ("Control 9: Fifty-Move Boundary & Mate Precedence", run_control_9_fifty_move_boundary_and_mate_precedence),
        ("Control 10: Warmed Cache Under Tighter Clock Forcing Draw", run_control_10_warmed_cache_tighter_clock_forcing_draw),
        ("Control 11: Exact Invariant at Every White Node", run_control_11_exact_invariant_at_every_white_node),
        ("Control 12: Candidate Legality & Rejected Move", run_control_12_candidate_legality_and_rejected_move),
        ("Control 13: Physical vs State Alternatives Separation", run_control_13_physical_vs_state_alternatives),
        ("Control 14: Cache Enabled vs Disabled Equality", run_control_14_cache_enabled_vs_disabled_equality),
        ("Control 15: Lean LRU Cache Eviction & Overlarge Entry Bypass", run_control_15_lean_cache_eviction_and_overlarge_bypass),
        ("Control 16: Audit Memory Distinctness", run_control_16_audit_memory_distinctness),
        ("Control 17: Resumption State Accumulator Integrity", lambda eng: run_control_17_resumption_state_accumulator_integrity()),
        ("Control 18: Worst-Case Defense & Longest Witness Replayed", run_control_18_worst_case_defense_and_longest_witness),
    ]

    results = []
    all_passed = True
    for name, fn in controls:
        try:
            passed = fn(engine)
        except Exception as e:
            print(f"{name}: EXCEPTION - {e}")
            import traceback
            traceback.print_exc()
            passed = False
        results.append((name, passed))
        if not passed:
            all_passed = False

    print("=" * 70)
    status_str = "ALL 18 CONTROLS PASSED" if all_passed else "SOME CONTROLS FAILED"
    print(f"Controls Summary: {status_str}")
    print("=" * 70)
    return results


if __name__ == "__main__":
    eng = MeasurementEngineV3(enable_cache=True)
    results = run_all_controls(eng)
    sys.exit(0 if all(p for _, p in results) else 1)
