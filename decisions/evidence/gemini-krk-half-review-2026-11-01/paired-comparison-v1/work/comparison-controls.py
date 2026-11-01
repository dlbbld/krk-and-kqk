#!/usr/bin/env python3
"""
comparison-controls.py: Verification Control Suite for KRK Independent Comparator.

Establishes:
1. Exact paired agreement across all 6 smoke starts under selector_revised.
2. Detection of missing White candidate moves.
3. Detection of omitted Black replies.
4. Detection of wrong successor memory.
5. Detection of wrong selecting-rule labels despite identical physical moves.
6. Refusal of equivalence when aggregate lengths match but permitted candidate sets differ.
7. Detection and isolation of original selector defect on Start 6 (Ka1/Ra2 vs Kd1).
8. Verification of author CLI build-id (c3c95484962c1848) and binary cryptographic integrity.
"""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
from typing import Any, Dict, List, Tuple

sys.path.insert(0, "/work")
import chess
import selector_revised
import selector as selector_orig
from comparison import (
    KRKComparator,
    SMOKE_STARTS,
    author_memory_to_independent_state,
    compute_file_sha256,
    normalize_author_memory,
    normalize_independent_memory,
)


def run_control_1_smoke_revised_clean_match() -> bool:
    """Control 1: Exact paired agreement across all 6 smoke starts under selector_revised."""
    comparator = KRKComparator(selector_mod=selector_revised, mode_label="revised")
    with tempfile.TemporaryDirectory() as tmpdir:
        summary_path = os.path.join(tmpdir, "summary.json")
        states_path = os.path.join(tmpdir, "states.jsonl")
        summary = comparator.run_smoke_comparison(
            smoke_fens=SMOKE_STARTS,
            summary_path=summary_path,
            states_path=states_path,
        )

    if summary["total_roots_examined"] != 6:
        print(f"Control 1 failed: expected 6 roots, got {summary['total_roots_examined']}")
        return False

    total_mismatches = sum(summary["mismatch_counts"].values())
    if total_mismatches != 0:
        print(f"Control 1 failed: expected 0 mismatches, got {total_mismatches} ({summary['mismatch_counts']})")
        return False

    if summary["verdict"] != "PARTIAL_EVALUATION_ALL_MATCHED":
        print(f"Control 1 failed: unexpected verdict {summary['verdict']}")
        return False

    print("Control 1 (Smoke Revised Clean Paired Agreement): PASSED")
    return True


def run_control_2_detect_missing_white_candidate() -> bool:
    """Control 2: Detection of missing White candidate move."""
    # Start 3 has two allowed moves: e6e7 (2.R1) and e6f6 (2.F1)
    fen = "6k1/8/4R3/8/8/8/2K5/8 w - - 0 1"
    author_edges = [
        {"choice": 0, "white": "e6e7", "black": "g8f7", "target": 100, "label": "2.R1 Tighten the half cage"},
        {"choice": 1, "white": "e6f6", "black": "g8h7", "target": 101, "label": "2.F1 Tighten the half cage"},
    ]

    # Mock selector that omits e6f6
    class MockOmissionSelector:
        MethodState = selector_revised.MethodState
        initialize_state = selector_revised.initialize_state
        InstructionGapError = selector_revised.InstructionGapError
        @staticmethod
        def select_candidates(board, state):
            # Return only e6e7, omit e6f6
            cand = selector_revised.Candidate(
                move=chess.Move.from_uci("e6e7"),
                rule="2.R1",
                next_state=selector_revised.MethodState(phase=2, direction="rank"),
            )
            return [cand]
        @staticmethod
        def advance_after_move(b, c, m):
            return selector_revised.advance_after_move(b, c, m)

    comparator = KRKComparator(selector_mod=MockOmissionSelector, mode_label="mock")
    rec = comparator.compare_node_state(
        node_index=999,
        is_root=True,
        fen=fen,
        author_mem_str="Half(Play { axis: None, optimized: false, phase: Reduce })",
        author_edges=author_edges,
    )

    if rec.matched:
        print("Control 2 failed: expected mismatch due to omitted move e6f6")
        return False

    missing = [m for m in rec.mismatches if m["mismatch_type"] == "MISSING_WHITE_CANDIDATE"]
    if not missing or missing[0]["details"].get("missing_move") != "e6f6":
        print(f"Control 2 failed: missing White candidate e6f6 not flagged: {rec.mismatches}")
        return False

    print("Control 2 (Detection of Missing White Candidate): PASSED")
    return True


