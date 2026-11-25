#!/usr/bin/env python3
"""Bounded positive and negative control suite for /work/measure_krk.py.

Every control executes the ACTUAL `ExhaustiveHarness` and `run_sweep` engine in
`measure_krk.py` (never a toy stand-in predicate). These controls verify the
measurement harness itself, NOT the KRK quarter-board method over its full domain.
"""

from __future__ import annotations

import os
import random
import tempfile
from typing import Any

import chess

import krk_quarter_board as kqb
import measure_krk as mk


# ---------------------------------------------------------------------------
# Generic scripted control selector adapter
# ---------------------------------------------------------------------------

class ScriptedSelector:
    """Adapter allowing exact control scenarios inside the real ExhaustiveHarness."""

    def __init__(self, name: str, init_state: Any, eval_fn, advance_fn) -> None:
        self.name = name
        self._init = init_state
        self._eval_fn = eval_fn
        self._advance_fn = advance_fn

    def initial_state(self) -> Any:
        return self._init

    def canonical_state(self, state: Any) -> Any:
        return state

    def state_summary(self, state: Any) -> str:
        return str(state)

    def evaluate_white_turn(self, board: chess.Board, state: Any) -> kqb.StepResult:
        return self._eval_fn(board, state)

    def advance_after_black_reply(
        self, board_after_black: chess.Board, active_state: Any, cont: kqb.Continuation
    ) -> tuple[Any, tuple[str, ...]]:
        return self._advance_fn(board_after_black, active_state, cont)


def _step_result(
    board: chess.Board,
    state: Any,
    rule_id: str,
    star: bool,
    cands: list[tuple[str, kqb.Continuation]],
    gap: str | None = None,
) -> kqb.StepResult:
    cand_objs = tuple(
        kqb.CandidateMove(move=chess.Move.from_uci(uci), continuation=cont, white_move_mismatches=())
        for uci, cont in cands
    )
    star_viol = star and len(cand_objs) != 1
    return kqb.StepResult(
        fen=board.fen(),
        input_state=state,
        active_state=state,
        selecting_rule=rule_id,
        single_move_claimed=star,
        candidates=cand_objs,
        instruction_gap=gap,
        star_violation=star_viol,
        diagnostics=(),
    )


def _cont_state(next_st: Any, desc: str = "after Black, next state", leaving_phase: int | None = None) -> kqb.Continuation:
    return kqb.Continuation(
        kind="after_black_continue_rule",
        description=desc,
        target_rule=str(next_st),
        leaving_phase=leaving_phase,
    )


def _cont_mate(desc: str = "That is mate.") -> kqb.Continuation:
    return kqb.Continuation(kind="expect_mate", description=desc)


# ---------------------------------------------------------------------------
# Control 0: Independent legal KRK White-to-move start count & python-chess check
# ---------------------------------------------------------------------------

def control_0_start_count_derivation() -> dict[str, Any]:
    """Derive exact count analytically AND compare to enumerate_legal_krk_starts() + python-chess sample."""
    analytical = 0
    for wk in range(64):
        wf, wrk = wk & 7, wk >> 3
        for bk in range(64):
            bf, br = bk & 7, bk >> 3
            if max(abs(wf - bf), abs(wrk - br)) <= 1:
                continue
            if wf == bf:
                # Rook cannot be on bk's rank (7 squares) or unshielded squares on bk's file.
                # Shielded squares behind wk on shared file are legal!
                shielded = wrk if wrk < br else (7 - wrk)
                # On bk's file: 8 total - bk - wk = 6 remaining; of those, `shielded` are legal.
                # Off bk's file and off bk's rank: 49 squares (all 7 other files x 7 other ranks).
                analytical += 49 + shielded
            elif wrk == br:
                shielded = wf if wf < bf else (7 - wf)
                analytical += 49 + shielded
            else:
                # WK is off both bk's rank and bk's file -> 49 off-line squares minus wk itself = 48.
                analytical += 48

    starts = mk.enumerate_legal_krk_starts()
    assert len(starts) == analytical, f"Count mismatch: enumerated={len(starts)} vs analytical={analytical}"

    # Verify exact agreement with python-chess Board.is_valid() on 2,000 deterministic triples (legal & illegal)
    rng = random.Random(20261118)
    checked = 0
    for _ in range(2000):
        wk = rng.randrange(64)
        wr = rng.randrange(64)
        bk = rng.randrange(64)
        geom = mk.is_legal_krk_white_to_move(wk, wr, bk)
        if wk == bk or wr == wk or wr == bk:
            assert not geom
            checked += 1
            continue
        b = mk.make_krk_board(wk, wr, bk, chess.WHITE)
        assert geom == b.is_valid(), f"Disagreement on wk={wk}, wr={wr}, bk={bk}: geom={geom}, chess={b.is_valid()}"
        checked += 1

    return {"exact_legal_starts": analytical, "python_chess_triples_verified": checked}


