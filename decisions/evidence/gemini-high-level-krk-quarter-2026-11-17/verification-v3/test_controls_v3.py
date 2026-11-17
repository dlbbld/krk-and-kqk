#!/usr/bin/env python3
"""Standalone verification control test suite (`test_controls_v3.py`).

Provides rigorous positive and negative controls addressing all four verification-machinery
issues specified in the coordinator follow-up:
1. Fifty-move limit evaluation order independence, boundary depths, uncached reference agreement,
   and audit flag retention beneath cached ancestors.
2. Global cross-memory board repetition discovery across previously cached subtrees for White and
   Black turns, distinguishing twofold from threefold, replayable witnesses, and full export/statistic
   integration.
3. Reached board registration for empty choices (instruction gap / missing move) and failed terminal
   branches, export integrity in reached.tsv and per-start.tsv, and undefined overall statistics.
4. Replayable witness verification with actual long suffix for fifty-move limit and preserved
   continuation findings on checkmating moves.
"""

from __future__ import annotations

import os
import sys
import tempfile
from typing import Dict, List, Optional, Tuple

import chess

from krk_method import (
    MemoryState,
    MoveChoice,
    TurnDecision,
    choose_white_moves,
)
from verify_krk_v3 import (
    BoardTuple,
    StateKey,
    VerificationEngine,
    WitnessRecord,
    board_to_tuple,
    derive_and_enumerate_legal_starts,
    resolve_state_for_bt,
    run_enumeration_on_starts,
    tuple_to_board,
    tuple_to_fen,
    verify_witness_replay,
)


