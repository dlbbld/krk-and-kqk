#!/usr/bin/env python3
"""
Paired-State Equivalence Comparator: KRK Half-Board Method
==========================================================
Compares the author's production state graph (/work/author-comparison/author-graph.tsv.gz)
against the independent reviewer implementation (/work/krk_v3.py).

Verifies:
1. Build identity and runtime source header correspondence.
2. Root correspondence and per-start longest lines L(s).
3. Reachable paired-state White candidate move sets.
4. Selecting rule labels and reasons.
5. Black legal reply sets.
6. Successor method memories across representations.

Outputs:
- comparison-summary.json: Comprehensive statistical summary and mismatch breakdown.
- comparison-states.jsonl: Paired state records (mismatch-only by default, or all states with --all-states).
"""

import argparse
from collections import deque
import gzip
import hashlib
import json
import os
import resource
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple

import chess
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


def compute_file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def normalize_rule(rule_str: str) -> str:
    """
    Normalizes author and independent rule strings to a common canonical form.
    E.g.
      '0.1(1) Prepare rook waiting move' -> '0.1.1'
      '0.1.1'                            -> '0.1.1'
      '2.R5(1) Rook waiting move'        -> '2.R5.1'
      '2.R5.step1'                       -> '2.R5.1'
      '2.R5(2) File mate'                -> '2.R5.2'
      '2.R5.step2'                       -> '2.R5.2'
      '1.1 Half cage now'                -> '1.1'
      '2.R1 Tighten the rank cage'       -> '2.R1'
      '2.F6 King approach'               -> '2.F6'
    """
    r = rule_str.strip()
    if r.startswith("0.1(1)") or r.startswith("0.1.1"):
        return "0.1.1"
    if r.startswith("0.1(2)") or r.startswith("0.1.2"):
        return "0.1.2"
    if r.startswith("0.1(3)") or r.startswith("0.1.3"):
        return "0.1.3"
    if r.startswith("0.2(1)") or r.startswith("0.2.1"):
        return "0.2.1"
    if r.startswith("0.2(2)") or r.startswith("0.2.2"):
        return "0.2.2"
    if r.startswith("0.2(3)") or r.startswith("0.2.3"):
        return "0.2.3"
    if r.startswith("2.R5(1)") or r.startswith("2.R5.step1") or r == "2.R5.1":
        return "2.R5.1"
    if r.startswith("2.R5(2)") or r.startswith("2.R5.step2") or r == "2.R5.2":
        return "2.R5.2"
    if r.startswith("2.F5(1)") or r.startswith("2.F5.step1") or r == "2.F5.1":
        return "2.F5.1"
    if r.startswith("2.F5(2)") or r.startswith("2.F5.step2") or r == "2.F5.2":
        return "2.F5.2"

    first_word = r.split()[0]
    return first_word.replace("(", ".").replace(")", "")


def parse_author_memory(mem_str: str) -> Tuple[str, Optional[str]]:
    """
    Parses author memory string like:
    'Half(Play { axis: Some(File), optimized: false, phase: Reduce })'
    Returns (phase, axis).
    """
    axis = None
    if "axis: Some(File)" in mem_str:
        axis = "file"
    elif "axis: Some(Rank)" in mem_str:
        axis = "rank"

    phase = "Unknown"
    for p in [
        "PushReply",
        "PushFinish",
        "TrapWait",
        "TrapMate",
        "Trap",
        "Build",
        "Reduce",
    ]:
        if f"phase: {p}" in mem_str:
            phase = p
            break
    return phase, axis