# ---------------------------------------------------------------------------
# Control 1: Bounded 5-start sweep of FROZEN selector + aggressive cache eviction invariance
# ---------------------------------------------------------------------------

def control_1_frozen_selector_and_eviction() -> dict[str, Any]:
    fens = [
        "8/8/5k2/8/3K4/8/8/R7 w - - 0 1",
        "8/8/3k4/8/8/5K2/8/R7 w - - 0 1",
        "k7/2KR4/8/8/8/8/8/8 w - - 0 1",
        "8/8/8/8/8/2K5/1R6/k7 w - - 0 1",
        "k7/8/K7/8/8/8/8/1R6 w - - 0 1",
    ]
    starts = []
    for f in fens:
        wk, wr, bk = kqb.get_krk_pieces(chess.Board(f))
        assert wr is not None
        starts.append((wk, wr, bk))

    sel = mk.FrozenKRKSelector()
    with tempfile.TemporaryDirectory() as td:
        s1 = mk.run_sweep(
            sel, starts, is_full_domain=False, command_str="control_1_normal",
            summary_path=os.path.join(td, "s1.json"),
            per_start_jsonl_path=os.path.join(td, "p1.jsonl"),
            log_path=os.path.join(td, "l1.log"),
            progress_every=5, max_trans_cache=100_000, max_memo_cache=100_000,
        )
        # Aggressive LRU cache eviction on the 5-start sweep (size 800 out of ~2078 -> >1200 evictions!)
        s2 = mk.run_sweep(
            sel, starts, is_full_domain=False, command_str="control_1_evict_800",
            summary_path=os.path.join(td, "s2.json"),
            per_start_jsonl_path=os.path.join(td, "p2.jsonl"),
            log_path=os.path.join(td, "l2.log"),
            progress_every=5, max_trans_cache=800, max_memo_cache=800,
        )
        # Extreme cache eviction (size 4) on the 3 smaller edge/corner starts
        small_starts = starts[2:]
        s3a = mk.run_sweep(
            sel, small_starts, is_full_domain=False, command_str="control_1_small_unbounded",
            progress_every=0, max_trans_cache=100_000, max_memo_cache=100_000,
        )
        s3b = mk.run_sweep(
            sel, small_starts, is_full_domain=False, command_str="control_1_small_evict_4",
            progress_every=0, max_trans_cache=4, max_memo_cache=4,
        )

    assert s1["chess_outcomes"]["all_start_max_L"] is None, "Incomplete run must leave all_start_max_L undefined"
    assert s1["chess_outcomes"]["all_start_mean_L_rational"] is None
    assert s1["draw_and_completeness_checks"]["exhaustive_domain_complete"] is False
    assert s1["instruction_audit"]["instructions_fully_confirmed"] is False

    # Verify exact equality despite heavy evictions in s2 and s3b
    assert s2["cache_telemetry"]["trans_evictions"] > 0
    assert s2["cache_telemetry"]["memo_evictions"] > 0
    assert s1["chess_outcomes"] == s2["chess_outcomes"]
    assert s1["failures"] == s2["failures"]
    assert s1["instruction_audit"] == s2["instruction_audit"]
    assert s3b["cache_telemetry"]["trans_evictions"] > 0
    assert s3b["cache_telemetry"]["memo_evictions"] > 0
    assert s3a["chess_outcomes"] == s3b["chess_outcomes"]
    assert s3a["failures"] == s3b["failures"]
    assert s3a["instruction_audit"] == s3b["instruction_audit"]
    assert s1["witnesses"]["longest_mating_line"] is not None
    assert s1["witnesses"]["longest_mating_line"]["white_moves"] == s1["chess_outcomes"]["succeeding_cohort_max_L"]

    return {
        "cohort_ok": s1["chess_outcomes"]["starts_mating_under_every_choice_and_reply"],
        "cohort_sum_L": s1["chess_outcomes"]["succeeding_cohort_sum_L_exact"],
        "cohort_max_L": s1["chess_outcomes"]["succeeding_cohort_max_L"],
        "s2_trans_evictions": s2["cache_telemetry"]["trans_evictions"],
        "s2_memo_evictions": s2["cache_telemetry"]["memo_evictions"],
        "s3b_evictions": (s3b["cache_telemetry"]["trans_evictions"], s3b["cache_telemetry"]["memo_evictions"]),
    }


# ---------------------------------------------------------------------------
# Control 2: Successful choice PLUS failing alternative (stalemate never hidden)
# ---------------------------------------------------------------------------

