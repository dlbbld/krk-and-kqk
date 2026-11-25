#!/usr/bin/env python3
"""
Paired-State Equivalence Comparator v2: KRK Half-Board Method
=============================================================
Revised comparison engine incorporating coordinator review requirements:
1. Exact candidate variant matching (tracking both move UCI and successor behavioral memory).
2. Destination FEN validation (board placement AND turn 'w').
3. Destination node index bounds validation (to_node >= 0).
4. Exact regex-based author memory parsing.
5. Exact semantic timing mapping for PushReply / PushFinish / Trap sequences.
6. Non-pruning traversal (descendants continue even if rule or memory differs).
7. Strict build-identity runtime verification (requiring exact f22ca3c8c77ccf8d).
8. Full root-set correspondence (comparing all 175,168 legal starts against author roots).
9. Exact terminal outcome verification (author reply map == {'-': -1} on mate).
10. Detailed per-reply and per-candidate records in comparison-states.jsonl.

Keeps frozen krk.py, krk_v2.py, and krk_v3.py strictly unchanged.
"""

import argparse
from collections import deque
from dataclasses import dataclass, field
import gzip
import hashlib
import json
import os
import re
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

# ---------------------------------------------------------------------------
# Constants & Exact Regexes
# ---------------------------------------------------------------------------

EXPECTED_RUNTIME_ID = "f22ca3c8c77ccf8d"
RE_PHASE = re.compile(r"phase:\s*([A-Za-z]+)")
RE_AXIS = re.compile(r"axis:\s*(Some\((Rank|File)\)|None)")