def test_control_1_fifty_move_cache_isolation() -> None:
    """Control 1: Fifty-move limit cache isolation, evaluation orders, exact boundaries,
    and uncached reference agreement.
    """
    print("Running Control 1: Fifty-move limit & cache isolation...")

    # 1.1 Coordinator exact reproduction position (6-move win: WK=d1, WR=e1, BK=b1)
    # FEN: 8/8/8/8/8/8/8/1k1KR3 w - - 0 1 -> bt = (3, 4, 1) -> in 0-indexed sq: d1=3, e1=4, b1=1
    board_coord = chess.Board("8/8/8/8/8/8/8/1k1KR3 w - - 0 1")
    bt_coord = board_to_tuple(board_coord)

    # Order 1: Depth 48 then Depth 0 on same engine
    e1 = VerificationEngine()
    a1 = e1.evaluate_state(bt_coord, MemoryState(), {}, {}, 48, ())
    b1 = e1.evaluate_state(bt_coord, MemoryState(), {}, {}, 0, ())
    f1 = VerificationEngine().evaluate_state(bt_coord, MemoryState(), {}, {}, 0, ())

    assert not a1.success, "Depth 48 should fail fifty-move limit"
    assert "fifty_move_limit" in a1.failure_types, "Depth 48 must report fifty_move_limit"
    assert a1.max_white_moves == 6, f"Depth 48 max_white_moves expected 6, got {a1.max_white_moves}"

    assert b1.success, f"Depth 0 after Depth 48 must succeed, got success={b1.success}, failures={b1.failure_types}"
    assert b1.max_white_moves == 6, f"Depth 0 max_white_moves expected 6, got {b1.max_white_moves}"
    assert len(b1.failure_types) == 0, f"Depth 0 failures should be empty, got {b1.failure_types}"

    assert f1.success and f1.max_white_moves == 6 and len(f1.failure_types) == 0
    assert b1.success == f1.success and b1.max_white_moves == f1.max_white_moves
    print("  ✓ 1.1 Evaluation order 1 (depth 48 then depth 0) agrees with fresh engine")

    # Order 2: Depth 0 then Depth 48 on same engine
    e2 = VerificationEngine()
    b2 = e2.evaluate_state(bt_coord, MemoryState(), {}, {}, 0, ())
    a2 = e2.evaluate_state(bt_coord, MemoryState(), {}, {}, 48, ())

    assert b2.success and b2.max_white_moves == 6 and len(b2.failure_types) == 0
    assert not a2.success and "fifty_move_limit" in a2.failure_types and a2.max_white_moves == 6
    assert a2.success == a1.success and a2.failure_types == a1.failure_types
    print("  ✓ 1.2 Evaluation order 2 (depth 0 then depth 48) agrees with order 1")

    # 1.2 Exact boundary values for 6-move win with fifty_move_limit_white = 50:
    # 44 + 6 = 50 <= 50 -> succeeds!
    # 45 + 6 = 51 > 50 -> fails!
    e_bounds = VerificationEngine(fifty_move_limit_white=50)
    for depth in (0, 40, 43, 44):
        ev = e_bounds.evaluate_state(bt_coord, MemoryState(), {}, {}, depth, ())
        assert ev.success, f"Boundary test at depth {depth} failed: {ev}"
        assert ev.max_white_moves == 6

    for depth in (45, 48, 50, 55):
        ev = e_bounds.evaluate_state(bt_coord, MemoryState(), {}, {}, depth, ())
        assert not ev.success, f"Boundary test at depth {depth} should fail, got success"
        assert "fifty_move_limit" in ev.failure_types
        assert ev.max_white_moves == 6

    # Engine cache remains clean after boundary violations:
    ev_clean = e_bounds.evaluate_state(bt_coord, MemoryState(), {}, {}, 0, ())
    assert ev_clean.success and ev_clean.max_white_moves == 6 and len(ev_clean.failure_types) == 0
    print("  ✓ 1.3 Exact boundary values confirmed (depth 44 succeeds, depth 45 fails, cache remains clean)")

    # 1.3 Agreement with bounded uncached reference
    e_cached = VerificationEngine()
    e_uncached = VerificationEngine()

    test_fens = [
        "8/8/8/8/8/8/8/1k1KR3 w - - 0 1",         # 6-move win
        "8/8/8/2R5/8/K7/8/k7 w - - 0 1",         # multi-rule selection (1.1 and 2.1)
        "8/8/8/8/8/1K6/2R5/k7 w - - 0 1",         # 1-move mate / near mate
    ]
    for fen in test_fens:
        bt_pos = board_to_tuple(chess.Board(fen))
        res_c = e_cached.evaluate_state(bt_pos, MemoryState(), {}, {}, 0, (), use_cache=True)
        res_u = e_uncached.evaluate_state(bt_pos, MemoryState(), {}, {}, 0, (), use_cache=False)

        assert res_c.success == res_u.success, f"Success mismatch on {fen}: cached={res_c.success}, uncached={res_u.success}"
        assert res_c.max_white_moves == res_u.max_white_moves, f"Move count mismatch on {fen}: cached={res_c.max_white_moves}, uncached={res_u.max_white_moves}"
        assert res_c.failure_types == res_u.failure_types, f"Failures mismatch on {fen}: cached={res_c.failure_types}, uncached={res_u.failure_types}"
        assert res_c.gap_rules == res_u.gap_rules
        assert res_c.one_move_violations == res_u.one_move_violations
        assert res_c.continuation_violations == res_u.continuation_violations
    print("  ✓ 1.4 Cached and uncached evaluations agree completely across test positions")

    # 1.4 Audit flag and violation retention beneath cached ancestors
    # Construct a synthetic chooser where state C contains an instruction gap and one-move violation
    bt_root1 = (17, 10, 0)
    bt_root2 = (17, 18, 1)
    bt_shared = (17, 19, 0)

    def audit_prop_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        target = state.target
        if target in ("1", "ROOT1"):
            # Move to shared state C
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn_r1", "syn_r1", 1, MemoryState(kind="RULE", target="SHARED_C"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="ROOT1"),
            )
        elif target == "ROOT2":
            # Move to shared state C
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c3c2"), "syn_r2", "syn_r2", 1, MemoryState(kind="RULE", target="SHARED_C"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="ROOT2"),
            )
        elif target == "SHARED_C":
            # Contains instruction gap and one-move violation
            return TurnDecision(
                choices=[],
                resolved_state=MemoryState(kind="RULE", target="SHARED_C"),
                gap_rule="GAP_SYN_9",
                gap_reason="Synthetic gap for audit retention",
                one_move_violation_rule="ONE_SYN_8",
                one_move_violation_count=0,
            )
        raise ValueError(f"Unknown {target}")

    e_audit = VerificationEngine(chooser=audit_prop_chooser)
    ev_r1 = e_audit.evaluate_state(bt_root1, MemoryState(kind="RULE", target="ROOT1"), {}, {}, 0, ())
    ev_r2 = e_audit.evaluate_state(bt_root2, MemoryState(kind="RULE", target="ROOT2"), {}, {}, 0, ())

    assert "instruction_gap" in ev_r1.failure_types and "instruction_gap" in ev_r2.failure_types
    assert "GAP_SYN_9" in ev_r1.gap_rules and "GAP_SYN_9" in ev_r2.gap_rules
    assert ("ONE_SYN_8", 0) in ev_r1.one_move_violations and ("ONE_SYN_8", 0) in ev_r2.one_move_violations
    print("  ✓ 1.5 Audit flags and violation sets cleanly retained under multiple cached ancestors")


