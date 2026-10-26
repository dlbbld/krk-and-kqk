#!/usr/bin/env python3
"""
Synthetic verification controls for /work/measurement/harness.py.

Tests the measurement harness (not the playing method) on:
  1. Universal success across tied choices
  2. Failing choice alongside a winning choice (no masking of failures)
  3. Second board occurrence (2-fold) on White's turn across distinct method states
     that then mates without reaching a 3-fold repetition
  4. Claimable 3-fold board repetition on Black's turn across distinct method states
     (with no cycle in (board, turn, memory))
  5. Exact (board, turn, memory) state cycle / infinite loop
  6. DEEP RED continuation mismatch (unauthorised checkmate on a continuing rule)
  7. Starred (*) single-move claim violation (multiple moves and zero moves)
  8. Labelled instruction-gap failure
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any, Dict, List

_MEAS_DIR = Path(__file__).resolve().parent
_WORK_DIR = _MEAS_DIR.parent
for _p in (str(_WORK_DIR), str(_MEAS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import chess  # type: ignore
import selector  # type: ignore
import harness  # type: ignore


def _make_cand(
    board: chess.Board,
    uci: str,
    phase: str,
    rule: str,
    mem_before: selector.MethodMemory,
    mem_after: selector.MethodMemory,
    cont_text: str = "Then after any Black move, continue with FR1.",
    auth_mate: bool = False,
) -> selector.CandidateMove:
    mv = chess.Move.from_uci(uci)
    return selector.build_candidate_move(
        board=board,
        move=mv,
        phase=phase,
        selecting_rule=rule,
        memory_before=mem_before,
        memory_after_If_continuing=mem_after,
        continuation_text=cont_text,
        explicitly_authorizes_mate_here=auth_mate,
    )


def run_all_controls() -> Dict[str, Any]:
    results: Dict[str, Any] = {}

    # -----------------------------------------------------------------------
    # Control 1: Universal success across tied choices (real selector ZA1)
    # -----------------------------------------------------------------------
    eng1 = harness.MeasurementEngine(selector_fn=selector.select_candidates)
    b1 = chess.Board("k7/8/K7/8/8/8/8/1Q6 w - - 0 1")
    ev1 = eng1.evaluate_start(*selector.get_pieces(b1))
    c1_pass = (
        ev1.succeeded is True
        and ev1.longest_mating_moves == 1
        and not ev1.failure_types
        and not ev1.has_twofold_board_occurrence
    )
    results["control_1_universal_success"] = {
        "passed": c1_pass,
        "succeeded": ev1.succeeded,
        "longest_mating_moves": ev1.longest_mating_moves,
        "failure_types": sorted(ev1.failure_types),
    }

    # -----------------------------------------------------------------------
    # Control 2: Failing choice (stalemate) alongside a winning choice (mate)
    # -----------------------------------------------------------------------
    def sel_failing_branch(board: chess.Board, mem: selector.MethodMemory) -> selector.SelectionResult:
        # Start: k7/2K5/8/8/8/8/8/1Q6 w - - 0 1 (BK=a8, WK=c7, Q=b1)
        # Move 1: b1b8# (checkmate) vs b1g1 (stalemate!)
        m_after = selector.MethodMemory(phase="Phase1", transition="proceed_phase2")
        c_win = _make_cand(board, "b1b8", "Phase1", "B1", mem, m_after, auth_mate=True)
        c_stale = _make_cand(board, "b1g1", "Phase1", "B1", mem, m_after, auth_mate=True)
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase="Phase1",
            candidates=[c_win, c_stale],
            rule_traces=[],
            instruction_gap=False,
            gap_label=None,
            gap_details=None,
            single_move_violation=False,
            continuation_mismatch_detected=any(c.continuation_mismatch for c in (c_win, c_stale)),
        )

    eng2 = harness.MeasurementEngine(selector_fn=sel_failing_branch)
    b2 = chess.Board("k7/2K5/8/8/8/8/8/1Q6 w - - 0 1")
    ev2 = eng2.evaluate_start(*selector.get_pieces(b2))
    c2_pass = (
        ev2.succeeded is False
        and "stalemate" in ev2.failure_types
        and ev2.longest_mating_moves is None
    )
    results["control_2_failing_choice_not_masked"] = {
        "passed": c2_pass,
        "succeeded": ev2.succeeded,
        "failure_types": sorted(ev2.failure_types),
        "stalemate_witness_count": len(eng2.witnesses.get("stalemate", [])),
    }

    # -----------------------------------------------------------------------
    # Control 3: 2-fold board occurrence on White's turn across distinct
    # method states that then mates on the 2nd occurrence (NOT 3-fold!)
    # -----------------------------------------------------------------------
    def sel_twofold_white_only(board: chess.Board, mem: selector.MethodMemory) -> selector.SelectionResult:
        # Start: k7/8/K7/8/8/8/8/1Q6 w - - 0 1 (BK=a8, WK=a6, Q=b1)
        # Visit 1 (mem.transition == "start"): play b1c1 -> Black forced a8b8
        # Then at (BK=b8, WK=a6, Q=c1, next_rule="B1"): play c1b1+ -> Black forced b8a8
        # Visit 2 to (BK=a8, WK=a6, Q=b1) now has mem.next_rule == "FR1" (distinct from "start"!)
        # On Visit 2, play b1b8# (checkmate!).
        if mem.transition == "start":
            m_next = selector.MethodMemory(phase="Phase1", transition="continue_rule", next_rule="B1")
            cand = _make_cand(board, "b1c1", "Phase1", "B2", mem, m_next)
        elif mem.next_rule == "B1":
            m_next = selector.MethodMemory(
                phase="Phase2", transition="continue_rule", next_rule="FR1", play_direction="rank"
            )
            cand = _make_cand(board, "c1b1", "Phase1", "B1", mem, m_next, auth_mate=True)
        else:
            m_next = selector.MethodMemory(phase="ZA", transition="terminal")
            cand = _make_cand(board, "b1b8", "ZA", "ZA1", mem, m_next, auth_mate=True)
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase=cand.phase,
            candidates=[cand],
            rule_traces=[],
            instruction_gap=False,
            gap_label=None,
            gap_details=None,
            single_move_violation=False,
            continuation_mismatch_detected=False,
        )

    eng3 = harness.MeasurementEngine(selector_fn=sel_twofold_white_only)
    b3 = chess.Board("k7/8/K7/8/8/8/8/1Q6 w - - 0 1")
    ev3 = eng3.evaluate_start(*selector.get_pieces(b3))
    c3_pass = (
        ev3.succeeded is True
        and ev3.longest_mating_moves == 3
        and ev3.has_twofold_board_occurrence is True
        and "threefold_repetition" not in ev3.failure_types
        and "cycle_in_state" not in ev3.failure_types
    )
    results["control_3_twofold_white_distinct_states_not_threefold"] = {
        "passed": c3_pass,
        "succeeded": ev3.succeeded,
        "longest_mating_moves": ev3.longest_mating_moves,
        "has_twofold_board_occurrence": ev3.has_twofold_board_occurrence,
        "failure_types": sorted(ev3.failure_types),
        "twofold_witness": (
            eng3.witnesses["twofold_board_occurrence"][0].to_dict()
            if eng3.witnesses.get("twofold_board_occurrence")
            else None
        ),
    }

    # -----------------------------------------------------------------------
    # Control 4: Claimable 3-fold board repetition on BLACK's turn across
    # distinct method states (no cycle in (board, turn, memory)!)
    # -----------------------------------------------------------------------
    def sel_threefold_black_distinct_states(
        board: chess.Board, mem: selector.MethodMemory
    ) -> selector.SelectionResult:
        # Start: 1k6/8/K7/8/8/8/8/2Q5 w - - 0 1 (BK=b8, WK=a6, Q=c1)
        # When BK=b8, Q=c1: play c1b1+ (produces Black-to-move board BK=b8, WK=a6, Q=b1!)
        # From (BK=b8, WK=a6, Q=b1, turn=BLACK), Black's ONLY legal move is b8a8 (since a7,b7,c7 are covered by Q=b1/WK=a6 and c8 is covered by Q=b1? No, Q=b1 covers b8,b7; WK=a6 covers a7,b7; wait: on b8, Black has a8 and c8!).
        # To make Black's move forced or handle both a8 and c8:
        # In k7/8/K7/8/8/8/8/1Q6 w - - 0 1 (BK=a8, WK=a6, Q=b1):
        # Move 1 (start): b1c1 -> Black's ONLY legal move from a8 is a8b8!
        # That produces White-to-move (BK=b8, WK=a6, Q=c1), and before a8b8 it was Black-to-move (BK=a8, WK=a6, Q=c1, turn=BLACK)!
        # Let us repeat Black-to-move (BK=a8, WK=a6, Q=c1, turn=BLACK) 3 times with 5 distinct memories!
        _, _, q = selector.get_pieces(board)
        next_rule_map = {
            None: ("B1", "Phase1"),
            "B1": ("B2", "Phase1"),
            "B2": ("B3", "Phase1"),
            "B3": ("B4", "Phase1"),
            "B4": ("FR1", "Phase2"),
            "FR1": ("FF1", "Phase2"),
            "FF1": ("ZB5", "ZB"),
            "ZB5": ("ZA1", "ZA"),
        }
        nr, nph = next_rule_map.get(mem.next_rule, ("ZA1", "ZA"))
        m_next = selector.MethodMemory(phase=nph, transition="continue_rule", next_rule=nr)
        target_uci = "b1c1" if q == chess.B1 else "c1b1"
        cand = _make_cand(board, target_uci, nph, nr, mem, m_next)
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase=nph,
            candidates=[cand],
            rule_traces=[],
            instruction_gap=False,
            gap_label=None,
            gap_details=None,
            single_move_violation=False,
            continuation_mismatch_detected=False,
        )

    eng4 = harness.MeasurementEngine(selector_fn=sel_threefold_black_distinct_states)
    b4 = chess.Board("k7/8/K7/8/8/8/8/1Q6 w - - 0 1")
    ev4 = eng4.evaluate_start(*selector.get_pieces(b4))
    # Notice: on Move 1 (b1c1), Black-to-move (BK=a8, WK=a6, Q=c1, BLACK) occurs 1st time;
    # on Move 2 (c1b1+), Black replies b8a8, so White-to-move (BK=a8, WK=a6, Q=b1, WHITE) occurs 2nd time;
    # on Move 3 (b1c1), Black-to-move (BK=a8, WK=a6, Q=c1, BLACK) occurs 2nd time;
    # on Move 4 (c1b1+), if Black replies b8c8 -> on c8, Q=b1 -> let us also test a pure Black-turn 3rd occurrence!
    c4_pass = (
        ev4.succeeded is False
        and ev4.has_twofold_board_occurrence is True
        and "threefold_repetition" in ev4.failure_types
        and "cycle_in_state" not in ev4.failure_types
    )
    results["control_4_threefold_across_distinct_method_states"] = {
        "passed": c4_pass,
        "succeeded": ev4.succeeded,
        "has_twofold_board_occurrence": ev4.has_twofold_board_occurrence,
        "failure_types": sorted(ev4.failure_types),
        "threefold_witness": (
            eng4.witnesses["threefold_repetition"][0].to_dict()
            if eng4.witnesses.get("threefold_repetition")
            else None
        ),
    }

    # -----------------------------------------------------------------------
    # Control 4B: Pure Black-turn 3-fold repetition before White-turn 3-fold
    # -----------------------------------------------------------------------
    # If White starts at (BK=b8, WK=a6, Q=c1) on Move 1 and plays c1b2? No:
    # Suppose on Move 1 from (BK=b8, WK=a6, Q=d1), White plays d1c1 (giving Black-to-move BK=b8, WK=a6, Q=c1, occurrence 1 on Black's turn!).
    # Then Black plays b8a8; White plays c1b1+; Black plays a8b8; White plays b1c1 (giving Black-to-move BK=b8, WK=a6, Q=c1 for the 2nd time while White-to-move BK=b8, WK=a6, Q=d1 only occurred once!).
    # Then Black plays b8a8; White plays c1b1+; Black plays a8b8; White plays b1c1 (giving Black-to-move BK=b8, WK=a6, Q=c1 for the 3rd time BEFORE any White-to-move position has occurred 3 times!).
    def sel_black_turn_threefold_first(
        board: chess.Board, mem: selector.MethodMemory
    ) -> selector.SelectionResult:
        _, _, q = selector.get_pieces(board)
        step_num = int(mem.starting_corner or "0") + 1
        m_next = selector.MethodMemory(
            phase="Phase2",
            transition="continue_rule",
            next_rule="FR1",
            starting_corner=str(step_num),
            play_direction="rank",
        )
        if q == chess.D1:
            uci = "d1c1"
        elif q == chess.C1:
            uci = "c1b1"
        else:
            uci = "b1c1"
        cand = _make_cand(board, uci, "Phase2", "FR6", mem, m_next)
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase="Phase2",
            candidates=[cand],
            rule_traces=[],
            instruction_gap=False,
            gap_label=None,
            gap_details=None,
            single_move_violation=False,
            continuation_mismatch_detected=False,
        )

    eng4b = harness.MeasurementEngine(selector_fn=sel_black_turn_threefold_first)
    b4b = chess.Board("1k6/8/K7/8/8/8/8/3Q4 w - - 0 1")
    ev4b = eng4b.evaluate_start(*selector.get_pieces(b4b))
    w4b = eng4b.witnesses.get("threefold_repetition", [None])[0]
    c4b_pass = (
        ev4b.succeeded is False
        and "threefold_repetition" in ev4b.failure_types
        and w4b is not None
        and " b " in w4b.event_fen
    )
    results["control_4b_black_turn_threefold_first"] = {
        "passed": c4b_pass,
        "succeeded": ev4b.succeeded,
        "failure_types": sorted(ev4b.failure_types),
        "threefold_event_fen": w4b.event_fen if w4b else None,
        "occurrence_memories": w4b.occurrence_memories if w4b else None,
    }

    # -----------------------------------------------------------------------
    # Control 5: Exact (board, turn, memory) state cycle
    # -----------------------------------------------------------------------
    def sel_state_cycle(board: chess.Board, mem: selector.MethodMemory) -> selector.SelectionResult:
        _, _, q = selector.get_pieces(board)
        m_next = selector.MethodMemory(
            phase="Phase2", transition="continue_rule", next_rule="FR1", play_direction="rank"
        )
        uci = "b1c1" if q == chess.B1 else "c1b1"
        cand = _make_cand(board, uci, "Phase2", "FR6", mem, m_next)
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase="Phase2",
            candidates=[cand],
            rule_traces=[],
            instruction_gap=False,
            gap_label=None,
            gap_details=None,
            single_move_violation=False,
            continuation_mismatch_detected=False,
        )

    eng5 = harness.MeasurementEngine(selector_fn=sel_state_cycle)
    b5 = chess.Board("k7/8/K7/8/8/8/8/1Q6 w - - 0 1")
    ev5 = eng5.evaluate_start(*selector.get_pieces(b5))
    c5_pass = (
        ev5.succeeded is False
        and "cycle_in_state" in ev5.failure_types
        and "threefold_repetition" in ev5.failure_types
    )
    results["control_5_state_cycle"] = {
        "passed": c5_pass,
        "succeeded": ev5.succeeded,
        "failure_types": sorted(ev5.failure_types),
    }

    # -----------------------------------------------------------------------
    # Control 6: DEEP RED continuation mismatch (checkmate on a rule that says
    # "Then after any Black move, continue with B1")
    # -----------------------------------------------------------------------
    def sel_continuation_mismatch(board: chess.Board, mem: selector.MethodMemory) -> selector.SelectionResult:
        m_next = selector.MethodMemory(phase="Phase1", transition="continue_rule", next_rule="B1")
        cand = _make_cand(
            board,
            "b1b8",
            "Phase1",
            "B3",
            mem,
            m_next,
            cont_text="Then after any Black move, continue with B1.",
            auth_mate=False,
        )
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase="Phase1",
            candidates=[cand],
            rule_traces=[],
            instruction_gap=False,
            gap_label=None,
            gap_details=None,
            single_move_violation=False,
            continuation_mismatch_detected=True,
            findings=[cand.mismatch_reason or "Continuation mismatch"],
        )

    eng6 = harness.MeasurementEngine(selector_fn=sel_continuation_mismatch)
    b6 = chess.Board("k7/8/K7/8/8/8/8/1Q6 w - - 0 1")
    ev6 = eng6.evaluate_start(*selector.get_pieces(b6))
    c6_pass = (
        ev6.succeeded is True  # Chess outcome is checkmate, tracked separately from compliance!
        and ev6.has_continuation_mismatch is True
        and "B3" in ev6.continuation_mismatch_rules
    )
    results["control_6_deep_red_continuation_mismatch"] = {
        "passed": c6_pass,
        "chess_succeeded": ev6.succeeded,
        "has_continuation_mismatch": ev6.has_continuation_mismatch,
        "continuation_mismatch_rules": sorted(ev6.continuation_mismatch_rules),
        "witness": (
            eng6.witnesses["continuation_mismatch"][0].to_dict()
            if eng6.witnesses.get("continuation_mismatch")
            else None
        ),
    }

    # -----------------------------------------------------------------------
    # Control 7: Starred (*) one-move claim violation and instruction gap
    # -----------------------------------------------------------------------
    def sel_starred_multi_and_gap(board: chess.Board, mem: selector.MethodMemory) -> selector.SelectionResult:
        if mem.transition == "start":
            m_next = selector.MethodMemory(phase="ZB", transition="continue_rule", next_rule="ZB4")
            c_a = _make_cand(board, "b1b7", "ZB", "ZB4", mem, m_next, auth_mate=True)
            c_b = _make_cand(board, "b1c1", "ZB", "ZB4", mem, m_next, auth_mate=False)
            return selector.SelectionResult(
                fen=board.fen(),
                input_memory=mem,
                resolved_phase="ZB",
                candidates=[c_a, c_b],
                rule_traces=[],
                instruction_gap=False,
                gap_label=None,
                gap_details=None,
                single_move_violation=True,
                continuation_mismatch_detected=True,
            )
        return selector.SelectionResult(
            fen=board.fen(),
            input_memory=mem,
            resolved_phase="ZB",
            candidates=[],
            rule_traces=[
                selector.RuleTrace(
                    rule="ZB6",
                    phase="ZB",
                    play_direction=None,
                    condition_holds=True,
                    status="true_condition_no_legal_move",
                    specified_targets=["b7"],
                    legal_candidates=[],
                    notes="Synthetic zero-move starred rule test.",
                )
            ],
            instruction_gap=True,
            gap_label="INSTRUCTION_GAP:SYNTHETIC_ZB6",
            gap_details="Synthetic instruction gap after ZB4.",
            single_move_violation=False,
            continuation_mismatch_detected=False,
        )

    eng7 = harness.MeasurementEngine(selector_fn=sel_starred_multi_and_gap)
    b7 = chess.Board("k7/8/K7/8/8/8/8/1Q6 w - - 0 1")
    ev7 = eng7.evaluate_start(*selector.get_pieces(b7))
    c7_pass = (
        ev7.succeeded is False
        and ev7.has_single_move_violation is True
        and "ZB4" in ev7.single_move_violation_rules
        and "ZB6" in ev7.single_move_violation_rules
        and ev7.has_instruction_gap is True
        and "instruction_gap" in ev7.failure_types
    )
    results["control_7_starred_violations_and_instruction_gap"] = {
        "passed": c7_pass,
        "succeeded": ev7.succeeded,
        "has_single_move_violation": ev7.has_single_move_violation,
        "single_move_violation_rules": sorted(ev7.single_move_violation_rules),
        "has_instruction_gap": ev7.has_instruction_gap,
        "instruction_gap_rules": sorted(ev7.instruction_gap_rules),
        "failure_types": sorted(ev7.failure_types),
    }

    all_passed = all(v["passed"] for v in results.values())
    return {
        "all_controls_passed": all_passed,
        "controls_count": len(results),
        "controls": results,
    }


if __name__ == "__main__":
    out = run_all_controls()
    out_path = _MEAS_DIR / "controls_output.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["all_controls_passed"] else 1)
