"""Generic Controls for Measurement Harness Verification.

Verifies:
1. Clean success (mating line).
2. Failed White choice among successes (no hiding failures behind winning branches).
3. Cycle detection along search paths.
4. Threefold repetition on both turns across distinct method-memory states.
5. Harmless second occurrence (distinguishing 2 occurrences from 3).
6. Memoization descendant audit event propagation (cached vs uncached comparison).
"""

from __future__ import annotations

import sys
from typing import List

if "/work" not in sys.path:
    sys.path.insert(0, "/work")

import chess
from harness import MeasurementEngine, NodeResult, AuditEvent, StartResult
from selector import MethodState, Candidate, InstructionGapError
import selector


def run_control_1_success(engine: MeasurementEngine) -> bool:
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
    )
    print(f"Control 1 (Clean Success): {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print(f"  Details: success={res.is_success}, longest_line={res.longest_line}, witness={res.witness_line}")
    return passed


def run_control_2_failed_choice_among_successes(engine: MeasurementEngine) -> bool:
    """Control 2: Failed White choice among successes.

    A start must fail if ANY permitted White choice fails, even if another choice mates.
    """
    board = chess.Board("4k3/R7/4K3/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    try:
        # Candidate 1: winning move a7a8 (rule 2.R4)
        c1 = Candidate(
            move=chess.Move.from_uci("a7a8"),
            rule="2.R4",
            next_state=MethodState(phase=2, direction="rank", next_rule="2.R1"),
            is_terminal=True,
        )
        # Candidate 2: non-winning move a7a6 leading to gap
        c2 = Candidate(
            move=chess.Move.from_uci("a7a6"),
            rule="2.R4",
            next_state=MethodState(phase=2, direction="rank", next_rule="2.R1"),
            is_terminal=False,
        )

        def mock_select(b, st=None):
            # If at root position, return BOTH candidates
            if b.fen().startswith("4k3/R7/4K3/8/8/8/8/8"):
                return [c1, c2]
            # For c2 line, simulate an instruction gap failure
            raise InstructionGapError("MockRule", "Synthetic failure on branch 2", b.fen())

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        # Must FAIL because candidate 2 failed!
        passed = (
            res.is_success is False
            and "INSTRUCTION_GAP" in res.failure_reasons
            and len(res.instruction_gaps) >= 1
        )
        print(f"Control 2 (Failed White Choice Among Successes): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_3_cycle_detection(engine: MeasurementEngine) -> bool:
    """Control 3: Cycle detection on search path.

    White and Black oscillate deterministically (branching factor 1).
    Position: Black Ka8, White Kc7, Rook h6. Black forced reply is a8a7.
    When rook oscillates h6 <-> g6, exact (board, state) cycle is detected.
    """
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


def run_control_4_threefold_across_distinct_states(engine: MeasurementEngine) -> bool:
    """Control 4: Threefold repetition across distinct method states.

    Verifies that repetition checks actual board history rather than method memory.
    The exact board occurs 3 times with different method states on White's turn.
    """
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
            # Distinct method state on each return
            new_st = MethodState(phase=1, next_rule=f"State_Var_{turn_counter}")
            return [Candidate(move=mv, rule="MockRep", next_state=new_st)]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is False
            and "THREEFOLD_REPETITION" in res.failure_reasons
        )
        print(f"Control 4 (Threefold Across Distinct States): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_5_harmless_second_occurrence(engine: MeasurementEngine) -> bool:
    """Control 5: Harmless second occurrence.

    A board position repeats once (count = 2) on the path across distinct states,
    does NOT repeat a third time, and then proceeds to checkmate. The harness must NOT fail on count 2.
    """
    board = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")
    engine.clear_cache()

    original_select = selector.select_candidates
    white_turn = 0

    try:
        def mock_select(b, st=None):
            nonlocal white_turn
            white_turn += 1
            if white_turn == 1:
                # Move 1: Rook h6 -> g6 (Black forced reply a8a7)
                st_next = MethodState(phase=1, next_rule="Turn_2")
                return [Candidate(move=chess.Move.from_uci("h6g6"), rule="MockDetour", next_state=st_next)]
            elif white_turn == 2:
                # Move 2: Rook g6 -> h6 (Black forced reply a7a8, reaching board for 2nd time with State Turn_3)
                st_next = MethodState(phase=1, next_rule="Turn_3")
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="MockReturn", next_state=st_next)]
            else:
                # Move 3: On second occurrence of board, deliver checkmate h6a6#
                return [Candidate(move=chess.Move.from_uci("h6a6"), rule="2.R4", next_state=st, is_terminal=True)]

        selector.select_candidates = mock_select

        res = engine.evaluate_start(board)
        passed = (
            res.is_success is True
            and "THREEFOLD_REPETITION" not in res.failure_reasons
            and res.longest_line == 3
        )
        print(f"Control 5 (Harmless Second Occurrence): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: success={res.is_success}, failure_reasons={res.failure_reasons}, longest_line={res.longest_line}")
        return passed

    finally:
        selector.select_candidates = original_select


def run_control_6_memoization_audit_propagation(engine: MeasurementEngine) -> bool:
    """Control 6: Memoization descendant audit event propagation.

    Root 1 evaluates Sub-node A containing descendant audit event (DEEP RED mismatch).
    Sub-node A is cached.
    Root 2 reaches Sub-node A from a different path and reuses it from cache.
    Compare Root 2 cached vs Root 2 uncached:
    Must produce identical outcome, identical longest line, and identical audit events.
    """
    # Sub-node A: White Kc7, Rh6, Black Ka8 ('k7/2K5/7R/8/8/8/8/8 w - - 0 1')
    # White plays h6a6# under rule 2.R1 (which delivers checkmate, triggering DEEP RED!)
    # Root 1 starts at Sub-node A.
    # Root 2 starts at '8/k1K5/6R1/8/8/8/8/8 w - - 0 1' (Black Ka7, White Kc7, Rook g6).
    # From Root 2: White plays g6h6. Black forced reply is a7a8, reaching Sub-node A!

    board1 = chess.Board("k7/2K5/7R/8/8/8/8/8 w - - 0 1")  # Sub-node A
    board2 = chess.Board("8/k1K5/6R1/8/8/8/8/8 w - - 0 1")  # Root 2

    original_select = selector.select_candidates
    try:
        def mock_select(b, st=None):
            # If on Sub-node A (Ka8, Kc7, Rh6): play h6a6# under rule 2.R1 (triggers DEEP RED!)
            if b.pieces(chess.ROOK, chess.WHITE) == {chess.H6} and b.pieces(chess.KING, chess.BLACK) == {chess.A8}:
                return [Candidate(move=chess.Move.from_uci("h6a6"), rule="2.R1", next_state=st, is_terminal=False)]
            # If on Root 2 (Ka7, Kc7, Rg6): play g6h6
            elif b.pieces(chess.ROOK, chess.WHITE) == {chess.G6}:
                return [Candidate(move=chess.Move.from_uci("g6h6"), rule="2.R1", next_state=st, is_terminal=False)]
            return original_select(b, st)

        selector.select_candidates = mock_select

        # Run 1: Evaluate Root 1 (populates cache for Sub-node A)
        engine.clear_cache()
        engine.enable_cache = True
        res1 = engine.evaluate_start(board1)

        # Run 2: Evaluate Root 2 with cache ENABLED (should hit cache on Sub-node A)
        res2_cached = engine.evaluate_start(board2)
        hits = engine.cache_hits

        # Run 3: Evaluate Root 2 with cache DISABLED (fresh evaluation)
        engine.clear_cache()
        engine.enable_cache = False
        res2_uncached = engine.evaluate_start(board2)

        passed = (
            res2_cached.is_success == res2_uncached.is_success
            and res2_cached.longest_line == res2_uncached.longest_line
            and len(res2_cached.deep_red_mismatches) == len(res2_uncached.deep_red_mismatches)
            and len(res2_cached.deep_red_mismatches) >= 1
            and hits > 0  # Confirms cache hit occurred!
        )
        print(f"Control 6 (Memoization Audit Propagation): {'PASSED' if passed else 'FAILED'}")
        if not passed:
            print(f"  Details: cached_success={res2_cached.is_success}, uncached_success={res2_uncached.is_success}")
            print(f"           cached_dr={len(res2_cached.deep_red_mismatches)}, uncached_dr={len(res2_uncached.deep_red_mismatches)}")
            print(f"           cache_hits={hits}")
        return passed

    finally:
        selector.select_candidates = original_select
        engine.enable_cache = True


def run_all_controls(engine: MeasurementEngine) -> List[Tuple[str, bool]]:
    print("=" * 70)
    print("Executing 6 Generic Measurement Harness Controls")
    print("=" * 70)

    controls = [
        ("Control 1: Clean Success (Mating Line)", run_control_1_success),
        ("Control 2: Failed White Choice Among Successes", run_control_2_failed_choice_among_successes),
        ("Control 3: Cycle Detection", run_control_3_cycle_detection),
        ("Control 4: Threefold Repetition Across Distinct States", run_control_4_threefold_across_distinct_states),
        ("Control 5: Harmless Second Occurrence", run_control_5_harmless_second_occurrence),
        ("Control 6: Memoization Descendant Audit Propagation", run_control_6_memoization_audit_propagation),
    ]

    results = []
    all_passed = True
    for name, fn in controls:
        passed = fn(engine)
        results.append((name, passed))
        if not passed:
            all_passed = False

    print("=" * 70)
    status_str = "ALL 6 CONTROLS PASSED" if all_passed else "SOME CONTROLS FAILED"
    print(f"Controls Summary: {status_str}")
    print("=" * 70)
    return results


if __name__ == "__main__":
    eng = MeasurementEngine(enable_cache=True)
    run_all_controls(eng)