def test_control_2_global_cross_memory_repetition() -> None:
    """Control 2: Global cross-memory repetition detection for White and Black turns,
    distinguishing twofold from threefold, replayable witness verification, and integration
    into affected start outcomes and statistics.
    """
    print("Running Control 2: Global cross-memory repetition...")

    # bt_W1: WK=b3 (17), WR=c2 (10), BK=a1 (0) -> FEN: 8/8/8/8/8/1K6/2R5/k7 w - - 0 1
    # bt_W2: WK=b3 (17), WR=c3 (18), BK=b1 (1) -> FEN: 8/8/8/8/8/1K6/8/1kR5 w - - 0 1
    bt_W1 = (17, 10, 0)
    bt_W2 = (17, 18, 1)

    # 2.1 Distinguishing twofold from threefold
    # Visits bt_W1 under state S1, moves to S2 on bt_W2, moves back to bt_W1 under S3, then mates!
    # bt_W1 occurs exactly twice; threefold repetition does NOT occur!
    def twofold_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        target = state.target
        if target in ("1", "S1"):
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn1", "syn1", 1, MemoryState(kind="RULE", target="S2"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S1"),
            )
        elif target == "S2":
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c3c2"), "syn2", "syn2", 1, MemoryState(kind="RULE", target="S3"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S2"),
            )
        elif target == "S3":
            # Mate with c2c1#
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c1"), "syn_mate", "syn_mate", 1, MemoryState(kind="TERMINAL", target="MATE"), False, False)],
                resolved_state=MemoryState(kind="RULE", target="S3"),
            )
        raise ValueError(f"Unknown {target}")

    e_twofold = VerificationEngine(chooser=twofold_chooser)
    ev_twofold = e_twofold.evaluate_state(bt_W1, MemoryState(kind="RULE", target="S1"), {}, {}, 0, ())
    twofold_flag, threefold_flag, _ = e_twofold.check_global_board_repetitions()

    assert ev_twofold.success, "Twofold position should succeed"
    assert ev_twofold.max_white_moves == 3, f"Expected 3 White moves, got {ev_twofold.max_white_moves}"
    assert twofold_flag is True, "Twofold repetition must be detected"
    assert threefold_flag is False, "Threefold repetition must NOT be flagged for twofold occurrence"
    print("  ✓ 2.1 Twofold repetition correctly distinguished from threefold (twofold=True, threefold=False, success=True)")

    # 2.2 Cross-memory White turn threefold repetition across previously cached subtrees
    # State transitions: S1(bt_W1) -> S2(bt_W2) -> S3(bt_W1) -> S4(bt_W2) -> S1(bt_W1)
    def threefold_w_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        target = state.target
        if target in ("1", "S1"):
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn1", "syn1", 1, MemoryState(kind="RULE", target="S2"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S1"),
            )
        elif target == "S2":
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c3c2"), "syn2", "syn2", 1, MemoryState(kind="RULE", target="S3"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S2"),
            )
        elif target == "S3":
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn3", "syn3", 1, MemoryState(kind="RULE", target="S4"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S3"),
            )
        elif target == "S4":
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c3c2"), "syn4", "syn4", 1, MemoryState(kind="RULE", target="S1"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S4"),
            )
        raise ValueError(f"Unknown {target}")

    # Run full enumeration integration test on this chooser
    with tempfile.TemporaryDirectory() as tmpdir:
        ps_path = os.path.join(tmpdir, "per-start.tsv")
        r_path = os.path.join(tmpdir, "reached.tsv")
        p_path = os.path.join(tmpdir, "progress.json")

        summary_w = run_enumeration_on_starts(
            starts=[bt_W1],
            total_expected_starts=1,
            chooser=threefold_w_chooser,
            per_start_path=ps_path,
            reached_path=r_path,
            progress_path=p_path,
            verbose=False,
        )

        assert summary_w["failed_starts"] == 1, "Affected start must be marked failed"
        assert summary_w["successful_starts"] == 0
        assert summary_w["max_L"] is None, "Overall max_L must be undefined on failure"
        assert summary_w["mean_L"] is None, "Overall mean_L must be undefined on failure"
        assert summary_w["threefold_possible"] is True

        with open(ps_path) as f:
            lines = f.readlines()
        assert len(lines) == 1
        fen_out, l_out, moves_out = lines[0].strip().split("\t")
        assert l_out == "-", f"Expected '-' for failed start length in per-start.tsv, got '{l_out}'"
        assert moves_out == "c2c3", f"Expected 'c2c3' permitted initial move, got '{moves_out}'"

        # Check replayable witness
        witness_dict = summary_w["witnesses"]
        assert "failure:threefold_repetition" in witness_dict
        w_raw = witness_dict["failure:threefold_repetition"]
        w_obj = WitnessRecord(
            category=w_raw["category"],
            subkey=w_raw["subkey"],
            root_fen=w_raw["root_fen"],
            root_state_desc=w_raw["root_state"],
            prefix_moves=tuple(w_raw["prefix_moves"]),
            finding_fen=w_raw["finding_fen"],
            finding_state_desc=w_raw["finding_state"],
            rule=w_raw["rule"],
            quoted_instruction=w_raw["quoted_instruction"],
            detail=w_raw["detail"],
            continuation_moves=tuple(w_raw["continuation_moves"]),
            repetition_locations=tuple((loc["ply"], loc["turn"], loc["fen"]) for loc in w_raw["repetition_locations"]),
        )
        assert verify_witness_replay(w_obj, chooser=threefold_w_chooser)
    print("  ✓ 2.2 White turn threefold repetition integrated into exports, statistics undefined, witness verified")

    # 2.3 Cross-memory Black turn repetition across previously cached subtrees
    # Black board repeats 3 times on Black's turn to move
    def threefold_b_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        target = state.target
        if target in ("1", "S1"):
            # c2c3 -> Black board (b3, c3, a1) occ 1. Black plays a1b1
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn1", "syn1", 1, MemoryState(kind="RULE", target="S2"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S1"),
            )
        elif target == "S2":
            # c3c2 -> Black board (b3, c2, b1). Black plays b1a1
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c3c2"), "syn2", "syn2", 1, MemoryState(kind="RULE", target="S3"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S2"),
            )
        elif target == "S3":
            # c2c3 -> Black board (b3, c3, a1) occ 2. Black plays a1b1
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn3", "syn3", 1, MemoryState(kind="RULE", target="S4"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S3"),
            )
        elif target == "S4":
            # c3c2 -> Black plays b1a1
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c3c2"), "syn4", "syn4", 1, MemoryState(kind="RULE", target="S5"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S4"),
            )
        elif target == "S5":
            # c2c3 -> Black board (b3, c3, a1) occ 3!
            return TurnDecision(
                choices=[MoveChoice(chess.Move.from_uci("c2c3"), "syn5", "syn5", 1, MemoryState(kind="RULE", target="S2"), True, False)],
                resolved_state=MemoryState(kind="RULE", target="S5"),
            )
        raise ValueError(f"Unknown {target}")

    with tempfile.TemporaryDirectory() as tmpdir:
        ps_path_b = os.path.join(tmpdir, "per-start-b.tsv")
        r_path_b = os.path.join(tmpdir, "reached-b.tsv")
        p_path_b = os.path.join(tmpdir, "progress-b.json")

        summary_b = run_enumeration_on_starts(
            starts=[bt_W1],
            total_expected_starts=1,
            chooser=threefold_b_chooser,
            per_start_path=ps_path_b,
            reached_path=r_path_b,
            progress_path=p_path_b,
            verbose=False,
        )

        assert summary_b["failed_starts"] == 1
        assert summary_b["max_L"] is None and summary_b["mean_L"] is None
        assert summary_b["threefold_possible"] is True

        with open(ps_path_b) as f:
            line_b = f.readline().strip()
        assert "\t-\tc2c3" in line_b

        w_raw_b = summary_b["witnesses"]["failure:threefold_repetition"]
        w_obj_b = WitnessRecord(
            category=w_raw_b["category"],
            subkey=w_raw_b["subkey"],
            root_fen=w_raw_b["root_fen"],
            root_state_desc=w_raw_b["root_state"],
            prefix_moves=tuple(w_raw_b["prefix_moves"]),
            finding_fen=w_raw_b["finding_fen"],
            finding_state_desc=w_raw_b["finding_state"],
            rule=w_raw_b["rule"],
            quoted_instruction=w_raw_b["quoted_instruction"],
            detail=w_raw_b["detail"],
            continuation_moves=tuple(w_raw_b["continuation_moves"]),
            repetition_locations=tuple((loc["ply"], loc["turn"], loc["fen"]) for loc in w_raw_b["repetition_locations"]),
        )
        assert verify_witness_replay(w_obj_b, chooser=threefold_b_chooser)
    print("  ✓ 2.3 Black turn repetition across cached subtrees integrated and witness verified")


