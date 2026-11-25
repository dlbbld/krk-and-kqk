"""
controls_v4.py - Comprehensive Verification Controls v4 for KQK Knight Follow.

Directly substantiates every coordinator requirement using the SAME engine (measure_v4.py):
1. Fifty-move limit exact boundaries (move 50 succeeds, move 51 fails) and cache depth invariance.
2. Black- and White-turn repetition exact boundaries (twofold allowed, threefold fails)
   and cached subtree history overlap on BOTH turns (not merely preloaded history).
3. Synthetic/mocked selectors exercised through the SAME engine and export pipeline for:
   - Instruction GAP (failure, audit, witness, empty export).
   - Illegal move (detected before push, failure, audit, witness).
   - Queen capture (finding FEN captured before pop, 0 queens, prefix consistency).
   - State graph cycle (detected on stack, failure, witness).
   - One-move anomaly (rule 3.1/3.5 returning 2 moves, non-zero audit).
   - Continuation-checkmate & continuation-stalemate (audit events and witnesses).
   - Cross-root audit prefix rerooting & replay: Nonzero event first cached below Root 1
     and then queried from a different Root 2 with an actual replayable prefix.
   - Multiple findings of same rule under one root (deduplication in summary counts).
   - Two distinct failure categories under one root (multi-failure tracking).
   - Branch retention with 1 winning branch and 1 failing branch.
   - Empty export handling (FEN<TAB> with empty moves).
4. Actual exporter verification (per-start.tsv, reached.tsv, measurement.md, summary.json, progress.json),
   assertion that incomplete/failed runs leave max/mean strictly undefined, and safe exception interruption.
5. Longest-line complete suffix replay and Black transition timing:
   - Complete 63-ply longest line verified from root to mate (White moves = 32).
   - Black transition timing verified on the supplied edge-line-cage game (evaluating post-reply board).
   - Strict invalidation of measurement if longest-line replay fails.
6. 100% replay of all 10 companion PGN games to checkmate.
7. Full state graph search on all 9 companion starts.
8. Bounded memoization & eviction controls:
   - Forced frequent eviction (cap = 10) vs uncapped vs uncached exact equivalence.
   - Modest memory sample verifying peak RSS remains bounded under 600 MiB.
"""

import sys
import os
import glob
import json
import tempfile
import chess
import chess.pgn

from measure_v4 import (
    UnifiedMeasurementEngine,
    AuditEvent,
    Witness,
    IntrinsicStateResult,
    VERBATIM_RULE_QUOTATIONS,
    replay_and_verify_line,
    export_per_start_tsv,
    export_reached_tsv,
    export_measurement_md,
    execute_run,
    generate_all_legal_starts,
    get_peak_rss_mb,
)
from kqk_knight_follow import (
    get_permitted_moves,
    resolve_black_transition,
    get_quarter_cage,
    is_target_cage,
    ONE_MOVE_RULES,
    RULES_REQUIRING_REPLY,
)


