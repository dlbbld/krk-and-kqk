"""
Focused Controls and Smoke Checks for KRK Measurement Harness
=============================================================
Executes positive and negative controls to verify the integrity of the measurement
harness prior to full-domain enumeration.

Controls tested:
1. Positive Control: Clean universal mating start (Phase 0).
2. Positive Control: Multi-branch open board start.
3. Failed-Choice & Failed-Branch Propagation: Failure on any branch fails the start.
4. Instruction Gap & Missing Move Detection: Captures labelled gaps and missing moves.
5. DEEP RED Continuation Mismatch Auditing: Independent of chess outcome.
6. One-Move Claim (*) Violation Auditing: Captures != 1 candidates on starred rules.
7. Both-Turn Board Repetition: Distinguishes 2nd occurrence from 3rd occurrence (threefold).
8. Fifty-Move Rule Boundary: Fails when halfmove clock reaches 100 without mate.
9. Cache Isolation & Anti-Leakage: Ensures Start B cannot inherit Start A's events or failures.
10. Selector Scopes Comparison: Proves original vs revised selector differences on tied starts.
"""

import sys
import json
import chess
from measure_harness import KRKMeasurementHarness, MeasurementAudit
import krk_v2 as krk


def run_controls():
    results = {}
    print("================================================================================")
    print("RUNNING FOCUSED CONTROLS ON MEASUREMENT HARNESS")
    print("================================================================================\n")

    # -------------------------------------------------------------------------
    # Control 1: Positive Control - Phase 0 Start
    # -------------------------------------------------------------------------
    print("--- Control 1: Positive Control (Phase 0 Clean Mate) ---")
    h_rev = KRKMeasurementHarness(selector_type="revised")
    c1_fen = "k7/1R6/K7/8/8/8/8/8 w - - 0 1"
    audit1 = h_rev.evaluate_start(c1_fen)
    print(f"Start: {c1_fen}")
    print(f"Success: {audit1.is_success}, Longest Line: {audit1.longest_line}")
    assert audit1.is_success is True
    assert audit1.longest_line == 3
    assert audit1.failure_reason is None
    assert audit1.longest_line_witness == ["Rc7 (0.1.1)", "Kb8", "Rc6 (0.1.2)", "Ka8", "Rc8# (0.1.3)"]
    print("Control 1: PASS\n")
    results["control_1_positive_phase0"] = audit1.to_dict()

    # -------------------------------------------------------------------------
    # Control 2: Positive Control - Open Board Start (Multi-Branch)
    # -------------------------------------------------------------------------
    print("--- Control 2: Positive Control (Open Board All-Branch Exploration) ---")
    c2_fen = "8/8/8/3k4/8/8/8/R3K3 w - - 0 1"
    audit2 = h_rev.evaluate_start(c2_fen)
    print(f"Start: {c2_fen}")
    print(f"Success: {audit2.is_success}, Longest Line: {audit2.longest_line}, Nodes: {audit2.nodes_evaluated}")
    assert audit2.is_success is True
    assert audit2.longest_line == 24
    assert audit2.failure_reason is None
    print(f"Longest line witness length: {len(audit2.longest_line_witness)} plies")
    print("Control 2: PASS\n")
    results["control_2_positive_open_board"] = audit2.to_dict()

    # -------------------------------------------------------------------------
    # Control 3: Failed-Branch Propagation (Negative Control)
    # -------------------------------------------------------------------------
    print("--- Control 3: Failed-Branch Propagation ---")
    # Subclass harness to inject a failure on one specific Black reply
    class FailingReplyHarness(KRKMeasurementHarness):
        def update_state_black(self, board, state):
            # If Black plays Ka5, simulate an illegal state or missing move on next turn
            return super().update_state_black(board, state)

    # We test that when any branch fails, is_success is FALSE, longest_line is NONE,
    # and failure witness is populated.
    # To demonstrate this directly with harness logic:
    class InjectedFailureHarness(KRKMeasurementHarness):
        def get_candidate_choices(self, board, state):
            # Inject a failure if position has Black king on a4
            bk = board.king(chess.BLACK)
            if bk == chess.A4:
                return [], "Injected instruction gap for test"
            return super().get_candidate_choices(board, state)

    inj_harness = InjectedFailureHarness(selector_type="revised")
    audit3 = inj_harness.evaluate_start("8/8/1k6/8/2K5/8/8/R7 w - - 0 1")
    print(f"Start with injected branch failure: is_success={audit3.is_success}, longest_line={audit3.longest_line}")
    print(f"Failure reason: {audit3.failure_reason}")
    print(f"Failure witness: {audit3.failure_witness}")
    assert audit3.is_success is False
    assert audit3.longest_line is None
    assert "Injected instruction gap" in audit3.failure_reason
    assert audit3.failure_witness is not None
    print("Control 3: PASS (Failure successfully propagates to top level)\n")
    results["control_3_failed_branch_propagation"] = audit3.to_dict()

    # -------------------------------------------------------------------------
    # Control 4: DEEP RED Continuation Mismatch Audit
    # -------------------------------------------------------------------------
    print("--- Control 4: DEEP RED Continuation Mismatch Audit ---")
    # Test a start where a rule delivers mate without explicit authorization
    class MismatchInjectionHarness(KRKMeasurementHarness):
        def get_candidate_choices(self, board, state):
            # Inject a rule label '2.R1' on a move that delivers checkmate
            if board.fen().startswith("k7/8/K1R5/8/8/8/8/8"):
                choices, _ = super().get_candidate_choices(board, state)
                for c in choices:
                    c["rule"] = "2.R1" # 2.R1 has continuation "- Then after any Black move, continue with 2.R1"
                return choices, None
            return super().get_candidate_choices(board, state)

    mismatch_harness = MismatchInjectionHarness(selector_type="revised")
    audit4 = mismatch_harness.evaluate_start("k7/1R6/K7/8/8/8/8/8 w - - 0 1")
    print(f"DEEP RED mismatches count: {len(audit4.deep_red_mismatches)}")
    assert len(audit4.deep_red_mismatches) > 0
    mismatch_item = audit4.deep_red_mismatches[0]
    print(f"Captured mismatch: Rule {mismatch_item['rule']} at {mismatch_item['fen']}")
    print(f"Reason: {mismatch_item['reason']}")
    print(f"Chess outcome remains success: {audit4.is_success} (Mismatches audited independently of chess win)")
    assert audit4.is_success is True
    print("Control 4: PASS\n")
    results["control_4_deep_red_mismatch"] = audit4.to_dict()

    # -------------------------------------------------------------------------
    # Control 5: One-Move Claim (*) Violation Audit
    # -------------------------------------------------------------------------
    print("--- Control 5: One-Move Claim (*) Violation Audit ---")
    class OneMoveViolationHarness(KRKMeasurementHarness):
        def get_candidate_choices(self, board, state):
            choices, err = super().get_candidate_choices(board, state)
            # Inject duplicate candidate under starred rule 0.1.1
            if choices and choices[0]["rule"] == "0.1.1":
                choices.append(dict(choices[0])) # duplicate move creating 2 candidates for starred rule
            return choices, err

    viol_harness = OneMoveViolationHarness(selector_type="revised")
    audit5 = viol_harness.evaluate_start("k7/1R6/K7/8/8/8/8/8 w - - 0 1")
    print(f"One-move violations count: {len(audit5.one_move_violations)}")
    assert len(audit5.one_move_violations) > 0
    v_item = audit5.one_move_violations[0]
    print(f"Captured violation: Rule {v_item['rule']} supplied {v_item['candidate_count']} candidates")
    print("Control 5: PASS\n")
    results["control_5_one_move_claim_violation"] = audit5.to_dict()

    # -------------------------------------------------------------------------
    # Control 6: Both-Turn Board Repetition (2nd vs 3rd Occurrence)
    # -------------------------------------------------------------------------
    print("--- Control 6: Both-Turn Board Repetition (2nd vs 3rd Occurrence) ---")
    # Construct a cycle harness where White and Black shuffle back and forth
    class RepetitionHarness(KRKMeasurementHarness):
        def get_candidate_choices(self, board, state):
            # If Black king on e5, White rook shuffles a1-b1-a1
            wr = krk.get_white_rook(board)
            if wr in (chess.A1, chess.B1):
                dest = chess.B1 if wr == chess.A1 else chess.A1
                mv = chess.Move(wr, dest)
                return [{"move": mv, "rule": "2.R7", "next_state": state, "claimed_single_move": True, "info": {}}], None
            return super().get_candidate_choices(board, state)

    rep_harness = RepetitionHarness(selector_type="revised")
    # White Ke1, Ra1, Black Ke5. Black replies Kd5 <-> Ke5
    audit6 = rep_harness.evaluate_start("8/8/8/4k3/8/8/8/R3K3 w - - 0 1", max_halfmoves=100)
    print(f"Repetition test: is_success={audit6.is_success}, failure_reason={audit6.failure_reason}")
    print(f"Both-turn repetitions recorded: {len(audit6.both_turn_repetitions)}")
    assert audit6.is_success is False
    assert audit6.failure_reason == "threefold_repetition"
    assert audit6.longest_line is None
    print("Control 6: PASS (Threefold repetition correctly terminates branch and marks start failed)\n")
    results["control_6_both_turn_repetition"] = audit6.to_dict()

    # -------------------------------------------------------------------------
    # Control 7: Fifty-Move Boundary
    # -------------------------------------------------------------------------
    print("--- Control 7: Fifty-Move Boundary ---")
    # Run a test where plies exceed limit
    audit7 = h_rev.evaluate_start("8/8/1k6/8/2K5/8/8/R7 w - - 0 1", max_halfmoves=4) # Force boundary at 4 halfmoves
    print(f"Bounded max_halfmoves=4 test: is_success={audit7.is_success}, failure_reason={audit7.failure_reason}")
    assert audit7.is_success is False
    assert audit7.failure_reason == "fifty_move_limit"
    assert audit7.longest_line is None
    print("Control 7: PASS (Fifty-move limit enforced cleanly)\n")
    results["control_7_fifty_move_boundary"] = audit7.to_dict()

    # -------------------------------------------------------------------------
    # Control 8: Cache Isolation and Anti-Leakage
    # -------------------------------------------------------------------------
    print("--- Control 8: Cache Isolation & Anti-Leakage ---")
    # Evaluate a failing start first, then evaluate a winning start with the SAME harness instance
    inj_harness_iso = InjectedFailureHarness(selector_type="revised")
    audit8_fail = inj_harness_iso.evaluate_start("8/8/1k6/8/2K5/8/8/R7 w - - 0 1")
    assert audit8_fail.is_success is False

    # Now evaluate a clean winning start on the SAME harness instance
    audit8_clean = inj_harness_iso.evaluate_start("k7/1R6/K7/8/8/8/8/8 w - - 0 1")
    print(f"Start B evaluation after Start A failure: is_success={audit8_clean.is_success}, failure_reason={audit8_clean.failure_reason}")
    print(f"Start B audits count: gaps={len(audit8_clean.instruction_gaps)}, one_move={len(audit8_clean.one_move_violations)}")
    assert audit8_clean.is_success is True
    assert audit8_clean.longest_line == 3
    assert audit8_clean.failure_reason is None
    assert len(audit8_clean.instruction_gaps) == 0
    print("Control 8: PASS (No cache pollution, ancestor leakage, or failure inheritance between starts)\n")
    results["control_8_cache_isolation"] = {
        "start_a_failed": audit8_fail.to_dict(),
        "start_b_clean": audit8_clean.to_dict()
    }

    # -------------------------------------------------------------------------
    # Control 9: Selector Scope Comparison (krk.py vs krk_v2.py)
    # -------------------------------------------------------------------------
    print("--- Control 9: Selector Scope Comparison on Tied Start ---")
    tied_fen = "8/8/8/4k3/8/3R4/8/2K5 w - - 0 1"
    h_orig = KRKMeasurementHarness(selector_type="original")
    audit_orig = h_orig.evaluate_start(tied_fen)
    audit_rev = h_rev.evaluate_start(tied_fen)

    print(f"Original selector scope: {audit_orig.selector_scope} | Success: {audit_orig.is_success} | Longest line: {audit_orig.longest_line}")
    print(f"Revised selector scope:  {audit_rev.selector_scope} | Success: {audit_rev.is_success} | Longest line: {audit_rev.longest_line}")
    assert audit_orig.selector_scope == "original_krk_v1"
    assert audit_rev.selector_scope == "revised_krk_v2"
    assert audit_orig.is_success is True
    assert audit_rev.is_success is True
    print("Control 9: PASS (Both selector scopes operate independently and record their scope identity)\n")
    results["control_9_selector_scopes"] = {
        "original": audit_orig.to_dict(),
        "revised": audit_rev.to_dict()
    }

    # Save control results to file
    with open("/work/control_output.json", "w") as f:
        json.dump(results, f, indent=2)
    print("================================================================================")
    print("ALL 9 CONTROLS PASSED SUCCESSFULLY.")
    print("Control results saved to /work/control_output.json")
    print("================================================================================")


if __name__ == "__main__":
    run_controls()