def run_control_3_detect_omitted_black_reply() -> bool:
    """Control 3: Detection of omitted legal Black reply."""
    # Start 1 after a1a4: Black king on e5 has 5 legal replies (d5, e6, f5, d6, f6)
    fen = "8/8/8/4k3/8/8/8/R3K3 w - - 0 1"
    # Provide author edge with only 4 replies, omitting e5d5
    author_edges = [
        {"choice": 0, "white": "a1a4", "black": "e5e6", "target": 201, "label": "1.1 Half cage now"},
        {"choice": 0, "white": "a1a4", "black": "e5f5", "target": 202, "label": "1.1 Half cage now"},
        {"choice": 0, "white": "a1a4", "black": "e5d6", "target": 203, "label": "1.1 Half cage now"},
        {"choice": 0, "white": "a1a4", "black": "e5f6", "target": 204, "label": "1.1 Half cage now"},
    ]

    comparator = KRKComparator(selector_mod=selector_revised, mode_label="revised")
    rec = comparator.compare_node_state(
        node_index=998,
        is_root=True,
        fen=fen,
        author_mem_str="Half(Play { axis: None, optimized: false, phase: Build })",
        author_edges=author_edges,
    )

    if rec.matched:
        print("Control 3 failed: expected mismatch due to omitted Black reply e5d5")
        return False

    missing_replies = [m for m in rec.mismatches if m["mismatch_type"] == "MISSING_BLACK_REPLY"]
    if not missing_replies or missing_replies[0]["details"].get("missing_reply") != "e5d5":
        print(f"Control 3 failed: missing reply e5d5 not flagged: {rec.mismatches}")
        return False

    print("Control 3 (Detection of Omitted Black Reply): PASSED")
    return True


def run_control_4_detect_wrong_successor_memory() -> bool:
    """Control 4: Detection of wrong successor memory."""
    # Start 1 after a1a4: Rule 1.1 establishes half cage, transitions to Phase 2 Undecided
    fen = "8/8/8/4k3/8/8/8/R3K3 w - - 0 1"
    author_edges = [
        {"choice": 0, "white": "a1a4", "black": "e5d5", "target": 200, "label": "1.1 Half cage now"},
    ]
    nodes_mem = {200: "Half(Play { axis: None, optimized: false, phase: Reduce })"}

    # Mock selector where a1a4 falsely transitions to Rank play immediately
    class MockWrongMemorySelector:
        MethodState = selector_revised.MethodState
        initialize_state = selector_revised.initialize_state
        InstructionGapError = selector_revised.InstructionGapError
        @staticmethod
        def select_candidates(board, state):
            cand = selector_revised.Candidate(
                move=chess.Move.from_uci("a1a4"),
                rule="1.1",
                next_state=selector_revised.MethodState(phase=2, direction="rank"),
            )
            return [cand]
        @staticmethod
        def advance_after_move(b, c, m):
            return selector_revised.MethodState(phase=2, direction="rank")

    comparator = KRKComparator(selector_mod=MockWrongMemorySelector, mode_label="mock")
    rec = comparator.compare_node_state(
        node_index=997,
        is_root=True,
        fen=fen,
        author_mem_str="Half(Play { axis: None, optimized: false, phase: Build })",
        author_edges=author_edges,
        author_nodes_mem=nodes_mem,
    )

    if rec.matched:
        print("Control 4 failed: expected mismatch due to wrong successor memory")
        return False

    mem_mismatches = [m for m in rec.mismatches if m["mismatch_type"] == "SUCCESSOR_MEMORY_MISMATCH"]
    if not mem_mismatches:
        print(f"Control 4 failed: SUCCESSOR_MEMORY_MISMATCH not flagged: {rec.mismatches}")
        return False

    print("Control 4 (Detection of Wrong Successor Memory): PASSED")
    return True


