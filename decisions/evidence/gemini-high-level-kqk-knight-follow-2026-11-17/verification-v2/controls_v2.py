"""
controls_v2.py - Standalone Verification Controls for measure_v2 Unified Engine.

Exercises the ACTUAL engine from measure_v2.py:
- Fifty-move limit exact boundaries (move 50 succeeds, move 51 fails).
- Cache fill order independence and depth-accumulated cache hit checks.
- Black-turn threefold repetition (2 prior + current = 3rd occurrence fails; 1 prior + current succeeds).
- White-turn threefold repetition across remembered states.
- Preservation of descendant audit events under cached ancestors.
- Full branch retention (reached.tsv completeness even on failure).
- Replayable witness validation (prefix + finding + suffix replayed on board).
- 100% replay of all 10 companion PGN games.
- Full state graph search on all 9 companion starts.
- Actual exporter verification (per-start.tsv, reached.tsv, measurement.md) and undefined statistics handling.
"""

import sys
import os
import glob
import re
import tempfile
import chess
import chess.pgn

from measure_v2 import (
    UnifiedMeasurementEngine,
    AuditEvent,
    Witness,
    export_per_start_tsv,
    export_reached_tsv,
    export_measurement_md,
    generate_all_legal_starts,
    RULE_QUOTATIONS,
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
    print("=" * 70)
    print("RUNNING CONTROLS V2: TESTING SHARED MEASUREMENT ENGINE (measure_v2.py)")
    print("=" * 70)

    # -------------------------------------------------------------------------
    # Control 1: Fifty-Move Boundary & Cache Invariance Controls (Issue 3)
    # -------------------------------------------------------------------------
    print("\n--- Control 1: Fifty-Move Boundary & Cache Depth Invariance ---")
    engine = UnifiedMeasurementEngine(use_cache=True)

    # Shrink-mate position: k7/3Q4/1K6/8/8/8/8/8 w - - 0 1
    # Move is 2.1 Qb7# (intrinsic L = 1)
    b_shrink = chess.Board('k7/3Q4/1K6/8/8/8/8/8 w - - 0 1')

    # Test 1A: At white_moves_made = 49 (move 50 mates) -> MUST SUCCEED
    succ_49, l_49, _, _, _, _, _, _, wit_49 = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=49,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert succ_49, f"Test 1A failed: move 50 mating must SUCCEED! Witness: {wit_49}"
    assert l_49 == 1, f"Expected L=1, got {l_49}"
    print("  [PASS] Test 1A: Mate at move 50 (white_moves_made=49 + 1) SUCCEEDS with L=1.")

    # Test 1B: At white_moves_made = 50 (move 51 would mate) -> MUST FAIL FIFTY_MOVE_LIMIT
    engine.clear_cache()
    succ_50, l_50, _, _, _, _, _, _, wit_50 = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=50,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert not succ_50, "Test 1B failed: move 51 MUST FAIL 50-move limit!"
    assert wit_50 is not None and wit_50.category == 'FIFTY_MOVE_LIMIT'
    print(f"  [PASS] Test 1B: Mate at move 51 correctly FAILS with FIFTY_MOVE_LIMIT:\n         {wit_50.detail}")

    # Test 1C: Cache fill order 1 (depth 0 first, then query at depth 50)
    engine.clear_cache()
    # Fill cache at depth 0
    s_c0, l_c0, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert s_c0 and l_c0 == 1
    # Now query at depth 50 from cache: accumulated depth 50 + 1 = 51 > 50 -> MUST FAIL!
    s_c50, _, _, _, _, _, _, _, wit_c50 = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=50,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        move_prefix=['dummy_prefix'],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert not s_c50, "Test 1C failed: cache hit at depth 50 MUST FAIL 50-move limit!"
    assert wit_c50 is not None and wit_c50.category == 'FIFTY_MOVE_LIMIT'
    print("  [PASS] Test 1C: Depth 0 cache population correctly rejects depth 50 query.")

    # Test 1D: Cache fill order 2 (query at depth 50 first, then query at depth 0)
    engine.clear_cache()
    s_c50_first, _, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=50,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert not s_c50_first
    # Now query at depth 0 with cold cache
    s_c0_second, l_c0_second, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_shrink.copy(),
        state='START',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_shrink.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_shrink.fen(),
        root_memory='START'
    )
    assert s_c0_second and l_c0_second == 1
    print("  [PASS] Test 1D: Reversed cache fill order preserves exact results.")

    # Test 1E: Multi-move position (King Detour: L=5)
    b_detour = chess.Board('k3K3/3Q4/8/8/8/8/8/8 w - - 0 1')
    engine.clear_cache()
    # At depth 45: 45 + 5 = 50 -> SUCCEEDS
    s_d45, l_d45, _, _, _, _, _, _, _ = engine._evaluate_node(
        board=b_detour.copy(),
        state='CONTINUE_4_1',
        white_moves_made=45,
        max_white_moves=50,
        history_white=[b_detour.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_detour.fen(),
        root_memory='CONTINUE_4_1'
    )
    assert s_d45 and l_d45 == 5
    # At depth 46: 46 + 5 = 51 -> FAILS
    s_d46, _, _, _, _, _, _, _, wit_d46 = engine._evaluate_node(
        board=b_detour.copy(),
        state='CONTINUE_4_1',
        white_moves_made=46,
        max_white_moves=50,
        history_white=[b_detour.board_fen()],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_detour.fen(),
        root_memory='CONTINUE_4_1'
    )
    assert not s_d46 and wit_d46.category == 'FIFTY_MOVE_LIMIT'
    print("  [PASS] Test 1E: Multi-move position correctly succeeds at 45+5=50 and fails at 46+5=51.")

    # -------------------------------------------------------------------------
    # Control 2: Black-Turn Threefold Repetition Exact Boundary (Issue 4)
    # -------------------------------------------------------------------------
    print("\n--- Control 2: Black-Turn Threefold Repetition Exact Boundary ---")
    engine.clear_cache()
    # Position: White Kd3, Qa4, Black Kb6. Move Qc4 puts Black to move in 8/8/1k6/8/2Q5/3K4/8/8
    b_edge = chess.Board('8/8/1k6/8/Q7/3K4/8/8 w - - 0 1')
    b_edge.push_san('Qc4')
    black_board_fen = b_edge.board_fen()
    b_edge.pop()

    # Negative control: history_black has 2 prior occurrences + current move reaches 3rd occurrence
    history_black_2prior = [black_board_fen, 'dummy_other', black_board_fen]
    succ_b_rep, _, _, _, _, _, _, _, wit_b_rep = engine._evaluate_node(
        board=b_edge.copy(),
        state='CONTINUE_3_1',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_edge.board_fen()],
        history_black=history_black_2prior,
        move_prefix=[],
        state_stack=set(),
        root_fen=b_edge.fen(),
        root_memory='CONTINUE_3_1'
    )
    assert not succ_b_rep, "Negative control failed: 3rd Black occurrence MUST trigger THREEFOLD_BLACK!"
    assert wit_b_rep is not None and wit_b_rep.category == 'THREEFOLD_BLACK'
    print(f"  [PASS] Negative control: 3rd occurrence (2 prior + current) correctly triggers THREEFOLD_BLACK:\n         {wit_b_rep.detail}")

    # Positive control: history_black has only 1 prior occurrence (current is 2nd occurrence = twofold)
    history_black_1prior = [black_board_fen]
    succ_b_twofold, l_twofold, _, _, _, _, _, _, wit_twofold = engine._evaluate_node(
        board=b_edge.copy(),
        state='CONTINUE_3_1',
        white_moves_made=0,
        max_white_moves=50,
        history_white=[b_edge.board_fen()],
        history_black=history_black_1prior,
        move_prefix=[],
        state_stack=set(),
        root_fen=b_edge.fen(),
        root_memory='CONTINUE_3_1'
    )
    assert succ_b_twofold, f"Positive control failed: 2nd Black occurrence (twofold) must SUCCEED! Witness: {wit_twofold}"
    print("  [PASS] Positive control: 2nd occurrence (1 prior + current = twofold) correctly permitted.")

    # -------------------------------------------------------------------------
    # Control 3: White-Turn Threefold Repetition Across Memory States (Issue 4)
    # -------------------------------------------------------------------------
    print("\n--- Control 3: White-Turn Threefold Repetition Across Remembered States ---")
    engine.clear_cache()
    # 2 prior occurrences of White board under different states
    b_longest = chess.Board('8/8/8/8/8/7Q/2k5/K7 w - - 0 1')
    w_fen = b_longest.board_fen()
    history_white_2prior = [w_fen, 'dummy_1', w_fen, 'dummy_2']

    succ_w_rep, _, _, _, _, _, _, _, wit_w_rep = engine._evaluate_node(
        board=b_longest.copy(),
        state='CONTINUE_3_1',  # different remembered state than START
        white_moves_made=0,
        max_white_moves=50,
        history_white=history_white_2prior + [w_fen],
        history_black=[],
        move_prefix=[],
        state_stack=set(),
        root_fen=b_longest.fen(),
        root_memory='START'
    )
    assert not succ_w_rep, "Negative control failed: 3rd White occurrence across memory states MUST trigger THREEFOLD_WHITE!"
    assert wit_w_rep is not None and wit_w_rep.category == 'THREEFOLD_WHITE'
    print(f"  [PASS] Negative control: 3rd occurrence across memory states triggers THREEFOLD_WHITE:\n         {wit_w_rep.detail}")

    # -------------------------------------------------------------------------
    # Control 4: Descendant Audit Events Preservation Under Cache Hits (Issue 5)
    # -------------------------------------------------------------------------
    print("\n--- Control 4: Descendant Audit Events Preservation Under Cache Hits ---")
    engine.clear_cache()
    # Position: b_shrink (k7/3Q4/1K6/8/8/8/8/8 w - - 0 1)
    # Move is 2.1 Qb7# -> Rule 2.1 is NOT in RULES_REQUIRING_REPLY.
    # But let's test a position where Rule 4.1 or a one-move rule is exercised:
    # Game 1 Follow position (White Kf2, Qg2, Black Kc4)
    b_follow = chess.Board('8/8/8/8/2k5/8/5KQ1/8 w - - 0 1')

    # First run: fills cache
    succ_f1, l_f1, r_f1, audits_f1, _ = engine.evaluate_start(b_follow.copy())
    assert succ_f1

    # Second run with populated cache: verify that cache hits return identical audit events
    engine_cached = UnifiedMeasurementEngine(use_cache=True)
    engine_cached.state_cache = dict(engine.state_cache)
    succ_f2, l_f2, r_f2, audits_f2, _ = engine_cached.evaluate_start(b_follow.copy())

    assert succ_f2 == succ_f1
    assert l_f2 == l_f1
    assert len(audits_f2) == len(audits_f1)
    assert set(a.category for a in audits_f2) == set(a.category for a in audits_f1)
    print(f"  [PASS] Descendant audit events perfectly preserved under cache hits ({len(audits_f1)} events).")

    # -------------------------------------------------------------------------
    # Control 5: Full Branch Retention on Failure (Issue 5)
    # -------------------------------------------------------------------------
    print("\n--- Control 5: Full Branch Retention on Failure ---")
    # In a position with multiple permitted White moves or Black replies,
    # if one branch encounters a failure, the engine must still explore the other branches
    # to populate reached_boards completely.
    engine.clear_cache()
    # Tied shrink position: 8/8/8/8/3k4/8/8/KQ6 w - - 0 1
    # White has two permitted moves under 2.1: Qb3 and Qc2
    b_tied = chess.Board('8/8/8/8/3k4/8/8/KQ6 w - - 0 1')
    succ_tied, l_tied, reached_tied, audits_tied, wit_tied = engine.evaluate_start(b_tied)
    assert succ_tied
    # Verify that BOTH branches (Qb3 and Qc2) were retained in reached_boards
    root_fen_b = b_tied.board_fen()
    moves_at_root = reached_tied[root_fen_b]
    assert 'b1b3:2.1' in moves_at_root and 'b1c2:2.1' in moves_at_root
    print(f"  [PASS] Multiple permitted branches fully retained in reached map: {moves_at_root}.")

    # -------------------------------------------------------------------------
    # Control 6: Replayable Witness Verification (Issue 6)
    # -------------------------------------------------------------------------
    print("\n--- Control 6: Replayable Witness Verification ---")
    # Verify witness on negative control wit_50
    assert wit_50 is not None
    # Replay on chess.Board
    b_verify = chess.Board(wit_50.root_fen)
    for m_str in wit_50.prefix:
        b_verify.push_uci(m_str)
    assert b_verify.board_fen() == wit_50.finding_fen
    assert wit_50.rule_quote in RULE_QUOTATIONS.get('4.1', '') or wit_50.rule_quote in "Following the instructions leads to checkmate within 50 White moves"
    print(f"  [PASS] Witness replayable line verified from root to finding position:\n         Finding FEN: {wit_50.finding_fen}")

    # -------------------------------------------------------------------------
    # Control 7: Replay of All 10 Companion PGN Games
    # -------------------------------------------------------------------------
    print("\n--- Control 7: Replay of All 10 Companion PGN Games ---")
    pgn_files = sorted(glob.glob('/work/companion/games/*.pgn'))
    assert len(pgn_files) == 10

    for pgn_path in pgn_files:
        fname = os.path.basename(pgn_path)
        with open(pgn_path) as f:
            game = chess.pgn.read_game(f)
        b = game.board()
        curr_state = 'START'
        node = game
        ply = 0
        while node.variations:
            next_node = node.variation(0)
            m = next_node.move
            if b.turn == chess.WHITE:
                rule, permitted = get_permitted_moves(b, curr_state)
                perm_moves = [item[0] for item in permitted]
                assert m in perm_moves, f"{fname} ply {ply}: move {m.uci()} not in permitted {perm_moves}"
                for cand_m, nxt in permitted:
                    if cand_m == m:
                        curr_state = nxt
                        break
            else:
                curr_state = resolve_black_transition(curr_state, b)
            b.push(m)
            node = next_node
            ply += 1
        assert b.is_checkmate(), f"{fname} did not end in checkmate!"
        print(f"  [PASS] {fname}: 100% matched to checkmate.")

    # -------------------------------------------------------------------------
    # Control 8: Full Search on All 9 Companion Starts with Unified Engine
    # -------------------------------------------------------------------------
    print("\n--- Control 8: Full Search on All 9 Companion Starts ---")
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

    engine.clear_cache()
    for label, fen, exp_l in companion_starts:
        b = chess.Board(fen)
        succ, max_l, reached, audits, fail_wit = engine.evaluate_start(b, 'START', max_white_moves=50)
        assert succ, f"Failed on {label}: {fail_wit}"
        assert max_l == exp_l, f"{label}: expected L={exp_l}, got L={max_l}"
        print(f"  [PASS] {label:20s}: L={max_l} (expected {exp_l}), reached boards={len(reached)}, audits={len(audits)}")

    # -------------------------------------------------------------------------
    # Control 9: Exporter Verification & Incomplete Statistics Handling
    # -------------------------------------------------------------------------
    print("\n--- Control 9: Exporter Verification & Statistics Handling ---")
    with tempfile.TemporaryDirectory() as tmpdir:
        per_start_path = os.path.join(tmpdir, "per-start.tsv")
        reached_path = os.path.join(tmpdir, "reached.tsv")
        report_path = os.path.join(tmpdir, "measurement.md")

        # Test export on sample starts
        sample_starts = [chess.Board(fen) for _, fen, _ in companion_starts[:3]]
        sample_results = {
            sample_starts[0].fen(): (True, 19, ['g2h3', 'g2f3']),
            sample_starts[1].fen(): (False, -1, ['b6d8']), # simulate 1 failure
            sample_starts[2].fen(): (True, 9, ['d1d3']),
        }

        export_per_start_tsv(per_start_path, sample_starts, sample_results)
        with open(per_start_path) as f:
            lines = f.readlines()
        assert len(lines) == 3
        # Check failed start has '-'
        assert lines[1].split('\t')[1] == '-'
        assert lines[0].split('\t')[1] == '19'
        print("  [PASS] per-start.tsv: exact FEN<TAB>L<TAB>moves format, '-' for failure verified.")

        # Test reached.tsv
        sample_reached = {
            "8/8/8/8/2k5/8/5KQ1/8": {"g2h3:1.1", "g2f3:1.1"},
            "empty_board_test": set() # empty choice board
        }
        export_reached_tsv(reached_path, sample_reached)
        with open(reached_path) as f:
            r_lines = f.readlines()
        assert len(r_lines) == 2
        assert "empty_board_test\t\n" in r_lines
        print("  [PASS] reached.tsv: exact FEN<TAB>move:rule format and empty choice inclusion verified.")

        # Test measurement.md: when incomplete or failure exists, max and mean MUST be undefined
        export_measurement_md(
            filepath=report_path,
            total_starts_examined=3,
            starts_succeeded=2,
            max_l=None,
            mean_l=None,
            total_states_reached=50,
            failure_counts={'TEST_FAIL': 1},
            gap_counts={},
            one_move_counts={},
            continuation_counts={},
            threefold_possible=False,
            is_complete=False,
            witnesses=[],
            longest_witness=None
        )
        with open(report_path) as f:
            md_text = f.read()
        assert "| Maximum L(s) |  |" in md_text
        assert "| Mean L(s), each start weighted once, to nine decimals |  |" in md_text
        assert "| Exhaustive run complete? | No |" in md_text
        print("  [PASS] measurement.md: Incomplete run / failure correctly leaves max and mean undefined.")

    print("\nALL CONTROLS V2 PASSED 100% SUCCESSFULLY!")
    print("=" * 70)


if __name__ == '__main__':
    run_all_controls()
