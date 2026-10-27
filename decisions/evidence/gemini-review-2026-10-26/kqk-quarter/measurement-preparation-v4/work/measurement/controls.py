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

    r1 = harness.build_per_start_record(1, s1)
    assert r1["success"] is True and r1["longest_white_moves"] == 1
    assert r1["failure_categories"] == [] and r1["has_instruction_gap"] is False
    r2 = harness.build_per_start_record(2, s2)
    assert r2["success"] is True and r2["longest_white_moves"] == 4

    return {
        "control": "control_1_universal_success",
        "passed": True,
        "s1_longest_moves": s1.longest_mating_moves,
        "s2_longest_moves": s2.longest_mating_moves,
        "per_start_records": [r1, r2],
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

    rec = harness.build_per_start_record(3, summary)
    assert rec["success"] is False and rec["longest_white_moves"] is None
    assert rec["failure_categories"] == ["stalemate"]
    assert rec["has_continuation_mismatch"] is True

    return {
        "control": "control_2_failing_tied_choice",
        "passed": True,
        "failure_types": sorted(summary.failure_types),
        "witness": summary.failure_witness,
        "per_start_record": rec,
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

    rec = harness.build_per_start_record(4, summary)
    assert rec["success"] is True and rec["longest_white_moves"] == 5
    assert rec["second_board_occurrence_seen"] is True
    assert rec["threefold_repetition_seen"] is False

    return {
        "control": "control_3_second_occurrence_continues_to_mate",
        "passed": True,
        "second_occurrence_seen": summary.second_occurrence_seen,
        "longest_mating_moves": summary.longest_mating_moves,
        "per_start_record": rec,
    }


def control_4_threefold_repetition_white_turn() -> Dict[str, Any]:
    """Verify that a 3rd occurrence of a White-to-move board position across distinct
    MethodStates is caught as `threefold_repetition_white_turn`.

    Uses `k7/2K5/8/1Q6/8/8/8/8 w - - 0 1` where WQ on b5 confines BK to {a8, a7}
    (1 legal move per turn), oscillating WK `c7 <-> d7` across distinct MethodStates.
    """
    start_board = chess.Board("k7/2K5/8/1Q6/8/8/8/8 w - - 0 1")

    def custom_selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        step_idx = 0 if state.mode == "initial" else int(state.target_rule.split("_")[1])
        next_rule = f"STEP_{step_idx + 1}"
        uci = "c7d7" if (step_idx % 2 == 0) else "d7c7"
        m = chess.Move.from_uci(uci)
        c = kqk.make_candidate(
            board, m, "M1", "FIVE", f"continue {next_rule}", "continue_rule", next_rule
        )
        return kqk.SelectionResult(
            board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
        )

    ev = harness.ExhaustiveEvaluator(selector_fn=custom_selector)
    summary = ev.evaluate_start(start_board)
    assert summary.success is False
    assert "threefold_repetition_white_turn" in summary.failure_types
    assert summary.failure_witness is not None
    assert summary.failure_witness["occurrence_count"] == 3

    rec = harness.build_per_start_record(5, summary)
    assert rec["success"] is False and rec["longest_white_moves"] is None
    assert rec["failure_categories"] == ["threefold_repetition_white_turn"]
    assert rec["second_board_occurrence_seen"] is True
    assert rec["threefold_repetition_seen"] is True

    return {
        "control": "control_4_threefold_repetition_white_turn",
        "passed": True,
        "failure_types": sorted(summary.failure_types),
        "witness_occurrence_count": summary.failure_witness["occurrence_count"],
        "per_start_record": rec,
    }


def control_5_threefold_repetition_black_turn() -> Dict[str, Any]:
    """Verify that a 3rd occurrence on Black's turn (before White's turn reaches 3 occurrences)
    is caught as `threefold_repetition_black_turn`.

    Start at `k1K5/8/8/1Q6/8/8/8/8 w - - 0 1` (BK on a8, WK on c8, WQ on b5):
      - Move 1 (from c8): White plays `1. Kd7` -> Black-to-move position X (`k2K4/... b`)
        occurs for the 1st time! Black must play `1... Ka7`.
      - Move 2 (from d7, BK on a7): White plays `2. Kc7` -> Black must play `2... Ka8`
        (reaching WK on c7, BK on a8).
      - Move 3 (from c7, BK on a8): White plays `3. Kd7` -> Black-to-move position X (`k2K4/... b`)
        occurs for the 2nd time! Black must play `3... Ka7`.
      - Move 4 (from d7, BK on a7): White plays `4. Kc6` -> Black must play `4... Ka8`
        (reaching WK on c6, BK on a8 — a NEW White-to-move position!).
      - Move 5 (from c6, BK on a8): White plays `5. Kd7` -> Black-to-move position X (`k2K4/... b`)
        occurs for the 3RD TIME on Black's turn, while every White-to-move position occurred <= 2 times!
    """
    start_board = chess.Board("k1K5/8/8/1Q6/8/8/8/8 w - - 0 1")
    script = {
        "initial": ("c8d7", "S1"),
        "S1": ("d7c7", "S2"),
        "S2": ("c7d7", "S3"),
        "S3": ("d7c6", "S4"),
        "S4": ("c6d7", "S5"),
    }

    def custom_selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        key = "initial" if state.mode == "initial" else (state.target_rule or "")
        uci, next_rule = script[key]
        m = chess.Move.from_uci(uci)
        c = kqk.make_candidate(
            board, m, "M1", "FIVE", f"continue {next_rule}", "continue_rule", next_rule
        )
        return kqk.SelectionResult(
            board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
        )

    ev = harness.ExhaustiveEvaluator(selector_fn=custom_selector)
    summary = ev.evaluate_start(start_board)
    assert summary.success is False
    assert "threefold_repetition_black_turn" in summary.failure_types
    assert summary.failure_witness is not None
    assert summary.failure_witness["occurrence_count"] == 3

    rec = harness.build_per_start_record(6, summary)
    assert rec["success"] is False and rec["longest_white_moves"] is None
    assert rec["failure_categories"] == ["threefold_repetition_black_turn"]
    assert rec["second_board_occurrence_seen"] is True
    assert rec["threefold_repetition_seen"] is True

    return {
        "control": "control_5_threefold_repetition_black_turn",
        "passed": True,
        "failure_types": sorted(summary.failure_types),
        "witness_occurrence_count": summary.failure_witness["occurrence_count"],
        "per_start_record": rec,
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

    rec_a = harness.build_per_start_record(7, sum_a)
    assert rec_a["success"] is True and rec_a["longest_white_moves"] == 1
    assert rec_a["has_star_violation"] is True and rec_a["star_violation_rules"] == ["L1"]
    assert rec_a["has_continuation_mismatch"] is True and rec_a["continuation_mismatch_rules"] == ["L1"]

    rec_b = harness.build_per_start_record(8, sum_b)
    assert rec_b["success"] is False and rec_b["longest_white_moves"] is None
    assert rec_b["failure_categories"] == ["instruction_gap"]
    assert rec_b["has_instruction_gap"] is True and rec_b["instruction_gap_rules"] == ["R3"]

    return {
        "control": "control_6_deep_red_one_move_and_gap",
        "passed": True,
        "subtest_a_chess_success": sum_a.success,
        "subtest_a_deep_red_count": len(sum_a.deep_red_mismatches),
        "subtest_a_one_move_violations": len(sum_a.one_move_violations),
        "subtest_b_gap_caught": len(sum_b.instruction_gaps) == 1,
        "per_start_records": [rec_a, rec_b],
    }


def control_7_bounded_cache_eviction_equivalence() -> Dict[str, Any]:
    """Force multiple between-start cache evictions on a 5-start sample and verify
    that every per-start record, longest mating line, and aggregate sum match both
    the unbounded engine (`max_cache_entries=None`) and the preserved `harness_v4` engine.
    """
    import harness_v4  # type: ignore

    valid_starts, _ = harness.enumerate_legal_kqk_starts()
    sample_triples = [
        (chess.C8, chess.E5, chess.A8),
        (chess.D8, chess.C7, chess.A8),
    ] + valid_starts[:3]

    ev_unbounded = harness.ExhaustiveEvaluator(max_cache_entries=None)
    ev_bounded = harness.ExhaustiveEvaluator(max_cache_entries=500)
    ev_v4 = harness_v4.ExhaustiveEvaluator()

    records_unbounded: List[Dict[str, Any]] = []
    records_bounded: List[Dict[str, Any]] = []
    records_v4: List[Dict[str, Any]] = []

    for idx, (wk, wq, bk) in enumerate(sample_triples, start=1):
        b = harness.board_from_kqk_squares(wk, wq, bk, chess.WHITE)
        s_unb = ev_unbounded.evaluate_start(b)
        s_bnd = ev_bounded.evaluate_start(b)
        s_v4 = ev_v4.evaluate_start(b)

        r_unb = harness.build_per_start_record(idx, s_unb)
        r_bnd = harness.build_per_start_record(idx, s_bnd)
        r_v4 = harness_v4.build_per_start_record(idx, s_v4)

        assert r_bnd == r_unb == r_v4, f"Mismatch at idx={idx}: {r_bnd} vs {r_unb} vs {r_v4}"
        pgn_unb = harness.format_line_as_pgn(s_unb.start_fen, s_unb.longest_line_trace)
        pgn_bnd = harness.format_line_as_pgn(s_bnd.start_fen, s_bnd.longest_line_trace)
        pgn_v4 = harness_v4.format_line_as_pgn(s_v4.start_fen, s_v4.longest_line_trace)
        assert pgn_bnd == pgn_unb == pgn_v4
        assert len(s_bnd.longest_line_trace) == len(s_unb.longest_line_trace)
        for st_b, st_u in zip(s_bnd.longest_line_trace, s_unb.longest_line_trace):
            assert st_b["move_offset"] == st_u["move_offset"]
            assert st_b["white_uci"] == st_u["white_uci"]
            assert st_b.get("black_uci") == st_u.get("black_uci")
            assert st_b["rule"] == st_u["rule"]
            assert st_b["phase"] == st_u["phase"]
            assert st_b["fen_before_white"].split()[:4] == st_u["fen_before_white"].split()[:4]
        records_unbounded.append(r_unb)
        records_bounded.append(r_bnd)
        records_v4.append(r_v4)

    assert ev_unbounded.cache_evictions_count == 0
    assert ev_bounded.cache_evictions_count >= 3, (
        f"Expected >= 3 evictions, got {ev_bounded.cache_evictions_count}"
    )

    sum_unbounded = sum(r["longest_white_moves"] for r in records_unbounded if r["success"])
    sum_bounded = sum(r["longest_white_moves"] for r in records_bounded if r["success"])
    assert sum_unbounded == sum_bounded

    return {
        "control": "control_7_bounded_cache_eviction_equivalence",
        "passed": True,
        "sample_starts_compared": len(sample_triples),
        "bounded_cache_threshold": 500,
        "bounded_evictions_triggered": ev_bounded.cache_evictions_count,
        "unbounded_evictions_triggered": ev_unbounded.cache_evictions_count,
        "exact_per_start_and_line_match": True,
        "longest_sum": sum_bounded,
        "bounded_telemetry": ev_bounded.cache_telemetry(),
        "unbounded_telemetry": ev_unbounded.cache_telemetry(),
    }


def _make_shared_ancestor_selector(event_kind: str):
    """Build a selector where:
      - Start A (`k1K5/8/8/8/3Q4/8/8/8 w`, WQ on d4) plays `1. Qd5+` (`d4d5`), and
      - Start B (`k1K5/8/8/8/8/3Q4/8/8 w`, WQ on d3) plays `1. Qd5+` (`d3d5`).
    In both starts, Black's only legal reply is `1... Ka7`, reaching shared Ancestor U
    (`8/k1K5/8/3Q4/8/8/8/8 w`, state `continue_rule='U'`).
    Ancestor U has NO audit event at U itself: White plays `2. Qd6` (`d5d6`), and
    Black's only legal reply is `2... Ka8`, reaching Descendant V
    (`k1K5/8/3Q4/8/8/8/8/8 w`, state `continue_rule='V'`), where a winning move triggers:
      - `event_kind == 'star'`: a starred-rule (`M2*`) two-move violation (`Qb8#`, `Qa6#`), or
      - `event_kind == 'deep_red'`: a `DEEP RED` non-terminal continuation on mate (`R2`).
    """
    def selector(board: chess.Board, state: kqk.MethodState) -> kqk.SelectionResult:
        if state.mode == "initial":
            wq_sq = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
            from_sq = chess.square_name(wq_sq)
            m = chess.Move.from_uci(f"{from_sq}d5")
            c = kqk.make_candidate(
                board, m, "M1", "FIVE", "continue U", "continue_rule", "U"
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
            )
        if state.target_rule == "U":
            m = chess.Move.from_uci("d5d6")
            c = kqk.make_candidate(
                board, m, "M1", "FIVE", "continue V", "continue_rule", "V"
            )
            return kqk.SelectionResult(
                board.fen(), state, "FIVE", "M1", False, None, False, None, None, [c], [], None
            )
        if state.target_rule == "V":
            if event_kind == "star":
                m1 = chess.Move.from_uci("d6b8")
                m2 = chess.Move.from_uci("d6a6")
                c1 = kqk.make_candidate(board, m1, "M2", "FIVE", "This is mate.", "terminal", None)
                c2 = kqk.make_candidate(board, m2, "M2", "FIVE", "This is mate.", "terminal", None)
                return kqk.SelectionResult(
                    board.fen(),
                    state,
                    "FIVE",
                    "M2",
                    True,
                    "Rule M2 is marked (*) as allowing exactly one move, but supplied 2 moves.",
                    False,
                    None,
                    None,
                    [c1, c2],
                    [],
                    None,
                )
            else:
                m1 = chess.Move.from_uci("d6b8")
                c1 = kqk.make_candidate(
                    board,
                    m1,
                    "R2",
                    "THREE",
                    "Then after any Black move, continue with R1.",
                    "continue_rule",
                    "R1",
                )
                return kqk.SelectionResult(
                    board.fen(), state, "THREE", "R2", False, None, False, None, None, [c1], [], None
                )
        raise AssertionError(f"Unexpected state: {state}")

    return selector


def control_8_descendant_audit_event_preservation_under_memoization() -> Dict[str, Any]:
    """Negative/positive control testing descendant starred-rule and DEEP RED event
    preservation when a later start reuses a winning ancestor node U.
    Shows that `harness_v5` loses both flags on Start B, while corrected `harness`
    preserves both flags and matches uncached traversal of Start B.
    """
    import harness_v5  # type: ignore

    start_a = chess.Board("k1K5/8/8/8/3Q4/8/8/8 w - - 0 1")
    start_b = chess.Board("k1K5/8/8/8/8/3Q4/8/8 w - - 0 1")

    # --- Subtest 8a: Starred-rule (*) violation at descendant V of ancestor U ---
    sel_star = _make_shared_ancestor_selector("star")
    old_ev_star = harness_v5.ExhaustiveEvaluator(selector_fn=sel_star)
    old_sa_star = old_ev_star.evaluate_start(start_a)
    old_sb_star = old_ev_star.evaluate_start(start_b)
    old_rec_b_star = harness_v5.build_per_start_record(2, old_sb_star)
    assert old_sa_star.success is True and len(old_sa_star.one_move_violations) == 1
    assert old_sb_star.success is True and len(old_sb_star.one_move_violations) == 0
    assert old_rec_b_star["has_star_violation"] is False  # Old harness lost the flag!

    new_ev_star = harness.ExhaustiveEvaluator(selector_fn=sel_star)
    new_sa_star = new_ev_star.evaluate_start(start_a)
    new_sb_star = new_ev_star.evaluate_start(start_b)
    new_rec_b_star = harness.build_per_start_record(2, new_sb_star)

    uncached_ev_star = harness.ExhaustiveEvaluator(selector_fn=sel_star)
    uncached_sb_star = uncached_ev_star.evaluate_start(start_b)
    uncached_rec_b_star = harness.build_per_start_record(2, uncached_sb_star)

    assert new_sa_star.success is True and len(new_sa_star.one_move_violations) == 1
    assert new_sb_star.success is True and len(new_sb_star.one_move_violations) == 1
    assert new_rec_b_star["has_star_violation"] is True
    assert new_rec_b_star["star_violation_rules"] == ["M2"]
    assert new_rec_b_star == uncached_rec_b_star
    assert new_sb_star.one_move_violations == uncached_sb_star.one_move_violations

    # --- Subtest 8b: DEEP RED continuation mismatch at descendant V of ancestor U ---
    sel_dr = _make_shared_ancestor_selector("deep_red")
    old_ev_dr = harness_v5.ExhaustiveEvaluator(selector_fn=sel_dr)
    old_sa_dr = old_ev_dr.evaluate_start(start_a)
    old_sb_dr = old_ev_dr.evaluate_start(start_b)
    old_rec_b_dr = harness_v5.build_per_start_record(2, old_sb_dr)
    assert old_sa_dr.success is True and len(old_sa_dr.deep_red_mismatches) == 1
    assert old_sb_dr.success is True and len(old_sb_dr.deep_red_mismatches) == 0
    assert old_rec_b_dr["has_continuation_mismatch"] is False  # Old harness lost the flag!

    new_ev_dr = harness.ExhaustiveEvaluator(selector_fn=sel_dr)
    new_sa_dr = new_ev_dr.evaluate_start(start_a)
    new_sb_dr = new_ev_dr.evaluate_start(start_b)
    new_rec_b_dr = harness.build_per_start_record(2, new_sb_dr)

    uncached_ev_dr = harness.ExhaustiveEvaluator(selector_fn=sel_dr)
    uncached_sb_dr = uncached_ev_dr.evaluate_start(start_b)
    uncached_rec_b_dr = harness.build_per_start_record(2, uncached_sb_dr)

    assert new_sa_dr.success is True and len(new_sa_dr.deep_red_mismatches) == 1
    assert new_sb_dr.success is True and len(new_sb_dr.deep_red_mismatches) == 1
    assert new_rec_b_dr["has_continuation_mismatch"] is True
    assert new_rec_b_dr["continuation_mismatch_rules"] == ["R2"]
    assert new_rec_b_dr == uncached_rec_b_dr
    assert new_sb_dr.deep_red_mismatches == uncached_sb_dr.deep_red_mismatches

    return {
        "control": "control_8_descendant_audit_event_preservation_under_memoization",
        "passed": True,
        "subtest_8a_star_violation": {
            "old_harness_start_b_has_star_violation": old_rec_b_star["has_star_violation"],
            "corrected_harness_start_b_has_star_violation": new_rec_b_star["has_star_violation"],
            "corrected_harness_matches_uncached": new_rec_b_star == uncached_rec_b_star,
            "start_b_record": new_rec_b_star,
        },
        "subtest_8b_deep_red_continuation_mismatch": {
            "old_harness_start_b_has_continuation_mismatch": old_rec_b_dr["has_continuation_mismatch"],
            "corrected_harness_start_b_has_continuation_mismatch": new_rec_b_dr["has_continuation_mismatch"],
            "corrected_harness_matches_uncached": new_rec_b_dr == uncached_rec_b_dr,
            "start_b_record": new_rec_b_dr,
        },
    }


def main() -> int:
    results: List[Dict[str, Any]] = [
        control_1_universal_success(),
        control_2_failing_tied_choice(),
        control_3_second_occurrence_continues_to_mate(),
        control_4_threefold_repetition_white_turn(),
        control_5_threefold_repetition_black_turn(),
        control_6_deep_red_one_move_and_gap(),
        control_7_bounded_cache_eviction_equivalence(),
        control_8_descendant_audit_event_preservation_under_memoization(),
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
