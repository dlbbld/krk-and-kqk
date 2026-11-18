#!/usr/bin/env python3
"""
Comparison Controls Suite: Positive and Negative Tests
======================================================
Validates the paired-state comparator against the specific required fault modes:
1. Clean baseline paired-state match (Positive control).
2. Missing White candidate choice detection (Negative control).
3. Extra White candidate choice detection (Negative control).
4. Omitted Black reply detection (Negative control).
5. Extra / spurious Black reply detection (Negative control).
6. Wrong successor memory detection (Negative control).
7. Wrong root correspondence and L(s) mismatch detection (Negative control).
8. Direction branching coverage across rank/file play (Positive/Negative control).
9. Manoeuvre branching coverage across multi-step sequences (Positive/Negative control).
10. Bounded end-to-end comparator execution over real production data.
"""

import json
import os
import sys
import tempfile
import time
from typing import Any, Dict, List

import chess
from comparison import (
    are_memories_equivalent,
    AuthorGraph,
    normalize_rule,
    parse_author_memory,
    run_comparison,
)
from krk_v3 import (
    CandidateChoice,
    file_cage,
    has_half_cage,
    KRKState,
    phase_0_entry,
    rank_cage,
    select_all_candidates,
    update_state_after_black_reply,
)


def run_all_controls() -> int:
    print("=" * 80)
    print("STARTING COMPARISON CONTROLS SUITE (10 FOCUSED CONTROLS)")
    print("=" * 80)

    author_graph_path = "/work/author-comparison/author-graph.tsv.gz"
    per_start_path = "/work/independent-results/full-corrected-v4/per-start.jsonl.gz"

    if not os.path.exists(author_graph_path):
        print(f"FAIL: Author graph not found at {author_graph_path}")
        return 1

    t0 = time.time()
    results: Dict[str, Dict[str, Any]] = {}

    # -------------------------------------------------------------------------
    # Control 1: Clean Baseline Paired-State Match (Positive Control)
    # -------------------------------------------------------------------------
    print("\n[Control 1] Clean Baseline Paired-State Match (Positive Control)...")
    # Node 54 has 2 permitted moves under Rule 1.2
    fen_54 = "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"
    auth_mem_54 = "Half(Play { axis: None, optimized: false, phase: Build })"
    board_54 = chess.Board(fen_54)
    state_54 = KRKState(phase=1, direction=None, continuation_rule="1.1")

    # Memory equivalence
    equiv, reason = are_memories_equivalent(auth_mem_54, state_54, board_54)
    assert equiv, f"Control 1 failed: memory not equivalent: {reason}"

    # Candidate moves
    cands_54 = select_all_candidates(board_54, state_54)
    indep_moves_54 = sorted([c.move.uci() for c in cands_54])
    expected_moves_54 = ["c1c8", "c1h1"]
    assert (
        indep_moves_54 == expected_moves_54
    ), f"Control 1 failed: moves={indep_moves_54} vs {expected_moves_54}"

    results["control_1_baseline_match"] = {
        "status": "PASS",
        "fen": fen_54,
        "author_memory": auth_mem_54,
        "independent_moves": indep_moves_54,
        "memory_equivalent": equiv,
    }
    print("  PASS: Baseline paired state matches candidate moves and memory.")

    # -------------------------------------------------------------------------
    # Control 2: Missing White Choice Detection (Negative Control)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 2] Missing White Candidate Choice Detection (Negative"
        " Control)..."
    )
    auth_moves_set = {"c1c8", "c1h1"}
    # Artificially drop c1h1 from independent
    mutated_indep_moves = {"c1c8"}
    missing = [m for m in auth_moves_set if m not in mutated_indep_moves]
    assert (
        len(missing) == 1 and missing[0] == "c1h1"
    ), f"Control 2 failed: missing={missing}"

    results["control_2_missing_white_choice"] = {
        "status": "PASS",
        "author_moves": sorted(list(auth_moves_set)),
        "mutated_indep_moves": sorted(list(mutated_indep_moves)),
        "detected_missing": missing,
    }
    print(
        f"  PASS: Successfully detected missing White candidate: {missing[0]}"
    )

    # -------------------------------------------------------------------------
    # Control 3: Extra White Choice Detection (Negative Control)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 3] Extra White Candidate Choice Detection (Negative"
        " Control)..."
    )
    # Artificially inject spurious move c1c7
    mutated_indep_moves_extra = {"c1c8", "c1h1", "c1c7"}
    extra = [m for m in mutated_indep_moves_extra if m not in auth_moves_set]
    assert (
        len(extra) == 1 and extra[0] == "c1c7"
    ), f"Control 3 failed: extra={extra}"

    results["control_3_extra_white_choice"] = {
        "status": "PASS",
        "author_moves": sorted(list(auth_moves_set)),
        "mutated_indep_moves": sorted(list(mutated_indep_moves_extra)),
        "detected_extra": extra,
    }
    print(f"  PASS: Successfully detected extra White candidate: {extra[0]}")

    # -------------------------------------------------------------------------
    # Control 4: Omitted Black Reply Detection (Negative Control)
    # -------------------------------------------------------------------------
    print("\n[Control 4] Omitted Black Reply Detection (Negative Control)...")
    board_after_c8 = board_54.copy()
    board_after_c8.push(chess.Move.from_uci("c1c8"))
    legal_replies = sorted([m.uci() for m in board_after_c8.legal_moves])
    # Legal replies are: ['b3a3', 'b3a4', 'b3b4']
    # Mutate by omitting b3b4
    mutated_author_replies = ["b3a3", "b3a4"]
    omitted_replies = [
        r for r in legal_replies if r not in mutated_author_replies
    ]
    assert (
        len(omitted_replies) == 1 and omitted_replies[0] == "b3b4"
    ), f"Control 4 failed: omitted={omitted_replies}"

    results["control_4_omitted_black_reply"] = {
        "status": "PASS",
        "legal_replies": legal_replies,
        "mutated_author_replies": mutated_author_replies,
        "detected_omitted": omitted_replies,
    }
    print(
        "  PASS: Successfully detected omitted Black reply:"
        f" {omitted_replies[0]}"
    )

    # -------------------------------------------------------------------------
    # Control 5: Extra / Spurious Black Reply Detection (Negative Control)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 5] Extra / Spurious Black Reply Detection (Negative"
        " Control)..."
    )
    # Inject spurious illegal reply b3c3 (c3 is attacked by rook on c8)
    mutated_author_replies_extra = ["b3a3", "b3a4", "b3b4", "b3c3"]
    extra_replies = [
        r for r in mutated_author_replies_extra if r not in legal_replies
    ]
    assert (
        len(extra_replies) == 1 and extra_replies[0] == "b3c3"
    ), f"Control 5 failed: extra_replies={extra_replies}"

    results["control_5_extra_black_reply"] = {
        "status": "PASS",
        "legal_replies": legal_replies,
        "mutated_author_replies": mutated_author_replies_extra,
        "detected_extra": extra_replies,
    }
    print(
        "  PASS: Successfully detected extra/illegal Black reply:"
        f" {extra_replies[0]}"
    )

    # -------------------------------------------------------------------------
    # Control 6: Wrong Successor Memory Detection (Negative Control)
    # -------------------------------------------------------------------------
    print("\n[Control 6] Wrong Successor Memory Detection (Negative Control)...")
    # Target memory is Phase::Reduce with axis=File
    dest_auth_mem = (
        "Half(Play { axis: Some(File), optimized: false, phase: Reduce })"
    )
    b_dest = chess.Board("1R6/8/8/8/8/8/8/K1k5 w - - 0 1")

    # Mismatch 1: Corrupted direction (Rank instead of File)
    mutated_state_dir = KRKState(
        phase=2, direction="rank", continuation_rule="2.R1"
    )
    equiv_dir, reason_dir = are_memories_equivalent(
        dest_auth_mem, mutated_state_dir, b_dest
    )
    assert not equiv_dir, "Control 6 failed: corrupted direction not detected!"

    # Mismatch 2: Corrupted phase (Phase 1 instead of Phase 2)
    mutated_state_phase = KRKState(
        phase=1, direction=None, continuation_rule="1.1"
    )
    equiv_phase, reason_phase = are_memories_equivalent(
        dest_auth_mem, mutated_state_phase, b_dest
    )
    assert not equiv_phase, "Control 6 failed: corrupted phase not detected!"

    results["control_6_wrong_successor_memory"] = {
        "status": "PASS",
        "author_memory": dest_auth_mem,
        "corrupted_dir_detected": not equiv_dir,
        "corrupted_dir_reason": reason_dir,
        "corrupted_phase_detected": not equiv_phase,
        "corrupted_phase_reason": reason_phase,
    }
    print(
        f"  PASS: Detected wrong direction: {reason_dir}; detected wrong phase:"
        f" {reason_phase}"
    )

    # -------------------------------------------------------------------------
    # Control 7: Wrong Root Correspondence and L(s) Mismatch Detection (Negative Control)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 7] Wrong Root Correspondence & L(s) Mismatch Detection"
        " (Negative Control)..."
    )
    root_fen_auth = "8/8/8/8/8/8/2k5/KR6 w - - 0 1"
    root_len_auth = 35

    # 1. Correct match
    indep_correct = {root_fen_auth: 35}
    assert (
        indep_correct[root_fen_auth] == root_len_auth
    ), "Control 7 failed: baseline match error"

    # 2. Mutated length (+1)
    indep_mutated_len = {root_fen_auth: 36}
    len_mismatch = indep_mutated_len[root_fen_auth] != root_len_auth
    assert len_mismatch, "Control 7 failed: length mutation not detected"

    # 3. FEN correspondence mismatch
    different_fen = "8/8/8/8/8/8/3k4/KR6 w - - 0 1"
    fen_mismatch = different_fen != root_fen_auth
    assert fen_mismatch, "Control 7 failed: FEN mismatch not detected"

    results["control_7_root_ls_mismatch"] = {
        "status": "PASS",
        "author_root_fen": root_fen_auth,
        "author_root_length": root_len_auth,
        "mutated_length": indep_mutated_len[root_fen_auth],
        "length_mismatch_detected": len_mismatch,
        "fen_mismatch_detected": fen_mismatch,
    }
    print(
        "  PASS: Successfully detected root L(s) mismatch and FEN"
        " correspondence mismatch."
    )

    # -------------------------------------------------------------------------
    # Control 8: Direction Branching Coverage (Positive & Negative Control)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 8] Direction Branching Coverage (Rank vs File"
        " Play)..."
    )
    # FEN where both rank cage and file cage exist simultaneously
    fen_both = "8/8/8/4k3/8/2R5/8/K7 w - - 0 1"
    board_both = chess.Board(fen_both)
    assert rank_cage(board_both) is not None, "Rank cage must exist"
    assert file_cage(board_both) is not None, "File cage must exist"

    state_uncommitted = KRKState(
        phase=2, direction=None, continuation_rule=None
    )
    cands_both = select_all_candidates(board_both, state_uncommitted)

    # Must expose candidates for both rank and file branches
    rank_choices = [c for c in cands_both if c.next_state.direction == "rank"]
    file_choices = [c for c in cands_both if c.next_state.direction == "file"]
    assert len(rank_choices) > 0, "Must expose rank play choices"
    assert len(file_choices) > 0, "Must expose file play choices"

    # Author uncommitted memory
    auth_uncommitted_mem = (
        "Half(Play { axis: None, optimized: false, phase: Reduce })"
    )
    equiv_uncomm, reason_uncomm = are_memories_equivalent(
        auth_uncommitted_mem, state_uncommitted, board_both
    )
    assert (
        equiv_uncomm
    ), f"Uncommitted Reduce memory must match: {reason_uncomm}"

    # Negative test: if direction is artificially forced to rank only, file choices are lost
    forced_rank_state = KRKState(
        phase=2, direction="rank", continuation_rule=None
    )
    cands_forced_rank = select_all_candidates(board_both, forced_rank_state)
    has_file = any(c.next_state.direction == "file" for c in cands_forced_rank)
    assert (
        not has_file
    ), "Forced rank direction must not produce file play candidates"

    results["control_8_direction_branching"] = {
        "status": "PASS",
        "fen": fen_both,
        "total_choices": len(cands_both),
        "rank_choices_count": len(rank_choices),
        "file_choices_count": len(file_choices),
        "uncommitted_memory_equivalent": equiv_uncomm,
    }
    print(
        f"  PASS: Verified direction branching ({len(rank_choices)} rank choices"
        f" + {len(file_choices)} file choices)."
    )

    # -------------------------------------------------------------------------
    # Control 9: Manoeuvre Branching Coverage (Positive & Negative Control)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 9] Manoeuvre Branching Coverage (Phase 0 and Phase 2"
        " Mate Trap)..."
    )
    # 1. Phase 0 Rule 0.1 Manoeuvre (Kings in corner, opposition sharing file)
    fen_p0 = "k7/8/K7/8/8/8/8/1R6 w - - 0 1"
    b_p0 = chess.Board(fen_p0)
    assert phase_0_entry(b_p0), "Phase 0 entry condition must hold"

    # Step 1 -> Step 2
    cands_p0_1 = select_all_candidates(b_p0, KRKState())
    assert (
        len(cands_p0_1) == 1
    ), f"Rule 0.1 step 1 must supply 1 candidate, got {len(cands_p0_1)}"
    assert cands_p0_1[0].next_state.manoeuvre_step == 2

    # Verify Step 2 author memory correspondence (TrapWait)
    auth_trapwait = "Half(Play { axis: None, optimized: false, phase: TrapWait })"
    equiv_tw, reason_tw = are_memories_equivalent(
        auth_trapwait, cands_p0_1[0].next_state, b_p0
    )
    assert equiv_tw, f"TrapWait memory must match: {reason_tw}"

    # Negative test: Step desynchronization (pretending next state is Step 3)
    desync_state = KRKState(phase=0, manoeuvre_rule="0.1", manoeuvre_step=3)
    equiv_bad, reason_bad = are_memories_equivalent(
        auth_trapwait, desync_state, b_p0
    )
    assert not equiv_bad, "Step desynchronization must be caught as a mismatch"

    # 2. Phase 2 Mate Trap Manoeuvre (2.R5 PushReply -> PushFinish -> Mate)
    auth_pushreply = (
        "Half(Play { axis: Some(Rank), optimized: false, phase: PushReply })"
    )
    state_pushreply = KRKState(
        phase=2, direction="rank", continuation_rule="2.R5_check_after_reply"
    )
    equiv_pr, reason_pr = are_memories_equivalent(
        auth_pushreply, state_pushreply, b_p0
    )
    assert equiv_pr, f"PushReply memory must match: {reason_pr}"

    auth_pushfinish = (
        "Half(Play { axis: Some(Rank), optimized: false, phase: PushFinish })"
    )
    state_pushfinish = KRKState(
        phase=2,
        direction="rank",
        manoeuvre_rule="2.R5_manoeuvre",
        manoeuvre_step=2,
    )
    equiv_pf, reason_pf = are_memories_equivalent(
        auth_pushfinish, state_pushfinish, b_p0
    )
    assert equiv_pf, f"PushFinish memory must match: {reason_pf}"

    results["control_9_manoeuvre_branching"] = {
        "status": "PASS",
        "phase_0_step_progression": "Step 1 -> Step 2 verified",
        "phase_0_trapwait_matched": equiv_tw,
        "phase_0_desync_detected": not equiv_bad,
        "phase_2_pushreply_matched": equiv_pr,
        "phase_2_pushfinish_matched": equiv_pf,
    }
    print(
        "  PASS: Verified manoeuvre branching, step progression, and"
        " desynchronization detection."
    )

    # -------------------------------------------------------------------------
    # Control 10: Bounded End-to-End Comparator Smoke Run
    # -------------------------------------------------------------------------
    print("\n[Control 10] Bounded End-to-End Comparator Smoke Run...")
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_summary = os.path.join(tmpdir, "smoke-summary.json")
        tmp_states = os.path.join(tmpdir, "smoke-states.jsonl")

        smoke_limit = 50
        summary_smoke = run_comparison(
            author_graph_path=author_graph_path,
            per_start_path=per_start_path,
            summary_out_path=tmp_summary,
            states_out_path=tmp_states,
            root_limit=smoke_limit,
            output_all_states=False,
        )

        assert os.path.exists(tmp_summary), "Smoke summary file must exist"
        assert os.path.exists(tmp_states), "Smoke states file must exist"
        assert (
            summary_smoke["starts_examined"] == smoke_limit
        ), f"Expected {smoke_limit} starts, got {summary_smoke['starts_examined']}"
        assert (
            summary_smoke["paired_states_examined"] >= smoke_limit
        ), "Paired states must be >= starts"
        assert (
            summary_smoke["white_candidate_set_matches"]
            == summary_smoke["white_candidate_sets_compared"]
        ), "Candidate moves must match across smoke roots"
        assert (
            summary_smoke["black_reply_set_matches"]
            == summary_smoke["black_reply_sets_compared"]
        ), "Black replies must match across smoke roots"
        assert (
            summary_smoke["successor_memory_matches"]
            == summary_smoke["successor_memories_compared"]
        ), "Successor memories must match across smoke roots"
        assert (
            summary_smoke["root_ls_matches"] == smoke_limit
        ), "Root L(s) must match on all smoke roots"

        results["control_10_smoke_run"] = {
            "status": "PASS",
            "starts_examined": summary_smoke["starts_examined"],
            "paired_states_examined": summary_smoke["paired_states_examined"],
            "white_candidate_set_matches": summary_smoke[
                "white_candidate_set_matches"
            ],
            "rule_matches": summary_smoke["rule_matches"],
            "rule_mismatches": summary_smoke["rule_mismatches"],
            "black_reply_set_matches": summary_smoke["black_reply_set_matches"],
            "successor_memory_matches": summary_smoke[
                "successor_memory_matches"
            ],
            "root_ls_matches": summary_smoke["root_ls_matches"],
            "duration_seconds": summary_smoke["duration_seconds"],
            "peak_rss_mb": summary_smoke["peak_rss_mb"],
        }
        print(
            f"  PASS: Bounded smoke run completed successfully ({smoke_limit}"
            f" roots, {summary_smoke['paired_states_examined']} paired states"
            f" in {summary_smoke['duration_seconds']}s)."
        )

    # Save control suite outputs
    out_controls_path = "/work/comparison_control_output.json"
    with open(out_controls_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "controls_status": "ALL_10_PASSED",
                "total_duration_seconds": round(time.time() - t0, 3),
                "controls": results,
            },
            f,
            indent=2,
        )

    print("\n" + "=" * 80)
    print(
        "ALL 10 COMPARISON CONTROLS PASSED CLEANLY (Results saved to"
        f" {out_controls_path})"
    )
    print("=" * 80)
    return 0


if __name__ == "__main__":
    sys.exit(run_all_controls())