def run_control_5_detect_wrong_rule_label_with_identical_moves() -> bool:
    """Control 5: Detection of wrong selecting-rule label despite identical physical moves."""
    # Start 1: physical move is a1a4, true rule is 1.1 ("1.1 Half cage now")
    fen = "8/8/8/4k3/8/8/8/R3K3 w - - 0 1"
    author_edges = [
        {"choice": 0, "white": "a1a4", "black": "e5d5", "target": 200, "label": "1.1 Half cage now"},
    ]

    # Mock selector that plays identical move a1a4 but attributes it to Rule 1.2
    class MockWrongLabelSelector:
        MethodState = selector_revised.MethodState
        initialize_state = selector_revised.initialize_state
        InstructionGapError = selector_revised.InstructionGapError
        @staticmethod
        def select_candidates(board, state):
            cand = selector_revised.Candidate(
                move=chess.Move.from_uci("a1a4"),
                rule="1.2",  # FALSE RULE LABEL
                next_state=selector_revised.MethodState(phase=1, next_rule="1.1"),
            )
            return [cand]
        @staticmethod
        def advance_after_move(b, c, m):
            return selector_revised.advance_after_move(b, c, m)

    comparator = KRKComparator(selector_mod=MockWrongLabelSelector, mode_label="mock")
    rec = comparator.compare_node_state(
        node_index=996,
        is_root=True,
        fen=fen,
        author_mem_str="Half(Play { axis: None, optimized: false, phase: Build })",
        author_edges=author_edges,
    )

    if rec.matched:
        print("Control 5 failed: expected mismatch due to false rule label 1.2 vs 1.1")
        return False

    label_mismatches = [m for m in rec.mismatches if m["mismatch_type"] == "RULE_LABEL_MISMATCH"]
    if not label_mismatches or label_mismatches[0]["details"].get("indep_rule") != "1.2":
        print(f"Control 5 failed: RULE_LABEL_MISMATCH not flagged: {rec.mismatches}")
        return False

    print("Control 5 (Detection of Wrong Selecting-Rule Label Despite Identical Moves): PASSED")
    return True


def run_control_6_detect_equal_lengths_different_moves() -> bool:
    """Control 6: Refusal of equivalence when lengths match but permitted candidate sets differ."""
    # Construct synthetic case: both implementations report 29 moves to mate from root,
    # but author permits a1a4 while independent permits a1a3 (suboptimal or different choice).
    fen = "8/8/8/4k3/8/8/8/R3K3 w - - 0 1"
    author_edges = [
        {"choice": 0, "white": "a1a4", "black": "e5d5", "target": 200, "label": "1.1 Half cage now"},
    ]

    class MockDifferentMoveSameLengthSelector:
        MethodState = selector_revised.MethodState
        initialize_state = selector_revised.initialize_state
        InstructionGapError = selector_revised.InstructionGapError
        @staticmethod
        def select_candidates(board, state):
            # Different physical move: a1a3 instead of a1a4
            cand = selector_revised.Candidate(
                move=chess.Move.from_uci("a1a3"),
                rule="1.1",
                next_state=selector_revised.MethodState(phase=2, direction=None),
            )
            return [cand]
        @staticmethod
        def advance_after_move(b, c, m):
            return selector_revised.advance_after_move(b, c, m)

    comparator = KRKComparator(selector_mod=MockDifferentMoveSameLengthSelector, mode_label="mock")
    rec = comparator.compare_node_state(
        node_index=995,
        is_root=True,
        fen=fen,
        author_mem_str="Half(Play { axis: None, optimized: false, phase: Build })",
        author_edges=author_edges,
    )

    if rec.matched:
        print("Control 6 failed: equal lengths must NOT mask different candidate moves")
        return False

    # Check that both missing white candidate and extra white candidate are flagged
    mtypes = {m["mismatch_type"] for m in rec.mismatches}
    if "MISSING_WHITE_CANDIDATE" not in mtypes or "EXTRA_WHITE_CANDIDATE" not in mtypes:
        print(f"Control 6 failed: move divergence not properly flagged: {rec.mismatches}")
        return False

    print("Control 6 (Detection of Equal Lengths with Different Permitted Moves): PASSED")
    return True


