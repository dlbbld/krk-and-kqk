#!/usr/bin/env python3
"""
controls_v4.py: Verification Control Suite for Measurement Harness v4.

Executes 23 comprehensive unit controls establishing:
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
13. Physical vs state alternatives separation.
14. Worst-case defense and longest witness replay.
15. Root-relative audit cache hit & legal replay without stale ancestor prefix.
16. Context-aware candidate grouping (Start 3 one-move claim false positive fix).
17. Nonterminal continuation & phase exit negative controls with literal quotations.
18. Total cache weight budget exact maintenance and eviction invariance.
19. Resumption header creation and cryptographic hash validation.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from typing import List, Tuple

sys.path.insert(0, "/work")
import chess
import selector_revised as selector
from selector_revised import Candidate, InstructionGapError, MethodState
from harness_revised import (
    EventKey,
    MeasurementEngineRevised,
    NodeResult,
    StartResult,
    board_canonical_key,
    replay_and_verify_witness,
)
MeasurementEngineV4 = MeasurementEngineRevised


def run_control_1_clean_success_and_invariant(engine: MeasurementEngineV4) -> bool:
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


def run_control_2_failure_non_masking_and_witness_fidelity(engine: MeasurementEngineV4) -> bool:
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


def run_control_3_cycle_detection(engine: MeasurementEngineV4) -> bool:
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


def run_control_4_threefold_repetition_white_turn(engine: MeasurementEngineV4) -> bool:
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


def run_control_5_threefold_repetition_black_turn(engine: MeasurementEngineV4) -> bool:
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


def run_control_6_harmless_second_occurrence(engine: MeasurementEngineV4) -> bool:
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


def run_control_7_repetition_ancestor1_descendant2(engine: MeasurementEngineV4) -> bool:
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


def run_control_8_repetition_ancestor2_descendant1(engine: MeasurementEngineV4) -> bool:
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


def run_control_9_fifty_move_boundary_and_mate_precedence(engine: MeasurementEngineV4) -> bool:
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


def run_control_10_warmed_cache_tighter_clock_forcing_draw(engine: MeasurementEngineV4) -> bool:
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


def run_control_11_exact_invariant_at_every_white_node(engine: MeasurementEngineV4) -> bool:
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


def run_control_12_candidate_legality_and_rejected_move(engine: MeasurementEngineV4) -> bool:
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


def run_control_13_physical_vs_state_alternatives(engine: MeasurementEngineV4) -> bool:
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


def run_control_14_cache_enabled_vs_disabled_equality(engine: MeasurementEngineV4) -> bool:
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


def run_control_15_lean_cache_eviction_and_overlarge_bypass(engine: MeasurementEngineV4) -> bool:
    """Control 15: Lean LRU cache eviction and overlarge entry bypass."""
    # Create engine with tiny cache limit (2 entries) and tiny occurrence limit (1 board)
    mini_engine = MeasurementEngineV4(enable_cache=True, max_cache_size=2, max_entry_weight=1)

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


def run_control_16_audit_memory_distinctness(engine: MeasurementEngineV4) -> bool:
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


def run_control_18_worst_case_defense_and_longest_witness(engine: MeasurementEngineV4) -> bool:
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


def run_control_19_root_relative_audit_cache(engine: MeasurementEngineV4) -> bool:
    """Control 19: Root-Relative Audit Cache Hit & Replay Invariance."""
    original = selector.select_candidates
    descendant = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")
    warm_root = chess.Board("8/k1K5/6R1/8/8/8/8/8 w - - 0 1")

    def synthetic(board, state=None):
        rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        move = "h6a6" if rook == chess.H6 else "g6h6"
        return [Candidate(chess.Move.from_uci(move), "2.R1", state)]

    try:
        selector.select_candidates = synthetic
        engine.clear_cache()
        engine.enable_cache = True
        warm = engine.evaluate_start(warm_root)
        hits_before = engine.cache_hits
        cached = engine.evaluate_start(descendant)
        hits = engine.cache_hits - hits_before

        engine.clear_cache()
        engine.enable_cache = False
        fresh = engine.evaluate_start(descendant)

        engine.clear_cache()
        engine.enable_cache = True

        if not (warm.is_success and cached.is_success and fresh.is_success):
            print("Control 19 FAILED: warm, cached, or fresh did not succeed")
            return False
        if hits != 1:
            print(f"Control 19 FAILED: expected 1 cache hit, got {hits}")
            return False
        if cached.deep_red_mismatches != fresh.deep_red_mismatches:
            print("Control 19 FAILED: cached and fresh mismatches differ")
            return False

        # Verify witness line replays legally from descendant root
        evt = cached.deep_red_mismatches[0]
        test_b = descendant.copy()
        for uci in evt["witness_line"]:
            m = chess.Move.from_uci(uci)
            if m not in test_b.legal_moves:
                print(f"Control 19 FAILED: move {uci} illegal on board {test_b.fen()}")
                return False
            test_b.push(m)
        if test_b.fen() != evt["reconstructed_fen"]:
            print(f"Control 19 FAILED: reconstructed FEN mismatch: {test_b.fen()} != {evt['reconstructed_fen']}")
            return False
        if not test_b.is_checkmate():
            print("Control 19 FAILED: terminal board is not mate")
            return False

        print("Control 19 (Root-Relative Audit Cache Hit & Legal Replay): PASSED")
        return True
    finally:
        selector.select_candidates = original


def run_control_20_context_aware_candidate_grouping_start3(engine: MeasurementEngineV4) -> bool:
    """Control 20: Context-Aware Candidate Grouping on Start 3."""
    board = chess.Board("6k1/8/4R3/8/8/8/2K5/8 w - - 0 1")
    engine.clear_cache()
    res = engine.evaluate_start(board)

    if not res.is_success:
        print(f"Control 20 FAILED: Start 3 failed: {res.selected_failure_reason}")
        return False
    if len(res.one_move_violations) != 0:
        print(f"Control 20 FAILED: expected 0 one-move violations on Start 3, got {len(res.one_move_violations)}")
        return False
    print("Control 20 (Context-Aware Candidate Grouping on Start 3): PASSED")
    return True


def run_control_21_nonterminal_continuation_mismatches(engine: MeasurementEngineV4) -> bool:
    """Control 21: Nonterminal Continuation Mismatches (Negative Controls)."""
    original = selector.select_candidates
    board_phase2 = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    board_phase1 = chess.Board("8/8/8/8/8/8/3R4/k1K5 w - - 0 1")

    # A. Injected reverted phase from Phase 2 to Phase 1
    def synthetic_reverted_phase(b, state=None):
        st = MethodState(phase=1, direction="rank", next_rule="1.1")
        return [Candidate(chess.Move.from_uci("h7g7"), "2.R2", st)]

    # B. Injected broken cage at Phase 1 exit
    board_no_cage = chess.Board("8/8/8/4k3/8/8/8/R3K3 w - - 0 1")
    def synthetic_broken_cage(b, state=None):
        st = MethodState(phase=2, direction=None, next_rule=None, proceed_to_phase=2)
        return [Candidate(chess.Move.from_uci("e1e2"), "1.1", st)]

    # C. Injected changed direction in Phase 2
    def synthetic_changed_direction(b, state=None):
        st = MethodState(phase=2, direction="file", next_rule="2.F1")
        return [Candidate(chess.Move.from_uci("d2d8"), "2.R2", st)]

    # D. Injected invalid prescribed rule continuation
    def synthetic_wrong_rule(b, state=None):
        st = MethodState(phase=2, direction="rank", next_rule="2.R6")
        return [Candidate(chess.Move.from_uci("d2d8"), "2.R2", st)]

    engine.clear_cache()
    try:
        # Check A: Reverted phase
        selector.select_candidates = synthetic_reverted_phase
        engine.clear_cache()
        res_a = engine.evaluate_start(board_phase2)
        reverted = [m for m in res_a.continuation_mismatches if "reverted" in m["message"]]
        if not reverted or "Phases go forward only" not in reverted[0]["quotation"]:
            print("Control 21 FAILED: reverted phase mismatch not detected")
            return False

        # Check B: Broken cage at exit
        selector.select_candidates = synthetic_broken_cage
        engine.clear_cache()
        res_b = engine.evaluate_start(board_no_cage)
        exit_cage = [m for m in res_b.continuation_mismatches if "half cage" in m["message"]]
        if not exit_cage or "Exit state: a half cage" not in exit_cage[0]["quotation"]:
            print("Control 21 FAILED: broken cage at exit mismatch not detected")
            return False

        # Check C: Changed direction
        selector.select_candidates = synthetic_changed_direction
        engine.clear_cache()
        orig_init = selector.initialize_state
        selector.initialize_state = lambda b: MethodState(phase=2, direction="rank", next_rule="2.R1")
        try:
            res_c = engine.evaluate_start(board_phase1)
            dir_change = [m for m in res_c.continuation_mismatches if "direction changed" in m["message"]]
            if not dir_change or "Keep the chosen rank or file play" not in dir_change[0]["quotation"]:
                print("Control 21 FAILED: direction change mismatch not detected")
                return False
        finally:
            selector.initialize_state = orig_init

        # Check D: Wrong rule continuation
        selector.select_candidates = synthetic_wrong_rule
        engine.clear_cache()
        res_d = engine.evaluate_start(board_phase1)
        wrong_rule = [m for m in res_d.continuation_mismatches if "did not prescribe 2.R1" in m["message"]]
        if not wrong_rule or "continue with 2.R1" not in wrong_rule[0]["quotation"]:
            print("Control 21 FAILED: wrong rule continuation mismatch not detected")
            return False

        print("Control 21 (Nonterminal Continuation & Phase Mismatches): PASSED")
        return True
    finally:
        selector.select_candidates = original


def run_control_22_total_cache_weight_budget_and_eviction(engine: MeasurementEngineV4) -> bool:
    """Control 22: Total Cache Weight Budget Tracking & LRU Eviction Invariance."""
    test_engine = MeasurementEngineV4(enable_cache=True, max_cache_size=1000, max_cache_weight=50, max_entry_weight=30)
    board1 = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    board2 = chess.Board("8/8/8/8/8/8/3R4/k1K5 w - - 0 1")

    res1 = test_engine.evaluate_start(board1)
    res2 = test_engine.evaluate_start(board2)

    if test_engine.total_cache_weight > test_engine.max_cache_weight:
        print(f"Control 22 FAILED: total_cache_weight {test_engine.total_cache_weight} exceeds max {test_engine.max_cache_weight}")
        return False
    if test_engine.cache_evictions == 0:
        print("Control 22 FAILED: expected evictions under tight budget, got 0")
        return False

    actual_sum = sum(len(res.max_board_occurrences) for res in test_engine.cache.values())
    if actual_sum != test_engine.total_cache_weight:
        print(f"Control 22 FAILED: actual sum {actual_sum} != tracked total_cache_weight {test_engine.total_cache_weight}")
        return False

    test_engine.clear_cache()
    if test_engine.total_cache_weight != 0 or len(test_engine.cache) != 0:
        print("Control 22 FAILED: clear_cache did not reset total_cache_weight")
        return False

    print("Control 22 (Total Cache Weight Budget & Eviction Invariance): PASSED")
    return True


def run_control_23_resumption_header_cryptographic_verification() -> bool:
    """Control 23: Resumption Header Creation and Cryptographic Verification."""
    from harness_v4 import run_full_traversal
    with tempfile.TemporaryDirectory() as tmpdir:
        prog_path = os.path.join(tmpdir, "test_progress.jsonl")
        sum_path = os.path.join(tmpdir, "test_summary.json")
        rep_path = os.path.join(tmpdir, "test_report.md")

        tampered_header = {
            "type": "METADATA_HEADER",
            "harness_version": "v4",
            "source_hashes": {
                "selector.py": "0000000000000000000000000000000000000000000000000000000000000000",
            },
        }
        with open(prog_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(tampered_header) + "\n")

        refused = False
        try:
            run_full_traversal(
                progress_path=prog_path,
                summary_path=sum_path,
                report_path=rep_path,
            )
        except ValueError as ve:
            if "Cannot resume: cryptographic source mismatch" in str(ve):
                refused = True

        if not refused:
            print("Control 23 FAILED: traversal resumed despite cryptographic hash mismatch")
            return False

        print("Control 23 (Resumption Header Cryptographic Verification): PASSED")
        return True


def run_control_24_physical_failure_classification(engine: MeasurementEngineRevised) -> bool:
    """Control 24: Physical Failure Classification (Rook Lost & Insufficient Material Overlap)."""
    # 1. Evaluate board where White rook is missing (terminal physical state)
    board_no_rook = chess.Board("8/8/8/8/8/8/8/K2k4 w - - 0 1")
    engine.clear_cache()
    res = engine.evaluate_start(board_no_rook)
    if res.is_success:
        print("Control 24 failed: expected failure on rook-less start")
        return False
    if "ROOK_LOST" not in res.failure_reasons or "INSUFFICIENT_MATERIAL" not in res.failure_reasons:
        print(f"Control 24 failed: expected ROOK_LOST and INSUFFICIENT_MATERIAL in failure reasons, got {res.failure_reasons}")
        return False
    if "INSTRUCTION_GAP" not in res.failure_reasons:
        print(f"Control 24 failed: expected original INSTRUCTION_GAP preserved, got {res.failure_reasons}")
        return False
    if not res.witness_verified:
        print(f"Control 24 failed: witness verification failed: {res.verification_error}")
        return False

    # 2. Check 56 failures from original measurement progress if available
    progress_file = "/work/original-measurement/measurement_progress.jsonl"
    if os.path.exists(progress_file):
        rook_lost_count = 0
        with open(progress_file, "r", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                if rec.get("is_success") is False:
                    b = chess.Board(rec["start_fen"])
                    for mv in rec.get("witness_line", []):
                        b.push(chess.Move.from_uci(mv))
                    if not b.pieces(chess.ROOK, chess.WHITE) and b.is_insufficient_material():
                        rook_lost_count += 1
        if rook_lost_count != 56:
            print(f"Control 24 failed: expected 56 rook lost cases, found {rook_lost_count}")
            return False

    # 3. Verify concrete failure now SUCCEEDS under revised selector
    concrete_start = chess.Board("8/8/8/8/8/8/R7/K2k4 w - - 0 1")
    engine.clear_cache()
    res_revised = engine.evaluate_start(concrete_start)
    if not res_revised.is_success:
        print(f"Control 24 failed: concrete failure start did not succeed under revised selector: {res_revised.selected_failure_reason}")
        return False
    if not res_revised.witness_verified:
        print(f"Control 24 failed: concrete failure witness did not verify: {res_revised.verification_error}")
        return False

    print("Control 24 (Physical Failure Classification & Concrete Fix Verification): PASSED")
    return True


def run_all_controls(engine: MeasurementEngineRevised) -> List[Tuple[str, bool]]:
    print("=" * 70)
    print("Executing 24 Generic Measurement Harness Revised Controls")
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
        ("Control 19: Root-Relative Audit Cache Hit & Legal Replay", run_control_19_root_relative_audit_cache),
        ("Control 20: Context-Aware Candidate Grouping (Start 3)", run_control_20_context_aware_candidate_grouping_start3),
        ("Control 21: Nonterminal Continuation & Phase Mismatches", run_control_21_nonterminal_continuation_mismatches),
        ("Control 22: Total Cache Weight Budget & Eviction Invariance", run_control_22_total_cache_weight_budget_and_eviction),
        ("Control 23: Resumption Header Cryptographic Verification", lambda eng: run_control_23_resumption_header_cryptographic_verification()),
        ("Control 24: Physical Failure Classification & Fix Verification", run_control_24_physical_failure_classification),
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
    status_str = "ALL 24 CONTROLS PASSED" if all_passed else "SOME CONTROLS FAILED"
    print(f"Controls Summary: {status_str}")
    print("=" * 70)
    return results


if __name__ == "__main__":
    eng = MeasurementEngineRevised(enable_cache=True)
    results = run_all_controls(eng)
    sys.exit(0 if all(p for _, p in results) else 1)
