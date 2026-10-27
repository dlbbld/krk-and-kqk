#!/usr/bin/env python3
"""Control suite for verifying `/work/measurement/harness.py`.

Tests the measurement harness (not the method) on:
  1. Universal success across tied choices and Black replies.
  2. A failing tied choice (stalemate / queen loss on one branch not hidden by a winning branch).
  3. A second board occurrence across distinct MethodStates on both turns that then
     proceeds to checkmate (verifying 2nd occurrence != claimable threefold repetition).
  4. A claimable threefold repetition (3rd occurrence) on White's turn across distinct MethodStates.
  5. A claimable threefold repetition (3rd occurrence) on Black's turn across distinct MethodStates.
  6. Detection of DEEP RED continuation mismatch, one-move (*) claim violation, and instruction gap.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List

_MEASUREMENT_DIR = os.path.dirname(os.path.abspath(__file__))
_WORK_DIR = os.path.dirname(_MEASUREMENT_DIR)
if _WORK_DIR not in sys.path:
    sys.path.insert(0, _WORK_DIR)
if _MEASUREMENT_DIR not in sys.path:
    sys.path.insert(0, _MEASUREMENT_DIR)

import chess  # type: ignore
import kqk  # type: ignore
import harness  # type: ignore


def control_1_universal_success() -> Dict[str, Any]:
    """Verify harness on real KQK starts (`ZA1` tied mates and `ZB2->ZB5` 4-move mate)."""
    ev = harness.ExhaustiveEvaluator()
    b1 = chess.Board("k1K5/8/8/4Q3/8/8/8/8 w - - 0 1")
    s1 = ev.evaluate_start(b1)
    assert s1.success is True, f"Expected s1.success=True, got {s1}"
    assert s1.longest_mating_moves == 1

    b2 = chess.Board("k2K4/2Q5/8/8/8/8/8/8 w - - 0 1")
    s2 = ev.evaluate_start(b2)
    assert s2.success is True, f"Expected s2.success=True, got {s2}"
    assert s2.longest_mating_moves == 4

    return {
        "control": "control_1_universal_success",
        "passed": True,
        "s1_longest_moves": s1.longest_mating_moves,
        "s2_longest_moves": s2.longest_mating_moves,
    }


def control_2_failing_tied_choice() -> Dict[str, Any]:
    """Verify that a failing branch among tied candidates causes the start to fail
    (cannot be hidden by a winning branch)."""
    fen = "k2K4/2Q5/8/8/8/8/8/8 w - - 0 1"

    def custom_selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        real_res = kqk.select_candidates(board, state, raise_on_gap=False)
        if board.fen() == fen and state.mode == "initial":
            # Inject a second tied candidate `c7b6` (Qb6, which stalemates Ka8!) alongside Qc6+
            bad_move = chess.Move.from_uci("c7b6")
            bad_cand = kqk.make_candidate(
                board,
                bad_move,
                "ZB2",
                "ZERO_B",
                "Then after any Black move, continue with ZB3.",
                "continue_rule",
                "ZB3",
                "a8",
            )
            real_res.candidates = list(real_res.candidates) + [bad_cand]
        return real_res

    ev = harness.ExhaustiveEvaluator(selector_fn=custom_selector)
    summary = ev.evaluate_start(chess.Board(fen))
    assert summary.success is False, "Expected start to fail when one tied branch stalemates."
    assert "stalemate" in summary.failure_types
    assert len(summary.deep_red_mismatches) >= 1  # stalemate under non-terminal continuation

    return {
        "control": "control_2_failing_tied_choice",
        "passed": True,
        "failure_types": sorted(summary.failure_types),
        "witness": summary.failure_witness,
    }


def control_3_second_occurrence_continues_to_mate() -> Dict[str, Any]:
    """Verify that a 2nd board occurrence across distinct MethodStates on BOTH White and
    Black turns is NOT treated as a threefold repetition, and succeeds if it then mates.

    Start: `k7/2K5/8/1Q6/8/8/8/8 w - - 0 1` (BK on a8, WK on c7, WQ on b5).
    With WQ on b5, Black's king is strictly confined to {a8, a7} (only 1 legal move per turn).
      - In state 'initial': White plays `1. Kd7` (`c7d7`). Black must play `1... Ka7`.
      - In state `STEP_1`: White plays `2. Kc7` (`d7c7`). Black must play `2... Ka8`.
        Now `k7/2K5/8/1Q6/8/8/8/8 w` occurs for the SECOND time on White's turn (in `STEP_2`).
      - In state `STEP_2`: White plays `3. Kd7` (`c7d7`).
        Now `k7/3K4/8/1Q6/8/8/8/8 b` occurs for the SECOND time on Black's turn!
        Black must play `3... Ka7`, reaching `8/k2K4/8/1Q6/8/8/8/8 w` for the SECOND time.
      - In state `STEP_3`: White plays `4. Kc6` (`d7c6`, guarding b7). Black must play `4... Ka8`.
      - In state `STEP_4`: White plays `5. Qb7#` (`b5b7`, checkmate!).
    Every board position occurred at most TWICE on White's turn and TWICE on Black's turn!
    """
    start_board = chess.Board("k7/2K5/8/1Q6/8/8/8/8 w - - 0 1")

    def custom_selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        if state.mode == "initial":
            m = chess.Move.from_uci("c7d7")
            c = kqk.make_candidate(
                board, m, "M1", "FIVE", "continue STEP_1", "continue_rule", "STEP_1"
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
            )
        if state.target_rule == "STEP_1":
            m = chess.Move.from_uci("d7c7")
            c = kqk.make_candidate(
                board, m, "M1", "FIVE", "continue STEP_2", "continue_rule", "STEP_2"
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
            )
        if state.target_rule == "STEP_2":
            m = chess.Move.from_uci("c7d7")
            c = kqk.make_candidate(
                board, m, "M1", "FIVE", "continue STEP_3", "continue_rule", "STEP_3"
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
            )
        if state.target_rule == "STEP_3":
            m = chess.Move.from_uci("d7c6")
            c = kqk.make_candidate(
                board, m, "M1", "FIVE", "continue STEP_4", "continue_rule", "STEP_4"
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
            )
        if state.target_rule == "STEP_4":
            m = chess.Move.from_uci("b5b7")
            c = kqk.make_candidate(
                board, m, "M2", "FIVE", "This is mate.", "terminal", None
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M2", False, None, False, None, None, [c], [], None
            )
        raise AssertionError(f"Unexpected state: {state}")

    ev = harness.ExhaustiveEvaluator(selector_fn=custom_selector)
    summary = ev.evaluate_start(start_board)
    assert summary.second_occurrence_seen is True, "Expected second_occurrence_seen=True"
    assert summary.success is True, f"Expected 2nd occurrence to continue to mate, got {summary}"
    assert summary.longest_mating_moves == 5

    return {
        "control": "control_3_second_occurrence_continues_to_mate",
        "passed": True,
        "second_occurrence_seen": summary.second_occurrence_seen,
        "longest_mating_moves": summary.longest_mating_moves,
    }


def control_4_threefold_repetition_white_turn() -> Dict[str, Any]:
    """Verify that a 3rd occurrence of a White-to-move board position across distinct
    MethodStates is caught as `threefold_repetition_white_turn`."""
    start_board = chess.Board("k1K5/8/8/4Q3/8/8/8/8 w - - 0 1")

    def custom_selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        # Even steps: e5 -> e4+; Odd steps: e4 -> e5; with distinct MethodState target_rule
        step_idx = 0 if state.mode == "initial" else int(state.target_rule.split("_")[1])
        next_rule = f"STEP_{step_idx + 1}"
        uci = "e5e4" if (step_idx % 2 == 0) else "e4e5"
        m = chess.Move.from_uci(uci)
        c = kqk.make_candidate(
            board, m, "B1", "ONE", f"continue {next_rule}", "continue_rule", next_rule
        )
        return kqk.SelectionResult(
            board.fen(), state, "ONE", "B1", False, None, False, None, None, [c], [], None
        )

    ev = harness.ExhaustiveEvaluator(selector_fn=custom_selector)
    summary = ev.evaluate_start(start_board)
    assert summary.success is False
    assert "threefold_repetition_white_turn" in summary.failure_types
    assert summary.failure_witness is not None
    assert summary.failure_witness["occurrence_count"] == 3

    return {
        "control": "control_4_threefold_repetition_white_turn",
        "passed": True,
        "failure_types": sorted(summary.failure_types),
        "witness_occurrence_count": summary.failure_witness["occurrence_count"],
    }


def control_5_threefold_repetition_black_turn() -> Dict[str, Any]:
    """Verify that a 3rd occurrence on Black's turn (before White's turn reaches 3 occurrences)
    is caught as `threefold_repetition_black_turn`.

    How can a Black-to-move position occur 3 times while every White-to-move position has
    occurred at most twice?
      - Start at `k1K5/8/4Q3/8/8/8/8/8 w - - 0 1` (WQ on e6, which does NOT reach e4 in 0 moves).
      - Move 1 (from e6): White plays `1. Qe4+` -> Black-to-move position X (`k1K5/.../4Q3/... b`)
        occurs for the 1st time! Black must play `1... Ka7`.
      - Move 2 (from e4, BK on a7): White plays `2. Qe5` -> Black plays `2... Ka8` (reaching WQ on e5, BK on a8).
      - Move 3 (from e5, BK on a8): White plays `3. Qe4+` -> Black-to-move position X (`k1K5/.../4Q3/... b`)
        occurs for the 2nd time! Black must play `3... Ka7`.
      - Move 4 (from e4, BK on a7): White plays `4. Qd4` -> Black plays `4... Ka8` (reaching WQ on d4, BK on a8 — a NEW White-to-move position!).
      - Move 5 (from d4, BK on a8): White plays `5. Qe4+` -> Black-to-move position X (`k1K5/.../4Q3/... b`)
        occurs for the 3RD TIME on Black's turn, even though no White-to-move position occurred 3 times!
    """
    start_board = chess.Board("k1K5/8/4Q3/8/8/8/8/8 w - - 0 1")
    script = {
        "initial": ("e6e4", "S1"),
        "S1": ("e4e5", "S2"),
        "S2": ("e5e4", "S3"),
        "S3": ("e4d4", "S4"),
        "S4": ("d4e4", "S5"),
    }

    def custom_selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        key = "initial" if state.mode == "initial" else (state.target_rule or "")
        uci, next_rule = script[key]
        m = chess.Move.from_uci(uci)
        c = kqk.make_candidate(
            board, m, "B1", "ONE", f"continue {next_rule}", "continue_rule", next_rule
        )
        return kqk.SelectionResult(
            board.fen(), state, "ONE", "B1", False, None, False, None, None, [c], [], None
        )

    ev = harness.ExhaustiveEvaluator(selector_fn=custom_selector)
    summary = ev.evaluate_start(start_board)
    assert summary.success is False
    assert "threefold_repetition_black_turn" in summary.failure_types
    assert summary.failure_witness is not None
    assert summary.failure_witness["occurrence_count"] == 3

    return {
        "control": "control_5_threefold_repetition_black_turn",
        "passed": True,
        "failure_types": sorted(summary.failure_types),
        "witness_occurrence_count": summary.failure_witness["occurrence_count"],
    }


def control_6_deep_red_one_move_and_gap() -> Dict[str, Any]:
    """Verify harness detection of DEEP RED continuation mismatch, one-move (*) violation,
    and instruction gap."""
    fen = "k1K5/8/8/4Q3/8/8/8/8 w - - 0 1"

    # 6a. DEEP RED + One-Move (*) violation on a winning move:
    def selector_dr_and_star(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        m1 = chess.Move.from_uci("e5b8")
        m2 = chess.Move.from_uci("e5a5")
        # Pretend rule L1 (marked *) selected two mating moves with non-terminal continuation
        c1 = kqk.make_candidate(
            board, m1, "L1", "FOUR", "Then after any Black move, continue with M1.", "continue_rule", "M1"
        )
        c2 = kqk.make_candidate(
            board, m2, "L1", "FOUR", "Then after any Black move, continue with M1.", "continue_rule", "M1"
        )
        return kqk.SelectionResult(
            fen=board.fen(),
            input_state=state,
            active_phase="FOUR",
            selecting_rule="L1",
            single_move_claimed=True,
            single_move_violation="Rule L1 is marked (*) as allowing exactly one move, but supplied 2 moves.",
            is_instruction_gap=False,
            gap_type=None,
            gap_reason=None,
            candidates=[c1, c2],
            diagnostics=[],
            cage_info=None,
        )

    ev_a = harness.ExhaustiveEvaluator(selector_fn=selector_dr_and_star)
    sum_a = ev_a.evaluate_start(chess.Board(fen))
    assert sum_a.success is True  # Both moves deliver checkmate (chess success = True)
    assert len(sum_a.deep_red_mismatches) == 2  # Both flagged as DEEP RED continuation mismatch
    assert len(sum_a.one_move_violations) == 1  # Starred rule violation flagged

    # 6b. Instruction gap:
    def selector_gap(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        return kqk.SelectionResult(
            fen=board.fen(),
            input_state=state,
            active_phase="THREE",
            selecting_rule="R3",
            single_move_claimed=False,
            single_move_violation=None,
            is_instruction_gap=True,
            gap_type="RULE_CONDITION_TRUE_NO_MOVE",
            gap_reason="Synthetic gap for control 6b.",
            candidates=[],
            diagnostics=[],
            cage_info=None,
        )

    ev_b = harness.ExhaustiveEvaluator(selector_fn=selector_gap)
    sum_b = ev_b.evaluate_start(chess.Board(fen))
    assert sum_b.success is False
    assert "instruction_gap" in sum_b.failure_types
    assert len(sum_b.instruction_gaps) == 1

    return {
        "control": "control_6_deep_red_one_move_and_gap",
        "passed": True,
        "subtest_a_chess_success": sum_a.success,
        "subtest_a_deep_red_count": len(sum_a.deep_red_mismatches),
        "subtest_a_one_move_violations": len(sum_a.one_move_violations),
        "subtest_b_gap_caught": len(sum_b.instruction_gaps) == 1,
    }


def main() -> int:
    results: List[Dict[str, Any]] = [
        control_1_universal_success(),
        control_2_failing_tied_choice(),
        control_3_second_occurrence_continues_to_mate(),
        control_4_threefold_repetition_white_turn(),
        control_5_threefold_repetition_black_turn(),
        control_6_deep_red_one_move_and_gap(),
    ]
    output = {
        "all_controls_passed": all(r["passed"] for r in results),
        "total_controls": len(results),
        "results": results,
    }
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