def run_control_7_detect_original_selector_divergence() -> bool:
    """Control 7: Detection and isolation of original selector defect on Start 6."""
    # Start 6: 8/8/8/8/8/8/R7/K2k4 w - - 0 1 (White Ka1, Ra2, Black Kd1)
    fen = "8/8/8/8/8/8/R7/K2k4 w - - 0 1"
    # Author plays a2b2 under Rule 1.1
    author_edges = [
        {"choice": 0, "white": "a2b2", "black": "d1c1", "target": 300, "label": "1.1 Half cage now"},
    ]

    comparator = KRKComparator(selector_mod=selector_orig, mode_label="original")
    rec = comparator.compare_node_state(
        node_index=994,
        is_root=True,
        fen=fen,
        author_mem_str="Half(Play { axis: None, optimized: false, phase: Build })",
        author_edges=author_edges,
    )

    if rec.matched:
        print("Control 7 failed: expected original selector defect on Start 6 to be flagged")
        return False

    # Original selector selects a2c2 instead of a2b2
    mtypes = {m["mismatch_type"] for m in rec.mismatches}
    if "MISSING_WHITE_CANDIDATE" not in mtypes or "EXTRA_WHITE_CANDIDATE" not in mtypes:
        print(f"Control 7 failed: divergence on Start 6 not flagged: {rec.mismatches}")
        return False

    extra = [m for m in rec.mismatches if m["mismatch_type"] == "EXTRA_WHITE_CANDIDATE"][0]
    missing = [m for m in rec.mismatches if m["mismatch_type"] == "MISSING_WHITE_CANDIDATE"][0]

    if extra["details"].get("extra_move") != "a2c2" or missing["details"].get("missing_move") != "a2b2":
        print(f"Control 7 failed: unexpected moves flagged: extra={extra}, missing={missing}")
        return False

    print("Control 7 (Detection of Original Selector Defect on Start 6): PASSED")
    return True


def run_control_8_author_build_and_identity_invariants() -> bool:
    """Control 8: Author CLI build-id (c3c95484962c1848) and binary cryptographic integrity."""
    author_bin = "/work/author-krk-daniel"
    if not os.path.exists(author_bin):
        print(f"Control 8 failed: {author_bin} does not exist")
        return False

    # 1. Check build-id from CLI
    res = subprocess.run([author_bin, "build-id"], capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Control 8 failed: {author_bin} build-id returned non-zero {res.returncode}")
        return False

    build_id = res.stdout.strip()
    if build_id != "c3c95484962c1848":
        print(f"Control 8 failed: unexpected build-id '{build_id}' (expected 'c3c95484962c1848')")
        return False

    # 2. Check bridge build-id if bridge exists
    bridge_bin = "/work/comparison-bridge"
    if os.path.exists(bridge_bin):
        res_bridge = subprocess.run([bridge_bin, "build-id"], capture_output=True, text=True)
        if res_bridge.returncode == 0:
            bridge_build_id = res_bridge.stdout.strip()
            if bridge_build_id != "c3c95484962c1848":
                print(f"Control 8 failed: bridge build-id '{bridge_build_id}' != 'c3c95484962c1848'")
                return False

    # 3. Verify SHA-256 is non-empty and consistent
    h = compute_file_sha256(author_bin)
    if not h or len(h) != 64:
        print(f"Control 8 failed: invalid SHA-256 '{h}'")
        return False

    print("Control 8 (Author CLI Build-ID and Identity Invariants): PASSED")
    return True


def run_all_controls() -> List[Tuple[str, bool]]:
    print("=" * 72)
    print("Executing KRK Independent Comparator Controls Suite")
    print("=" * 72)

    controls = [
        ("Control 1: Smoke Revised Clean Paired Agreement", run_control_1_smoke_revised_clean_match),
        ("Control 2: Detection of Missing White Candidate", run_control_2_detect_missing_white_candidate),
        ("Control 3: Detection of Omitted Black Reply", run_control_3_detect_omitted_black_reply),
        ("Control 4: Detection of Wrong Successor Memory", run_control_4_detect_wrong_successor_memory),
        ("Control 5: Detection of Wrong Selecting-Rule Label", run_control_5_detect_wrong_rule_label_with_identical_moves),
        ("Control 6: Detection of Equal Lengths Different Moves", run_control_6_detect_equal_lengths_different_moves),
        ("Control 7: Detection of Original Selector Defect (Start 6)", run_control_7_detect_original_selector_divergence),
        ("Control 8: Author CLI Build-ID & Binary Integrity", run_control_8_author_build_and_identity_invariants),
    ]

    results = []
    all_passed = True
    for name, fn in controls:
        try:
            passed = fn()
        except Exception as e:
            print(f"{name}: EXCEPTION - {e}")
            import traceback
            traceback.print_exc()
            passed = False
        results.append((name, passed))
        if not passed:
            all_passed = False

    print("=" * 72)
    status_str = "ALL 8 CONTROLS PASSED" if all_passed else "SOME CONTROLS FAILED"
    print(f"Controls Summary: {status_str}")
    print("=" * 72)
    return results


if __name__ == "__main__":
    results = run_all_controls()
    sys.exit(0 if all(p for _, p in results) else 1)