def test_control_3_reached_boards_and_export_integrity() -> None:
    """Control 3: Reached White board registration for empty choices (instruction gap / missing move)
    and failed terminal branches, export completeness in reached.tsv, and undefined statistics.
    """
    print("Running Control 3: Reached boards & export integrity...")

    bt_gap = (17, 10, 0)
    fen_gap = tuple_to_fen(bt_gap, chess.WHITE)

    # 3.1 Board with no choices (instruction gap)
    def empty_choice_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        return TurnDecision(
            choices=[],
            resolved_state=MemoryState(kind="RULE", target="GAP_RULE_X"),
            gap_rule="GAP_RULE_X",
            gap_reason="Simulated empty choices instruction gap",
        )

    with tempfile.TemporaryDirectory() as tmpdir:
        ps_path = os.path.join(tmpdir, "ps.tsv")
        r_path = os.path.join(tmpdir, "r.tsv")
        p_path = os.path.join(tmpdir, "p.json")

        summary = run_enumeration_on_starts(
            starts=[bt_gap],
            total_expected_starts=1,
            chooser=empty_choice_chooser,
            per_start_path=ps_path,
            reached_path=r_path,
            progress_path=p_path,
            verbose=False,
        )

        assert summary["failed_starts"] == 1
        assert summary["max_L"] is None and summary["mean_L"] is None

        # Verify reached.tsv contains fen_gap even though choices was empty!
        with open(r_path) as f:
            r_lines = f.readlines()
        fen_in_reached = any(line.startswith(fen_gap) for line in r_lines)
        assert fen_in_reached, f"Reached board {fen_gap} missing from reached.tsv when choices empty!"

        # Verify per-start.tsv has '-'
        with open(ps_path) as f:
            ps_lines = f.readlines()
        assert len(ps_lines) == 1
        assert ps_lines[0].startswith(fen_gap)
        assert "\t-\t" in ps_lines[0] or ps_lines[0].strip().endswith("\t-")
    print("  ✓ 3.1 Empty-choice board cleanly registered in reached.tsv and per-start.tsv marked '-'")

    # 3.2 Failed terminal branch (non-mating terminal move)
    # White plays c2c3 under terminal rule that does not mate; Black replies to a1b1, reaching bt_W2!
    bt_start = (17, 10, 0)
    bt_reached_after_reply = (17, 18, 1)
    fen_reached_after_reply = tuple_to_fen(bt_reached_after_reply, chess.WHITE)

    def non_mating_term_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        return TurnDecision(
            choices=[MoveChoice(chess.Move.from_uci("c2c3"), "5.R1", "5.R1", 5, MemoryState(kind="TERMINAL", target="MATE"), False, False)],
            resolved_state=MemoryState(kind="RULE", target="5.R1"),
        )

    with tempfile.TemporaryDirectory() as tmpdir:
        ps_path_term = os.path.join(tmpdir, "ps-term.tsv")
        r_path_term = os.path.join(tmpdir, "r-term.tsv")
        p_path_term = os.path.join(tmpdir, "p-term.json")

        summary_term = run_enumeration_on_starts(
            starts=[bt_start],
            total_expected_starts=1,
            chooser=non_mating_term_chooser,
            per_start_path=ps_path_term,
            reached_path=r_path_term,
            progress_path=p_path_term,
            verbose=False,
        )

        assert summary_term["failed_starts"] == 1
        assert "non_mating_terminal_move" in summary_term["failure_start_counts"]

        # Verify White board reached after Black's reply on failed branch IS in reached.tsv
        with open(r_path_term) as f:
            r_lines_term = f.readlines()
        fen_after_in_r = any(line.startswith(fen_reached_after_reply) for line in r_lines_term)
        assert fen_after_in_r, f"White board {fen_reached_after_reply} on failed branch missing from reached.tsv!"
    print("  ✓ 3.2 White boards reached after Black replies on failed terminal branch recorded in reached.tsv")

    # 3.3 Undefined overall statistics on incomplete work
    # Running 1 start when total_expected_starts is 2
    with tempfile.TemporaryDirectory() as tmpdir:
        ps_path_inc = os.path.join(tmpdir, "ps-inc.tsv")
        r_path_inc = os.path.join(tmpdir, "r-inc.tsv")
        p_path_inc = os.path.join(tmpdir, "p-inc.json")

        # Position that succeeds intrinsically
        board_succ = chess.Board("8/8/8/8/8/8/8/1k1KR3 w - - 0 1")
        summary_inc = run_enumeration_on_starts(
            starts=[board_to_tuple(board_succ)],
            total_expected_starts=2,  # Incomplete! Only 1 of 2 provided
            chooser=choose_white_moves,
            per_start_path=ps_path_inc,
            reached_path=r_path_inc,
            progress_path=p_path_inc,
            verbose=False,
        )

        assert summary_inc["complete"] is False, "Work must be flagged incomplete"
        assert summary_inc["successful_starts"] == 1
        assert summary_inc["failed_starts"] == 0
        assert summary_inc["max_L"] is None, "max_L must be undefined on incomplete work"
        assert summary_inc["mean_L"] is None, "mean_L must be undefined on incomplete work"
    print("  ✓ 3.3 Overall statistics remain undefined (None) when required work is incomplete")