def control_2_success_plus_failing_choice() -> dict[str, Any]:
    # Start: BK a8, WK b6, R c7 -> c7c8 is mate, c7b7 is stalemate!
    def eval_fn(board: chess.Board, state: str) -> kqb.StepResult:
        return _step_result(board, state, "C2.choice", False, [
            ("c7c8", _cont_mate("Authorized mate")),
            ("c7b7", _cont_state("next", "after Black, continue")),
        ])

    def adv_fn(b, st, cont):
        return cont.target_rule, ()

    sel = ScriptedSelector("control_2_fail_branch", "S0", eval_fn, adv_fn)
    start = (chess.B6, chess.C7, chess.A8)
    s = mk.run_sweep(sel, [start], is_full_domain=False, command_str="control_2", progress_every=0)
    assert s["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 0
    assert s["failures"]["affected_starts_by_category"]["stalemate"] == 1
    assert s["instruction_audit"]["affected_starts_by_audit_category"]["deep_red_continuation_stalemate"] == 1
    assert s["witnesses"]["failures"]["stalemate"] is not None
    return {"failures": s["failures"]["affected_starts_by_category"], "has_witness": True}


# ---------------------------------------------------------------------------
# Control 3: Identical White UCI move with TWO distinct next memories (good vs bad)
# ---------------------------------------------------------------------------

def control_3_identical_move_distinct_memories() -> dict[str, Any]:
    # Start: BK b8, WK b6, R c7 -> TWO identical White moves `c7c6` with distinct continuations GOOD vs BAD
    def eval_fn(board: chess.Board, state: str) -> kqb.StepResult:
        if state == "START":
            return _step_result(board, state, "C3.dup", False, [
                ("c7c6", _cont_state("GOOD", "to GOOD")),
                ("c7c6", _cont_state("BAD", "to BAD")),
            ])
        if state == "GOOD":
            return _step_result(board, state, "C3.mate", True, [("c6c8", _cont_mate())])
        if state == "BAD":
            return _step_result(board, state, "C3.gap", False, [], gap="INSTRUCTION_GAP(C3.gap): bad memory branch")
        raise AssertionError(state)

    def adv_fn(b, st, cont):
        return cont.target_rule, ()

    sel = ScriptedSelector("control_3_identical_uci", "START", eval_fn, adv_fn)
    start = (chess.B6, chess.C7, chess.B8)
    s = mk.run_sweep(sel, [start], is_full_domain=False, command_str="control_3", progress_every=0)
    assert s["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 0
    assert s["failures"]["affected_starts_by_category"]["instruction_gap"] == 1
    assert s["instruction_audit"]["starts_with_any_instruction_gap"] == 1
    w = s["witnesses"]["failures"]["instruction_gap"]
    assert w is not None and w["detail"]["selecting_rule"] == "C3.gap"
    return {"detected_gap_on_duplicate_uci": True, "witness_rule": w["detail"]["selecting_rule"]}


# ---------------------------------------------------------------------------
# Control 4: Direct (board, method_state) cycle
# ---------------------------------------------------------------------------

def control_4_state_cycle() -> dict[str, Any]:
    # Forced oscillation: (b6,c7,b8) --c7c6/b8a8--> (b6,c6,a8) --c6c7/a8b8--> (b6,c7,b8) in SAME state "LOOP"
    def eval_fn(board: chess.Board, state: str) -> kqb.StepResult:
        _, wr, _ = kqb.get_krk_pieces(board)
        mv = "c7c6" if wr == chess.C7 else "c6c7"
        return _step_result(board, state, "C4.loop", True, [(mv, _cont_state("LOOP"))])

    def adv_fn(b, st, cont):
        return "LOOP", ()

    sel = ScriptedSelector("control_4_cycle", "LOOP", eval_fn, adv_fn)
    start = (chess.B6, chess.C7, chess.B8)
    s = mk.run_sweep(sel, [start], is_full_domain=False, command_str="control_4", progress_every=0)
    assert s["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 0
    assert s["failures"]["affected_starts_by_category"]["state_cycle"] == 1
    w = s["witnesses"]["failures"]["state_cycle"]
    assert w is not None and w["detail"]["first_seen_ply"] == 0 and w["detail"]["repeated_at_ply"] == 4
    return {"cycle_plies": (w["detail"]["first_seen_ply"], w["detail"]["repeated_at_ply"])}


# ---------------------------------------------------------------------------
# Control 5: Twofold (SUCCESS) vs Threefold on WHITE turn across DISTINCT method states (NO state cycle)
# ---------------------------------------------------------------------------

def control_5_twofold_vs_threefold_white() -> dict[str, Any]:
    # Start: (b6, c7, b8) with counter state 0, 1, 2, 3, ... (all distinct!)
    # 5a (twofold): 0:c7c6/a8 -> 1:c6c7/b8 -> 2(2nd occ W):c7c6/a8 -> 3(2nd occ W):c6c8# (L=4, SUCCESS!)
    def make_sel(mate_at_step: int, name: str):
        def eval_fn(board: chess.Board, state: int) -> kqb.StepResult:
            _, wr, _ = kqb.get_krk_pieces(board)
            if state == mate_at_step and wr == chess.C6:
                return _step_result(board, state, "C5.mate", True, [("c6c8", _cont_mate())])
            mv = "c7c6" if wr == chess.C7 else "c6c7"
            return _step_result(board, state, "C5.osc", True, [(mv, _cont_state(state + 1))])

        def adv_fn(b, st, cont):
            return int(cont.target_rule), ()

        return ScriptedSelector(name, 0, eval_fn, adv_fn)

    start = (chess.B6, chess.C7, chess.B8)
    # 5a: Twofold only -> MUST SUCCEED in L=4 moves
    s_two = mk.run_sweep(make_sel(3, "control_5a_twofold"), [start], is_full_domain=False, command_str="c5a", progress_every=0)
    assert s_two["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 1
    assert s_two["chess_outcomes"]["succeeding_cohort_max_L"] == 4
    assert s_two["failures"]["starts_with_any_failure"] == 0

    # 5b: Hits 3rd occurrence of (b6,c7,b8,WHITE) at state=4 (ply 8), even though mate_at_step=5 would mate next!
    s_three = mk.run_sweep(make_sel(5, "control_5b_threefold_white"), [start], is_full_domain=False, command_str="c5b", progress_every=0)
    assert s_three["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 0
    assert s_three["failures"]["affected_starts_by_category"]["threefold_repetition_white"] == 1
    assert s_three["failures"]["affected_starts_by_category"]["state_cycle"] == 0
    assert s_three["failures"]["affected_starts_by_category"]["threefold_repetition_black"] == 0
    w = s_three["witnesses"]["failures"]["threefold_repetition_white"]
    assert w is not None and w["detail"]["occurrence_plies"] == [0, 4, 8]
    return {"twofold_L": s_two["chess_outcomes"]["succeeding_cohort_max_L"], "threefold_white_plies": w["detail"]["occurrence_plies"]}


# ---------------------------------------------------------------------------
# Control 6: Twofold (SUCCESS) vs Threefold on BLACK turn across DISTINCT method states
# ---------------------------------------------------------------------------

def control_6_twofold_vs_threefold_black() -> dict[str, Any]:
    # Start: (b6, c5, a8) -- White moves c5c7 -> BLACK (b6,c7,a8) #1 at ply 1!
    # Then Black a8b8 -> mem=1: c7c6 -> Black b8a8 -> mem=2: c6c7 -> BLACK (b6,c7,a8) #2 at ply 5!
    # In 6a: mem=3 plays c7c6, Black b8a8, mem=4 plays c6c8# (L=5, Black board occurred ONLY twice -> SUCCESS!)
    # In 6b: mem=4 plays c6c7 -> BLACK (b6,c7,a8) #3 at ply 9! (Every White board occurred <= 2 times -> THREEFOLD_BLACK!)
    def make_sel(mate_at_4: bool, name: str):
        def eval_fn(board: chess.Board, state: int) -> kqb.StepResult:
            if state == 0:
                return _step_result(board, state, "C6.entry", True, [("c5c7", _cont_state(1))])
            if state == 4 and mate_at_4:
                return _step_result(board, state, "C6.mate", True, [("c6c8", _cont_mate())])
            _, wr, _ = kqb.get_krk_pieces(board)
            mv = "c7c6" if wr == chess.C7 else "c6c7"
            return _step_result(board, state, "C6.osc", True, [(mv, _cont_state(state + 1))])

        def adv_fn(b, st, cont):
            return int(cont.target_rule), ()

        return ScriptedSelector(name, 0, eval_fn, adv_fn)

    start = (chess.B6, chess.C5, chess.A8)
    s_two = mk.run_sweep(make_sel(True, "control_6a_twofold_black"), [start], is_full_domain=False, command_str="c6a", progress_every=0)
    assert s_two["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 1
    assert s_two["chess_outcomes"]["succeeding_cohort_max_L"] == 5

    s_three = mk.run_sweep(make_sel(False, "control_6b_threefold_black"), [start], is_full_domain=False, command_str="c6b", progress_every=0)
    assert s_three["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 0
    assert s_three["failures"]["affected_starts_by_category"]["threefold_repetition_black"] == 1
    assert s_three["failures"]["affected_starts_by_category"]["threefold_repetition_white"] == 0
    assert s_three["failures"]["affected_starts_by_category"]["state_cycle"] == 0
    w = s_three["witnesses"]["failures"]["threefold_repetition_black"]
    assert w is not None and w["detail"]["occurrence_plies"] == [1, 5, 9]
    return {"twofold_black_L": s_two["chess_outcomes"]["succeeding_cohort_max_L"], "threefold_black_plies": w["detail"]["occurrence_plies"]}


# ---------------------------------------------------------------------------
# Control 7: Exact 50-move boundary (50 White moves = SUCCESS vs 51 White moves = FIFTY_MOVE_DRAW)
# ---------------------------------------------------------------------------

def control_7_fifty_move_boundary() -> dict[str, Any]:
    # Move R along a non-repeating tour of 50+ distinct squares on files c..h, ranks 1..7 with WK=b6, BK confined to a8/b8!
    # Wait: if R stays on c-file/d-file? To keep BK confined to a8/b8 so Black has forced 1-reply a8<->b8 without repeating
    # any board, keep WK=b6 and walk R along c1->c2->...->c7? Only 7 squares on c-file!
    # Better: keep WK=b6 and BK confined to a8/b8 ONLY while R is on c-file; wait: if we set start_halfmove_clock=96
    # AND ALSO test full 50-move chain with 51 distinct (wr, bk) pairs? Wait: 7 squares on c-file only gives 7*2=14 boards.
    # For a ZERO-REPETITION 50-vs-51 White-move chain from halfmove_clock=0:
    # Keep R on rank 7 (c7..h7, 6 squares) while WK marches along rank 1..6 (6*6=36 squares), wait - BK can wander on rank 8.
    # Even cleaner: test BOTH (a) exact 100-ply boundary at start_halfmove_clock=96 (2 White moves = hmc 99 mate -> OK;
    # 3 White moves = hmc 100 -> FAIL) AND (b) exact 6-ply boundary from start_halfmove_clock=0 (3 White moves = hmc 5 mate -> OK;
    # 4 White moves = hmc 6 -> FAIL) with zero repetitions!
    # Tour on c-file with WK=b6, BK=a8: c1->c2->c3->c4->c5->c6->c8# (up to 7 distinct squares, zero repetitions!)
    def make_chain(steps_before_mate: int, name: str):
        path_sqs = ["c1", "c2", "c3", "c4", "c5", "c6"]
        def eval_fn(board: chess.Board, state: int) -> kqb.StepResult:
            _, wr, bk = kqb.get_krk_pieces(board)
            assert wr is not None
            cur = chess.square_name(wr)
            if state == steps_before_mate:
                # Deliver mate on c8 (if bk == a8)
                return _step_result(board, state, "C7.mate", True, [(f"{cur}c8", _cont_mate())])
            nxt = path_sqs[state + 1]
            return _step_result(board, state, "C7.step", True, [(f"{cur}{nxt}", _cont_state(state + 1))])

        def adv_fn(b, st, cont):
            return int(cont.target_rule), ()

        return ScriptedSelector(name, 0, eval_fn, adv_fn)

    # Start (b6, c1, a8): note from c1, R guards c-file; BK on a8 can go to b8, wait: a7/b7 guarded by b6!
    # So BK strictly alternates a8 -> b8 -> a8 -> b8 ...
    # At state=0 (a8): c1c2 -> b8; state=1 (b8): c2c3 -> a8; state=2 (a8): c3c8# (3 White moves, ply 5!)
    start = (chess.B6, chess.C1, chess.A8)

    # (a) Real chess limit = 100 plies, starting at halfmove_clock=94:
    # 3 White moves -> mate at hmc = 94 + 5 = 99 < 100 (SUCCESS!)
    s_ok_100 = mk.run_sweep(
        make_chain(2, "c7_ok_99"), [start], is_full_domain=False, command_str="c7a",
        progress_every=0, fifty_move_ply_limit=100, start_halfmove_clock=94,
    )
    assert s_ok_100["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 1

    # Start at halfmove_clock=96: 3 White moves -> after move 2 + Black reply, hmc = 96 + 4 = 100 (FIFTY_MOVE_DRAW!)
    s_fail_100 = mk.run_sweep(
        make_chain(2, "c7_fail_100"), [start], is_full_domain=False, command_str="c7b",
        progress_every=0, fifty_move_ply_limit=100, start_halfmove_clock=96,
    )
    assert s_fail_100["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 0
    assert s_fail_100["failures"]["affected_starts_by_category"]["fifty_move_draw"] == 1

    # (b) From halfmove_clock=0 with limit=6 plies (3 White moves):
    # 3 White moves mates at ply 5 -> SUCCESS; 5 White moves hits ply 6 -> FAIL!
    s_ok_0 = mk.run_sweep(
        make_chain(2, "c7_ok_0"), [start], is_full_domain=False, command_str="c7c",
        progress_every=0, fifty_move_ply_limit=6, start_halfmove_clock=0,
    )
    s_fail_0 = mk.run_sweep(
        make_chain(4, "c7_fail_0"), [start], is_full_domain=False, command_str="c7d",
        progress_every=0, fifty_move_ply_limit=6, start_halfmove_clock=0,
    )
    assert s_ok_0["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 1
    assert s_fail_0["failures"]["affected_starts_by_category"]["fifty_move_draw"] == 1
    assert s_fail_0["witnesses"]["failures"]["fifty_move_draw"] is not None

    return {"hmc99_ok": True, "hmc100_fail": True, "ply5_ok": True, "ply6_fail": True}


# ---------------------------------------------------------------------------
# Control 8: Audit event propagation (DEEP RED unauthorized mate, (*)-multi, exit mismatch)
#            through SHARED CACHED ANCESTORS!
# ---------------------------------------------------------------------------

def control_8_audit_propagation_shared_cache() -> dict[str, Any]:
    # Two distinct starts S1=(b6, c2, a8) and S2=(b6, c3, a8):
    # Both move R to c5 -> Black plays a8b8 -> shared node X=(b6, c5, b8, "SHARED")!
    # At X: move c5c6 (triggers an EXIT_STATE_MISMATCH(Phase 2) on Black's reply b8a8!) -> node Y=(b6, c6, a8, "FINAL")!
    # At Y: marked `(*)`, returns TWO moves:
    #   - c6c8 with cont_kind="after_black_continue_rule" (UNAUTHORIZED CHECKMATE -> DEEP_RED!)
    #   - c6c8 with cont_kind="expect_mate" (authorized mate — also causes STAR_VIOLATION_MULTI since 2 candidates!)
    def eval_fn(board: chess.Board, state: str) -> kqb.StepResult:
        _, wr, _ = kqb.get_krk_pieces(board)
        assert wr is not None
        if state == "ENTRY":
            cur = chess.square_name(wr)
            return _step_result(board, state, "C8.entry", True, [(f"{cur}c5", _cont_state("SHARED"))])
        if state == "SHARED":
            return _step_result(board, state, "C8.shared", True, [("c5c6", _cont_state("FINAL", leaving_phase=2))])
        if state == "FINAL":
            return _step_result(board, state, "C8.final", True, [
                ("c6c8", _cont_state("NEVER", "after any Black move, continue with C8.entry")),
                ("c6c8", _cont_mate("That is mate.")),
            ])
        raise AssertionError(state)

    def adv_fn(b, st, cont):
        mm = ()
        if cont.leaving_phase == 2:
            mm = ("EXIT_STATE_MISMATCH(Phase 2): synthetic control exit mismatch",)
        return cont.target_rule, mm

    sel = ScriptedSelector("control_8_shared_audit", "ENTRY", eval_fn, adv_fn)
    starts = [(chess.B6, chess.C2, chess.A8), (chess.B6, chess.C3, chess.A8)]
    s = mk.run_sweep(sel, starts, is_full_domain=False, command_str="control_8", progress_every=0)

    # Verify S2 genuinely hit the memo cache on SHARED!
    assert s["cache_telemetry"]["memo_hits"] >= 1, f"Expected memo cache hit on shared node, got {s['cache_telemetry']}"
    # Both starts reach checkmate on every branch (chess success = 2), YET BOTH fail authorization & audit!
    assert s["chess_outcomes"]["starts_mating_under_every_choice_and_reply"] == 2
    assert s["chess_outcomes"]["starts_mating_with_all_checkmates_authorized_by_rule"] == 0
    assert s["instruction_audit"]["starts_with_any_deep_red"] == 2
    assert s["instruction_audit"]["starts_with_any_star_violation"] == 2
    assert s["instruction_audit"]["affected_starts_by_audit_category"]["deep_red_continuation_checkmate"] == 2
    assert s["instruction_audit"]["affected_starts_by_audit_category"]["exit_state_mismatch"] == 2
    assert s["instruction_audit"]["affected_starts_by_audit_category"]["star_violation_multi"] == 2
    assert s["instruction_audit"]["affected_starts_by_exit_mismatch_phase"]["Phase2"] == 2
    return {
        "memo_hits": s["cache_telemetry"]["memo_hits"],
        "chess_ok": 2,
        "authorized_mates": 0,
        "deep_red_starts": s["instruction_audit"]["starts_with_any_deep_red"],
        "star_viol_starts": s["instruction_audit"]["starts_with_any_star_violation"],
    }


# ---------------------------------------------------------------------------
# Control 9: Cross-prefix threefold repetition through an ALREADY-CACHED clean node!
#   9a: Prefix overlaps root board of cached node X0.
#   9b: Prefix is disjoint from X0's root board, but overlaps a DEEP descendant
#       board inside cached X0, forcing `_prefix_disjoint` fallback (`memo_prefix_overlap_fallbacks >= 1`)!
# ---------------------------------------------------------------------------

def control_9_cross_prefix_threefold_cache_soundness() -> dict[str, Any]:
    # Clean subgraph rooted at X0 = (b6, c6, a8, "X0"):
    #   X0 (b6,c6,a8) --c6c7/a8b8--> X1 (b6,c7,b8) --c7c6/b8a8--> X2 (b6,c6,a8)
    #   --c6c7/a8b8--> X3 (b6,c7,b8) [2nd occ of (b6,c7,b8)!] --c7c4/b8a8--> X4 (b6,c4,a8) --c4c8#
    # Note: X0 alone visits (b6,c6,a8) twice and (b6,c7,b8) twice (NO threefold!) -> SUCCEEDS & CACHES X0!
    #
    # Now S2 starts at (b6, c7, b8, "S2") [1st occ of DEEP board (b6,c7,b8), NOT X0's root board!]:
    #   S2 (b6,c7,b8) --c7c5/b8a8--> (b6,c5,a8, "S2_M1") --c5c6/a8b8--> (b6,c6,b8, "S2_M2")?
    #   Simpler: S2 (b6,c7,b8) --c7c3/b8a8--> (b6,c3,a8,"S2_M1") --c3c2/a8b8--> (b6,c2,b8,"S2_M2") --c2c6/b8a8--> X0 (b6,c6,a8,"X0")!
    #   At X0: X0's root board (b6,c6,a8) is NOT in S2's prefix (prev_list is empty!), X0 IS in _memo_cache,
    #   so the harness MUST consult `_prefix_disjoint`, detect that (b6,c7,b8) in S2's prefix is inside X0's masks,
    #   fall back (`memo_prefix_overlap_fallbacks >= 1`), descend into X0, and detect THREEFOLD on (b6,c7,b8) at X3!
    def eval_fn(board: chess.Board, state: str) -> kqb.StepResult:
        if state == "S2":
            return _step_result(board, state, "C9.s2", True, [("c7c3", _cont_state("S2_M1"))])
        if state == "S2_M1":
            return _step_result(board, state, "C9.s2m1", True, [("c3c2", _cont_state("S2_M2"))])
        if state == "S2_M2":
            return _step_result(board, state, "C9.s2m2", True, [("c2c6", _cont_state("X0"))])
        if state == "X0":
            return _step_result(board, state, "C9.x0", True, [("c6c7", _cont_state("X1"))])
        if state == "X1":
            return _step_result(board, state, "C9.x1", True, [("c7c6", _cont_state("X2"))])
        if state == "X2":
            return _step_result(board, state, "C9.x2", True, [("c6c7", _cont_state("X3"))])
        if state == "X3":
            return _step_result(board, state, "C9.x3", True, [("c7c4", _cont_state("X4"))])
        if state == "X4":
            return _step_result(board, state, "C9.x4", True, [("c4c8", _cont_mate())])
        raise AssertionError(state)

    def adv_fn(b, st, cont):
        return cont.target_rule, ()

    # Step 1: Evaluate X0 directly (empty prefix) -> must SUCCEED cleanly and cache X0 in _memo_cache!
    sel = ScriptedSelector("control_9_cross_prefix", "X0", eval_fn, adv_fn)
    harness = mk.ExhaustiveHarness(sel)
    r1 = harness.evaluate_start(chess.B6, chess.C6, chess.A8)
    assert r1.all_branches_mate and r1.failure_flags == 0
    x0_nk = harness.pack_node(chess.B6, chess.C6, chess.A8, "X0")
    assert x0_nk in harness._memo_cache, "X0 must be cached after clean run"

    # Step 2: Evaluate S2 using the SAME harness (with X0 warm in _memo_cache!)
    fb_before = harness.memo_prefix_overlap_fallbacks
    sel._init = "S2"
    r2 = harness.evaluate_start(chess.B6, chess.C7, chess.B8)
    fb_after = harness.memo_prefix_overlap_fallbacks
    assert fb_after > fb_before, f"Expected _prefix_disjoint fallback on cached X0, got before={fb_before}, after={fb_after}"
    assert not r2.all_branches_mate, "S2 must FAIL via cross-prefix threefold repetition inside cached X0!"
    assert r2.failure_flags == mk.FAIL_THREEFOLD_WHITE, f"Expected FAIL_THREEFOLD_WHITE, got {mk.flags_to_names(r2.failure_flags, mk.FAILURE_NAMES)}"
    w = harness.extract_event_witness(chess.B6, chess.C7, chess.B8, "threefold_repetition_white")
    assert w is not None and w["detail"]["occurrence_plies"] == [0, 8, 12], f"Unexpected witness: {w}"
    return {
        "x0_cached_clean": True,
        "prefix_overlap_fallbacks": fb_after - fb_before,
        "s2_threefold_plies": w["detail"]["occurrence_plies"],
    }


# ---------------------------------------------------------------------------
# Control 10: Remaining failure/audit categories: rook_captured, mate_claim_failed,
#             star_violation_zero, and illegal_move
# ---------------------------------------------------------------------------

def control_10_remaining_failure_and_audit_categories() -> dict[str, Any]:
    # 10a: Rook capture (WK d4, R b5, BK a8 -> R moves to b7 -> BK captures b7!)
    def eval_rook_cap(board: chess.Board, state: str) -> kqb.StepResult:
        return _step_result(board, state, "C10.hang", True, [("b5b7", _cont_state("NEXT"))])

    def adv_rook_cap(b, st, cont):
        _, wr, _ = kqb.get_krk_pieces(b)
        mm = ("DEEP_RED: rook captured",) if wr is None else ()
        return "NEXT", mm

    s_cap = mk.run_sweep(
        ScriptedSelector("c10_rook_cap", "S0", eval_rook_cap, adv_rook_cap),
        [(chess.D4, chess.B5, chess.A8)],
        is_full_domain=False, command_str="c10a", progress_every=0,
    )
    assert s_cap["failures"]["affected_starts_by_category"]["rook_captured"] == 1
    assert s_cap["instruction_audit"]["affected_starts_by_audit_category"]["deep_red_rook_captured"] == 1
    assert s_cap["witnesses"]["failures"]["rook_captured"] is not None

    # 10b: mate_claim_failed (rule asserts expect_mate on non-mating move c7c6 from b6/c7/a8)
    def eval_false_mate(board: chess.Board, state: str) -> kqb.StepResult:
        return _step_result(board, state, "C10.false_mate", True, [("c7c6", _cont_mate("Claimed mate"))])

    s_fm = mk.run_sweep(
        ScriptedSelector("c10_false_mate", "S0", eval_false_mate, lambda b, st, c: ("NEXT", ())),
        [(chess.B6, chess.C7, chess.A8)],
        is_full_domain=False, command_str="c10b", progress_every=0,
    )
    assert s_fm["failures"]["affected_starts_by_category"]["mate_claim_failed"] == 1
    assert s_fm["instruction_audit"]["affected_starts_by_audit_category"]["deep_red_mate_claim_failed"] == 1
    assert s_fm["chess_outcomes"]["starts_mating_with_all_checkmates_authorized_by_rule"] == 0

    # 10c: star_violation_zero (marked (*) with 0 candidates + labelled instruction_gap)
    def eval_star_zero(board: chess.Board, state: str) -> kqb.StepResult:
        return _step_result(board, state, "C10.star0", True, [], gap="INSTRUCTION_GAP(C10.star0): no move")

    s_sz = mk.run_sweep(
        ScriptedSelector("c10_star_zero", "S0", eval_star_zero, lambda b, st, c: ("NEXT", ())),
        [(chess.B6, chess.C7, chess.A8)],
        is_full_domain=False, command_str="c10c", progress_every=0,
    )
    assert s_sz["failures"]["affected_starts_by_category"]["instruction_gap"] == 1
    assert s_sz["instruction_audit"]["affected_starts_by_audit_category"]["star_violation_zero"] == 1
    assert s_sz["instruction_audit"]["starts_with_any_star_violation"] == 1

    # 10d: illegal_move (selector emits an illegal knight-like rook move c7a6)
    def eval_illegal(board: chess.Board, state: str) -> kqb.StepResult:
        return _step_result(board, state, "C10.illegal", True, [("c7a6", _cont_state("NEXT"))])

    s_ill = mk.run_sweep(
        ScriptedSelector("c10_illegal", "S0", eval_illegal, lambda b, st, c: ("NEXT", ())),
        [(chess.B6, chess.C7, chess.A8)],
        is_full_domain=False, command_str="c10d", progress_every=0,
    )
    assert s_ill["failures"]["affected_starts_by_category"]["illegal_move"] == 1
    assert s_ill["witnesses"]["failures"]["illegal_move"] is not None

    return {
        "rook_captured": True,
        "mate_claim_failed": True,
        "star_violation_zero": True,
        "illegal_move": True,
    }


def main() -> None:
    controls = [
        ("Control 0: Independent legal start count & python-chess legality", control_0_start_count_derivation),
        ("Control 1: Frozen selector 5-start sweep & aggressive eviction invariance", control_1_frozen_selector_and_eviction),
        ("Control 2: Successful choice + failing alternative (no hiding)", control_2_success_plus_failing_choice),
        ("Control 3: Identical White UCI move with distinct next memories", control_3_identical_move_distinct_memories),
        ("Control 4: Direct (board, method_state) cycle", control_4_state_cycle),
        ("Control 5: Twofold (OK) vs Threefold on WHITE turn across distinct memories", control_5_twofold_vs_threefold_white),
        ("Control 6: Twofold (OK) vs Threefold on BLACK turn across distinct memories", control_6_twofold_vs_threefold_black),
        ("Control 7: Exact 50-move boundary (mate at 99 OK vs 100 FAIL)", control_7_fifty_move_boundary),
        ("Control 8: Audit event propagation through shared cached ancestors", control_8_audit_propagation_shared_cache),
        ("Control 9: Cross-prefix threefold repetition through cached clean node", control_9_cross_prefix_threefold_cache_soundness),
        ("Control 10: Rook capture, false mate claim, (*)-zero, and illegal move", control_10_remaining_failure_and_audit_categories),
    ]
    print("=== Running Exhaustive Measurement Harness Control Suite ===")
    for label, fn in controls:
        res = fn()
        print(f"[PASS] {label} -> {res}")
    print(f"=== ALL {len(controls)} CONTROLS PASSED ===")


if __name__ == "__main__":
    main()
