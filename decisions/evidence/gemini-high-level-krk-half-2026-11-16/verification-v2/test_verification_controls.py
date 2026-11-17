#!/usr/bin/env python3
"""
Standalone executable positive and negative controls for the KRK half-board
measurement and verification machinery (/work/run_enumeration_v2.py).

Verifies all 7 coordinator requirements:
1. Control 1: Explicit legality checking, missing moves, instruction gaps, and
   non-masking of sibling failures (direct and cached Black-board paths).
2. Control 2: One-move (*) rule audit (0 moves and >1 moves) and separation of
   continuation-rule checkmates vs. continuation-rule stalemates.
3. Control 3: Both-turn board-history repetition (twofold vs. threefold across
   distinct MethodStates in a pure DAG, plus directed cycles), validating
   DAG-invariant pruning against the unpruned BFS reference.
4. Control 4: Fifty-move / zero-clock boundary (L = 50 succeeds, L = 51 fails
   with fifty_move_exceeded, plus exact boundary K vs. K-1 on real KRK lines).
5. Control 5: Output completeness (reached.tsv empty move sets, per-start.tsv
   failed starts), undefined all-start statistics when any start fails,
   incomplete-run protection, and dynamic start-count derivation.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from typing import Dict, List, Tuple

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
if WORK_DIR not in sys.path:
    sys.path.insert(0, WORK_DIR)

import chess

from krk_method import (
    InstructionGap,
    MethodState,
    SelectedMove,
    TurnResult,
    get_permitted_moves,
)
from run_enumeration_v2 import (
    encode_pos,
    enumerate_legal_starts_with_stats,
    pos_id_to_fen,
    run_analysis,
    write_outputs,
)


def _start_tuple_from_fen(fen: str) -> Tuple[int, str]:
    b = chess.Board(fen)
    wk = list(b.pieces(chess.KING, chess.WHITE))[0]
    wr = list(b.pieces(chess.ROOK, chess.WHITE))[0]
    bk = list(b.pieces(chess.KING, chess.BLACK))[0]
    return encode_pos(wk, wr, bk), b.fen()


def test_control_1_failures_legality_and_caching() -> None:
    print("Running Control 1: Legality check, sibling failure non-masking, cached Black boards, and move-2 gaps...")

    # 1A: Illegal move alongside a legal mating move on Kd6, Ra7, kd8
    start_1a = _start_tuple_from_fen("3k4/R7/3K4/8/8/8/8/8 w - - 0 1")

    def selector_1a(board: chess.Board, state: MethodState) -> TurnResult:
        res = get_permitted_moves(board, state)
        # Inject an illegal king move d6->d7 (adjacent to Black king on d8) alongside Ra8#
        illegal_sm = SelectedMove(
            move=chess.Move.from_uci("d6d7"),
            rule="2.R6",
            companion_rule="2.R6",
            phase=2,
            next_state=MethodState("2.R1", "rank"),
            is_one_move_rule=True,
            text_requires_reply_and_continuation=True,
        )
        res.moves.append(illegal_sm)
        return res

    res_1a = run_analysis(starts_override=[start_1a], selector_fn=selector_1a)
    assert res_1a.successful_starts == 0, "1A: Start with illegal move alongside mate must fail"
    assert res_1a.start_l_values[start_1a[0]] is None, "1A: L(s) must be None"
    assert res_1a.all_starts_max_l is None and res_1a.all_starts_mean_l is None
    assert start_1a[0] in res_1a.failure_affected_starts["illegal_move"]
    assert "d6d7" in res_1a.failure_witnesses["illegal_move"].full_line_str

    # 1B: Sibling failure non-masking (immediate stalemate + delayed rook loss + mate)
    # On Ka6, Rb2, ka8 (k7/8/K7/8/8/8/1R6/8 w - - 0 1):
    # - b2a2 (Ra2#) is immediate checkmate
    # - b2b7 (Rb7) is immediate stalemate (ka8 has no legal moves, not in check)
    # - b2b8 (Rb8+) leaves the rook unguarded on b8 so Black plays a8b8 (loss_of_rook)
    start_1b = _start_tuple_from_fen("k7/8/K7/8/8/8/1R6/8 w - - 0 1")

    def selector_1b(board: chess.Board, state: MethodState) -> TurnResult:
        nxt = MethodState("2.R1", "rank")
        return TurnResult(
            moves=[
                SelectedMove(chess.Move.from_uci("b2a2"), "2.F4", "2.F4", 2, nxt, False, False),
                SelectedMove(chess.Move.from_uci("b2b7"), "1.2", "1.2", 1, nxt, False, True),
                SelectedMove(chess.Move.from_uci("b2b8"), "1.2", "1.2", 1, nxt, False, True),
            ]
        )

    res_1b = run_analysis(starts_override=[start_1b], selector_fn=selector_1b)
    assert res_1b.successful_starts == 0
    assert start_1b[0] in res_1b.failure_affected_starts["stalemate"], "1B: Immediate stalemate must be recorded"
    assert start_1b[0] in res_1b.failure_affected_starts["loss_of_rook"], "1B: Sibling rook loss must NOT be masked by immediate stalemate"

    # 1C: Direct vs. cached Black-board path for rook loss
    # Start 1: Ka1, Rb2, kc4 -> plays Rb3 (attacked by kc4, unguarded) under state 2.R1
    # Start 2: Ka1, Rb6, kc4 -> plays Rb3 (same resulting Black board!) under state 2.F1
    s1_1c = _start_tuple_from_fen("8/8/8/8/2k5/8/1R6/K7 w - - 0 1")
    s2_1c = _start_tuple_from_fen("8/8/1R6/8/2k5/8/8/K7 w - - 0 1")

    def selector_1c(board: chess.Board, state: MethodState) -> TurnResult:
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        target = chess.B3
        nxt = (
            MethodState("2.R1", "rank")
            if wr == chess.B2
            else MethodState("2.F1", "file")
        )
        return TurnResult(
            moves=[
                SelectedMove(
                    chess.Move(wr, target), "2.R1", "2.R1", 2, nxt, True, True
                )
            ]
        )

    res_1c = run_analysis(starts_override=[s1_1c, s2_1c], selector_fn=selector_1c)
    assert res_1c.successful_starts == 0
    assert res_1c.failure_affected_starts["loss_of_rook"] == {
        s1_1c[0],
        s2_1c[0],
    }, "1C: Both direct and cached Black-board paths must detect loss_of_rook"

    # 1D: Instruction gap at move 2, prefix witness, and reached.tsv empty move set
    start_1d = _start_tuple_from_fen("8/8/8/8/8/2k5/R7/2K5 w - - 0 1")

    def selector_1d(board: chess.Board, state: MethodState) -> TurnResult:
        if state.pointer == "START":
            return get_permitted_moves(board, state)
        # At move 2, return an InstructionGap and 0 moves
        return TurnResult(
            moves=[],
            gaps=[
                InstructionGap(
                    rule="2.R3", reason="Injected test gap on move 2"
                )
            ],
        )

    res_1d = run_analysis(starts_override=[start_1d], selector_fn=selector_1d)
    assert res_1d.successful_starts == 0
    assert start_1d[0] in res_1d.gap_affected_starts_by_rule["2.R3"]
    w_gap = res_1d.gap_witnesses_by_rule["2.R3"]
    assert w_gap.witness_move_number == 2, f"1D: Expected move 2 witness, got {w_gap.witness_move_number}"
    assert len(w_gap.prefix_tokens) == 2 and w_gap.prefix_tokens[0].startswith("1. a2a3:2.R4")

    tmp_dir = tempfile.mkdtemp(prefix="krk_ctrl_1d_")
    try:
        write_outputs(res_1d, output_dir=tmp_dir)
        with open(os.path.join(tmp_dir, "reached.tsv"), "r", encoding="utf-8") as f:
            reached_lines = f.read().splitlines()
        empty_move_lines = [ln for ln in reached_lines if ln.endswith("\t")]
        assert len(empty_move_lines) >= 1, "1D: reached.tsv must include reached boards with empty move sets"
    finally:
        shutil.rmtree(tmp_dir)

    print("  Control 1 PASSED.")


def test_control_2_one_move_and_continuation_audits() -> None:
    print("Running Control 2: One-move (*) violations and continuation-rule checkmate vs. stalemate separation...")

    # 2A: One-move (*) violation at move 2
    start_2a = _start_tuple_from_fen("8/8/8/8/8/2k5/R7/2K5 w - - 0 1")

    def selector_2a(board: chess.Board, state: MethodState) -> TurnResult:
        res = get_permitted_moves(board, state)
        if state.pointer != "START":
            # Inject a 2-move violation on rule 2.R3
            wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
            m1 = chess.Move(wr, chess.H3)
            m2 = chess.Move(wr, chess.G3)
            res.one_move_violations.append(("2.R3", 2, [m1, m2]))
        return res

    res_2a = run_analysis(starts_override=[start_2a], selector_fn=selector_2a)
    assert "2.R3" in res_2a.one_move_states_by_rule
    assert start_2a[0] in res_2a.one_move_affected_starts_by_rule["2.R3"]
    w_om = res_2a.one_move_witnesses_by_rule["2.R3"]
    assert w_om.witness_move_number == 2
    assert w_om.prefix_tokens[0] == "1. a2a3:2.R4"

    # 2B-1 (Positive Control): On real KRK positions (Kg6, Rh2, kh8 and Kg6, Rg1, kh8),
    # 1. Rh7+ (1.1) and 1. Rh1+ (1.3) leave 1... Kg8 legal, so neither ends the game
    # prematurely in Phase 1.
    s_real_1_1 = _start_tuple_from_fen("7k/8/6K1/8/8/8/7R/8 w - - 0 1")
    s_real_1_3 = _start_tuple_from_fen("7k/8/6K1/8/8/8/8/6R1 w - - 0 1")
    res_2b_real = run_analysis(starts_override=[s_real_1_1, s_real_1_3])
    assert res_2b_real.successful_starts == 2
    assert res_2b_real.strict_continuation_successful_starts == 2
    assert not res_2b_real.cont_checkmates_by_rule
    assert not res_2b_real.cont_stalemates_by_rule

    # 2B-2 (Negative Control): Inject a checkmate under rule 1.3 (text_requires_reply_and_continuation=True)
    # on Kd6, Ra7, kd8 and a stalemate under rule 1.2 (text_requires_reply_and_continuation=True)
    # on Ka6, Rb2, ka8. Verify cont_checkmates and cont_stalemates are recorded separately,
    # and strict_continuation_successful_starts excludes the continuation-checkmate start!
    s_cm_1_3 = _start_tuple_from_fen("3k4/R7/3K4/8/8/8/8/8 w - - 0 1")
    s_sm_1_2 = _start_tuple_from_fen("k7/8/K7/8/8/8/1R6/8 w - - 0 1")

    def selector_2b_mix(board: chess.Board, state: MethodState) -> TurnResult:
        if board.fen() == s_cm_1_3[1]:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move.from_uci("a7a8"),
                        "1.3",
                        "1.3",
                        1,
                        MethodState("1.1", None),
                        False,
                        True,
                    )
                ]
            )
        if board.fen() == s_sm_1_2[1]:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move.from_uci("b2b7"),
                        "1.2",
                        "1.2",
                        1,
                        MethodState("1.1", None),
                        False,
                        True,
                    )
                ]
            )
        return get_permitted_moves(board, state)

    res_2b_mix = run_analysis(
        starts_override=[s_cm_1_3, s_sm_1_2], selector_fn=selector_2b_mix
    )
    assert res_2b_mix.successful_starts == 1, "2B-2: Checkmate start succeeds in chess mating cohort"
    assert res_2b_mix.strict_continuation_successful_starts == 0, (
        "2B-2: Strict continuation cohort must exclude start that mated under a continuation-requiring rule"
    )
    assert "1.3" in res_2b_mix.cont_checkmates_by_rule
    assert "1.3" not in res_2b_mix.cont_stalemates_by_rule
    assert "1.2" in res_2b_mix.cont_stalemates_by_rule
    assert "1.2" not in res_2b_mix.cont_checkmates_by_rule
    assert s_sm_1_2[0] in res_2b_mix.failure_affected_starts["stalemate"]

    print("  Control 2 PASSED.")


def test_control_3_repetitions_cycles_and_pruning_validation() -> None:
    print("Running Control 3: Both-turn repetitions (2-fold vs. 3-fold in DAG and cycles) and pruned vs. unpruned validation...")

    # 3A: Direct cycle in state graph
    start_3a = _start_tuple_from_fen("3k4/R7/3K4/8/8/8/8/8 w - - 0 1")

    def selector_3a_cycle(board: chess.Board, state: MethodState) -> TurnResult:
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        target = chess.B7 if wr == chess.A7 else chess.A7
        return TurnResult(
            moves=[
                SelectedMove(
                    chess.Move(wr, target),
                    "2.R7",
                    "2.R7",
                    2,
                    MethodState("2.R1", "rank"),
                    True,
                    True,
                )
            ]
        )

    res_3a_pruned = run_analysis(
        starts_override=[start_3a],
        selector_fn=selector_3a_cycle,
        use_dag_pruning=True,
    )
    res_3a_unpruned = run_analysis(
        starts_override=[start_3a],
        selector_fn=selector_3a_cycle,
        use_dag_pruning=False,
    )
    assert res_3a_pruned.has_threefold and res_3a_unpruned.has_threefold
    assert res_3a_pruned.successful_starts == 0 and res_3a_unpruned.successful_starts == 0
    assert start_3a[0] in res_3a_pruned.failure_affected_starts["non_terminating_cycle"]
    assert start_3a[0] in res_3a_pruned.failure_affected_starts["threefold_repetition"]

    # 3B-1: Acyclic 2-fold repetition (without 3-fold) across distinct MethodStates
    # Start on Kd6, Ra7, kd8:
    # - At START: play Ra7->Rb7 (next_state = "1.1"); if Black plays d8->c8, play Rb7->Ra7 (next_state = "PHASE_2_ENTER");
    #   if Black plays c8->d8, we are back at (Kd6, Ra7, kd8) in state "PHASE_2_ENTER" (2nd occurrence of both W and B boards!).
    # - At PHASE_2_ENTER (and all other states): use true get_permitted_moves -> mates immediately with Ra8#!
    def selector_3b_twofold_only(
        board: chess.Board, state: MethodState
    ) -> TurnResult:
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        if state.pointer == "START" and wr == chess.A7:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.A7, chess.B7),
                        "1.2",
                        "1.2",
                        1,
                        MethodState("1.1", None),
                        False,
                        True,
                    )
                ]
            )
        if state.pointer == "1.1" and wr == chess.B7:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.B7, chess.A7),
                        "1.3",
                        "1.3",
                        1,
                        MethodState("PHASE_2_ENTER", None),
                        False,
                        True,
                    )
                ]
            )
        return get_permitted_moves(board, state)

    res_3b1_pruned = run_analysis(
        starts_override=[start_3a],
        selector_fn=selector_3b_twofold_only,
        use_dag_pruning=True,
    )
    res_3b1_unpruned = run_analysis(
        starts_override=[start_3a],
        selector_fn=selector_3b_twofold_only,
        use_dag_pruning=False,
    )
    assert res_3b1_pruned.has_twofold and not res_3b1_pruned.has_threefold
    assert res_3b1_pruned.twofold_affected_starts == {start_3a[0]}
    assert res_3b1_pruned.threefold_affected_starts == set()
    assert res_3b1_pruned.successful_starts == 1, "3B-1: Twofold-only start that mates must succeed"
    assert (
        res_3b1_pruned.twofold_affected_starts
        == res_3b1_unpruned.twofold_affected_starts
    )
    assert (
        res_3b1_pruned.threefold_affected_starts
        == res_3b1_unpruned.threefold_affected_starts
    )

    # 3B-2: Acyclic 3-fold repetition across 3 distinct MethodStates in a pure DAG (0 cycles!)
    # Extend 3B-1 by one more reversible shuttle from PHASE_2_ENTER -> 2.R1 -> 2.R5_POST_CHECK, then mate!
    def selector_3b_threefold_dag(
        board: chess.Board, state: MethodState
    ) -> TurnResult:
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        if state.pointer == "START" and wr == chess.A7:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.A7, chess.B7),
                        "1.2",
                        "1.2",
                        1,
                        MethodState("1.1", None),
                        False,
                        True,
                    )
                ]
            )
        if state.pointer == "1.1" and wr == chess.B7:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.B7, chess.A7),
                        "1.3",
                        "1.3",
                        1,
                        MethodState("PHASE_2_ENTER", None),
                        False,
                        True,
                    )
                ]
            )
        if state.pointer == "PHASE_2_ENTER" and wr == chess.A7:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.A7, chess.B7),
                        "2.R7",
                        "2.R7",
                        2,
                        MethodState("2.R1", "rank"),
                        True,
                        True,
                    )
                ]
            )
        if state.pointer == "2.R1" and wr == chess.B7:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.B7, chess.A7),
                        "2.R7",
                        "2.R7",
                        2,
                        MethodState("2.R5_POST_CHECK", "rank"),
                        True,
                        True,
                    )
                ]
            )
        return get_permitted_moves(board, state)

    res_3b2_pruned = run_analysis(
        starts_override=[start_3a],
        selector_fn=selector_3b_threefold_dag,
        use_dag_pruning=True,
    )
    res_3b2_unpruned = run_analysis(
        starts_override=[start_3a],
        selector_fn=selector_3b_threefold_dag,
        use_dag_pruning=False,
    )
    assert (
        "non_terminating_cycle" not in res_3b2_pruned.failure_affected_starts
    ), "3B-2: Graph is a pure DAG (no cycle)"
    assert res_3b2_pruned.has_threefold and res_3b2_unpruned.has_threefold
    assert res_3b2_pruned.threefold_affected_starts == {start_3a[0]}
    assert res_3b2_pruned.successful_starts == 0, (
        "3B-2: Acyclic threefold repetition must fail the start!"
    )
    assert (
        start_3a[0]
        in res_3b2_pruned.failure_affected_starts["threefold_repetition"]
    )
    assert res_3b2_pruned.start_l_values[start_3a[0]] is None
    assert (
        res_3b2_pruned.threefold_affected_starts
        == res_3b2_unpruned.threefold_affected_starts
    )

    # 3B-3: Black-turn-only acyclic 3-fold repetition in a pure DAG where NO White board repeats!
    # Path visits 5 distinct White boards:
    # W1=(Kd6,Ra7,kb8)[START] --Ra7d7--> B0=(Kd6,Rd7,kb8)[1.1] (1st B0)
    # --b8a8--> W2=(Kd6,Rd7,ka8)[1.1] --Rd7e7--> (Kd6,Re7,ka8) --a8b8--> W3=(Kd6,Re7,kb8)[PHASE_2_ENTER]
    # --Re7d7--> B0=(Kd6,Rd7,kb8)[2.R1] (2nd B0)
    # --b8c8--> W4=(Kd6,Rd7,kc8)[2.R1] --Rd7f7--> (Kd6,Rf7,kc8) --c8b8--> W5=(Kd6,Rf7,kb8)[2.R5_POST_CHECK]
    # --Rf7d7--> B0=(Kd6,Rd7,kb8)[2.F1] (3rd B0!)
    start_3b3 = _start_tuple_from_fen("1k6/R7/3K4/8/8/8/8/8 w - - 0 1")

    def selector_3b3_black_turn(
        board: chess.Board, state: MethodState
    ) -> TurnResult:
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        bk = list(board.pieces(chess.KING, chess.BLACK))[0]
        if state.pointer == "START" and wr == chess.A7 and bk == chess.B8:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.A7, chess.D7),
                        "1.2",
                        "1.2",
                        1,
                        MethodState("1.1", None),
                        False,
                        True,
                    )
                ]
            )
        if state.pointer == "1.1" and wr == chess.D7 and bk == chess.A8:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.D7, chess.E7),
                        "1.3",
                        "1.3",
                        1,
                        MethodState("PHASE_2_ENTER", None),
                        False,
                        True,
                    )
                ]
            )
        if state.pointer == "PHASE_2_ENTER" and wr == chess.E7 and bk == chess.B8:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.E7, chess.D7),
                        "2.R7",
                        "2.R7",
                        2,
                        MethodState("2.R1", "rank"),
                        True,
                        True,
                    )
                ]
            )
        if state.pointer == "2.R1" and wr == chess.D7 and bk == chess.C8:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.D7, chess.F7),
                        "2.R7",
                        "2.R7",
                        2,
                        MethodState("2.R5_POST_CHECK", "rank"),
                        True,
                        True,
                    )
                ]
            )
        if state.pointer == "2.R5_POST_CHECK" and wr == chess.F7 and bk == chess.B8:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move(chess.F7, chess.D7),
                        "2.F7",
                        "2.F7",
                        2,
                        MethodState("2.F1", "file"),
                        True,
                        True,
                    )
                ]
            )
        # All other states mate in 1 along rank 8
        target = chess.square(chess.square_file(wr), 7)
        return TurnResult(
            moves=[
                SelectedMove(
                    chess.Move(wr, target),
                    "2.R4",
                    "2.R4",
                    2,
                    MethodState("MATE_EXPECTED", "rank"),
                    True,
                    False,
                )
            ]
        )

    res_3b3_pruned = run_analysis(
        starts_override=[start_3b3],
        selector_fn=selector_3b3_black_turn,
        use_dag_pruning=True,
    )
    res_3b3_unpruned = run_analysis(
        starts_override=[start_3b3],
        selector_fn=selector_3b3_black_turn,
        use_dag_pruning=False,
    )
    assert res_3b3_pruned.has_threefold and res_3b3_unpruned.has_threefold
    assert res_3b3_pruned.threefold_affected_starts == {start_3b3[0]}
    assert res_3b3_pruned.successful_starts == 0
    assert (
        res_3b3_pruned.threefold_witness is not None
        and "black_turn" in res_3b3_pruned.threefold_witness.category
    )

    # 3C: Validate DAG-pruned vs. unpruned repetition on a 50-start real KRK subgraph
    res_3c_pruned = run_analysis(smoke_limit=50, use_dag_pruning=True)
    res_3c_unpruned = run_analysis(smoke_limit=50, use_dag_pruning=False)
    assert (
        res_3c_pruned.twofold_affected_starts
        == res_3c_unpruned.twofold_affected_starts
    )
    assert (
        res_3c_pruned.threefold_affected_starts
        == res_3c_unpruned.threefold_affected_starts
    )
    assert res_3c_pruned.start_l_values == res_3c_unpruned.start_l_values

    print("  Control 3 PASSED.")


def test_control_4_fifty_move_boundary() -> None:
    print("Running Control 4: Fifty-move / zero-clock boundary...")

    # Test on Game 9 start (Ke1, Rh1, kc1 -> 8/8/8/8/8/8/8/2k1K2R w - - 0 1)
    start_4 = _start_tuple_from_fen("8/8/8/8/8/8/8/2k1K2R w - - 0 1")
    res_base = run_analysis(starts_override=[start_4], max_white_moves=50)
    true_l = res_base.start_l_values[start_4[0]]
    assert true_l is not None and true_l > 1

    # Boundary K: max_white_moves == true_l -> must succeed
    res_ok = run_analysis(starts_override=[start_4], max_white_moves=true_l)
    assert res_ok.successful_starts == 1
    assert res_ok.start_l_values[start_4[0]] == true_l
    assert "fifty_move_exceeded" not in res_ok.failure_affected_starts

    # Boundary K - 1: max_white_moves == true_l - 1 -> must fail with fifty_move_exceeded
    res_exceed = run_analysis(
        starts_override=[start_4], max_white_moves=true_l - 1
    )
    assert res_exceed.successful_starts == 0
    assert res_exceed.start_l_values[start_4[0]] is None
    assert start_4[0] in res_exceed.failure_affected_starts["fifty_move_exceeded"]
    assert res_exceed.failure_witnesses["fifty_move_exceeded"] is not None

    print("  Control 4 PASSED.")


def test_control_5_undefined_stats_incomplete_run_and_dynamic_counts() -> None:
    print("Running Control 5: Undefined all-start stats on partial failure, incomplete-run handling, and dynamic start counts...")

    # 5A: 1 successful start + 1 failing start -> all-start Max/Mean must be Undefined
    s_good = _start_tuple_from_fen("3k4/R7/3K4/8/8/8/8/8 w - - 0 1")
    s_bad = _start_tuple_from_fen("k7/8/K7/8/8/8/1R6/8 w - - 0 1")

    def selector_5a(board: chess.Board, state: MethodState) -> TurnResult:
        if board.fen() == s_bad[1]:
            return TurnResult(
                moves=[
                    SelectedMove(
                        chess.Move.from_uci("b2b7"),
                        "1.2",
                        "1.2",
                        1,
                        MethodState("1.1", None),
                        False,
                        True,
                    )
                ]
            )
        return get_permitted_moves(board, state)

    res_5a = run_analysis(
        starts_override=[s_good, s_bad], selector_fn=selector_5a
    )
    assert res_5a.num_starts_examined == 2
    assert res_5a.successful_starts == 1
    assert res_5a.all_starts_max_l is None and res_5a.all_starts_mean_l is None
    assert res_5a.cohort_max_l == 1 and res_5a.cohort_mean_l == 1.0

    tmp_dir = tempfile.mkdtemp(prefix="krk_ctrl_5_")
    try:
        write_outputs(res_5a, output_dir=tmp_dir)
        with open(
            os.path.join(tmp_dir, "measurement.md"), "r", encoding="utf-8"
        ) as f:
            meas_text = f.read()
        assert "Undefined across all starts (1 failed)" in meas_text
        with open(
            os.path.join(tmp_dir, "per-start.tsv"), "r", encoding="utf-8"
        ) as f:
            ps_lines = f.read().splitlines()
        assert len(ps_lines) == 2
        assert any("\t-\t" in ln for ln in ps_lines)
        assert any("\t1\t" in ln for ln in ps_lines)

        # 5B: Incomplete run via max_states=3 -> leaves Max/Mean empty and writes .partial files
        res_5b = run_analysis(smoke_limit=20, max_states=3)
        assert not res_5b.complete
        write_outputs(res_5b, output_dir=tmp_dir)
        with open(
            os.path.join(tmp_dir, "measurement.md"), "r", encoding="utf-8"
        ) as f:
            inc_text = f.read()
        assert "| Maximum L(s) |  |" in inc_text
        assert "| Mean L(s), each start weighted once, to nine decimals |  |" in inc_text
        assert "| Exhaustive run complete? | No (" in inc_text
        assert os.path.exists(os.path.join(tmp_dir, "per-start.tsv.partial"))
        assert os.path.exists(os.path.join(tmp_dir, "reached.tsv.partial"))
    finally:
        shutil.rmtree(tmp_dir)

    # 5C: Dynamic start enumeration derivation
    estats = enumerate_legal_starts_with_stats(limit=5)
    assert estats.total_distinct_triples == 249984
    assert estats.adj_king_pairs_corner == 12
    assert estats.adj_king_pairs_edge == 120
    assert estats.adj_king_pairs_interior == 288
    assert estats.adj_king_pairs_total == 420
    assert estats.excluded_adjacent_kings == 26040
    assert estats.non_adjacent_triples == 223944
    assert estats.excluded_black_in_check == 48776
    assert estats.legal_starts_count == 175168
    assert len(estats.starts) == 5

    print("  Control 5 PASSED.")


def main() -> int:
    print("=== Running Standalone Verification Controls ===")
    test_control_1_failures_legality_and_caching()
    test_control_2_one_move_and_continuation_audits()
    test_control_3_repetitions_cycles_and_pruning_validation()
    test_control_4_fifty_move_boundary()
    test_control_5_undefined_stats_incomplete_run_and_dynamic_counts()
    print("=== ALL 5 CONTROL SUITES (12 POSITIVE & NEGATIVE CONTROLS) PASSED ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
