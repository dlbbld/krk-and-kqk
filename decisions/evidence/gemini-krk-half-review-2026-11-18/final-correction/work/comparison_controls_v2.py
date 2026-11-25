#!/usr/bin/env python3
"""
Comparison Controls Suite v2: Positive and Negative Engine Tests
================================================================
Directly exercises the comparison_v2 engine functions across the required failure modes:
1. Real baseline positive fixture (compare_paired_state on Node 54).
2. Missing White candidate variant detection (engine negative test).
3. Extra White candidate variant detection (engine negative test).
4. Same-move / different-memory variant detection (engine negative test).
5. Omitted Black reply detection (engine negative test).
6. Same-memory wrong destination FEN detection (engine negative test).
7. Wrong continuation / manoeuvre memory detection (engine negative test).
8. Terminal outcome mismatch detection (engine negative test).
9. Missing / incorrect root & L(s) correspondence (verify_root_correspondence negative test).
10. Real manoeuvre fixtures, both-direction branching, and bounded 50-root integration traversal.
"""

import copy
import json
import os
import sys
import tempfile
import time
from typing import Any, Dict, List

import chess
from comparison_v2 import (
    are_memories_equivalent,
    AuthorCandidate,
    AuthorGraph,
    AuthorNode,
    compare_paired_state,
    normalize_rule,
    run_comparison_v2,
    verify_root_correspondence,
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
    print("STARTING COMPARISON CONTROLS V2 SUITE (10 ENGINE INTEGRATION CONTROLS)")
    print("=" * 80)

    author_graph_path = "/work/author-comparison/author-graph.tsv.gz"
    per_start_path = "/work/independent-results/full-corrected-v4/per-start.jsonl.gz"

    if not os.path.exists(author_graph_path):
        print(f"FAIL: Author graph not found at {author_graph_path}")
        return 1

    t0 = time.time()
    results: Dict[str, Dict[str, Any]] = {}

    # Load production author graph for test fixtures
    ag = AuthorGraph(author_graph_path)

    # -------------------------------------------------------------------------
    # Control 1: Real Baseline Positive Fixture (Node 54)
    # -------------------------------------------------------------------------
    print("\n[Control 1] Real Baseline Positive Fixture (Engine Invocation)...")
    # Node 54 has 2 candidates under Rule 1.2: c1h1 and c1c8
    node_54 = ag.nodes[54]
    edges_54 = ag.edges[54]
    state_54 = KRKState(phase=1, direction=None, continuation_rule="1.1")

    res_1 = compare_paired_state(node_54, edges_54, state_54, ag.nodes)
    assert res_1[
        "all_matched"
    ], f"Control 1 failed: mismatches={res_1['mismatches']}"
    assert res_1["missing_candidate_variants"] == 0
    assert res_1["extra_candidate_variants"] == 0
    assert res_1["destination_fen_mismatches"] == 0
    assert res_1["successor_memory_matches"] > 0

    results["control_1_baseline_match"] = {
        "status": "PASS",
        "fen": node_54.fen,
        "author_node_id": node_54.id,
        "candidate_variants_matched": len(res_1["matched_pairs"]),
        "replies_matched": res_1["black_replies_individual_matches"],
        "successor_memories_matched": res_1["successor_memory_matches"],
    }
    print(
        f"  PASS: Baseline paired state matches completely ({len(res_1['matched_pairs'])} candidate variants,"
        f" {res_1['black_replies_individual_matches']} replies, 0 FEN errors)."
    )

    # -------------------------------------------------------------------------
    # Control 2: Missing White Candidate Variant Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 2] Missing White Candidate Variant Detection (Engine"
        " Invocation)..."
    )
    # Mock independent select_all_candidates to omit candidate c1h1
    orig_select = select_all_candidates

    def mock_select_missing(board, state):
        cands = orig_select(board, state)
        return [c for c in cands if c.move.uci() != "c1h1"]

    import comparison_v2

    comparison_v2.select_all_candidates = mock_select_missing

    try:
        res_2 = compare_paired_state(node_54, edges_54, state_54, ag.nodes)
        assert (
            not res_2["all_matched"]
        ), "Control 2 failed: missing candidate not detected!"
        assert res_2["missing_candidate_variants"] == 1
        assert any("Missing candidate variant: move=c1h1" in m for m in res_2["mismatches"])
    finally:
        comparison_v2.select_all_candidates = orig_select

    results["control_2_missing_white_candidate"] = {
        "status": "PASS",
        "missing_candidate_variants": res_2["missing_candidate_variants"],
        "detected_mismatch": res_2["mismatches"][0],
    }
    print(
        f"  PASS: Engine detected missing candidate variant: {res_2['mismatches'][0]}"
    )

    # -------------------------------------------------------------------------
    # Control 3: Extra White Candidate Variant Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 3] Extra White Candidate Variant Detection (Engine"
        " Invocation)..."
    )

    def mock_select_extra(board, state):
        cands = orig_select(board, state)
        spurious_move = chess.Move.from_uci("c1c7")
        spurious_cand = CandidateChoice(
            move=spurious_move, rule="1.2", next_state=state, info={}
        )
        return cands + [spurious_cand]

    comparison_v2.select_all_candidates = mock_select_extra

    try:
        res_3 = compare_paired_state(node_54, edges_54, state_54, ag.nodes)
        assert (
            not res_3["all_matched"]
        ), "Control 3 failed: extra candidate not detected!"
        assert res_3["extra_candidate_variants"] == 1
        assert any("Extra candidate variant: move=c1c7" in m for m in res_3["mismatches"])
    finally:
        comparison_v2.select_all_candidates = orig_select

    results["control_3_extra_white_candidate"] = {
        "status": "PASS",
        "extra_candidate_variants": res_3["extra_candidate_variants"],
        "detected_mismatch": res_3["mismatches"][0],
    }
    print(
        f"  PASS: Engine detected extra candidate variant: {res_3['mismatches'][0]}"
    )

    # -------------------------------------------------------------------------
    # Control 4: Same-Move / Different-Memory Variant Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 4] Same-Move / Different-Memory Variant Detection (Engine"
        " Invocation)..."
    )
    # Both candidates have move c1c8, but candidate 1 has mutated memory direction='rank'
    def mock_select_diff_mem(board, state):
        cands = orig_select(board, state)
        mutated = []
        for c in cands:
            if c.move.uci() == "c1c8":
                # Mutate successor state to direction='rank' (invalid for Phase 1)
                mut_state = KRKState(
                    phase=1, direction="rank", continuation_rule="1.1"
                )
                mutated.append(
                    CandidateChoice(
                        move=c.move,
                        rule=c.rule,
                        next_state=mut_state,
                        info=c.info,
                    )
                )
            else:
                mutated.append(c)
        return mutated

    comparison_v2.select_all_candidates = mock_select_diff_mem

    try:
        res_4 = compare_paired_state(node_54, edges_54, state_54, ag.nodes)
        assert (
            not res_4["all_matched"]
        ), "Control 4 failed: mutated successor memory variant not detected!"
        # Engine refuses to pair c1c8 with compatible memory, flagging missing/extra variant
        assert (
            res_4["missing_candidate_variants"] > 0
            or res_4["extra_candidate_variants"] > 0
        )
    finally:
        comparison_v2.select_all_candidates = orig_select

    results["control_4_different_memory_variant"] = {
        "status": "PASS",
        "missing_candidate_variants": res_4["missing_candidate_variants"],
        "extra_candidate_variants": res_4["extra_candidate_variants"],
        "detected_mismatches": res_4["mismatches"],
    }
    print(
        f"  PASS: Engine detected same-move with wrong successor memory as variant mismatch."
    )

    # -------------------------------------------------------------------------
    # Control 5: Omitted Black Reply Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 5] Omitted Black Reply Detection (Engine Invocation)..."
    )
    # In node 54, omit legal reply b3b4 from candidate c1c8
    mutated_edges_54 = copy.deepcopy(edges_54)
    # In author graph, candidate 1 is c1c8
    cand_c8 = mutated_edges_54[1]
    assert "b3b4" in cand_c8.replies, "b3b4 must be in author replies"
    del cand_c8.replies["b3b4"]

    res_5 = compare_paired_state(node_54, mutated_edges_54, state_54, ag.nodes)
    assert (
        not res_5["all_matched"]
    ), "Control 5 failed: omitted Black reply not detected!"
    assert any("Extra Black replies on c1c8: ['b3b4']" in m for m in res_5["mismatches"])

    results["control_5_omitted_black_reply"] = {
        "status": "PASS",
        "detected_mismatch": [
            m for m in res_5["mismatches"] if "Black replies" in m
        ][0],
    }
    print(f"  PASS: Engine detected omitted reply: {results['control_5_omitted_black_reply']['detected_mismatch']}")

    # -------------------------------------------------------------------------
    # Control 6: Same-Memory Wrong Destination FEN Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 6] Same-Memory Wrong Destination FEN Detection (Engine"
        " Invocation)..."
    )
    # In node 54, reply b3a3 on c1c8 leads to node 2632
    # Mutate node 2632's FEN to have king on a4 instead of a3, keeping memory unchanged
    mutated_nodes = copy.deepcopy(ag.nodes)
    dest_nid = edges_54[1].replies["b3a3"]
    orig_dest_node = mutated_nodes[dest_nid]
    # Keep exact memory, change FEN placement
    mutated_nodes[dest_nid] = AuthorNode(
        id=orig_dest_node.id,
        fen="2R5/8/8/8/k7/8/8/K7 w - - 0 1",  # king on a4 instead of a3
        raw_memory=orig_dest_node.raw_memory,
        phase=orig_dest_node.phase,
        axis=orig_dest_node.axis,
        length=orig_dest_node.length,
        is_root=orig_dest_node.is_root,
    )

    res_6 = compare_paired_state(node_54, edges_54, state_54, mutated_nodes)
    assert (
        not res_6["all_matched"]
    ), "Control 6 failed: wrong destination FEN not detected!"
    assert res_6["destination_fen_mismatches"] >= 1
    assert any("Successor FEN mismatch" in m for m in res_6["mismatches"])

    results["control_6_wrong_dest_fen"] = {
        "status": "PASS",
        "destination_fen_mismatches": res_6["destination_fen_mismatches"],
        "detected_mismatch": [
            m for m in res_6["mismatches"] if "Successor FEN mismatch" in m
        ][0],
    }
    print(f"  PASS: Engine detected successor FEN mismatch despite compatible memory: {results['control_6_wrong_dest_fen']['detected_mismatch']}")

    # -------------------------------------------------------------------------
    # Control 7: Wrong Continuation / Manoeuvre Memory Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 7] Wrong Continuation / Manoeuvre Memory Detection (Engine"
        " Invocation)..."
    )
    # Mutate successor state on candidate c1c8 to have continuation_rule='2.R5_check_after_reply'
    def mock_select_bad_cont(board, state):
        cands = orig_select(board, state)
        mutated = []
        for c in cands:
            if c.move.uci() == "c1c8":
                bad_state = KRKState(
                    phase=1,
                    direction=None,
                    continuation_rule="2.R5_check_after_reply",
                )
                mutated.append(
                    CandidateChoice(
                        move=c.move,
                        rule=c.rule,
                        next_state=bad_state,
                        info=c.info,
                    )
                )
            else:
                mutated.append(c)
        return mutated

    comparison_v2.select_all_candidates = mock_select_bad_cont

    try:
        res_7 = compare_paired_state(node_54, edges_54, state_54, ag.nodes)
        assert (
            not res_7["all_matched"]
        ), "Control 7 failed: corrupted continuation not detected!"
        assert (
            res_7["successor_memory_mismatches"] > 0
            or res_7["missing_candidate_variants"] > 0
        )
    finally:
        comparison_v2.select_all_candidates = orig_select

    results["control_7_wrong_continuation"] = {
        "status": "PASS",
        "detected_mismatches": res_7["mismatches"],
    }
    print(f"  PASS: Engine detected corrupted continuation rule: {res_7['mismatches'][0]}")

    # -------------------------------------------------------------------------
    # Control 8: Terminal Outcome Mismatch Detection (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 8] Terminal Outcome Mismatch Detection (Engine"
        " Invocation)..."
    )
    # Find a terminal mating edge in author graph
    mate_node_id = None
    for n in ag.nodes:
        edges = ag.edges[n.id]
        if any(c.replies == {"-": -1} for c in edges.values()):
            mate_node_id = n.id
            break
    assert (
        mate_node_id is not None
    ), "Author graph must contain a terminal mating node"

    mate_node = ag.nodes[mate_node_id]
    mate_edges = ag.edges[mate_node_id]

    # Sub-test 8a: Clean mate matches
    res_8a = compare_paired_state(mate_node, mate_edges, KRKState(), ag.nodes)
    assert res_8a["terminal_outcomes_matches"] >= 1
    assert res_8a["terminal_outcomes_mismatches"] == 0

    # Sub-test 8b: Mutate author reply map on mate to include extraneous Black reply
    mutated_mate_edges = copy.deepcopy(mate_edges)
    for c in mutated_mate_edges.values():
        if c.replies == {"-": -1}:
            c.replies["a1a2"] = 100  # illegal reply on checkmate

    res_8b = compare_paired_state(
        mate_node, mutated_mate_edges, KRKState(), ag.nodes
    )
    assert (
        not res_8b["all_matched"]
    ), "Control 8b failed: extraneous reply on mate not detected!"
    assert res_8b["terminal_outcomes_mismatches"] >= 1
    assert any("has invalid author reply map" in m for m in res_8b["mismatches"])

    results["control_8_terminal_mismatch"] = {
        "status": "PASS",
        "clean_terminal_matches": res_8a["terminal_outcomes_matches"],
        "mutated_terminal_mismatches": res_8b["terminal_outcomes_mismatches"],
        "detected_mismatch": [
            m for m in res_8b["mismatches"] if "reply map" in m
        ][0],
    }
    print(f"  PASS: Clean terminal outcome verified ({res_8a['terminal_outcomes_matches']} matches); extraneous reply on mate caught ({res_8b['terminal_outcomes_mismatches']} mismatches).")

    # -------------------------------------------------------------------------
    # Control 9: Missing / Incorrect Root & L(s) Correspondence (Engine Negative Test)
    # -------------------------------------------------------------------------
    print(
        "\n[Control 9] Missing / Incorrect Root & L(s) Correspondence (Engine"
        " Invocation)..."
    )
    # Test verify_root_correspondence with mutated inputs
    # 1. Mutate independent L(s) by altering length of root 0
    fen_root_0 = ag.nodes[0].fen
    indep_ls_fixture = {n.fen: n.length for n in ag.nodes if n.is_root}
    indep_ls_fixture[fen_root_0] += 1  # mutate by +1

    root_res_mut = verify_root_correspondence(ag, indep_ls_fixture, None)
    assert (
        root_res_mut["root_ls_mismatches"] == 1
    ), f"Control 9 failed: L(s) mismatch not detected, got {root_res_mut}"

    # 2. Mutate by omitting a root from author roots
    mutated_ag = copy.deepcopy(ag)
    for n in mutated_ag.nodes:
        if n.is_root:
            n.is_root = False  # drop one root
            break

    root_res_missing = verify_root_correspondence(mutated_ag, indep_ls_fixture, None)
    assert (
        root_res_missing["missing_in_author"] == 1
    ), f"Control 9 failed: missing root in author not detected, got {root_res_missing}"

    results["control_9_root_correspondence"] = {
        "status": "PASS",
        "canonical_legal_roots": root_res_mut["canonical_legal_roots"],
        "detected_ls_mismatches": root_res_mut["root_ls_mismatches"],
        "detected_missing_author_roots": root_res_missing["missing_in_author"],
    }
    print(
        f"  PASS: Successfully detected root L(s) mismatch ({root_res_mut['root_ls_mismatches']})"
        f" and missing author root ({root_res_missing['missing_in_author']})."
    )

    # -------------------------------------------------------------------------
    # Control 10: Real Manoeuvre Fixtures, Both-Direction Branching, & Bounded Integration Traversal
    # -------------------------------------------------------------------------
    print(
        "\n[Control 10] Real Manoeuvre Fixtures, Both-Direction Branching, &"
        " Bounded Traversal..."
    )
    # 1. Both-direction branching fixture (rank and file cage both exist)
    fen_both = "8/8/8/4k3/8/2R5/8/K7 w - - 0 1"
    b_both = chess.Board(fen_both)
    state_both = KRKState(phase=2, direction=None)
    cands_both = select_all_candidates(b_both, state_both)
    assert (
        len(cands_both) == 2
    ), f"Expected 2 choices (rank and file), got {len(cands_both)}"
    assert cands_both[0].next_state.direction == "rank"
    assert cands_both[1].next_state.direction == "file"

    # 2. Real Phase 0 Manoeuvre fixture (Rule 0.1 step 1 -> step 2 -> step 3)
    fen_p0 = "k7/8/K7/8/8/8/8/1R6 w - - 0 1"
    b_p0 = chess.Board(fen_p0)
    assert phase_0_entry(b_p0), "Phase 0 entry condition must hold"
    cands_p0 = select_all_candidates(b_p0, KRKState())
    assert len(cands_p0) == 1 and cands_p0[0].rule == "0.1.1"
    assert cands_p0[0].next_state.manoeuvre_step == 2

    # 3. Real Phase 2 Mate Trap Manoeuvre fixture (2.R5 PushReply -> PushFinish -> Mate)
    # 3a. Retreat branch (Black stepped back into cage, resuming reduction)
    b_retreat = chess.Board("8/8/8/8/4k3/8/R7/K7 w - - 0 1")
    state_retreat = KRKState(
        phase=2, direction="rank", continuation_rule="2.R1"
    )
    equiv_pr_ret, reason_pr_ret = are_memories_equivalent(
        "PushReply", "rank", state_retreat, b_retreat
    )
    assert equiv_pr_ret, f"PushReply retreat memory must match: {reason_pr_ret}"

    # 3b. Refusal branch (Black declined cage, leading to waiting move step 1)
    b_refusal = chess.Board("8/8/8/8/8/R7/8/K1k5 w - - 0 1")
    state_refusal = KRKState(
        phase=2,
        direction="rank",
        manoeuvre_rule="2.R5_manoeuvre",
        manoeuvre_step=1,
    )
    equiv_pr_ref, reason_pr_ref = are_memories_equivalent(
        "PushReply", "rank", state_refusal, b_refusal
    )
    assert equiv_pr_ref, f"PushReply refusal memory must match: {reason_pr_ref}"

    # 3c. PushFinish branch (after waiting move, White to move to mate)
    state_finish = KRKState(
        phase=2,
        direction="rank",
        manoeuvre_rule="2.R5_manoeuvre",
        manoeuvre_step=2,
    )
    equiv_pf, reason_pf = are_memories_equivalent(
        "PushFinish", "rank", state_finish, b_refusal
    )
    assert equiv_pf, f"PushFinish memory must match: {reason_pf}"

    # 4. Bounded 50-Root End-to-End Integration Traversal
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_summary = os.path.join(tmpdir, "smoke-summary-v2.json")
        tmp_states = os.path.join(tmpdir, "smoke-states-v2.jsonl")

        smoke_limit = 50
        summary_smoke = run_comparison_v2(
            author_graph_path=author_graph_path,
            per_start_path=per_start_path,
            summary_out_path=tmp_summary,
            states_out_path=tmp_states,
            root_limit=smoke_limit,
            output_all_states=False,
        )

        assert os.path.exists(tmp_summary), "Smoke summary file must exist"
        assert os.path.exists(tmp_states), "Smoke states file must exist"
        assert summary_smoke["starts_examined"] == smoke_limit
        assert summary_smoke["paired_states_expanded"] >= smoke_limit
        assert (
            summary_smoke["candidate_variants"]["missing_in_independent"] == 0
        )
        assert summary_smoke["candidate_variants"]["extra_in_independent"] == 0
        assert summary_smoke["black_replies"]["mismatches"] == 0
        assert summary_smoke["successor_destinations"]["fen_mismatches"] == 0
        assert (
            summary_smoke["successor_destinations"]["bounds_mismatches"] == 0
        )
        assert (
            summary_smoke["successor_destinations"]["memory_mismatches"] == 0
        )
        assert summary_smoke["terminal_outcomes"]["mismatches"] == 0
        assert summary_smoke["terminal_outcomes"]["stalemate_mismatches"] == 0
        assert summary_smoke["root_correspondence"]["root_ls_matches"] == 175168

        results["control_10_smoke_traversal"] = {
            "status": "PASS",
            "starts_examined": summary_smoke["starts_examined"],
            "paired_states_expanded": summary_smoke["paired_states_expanded"],
            "unique_author_nodes_covered": summary_smoke[
                "unique_author_nodes_covered"
            ],
            "candidate_variants_missing": summary_smoke["candidate_variants"][
                "missing_in_independent"
            ],
            "candidate_variants_extra": summary_smoke["candidate_variants"][
                "extra_in_independent"
            ],
            "black_reply_matches": summary_smoke["black_replies"]["matches"],
            "destination_fen_matches": (
                summary_smoke["successor_destinations"]["fen_mismatches"] == 0
            ),
            "destination_memory_matches": summary_smoke[
                "successor_destinations"
            ]["memory_matches"],
            "destination_memory_mismatches": summary_smoke[
                "successor_destinations"
            ]["memory_mismatches"],
            "terminal_matches": summary_smoke["terminal_outcomes"]["matches"],
            "root_ls_matches": summary_smoke["root_correspondence"][
                "root_ls_matches"
            ],
            "rule_raw_mismatches": summary_smoke["rule_labels"][
                "raw_mismatches"
            ],
            "duration_seconds": summary_smoke["duration_seconds"],
            "peak_rss_mb": summary_smoke["peak_rss_mb"],
        }
        print(
            f"  PASS: Bounded 50-root traversal completed cleanly ({summary_smoke['paired_states_expanded']} paired states,"
            f" {summary_smoke['unique_author_nodes_covered']} author nodes, 0 variant errors, 0 FEN errors,"
            f" 0 memory errors, {summary_smoke['rule_labels']['raw_mismatches']} documented depth-2 rule differences) in {summary_smoke['duration_seconds']}s."
        )

    # Save control output JSON
    out_controls_path = "/work/comparison_control_output_v2.json"
    with open(out_controls_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "controls_status": "ALL_10_CONTROLS_PASSED",
                "total_duration_seconds": round(time.time() - t0, 3),
                "controls": results,
            },
            f,
            indent=2,
        )

    print("\n" + "=" * 80)
    print(
        f"ALL 10 COMPARISON CONTROLS V2 PASSED CLEANLY (Results saved to {out_controls_path})"
    )
    print("=" * 80)
    return 0


if __name__ == "__main__":
    sys.exit(run_all_controls())