def are_memories_equivalent(
    auth_mem_str: str, indep_state: KRKState, board: chess.Board
) -> Tuple[bool, str]:
    """
    Evaluates whether the author memory representation and independent KRKState
    represent the exact same behavioral method state for the given board.
    Accounts for initial entry resolution when indep_state has phase=None.
    """
    p, a = parse_author_memory(auth_mem_str)

    # Effective phase resolution for initial turns
    eff_phase = indep_state.phase
    if eff_phase is None:
        if phase_0_entry(board):
            eff_phase = 0
        elif not has_half_cage(board):
            eff_phase = 1
        elif has_half_cage(board):
            eff_phase = 2

    # 1. Phase 0 (Trap / Stalemate prevention)
    if p in ("Trap", "TrapWait", "TrapMate"):
        if eff_phase != 0:
            return (
                False,
                f"Phase mismatch: author phase={p} vs independent"
                f" phase={eff_phase}",
            )
        if p == "Trap":
            if indep_state.manoeuvre_step not in (None, 1):
                return (
                    False,
                    f"Step mismatch in Trap: expected step 1, got"
                    f" {indep_state.manoeuvre_step}",
                )
            return True, ""
        elif p == "TrapWait":
            if indep_state.manoeuvre_step != 2:
                return (
                    False,
                    f"Step mismatch in TrapWait: expected step 2, got"
                    f" {indep_state.manoeuvre_step}",
                )
            return True, ""
        elif p == "TrapMate":
            if indep_state.manoeuvre_step != 3:
                return (
                    False,
                    f"Step mismatch in TrapMate: expected step 3, got"
                    f" {indep_state.manoeuvre_step}",
                )
            return True, ""
        return False, "Unknown Trap step"

    # 2. Phase 1 (Build a Half Cage)
    if p == "Build":
        if eff_phase != 1:
            return (
                False,
                f"Phase mismatch: author phase=Build vs independent"
                f" phase={eff_phase}",
            )
        if indep_state.direction is not None:
            return (
                False,
                f"Phase 1 direction must be None, got {indep_state.direction}",
            )
        return True, ""

    # 3. Phase 2: PushReply (Manoeuvre 2.R5/2.F5 Step 1 - waiting for reply to check)
    if p == "PushReply":
        if eff_phase != 2:
            return (
                False,
                f"Phase mismatch: author phase=PushReply vs independent"
                f" phase={eff_phase}",
            )
        if indep_state.direction != a:
            return (
                False,
                f"Direction mismatch in PushReply: author={a} vs"
                f" indep={indep_state.direction}",
            )
        if indep_state.continuation_rule not in (
            "2.R5_check_after_reply",
            "2.F5_check_after_reply",
        ):
            return (
                False,
                f"Continuation mismatch in PushReply: got"
                f" {indep_state.continuation_rule}",
            )
        return True, ""

    # 4. Phase 2: PushFinish (Manoeuvre 2.R5/2.F5 Step 2 - waiting for reply to waiting move)
    if p == "PushFinish":
        if eff_phase != 2:
            return (
                False,
                f"Phase mismatch: author phase=PushFinish vs independent"
                f" phase={eff_phase}",
            )
        if indep_state.direction != a:
            return (
                False,
                f"Direction mismatch in PushFinish: author={a} vs"
                f" indep={indep_state.direction}",
            )
        if indep_state.manoeuvre_step != 2:
            return (
                False,
                f"Manoeuvre step mismatch in PushFinish: expected 2, got"
                f" {indep_state.manoeuvre_step}",
            )
        return True, ""

    # 5. Phase 2: Reduce (Shrink Half Cage and Mate)
    if p == "Reduce":
        if eff_phase != 2:
            return (
                False,
                f"Phase mismatch: author phase=Reduce vs independent"
                f" phase={eff_phase}",
            )

        eff_dir = indep_state.direction
        if eff_dir is None and indep_state.phase is None:
            # Only resolve startup direction if indep_state was completely uninitialized
            r = rank_cage(board) is not None
            f = file_cage(board) is not None
            if r and not f:
                eff_dir = "rank"
            elif f and not r:
                eff_dir = "file"
            elif r and f:
                eff_dir = None

        if eff_dir != a:
            return (
                False,
                f"Direction mismatch in Reduce: author axis={a} vs"
                f" independent direction={eff_dir}",
            )
        return True, ""

    return False, f"Unhandled author phase: {p}"


