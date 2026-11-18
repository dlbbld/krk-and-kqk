"""Comprehensive control suite exercising the REAL verifier in `measurement.py`.

These controls test the measurement harness itself (not the chess method) by
injecting concrete failures, cycles, twofold vs. threefold repetitions on BOTH
White's turn and Black's turn across distinct method memories, cached-ancestor
audit propagation (DEEP RED, uniqueness violations, instruction gaps), and
exact 50-move boundary halfmove counts.

Usage:
    python3 /work/test_measurement_controls.py
"""

from __future__ import annotations

import chess

import knight_follow as kf
import measurement as meas


def _make_cand(
    board: chess.Board,
    uci: str,
    rule: str,
    succ_mem: kf.MethodMemory,
    issues: tuple[kf.Diagnostic, ...] = (),
) -> kf.MoveCandidate:
    move = chess.Move.from_uci(uci)
    assert move in board.legal_moves, f"Control constructed illegal move {uci} on {board.fen()}"
    return kf.MoveCandidate(
        move=move,
        uci=uci,
        san=board.san(move),
        rule=rule,
        continuation_spec=succ_mem.label(),
        successor_memory=succ_mem,
        distinct_post_black_memories=(succ_mem,),
        issues=issues,
    )


def _make_result(
    board: chess.Board,
    mem: kf.MethodMemory,
    rule: str,
    cands: list[kf.MoveCandidate],
    extra_issues: tuple[kf.Diagnostic, ...] = (),
) -> kf.SelectionResult:
    all_issues = list(extra_issues)
    mems: set[kf.MethodMemory] = set()
    for c in cands:
        all_issues.extend(c.issues)
        mems.update(c.distinct_post_black_memories)
    if not cands:
        status = "instruction_gap"
    elif all_issues:
        status = "mismatches_present"
    else:
        status = "ok"
    return kf.SelectionResult(
        fen=board.fen(),
        input_memory=mem,
        entered_phase=kf.RULE_TO_PHASE.get(rule, 1),
        selecting_rule=rule,
        rule_marked_unique=(rule in kf.UNIQUE_MARKED_RULES),
        candidates=tuple(cands),
        distinct_successor_memories=tuple(sorted(mems)),
        status=status,
        issues=tuple(all_issues),
    )


def control_01_success_real_selector() -> None:
    starts = [
        (chess.Board("1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1"), kf.initial_memory()),
        (chess.Board("2Q1K3/k7/8/8/8/8/8/8 w - - 0 1"), kf.initial_memory()),
    ]
    rep = meas.verify_graph(starts, exhaustive_domain=False, progress_every=0, log_fn=lambda _: None)
    assert rep.starts_examined == 2
    assert rep.starts_succeeding == 2
    assert rep.all_start_max_L is None  # incomplete run -> all-start stats undefined
    assert rep.all_start_mean_L is None
    assert rep.success_cohort_max_L == 7
    assert rep.success_cohort_sum_L == 1 + 7
    assert rep.per_start[0].longest_mating_white_moves == 1
    assert rep.per_start[1].longest_mating_white_moves == 7
    assert all(v == 0 for v in rep.failure_start_counts.values())
    assert all(v == 0 for v in rep.audit_start_counts.values())
    assert rep.witnesses["longest_mating_line"]["end_is_checkmate"] is True
    print("[PASS] control_01_success_real_selector")