def compute_file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def normalize_rule(rule_str: str) -> str:
    """
    Normalizes rule labels for secondary normalized comparison.
    Raw rule labels are always preserved and compared separately.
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


def parse_author_memory_exact(mem_str: str) -> Tuple[str, Optional[str]]:
    """
    Parses author memory string using exact token regex matching.
    Returns (phase_token, axis_token).
    """
    m_phase = RE_PHASE.search(mem_str)
    m_axis = RE_AXIS.search(mem_str)
    if not m_phase:
        raise ValueError(f"Malformed author memory string (no phase): {mem_str}")
    phase = m_phase.group(1)

    axis = None
    if m_axis:
        raw_axis = m_axis.group(1)
        if "Rank" in raw_axis:
            axis = "rank"
        elif "File" in raw_axis:
            axis = "file"
    return phase, axis


def are_memories_equivalent(
    auth_phase: str,
    auth_axis: Optional[str],
    indep_state: KRKState,
    board: chess.Board,
) -> Tuple[bool, str]:
    """
    Evaluates exact semantic equivalence between author memory and independent memory.
    Inspects phase, axis, direction, continuation_rule, manoeuvre_rule, and manoeuvre_step.
    """
    # Startup resolution when indep_state.phase is None (uninitialized start)
    eff_phase = indep_state.phase
    if eff_phase is None:
        if phase_0_entry(board):
            eff_phase = 0
        elif not has_half_cage(board):
            eff_phase = 1
        elif has_half_cage(board):
            eff_phase = 2

    # 1. Phase 0 (Trap / Stalemate prevention)
    if auth_phase in ("Trap", "TrapWait", "TrapMate"):
        if eff_phase != 0:
            return (
                False,
                f"Phase mismatch: author={auth_phase} vs independent={eff_phase}",
            )
        if indep_state.manoeuvre_rule not in (None, "0.1", "0.2"):
            return (
                False,
                f"Invalid manoeuvre_rule in Phase 0: {indep_state.manoeuvre_rule}",
            )

        if auth_phase == "Trap":
            if indep_state.manoeuvre_step not in (None, 1):
                return (
                    False,
                    f"Trap step mismatch: expected 1, got {indep_state.manoeuvre_step}",
                )
            return True, ""
        elif auth_phase == "TrapWait":
            if indep_state.manoeuvre_step != 2:
                return (
                    False,
                    f"TrapWait step mismatch: expected 2, got {indep_state.manoeuvre_step}",
                )
            return True, ""
        elif auth_phase == "TrapMate":
            if indep_state.manoeuvre_step != 3:
                return (
                    False,
                    f"TrapMate step mismatch: expected 3, got {indep_state.manoeuvre_step}",
                )
            return True, ""

    # 2. Phase 1 (Build a Half Cage)
    if auth_phase == "Build":
        if eff_phase != 1:
            return (
                False,
                f"Phase mismatch: author=Build vs independent={eff_phase}",
            )
        if indep_state.direction is not None:
            return (
                False,
                f"Build direction must be None, got {indep_state.direction}",
            )
        if (
            indep_state.manoeuvre_rule is not None
            or indep_state.manoeuvre_step is not None
        ):
            return False, "Build phase cannot have active manoeuvre"
        if indep_state.continuation_rule not in (None, "1.1"):
            return (
                False,
                f"Build invalid continuation: {indep_state.continuation_rule}",
            )
        return True, ""

    # 3. Phase 2 (Reduce: Shrink Half Cage and Mate)
    if auth_phase == "Reduce":
        if eff_phase != 2:
            return (
                False,
                f"Phase mismatch: author=Reduce vs independent={eff_phase}",
            )
        if (
            indep_state.manoeuvre_rule is not None
            or indep_state.manoeuvre_step is not None
        ):
            return False, "Reduce phase cannot have active manoeuvre"
        if indep_state.continuation_rule not in (None, "2.R1", "2.F1"):
            return (
                False,
                f"Reduce invalid continuation: {indep_state.continuation_rule}",
            )

        eff_dir = indep_state.direction
        if eff_dir is None and indep_state.phase is None:
            # Startup direction resolution if state was completely uninitialized
            r = rank_cage(board) is not None
            f = file_cage(board) is not None
            if r and not f:
                eff_dir = "rank"
            elif f and not r:
                eff_dir = "file"
            elif r and f:
                eff_dir = None

        if eff_dir != auth_axis:
            return (
                False,
                f"Direction mismatch: author axis={auth_axis} vs independent direction={eff_dir}",
            )
        return True, ""

    # 4. Phase 2 PushReply (Manoeuvre 2.R5/2.F5 Step 1: waiting for reply to check)
    if auth_phase == "PushReply":
        if eff_phase != 2:
            return (
                False,
                f"Phase mismatch: author=PushReply vs independent={eff_phase}",
            )
        if indep_state.direction != auth_axis:
            return (
                False,
                f"Direction mismatch in PushReply: author={auth_axis} vs indep={indep_state.direction}",
            )

        # Check whether Black retreated into the cage or refused
        axis_cage = (
            rank_cage(board) if auth_axis == "rank" else file_cage(board)
        )
        if axis_cage is not None:
            # Black retreated onto cage -> resumes 2.R1 / 2.F1
            expected_cont = "2.R1" if auth_axis == "rank" else "2.F1"
            if indep_state.continuation_rule != expected_cont:
                return (
                    False,
                    f"PushReply retreat continuation mismatch: expected {expected_cont},"
                    f" got {indep_state.continuation_rule}",
                )
            return True, ""
        else:
            # Black refused cage -> active refusal manoeuvre step 1
            expected_man = (
                "2.R5_manoeuvre" if auth_axis == "rank" else "2.F5_manoeuvre"
            )
            if (
                indep_state.manoeuvre_rule != expected_man
                or indep_state.manoeuvre_step != 1
            ):
                return (
                    False,
                    f"PushReply refusal manoeuvre mismatch: expected {expected_man} step 1,"
                    f" got {indep_state.manoeuvre_rule} step {indep_state.manoeuvre_step}",
                )
            return True, ""

    # 5. Phase 2 PushFinish (Manoeuvre 2.R5/2.F5 Step 2: waiting for reply to waiting move)
    if auth_phase == "PushFinish":
        if eff_phase != 2:
            return (
                False,
                f"Phase mismatch: author=PushFinish vs independent={eff_phase}",
            )
        if indep_state.direction != auth_axis:
            return (
                False,
                f"Direction mismatch in PushFinish: author={auth_axis} vs indep={indep_state.direction}",
            )
        expected_man = (
            "2.R5_manoeuvre" if auth_axis == "rank" else "2.F5_manoeuvre"
        )
        if (
            indep_state.manoeuvre_rule != expected_man
            or indep_state.manoeuvre_step != 2
        ):
            return (
                False,
                f"PushFinish manoeuvre mismatch: expected {expected_man} step 2,"
                f" got {indep_state.manoeuvre_rule} step {indep_state.manoeuvre_step}",
            )
        return True, ""

    return False, f"Unhandled author phase: {auth_phase}"


# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------


@dataclass
class AuthorNode:
    id: int
    fen: str
    raw_memory: str
    phase: str
    axis: Optional[str]
    length: int
    is_root: bool


@dataclass
class AuthorCandidate:
    candidate_idx: int
    white_move: str
    raw_rule: str
    normalized_rule: str
    replies: Dict[str, int]  # black_reply_uci -> to_node_id (-1 for mate)


class AuthorGraph:
    """Encapsulates the author's production state graph."""

    def __init__(self, tsv_gz_path: str, max_nodes: Optional[int] = None):
        self.path = tsv_gz_path
        self.source_runtime: Optional[str] = None
        self.method_name: Optional[str] = None

        self.nodes: List[AuthorNode] = []
        self.edges: List[Dict[int, AuthorCandidate]] = []
        self._load(max_nodes)

    def _load(self, max_nodes: Optional[int]):
        t0 = time.time()
        with gzip.open(self.path, "rt", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                parts = line.strip().split("\t")
                if not parts:
                    continue
                tag = parts[0]
                if tag == "source":
                    self.source_runtime = parts[1]
                elif tag == "method":
                    self.method_name = parts[1]
                elif tag == "node":
                    nid = int(parts[1])
                    if max_nodes is not None and nid >= max_nodes:
                        break
                    is_root = int(parts[2]) == 1
                    length = int(parts[4])
                    fen = parts[5]
                    mem_str = parts[6]
                    p, a = parse_author_memory_exact(mem_str)
                    node = AuthorNode(
                        id=nid,
                        fen=fen,
                        raw_memory=mem_str,
                        phase=p,
                        axis=a,
                        length=length,
                        is_root=is_root,
                    )
                    self.nodes.append(node)
                    self.edges.append({})
                elif tag == "edge":
                    nid = int(parts[1])
                    if max_nodes is not None and nid >= max_nodes:
                        continue
                    c_idx = int(parts[2])
                    w_move = parts[3]
                    b_reply = parts[4]
                    to_node = -1 if parts[5] == "-" else int(parts[5])
                    raw_rule = parts[6]

                    if c_idx not in self.edges[nid]:
                        self.edges[nid][c_idx] = AuthorCandidate(
                            candidate_idx=c_idx,
                            white_move=w_move,
                            raw_rule=raw_rule,
                            normalized_rule=normalize_rule(raw_rule),
                            replies={},
                        )
                    self.edges[nid][c_idx].replies[b_reply] = to_node

        dur = time.time() - t0
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        print(
            f"Loaded {len(self.nodes)} author nodes and their edges in {dur:.2f}s."
            f" RSS: {rss:.2f} MB"
        )


# ---------------------------------------------------------------------------
# Legal Root Generation & Root-Set Correspondence
# ---------------------------------------------------------------------------


def generate_all_legal_krk_roots() -> Set[str]:
    """Generates all 175,168 canonical legal KRK starting positions with White to move."""
    legal_fens = set()
    for wk in chess.SQUARES:
        for wr in chess.SQUARES:
            if wr == wk:
                continue
            for bk in chess.SQUARES:
                if bk == wk or bk == wr:
                    continue
                if chess.square_distance(wk, bk) <= 1:
                    continue
                b = chess.Board(None)
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if b.is_valid():
                    legal_fens.add(b.fen())
    return legal_fens


def verify_root_correspondence(
    author_graph: AuthorGraph,
    indep_root_ls: Dict[str, int],
    states_file: Any,
) -> Dict[str, Any]:
    """
    Validates complete root correspondence:
    1. Independent generation vs author roots.
    2. No missing, extra, or duplicate roots.
    3. Exact correspondence of per-start longest line L(s) across all roots.
    """
    print("Verifying full root-set correspondence across all starts...")
    legal_roots = generate_all_legal_krk_roots()
    total_canonical = len(legal_roots)
    assert (
        total_canonical == 175168
    ), f"Expected 175,168 legal roots, generated {total_canonical}"

    author_roots: Dict[str, AuthorNode] = {}
    author_duplicate_roots: List[str] = []

    for node in author_graph.nodes:
        if node.is_root:
            if node.fen in author_roots:
                author_duplicate_roots.append(node.fen)
            else:
                author_roots[node.fen] = node

    missing_in_author = [f for f in legal_roots if f not in author_roots]
    extra_in_author = [f for f in author_roots if f not in legal_roots]

    root_ls_compared = 0
    root_ls_matches = 0
    root_ls_mismatches = 0
    missing_indep_results = 0

    for fen, node in author_roots.items():
        if fen not in indep_root_ls:
            missing_indep_results += 1
            if states_file:
                record = {
                    "record_type": "root_mismatch",
                    "author_node_id": node.id,
                    "fen": fen,
                    "author_length": node.length,
                    "independent_length": None,
                    "mismatch_reason": "Missing independent measurement result",
                }
                states_file.write(json.dumps(record) + "\n")
        else:
            root_ls_compared += 1
            indep_l = indep_root_ls[fen]
            if indep_l == node.length:
                root_ls_matches += 1
            else:
                root_ls_mismatches += 1
                if states_file:
                    record = {
                        "record_type": "root_mismatch",
                        "author_node_id": node.id,
                        "fen": fen,
                        "author_length": node.length,
                        "independent_length": indep_l,
                        "mismatch_reason": f"L(s) mismatch: author={node.length} vs independent={indep_l}",
                    }
                    states_file.write(json.dumps(record) + "\n")

    return {
        "canonical_legal_roots": total_canonical,
        "author_roots_count": len(author_roots),
        "author_duplicate_roots": len(author_duplicate_roots),
        "missing_in_author": len(missing_in_author),
        "extra_in_author": len(extra_in_author),
        "root_ls_compared": root_ls_compared,
        "root_ls_matches": root_ls_matches,
        "root_ls_mismatches": root_ls_mismatches,
        "missing_indep_results": missing_indep_results,
    }


# ---------------------------------------------------------------------------
# Paired-State Comparison Core
# ---------------------------------------------------------------------------


def compare_paired_state(
    author_node: AuthorNode,
    author_candidates: Dict[int, AuthorCandidate],
    indep_state: KRKState,
    all_author_nodes: List[AuthorNode],
) -> Dict[str, Any]:
    """
    Compares a single paired state between author node and independent state.
    Matches candidate variants by move UCI and successor behavioral memory.
    Validates destination FEN and node bounds.
    """
    fen = author_node.fen
    board = chess.Board(fen)

    indep_choices: List[CandidateChoice] = select_all_candidates(
        board, indep_state
    )

    # 1. Candidate Variant Matching
    # An author candidate is matched to an independent candidate with the same move UCI
    # whose successor state matches the author's destination nodes.
    auth_cands_list = list(author_candidates.values())
    unmatched_auth_indices = set(range(len(auth_cands_list)))
    unmatched_indep_indices = set(range(len(indep_choices)))

    matched_pairs: List[Tuple[AuthorCandidate, CandidateChoice]] = []
    variant_details: List[Dict[str, Any]] = []

    mismatches: List[str] = []

    for a_idx, a_cand in enumerate(auth_cands_list):
        w_uci = a_cand.white_move
        # Find compatible independent candidate
        found_i_idx = None
        for i_idx in list(unmatched_indep_indices):
            i_cand = indep_choices[i_idx]
            if i_cand.move.uci() != w_uci:
                continue

            # Check if successor memory is compatible across replies
            b_after = board.copy()
            b_after.push(i_cand.move)
            if b_after.is_checkmate():
                # Mate move: compatible
                found_i_idx = i_idx
                break

            # Non-terminal: test sample reply
            legal_reps = [m.uci() for m in b_after.legal_moves]
            shared_reps = [r for r in legal_reps if r in a_cand.replies]
            if not shared_reps:
                found_i_idx = i_idx
                break

            # Test first reply memory equivalence
            sample_rep = shared_reps[0]
            to_n = a_cand.replies[sample_rep]
            if 0 <= to_n < len(all_author_nodes):
                b_next = b_after.copy()
                b_next.push(chess.Move.from_uci(sample_rep))
                next_s = update_state_after_black_reply(
                    b_next, i_cand.next_state
                )
                equiv, _ = are_memories_equivalent(
                    all_author_nodes[to_n].phase,
                    all_author_nodes[to_n].axis,
                    next_s,
                    b_next,
                )
                if equiv:
                    found_i_idx = i_idx
                    break

        if found_i_idx is not None:
            matched_pairs.append((a_cand, indep_choices[found_i_idx]))
            unmatched_auth_indices.remove(a_idx)
            unmatched_indep_indices.remove(found_i_idx)

    # Missing or extra candidate variants
    missing_candidate_variants = len(unmatched_auth_indices)
    extra_candidate_variants = len(unmatched_indep_indices)

    if missing_candidate_variants > 0:
        for idx in unmatched_auth_indices:
            mismatches.append(
                f"Missing candidate variant: move={auth_cands_list[idx].white_move}"
                f" rule={auth_cands_list[idx].raw_rule}"
            )
    if extra_candidate_variants > 0:
        for idx in unmatched_indep_indices:
            mismatches.append(
                f"Extra candidate variant: move={indep_choices[idx].move.uci()}"
                f" rule={indep_choices[idx].rule}"
            )

    # 2. Rule and Destination Validation for Matched Pairs
    raw_rule_matches = 0
    raw_rule_mismatches = 0
    norm_rule_matches = 0
    norm_rule_mismatches = 0

    terminal_outcomes_compared = 0
    terminal_outcomes_matches = 0
    terminal_outcomes_mismatches = 0
    stalemate_mismatches = 0

    black_replies_individual_compared = 0
    black_replies_individual_matches = 0
    black_replies_individual_mismatches = 0

    destination_fen_mismatches = 0
    destination_bounds_mismatches = 0
    successor_memory_matches = 0
    successor_memory_mismatches = 0

    candidate_records: List[Dict[str, Any]] = []

    for a_cand, i_cand in matched_pairs:
        # Rules
        is_raw_match = (a_cand.raw_rule == i_cand.rule)
        is_norm_match = (a_cand.normalized_rule == normalize_rule(i_cand.rule))

        if is_raw_match:
            raw_rule_matches += 1
        else:
            raw_rule_mismatches += 1

        if is_norm_match:
            norm_rule_matches += 1
        else:
            norm_rule_mismatches += 1
            mismatches.append(
                f"Rule number mismatch on {a_cand.white_move}: author='{a_cand.raw_rule}'"
                f" vs independent='{i_cand.rule}'"
            )

        b_after = board.copy()
        b_after.push(i_cand.move)

        is_mate = b_after.is_checkmate()
        is_stale = b_after.is_stalemate()

        if is_stale:
            stalemate_mismatches += 1
            mismatches.append(
                f"Stalemate delivered on move {a_cand.white_move}!"
            )

        cand_rec: Dict[str, Any] = {
            "candidate_idx": a_cand.candidate_idx,
            "white_move": a_cand.white_move,
            "author_raw_rule": a_cand.raw_rule,
            "author_normalized_rule": a_cand.normalized_rule,
            "indep_rule": i_cand.rule,
            "raw_rule_matched": is_raw_match,
            "norm_rule_matched": is_norm_match,
            "is_terminal": is_mate,
            "black_replies": [],
        }

        # Terminal mate check
        if is_mate:
            terminal_outcomes_compared += 1
            # Exact author terminal requirement: entire reply map must be {'-': -1}
            if a_cand.replies == {"-": -1}:
                terminal_outcomes_matches += 1
            else:
                terminal_outcomes_mismatches += 1
                mismatches.append(
                    f"Mating move {a_cand.white_move} has invalid author reply map: {a_cand.replies}"
                )

        else:
            # Non-terminal move: premature terminal check in author
            if "-" in a_cand.replies:
                terminal_outcomes_mismatches += 1
                mismatches.append(
                    f"Non-mating move {a_cand.white_move} has terminal '-' in author replies"
                )

            # Compare Black replies
            auth_reps = set(a_cand.replies.keys())
            indep_reps = set(m.uci() for m in b_after.legal_moves)

            missing_reps = auth_reps - indep_reps
            extra_reps = indep_reps - auth_reps

            if missing_reps:
                black_replies_individual_mismatches += len(missing_reps)
                mismatches.append(
                    f"Omitted Black replies on {a_cand.white_move}: {sorted(list(missing_reps))}"
                )
            if extra_reps:
                black_replies_individual_mismatches += len(extra_reps)
                mismatches.append(
                    f"Extra Black replies on {a_cand.white_move}: {sorted(list(extra_reps))}"
                )

            # Check each shared Black reply
            common_reps = sorted(list(auth_reps & indep_reps))
            for rep_uci in common_reps:
                black_replies_individual_compared += 1
                to_node = a_cand.replies[rep_uci]

                b_next = b_after.copy()
                b_next.push(chess.Move.from_uci(rep_uci))
                expected_fen = b_next.fen()

                rep_info: Dict[str, Any] = {
                    "black_reply": rep_uci,
                    "to_node": to_node,
                    "expected_fen": expected_fen,
                    "dest_fen_matched": False,
                    "dest_memory_matched": False,
                }

                # Check destination bounds
                if to_node < 0 or to_node >= len(all_author_nodes):
                    destination_bounds_mismatches += 1
                    mismatches.append(
                        f"Reply {rep_uci} destination index out of bounds: {to_node}"
                    )
                    cand_rec["black_replies"].append(rep_info)
                    continue

                dest_node = all_author_nodes[to_node]
                rep_info["author_dest_fen"] = dest_node.fen
                rep_info["author_dest_memory"] = dest_node.raw_memory

                # Check destination FEN: placement and turn 'w'
                dest_board = chess.Board(dest_node.fen)
                placement_matched = (
                    dest_board.board_fen() == b_next.board_fen()
                )
                turn_matched = dest_board.turn == chess.WHITE

                if placement_matched and turn_matched:
                    rep_info["dest_fen_matched"] = True
                else:
                    destination_fen_mismatches += 1
                    mismatches.append(
                        f"Successor FEN mismatch after {a_cand.white_move} {rep_uci} ->"
                        f" node {to_node}: author='{dest_node.fen}' vs expected='{expected_fen}'"
                    )

                # Check successor memory equivalence
                next_s = update_state_after_black_reply(
                    b_next, i_cand.next_state
                )
                rep_info["indep_dest_memory"] = str(next_s)

                mem_equiv, mem_reason = are_memories_equivalent(
                    dest_node.phase, dest_node.axis, next_s, b_next
                )
                if mem_equiv:
                    successor_memory_matches += 1
                    rep_info["dest_memory_matched"] = True
                    black_replies_individual_matches += 1
                else:
                    successor_memory_mismatches += 1
                    mismatches.append(
                        f"Successor memory mismatch after {a_cand.white_move} {rep_uci} ->"
                        f" node {to_node}: {mem_reason}"
                    )

                cand_rec["black_replies"].append(rep_info)

        candidate_records.append(cand_rec)

    all_matched = (
        missing_candidate_variants == 0
        and extra_candidate_variants == 0
        and norm_rule_mismatches == 0
        and terminal_outcomes_mismatches == 0
        and stalemate_mismatches == 0
        and destination_fen_mismatches == 0
        and destination_bounds_mismatches == 0
        and successor_memory_mismatches == 0
        and black_replies_individual_mismatches == 0
    )

    return {
        "all_matched": all_matched,
        "mismatches": mismatches,
        "missing_candidate_variants": missing_candidate_variants,
        "extra_candidate_variants": extra_candidate_variants,
        "raw_rule_matches": raw_rule_matches,
        "raw_rule_mismatches": raw_rule_mismatches,
        "norm_rule_matches": norm_rule_matches,
        "norm_rule_mismatches": norm_rule_mismatches,
        "terminal_outcomes_compared": terminal_outcomes_compared,
        "terminal_outcomes_matches": terminal_outcomes_matches,
        "terminal_outcomes_mismatches": terminal_outcomes_mismatches,
        "stalemate_mismatches": stalemate_mismatches,
        "black_replies_individual_compared": black_replies_individual_compared,
        "black_replies_individual_matches": black_replies_individual_matches,
        "black_replies_individual_mismatches": black_replies_individual_mismatches,
        "destination_fen_mismatches": destination_fen_mismatches,
        "destination_bounds_mismatches": destination_bounds_mismatches,
        "successor_memory_matches": successor_memory_matches,
        "successor_memory_mismatches": successor_memory_mismatches,
        "matched_pairs": matched_pairs,
        "candidate_records": candidate_records,
    }


# ---------------------------------------------------------------------------
# Full Traversal Runner v2
# ---------------------------------------------------------------------------


def run_comparison_v2(
    author_graph_path: str,
    per_start_path: Optional[str],
    summary_out_path: str,
    states_out_path: str,
    root_limit: Optional[int] = None,
    output_all_states: bool = False,
) -> Dict[str, Any]:
    """Executes revised full paired-state comparison traversal."""
    harness_hash = compute_file_sha256(__file__)
    start_time = time.time()

    # 1. Load Author Graph
    author_graph = AuthorGraph(author_graph_path)

    # 2. Strict Build Identity Verification
    build_id_path = os.path.join(
        os.path.dirname(author_graph_path), "build-identity.json"
    )
    build_id_data = {}
    if os.path.exists(build_id_path):
        with open(build_id_path, "r", encoding="utf-8") as f:
            build_id_data = json.load(f)
        if "runtime" not in build_id_data:
            raise ValueError(
                "build-identity.json is missing required 'runtime' key!"
            )
        if build_id_data["runtime"] != EXPECTED_RUNTIME_ID:
            raise ValueError(
                f"build-identity runtime mismatch: {build_id_data['runtime']} !="
                f" {EXPECTED_RUNTIME_ID}"
            )
        if author_graph.source_runtime != EXPECTED_RUNTIME_ID:
            raise ValueError(
                f"Author graph source header mismatch:"
                f" {author_graph.source_runtime} != {EXPECTED_RUNTIME_ID}"
            )
        print(
            f"Strict build identity verified: runtime {EXPECTED_RUNTIME_ID} matches exactly."
        )
    else:
        raise FileNotFoundError(
            f"Required build-identity.json not found at {build_id_path}"
        )

    # 3. Load Independent Results if present
    indep_root_ls: Dict[str, int] = {}
    per_start_hash = None
    if per_start_path and os.path.exists(per_start_path):
        per_start_hash = compute_file_sha256(per_start_path)
        print(f"Loading independent per-start results from {per_start_path}...")
        t_load = time.time()
        with gzip.open(per_start_path, "rt", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                indep_root_ls[rec["start_fen"]] = rec["longest_line"]
        print(
            f"Loaded {len(indep_root_ls)} results in {time.time() - t_load:.2f}s."
        )

    states_file = open(states_out_path, "w", encoding="utf-8")
    mismatch_records_count = 0
    total_records_count = 0

    # 4. Root Correspondence Check
    root_corr = verify_root_correspondence(
        author_graph, indep_root_ls, states_file
    )
    print(
        f"Root check: {root_corr['root_ls_matches']} /"
        f" {root_corr['root_ls_compared']} L(s) matches."
    )

    # 5. Traversal Initialization
    author_roots = [n for n in author_graph.nodes if n.is_root]
    roots_to_run = (
        author_roots
        if root_limit is None
        else author_roots[: min(root_limit, len(author_roots))]
    )

    print(
        f"Beginning paired-state comparison across {len(roots_to_run)} roots..."
    )

    starts_examined = len(roots_to_run)
    paired_states_expanded = 0
    unique_author_nodes_visited: Set[int] = set()

    total_missing_candidate_variants = 0
    total_extra_candidate_variants = 0
    total_raw_rule_matches = 0
    total_raw_rule_mismatches = 0
    total_norm_rule_matches = 0
    total_norm_rule_mismatches = 0

    total_terminal_compared = 0
    total_terminal_matches = 0
    total_terminal_mismatches = 0
    total_stalemate_mismatches = 0

    total_black_replies_compared = 0
    total_black_replies_matches = 0
    total_black_replies_mismatches = 0

    total_destination_fen_mismatches = 0
    total_destination_bounds_mismatches = 0
    total_successor_memory_matches = 0
    total_successor_memory_mismatches = 0

    mismatch_breakdown: Dict[str, int] = {
        "missing_candidate_variants": 0,
        "extra_candidate_variants": 0,
        "raw_rule_mismatches": 0,
        "norm_rule_mismatches": 0,
        "terminal_mismatches": 0,
        "stalemate_mismatches": 0,
        "black_reply_mismatches": 0,
        "destination_fen_mismatches": 0,
        "destination_bounds_mismatches": 0,
        "successor_memory_mismatches": 0,
        "root_ls_mismatches": root_corr["root_ls_mismatches"],
    }

    queue: deque = deque()
    visited_keys: Set[
        Tuple[
            int,
            Optional[int],
            Optional[str],
            Optional[str],
            Optional[str],
            Optional[int],
        ]
    ] = set()

    for root_node in roots_to_run:
        initial_state = KRKState()
        queue.append((root_node.id, initial_state))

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
            if st_key in visited_keys:
                continue
            visited_keys.add(st_key)
            paired_states_expanded += 1
            unique_author_nodes_visited.add(u)

            if paired_states_expanded % 50000 == 0:
                rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
                print(
                    f"  [Progress] Expanded {paired_states_expanded} paired states,"
                    f" queue: {len(queue)}, unique author nodes: {len(unique_author_nodes_visited)},"
                    f" RSS: {rss:.2f} MB"
                )

            author_node = author_graph.nodes[u]
            author_cands = author_graph.edges[u]

            res = compare_paired_state(
                author_node, author_cands, s, author_graph.nodes
            )

            # Accumulate metrics
            total_missing_candidate_variants += res["missing_candidate_variants"]
            total_extra_candidate_variants += res["extra_candidate_variants"]
            total_raw_rule_matches += res["raw_rule_matches"]
            total_raw_rule_mismatches += res["raw_rule_mismatches"]
            total_norm_rule_matches += res["norm_rule_matches"]
            total_norm_rule_mismatches += res["norm_rule_mismatches"]

            total_terminal_compared += res["terminal_outcomes_compared"]
            total_terminal_matches += res["terminal_outcomes_matches"]
            total_terminal_mismatches += res["terminal_outcomes_mismatches"]
            total_stalemate_mismatches += res["stalemate_mismatches"]

            total_black_replies_compared += res[
                "black_replies_individual_compared"
            ]
            total_black_replies_matches += res[
                "black_replies_individual_matches"
            ]
            total_black_replies_mismatches += res[
                "black_replies_individual_mismatches"
            ]

            total_destination_fen_mismatches += res["destination_fen_mismatches"]
            total_destination_bounds_mismatches += res[
                "destination_bounds_mismatches"
            ]
            total_successor_memory_matches += res["successor_memory_matches"]
            total_successor_memory_mismatches += res[
                "successor_memory_mismatches"
            ]

            mismatch_breakdown["missing_candidate_variants"] += res[
                "missing_candidate_variants"
            ]
            mismatch_breakdown["extra_candidate_variants"] += res[
                "extra_candidate_variants"
            ]
            mismatch_breakdown["raw_rule_mismatches"] += res[
                "raw_rule_mismatches"
            ]
            mismatch_breakdown["norm_rule_mismatches"] += res[
                "norm_rule_mismatches"
            ]
            mismatch_breakdown["terminal_mismatches"] += res[
                "terminal_outcomes_mismatches"
            ]
            mismatch_breakdown["stalemate_mismatches"] += res[
                "stalemate_mismatches"
            ]
            mismatch_breakdown["black_reply_mismatches"] += res[
                "black_replies_individual_mismatches"
            ]
            mismatch_breakdown["destination_fen_mismatches"] += res[
                "destination_fen_mismatches"
            ]
            mismatch_breakdown["destination_bounds_mismatches"] += res[
                "destination_bounds_mismatches"
            ]
            mismatch_breakdown["successor_memory_mismatches"] += res[
                "successor_memory_mismatches"
            ]

            # Write record if requested or if any mismatch occurred
            if output_all_states or not res["all_matched"]:
                state_record = {
                    "record_type": "paired_state",
                    "author_node_id": u,
                    "fen": author_node.fen,
                    "side_to_move": "w",
                    "author_raw_memory": author_node.raw_memory,
                    "independent_raw_memory": str(s),
                    "candidates": res["candidate_records"],
                    "all_matched": res["all_matched"],
                    "mismatches": res["mismatches"],
                }
                states_file.write(json.dumps(state_record) + "\n")
                total_records_count += 1
                if not res["all_matched"]:
                    mismatch_records_count += 1

            # Non-pruning traversal: enqueue every valid destination node
            # even if rule or memory differed!
            for a_cand, i_cand in res["matched_pairs"]:
                b_curr = chess.Board(author_node.fen)
                b_curr.push(i_cand.move)
                if b_curr.is_checkmate():
                    continue

                for rep_uci, to_node in a_cand.replies.items():
                    if 0 <= to_node < len(author_graph.nodes):
                        b_next = b_curr.copy()
                        b_next.push(chess.Move.from_uci(rep_uci))
                        next_s = update_state_after_black_reply(
                            b_next, i_cand.next_state
                        )
                        next_key = (
                            to_node,
                            next_s.phase,
                            next_s.direction,
                            next_s.continuation_rule,
                            next_s.manoeuvre_rule,
                            next_s.manoeuvre_step,
                        )
                        if next_key not in visited_keys:
                            queue.append((to_node, next_s))

    finally:
        states_file.close()

    dur = time.time() - start_time
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024

    is_complete_run = (
        root_limit is None and starts_examined == root_corr["author_roots_count"]
    )

    summary = {
        "comparator_version": "v2",
        "harness_sha256": harness_hash,
        "is_complete_run": is_complete_run,
        "build_identity": build_id_data,
        "source_runtime": author_graph.source_runtime,
        "krk_v3_sha256": compute_file_sha256("/work/krk_v3.py"),
        "author_graph_compressed_sha256": compute_file_sha256(
            author_graph_path
        ),
        "per_start_results_sha256": per_start_hash,
        "root_correspondence": root_corr,
        "starts_examined": starts_examined,
        "paired_states_expanded": paired_states_expanded,
        "unique_author_nodes_covered": len(unique_author_nodes_visited),
        "total_author_nodes": len(author_graph.nodes),
        "candidate_variants": {
            "missing_in_independent": total_missing_candidate_variants,
            "extra_in_independent": total_extra_candidate_variants,
        },
        "rule_labels": {
            "raw_matches": total_raw_rule_matches,
            "raw_mismatches": total_raw_rule_mismatches,
            "normalized_matches": total_norm_rule_matches,
            "normalized_mismatches": total_norm_rule_mismatches,
        },
        "terminal_outcomes": {
            "compared": total_terminal_compared,
            "matches": total_terminal_matches,
            "mismatches": total_terminal_mismatches,
            "stalemate_mismatches": total_stalemate_mismatches,
        },
        "black_replies": {
            "compared": total_black_replies_compared,
            "matches": total_black_replies_matches,
            "mismatches": total_black_replies_mismatches,
        },
        "successor_destinations": {
            "fen_mismatches": total_destination_fen_mismatches,
            "bounds_mismatches": total_destination_bounds_mismatches,
            "memory_matches": total_successor_memory_matches,
            "memory_mismatches": total_successor_memory_mismatches,
        },
        "mismatch_breakdown": mismatch_breakdown,
        "mismatch_records_in_states_file": mismatch_records_count,
        "total_records_in_states_file": total_records_count,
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
        f"COMPARISON V2 FINISHED: Paired States: {paired_states_expanded} in"
        f" {dur:.2f}s | RSS: {peak_rss:.2f} MB"
    )
    print(
        f"Starts: {starts_examined} | Unique author nodes covered:"
        f" {len(unique_author_nodes_visited)} / {len(author_graph.nodes)}"
    )
    print(
        f"Candidate variant mismatches: missing={total_missing_candidate_variants},"
        f" extra={total_extra_candidate_variants}"
    )
    print(
        f"Rule label mismatches: raw={total_raw_rule_mismatches},"
        f" normalized={total_norm_rule_mismatches}"
    )
    print(
        f"Terminal outcome matches: {total_terminal_matches} /"
        f" {total_terminal_compared} (mismatches: {total_terminal_mismatches},"
        f" stalemates: {total_stalemate_mismatches})"
    )
    print(
        f"Black reply matches: {total_black_replies_matches} /"
        f" {total_black_replies_compared}"
    )
    print(
        f"Successor FEN mismatches: {total_destination_fen_mismatches} | Memory"
        f" mismatches: {total_successor_memory_mismatches}"
    )
    print(
        f"Root L(s) matches: {root_corr['root_ls_matches']} /"
        f" {root_corr['root_ls_compared']}"
    )
    print(f"Summary written to {summary_out_path}")
    print(f"States written to {states_out_path}")
    print("=" * 80)

    return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="KRK Paired-State Equivalence Comparator v2"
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
        import comparison_controls_v2

        sys.exit(comparison_controls_v2.run_all_controls())

    run_comparison_v2(
        author_graph_path=args.author_graph,
        per_start_path=args.per_start_results,
        summary_out_path=args.summary_output,
        states_out_path=args.states_output,
        root_limit=args.limit,
        output_all_states=args.all_states,
    )


if __name__ == "__main__":
    main()
