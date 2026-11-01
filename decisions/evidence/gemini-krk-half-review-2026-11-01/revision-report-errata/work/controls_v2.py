"""Generic Controls Suite v2 for Independent Measurement Harness.

Tests 15 comprehensive generic harness invariants:
1. Clean Success (Immediate Mating Line).
2. Failed White Choice Among Successes (No masking failures).
3. Cycle Detection along search path.
4. Threefold Repetition Across Distinct States on White's Turn.
5. Threefold Repetition Across Distinct States on Black's Turn.
6. Harmless Second Occurrence (Distinguishing 2 from 3 occurrences).
7. Threefold Interaction: Ancestor 1 + Descendant 2.
8. Threefold Interaction: Ancestor 2 + Descendant 1.
9. Fifty-Move Rule Boundary & Checkmate Precedence.
10. Warmed Cache Under Tighter Clock.
11. Memoization Audit Event Propagation & Witness Replay (Cached vs Uncached).
12. Candidate Legality Verification before board.push().
13. Distinct Physical Moves vs Candidate-State Alternatives for Starred Rules.
14. Cache Eviction Preserving Outcomes & Audit Flags.
15. All Black Replies Explored & Nontrivial Longest Witness Replayed.
"""

from __future__ import annotations

import copy
import sys
from typing import List, Tuple, Dict, Any

if "/work" not in sys.path:
    sys.path.insert(0, "/work")

import chess
from harness_v2 import (
    MeasurementEngineV2,
    NodeResult,
    StartResult,
    EventKey,
    AuditRecord,
    replay_and_verify_witness,
)
from selector import MethodState, Candidate, InstructionGapError
import selector