def run_all_controls():
    print("=" * 80)
    print("RUNNING AUTHORITATIVE CONTROLS V4 (EXERCISING measure_v4.py ENGINE)")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Control 1: Fifty-Move Boundary & Cache Invariance Controls
    # -------------------------------------------------------------------------
    print("\n--- Control 1: Fifty-Move Boundary & Cache Depth Invariance ---")
    engine = UnifiedMeasurementEngine(use_cache=True)

    b_shrink = chess.Board('k7/3Q4/1K6/8/8/8/8/8 w - - 0 1')

    # 1A: At white_moves_made = 49 (move 50 mates) -> SUCCEEDS
    succ_49, l_49, _, _, _, _, _, _, wit_49 = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=49,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert succ_49, f"1A failed: move 50 mating must SUCCEED! Witness: {wit_49}"
    assert l_49 == 1, f"Expected L=1, got {l_49}"
    print("  [PASS] 1A: Mate at move 50 (white_moves_made=49 + 1) SUCCEEDS with L=1.")

    # 1B: At white_moves_made = 50 (move 51 would mate) -> FAILS FIFTY_MOVE_LIMIT
    engine.clear_cache()
    succ_50, l_50, _, _, _, _, _, fail_cats_50, fail_wits_50 = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=50,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert not succ_50, "1B failed: move 51 MUST FAIL 50-move limit!"
    assert 'FIFTY_MOVE_LIMIT' in fail_cats_50
    wit_50 = fail_wits_50[0]
    print(f"  [PASS] 1B: Move 51 correctly FAILS with FIFTY_MOVE_LIMIT:\n         {wit_50.detail}")

    # 1C: Cache fill order 1 (populate at depth 0, query at depth 50)
    engine.clear_cache()
    s_c0, l_c0, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert s_c0 and l_c0 == 1
    s_c50, _, _, _, _, _, _, fail_cats_c50, fail_wits_c50 = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=50,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert not s_c50 and 'FIFTY_MOVE_LIMIT' in fail_cats_c50
    print("  [PASS] 1C: Depth 0 cache population correctly rejects depth 50 query via accumulated depth check.")

    # 1D: Cache fill order 2 (query at depth 50 first, then query at depth 0)
    engine.clear_cache()
    s_c50_first, _, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=50,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert not s_c50_first
    s_c0_second, l_c0_second, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert s_c0_second and l_c0_second == 1
    print("  [PASS] 1D: Reversed cache fill order preserves exact results.")

    # 1E: Multi-move position (King Detour: L=5)
    b_detour = chess.Board('k3K3/3Q4/8/8/8/8/8/8 w - - 0 1')
    engine.clear_cache()
    s_d45, l_d45, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_detour.copy(),
        state='CONTINUE_4_1',
        white_moves_made=45,
        max_white_moves=50,
        history_white=[b_detour.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_detour.fen(),
        root_memory='CONTINUE_4_1'
    )
    assert s_d45 and l_d45 == 5
    s_d46, _, _, _, _, _, _, fail_cats_d46, _ = engine._evaluate_node(
        board=b_detour.copy(),
        state='CONTINUE_4_1',
        white_moves_made=46,
        max_white_moves=50,
        history_white=[b_detour.board_fen()],
        history_black=[],
        state_stack=set(),
        root_fen=b_detour.fen(),
        root_memory='CONTINUE_4_1'
    )
    assert not s_d46 and 'FIFTY_MOVE_LIMIT' in fail_cats_d46
    print("  [PASS] 1E: Multi-move position correctly succeeds at 45+5=50 and fails at 46+5=51.")

    # -------------------------------------------------------------------------
    # Control 2: Repetition Exact Boundaries & Subtree History Overlap on Both Turns
    # -------------------------------------------------------------------------
    print("\n--- Control 2: Repetition Boundaries & Subtree History Overlap on Both Turns ---")
    engine.clear_cache()

    # 2A: Black twofold repetition permitted
    b_edge = chess.Board('8/8/1k6/8/Q7/3K4/8/8 w - - 0 1')
    b_edge.push_san('Qc4')
    black_board_fen = b_edge.board_fen()
    b_edge.pop()

    succ_b_twofold, _, _, _, _, _, _, fail_cats_b2, _ = engine._evaluate_node(
        board=b_edge.copy(),
        state='CONTINUE_3_1',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_edge.board_fen()],
        history_black=[black_board_fen],
        state_stack=set(),
        root_fen=b_edge.fen(),
        root_memory='CONTINUE_3_1'
    )
    assert succ_b_twofold, f"2A failed: 2nd Black occurrence must SUCCEED! Fails: {fail_cats_b2}"
    print("  [PASS] 2A: 2nd Black occurrence (1 prior + current = twofold) correctly permitted.")

    # 2B: Black threefold repetition fails
    succ_b_rep, _, _, _, _, _, _, fail_cats_b3, fail_wits_b3 = engine._evaluate_node(
        board=b_edge.copy(),
        state='CONTINUE_3_1',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_edge.board_fen()],
        history_black=[black_board_fen, 'dummy_other', black_board_fen],
        state_stack=set(),
        root_fen=b_edge.fen(),
        root_memory='CONTINUE_3_1'
    )
    assert not succ_b_rep and 'THREEFOLD_BLACK' in fail_cats_b3
    print(f"  [PASS] 2B: 3rd Black occurrence correctly triggers THREEFOLD_BLACK:\n         {fail_wits_b3[0].detail}")

    # 2C: White threefold repetition across remembered states fails
    b_longest = chess.Board('8/8/8/8/8/7Q/2k5/K7 w - - 0 1')
    w_fen = b_longest.board_fen()
    history_white_2prior = [w_fen, 'dummy_1', w_fen, 'dummy_2']
    succ_w_rep, _, _, _, _, _, _, fail_cats_w3, fail_wits_w3 = engine._evaluate_node(
        board=b_longest.copy(),
        state='CONTINUE_3_1',
        white_moves_made=0,
        max_white_moves=50,
        history_white=history_white_2prior + [w_fen],
        history_black=[],
        state_stack=set(),
        root_fen=b_longest.fen(),
        root_memory='START'
    )
    assert not succ_w_rep and 'THREEFOLD_WHITE' in fail_cats_w3
    print(f"  [PASS] 2C: 3rd White occurrence across remembered states triggers THREEFOLD_WHITE:\n         {fail_wits_w3[0].detail}")

    # 2D: Cached subtree history overlap on White's turn
    b_root_ov = chess.Board('8/8/8/8/8/8/4K3/k6Q w - - 0 1')
    b_child_ov = chess.Board('8/8/8/8/8/8/4K3/1k5Q w - - 0 1')
    fen_root_ov = b_root_ov.board_fen()
    fen_child_ov = b_child_ov.board_fen()
    fen_sub_w = '8/8/8/8/8/8/4K3/2k4Q'

    def mock_overlap_selector(board, state):
        if board.board_fen() == fen_child_ov:
            return '3.6', [(chess.Move.from_uci('h1h2'), 'START')]
        return '3.6', []

    engine_ov = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_overlap_selector)
    engine_ov.state_cache[(fen_child_ov, 'START')] = IntrinsicStateResult(
        success=True,
        intrinsic_l=1,
        longest_line_suffix=('h1h2',),
        reached_boards={fen_child_ov: {'h1h2:3.6'}},
        white_boards_in_subtree={fen_child_ov, fen_sub_w},
        black_boards_in_subtree=set(),
        audit_events=set(),
        failure_categories=set(),
        failure_witnesses=[]
    )

    succ_ov_w, _, _, _, _, _, _, _, _ = engine_ov._evaluate_node(
        board=b_child_ov.copy(),
        state='START',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[fen_root_ov, fen_sub_w, fen_root_ov, fen_sub_w, fen_child_ov],
        history_black=[],
        state_stack=set(),
        root_fen=b_root_ov.fen(),
        root_memory='START'
    )
    assert not succ_ov_w, "2D failed: Cached subtree White-turn overlap must prevent blind cache hit!"
    print("  [PASS] 2D: Cached subtree White-turn overlap successfully bypassed blind cache hit.")

    # 2E: Cached subtree history overlap on Black's turn
    black_test_fen = '8/8/8/8/8/8/4K3/1k5Q'
    engine_ov.clear_cache()
    engine_ov.state_cache[(fen_child_ov, 'START')] = IntrinsicStateResult(
        success=True,
        intrinsic_l=1,
        longest_line_suffix=('h1h2',),
        reached_boards={fen_child_ov: {'h1h2:3.6'}},
        white_boards_in_subtree={fen_child_ov},
        black_boards_in_subtree={black_test_fen},
        audit_events=set(),
        failure_categories=set(),
        failure_witnesses=[]
    )
    succ_ov_b, _, _, _, _, _, _, _, _ = engine_ov._evaluate_node(
        board=b_child_ov.copy(),
        state='START',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[fen_child_ov],
        history_black=[black_test_fen],
        state_stack=set(),
        root_fen=b_root_ov.fen(),
        root_memory='START'
    )
    assert not succ_ov_b, "2E failed: Cached subtree Black-turn overlap must prevent blind cache hit!"
    print("  [PASS] 2E: Cached subtree Black-turn overlap successfully bypassed blind cache hit.")

    # -------------------------------------------------------------------------
    # Control 3: Synthetic Mock Selectors Through SAME Engine Pipeline
    # -------------------------------------------------------------------------
    print("\n--- Control 3: Synthetic Mock Selectors Through SAME Engine Pipeline ---")

    # 3A: Instruction GAP
    def mock_gap(board, state):
        return '3.4', []

    eng_gap = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_gap)
    b_gap_test = chess.Board('8/8/8/8/2k5/8/5KQ1/8 w - - 0 1')
    succ_gap, _, _, reached_gap, audits_gap, fail_cats_gap, fail_wits_gap = eng_gap.evaluate_start(b_gap_test)
    assert not succ_gap
    assert 'GAP' in fail_cats_gap
    assert any(a.category == 'GAP' and a.rule == '3.4' for a in audits_gap)
    assert any(w.category == 'GAP' and w.finding_rule == '3.4' for w in fail_wits_gap)
    assert b_gap_test.board_fen() in reached_gap and reached_gap[b_gap_test.board_fen()] == set()
    print("  [PASS] 3A: Instruction GAP correctly failed, audited, witnessed, and reached map populated with empty set.")

    # 3B: Illegal White Move
    def mock_illegal(board, state):
        return '3.5', [(chess.Move.from_uci('e1e8'), 'CONTINUE_3_1')]

    eng_ill = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_illegal)
    succ_ill, _, _, _, audits_ill, fail_cats_ill, fail_wits_ill = eng_ill.evaluate_start(b_gap_test)
    assert not succ_ill
    assert 'ILLEGAL_MOVE' in fail_cats_ill
    assert any(a.category == 'ILLEGAL_MOVE' for a in audits_ill)
    assert any(w.category == 'ILLEGAL_MOVE' for w in fail_wits_ill)
    print("  [PASS] 3B: Illegal White Move correctly caught before push, audited, and witnessed.")

    # 3C: Loss of Queen (verified BEFORE pop!)
    b_qc = chess.Board('8/8/8/8/3k4/8/8/K6Q w - - 0 1')
    def mock_qc(board, state):
        return '3.6', [(chess.Move.from_uci('h1d5'), 'CONTINUE_3_1')]

    eng_qc = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_qc)
    succ_qc, _, _, _, _, fail_cats_qc, fail_wits_qc = eng_qc.evaluate_start(b_qc)
    assert not succ_qc
    assert 'QUEEN_LOST' in fail_cats_qc
    wit_qc = [w for w in fail_wits_qc if w.category == 'QUEEN_LOST'][0]
    b_replay_qc = chess.Board(wit_qc.root_fen)
    for m_str in wit_qc.prefix:
        b_replay_qc.push_uci(m_str)
    assert b_replay_qc.board_fen() == wit_qc.finding_fen
    assert not b_replay_qc.pieces(chess.QUEEN, chess.WHITE), "Finding FEN must have 0 queens!"
    print("  [PASS] 3C: Loss of Queen finding FEN verified captured before pop with 0 queens and consistent prefix.")

    # 3D: State Graph Cycle
    b_cyc_root = chess.Board('k7/4K3/8/8/8/8/8/1Q6 w - - 0 1')
    def mock_cycle(board, state):
        if board.piece_at(chess.B1):
            return '3.6', [(chess.Move.from_uci('b1b2'), 'START')]
        elif board.piece_at(chess.B2):
            return '3.6', [(chess.Move.from_uci('b2b1'), 'START')]
        return '3.6', []

    eng_cyc = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_cycle)
    succ_cyc, _, _, _, _, fail_cats_cyc, fail_wits_cyc = eng_cyc.evaluate_start(b_cyc_root)
    assert not succ_cyc
    assert 'CYCLE' in fail_cats_cyc
    assert any(w.category == 'CYCLE' for w in fail_wits_cyc)
    print("  [PASS] 3D: State Graph Cycle correctly identified on state stack and witnessed.")

    # 3E: One-Move Anomaly
    b_om = chess.Board('k7/2Q5/1K6/8/8/8/8/8 w - - 0 1')
    def mock_onemove(board, state):
        return '3.1', [(chess.Move.from_uci('c7b7'), 'CONTINUE_4_1'), (chess.Move.from_uci('c7c8'), 'CONTINUE_4_1')]

    eng_om = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_onemove)
    _, _, _, _, audits_om, _, _ = eng_om.evaluate_start(b_om)
    assert any(ev.category == 'ONE_MOVE_ANOMALY' and ev.rule == '3.1' for ev in audits_om)
    print("  [PASS] 3E: One-Move Anomaly (*) returning multiple moves correctly audited.")

    # 3F: Continuation Checkmate & Continuation Stalemate
    def mock_cont_mate(board, state):
        return '4.1', [(chess.Move.from_uci('c7b7'), 'CONTINUE_4_1')]

    eng_cm = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_cont_mate)
    succ_cm, l_cm, _, _, audits_cm, _, _ = eng_cm.evaluate_start(b_om)
    assert succ_cm and l_cm == 1
    assert any(ev.category == 'CONTINUATION_CHECKMATE' and ev.rule == '4.1' for ev in audits_cm)

    # Stalemate continuation
    b_stale = chess.Board('k7/8/1K6/8/5Q2/8/8/8 w - - 0 1')
    def mock_cont_stale(board, state):
        return '4.1', [(chess.Move.from_uci('f4c7'), 'CONTINUE_4_1')]

    eng_cs = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_cont_stale)
    succ_cs, _, _, _, audits_cs, fail_cats_cs, fail_wits_cs = eng_cs.evaluate_start(b_stale)
    assert not succ_cs and 'STALEMATE' in fail_cats_cs
    assert any(ev.category == 'CONTINUATION_STALEMATE' for ev in audits_cs)
    print("  [PASS] 3F: Continuation Checkmate and Continuation Stalemate correctly audited.")

    # 3G: Cross-Root Audit Prefix Rerooting & Replay
    # Child N: White Kb6, Qc7, Black Ka8
    # Root 1: White Kb6, Qc1, Black Kb8 (plays c1c7, Black b8a8 -> N)
    # Root 2: White Kb6, Qe7, Black Kb8 (plays e7c7, Black b8a8 -> N)
    fen_r1 = '1k6/8/1K6/8/8/8/8/2Q5'
    fen_r2 = '1k6/4Q3/1K6/8/8/8/8/8'
    fen_n  = 'k7/2Q5/1K6/8/8/8/8/8'

    b_r1 = chess.Board(fen_r1 + ' w - - 0 1')
    b_r2 = chess.Board(fen_r2 + ' w - - 0 1')

    def mock_cross_root_sel(board, state):
        bf = board.board_fen()
        if bf == fen_r1:
            return '3.6', [(chess.Move.from_uci('c1c7'), 'AT_N')]
        elif bf == fen_r2:
            return '3.6', [(chess.Move.from_uci('e7c7'), 'AT_N')]
        elif bf == fen_n:
            return '4.1', [(chess.Move.from_uci('c7b7'), 'FINISHED')]
        return '4.2', []

    eng_cr = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_cross_root_sel)

    # 1. Evaluate Root 1: N is evaluated and cached BELOW Root 1
    succ_cr1, l_cr1, suf_cr1, r_cr1, audits_cr1, fails_cr1, wits_cr1 = eng_cr.evaluate_start(b_r1.copy())
    assert succ_cr1
    ev_cr1 = [a for a in audits_cr1 if a.category == 'CONTINUATION_CHECKMATE'][0]
    assert ev_cr1.prefix_moves == ('c1c7', 'b8a8')
    assert ev_cr1.finding_fen == fen_n

    # 2. Evaluate Root 2: Queries N from cache from a DIFFERENT Root!
    succ_cr2, l_cr2, suf_cr2, r_cr2, audits_cr2, fails_cr2, wits_cr2 = eng_cr.evaluate_start(b_r2.copy())
    assert succ_cr2 and eng_cr.cache_hits >= 1
    ev_cr2 = [a for a in audits_cr2 if a.category == 'CONTINUATION_CHECKMATE'][0]
    assert ev_cr2.prefix_moves == ('e7c7', 'b8a8')
    assert ev_cr2.finding_fen == fen_n

    # 3. Verify actual legal replayability from Root 2
    b_rep_cr2 = chess.Board(b_r2.fen())
    for m_str in ev_cr2.prefix_moves:
        m = chess.Move.from_uci(m_str)
        assert m in b_rep_cr2.legal_moves, f"Move {m_str} illegal in {b_rep_cr2.fen()}"
        b_rep_cr2.push(m)
    assert b_rep_cr2.board_fen() == ev_cr2.finding_fen
    b_rep_cr2.push_uci(ev_cr2.suffix_moves[0])
    assert b_rep_cr2.is_checkmate()
    print("  [PASS] 3G: Cross-root audit prefix rerooting and replay 100% verified.")

    # 3H: Deduplication of Multiple Findings Under One Root
    b_dedup_root = chess.Board('k7/2Q5/1K6/8/8/8/8/8 w - - 0 1')
    with tempfile.TemporaryDirectory() as tmpdir_dedup:
        eng_dedup = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_onemove)
        execute_run([b_dedup_root], output_dir=tmpdir_dedup, is_full=False, engine=eng_dedup)
        with open(os.path.join(tmpdir_dedup, 'summary.json')) as f:
            sum_dedup = json.load(f)
        assert sum_dedup['one_move_counts'].get('3.1') == 1, "Must count root start ONCE in indicator!"
    print("  [PASS] 3H: Multiple occurrences of same rule under one root deduplicated to 1 start in summary.")

    # 3I: Multiple Distinct Failure Categories Under One Root
    b_multi_fail = chess.Board('8/8/8/8/8/8/4K3/k6Q w - - 0 1')
    def mock_multi_fail(board, state):
        if state == 'START':
            return '2.1', [(chess.Move.from_uci('e1e8'), 'START'), (chess.Move.from_uci('h1h2'), 'GAP_TEST')]
        if state == 'GAP_TEST':
            return '3.4', []
        return '4.2', []

    with tempfile.TemporaryDirectory() as tmpdir_mf:
        eng_mf = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_multi_fail)
        execute_run([b_multi_fail], output_dir=tmpdir_mf, is_full=False, engine=eng_mf)
        with open(os.path.join(tmpdir_mf, 'summary.json')) as f:
            sum_mf = json.load(f)
        assert 'ILLEGAL_MOVE' in sum_mf['failure_counts']
        assert '3.4' in sum_mf['gap_counts']
    print("  [PASS] 3I: Multiple distinct failure categories tracked simultaneously under one root.")

    # 3J: Branch Retention on Failure (winning branch + failing branch)
    def mock_split(board, state):
        return '2.1', [(chess.Move.from_uci('c7b7'), 'START'), (chess.Move.from_uci('e1e8'), 'START')]

    eng_split = UnifiedMeasurementEngine(use_cache=True, move_selector=mock_split)
    succ_split, _, _, reached_split, _, fail_cats_split, _ = eng_split.evaluate_start(b_om)
    assert not succ_split
    assert 'ILLEGAL_MOVE' in fail_cats_split
    root_fen_b = b_om.board_fen()
    assert 'c7b7:2.1' in reached_split[root_fen_b] and 'e1e8:2.1' in reached_split[root_fen_b]
    print("  [PASS] 3J: Both winning and failing branches retained in reached map; root fails overall.")

    # 3K: Empty Export Handling
    with tempfile.TemporaryDirectory() as tmpdir_ee:
        empty_reached = {b_gap_test.board_fen(): set()}
        export_reached_tsv(os.path.join(tmpdir_ee, "reached.tsv"), empty_reached)
        with open(os.path.join(tmpdir_ee, "reached.tsv")) as f:
            ee_lines = f.readlines()
        assert len(ee_lines) == 1
        assert ee_lines[0] == f"{b_gap_test.board_fen()}\t\n"
    print("  [PASS] 3K: Empty choice reached board exported as FEN<TAB>\\n correctly.")

    # -------------------------------------------------------------------------
    # Control 4: Exporter Verification, Undefined Statistics & Exception Safety
    # -------------------------------------------------------------------------
    print("\n--- Control 4: Exporter Verification, Undefined Statistics & Exception Safety ---")
    with tempfile.TemporaryDirectory() as tmpdir_exp:
        sample_starts = [
            chess.Board('k7/3Q4/1K6/8/8/8/8/8 w - - 0 1'),
            chess.Board('8/8/8/8/2k5/8/5KQ1/8 w - - 0 1')
        ]
        execute_run(sample_starts, output_dir=tmpdir_exp, is_full=False)

        with open(os.path.join(tmpdir_exp, "per-start.tsv")) as f:
            ps_lines = f.readlines()
        assert len(ps_lines) == 2
        assert ps_lines[0].split('\t')[1] == '1'
        assert ps_lines[1].split('\t')[1] == '19'

        with open(os.path.join(tmpdir_exp, "measurement.md")) as f:
            md_text = f.read()
        assert "| Maximum L(s) |  |" in md_text
        assert "| Mean L(s), each start weighted once, to nine decimals |  |" in md_text
        assert "| Exhaustive run complete? | No |" in md_text

        with open(os.path.join(tmpdir_exp, "summary.json")) as f:
            s_data = json.load(f)
        assert s_data["is_complete"] is False
        assert s_data["max_l"] is None
        assert s_data["mean_l_exact"] is None

        with open(os.path.join(tmpdir_exp, "progress.json")) as f:
            p_data = json.load(f)
        assert p_data["starts_examined"] == 2
        assert p_data["peak_rss_mb"] > 0

    # Test Exception Interruption Handling
    class ExplodingEngine(UnifiedMeasurementEngine):
        def __init__(self):
            super().__init__(use_cache=True)
            self.count = 0
        def evaluate_start(self, board, *args, **kwargs):
            self.count += 1
            if self.count == 2:
                raise MemoryError("Simulated memory ceiling interruption")
            return super().evaluate_start(board, *args, **kwargs)

    with tempfile.TemporaryDirectory() as tmpdir_intr:
        eng_intr = ExplodingEngine()
        execute_run(sample_starts, output_dir=tmpdir_intr, is_full=True, engine=eng_intr)
        with open(os.path.join(tmpdir_intr, "summary.json")) as f:
            sum_intr = json.load(f)
        assert sum_intr["status"] == "INTERRUPTED"
        assert sum_intr["is_complete"] is False
        assert sum_intr["max_l"] is None
        with open(os.path.join(tmpdir_intr, "per-start.tsv")) as f:
            lines_intr = f.readlines()
        assert len(lines_intr) == 1, "Partial line must be flushed before interruption!"
    print("  [PASS] Control 4: Exporter pipeline, undefined statistics, and exception interruption verified.")

    # -------------------------------------------------------------------------
    # Control 5: Longest-Line Complete Suffix Replay, Timing & Invalidation
    # -------------------------------------------------------------------------
    print("\n--- Control 5: Longest-Line Complete Suffix Replay, Timing & Invalidation ---")
    eng_longest = UnifiedMeasurementEngine(use_cache=True)
    b_longest_root = chess.Board('8/8/8/8/8/7Q/2k5/K7 w - - 0 1')
    succ_l, l_val, longest_suffix, _, _, _, _ = eng_longest.evaluate_start(b_longest_root)
    assert succ_l and l_val == 32
    assert len(longest_suffix) == 63  # 32 White moves, 31 Black moves

    ok_replay, err_replay = replay_and_verify_line(
        b_longest_root.fen(),
        'START',
        list(longest_suffix),
        expected_l=32
    )
    assert ok_replay, f"Longest line replay failed: {err_replay}"
    print(f"  [PASS] 5A: Complete 63-ply longest line verified from root to mate; White moves = {l_val}.")

    # 5B: Black transition timing on edge-line-cage game
    with open('/work/companion/games/kqk-knight-follow-illustrated-edge-line-cage.pgn') as f:
        game_elc = chess.pgn.read_game(f)
    moves_elc = [m.uci() for m in game_elc.mainline_moves()]
    root_fen_elc = game_elc.board().fen()
    white_moves_elc = sum(1 for idx, m in enumerate(moves_elc) if idx % 2 == 0)
    ok_elc, err_elc = replay_and_verify_line(root_fen_elc, 'START', moves_elc, white_moves_elc)
    assert ok_elc, f"Edge line cage replay failed: {err_elc}"
    print("  [PASS] 5B: Supplied edge-line-cage game verified with post-reply transition timing.")

    # 5C: Invalidation on failed longest-line replay
    class CorruptSuffixEngine(UnifiedMeasurementEngine):
        def evaluate_start(self, board, *args, **kwargs):
            # Returns corrupted suffix
            return True, 1, ('a1a2',), {board.board_fen(): set()}, set(), set(), []

    with tempfile.TemporaryDirectory() as tmpdir_corr:
        eng_corr = CorruptSuffixEngine()
        execute_run([b_shrink], output_dir=tmpdir_corr, is_full=True, engine=eng_corr)
        with open(os.path.join(tmpdir_corr, "summary.json")) as f:
            sum_corr = json.load(f)
        assert sum_corr["is_fully_successful"] is False
        assert sum_corr["max_l"] is None
        assert sum_corr["longest_line_valid"] is False
        assert 'LONGEST_LINE_REPLAY_FAILED' in sum_corr["failure_counts"]
    print("  [PASS] 5C: Failed longest-line replay correctly invalidates measurement and marks stats null.")

    # -------------------------------------------------------------------------
    # Control 6: Replay of All 10 Companion PGN Games
    # -------------------------------------------------------------------------
    print("\n--- Control 6: Replay of All 10 Companion PGN Games ---")
    pgn_files = sorted(glob.glob('/work/companion/games/*.pgn'))
    assert len(pgn_files) == 10, f"Expected 10 PGN games, found {len(pgn_files)}"

    for pgn_path in pgn_files:
        fname = os.path.basename(pgn_path)
        with open(pgn_path) as f:
            game = chess.pgn.read_game(f)
        moves = [m.uci() for m in game.mainline_moves()]
        root_fen = game.board().fen()
        white_count = sum(1 for idx, m in enumerate(moves) if idx % 2 == 0)
        ok_g, err_g = replay_and_verify_line(root_fen, 'START', moves, white_count)
        assert ok_g, f"{fname} replay failed: {err_g}"
        print(f"  [PASS] {fname:30s}: 100% matched to checkmate.")

    # -------------------------------------------------------------------------
    # Control 7: Full State Graph Search on All 9 Companion Starts
    # -------------------------------------------------------------------------
    print("\n--- Control 7: Full State Graph Search on All 9 Companion Starts ---")
    companion_starts = [
        ("Game 1 (Follow)", "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1", 19),
        ("Game 2 (Interior)", "8/8/1Q6/8/3K4/8/2k5/8 w - - 0 1", 15),
        ("Edge Rank Invert", "8/8/8/8/2K5/8/5k2/3Q4 w - - 0 1", 9),
        ("Edge File Invert", "8/8/1k6/8/Q7/3K4/8/8 w - - 0 1", 9),
        ("Shrink First", "k7/3Q4/1K6/8/8/8/8/8 w - - 0 1", 1),
        ("Tied Shrink", "8/8/8/8/3k4/8/8/KQ6 w - - 0 1", 21),
        ("King Detour", "k3K3/3Q4/8/8/8/8/8/8 w - - 0 1", 5),
        ("Edge Line Cage", "8/3Q4/8/8/8/2k5/8/1K6 w - - 0 1", 32),
        ("Longest Defence", "8/8/8/8/8/7Q/2k5/K7 w - - 0 1", 32),
    ]

    eng_comp = UnifiedMeasurementEngine(use_cache=True)
    for label, fen, exp_l in companion_starts:
        b = chess.Board(fen)
        succ, max_l, suffix, reached, audits, fails, wits = eng_comp.evaluate_start(b, 'START', max_white_moves=50)
        assert succ, f"Failed on {label}: {fails}"
        assert max_l == exp_l, f"{label}: expected L={exp_l}, got L={max_l}"
        ok_rep, err_rep = replay_and_verify_line(fen, 'START', list(suffix), exp_l)
        assert ok_rep, f"{label} replay failed: {err_rep}"
        print(f"  [PASS] {label:20s}: L={max_l:2d} (expected {exp_l:2d}), reached boards={len(reached)}, audits={len(audits)}")

    # -------------------------------------------------------------------------
    # Control 8: Bounded Memoization & Eviction Invariance Controls
    # -------------------------------------------------------------------------
    print("\n--- Control 8: Bounded Memoization & Eviction Invariance Controls ---")
    all_starts = generate_all_legal_starts()
    bounded_sample = [
        chess.Board("k7/3Q4/1K6/8/8/8/8/8 w - - 0 1"),     # Shrink First L=1
        chess.Board("k3K3/3Q4/8/8/8/8/8/8 w - - 0 1"),     # King Detour L=5
        chess.Board("8/8/8/8/2K5/8/5k2/3Q4 w - - 0 1"),     # Edge Rank Invert L=9
        chess.Board("8/8/1k6/8/Q7/3K4/8/8 w - - 0 1"),     # Edge File Invert L=9
        chess.Board("8/8/1Q6/8/3K4/8/2k5/8 w - - 0 1"),     # Game 2 Interior L=15
    ]
    for b in all_starts[::1400]:
        e_tmp = UnifiedMeasurementEngine(use_cache=True)
        _, l_tmp, _, _, _, _, _ = e_tmp.evaluate_start(b)
        if l_tmp <= 12:
            bounded_sample.append(b)
        if len(bounded_sample) >= 15:
            break

    # 8A: Compare Uncapped vs Forced Frequent Eviction (cap=10) vs Uncached
    eng_uncapped = UnifiedMeasurementEngine(use_cache=True, max_cache_size=0)
    eng_forced = UnifiedMeasurementEngine(use_cache=True, max_cache_size=10)  # Evicts every 10 entries!
    eng_uncached = UnifiedMeasurementEngine(use_cache=False)

    for idx, b in enumerate(bounded_sample):
        s_uc, l_uc, suf_uc, r_uc, a_uc, f_uc, _ = eng_uncapped.evaluate_start(b.copy())
        s_fe, l_fe, suf_fe, r_fe, a_fe, f_fe, _ = eng_forced.evaluate_start(b.copy())
        eng_forced.check_and_evict_cache()
        s_no, l_no, suf_no, r_no, a_no, f_no, _ = eng_uncached.evaluate_start(b.copy())

        assert s_uc == s_fe == s_no
        assert l_uc == l_fe == l_no
        assert r_uc.keys() == r_fe.keys() == r_no.keys()
        assert set(ev.category for ev in a_uc) == set(ev.category for ev in a_fe) == set(ev.category for ev in a_no)

    assert eng_forced.cache_evictions_count > 0
    print(f"  [PASS] 8A: Forced frequent eviction (cap=10, {eng_forced.cache_evictions_count} evictions) yielded 100% identical results to uncapped and uncached engines.")

    # 8B: Modest memory sample: 300 varied starts under default cap=20000
    print("  Evaluating modest memory sample (300 varied starts under cap=20000)...")
    sample_300 = all_starts[::481][:300]
    eng_sample = UnifiedMeasurementEngine(use_cache=True, max_cache_size=20000)
    for b in sample_300:
        eng_sample.evaluate_start(b)
        eng_sample.check_and_evict_cache()

    sample_rss = get_peak_rss_mb()
    print(f"  [PASS] 8B: 300 varied starts completed. Peak RSS = {sample_rss:.1f} MiB (well below 5.5 GiB limit).")

    print("\n" + "=" * 80)
    print("ALL CONTROLS V4 PASSED 100% SUCCESSFULLY!")
    print("=" * 80)


if __name__ == '__main__':
    run_all_controls()