def control_02_failing_choice_not_hidden_by_mate() -> None:
    # Start: BK=a8, WK=c6, Q=d7. Qb7# mates, Qc7 stalemates!
    start = chess.Board("k7/3Q4/2K5/8/8/8/8/8 w - - 0 1")
    mem0 = kf.initial_memory()

    def sel(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        c_mate = _make_cand(board, "d7b7", "2.1", kf.MethodMemory("finished", "mate"))
        dr_stale = kf.Diagnostic(
            code="DEEP_RED_TERMINAL_MISMATCH",
            rule="2.1",
            move_uci="d7c7",
            message="Injected stalemate on rule requiring Black reply.",
        )
        c_stale = _make_cand(
            board, "d7c7", "2.1", kf.MethodMemory("error_terminal", "2.1:stalemate"), (dr_stale,)
        )
        return _make_result(board, mem, "2.1", [c_mate, c_stale])

    rep = meas.verify_graph([(start, mem0)], selector_fn=sel, progress_every=0, log_fn=lambda _: None)
    assert rep.starts_succeeding == 0
    assert rep.failure_start_counts["stalemate"] == 1
    assert rep.audit_start_counts["deep_red_terminal_mismatch"] == 1
    assert rep.all_start_max_L is None
    assert rep.witnesses["failure_stalemate"]["end_is_stalemate"] is True
    print("[PASS] control_02_failing_choice_not_hidden_by_mate")


def control_03_queen_loss_and_instruction_gap() -> None:
    # Start A: BK=a8, WK=h1, Q=d7 -> Qb7+ allows Kxb7 (queen loss!).
    # Start B: real knight_follow selector directly at rule:3.1 with Q=h4 (0 moves -> INSTRUCTION_GAP!).
    start_a = chess.Board("k7/3Q4/8/8/8/8/8/7K w - - 0 1")
    start_b = chess.Board("k7/8/8/8/7Q/8/8/7K w - - 0 1")
    mem_a = kf.MethodMemory("phase", "1")
    mem_b = kf.MethodMemory("rule", "3.1")

    def sel(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        if mem == mem_b:
            return kf.select_moves(board, mem)
        if board.fen().startswith("k7/3Q4/8/8/8/8/8/7K"):
            c = _make_cand(board, "d7b7", "1.1", kf.MethodMemory("phase", "2"))
            return _make_result(board, mem, "1.1", [c])
        return kf.select_moves(board, mem)

    rep = meas.verify_graph(
        [(start_a, mem_a), (start_b, mem_b)],
        selector_fn=sel,
        progress_every=0,
        log_fn=lambda _: None,
    )
    assert rep.starts_succeeding == 0
    assert rep.failure_start_counts["queen_loss"] == 1
    assert rep.failure_start_counts["instruction_gap"] == 1
    assert rep.audit_start_counts["instruction_gap_audit"] == 1
    assert rep.audit_start_counts["uniqueness_claim_violation"] == 1
    assert rep.instruction_gaps_by_rule == {"3.1": 1}
    assert "failure_queen_loss" in rep.witnesses
    assert "failure_instruction_gap" in rep.witnesses
    print("[PASS] control_03_queen_loss_and_instruction_gap")


def control_04_cycle_in_memory_state() -> None:
    # BK=a8, Q=d7, WK=h1 -> White toggles Kh1-g1-h1 in same memory rule:3.1 while BK toggles Ka8-b8-a8.
    start = chess.Board("k7/3Q4/8/8/8/8/8/7K w - - 0 1")
    m_loop = kf.MethodMemory("rule", "3.1")

    def sel(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        wk = next(iter(board.pieces(chess.KING, chess.WHITE)))
        uci = "h1g1" if wk == chess.H1 else "g1h1"
        return _make_result(board, mem, "3.6", [_make_cand(board, uci, "3.6", m_loop)])

    rep = meas.verify_graph([(start, m_loop)], selector_fn=sel, progress_every=0, log_fn=lambda _: None)
    assert rep.starts_succeeding == 0
    assert rep.failure_start_counts["cycle_non_terminating"] == 1
    assert rep.failure_start_counts["threefold_repetition"] == 1
    assert rep.failure_start_counts["fifty_move_draw"] == 1
    w = rep.witnesses["failure_cycle_non_terminating"]
    assert w["end_is_repetition_3"] is True
    assert w["repeated_memory"] == m_loop.label()
    print("[PASS] control_04_cycle_in_memory_state")


def control_05_twofold_vs_threefold_white_turn_distinct_memories() -> None:
    # Start: BK=a8, Q=d7, WK=b6. Black ONLY has Ka8<->Kb8.
    # White shuffles Kb6-b5-b6 across distinct memories M1 -> M2 (-> M3) on a pure DAG!
    start = chess.Board("k7/3Q4/1K6/8/8/8/8/8 w - - 0 1")
    m1 = kf.MethodMemory("phase", "1")
    m1_mid = kf.MethodMemory("rule", "1.1")
    m2 = kf.MethodMemory("phase", "2")
    m2_mid = kf.MethodMemory("phase", "3")
    m3 = kf.MethodMemory("rule", "4.1")

    def make_selector(stop_at_m2: bool):
        def sel(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
            if mem == m1:
                return _make_result(board, mem, "3.6", [_make_cand(board, "b6b5", "3.6", m1_mid)])
            if mem == m1_mid:
                return _make_result(board, mem, "3.6", [_make_cand(board, "b5b6", "3.6", m2)])
            if mem == m2:
                if stop_at_m2:
                    return _make_result(board, mem, "4.2", [_make_cand(board, "d7b7", "4.2", kf.MethodMemory("finished", "mate"))])
                return _make_result(board, mem, "3.6", [_make_cand(board, "b6b5", "3.6", m2_mid)])
            if mem == m2_mid:
                return _make_result(board, mem, "3.6", [_make_cand(board, "b5b6", "3.6", m3)])
            if mem == m3:
                return _make_result(board, mem, "4.2", [_make_cand(board, "d7b7", "4.2", kf.MethodMemory("finished", "mate"))])
            raise AssertionError(f"Unexpected mem {mem}")
        return sel

    # 5a: Twofold on White's turn (M1 -> M2 -> mate): NOT a draw!
    rep_2 = meas.verify_graph([(start, m1)], selector_fn=make_selector(True), progress_every=0, log_fn=lambda _: None)
    assert rep_2.starts_succeeding == 1, f"Twofold White repeat falsely failed: {rep_2.failure_start_counts}"
    assert rep_2.failure_start_counts["threefold_repetition"] == 0
    assert rep_2.failure_start_counts["cycle_non_terminating"] == 0
    assert rep_2.per_start[0].longest_mating_white_moves == 3

    # 5b: Threefold on White's turn across 3 distinct memories (M1 -> M2 -> M3 -> mate) in a pure DAG!
    rep_3 = meas.verify_graph([(start, m1)], selector_fn=make_selector(False), progress_every=0, log_fn=lambda _: None)
    assert rep_3.starts_succeeding == 0
    assert rep_3.failure_start_counts["cycle_non_terminating"] == 0  # pure DAG!
    assert rep_3.failure_start_counts["threefold_repetition"] == 1
    w = rep_3.witnesses["failure_threefold_repetition"]
    assert w["repetition_type"] == "acyclic_across_distinct_memories"
    assert w["repeated_turn"] == "White"
    assert w["end_is_repetition_3"] is True
    assert len(set(w["distinct_memories"])) == 3
    print("[PASS] control_05_twofold_vs_threefold_white_turn_distinct_memories")


def control_06_twofold_vs_threefold_black_turn_distinct_memories() -> None:
    # Target Black-to-move board B_b: BK=a8, Q=c4, WK=c6 (Black legal moves: Ka7 and Kb8 ONLY).
    # We reach B_b from 3 distinct White boards (Qd4->c4, Qc5->c4, Qb4->c4) with 3 distinct
    # memories P1, P2, P3, and route P1 via Ka7 and P2 via Kb8 so NO White board repeats 3 times!
    start = chess.Board("k7/8/2K5/8/3Q4/8/8/8 w - - 0 1")
    m_start = kf.MethodMemory("phase", "1")
    p1 = kf.MethodMemory("rule", "1.1")
    p1_ret = kf.MethodMemory("phase", "2")
    p2 = kf.MethodMemory("phase", "3")
    p2_ret = kf.MethodMemory("rule", "3.1")
    p3 = kf.MethodMemory("rule", "4.1")
    m_finish = kf.MethodMemory("phase", "4")  # delegate cleanly to real selector from phase:1

    def make_selector(stop_at_twofold: bool):
        def sel(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
            bk = next(iter(board.pieces(chess.KING, chess.BLACK)))
            wq = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
            if mem == m_start:
                # Qd4-c4 -> B_b (occ #1, P1)
                return _make_result(board, mem, "1.1", [_make_cand(board, "d4c4", "1.1", p1)])
            if mem == p1:
                if bk == chess.A7 and wq == chess.C4:
                    # Route Ka7 reply back toward B_b via Qc4-c5
                    return _make_result(board, mem, "3.4", [_make_cand(board, "c4c5", "3.4", p1_ret)])
                # On Kb8 reply, finish cleanly without repeating B_b
                return kf.select_moves(board, kf.initial_memory())
            if mem == p1_ret:
                if bk == chess.A8 and wq == chess.C5:
                    # Qc5-c4 -> B_b (occ #2, P2)
                    return _make_result(board, mem, "3.4", [_make_cand(board, "c5c4", "3.4", p2)])
                return kf.select_moves(board, kf.initial_memory())
            if mem == p2:
                if stop_at_twofold:
                    return kf.select_moves(board, kf.initial_memory())
                if bk == chess.B8 and wq == chess.C4:
                    # Route Kb8 reply back toward B_b via Qc4-b4+ (Black has Ka8 or Kc8)
                    return _make_result(board, mem, "3.4", [_make_cand(board, "c4b4", "3.4", p2_ret)])
                return kf.select_moves(board, kf.initial_memory())
            if mem == p2_ret:
                if bk == chess.A8 and wq == chess.B4:
                    # Qb4-c4 -> B_b (occ #3, P3!)
                    return _make_result(board, mem, "3.4", [_make_cand(board, "b4c4", "3.4", p3)])
                return kf.select_moves(board, kf.initial_memory())
            if mem == p3 or mem == m_finish:
                # After B_b occ #3, finish cleanly with real selector!
                return kf.select_moves(board, kf.initial_memory())
            return kf.select_moves(board, mem)

        return sel

    # 6a: Twofold on Black's turn (P1 -> P2 -> finish): MUST SUCCEED!
    rep_2 = meas.verify_graph([(start, m_start)], selector_fn=make_selector(True), progress_every=0, log_fn=lambda _: None)
    assert rep_2.starts_succeeding == 1, f"Twofold Black repeat falsely failed: {rep_2.failure_start_counts}"
    assert rep_2.failure_start_counts["threefold_repetition"] == 0
    assert rep_2.failure_start_counts["cycle_non_terminating"] == 0

    # 6b: Threefold on Black's turn across P1, P2, P3 (pure DAG, zero White-turn 3fold)!
    rep_3 = meas.verify_graph([(start, m_start)], selector_fn=make_selector(False), progress_every=0, log_fn=lambda _: None)
    assert rep_3.starts_succeeding == 0
    assert rep_3.failure_start_counts["cycle_non_terminating"] == 0
    assert rep_3.failure_start_counts["threefold_repetition"] == 1
    w = rep_3.witnesses["failure_threefold_repetition"]
    assert w["repetition_type"] == "acyclic_across_distinct_memories"
    assert w["repeated_turn"] == "Black"
    assert w["end_is_repetition_3"] is True
    assert len(set(w["distinct_memories"])) == 3
    print("[PASS] control_06_twofold_vs_threefold_black_turn_distinct_memories")


def control_07_branching_twofold_not_false_threefold() -> None:
    # Start at B_w (M1) with TWO tied choices:
    #   Choice A -> returns to B_w with M2 -> mates! (2 visits on path A)
    #   Choice B -> returns to B_w with M3 -> mates! (2 visits on path B)
    # B_w has 3 DAG nodes (M1, M2, M3), yet NO single path visits B_w 3 times!
    start = chess.Board("k7/3Q4/1K6/8/8/8/8/8 w - - 0 1")
    m1 = kf.MethodMemory("phase", "1")
    m2a = kf.MethodMemory("rule", "1.1")
    m2 = kf.MethodMemory("phase", "2")
    m3a = kf.MethodMemory("phase", "3")
    m3 = kf.MethodMemory("rule", "4.1")

    def sel(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        if mem == m1:
            return _make_result(
                board,
                mem,
                "3.6",
                [
                    _make_cand(board, "b6b5", "3.6", m2a),
                    _make_cand(board, "b6c5", "3.6", m3a),
                ],
            )
        if mem == m2a:
            return _make_result(board, mem, "3.6", [_make_cand(board, "b5b6", "3.6", m2)])
        if mem == m3a:
            return _make_result(board, mem, "3.6", [_make_cand(board, "c5b6", "3.6", m3)])
        if mem in (m2, m3):
            return _make_result(board, mem, "4.2", [_make_cand(board, "d7b7", "4.2", kf.MethodMemory("finished", "mate"))])
        raise AssertionError(f"Unexpected mem {mem}")

    rep = meas.verify_graph([(start, m1)], selector_fn=sel, progress_every=0, log_fn=lambda _: None)
    assert rep.graph_stats["dag_board_groups_ge3"] >= 1
    assert rep.failure_start_counts["threefold_repetition"] == 0
    assert rep.starts_succeeding == 1
    print("[PASS] control_07_branching_twofold_not_false_threefold")


def control_08_cached_ancestor_audit_propagation() -> None:
    # Part A: Two distinct starts S1, S2 both step into a shared cached node D where an
    # unauthorized checkmate on Rule 1.2 triggers DEEP_RED_TERMINAL_MISMATCH (yet chess succeeds!).
    s1 = chess.Board("1k6/3Q4/K7/8/8/8/8/8 w - - 0 1")  # Ka6-b6 -> D after Kb8-a8
    s2 = chess.Board("1k6/3Q4/2K5/8/8/8/8/8 w - - 0 1")  # Kc6-b6 -> D after Kb8-a8
    m_start = kf.MethodMemory("phase", "1")
    m_shared = kf.MethodMemory("rule", "1.1")

    def sel_deep_red(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        if mem == m_start:
            wk = next(iter(board.pieces(chess.KING, chess.WHITE)))
            uci = "a6b6" if wk == chess.A6 else "c6b6"
            return _make_result(board, mem, "3.6", [_make_cand(board, uci, "3.6", m_shared)])
        # Shared cached node D (BK=a8, Q=d7, WK=b6): Rule 1.2 delivers checkmate (DEEP RED!)
        diag = kf.Diagnostic(
            code="DEEP_RED_TERMINAL_MISMATCH",
            rule="1.2",
            move_uci="d7b7",
            message="Rule 1.2 requires Black reply, but d7b7 immediately checkmates.",
        )
        c = _make_cand(board, "d7b7", "1.2", kf.MethodMemory("error_terminal", "1.2:checkmate"), (diag,))
        return _make_result(board, mem, "1.2", [c])

    rep_dr = meas.verify_graph(
        [(s1, m_start), (s2, m_start)], selector_fn=sel_deep_red, progress_every=0, log_fn=lambda _: None
    )
    # Chess succeeds for BOTH starts, while DEEP RED propagates to BOTH through the 1 cached node!
    assert rep_dr.starts_succeeding == 2
    assert rep_dr.audit_position_counts["deep_red_terminal_mismatch"] == 1
    assert rep_dr.audit_start_counts["deep_red_terminal_mismatch"] == 2
    assert rep_dr.witnesses["audit_deep_red_terminal_mismatch"]["end_is_checkmate"] is True

    # Part B: Two distinct starts S3, S4 both reach shared cached node (BK=a8, Q=f5, WK=h1, rule:3.1)
    # evaluated by REAL knight_follow.select_moves -> 2 lock moves (Qb5, Qd7) -> UNIQUENESS_CLAIM_VIOLATION!
    s3 = chess.Board("1k6/8/8/5Q2/8/8/8/6K1 w - - 0 1")  # Kg1-h1 -> Kb8-a8 (Wait: Kb8 also has a7/c7/c8; let's use WK=h2/g1 with only Ka8)
    s3 = chess.Board("k7/8/8/5Q2/8/8/8/6K1 w - - 0 1")
    s4 = chess.Board("k7/8/8/5Q2/8/8/7K/8 w - - 0 1")
    m_31 = kf.MethodMemory("rule", "3.1")

    def sel_uniq(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        if mem == m_start:
            # Force Q=f5, WK->h1 (only moves h1, wait Black replies from a8: a7, b8, b7!)
            wk = next(iter(board.pieces(chess.KING, chess.WHITE)))
            uci = "g1h1" if wk == chess.G1 else "h2h1"
            return _make_result(board, mem, "3.6", [_make_cand(board, uci, "3.6", m_31)])
        if mem == m_31 and next(iter(board.pieces(chess.KING, chess.BLACK))) == chess.A8:
            # Real knight_follow.select_moves on (BK=a8, Q=f5, WK=h1) at rule:3.1!
            return kf.select_moves(board, m_31)
        return kf.select_moves(board, kf.initial_memory())

    # Route Black's move into a8 by starting from BK=b8 with Q=f5? Wait: s3 has BK=a8 so after Kh1 Black leaves a8.
    # Start from BK=b8 with Q=f5 (so Black's replies include Kb8-a8 -> reaches cached (BK=a8, Q=f5, WK=h1, rule:3.1)!).
    s3_b8 = chess.Board("1k6/8/8/5Q2/8/8/8/6K1 w - - 0 1")
    s4_b8 = chess.Board("1k6/8/8/5Q2/8/8/7K/8 w - - 0 1")
    rep_uq = meas.verify_graph(
        [(s3_b8, m_start), (s4_b8, m_start)], selector_fn=sel_uniq, progress_every=0, log_fn=lambda _: None
    )
    assert rep_uq.audit_position_counts["uniqueness_claim_violation"] == 1
    assert rep_uq.audit_start_counts["uniqueness_claim_violation"] == 2
    assert rep_uq.uniqueness_violations_by_rule == {"3.1": 1}
    print("[PASS] control_08_cached_ancestor_audit_propagation")


def control_09_boundary_halfmove_counts() -> None:
    # (a) init_hm = 99, mates on move 1 (halfmove 100 is checkmate, NOT 50-move draw) -> SUCCEEDS!
    b99_mate1 = chess.Board("k7/3Q4/1K6/8/8/8/8/8 w - - 99 50")
    rep_a = meas.verify_graph([(b99_mate1, kf.initial_memory())], progress_every=0, log_fn=lambda _: None)
    assert rep_a.starts_succeeding == 1
    assert rep_a.failure_start_counts["fifty_move_draw"] == 0

    # (b) init_hm = 99, non-mating move 1 -> Black non-terminal at halfmove=100 -> FAILS 50-move!
    b99_mate2 = chess.Board("k7/3Q4/2K5/8/8/8/8/8 w - - 99 50")  # 4.1 Kc6-b6 (hm=100 on Black turn!) -> mate next
    rep_b = meas.verify_graph(
        [(b99_mate2, kf.MethodMemory("rule", "4.1"))], progress_every=0, log_fn=lambda _: None
    )
    assert rep_b.starts_succeeding == 0
    assert rep_b.failure_start_counts["fifty_move_draw"] == 1
    assert rep_b.witnesses["failure_fifty_move_draw"]["end_halfmove_clock"] == 100
    assert rep_b.witnesses["failure_fifty_move_draw"]["end_can_claim_fifty_moves"] is True

    # (c) init_hm = 98: mate in 1 succeeds; mate in 2 reaches halfmove=100 on White's turn -> FAILS 50-move!
    b98_mate1 = chess.Board("k7/3Q4/1K6/8/8/8/8/8 w - - 98 50")
    b98_mate2 = chess.Board("k7/3Q4/2K5/8/8/8/8/8 w - - 98 50")
    rep_c1 = meas.verify_graph([(b98_mate1, kf.initial_memory())], progress_every=0, log_fn=lambda _: None)
    rep_c2 = meas.verify_graph(
        [(b98_mate2, kf.MethodMemory("rule", "4.1"))], progress_every=0, log_fn=lambda _: None
    )
    assert rep_c1.starts_succeeding == 1 and rep_c1.failure_start_counts["fifty_move_draw"] == 0
    assert rep_c2.starts_succeeding == 0 and rep_c2.failure_start_counts["fifty_move_draw"] == 1
    assert rep_c2.witnesses["failure_fifty_move_draw"]["end_halfmove_clock"] == 100

    # (d) & (e) init_hm = 0: synthetic chain of exactly 50 White moves (succeeds!) vs 51 White moves (fails!).
    # Use distinct king/queen squares along a non-repeating 51-move walk in target cage (a8, d7):
    # Actually we can just walk WK along 51 distinct exterior squares (there are 56 exterior squares!)
    # while BK toggles a8 <-> b8! Zero board repetitions at all!
    exterior_path = [
        "c6", "d6", "e6", "f6", "g6", "h6",
        "h5", "g5", "f5", "e5", "d5", "c5", "b5", "a5",
        "a4", "b4", "c4", "d4", "e4", "f4", "g4", "h4",
        "h3", "g3", "f3", "e3", "d3", "c3", "b3", "a3",
        "a2", "b2", "c2", "d2", "e2", "f2", "g2", "h2",
        "h1", "g1", "f1", "e1", "d1", "c1", "b1", "a1",
        "b2", "c3", "d4", "e5", "f6",  # Wait: avoid repeating any square! Let's use 52 distinct exterior squares!
    ]
    # Build a 52-square Hamiltonian path inside rows 1..6 + e7..h7 + e8..h8 (all outside a8..d7!):
    snake = [
        "e8", "f8", "g8", "h8",
        "h7", "g7", "f7", "e7",
        "e6", "f6", "g6", "h6",
        "h5", "g5", "f5", "e5", "d5", "c5", "b5", "a5",
        "a4", "b4", "c4", "d4", "e4", "f4", "g4", "h4",
        "h3", "g3", "f3", "e3", "d3", "c3", "b3", "a3",
        "a2", "b2", "c2", "d2", "e2", "f2", "g2", "h2",
        "h1", "g1", "f1", "e1", "d1", "c1", "b1", "a1",
    ]
    # Reverse from a1 up to d6 -> c6 -> b6 (52 + 2 = 54 distinct squares, step by step!).
    walk = list(reversed(snake))  # a1 -> ... -> e6 -> e7 -> ... -> e8 (len 52, every step is 1 king move!)
    # Replace tail so walk ends at b6: take a1..a5 (40 squares), wait: simpler!
    # a1->h1(8), h2->a2(8), a3->h3(8), h4->a4(8), a5->h5(8), h6->b6(7) = 47 squares; prepend e8->h8->h7->e7?
    # Let's build exact 51-square simple king walk ending at b6 (all outside a8..d7!):
    walk51 = [
        "e8", "f8", "g8", "h8",
        "h7", "g7", "f7", "e7",
        "e6", "f6", "g6", "h6",
        "h5", "g5", "f5", "e5", "d5", "c5", "b5", "a5",
        "a4", "b4", "c4", "d4", "e4", "f4", "g4", "h4",
        "h3", "g3", "f3", "e3", "d3", "c3", "b3", "a3",
        "a2", "b2", "c2", "d2", "e2", "f2", "g2", "h2",
        "h1", "g1", "f1", "e1", "d1", "c1", "b1", "a1",
    ]
    # Wait: if we start at index (len - k) and walk BACKWARDS to e8, we aren't at b6; instead put mate via Q=d7 when WK reaches d6->c6->b6!
    # Snake starting at e8 -> ... -> h2 -> g1 -> ... -> a1 doesn't end at b6.
    # Snake starting at a1 and ending at b6 (53 distinct exterior squares, all 1-king-step apart!):
    walk_to_b6 = [
        "a1", "b1", "c1", "d1", "e1", "f1", "g1", "h1",  # 8
        "h2", "g2", "f2", "e2", "d2", "c2", "b2", "a2",  # 16
        "a3", "b3", "c3", "d3", "e3", "f3", "g3", "h3",  # 24
        "h4", "g4", "f4", "e4", "d4", "c4", "b4", "a4",  # 32
        "a5", "b5", "c5", "d5", "e5", "f5", "g5", "h5",  # 40
        "h6", "h7", "h8", "g8", "f8", "e8", "e7", "f7", "g7", "g6", "f6", "e6", "d6", "c6", "b6",  # +15 = 55!
    ]
    assert len(walk_to_b6) == len(set(walk_to_b6)) == 55
    for sq_a, sq_b in zip(walk_to_b6, walk_to_b6[1:]):
        assert kf.is_adjacent(chess.parse_square(sq_a), chess.parse_square(sq_b)), f"Not adjacent: {sq_a}->{sq_b}"

    next_sq_map = {chess.parse_square(a): b for a, b in zip(walk_to_b6, walk_to_b6[1:])}
    m_walk = kf.MethodMemory("rule", "4.1")

    def sel_walk(board: chess.Board, mem: kf.MethodMemory) -> kf.SelectionResult:
        wk = next(iter(board.pieces(chess.KING, chess.WHITE)))
        if wk == chess.B6:
            return _make_result(board, mem, "4.2", [_make_cand(board, "d7b7", "4.2", kf.MethodMemory("finished", "mate"))])
        dst_name = next_sq_map[wk]
        uci = chess.square_name(wk) + dst_name
        return _make_result(board, mem, "4.1", [_make_cand(board, uci, "4.1", m_walk)])

    # For exactly 50 White moves: 49 king steps + 1 mate -> start at walk_to_b6[-50] (index 5)!
    b_50 = meas.board_from_kqk(chess.parse_square(walk_to_b6[-50]), chess.D7, chess.A8, halfmove=0)
    rep_50 = meas.verify_graph([(b_50, m_walk)], selector_fn=sel_walk, progress_every=0, log_fn=lambda _: None)
    assert rep_50.starts_succeeding == 1, f"50-White-move mate falsely failed: {rep_50.failure_start_counts}"
    assert rep_50.per_start[0].longest_mating_white_moves == 50
    assert rep_50.per_start[0].max_nonterminal_halfmove == 98
    assert rep_50.failure_start_counts["fifty_move_draw"] == 0

    # For exactly 51 White moves: 50 king steps + 1 mate -> start at walk_to_b6[-51] (index 4)!
    b_51 = meas.board_from_kqk(chess.parse_square(walk_to_b6[-51]), chess.D7, chess.A8, halfmove=0)
    rep_51 = meas.verify_graph([(b_51, m_walk)], selector_fn=sel_walk, progress_every=0, log_fn=lambda _: None)
    assert rep_51.starts_succeeding == 0
    assert rep_51.per_start[0].max_nonterminal_halfmove == 100
    assert rep_51.failure_start_counts["fifty_move_draw"] == 1
    assert rep_51.witnesses["failure_fifty_move_draw"]["end_halfmove_clock"] == 100
    assert rep_51.witnesses["failure_fifty_move_draw"]["end_can_claim_fifty_moves"] is True
    print("[PASS] control_09_boundary_halfmove_counts")


def control_10_all_start_undefined_when_failing_even_if_exhaustive() -> None:
    s_ok = chess.Board("1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1")
    s_gap = chess.Board("k7/8/8/8/7Q/8/8/7K w - - 0 1")
    rep = meas.verify_graph(
        [(s_ok, kf.initial_memory()), (s_gap, kf.MethodMemory("rule", "3.1"))],
        exhaustive_domain=True,
        progress_every=0,
        log_fn=lambda _: None,
    )
    assert rep.starts_examined == 2
    assert rep.starts_succeeding == 1
    assert rep.all_start_max_L is None
    assert rep.all_start_mean_L is None
    assert rep.success_cohort_max_L == 1
    assert rep.success_cohort_sum_L == 1
    print("[PASS] control_10_all_start_undefined_when_failing_even_if_exhaustive")


def main() -> None:
    control_01_success_real_selector()
    control_02_failing_choice_not_hidden_by_mate()
    control_03_queen_loss_and_instruction_gap()
    control_04_cycle_in_memory_state()
    control_05_twofold_vs_threefold_white_turn_distinct_memories()
    control_06_twofold_vs_threefold_black_turn_distinct_memories()
    control_07_branching_twofold_not_false_threefold()
    control_08_cached_ancestor_audit_propagation()
    control_09_boundary_halfmove_counts()
    control_10_all_start_undefined_when_failing_even_if_exhaustive()
    print("ALL 10 MEASUREMENT HARNESS CONTROLS PASSED.")


if __name__ == "__main__":
    main()