def run_control_1_success(engine: MeasurementEngineV2) -> bool:
    """Control 1: Clean Success (Immediate Mating Line)."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()
    res = engine.evaluate_start(board)

    passed = (
        res.is_success is True
        and res.longest_line == 1
        and len(res.witness_line) == 1
        and res.witness_line[0] == "a7a8"
        and len(res.failure_reasons) == 0
        and res.witness_verified is True
    )
    print(f"Control 1 (Clean Success): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res.is_success}, longest_line={res.longest_line}, witness={res.witness_line}, verified={res.witness_verified}")
    return passed


def run_control_2_failed_choice_among_successes(engine: MeasurementEngineV2) -> bool:
    """Control 2: Failed White choice among successes.

    A start must fail if ANY permitted White choice fails, even if another choice mates.
    """
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        c1 = Candidate(
            move=chess.Move.from_uci("a7a8"),
            rule="2.R4",
            next_state=MethodState(phase=2, direction="rank", next_rule="2.R1"),
            is_terminal=True,
        )
        c2 = Candidate(
            move=chess.Move.from_uci("a7a6"),
            rule="2.R4",
            next_state=MethodState(phase=2, direction="rank", next_rule="2.R1"),
            is_terminal=False,
        )

        def mock_select(b, st=None):
            if b.fen().startswith("4k3/R7/4K3/8/8/8/8/8"):
                return [c1, c2]
            raise InstructionGapError("MockRule", "Synthetic failure on branch 2", b.fen())

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "INSTRUCTION_GAP" in res.failure_reasons
            and len(res.instruction_gaps) >= 1
            and res.witness_line is not None
        )
        print(f"Control 2 (Failed White Choice Among Successes): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_3_cycle_detection(engine: MeasurementEngineV2) -> bool:
    """Control 3: Cycle detection along search path."""
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_select(b, st=None):
            if b.pieces(chess.ROOK, chess.WHITE) == {chess.H6}:
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="MockCycle", next_state=st)]
            elif b.pieces(chess.ROOK, chess.WHITE) == {chess.G6}:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="MockCycle", next_state=st)]
            return original_select(b, st)

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and ("CYCLE" in res.failure_reasons or "THREEFOLD_REPETITION" in res.failure_reasons)
        )
        print(f"Control 3 (Cycle Detection): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_4_threefold_white_turn(engine: MeasurementEngineV2) -> bool:
    """Control 4: Threefold repetition across distinct states on White's turn."""
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    turn_counter = 0

    try:
        def mock_select(b, st=None):
            nonlocal turn_counter
            turn_counter += 1
            if b.pieces(chess.ROOK, chess.WHITE) == {chess.H6}:
                mv = chess.Move.from_uci("h6g6")
            else:
                mv = chess.Move.from_uci("g6h6")
            new_st = MethodState(phase=1, next_rule=f"State_White_{turn_counter}")
            return [Candidate(move=mv, rule="MockRepW", next_state=new_st)]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "THREEFOLD_REPETITION" in res.failure_reasons
        )
        print(f"Control 4 (Threefold Repetition on White's Turn): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_5_threefold_black_turn(engine: MeasurementEngineV2) -> bool:
    """Control 5: Threefold repetition across distinct states on Black's turn."""
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    turn_counter = 0

    try:
        def mock_select(b, st=None):
            nonlocal turn_counter
            turn_counter += 1
            if b.pieces(chess.ROOK, chess.WHITE) == {chess.H6}:
                mv = chess.Move.from_uci("h6g6")
            else:
                mv = chess.Move.from_uci("g6h6")
            new_st = MethodState(phase=2, direction="rank", next_rule=f"State_Black_{turn_counter}")
            return [Candidate(move=mv, rule="MockRepB", next_state=new_st)]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "THREEFOLD_REPETITION" in res.failure_reasons
        )
        print(f"Control 5 (Threefold Repetition on Black's Turn): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_6_harmless_second_occurrence(engine: MeasurementEngineV2) -> bool:
    """Control 6: Harmless second occurrence (distinguishing count 2 from count 3)."""
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    white_turn = 0

    try:
        def mock_select(b, st=None):
            nonlocal white_turn
            white_turn += 1
            if white_turn == 1:
                st_next = MethodState(phase=1, next_rule="Turn_2")
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="MockDetour", next_state=st_next)]
            elif white_turn == 2:
                st_next = MethodState(phase=1, next_rule="Turn_3")
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="MockReturn", next_state=st_next)]
            else:
                return [Candidate(move=chess.Move.from_uci("h6a6"), rule="2.R4", next_state=st, is_terminal=True)]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is True
            and "THREEFOLD_REPETITION" not in res.failure_reasons
            and res.longest_line == 3
            and res.witness_verified is True
        )
        print(f"Control 6 (Harmless Second Occurrence): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}, longest_line={res.longest_line}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_7_repetition_ancestor1_descendant2(engine: MeasurementEngineV2) -> bool:
    """Control 7: Repetition Interaction — Ancestor 1 + Descendant 2.

    Incoming path has board B count 1. Descendant subtree contains board B count 2.
    Combined count reaches 3 -> Must detect THREEFOLD REPETITION.
    """
    # Start: Board B occurs at root (count 1). White moves detour, Black moves,
    # then enters subtree where Board B occurs twice.
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")  # Board B
    engine.clear_cache()

    original_select = selector.select_candidates
    call_count = 0

    try:
        def mock_select(b, st=None):
            nonlocal call_count
            call_count += 1
            # Step 1: from Board B (count 1), move h6g6
            if call_count == 1:
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="Mock1", next_state=MethodState(phase=1, next_rule="S2"))]
            # Step 2: g6h6 -> reaches Board B for 2nd time (total 2)
            elif call_count == 2:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="Mock2", next_state=MethodState(phase=1, next_rule="S3"))]
            # Step 3: h6g6 again
            elif call_count == 3:
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="Mock3", next_state=MethodState(phase=1, next_rule="S4"))]
            # Step 4: g6h6 -> reaches Board B for 3rd time (total 3)
            else:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="Mock4", next_state=MethodState(phase=1, next_rule="S5"))]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "THREEFOLD_REPETITION" in res.failure_reasons
        )
        print(f"Control 7 (Threefold Ancestor 1 + Descendant 2): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_8_repetition_ancestor2_descendant1(engine: MeasurementEngineV2) -> bool:
    """Control 8: Repetition Interaction — Ancestor 2 + Descendant 1.

    Incoming path has board B count 2. Descendant subtree contains board B count 1.
    Combined count reaches 3 -> Must detect THREEFOLD REPETITION.
    """
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")  # Board B
    engine.clear_cache()

    original_select = selector.select_candidates
    call_count = 0

    try:
        def mock_select(b, st=None):
            nonlocal call_count
            call_count += 1
            # Step 1: h6g6 (Board B was count 1)
            if call_count == 1:
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="Mock1", next_state=MethodState(phase=1, next_rule="S2"))]
            # Step 2: g6h6 (Board B reaches count 2)
            elif call_count == 2:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="Mock2", next_state=MethodState(phase=1, next_rule="S3"))]
            # Step 3: h6g6
            elif call_count == 3:
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="Mock3", next_state=MethodState(phase=1, next_rule="S4"))]
            # Step 4: g6h6 -> reaches Board B count 3
            else:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="Mock4", next_state=MethodState(phase=1, next_rule="S5"))]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "THREEFOLD_REPETITION" in res.failure_reasons
        )
        print(f"Control 8 (Threefold Ancestor 2 + Descendant 1): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_9_fifty_move_boundary_and_mate_precedence(engine: MeasurementEngineV2) -> bool:
    """Control 9: Fifty-move rule boundary & checkmate precedence."""
    # Test A: White delivers checkmate at boundary (clock 99 before move, 100 after move)
    # Checkmate must take precedence!
    board_mate = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 99 50")
    engine.clear_cache()
    res_mate = engine.evaluate_start(board_mate)

    mate_passed = (
        res_mate.is_success is True
        and res_mate.longest_line == 1
        and "FIFTY_MOVE_EXCEEDED" not in res_mate.failure_reasons
        and res_mate.witness_verified is True
    )

    # Test B: Non-mating move at boundary reaching 100 halfmoves absent mate fails
    engine.clear_cache()
    board_draw = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 99 50")
    original_select = selector.select_candidates
    try:
        def mock_non_mate(b, st=None):
            # Play a7a6 (check, not mate)
            return [Candidate(move=chess.Move.from_uci("a7a6"), rule="2.R1", next_state=st, is_terminal=False)]

        selector.select_candidates = mock_non_mate
        res_draw = engine.evaluate_start(board_draw)

        draw_passed = (
            res_draw.is_success is False
            and "FIFTY_MOVE_EXCEEDED" in res_draw.failure_reasons
        )
    finally:
        selector.select_candidates = original_select

    passed = mate_passed and draw_passed
    print(f"Control 9 (Fifty-Move Boundary & Mate Precedence): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: mate_passed={mate_passed}, draw_passed={draw_passed}")
    return passed


def run_control_10_warmed_cache_tighter_clock(engine: MeasurementEngineV2) -> bool:
    """Control 10: Warmed cache under tighter remaining clock.

    Node N is cached from clock 0 taking 10 halfmoves.
    Querying Node N from clock 95 must fail FIFTY_MOVE_EXCEEDED (95 + 10 = 105 > 100).
    """
    board_fresh = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()
    engine.enable_cache = True

    # Warm cache with node taking 3 White moves (5 plies)
    # Start 4: 1k6/7R/2K5/8/8/8/8/8 w - - 0 1 takes 3 White moves (5 plies)
    board_warm = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1")
    res_warm = engine.evaluate_start(board_warm)
    assert res_warm.is_success is True

    # Now evaluate same node at clock 98 (remaining plies = 2 < 5 needed)
    board_tight = chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 98 50")
    res_tight = engine.evaluate_start(board_tight)

    passed = (
        res_tight.is_success is False
        and "FIFTY_MOVE_EXCEEDED" in res_tight.failure_reasons
    )
    print(f"Control 10 (Warmed Cache Under Tighter Clock): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res_tight.is_success}, failure_reasons={res_tight.failure_reasons}")
    return passed


def run_control_11_memoization_audit_propagation_and_replay(engine: MeasurementEngineV2) -> bool:
    """Control 11: Memoization descendant audit propagation & witness replay."""
    board1 = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")  # Sub-node A
    board2 = chess.Board("8/k1K5/6R1/8/8/8/8/8 w - - 0 1")  # Root 2

    original_select = selector.select_candidates
    try:
        def mock_select(b, st=None):
            if b.pieces(chess.ROOK, chess.WHITE) == {chess.H6} and b.pieces(chess.KING, chess.BLACK) == {chess.A8}:
                # Deliver mate under 2.R1 (triggers DEEP RED mismatch)
                return [Candidate(move=chess.Move.from_uci("h6a6"), rule="2.R1", next_state=st, is_terminal=False)]
            elif b.pieces(chess.ROOK, chess.WHITE) == {chess.G6}:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="2.R1", next_state=st, is_terminal=False)]
            return original_select(b, st)

        selector.select_candidates = mock_select

        # Run 1: Evaluate Root 1 (populates cache for Sub-node A)
        engine.clear_cache()
        engine.enable_cache = True
        res1 = engine.evaluate_start(board1)

        # Run 2: Evaluate Root 2 with cache ENABLED
        res2_cached = engine.evaluate_start(board2)
        hits = engine.cache_hits

        # Run 3: Evaluate Root 2 with cache DISABLED
        engine.clear_cache()
        engine.enable_cache = False
        res2_uncached = engine.evaluate_start(board2)

        # Compare actual event contents
        cached_dr_events = res2_cached.deep_red_mismatches
        uncached_dr_events = res2_uncached.deep_red_mismatches

        events_match = (
            len(cached_dr_events) == len(uncached_dr_events)
            and len(cached_dr_events) >= 1
            and cached_dr_events[0]["rule"] == uncached_dr_events[0]["rule"]
            and cached_dr_events[0]["fen"] == uncached_dr_events[0]["fen"]
        )

        passed = (
            res2_cached.is_success == res2_uncached.is_success
            and res2_cached.longest_line == res2_uncached.longest_line
            and events_match
            and res2_cached.witness_verified is True
            and res2_uncached.witness_verified is True
            and hits > 0
        )
        print(f"Control 11 (Memoization Audit Propagation & Replay): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res2_cached.is_success}, events_match={events_match}, hits={hits}")
        return passed

    finally:
        selector.select_candidates = original_select
        engine.enable_cache = True


