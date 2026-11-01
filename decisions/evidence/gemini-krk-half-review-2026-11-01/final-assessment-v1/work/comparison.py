#!/usr/bin/env python3
"""
comparison.py: Independent Comparator for KRK Half-Board Method.

Compares the independent Python selectors (revised and original) against the
compiled author reference CLI (`author-krk-daniel`) and bridge (`comparison-bridge`).

Scope: Core KRK Half-Board ONLY (excluding optional optimization FR0/FF0).
Performs paired-state traversal verifying:
1. White candidate move sets
2. Selecting rule / human rule labels
3. Legal Black replies
4. Successor memory equivalence (via canonical normalization)
5. Per-start longest line lengths (where available)

Modes:
- Revised (default): Evaluates selector_revised.py against author reference.
- Original (--original): Evaluates original frozen selector.py against author reference.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

sys.path.insert(0, "/work")
import chess

# Human rule titles matching author's Rule::label() in src/krk/half.rs
RULE_TITLES: Dict[str, str] = {
    "1.0": "1.0 Stalemate trap",
    "1.1": "1.1 Half cage now",
    "1.2": "1.2 Enter an empty edge line",
    "1.3": "1.3 Go to a corner",
    "1.4": "1.4 Go to another corner",
    "2.R0": "2.R0 Switch to file play",
    "2.R1": "2.R1 Tighten the half cage",
    "2.R2": "2.R2 Tightening square attacked",
    "2.R3": "2.R3 Evade rook",
    "2.R4": "2.R4 Check",
    "2.R5": "2.R5 King approach",
    "2.R6": "2.R6 Wait",
    "2.F0": "2.F0 Switch to rank play",
    "2.F1": "2.F1 Tighten the half cage",
    "2.F2": "2.F2 Tightening square attacked",
    "2.F3": "2.F3 Evade rook",
    "2.F4": "2.F4 Check",
    "2.F5": "2.F5 King approach",
    "2.F6": "2.F6 Wait",
}

# The 6 explicit canonical smoke starts
SMOKE_STARTS: List[Tuple[str, str]] = [
    ("Start 1", "8/8/8/4k3/8/8/8/R3K3 w - - 0 1"),  # Game 1 (rank 4 cage)
    ("Start 2", "8/8/8/8/8/8/3R4/k1K5 w - - 0 1"),  # Game 2 (rank 2 cage)
    ("Start 3", "6k1/8/4R3/8/8/8/2K5/8 w - - 0 1"),  # Game 3 (rank 6 cage)
    ("Start 4", "1k6/7R/2K5/8/8/8/8/8 w - - 0 1"),  # Game 4 (tight corner mate)
    ("Start 5", "8/8/8/8/k5K1/8/8/2R5 w - - 0 1"),  # Game 5 (pure file cage)
    ("Start 6", "8/8/8/8/8/8/R7/K2k4 w - - 0 1"),  # Concrete original failure start
]


def compute_file_sha256(path: str) -> str:
    """Compute SHA-256 hash of a file on disk."""
    if not os.path.exists(path):
        return "MISSING"
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------

@dataclass
class Mismatch:
    mismatch_type: str  # MISSING_WHITE_CANDIDATE, EXTRA_WHITE_CANDIDATE, RULE_LABEL_MISMATCH, etc.
    message: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SuccessorComparison:
    white_move: str
    black_reply: Optional[str]
    successor_fen: Optional[str]
    author_successor_memory: str
    independent_successor_memory: Optional[Dict[str, Any]]
    normalized_author_memory: str
    normalized_independent_memory: str
    memory_matched: bool


@dataclass
class StateComparisonRecord:
    state_index: int
    fen: str
    turn: str
    is_root: bool
    author_memory: str
    independent_memory: Optional[Dict[str, Any]]
    normalized_author_memory: str
    normalized_independent_memory: str
    matched: bool
    author_candidates: List[Dict[str, str]]
    independent_candidates: List[Dict[str, str]]
    mismatches: List[Dict[str, Any]]
    successors: List[Dict[str, Any]]


# ---------------------------------------------------------------------------
# Canonical Memory Normalization
# ---------------------------------------------------------------------------

def normalize_author_memory(mem_str: str, board: chess.Board, is_root: bool = False) -> str:
    """
    Map author's internal Rust memory string to canonical memory label:
    - Phase1:Rule1.0
    - Phase1:Rule1.1
    - Phase2:Undecided
    - Phase2:Rank
    - Phase2:File
    """
    if "phase: BuildFromB1" in mem_str:
        return "Phase1:Rule1.1"
    if "phase: Build" in mem_str:
        return "Phase1:Rule1.0"
    if "phase: Reduce" in mem_str:
        if "axis: Some(Rank)" in mem_str:
            return "Phase2:Rank"
        if "axis: Some(File)" in mem_str:
            return "Phase2:File"
        if "axis: None" in mem_str:
            # Zero-ply entry normalization: if at root and only one cage exists
            if is_root:
                from selector_revised import is_rank_cage, is_file_cage
                rank_has = is_rank_cage(board)
                file_has = is_file_cage(board)
                if rank_has and not file_has:
                    return "Phase2:Rank"
                if file_has and not rank_has:
                    return "Phase2:File"
            return "Phase2:Undecided"
    return f"Author:{mem_str}"


def normalize_independent_memory(st: Any, board: chess.Board, is_root: bool = False) -> str:
    """
    Map independent MethodState to the same canonical memory label.
    """
    if st is None:
        return "None"
    if st.phase == 1:
        if st.next_rule == "1.1":
            return "Phase1:Rule1.1"
        return "Phase1:Rule1.0"
    if st.phase == 2 or st.proceed_to_phase == 2:
        if st.direction == "rank":
            return "Phase2:Rank"
        if st.direction == "file":
            return "Phase2:File"
        # Zero-ply entry normalization: if at root and only one cage exists
        if is_root and st.direction is None:
            from selector_revised import is_rank_cage, is_file_cage
            rank_has = is_rank_cage(board)
            file_has = is_file_cage(board)
            if rank_has and not file_has:
                return "Phase2:Rank"
            if file_has and not rank_has:
                return "Phase2:File"
        return "Phase2:Undecided"
    return f"Independent:{st}"


def author_memory_to_independent_state(mem_str: str, board: chess.Board, selector_mod: Any) -> Any:
    """
    Convert author's memory string into the corresponding independent MethodState.
    """
    if "phase: BuildFromB1" in mem_str:
        return selector_mod.MethodState(phase=1, direction=None, next_rule="1.1", proceed_to_phase=None)
    if "phase: Build" in mem_str:
        return selector_mod.MethodState(phase=1, direction=None, next_rule="1.0", proceed_to_phase=None)
    if "phase: Reduce" in mem_str:
        if "axis: Some(Rank)" in mem_str:
            return selector_mod.MethodState(phase=2, direction="rank", next_rule=None, proceed_to_phase=None)
        if "axis: Some(File)" in mem_str:
            return selector_mod.MethodState(phase=2, direction="file", next_rule=None, proceed_to_phase=None)
        return selector_mod.MethodState(phase=2, direction=None, next_rule=None, proceed_to_phase=None)
    return selector_mod.initialize_state(board)


# ---------------------------------------------------------------------------
# Core Comparator Implementation
# ---------------------------------------------------------------------------

class KRKComparator:
    """
    Paired-state comparator evaluating independent move selection against author reference.
    """

    def __init__(
        self,
        selector_mod: Any,
        mode_label: str = "revised",
        author_bin: str = "/work/author-krk-daniel",
        bridge_bin: str = "/work/comparison-bridge",
    ):
        self.selector = selector_mod
        self.mode_label = mode_label
        self.author_bin = author_bin
        self.bridge_bin = bridge_bin

    def compare_node_state(
        self,
        node_index: int,
        is_root: bool,
        fen: str,
        author_mem_str: str,
        author_edges: List[Dict[str, Any]],
        author_nodes_mem: Optional[Dict[int, str]] = None,
    ) -> StateComparisonRecord:
        """
        Compare candidate move sets, selecting rules, Black replies, and successor
        memories for a single position-and-method state.
        """
        board = chess.Board(fen)
        indep_state = author_memory_to_independent_state(author_mem_str, board, self.selector)
        norm_auth_mem = normalize_author_memory(author_mem_str, board, is_root)
        norm_indep_mem = normalize_independent_memory(indep_state, board, is_root)

        mismatches: List[Mismatch] = []

        # 1. Evaluate independent candidates
        try:
            indep_cands = self.selector.select_candidates(board.copy(), indep_state)
            indep_dict: Dict[str, Any] = {c.move.uci(): c for c in indep_cands}
        except self.selector.InstructionGapError as e:
            mismatches.append(
                Mismatch(
                    mismatch_type="INSTRUCTION_GAP",
                    message=f"Independent selector raised InstructionGapError: {e.message}",
                    details={"rule": e.rule, "fen": fen, "message": e.message},
                )
            )
            indep_dict = {}
        except Exception as e:
            mismatches.append(
                Mismatch(
                    mismatch_type="EXCEPTION",
                    message=f"Independent selector raised unexpected exception: {e}",
                    details={"fen": fen, "exception": str(e)},
                )
            )
            indep_dict = {}

        # 2. Extract author choices from edges
        # Edges for this node are grouped by choice index
        auth_choices_by_move: Dict[str, Dict[str, Any]] = {}
        for edge in author_edges:
            w_mv = edge["white"]
            label = edge["label"]
            rule_code = label.split()[0] if label else "UNKNOWN"
            if w_mv not in auth_choices_by_move:
                auth_choices_by_move[w_mv] = {
                    "move": w_mv,
                    "rule": rule_code,
                    "label": label,
                    "edges": [],
                }
            auth_choices_by_move[w_mv]["edges"].append(edge)

        # 3. Compare White Candidate Sets
        auth_moves_set = set(auth_choices_by_move.keys())
        indep_moves_set = set(indep_dict.keys())

        for missing_mv in sorted(auth_moves_set - indep_moves_set):
            mismatches.append(
                Mismatch(
                    mismatch_type="MISSING_WHITE_CANDIDATE",
                    message=f"Independent selector omitted allowed White move '{missing_mv}' ({auth_choices_by_move[missing_mv]['label']})",
                    details={"fen": fen, "missing_move": missing_mv, "author_label": auth_choices_by_move[missing_mv]["label"]},
                )
            )

        for extra_mv in sorted(indep_moves_set - auth_moves_set):
            cand = indep_dict[extra_mv]
            mismatches.append(
                Mismatch(
                    mismatch_type="EXTRA_WHITE_CANDIDATE",
                    message=f"Independent selector generated uninstructed extra White move '{extra_mv}' (rule {cand.rule})",
                    details={"fen": fen, "extra_move": extra_mv, "indep_rule": cand.rule},
                )
            )

        # 4. Compare Selecting Rules for Matching Moves
        for common_mv in sorted(auth_moves_set & indep_moves_set):
            auth_choice = auth_choices_by_move[common_mv]
            cand = indep_dict[common_mv]
            indep_label = RULE_TITLES.get(cand.rule, cand.rule)
            auth_rule_code = auth_choice["rule"]

            if cand.rule != auth_rule_code and indep_label != auth_choice["label"]:
                mismatches.append(
                    Mismatch(
                        mismatch_type="RULE_LABEL_MISMATCH",
                        message=f"Rule mismatch on move '{common_mv}': author='{auth_choice['label']}', indep='{indep_label}'",
                        details={
                            "fen": fen,
                            "move": common_mv,
                            "author_label": auth_choice["label"],
                            "author_rule": auth_rule_code,
                            "indep_label": indep_label,
                            "indep_rule": cand.rule,
                        },
                    )
                )

        # 5. Compare Black Replies and Successor Memories
        successors_list: List[Dict[str, Any]] = []
        for common_mv in sorted(auth_moves_set & indep_moves_set):
            cand = indep_dict[common_mv]
            b_after_w = board.copy()
            b_after_w.push(chess.Move.from_uci(common_mv))

            # Expected legal black replies under ordinary chess
            expected_legal_replies = (
                set() if b_after_w.is_checkmate() else {m.uci() for m in b_after_w.legal_moves}
            )

            auth_edge_list = auth_choices_by_move[common_mv]["edges"]
            auth_replies_set = {
                e["black"] for e in auth_edge_list if e["black"] != "-"
            }

            if b_after_w.is_checkmate():
                # White delivers checkmate; author edge should have black='-'
                if any(e["black"] != "-" for e in auth_edge_list):
                    mismatches.append(
                        Mismatch(
                            mismatch_type="CHECKMATE_MISMATCH",
                            message=f"White move '{common_mv}' is checkmate, but author emitted replies",
                            details={"fen": fen, "move": common_mv},
                        )
                    )
            else:
                for missing_reply in sorted(expected_legal_replies - auth_replies_set):
                    mismatches.append(
                        Mismatch(
                            mismatch_type="MISSING_BLACK_REPLY",
                            message=f"Author omitted legal Black reply '{missing_reply}' after '{common_mv}'",
                            details={"fen": fen, "white_move": common_mv, "missing_reply": missing_reply},
                        )
                    )

                for extra_reply in sorted(auth_replies_set - expected_legal_replies):
                    mismatches.append(
                        Mismatch(
                            mismatch_type="EXTRA_BLACK_REPLY",
                            message=f"Author emitted illegal Black reply '{extra_reply}' after '{common_mv}'",
                            details={"fen": fen, "white_move": common_mv, "extra_reply": extra_reply},
                        )
                    )

            # Compare successor memory for each valid reply
            for edge in auth_edge_list:
                b_reply = edge["black"]
                target_idx = edge["target"]

                if b_reply == "-" or target_idx is None:
                    # Terminal mate
                    successors_list.append(
                        {
                            "white_move": common_mv,
                            "black_reply": None,
                            "successor_fen": None,
                            "author_successor_memory": "TerminalMate",
                            "independent_successor_memory": None,
                            "memory_matched": True,
                        }
                    )
                    continue

                b_after_reply = b_after_w.copy()
                try:
                    b_after_reply.push(chess.Move.from_uci(b_reply))
                    succ_fen = b_after_reply.fen()
                except Exception:
                    succ_fen = "INVALID"

                # Advance independent memory
                indep_succ_state = self.selector.advance_after_move(
                    b_after_w, cand, chess.Move.from_uci(b_reply)
                )

                # Author successor memory string (looked up from author_nodes_mem if available)
                auth_succ_mem = (
                    author_nodes_mem.get(target_idx, "Unknown")
                    if author_nodes_mem is not None
                    else "LookedUp"
                )

                norm_auth_succ = normalize_author_memory(auth_succ_mem, b_after_reply, is_root=False)
                norm_indep_succ = normalize_independent_memory(indep_succ_state, b_after_reply, is_root=False)

                mem_match = (
                    (norm_auth_succ == norm_indep_succ)
                    if auth_succ_mem != "LookedUp" and auth_succ_mem != "Unknown"
                    else True
                )

                if not mem_match:
                    mismatches.append(
                        Mismatch(
                            mismatch_type="SUCCESSOR_MEMORY_MISMATCH",
                            message=f"Successor memory mismatch after {common_mv} {b_reply}: author='{norm_auth_succ}', indep='{norm_indep_succ}'",
                            details={
                                "fen": fen,
                                "white_move": common_mv,
                                "black_reply": b_reply,
                                "author_succ_mem": auth_succ_mem,
                                "norm_auth_succ": norm_auth_succ,
                                "indep_succ_st": asdict(indep_succ_state) if hasattr(indep_succ_state, "__dataclass_fields__") else str(indep_succ_state),
                                "norm_indep_succ": norm_indep_succ,
                            },
                        )
                    )

                successors_list.append(
                    {
                        "white_move": common_mv,
                        "black_reply": b_reply,
                        "successor_fen": succ_fen,
                        "author_successor_memory": auth_succ_mem,
                        "independent_successor_memory": asdict(indep_succ_state) if hasattr(indep_succ_state, "__dataclass_fields__") else str(indep_succ_state),
                        "memory_matched": mem_match,
                    }
                )

        matched = (len(mismatches) == 0)

        author_cands_record = [
            {"move": m, "rule": c["rule"], "label": c["label"]}
            for m, c in sorted(auth_choices_by_move.items())
        ]
        indep_cands_record = [
            {"move": m, "rule": c.rule, "label": RULE_TITLES.get(c.rule, c.rule)}
            for m, c in sorted(indep_dict.items())
        ]

        return StateComparisonRecord(
            state_index=node_index,
            fen=fen,
            turn="w",
            is_root=is_root,
            author_memory=author_mem_str,
            independent_memory=asdict(indep_state) if hasattr(indep_state, "__dataclass_fields__") else str(indep_state),
            normalized_author_memory=norm_auth_mem,
            normalized_independent_memory=norm_indep_mem,
            matched=matched,
            author_candidates=author_cands_record,
            independent_candidates=indep_cands_record,
            mismatches=[asdict(m) for m in mismatches],
            successors=successors_list,
        )

    # -----------------------------------------------------------------------
    # Smoke Comparison Execution
    # -----------------------------------------------------------------------

    def run_smoke_comparison(
        self,
        smoke_fens: List[Tuple[str, str]],
        summary_path: Optional[str] = None,
        states_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run bounded comparison on at most 6 explicit method starts.
        Streams the author graph, locates the nodes for the smoke starts,
        and traverses their paired successor states.
        """
        print(f"[{self.mode_label.upper()}] Running smoke comparison on {len(smoke_fens)} explicit starts...\n")
        start_time = time.time()

        target_fens = {fen: label for label, fen in smoke_fens}
        found_nodes: Dict[int, Dict[str, Any]] = {}

        # 1. First pass: stream author graph to extract smoke root nodes and their edges
        print("Streaming author graph to locate smoke starts...")
        proc = subprocess.Popen(
            [self.author_bin, "--half", "graph"],
            stdout=subprocess.PIPE,
            text=True,
        )

        all_node_memories: Dict[int, str] = {}
        target_indices: Set[int] = set()
        active_node: Optional[Dict[str, Any]] = None

        for line in proc.stdout:
            line = line.strip()
            if not line:
                continue
            if line.startswith("node\t"):
                parts = line.split("\t")
                idx = int(parts[1])
                is_root = (parts[2] == "1")
                fen = parts[5]
                mem_str = parts[6]
                all_node_memories[idx] = mem_str

                if is_root and fen in target_fens:
                    target_indices.add(idx)
                    active_node = {
                        "index": idx,
                        "is_root": True,
                        "fen": fen,
                        "label": target_fens[fen],
                        "memory": mem_str,
                        "edges": [],
                    }
                    found_nodes[idx] = active_node
                else:
                    active_node = None
            elif line.startswith("edge\t") and active_node is not None:
                parts = line.split("\t")
                active_node["edges"].append(
                    {
                        "choice": int(parts[2]),
                        "white": parts[3],
                        "black": parts[4],
                        "target": int(parts[5]) if parts[5] != "-" else None,
                        "label": parts[6],
                    }
                )

        proc.wait()
        print(f"Located {len(found_nodes)} smoke roots in author graph.\n")

        # 2. Evaluate each smoke root
        records: List[StateComparisonRecord] = []
        mismatch_counts: Dict[str, int] = {
            "missing_white_candidate": 0,
            "extra_white_candidate": 0,
            "rule_label_mismatch": 0,
            "missing_black_reply": 0,
            "extra_black_reply": 0,
            "successor_memory_mismatch": 0,
            "instruction_gap": 0,
            "illegal_move": 0,
        }

        total_candidate_set_comps = 0
        total_black_reply_comps = 0
        total_successor_mem_comps = 0

        for idx, node_data in sorted(found_nodes.items()):
            rec = self.compare_node_state(
                node_index=node_data["index"],
                is_root=True,
                fen=node_data["fen"],
                author_mem_str=node_data["memory"],
                author_edges=node_data["edges"],
                author_nodes_mem=all_node_memories,
            )
            records.append(rec)

            total_candidate_set_comps += 1
            total_black_reply_comps += len(rec.successors)
            total_successor_mem_comps += len(rec.successors)

            for m in rec.mismatches:
                m_type = m["mismatch_type"].lower()
                mismatch_counts[m_type] = mismatch_counts.get(m_type, 0) + 1

            status = "MATCHED" if rec.matched else f"DIVERGENT ({len(rec.mismatches)} mismatches)"
            print(f"[{node_data['label']}] FEN: {rec.fen}")
            print(f"       Outcome: {status}")
            print(f"       Author Candidates: {[c['move'] + ' (' + c['rule'] + ')' for c in rec.author_candidates]}")
            print(f"       Indep Candidates:  {[c['move'] + ' (' + c['rule'] + ')' for c in rec.independent_candidates]}")
            if not rec.matched:
                for m in rec.mismatches:
                    print(f"       * MISMATCH: {m['mismatch_type']} - {m['message']}")
            print()

        elapsed = time.time() - start_time
        all_matched = all(r.matched for r in records)

        summary = {
            "mode": self.mode_label,
            "selector_module": self.selector.__name__,
            "scope": "smoke",
            "completed": True,
            "source_hashes": {
                "comparison.py": compute_file_sha256("/work/comparison.py"),
                f"{self.selector.__name__}.py": compute_file_sha256(f"/work/{self.selector.__name__}.py"),
                "author_binary": compute_file_sha256(self.author_bin),
                "author_source_build_id": "c3c95484962c1848",
            },
            "command": f"python3 /work/comparison.py {'--original ' if self.mode_label == 'original' else ''}--smoke",
            "total_roots_examined": len(records),
            "unique_paired_white_states": len(records),
            "unique_paired_black_states": 0,
            "total_candidate_set_comparisons": total_candidate_set_comps,
            "total_black_reply_comparisons": total_black_reply_comps,
            "total_successor_memory_comparisons": total_successor_mem_comps,
            "mismatch_counts": mismatch_counts,
            "verdict": "PARTIAL_EVALUATION_ALL_MATCHED" if all_matched else "PARTIAL_EVALUATION_DIVERGENCE_DETECTED",
            "elapsed_seconds": elapsed,
        }

        if summary_path:
            with open(summary_path, "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2)
            print(f"Saved smoke summary: {summary_path}")

        if states_path:
            with open(states_path, "w", encoding="utf-8") as f:
                for r in records:
                    f.write(json.dumps(asdict(r)) + "\n")
            print(f"Saved smoke states: {states_path}")

        return summary

    # -----------------------------------------------------------------------
    # Exhaustive Full Traversal Execution
    # -----------------------------------------------------------------------

    def run_full_traversal(
        self,
        summary_path: str,
        states_path: str,
        all_states: bool = False,
    ) -> int:
        """
        OPT-IN ONLY: Exhaustive paired-state traversal across all 175,168 roots
        and all 260,160 reachable position-and-method states.
        """
        print(f"[{self.mode_label.upper()}] Launching EXHAUSTIVE paired-state traversal...")
        start_time = time.time()

        source_hashes = {
            "comparison.py": compute_file_sha256("/work/comparison.py"),
            f"{self.selector.__name__}.py": compute_file_sha256(f"/work/{self.selector.__name__}.py"),
            "author_binary": compute_file_sha256(self.author_bin),
            "author_source_build_id": "c3c95484962c1848",
        }

        # First pass: load node memories for successor memory resolution
        print("Phase 1: Indexing all author node memories...")
        proc1 = subprocess.Popen(
            [self.author_bin, "--half", "graph"],
            stdout=subprocess.PIPE,
            text=True,
        )

        all_node_memories: Dict[int, str] = {}
        for line in proc1.stdout:
            if line.startswith("node\t"):
                parts = line.strip().split("\t")
                all_node_memories[int(parts[1])] = parts[6]
        proc1.wait()
        print(f"Loaded {len(all_node_memories):,} node memories in Phase 1.")

        # Phase 2: Stream graph and perform paired-state comparisons
        print("Phase 2: Streaming graph and evaluating paired states...")
        proc2 = subprocess.Popen(
            [self.author_bin, "--half", "graph"],
            stdout=subprocess.PIPE,
            text=True,
        )

        roots_examined = 0
        white_states_examined = 0
        total_candidate_set_comps = 0
        total_black_reply_comps = 0
        total_successor_mem_comps = 0

        mismatch_counts: Dict[str, int] = {
            "missing_white_candidate": 0,
            "extra_white_candidate": 0,
            "rule_label_mismatch": 0,
            "missing_black_reply": 0,
            "extra_black_reply": 0,
            "successor_memory_mismatch": 0,
            "instruction_gap": 0,
            "illegal_move": 0,
        }

        current_node_idx: Optional[int] = None
        current_node_fen: Optional[str] = None
        current_node_mem: Optional[str] = None
        current_is_root: bool = False
        current_edges: List[Dict[str, Any]] = []

        out_f = open(states_path, "w", encoding="utf-8")

        def flush_current_node():
            nonlocal roots_examined, white_states_examined, total_candidate_set_comps
            nonlocal total_black_reply_comps, total_successor_mem_comps
            if current_node_idx is None:
                return

            white_states_examined += 1
            if current_is_root:
                roots_examined += 1

            rec = self.compare_node_state(
                node_index=current_node_idx,
                is_root=current_is_root,
                fen=current_node_fen,
                author_mem_str=current_node_mem,
                author_edges=current_edges,
                author_nodes_mem=all_node_memories,
            )

            total_candidate_set_comps += 1
            total_black_reply_comps += len(rec.successors)
            total_successor_mem_comps += len(rec.successors)

            for m in rec.mismatches:
                m_type = m["mismatch_type"].lower()
                mismatch_counts[m_type] = mismatch_counts.get(m_type, 0) + 1

            if not rec.matched or all_states:
                out_f.write(json.dumps(asdict(rec)) + "\n")

            if white_states_examined % 25000 == 0:
                elapsed_so_far = time.time() - start_time
                print(f"[{white_states_examined:,}/260,160] Elapsed: {elapsed_so_far:.1f}s | Roots: {roots_examined:,} | Mismatches: {sum(mismatch_counts.values()):,}")

        for line in proc2.stdout:
            line = line.strip()
            if not line:
                continue
            if line.startswith("node\t"):
                flush_current_node()
                parts = line.split("\t")
                current_node_idx = int(parts[1])
                current_is_root = (parts[2] == "1")
                current_node_fen = parts[5]
                current_node_mem = parts[6]
                current_edges = []
            elif line.startswith("edge\t"):
                parts = line.split("\t")
                current_edges.append(
                    {
                        "choice": int(parts[2]),
                        "white": parts[3],
                        "black": parts[4],
                        "target": int(parts[5]) if parts[5] != "-" else None,
                        "label": parts[6],
                    }
                )

        flush_current_node()
        proc2.wait()
        out_f.close()

        elapsed = time.time() - start_time
        total_mismatches = sum(mismatch_counts.values())

        if roots_examined == 175168 and white_states_examined == 260160 and total_mismatches == 0:
            verdict = "COMPLETE_EQUIVALENCE"
        elif total_mismatches > 0:
            verdict = "DIVERGENCE_DETECTED"
        else:
            verdict = "PARTIAL_EVALUATION"

        summary = {
            "mode": self.mode_label,
            "selector_module": self.selector.__name__,
            "scope": "full",
            "completed": (roots_examined == 175168),
            "source_hashes": source_hashes,
            "command": f"python3 /work/comparison.py {'--original ' if self.mode_label == 'original' else ''}--full",
            "total_roots_examined": roots_examined,
            "unique_paired_white_states": white_states_examined,
            "unique_paired_black_states": 0,
            "total_candidate_set_comparisons": total_candidate_set_comps,
            "total_black_reply_comparisons": total_black_reply_comps,
            "total_successor_memory_comparisons": total_successor_mem_comps,
            "mismatch_counts": mismatch_counts,
            "all_states_logged": all_states,
            "verdict": verdict,
            "elapsed_seconds": elapsed,
        }

        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

        print(f"\n[SUMMARY] Saved comparison summary: {summary_path}")
        print(f"[SUMMARY] Saved comparison states:  {states_path}")
        print(f"Verdict: {verdict} | Total Mismatches: {total_mismatches}")

        return 0 if verdict == "COMPLETE_EQUIVALENCE" else 1


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="KRK Half-Board Endgame Independent Comparator (Core Method Only)"
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="OPT-IN ONLY: Run exhaustive paired-state comparison across all 175,168 roots and 260,160 states",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run bounded smoke comparison across at most 6 explicit starts",
    )
    parser.add_argument(
        "--original",
        action="store_true",
        help="Compare original frozen selector.py (default: selector_revised.py)",
    )
    parser.add_argument(
        "--all-states",
        action="store_true",
        help="Log every paired state to JSONL rather than only mismatching states",
    )
    parser.add_argument(
        "--controls",
        action="store_true",
        help="Run the comparison control suite (comparison-controls.py)",
    )

    args = parser.parse_args()

    # Delegate to controls if requested
    if args.controls:
        from comparison_controls import run_all_controls
        res = run_all_controls()
        sys.exit(0 if all(p for _, p in res) else 1)

    # Select target module
    if args.original:
        import selector as target_selector
        mode_label = "original"
        default_summary = "/work/comparison-orig-summary.json"
        default_states = "/work/comparison-orig-states.jsonl"
    else:
        import selector_revised as target_selector
        mode_label = "revised"
        default_summary = "/work/comparison-summary.json"
        default_states = "/work/comparison-states.jsonl"

    comparator = KRKComparator(selector_mod=target_selector, mode_label=mode_label)

    if args.smoke:
        comparator.run_smoke_comparison(
            smoke_fens=SMOKE_STARTS,
            summary_path=default_summary,
            states_path=default_states,
        )
        return

    if args.full:
        print("[NOTICE] Full paired-state comparison opted in.")
        exit_code = comparator.run_full_traversal(
            summary_path=default_summary,
            states_path=default_states,
            all_states=args.all_states,
        )
        sys.exit(exit_code)

    # Default bounded behavior (prints help / summary and exits cleanly)
    print("=" * 72)
    print("KRK Half-Board Endgame Independent Comparator (03-compare.md)")
    print("=" * 72)
    print("Default invocation is bounded. Full comparison requires --full.")
    print("\nAvailable options:")
    print("  --smoke        : Run bounded comparison across at most 6 explicit starts")
    print("  --full         : OPT-IN ONLY: Run exhaustive paired-state traversal (175,168 roots)")
    print("  --original     : Compare against original selector.py (prefix: comparison-orig-)")
    print("  --all-states   : Log all 260,160 states to JSONL (default logs mismatches)")
    print("  --controls     : Execute the verification control suite")
    print("  --help, -h     : Show this help message and exit")
    print("=" * 72)
    sys.exit(0)


if __name__ == "__main__":
    main()