def test_control_4_replayable_witnesses() -> None:
    """Control 4: Replayable witnesses with actual long suffixes for fifty-move limit
    and preserved continuation findings on checkmating moves.
    """
    print("Running Control 4: Replayable witnesses & suffix reconstruction...")

    # 4.1 Fifty-move limit witness has actual long suffix moves, not empty
    bt_coord = board_to_tuple(chess.Board("8/8/8/8/8/8/8/1k1KR3 w - - 0 1"))
    e_50 = VerificationEngine()
    ev_50 = e_50.evaluate_state(bt_coord, MemoryState(), {}, {}, 48, ())
    assert not ev_50.success
    assert ("failure", "fifty_move_limit") in e_50.witnesses

    w_50 = e_50.witnesses[("failure", "fifty_move_limit")]
    assert len(w_50.continuation_moves) > 0, "Fifty-move witness continuation_moves must not be empty!"
    assert len(w_50.continuation_moves) == 11, f"Expected 11 half-moves suffix to checkmate, got {len(w_50.continuation_moves)}"

    # Verify witness replayability
    assert verify_witness_replay(w_50, chooser=choose_white_moves)
    print(f"  ✓ 4.1 Fifty-move witness contains actual long suffix ({len(w_50.continuation_moves)} moves) and replays to mate")

    # 4.2 Preserving continuation findings when a move delivers checkmate
    # Rule 5.R2(1) delivering checkmate
    board_mate = chess.Board("8/8/8/8/8/1K6/2R5/k7 w - - 0 1")
    bt_mate = board_to_tuple(board_mate)

    def mate_with_continuation_chooser(board: chess.Board, state: MemoryState) -> TurnDecision:
        # Move c2c1 delivers mate under rule 5.R2(1), whose rule text requires continuation
        return TurnDecision(
            choices=[MoveChoice(chess.Move.from_uci("c2c1"), "5.R2", "5.R2(1)", 5, MemoryState(kind="RULE", target="5.R2"), True, False)],
            resolved_state=MemoryState(kind="RULE", target="5.R2"),
        )

    e_cont = VerificationEngine(chooser=mate_with_continuation_chooser)
    ev_cont = e_cont.evaluate_state(bt_mate, MemoryState(kind="RULE", target="5.R2"), {}, {}, 0, ())

    assert ev_cont.success, "Move delivering checkmate is successful"
    assert "5.R2(1)" in ev_cont.continuation_violations, "Continuation finding must NOT be suppressed by checkmate"
    assert ("continuation", "5.R2(1)") in e_cont.witnesses
    w_cont = e_cont.witnesses[("continuation", "5.R2(1)")]
    assert verify_witness_replay(w_cont, chooser=mate_with_continuation_chooser)
    print("  ✓ 4.2 Continuation violation preserved on checkmate and replayable witness verified")


def main() -> None:
    print("=" * 70)
    print("STARTING STANDALONE VERIFICATION CONTROLS (v3)")
    print("=" * 70)

    test_control_1_fifty_move_cache_isolation()
    test_control_2_global_cross_memory_repetition()
    test_control_3_reached_boards_and_export_integrity()
    test_control_4_replayable_witnesses()

    print("=" * 70)
    print("ALL STANDALONE CONTROLS PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    main()