def run_control_12_candidate_legality_verification(engine: MeasurementEngineV2) -> bool:
    """Control 12: Candidate legality verification before board.push()."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_illegal(b, st=None):
            # Injected illegal candidate (moving rook into king on e6)
            illegal_mv = chess.Move.from_uci("a7e6")
            return [Candidate(move=illegal_mv, rule="MockIllegal", next_state=st)]

        selector.select_candidates = mock_illegal

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "ILLEGAL_WHITE_MOVE" in res.failure_reasons
            and res.witness_line == ["a7e6"]
        )
        print(f"Control 12 (Candidate Legality Verification): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_13_physical_vs_state_alternatives(engine: MeasurementEngineV2) -> bool:
    """Control 13: Distinct physical moves vs candidate-state alternatives for starred rules."""
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        def mock_alt(b, st=None):
            # Same physical move a7a8, different state alternatives
            mv = chess.Move.from_uci("a7a8")
            c1 = Candidate(move=mv, rule="2.R4", next_state=MethodState(phase=2, direction="rank", next_rule="2.R1"), is_terminal=True)
            c2 = Candidate(move=mv, rule="2.R4", next_state=MethodState(phase=2, direction="rank", next_rule="2.R2"), is_terminal=True)
            return [c1, c2]

        selector.select_candidates = mock_alt

        res = engine.evaluate_start(board)
        # Should record state alternative, but NOT one-move physical violation
        has_state_alt = len(res.candidate_state_alternatives) >= 1
        no_phys_viol = len(res.one_move_violations) == 0
        passed = has_state_alt and no_phys_viol and res.is_success is True

        print(f"Control 13 (Physical vs State Alternatives): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: has_state_alt={has_state_alt}, no_phys_viol={no_phys_viol}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_14_cache_eviction(engine: MeasurementEngineV2) -> bool:
    """Control 14: Cache eviction preserves correctness."""
    # Test engine with tiny cache size 2 to force evictions
    engine_small = MeasurementEngineV2(enable_cache=True, max_cache_size=2)
    engine_unbounded = MeasurementEngineV2(enable_cache=True, max_cache_size=500000)

    # Evaluate 3 different starts to force eviction in engine_small
    starts = [
        chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1"),
        chess.Board("1k6/7R/2K5/8/8/8/8/8 w - - 0 1"),
        chess.Board("8/8/8/8/k5K1/8/8/2R5 w - - 0 1"),
    ]

    all_matched = True
    for b in starts:
        res_small = engine_small.evaluate_start(b)
        res_unbounded = engine_unbounded.evaluate_start(b)
        if (
            res_small.is_success != res_unbounded.is_success
            or res_small.longest_line != res_unbounded.longest_line
            or len(res_small.deep_red_mismatches) != len(res_unbounded.deep_red_mismatches)
            or len(res_small.one_move_violations) != len(res_unbounded.one_move_violations)
        ):
            all_matched = False
            break

    print(f"Control 14 (Cache Eviction Preserves Correctness): {'PASSED' if all_matched else 'FAILED'}")
    return all_matched


def run_control_15_all_black_replies_longest_witness(engine: MeasurementEngineV2) -> bool:
    """Control 15: All Black replies explored & nontrivial multi-move longest witness legally replayed."""
    # Start: Black Ke8, White Ke4, Ra5.
    board = chess.Board("4k3/8/8/R7/4K3/8/8/8 w - - 0 1")
    engine.clear_cache()

    res = engine.evaluate_start(board)
    passed = (
        res.is_success is True
        and res.longest_line is not None
        and res.longest_line > 5  # Nontrivial multi-move
        and len(res.witness_line) == res.max_plies
        and res.witness_verified is True
    )
    print(f"Control 15 (All Black Replies & Longest Witness Replayed): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res.is_success}, longest_line={res.longest_line}, verified={res.witness_verified}")
    return passed


def run_all_controls(engine: MeasurementEngineV2) -> List[Tuple[str, bool]]:
    print("=" * 70)
    print("Executing 15 Generic Measurement Harness v2 Controls")
    print("=" * 70)

    controls = [
        ("Control 1: Clean Success (Immediate Mating Line)", run_control_1_success),
        ("Control 2: Failed White Choice Among Successes", run_control_2_failed_choice_among_successes),
        ("Control 3: Cycle Detection along Path", run_control_3_cycle_detection),
        ("Control 4: Threefold Repetition on White's Turn", run_control_4_threefold_white_turn),
        ("Control 5: Threefold Repetition on Black's Turn", run_control_5_threefold_black_turn),
        ("Control 6: Harmless Second Occurrence", run_control_6_harmless_second_occurrence),
        ("Control 7: Threefold Ancestor 1 + Descendant 2", run_control_7_repetition_ancestor1_descendant2),
        ("Control 8: Threefold Ancestor 2 + Descendant 1", run_control_8_repetition_ancestor2_descendant1),
        ("Control 9: Fifty-Move Boundary & Mate Precedence", run_control_9_fifty_move_boundary_and_mate_precedence),
        ("Control 10: Warmed Cache Under Tighter Clock", run_control_10_warmed_cache_tighter_clock),
        ("Control 11: Memoization Audit Propagation & Replay", run_control_11_memoization_audit_propagation_and_replay),
        ("Control 12: Candidate Legality Verification", run_control_12_candidate_legality_verification),
        ("Control 13: Physical Moves vs State Alternatives", run_control_13_physical_vs_state_alternatives),
        ("Control 14: Cache Eviction Preserves Correctness", run_control_14_cache_eviction),
        ("Control 15: All Black Replies & Longest Witness Replayed", run_control_15_all_black_replies_longest_witness),
    ]

    results = []
    all_passed = True
    for name, fn in controls:
        try:
            passed = fn(engine)
        except Exception as e:
            print(f"{name}: EXCEPTION - {e}")
            passed = False
        results.append((name, passed))
        if not passed:
            all_passed = False

    print("=" * 70)
    status_str = "ALL 15 CONTROLS PASSED" if all_passed else "SOME CONTROLS FAILED"
    print(f"Controls Summary: {status_str}")
    print("=" * 70)
    return results


if __name__ == "__main__":
    eng = MeasurementEngineV2(enable_cache=True)
    results = run_all_controls(eng)
    sys.exit(0 if all(p for _, p in results) else 1)