class AuthorGraph:
    """Loads and encapsulates the author's production state graph."""

    def __init__(self, tsv_gz_path: str, max_nodes: Optional[int] = None):
        self.path = tsv_gz_path
        self.source_runtime: Optional[str] = None
        self.method_name: Optional[str] = None

        # Node storage: nid -> (fen, memory_str, length, is_root)
        self.nodes: List[Tuple[str, str, int, int]] = []
        # Edges storage: nid -> dict of c_idx -> {'move': uci, 'rule': str, 'replies': {b_uci: to_nid}}
        self.edges: List[Dict[int, Dict[str, Any]]] = []

        self._load(max_nodes)

    def _load(self, max_nodes: Optional[int]):
        t0 = time.time()
        with gzip.open(self.path, "rt", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                tag = parts[0]
                if tag == "source":
                    self.source_runtime = parts[1]
                elif tag == "method":
                    self.method_name = parts[1]
                elif tag == "node":
                    nid = int(parts[1])
                    if max_nodes is not None and nid >= max_nodes:
                        break
                    is_root = int(parts[2])
                    length = int(parts[4])
                    fen = parts[5]
                    mem = parts[6]
                    self.nodes.append((fen, mem, length, is_root))
                    self.edges.append({})
                elif tag == "edge":
                    nid = int(parts[1])
                    if max_nodes is not None and nid >= max_nodes:
                        continue
                    c_idx = int(parts[2])
                    w_move = parts[3]
                    b_reply = parts[4]
                    to_node = -1 if parts[5] == "-" else int(parts[5])
                    rule = parts[6]

                    if c_idx not in self.edges[nid]:
                        self.edges[nid][c_idx] = {
                            "move": w_move,
                            "rule": rule,
                            "replies": {},
                        }
                    self.edges[nid][c_idx]["replies"][b_reply] = to_node

        dur = time.time() - t0
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        print(
            f"Loaded {len(self.nodes)} author nodes and their edges in"
            f" {dur:.2f}s. Memory: {rss:.2f} MB RSS"
        )


def run_comparison(
    author_graph_path: str,
    per_start_path: Optional[str],
    summary_out_path: str,
    states_out_path: str,
    root_limit: Optional[int] = None,
    output_all_states: bool = False,
) -> Dict[str, Any]:
    """
    Executes full paired-state comparison traversal across roots.
    """
    harness_hash = compute_file_sha256(__file__)
    start_time = time.time()

    # 1. Load author graph
    author_graph = AuthorGraph(author_graph_path)

    # 2. Verify source runtime header against build-identity.json if present
    build_id_path = os.path.join(
        os.path.dirname(author_graph_path), "build-identity.json"
    )
    if os.path.exists(build_id_path):
        with open(build_id_path, "r", encoding="utf-8") as f:
            build_id_data = json.load(f)
            expected_runtime = build_id_data.get("runtime")
            if (
                expected_runtime
                and author_graph.source_runtime != expected_runtime
            ):
                raise ValueError(
                    f"Source runtime mismatch! Graph has"
                    f" {author_graph.source_runtime}, build-identity has"
                    f" {expected_runtime}"
                )
            print(
                f"Verified author source header: {author_graph.source_runtime}"
                f" matches build-identity.json runtime."
            )

    # 3. Load independent per-start results if available for root L(s) comparison
    indep_root_ls: Dict[str, int] = {}
    if per_start_path and os.path.exists(per_start_path):
        print(f"Loading independent per-start results from {per_start_path}...")
        t_load = time.time()
        with gzip.open(per_start_path, "rt", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                indep_root_ls[rec["start_fen"]] = rec["longest_line"]
        print(
            f"Loaded {len(indep_root_ls)} independent starting results in"
            f" {time.time() - t_load:.2f}s."
        )

    # 4. Initialize traversal
    num_roots = (
        len(author_graph.nodes)
        if root_limit is None
        else min(root_limit, len(author_graph.nodes))
    )
    # The first 175,168 nodes are roots
    total_roots_available = sum(1 for n in author_graph.nodes if n[3] == 1)
    roots_to_process = (
        total_roots_available
        if root_limit is None
        else min(root_limit, total_roots_available)
    )

    print(f"Beginning paired-state comparison across {roots_to_process} roots...")

    # Metrics
    starts_examined = 0
    paired_states_examined = 0
    white_candidate_sets_compared = 0
    white_candidate_set_matches = 0
    white_candidate_set_mismatches = 0

    rule_matches = 0
    rule_mismatches = 0

    black_reply_sets_compared = 0
    black_reply_set_matches = 0
    black_reply_set_mismatches = 0

    successor_memories_compared = 0
    successor_memory_matches = 0
    successor_memory_mismatches = 0

    root_ls_compared = 0
    root_ls_matches = 0
    root_ls_mismatches = 0

    mismatch_breakdown: Dict[str, int] = {
        "missing_white_candidate": 0,
        "extra_white_candidate": 0,
        "rule_mismatch": 0,
        "omitted_black_reply": 0,
        "extra_black_reply": 0,
        "wrong_successor_memory": 0,
        "root_ls_mismatch": 0,
    }

    # Queue of (author_node_id, KRKState)
    queue: deque = deque()
    # Visited set of (author_node_id, phase, direction, cont_rule, man_rule, man_step)
    visited: Set[
        Tuple[
            int,
            Optional[int],
            Optional[str],
            Optional[str],
            Optional[str],
            Optional[int],
        ]
    ] = set()

    # Seed roots
    for root_id in range(roots_to_process):
        fen, auth_mem, auth_len, is_root = author_graph.nodes[root_id]
        if is_root != 1:
            continue
        starts_examined += 1

        # Check root L(s) if independent data loaded
        if fen in indep_root_ls:
            root_ls_compared += 1
            if indep_root_ls[fen] == auth_len:
                root_ls_matches += 1
            else:
                root_ls_mismatches += 1
                mismatch_breakdown["root_ls_mismatch"] += 1

        initial_state = KRKState()
        queue.append((root_id, initial_state))

    # Open states output file
    states_file = open(states_out_path, "w", encoding="utf-8")
    mismatch_records_written = 0
    total_records_written = 0

    try:
        while queue:
            u, s = queue.popleft()
            st_key = (
                u,
                s.phase,
                s.direction,
                s.continuation_rule,
                s.manoeuvre_rule,
                s.manoeuvre_step,
            )
            if st_key in visited:
                continue
            visited.add(st_key)
            paired_states_examined += 1

            if paired_states_examined % 50000 == 0:
                print(
                    f"  [Progress] Paired states: {paired_states_examined},"
                    f" queue: {len(queue)}, RSS:"
                    f" {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.2f}"
                    " MB"
                )

            fen, auth_mem, auth_len, is_root = author_graph.nodes[u]
            board = chess.Board(fen)

            state_mismatches = []

            # 1. Compare White Candidates
            indep_cands: List[CandidateChoice] = select_all_candidates(board, s)
            indep_moves_set = sorted(list(set(c.move.uci() for c in indep_cands)))
            auth_moves_set = sorted(
                list(set(c["move"] for c in author_graph.edges[u].values()))
            )

            white_candidate_sets_compared += 1
            moves_matched = indep_moves_set == auth_moves_set
            if moves_matched:
                white_candidate_set_matches += 1
            else:
                white_candidate_set_mismatches += 1
                missing_in_indep = [
                    m for m in auth_moves_set if m not in indep_moves_set
                ]
                extra_in_indep = [
                    m for m in indep_moves_set if m not in auth_moves_set
                ]
                if missing_in_indep:
                    mismatch_breakdown["missing_white_candidate"] += len(
                        missing_in_indep
                    )
                    state_mismatches.append(
                        f"Missing White candidate in independent: {missing_in_indep}"
                    )
                if extra_in_indep:
                    mismatch_breakdown["extra_white_candidate"] += len(
                        extra_in_indep
                    )
                    state_mismatches.append(
                        f"Extra White candidate in independent: {extra_in_indep}"
                    )

            # 2. Compare Rules for matching candidates
            rules_all_matched = True
            for c_idx, c_data in author_graph.edges[u].items():
                mv_uci = c_data["move"]
                matching = [c for c in indep_cands if c.move.uci() == mv_uci]
                if matching:
                    auth_r = normalize_rule(c_data["rule"])
                    indep_r = normalize_rule(matching[0].rule)
                    if auth_r == indep_r:
                        rule_matches += 1
                    else:
                        rule_mismatches += 1
                        rules_all_matched = False
                        mismatch_breakdown["rule_mismatch"] += 1
                        state_mismatches.append(
                            f"Rule mismatch on move {mv_uci}: author='{c_data['rule']}'"
                            f" vs independent='{matching[0].rule}'"
                        )

            # 3. Compare Black Replies and Successor Memories
            replies_all_matched = True
            succ_mem_all_matched = True

            for c_idx, c_data in author_graph.edges[u].items():
                mv_uci = c_data["move"]
                matching = [c for c in indep_cands if c.move.uci() == mv_uci]
                if not matching:
                    continue
                c_indep = matching[0]

                b_after = board.copy()
                b_after.push(c_indep.move)

                # If White move is terminal checkmate
                if b_after.is_checkmate():
                    # Author edge must have reply '-' and to_node -1
                    if "-" not in c_data["replies"]:
                        replies_all_matched = False
                        state_mismatches.append(
                            f"Move {mv_uci} checkmates, but author edge has"
                            f" replies: {list(c_data['replies'].keys())}"
                        )
                    continue

                # Non-terminal: compare legal replies
                auth_replies = sorted(list(c_data["replies"].keys()))
                indep_replies = sorted(
                    [m.uci() for m in b_after.legal_moves]
                )

                black_reply_sets_compared += 1
                if auth_replies == indep_replies:
                    black_reply_set_matches += 1
                else:
                    black_reply_set_mismatches += 1
                    replies_all_matched = False
                    missing_rep = [
                        r for r in auth_replies if r not in indep_replies
                    ]
                    extra_rep = [
                        r for r in indep_replies if r not in auth_replies
                    ]
                    if missing_rep:
                        mismatch_breakdown["omitted_black_reply"] += len(
                            missing_rep
                        )
                        state_mismatches.append(
                            f"Omitted Black reply on {mv_uci}: {missing_rep}"
                        )
                    if extra_rep:
                        mismatch_breakdown["extra_black_reply"] += len(
                            extra_rep
                        )
                        state_mismatches.append(
                            f"Extra Black reply on {mv_uci}: {extra_rep}"
                        )

                # Successor memories for shared legal replies
                common_replies = [r for r in auth_replies if r in indep_replies]
                for rep_uci in common_replies:
                    to_node = c_data["replies"][rep_uci]
                    b_next = b_after.copy()
                    b_next.push(chess.Move.from_uci(rep_uci))
                    next_s = update_state_after_black_reply(
                        b_next, c_indep.next_state
                    )

                    successor_memories_compared += 1
                    if to_node < len(author_graph.nodes):
                        dest_auth_mem = author_graph.nodes[to_node][1]
                        mem_equiv, mem_reason = are_memories_equivalent(
                            dest_auth_mem, next_s, b_next
                        )
                        if mem_equiv:
                            successor_memory_matches += 1
                            # Enqueue unvisited paired state
                            next_key = (
                                to_node,
                                next_s.phase,
                                next_s.direction,
                                next_s.continuation_rule,
                                next_s.manoeuvre_rule,
                                next_s.manoeuvre_step,
                            )
                            if next_key not in visited:
                                queue.append((to_node, next_s))
                        else:
                            successor_memory_mismatches += 1
                            succ_mem_all_matched = False
                            mismatch_breakdown["wrong_successor_memory"] += 1
                            state_mismatches.append(
                                f"Successor memory mismatch after {mv_uci}"
                                f" {rep_uci} -> node {to_node}: {mem_reason}"
                            )

            all_matched = (
                moves_matched
                and rules_all_matched
                and replies_all_matched
                and succ_mem_all_matched
            )

            # Record state if outputting all states, or if there is any mismatch
            if output_all_states or not all_matched:
                record = {
                    "author_node_id": u,
                    "fen": fen,
                    "side_to_move": "w",
                    "author_memory": auth_mem,
                    "independent_memory": str(s),
                    "author_white_candidates": [
                        [c["move"], c["rule"]]
                        for c in author_graph.edges[u].values()
                    ],
                    "independent_white_candidates": [
                        [c.move.uci(), c.rule] for c in indep_cands
                    ],
                    "white_candidates_matched": moves_matched,
                    "rules_matched": rules_all_matched,
                    "black_replies_matched": replies_all_matched,
                    "successor_memories_matched": succ_mem_all_matched,
                    "all_matched": all_matched,
                    "mismatch_details": state_mismatches,
                }
                states_file.write(json.dumps(record) + "\n")
                total_records_written += 1
                if not all_matched:
                    mismatch_records_written += 1

    finally:
        states_file.close()

    dur = time.time() - start_time
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024

    is_complete_run = (
        root_limit is None and starts_examined == total_roots_available
    )

    summary = {
        "harness_sha256": harness_hash,
        "is_complete_run": is_complete_run,
        "starts_examined": starts_examined,
        "paired_states_examined": paired_states_examined,
        "white_candidate_sets_compared": white_candidate_sets_compared,
        "white_candidate_set_matches": white_candidate_set_matches,
        "white_candidate_set_mismatches": white_candidate_set_mismatches,
        "rule_matches": rule_matches,
        "rule_mismatches": rule_mismatches,
        "black_reply_sets_compared": black_reply_sets_compared,
        "black_reply_set_matches": black_reply_set_matches,
        "black_reply_set_mismatches": black_reply_set_mismatches,
        "successor_memories_compared": successor_memories_compared,
        "successor_memory_matches": successor_memory_matches,
        "successor_memory_mismatches": successor_memory_mismatches,
        "root_ls_compared": root_ls_compared,
        "root_ls_matches": root_ls_matches,
        "root_ls_mismatches": root_ls_mismatches,
        "mismatch_records_in_states_file": mismatch_records_written,
        "total_records_in_states_file": total_records_written,
        "mismatch_breakdown": mismatch_breakdown,
        "duration_seconds": round(dur, 2),
        "peak_rss_mb": round(peak_rss, 2),
        "run_command": (
            f"python3 {__file__} --author-graph {author_graph_path}"
            + (f" --per-start-results {per_start_path}" if per_start_path else "")
            + f" --summary-output {summary_out_path} --states-output"
            f" {states_out_path}"
            + (f" --limit {root_limit}" if root_limit else "")
            + (" --all-states" if output_all_states else "")
        ),
    }

    with open(summary_out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 80)
    print(
        f"COMPARISON FINISHED: Paired States: {paired_states_examined} in"
        f" {dur:.2f}s | RSS: {peak_rss:.2f} MB"
    )
    print(
        f"Starts: {starts_examined} | Move matches:"
        f" {white_candidate_set_matches} / {white_candidate_sets_compared}"
    )
    print(f"Rule matches: {rule_matches} | Rule mismatches: {rule_mismatches}")
    print(
        f"Black reply matches: {black_reply_set_matches} /"
        f" {black_reply_sets_compared}"
    )
    print(
        f"Successor memory matches: {successor_memory_matches} /"
        f" {successor_memories_compared}"
    )
    print(f"Root L(s) matches: {root_ls_matches} / {root_ls_compared}")
    print(f"Summary written to {summary_out_path}")
    print(f"States written to {states_out_path}")
    print("=" * 80)

    return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="KRK Paired-State Equivalence Comparator"
    )
    parser.add_argument(
        "--author-graph",
        default="/work/author-comparison/author-graph.tsv.gz",
        help="Path to author production graph TSV GZ",
    )
    parser.add_argument(
        "--per-start-results",
        default=(
            "/work/independent-results/full-corrected-v4/per-start.jsonl.gz"
        ),
        help="Path to independent per-start results JSONL GZ",
    )
    parser.add_argument(
        "--summary-output",
        default="/work/comparison-summary.json",
        help="Output JSON summary path",
    )
    parser.add_argument(
        "--states-output",
        default="/work/comparison-states.jsonl",
        help="Output JSONL states path",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of roots to compare (bounded run)",
    )
    parser.add_argument(
        "--all-states",
        action="store_true",
        help="Write all paired state records (default: mismatch-only)",
    )
    parser.add_argument(
        "--controls",
        action="store_true",
        help="Execute positive and negative test controls",
    )
    args = parser.parse_args()

    if args.controls:
        import comparison_controls

        sys.exit(comparison_controls.run_all_controls())

    run_comparison(
        author_graph_path=args.author_graph,
        per_start_path=args.per_start_results,
        summary_out_path=args.summary_output,
        states_out_path=args.states_output,
        root_limit=args.limit,
        output_all_states=args.all_states,
    )


if __name__ == "__main__":
    main()
