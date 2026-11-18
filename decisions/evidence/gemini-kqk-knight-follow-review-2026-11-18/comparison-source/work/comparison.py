"""Code-aware comparator for KQK Knight Follow method.

Compares the frozen independent implementation (knight_follow.py) against the
author production graph (author-graph.tsv.gz) built from author source commit
db07505aeccc5e7821bf128bf7ced447141f827d (runtime identity f22ca3c8c77ccf8d).

Validates:
1. Author source identity (build-identity.json runtime and graph SHA-256).
2. Exact legal starting domain completeness and one-to-one correspondence (144,508 starts).
3. Root longest-line values L(s) between independent measurements and author graph.
4. Paired reachable state traversal across all legal starts:
   - White candidate sets (all permitted choices, preserving identical-move/different-memory variants).
   - Normalized selecting rules.
   - All legal Black replies.
   - Successor destination boards.
   - Successor method memories under explicit semantic mapping.
   - Terminal checkmate outcomes.
5. Complete author node coverage (no unexamined or unreachable author nodes when full).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import gzip
import hashlib
import json
import os
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import chess

import knight_follow as kf


# --- Domain and Geometry Utilities ---

def pack_kqk(wk: int, wq: int, bk: int) -> int:
    return (wk << 12) | (wq << 6) | bk


def unpack_kqk(packed: int) -> tuple[int, int, int]:
    return (packed >> 12) & 0x3F, (packed >> 6) & 0x3F, packed & 0x3F


def board_key(board: chess.Board) -> int:
    wk = board.king(chess.WHITE)
    wq_set = board.pieces(chess.QUEEN, chess.WHITE)
    wq = next(iter(wq_set)) if wq_set else None
    bk = board.king(chess.BLACK)
    assert wk is not None and wq is not None and bk is not None
    return pack_kqk(wk, wq, bk)


def normalize_fen(board_or_fen: chess.Board | str) -> str:
    if isinstance(board_or_fen, str):
        b = chess.Board(board_or_fen)
    else:
        b = board_or_fen
    return f"{b.board_fen()} { 'w' if b.turn == chess.WHITE else 'b' } - - 0 1"


def enumerate_legal_kqk_starts(limit: Optional[int] = None) -> list[tuple[int, int, int]]:
    """Enumerate every legal KQK White-to-move position in canonical square order."""
    starts: list[tuple[int, int, int]] = []
    king_attacks = chess.BB_KING_ATTACKS
    for wk in range(64):
        wk_bb = chess.BB_SQUARES[wk]
        wk_adj = king_attacks[wk]
        for bk in range(64):
            if bk == wk or (wk_adj & chess.BB_SQUARES[bk]):
                continue
            bk_bb = chess.BB_SQUARES[bk]
            occ_kings = wk_bb | bk_bb
            q_attack_bk = (
                chess.BB_RANK_ATTACKS[bk][chess.BB_RANK_MASKS[bk] & occ_kings]
                | chess.BB_FILE_ATTACKS[bk][chess.BB_FILE_MASKS[bk] & occ_kings]
                | chess.BB_DIAG_ATTACKS[bk][chess.BB_DIAG_MASKS[bk] & occ_kings]
            )
            for wq in range(64):
                if wq == wk or wq == bk:
                    continue
                if q_attack_bk & chess.BB_SQUARES[wq]:
                    continue
                starts.append((wk, wq, bk))
                if limit is not None and len(starts) >= limit:
                    return starts
    return starts


def board_from_kqk(wk: int, wq: int, bk: int, turn: chess.Color = chess.WHITE) -> chess.Board:
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.castling_rights = 0
    b.ep_square = None
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


# --- Author Graph Data Structures ---

@dataclass(slots=True)
class AuthorReply:
    black_uci: str
    target_nid: int  # -1 for terminal


@dataclass(slots=True)
class AuthorChoice:
    choice_idx: int
    white_uci: str
    rule_label: str
    normalized_rule: str
    replies: list[AuthorReply] = field(default_factory=list)


@dataclass(slots=True)
class AuthorNode:
    nid: int
    is_root: bool
    failed: bool
    value: int
    fen: str
    raw_memory: str
    choices: list[AuthorChoice] = field(default_factory=list)


@dataclass
class AuthorGraph:
    runtime_identity: str
    nodes: list[AuthorNode]
    roots_by_fen: dict[str, int]
    roots_by_key: dict[int, int]
    file_sha256: str


def compute_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def verify_author_source_identity(
    author_dir: str, graph_path: Optional[str] = None
) -> tuple[dict[str, Any], str]:
    """Verify build-identity.json against graph file and header."""
    identity_path = os.path.join(author_dir, "build-identity.json")
    if not os.path.exists(identity_path):
        raise FileNotFoundError(f"Missing build-identity.json at {identity_path}")
    with open(identity_path, "r", encoding="utf-8") as f:
        build_id = json.load(f)

    actual_graph_path = graph_path or os.path.join(author_dir, "author-graph.tsv.gz")
    if not os.path.exists(actual_graph_path):
        raise FileNotFoundError(f"Missing author graph at {actual_graph_path}")

    file_sha = compute_sha256(actual_graph_path)
    expected_sha = build_id.get("graph_sha256")
    
    # Check if expected_sha matches compressed file or uncompressed content
    uncompressed_sha = None
    if actual_graph_path.endswith(".gz"):
        h_uncomp = hashlib.sha256()
        with gzip.open(actual_graph_path, "rb") as f:
            while chunk := f.read(1024 * 1024):
                h_uncomp.update(chunk)
        uncompressed_sha = h_uncomp.hexdigest()

    sha_matches = (expected_sha == file_sha) or (expected_sha == uncompressed_sha)
    if expected_sha and not sha_matches:
        raise ValueError(
            f"Graph SHA-256 mismatch: expected {expected_sha}, got file={file_sha}, uncompressed={uncompressed_sha}"
        )

    with gzip.open(actual_graph_path, "rt", encoding="utf-8") as f:
        line1 = f.readline().strip().split("\t")
        if len(line1) < 2 or line1[0] != "source":
            raise ValueError(f"Invalid graph header source line: {line1}")
        actual_runtime = line1[1]

    expected_runtime = build_id.get("runtime")
    if expected_runtime and actual_runtime != expected_runtime:
        raise ValueError(
            f"Runtime identity mismatch: expected {expected_runtime}, got {actual_runtime}"
        )

    return build_id, file_sha


def load_author_graph(graph_path: str) -> AuthorGraph:
    """Parse author-graph.tsv.gz into structured in-memory representation."""
    with gzip.open(graph_path, "rt", encoding="utf-8") as f:
        line1 = f.readline().strip().split("\t")
        line2 = f.readline().strip().split("\t")
        if line1[0] != "source" or line2[0] != "method":
            raise ValueError(f"Malformed graph header: {line1}, {line2}")
        runtime_identity = line1[1]

        nodes: list[AuthorNode] = []
        roots_by_fen: dict[str, int] = {}
        roots_by_key: dict[int, int] = {}
        choices_map: dict[tuple[int, int], AuthorChoice] = {}

        for line in f:
            if line.startswith("node\t"):
                parts = line.strip().split("\t")
                # node \t nid \t is_root \t failed \t value \t fen \t memory
                nid = int(parts[1])
                is_root = parts[2] == "1"
                failed = parts[3] != "0"
                value = int(parts[4])
                fen = parts[5]
                raw_mem = parts[6]

                node = AuthorNode(
                    nid=nid,
                    is_root=is_root,
                    failed=failed,
                    value=value,
                    fen=fen,
                    raw_memory=raw_mem,
                )
                nodes.append(node)
                if is_root:
                    roots_by_fen[fen] = nid
                    b = chess.Board(fen)
                    roots_by_key[board_key(b)] = nid
            elif line.startswith("edge\t"):
                parts = line.strip().split("\t")
                # edge \t nid \t choice_idx \t white_uci \t black_uci \t target \t rule
                nid = int(parts[1])
                cidx = int(parts[2])
                w_uci = parts[3]
                b_uci = parts[4]
                target = int(parts[5]) if parts[5] != "-" else -1
                rule_label = parts[6]
                norm_rule = rule_label.split()[0]

                key = (nid, cidx)
                if key not in choices_map:
                    choice = AuthorChoice(
                        choice_idx=cidx,
                        white_uci=w_uci,
                        rule_label=rule_label,
                        normalized_rule=norm_rule,
                    )
                    choices_map[key] = choice
                    nodes[nid].choices.append(choice)
                else:
                    choice = choices_map[key]

                choice.replies.append(AuthorReply(black_uci=b_uci, target_nid=target))

    graph_sha = compute_sha256(graph_path)
    return AuthorGraph(
        runtime_identity=runtime_identity,
        nodes=nodes,
        roots_by_fen=roots_by_fen,
        roots_by_key=roots_by_key,
        file_sha256=graph_sha,
    )


# --- Semantic Memory Mapping ---

def can_shrink_cage(board: chess.Board, geom: kf.PositionGeometry) -> bool:
    vc = geom.valid_quarter_cage
    if vc is None:
        return False
    moves, min_size = kf._phase2_shrink_candidates(board, geom, vc)
    return min_size is not None and min_size < vc.size


def semantic_phase_for_author_memory(board: chess.Board, raw_author_mem: str) -> str:
    """Evaluate author memory semantics on board to unified phase tag."""
    geom = kf.analyze_position(board)
    if "BuildCage" in raw_author_mem:
        # Starting phase logic evaluated dynamically on board entry
        if geom.valid_quarter_cage:
            if can_shrink_cage(board, geom):
                return "PHASE_2"
            if geom.target_cage is not None:
                return "PHASE_4"
            return "PHASE_3"
        return "PHASE_1"
    elif "ShrinkCage" in raw_author_mem:
        if can_shrink_cage(board, geom):
            return "PHASE_2"
        if geom.target_cage is not None:
            return "PHASE_4"
        return "PHASE_3"
    elif "ReachFinalCage" in raw_author_mem:
        if geom.target_cage is not None:
            return "PHASE_4"
        return "PHASE_3"
    elif "Mate" in raw_author_mem:
        return "PHASE_4"
    raise ValueError(f"Unknown author memory: {raw_author_mem}")


def semantic_phase_for_indep_memory(board: chess.Board, mem: kf.MethodMemory) -> str:
    """Evaluate independent memory semantics on board to unified phase tag."""
    geom = kf.analyze_position(board)
    if mem.kind == "phase":
        if mem.target == "1":
            if not geom.valid_quarter_cage:
                return "PHASE_1"
            if can_shrink_cage(board, geom):
                return "PHASE_2"
            if geom.target_cage is not None:
                return "PHASE_4"
            return "PHASE_3"
        elif mem.target == "2":
            if can_shrink_cage(board, geom):
                return "PHASE_2"
            if geom.target_cage is not None:
                return "PHASE_4"
            return "PHASE_3"
        elif mem.target == "3":
            if geom.target_cage is not None:
                return "PHASE_4"
            return "PHASE_3"
        elif mem.target == "4":
            return "PHASE_4"
    elif mem.kind == "rule":
        if mem.target == "1.1":
            return "PHASE_1"
        elif mem.target == "3.1":
            if geom.target_cage is not None:
                return "PHASE_4"
            return "PHASE_3"
        elif mem.target == "4.1":
            return "PHASE_4"
    elif mem.kind == "finished":
        return "TERMINAL"
    raise ValueError(f"Unexpected independent memory: {mem}")


def check_successor_memory_equivalence(
    board_after_black: chess.Board,
    author_target_node: Optional[AuthorNode],
    indep_succ_mem: kf.MethodMemory,
) -> bool:
    """Check semantic equivalence between author target node memory and independent memory."""
    if author_target_node is None:
        return indep_succ_mem.kind == "finished"

    author_phase = semantic_phase_for_author_memory(
        board_after_black, author_target_node.raw_memory
    )
    indep_phase = semantic_phase_for_indep_memory(board_after_black, indep_succ_mem)
    return author_phase == indep_phase


# --- Comparison Engine ---

@dataclass
class ComparisonSummary:
    starts_total: int = 0
    starts_examined: int = 0
    paired_states_visited: int = 0
    examined_author_nodes: int = 0
    total_author_nodes: int = 0
    unexamined_author_nodes: int = 0
    compared_white_candidate_sets: int = 0
    compared_white_candidate_moves: int = 0
    compared_black_replies: int = 0
    compared_successor_memories: int = 0
    compared_root_values: int = 0
    mismatches: dict[str, int] = field(
        default_factory=lambda: {
            "white_candidate_mismatches": 0,
            "selecting_rule_mismatches": 0,
            "black_reply_mismatches": 0,
            "successor_board_mismatches": 0,
            "successor_memory_mismatches": 0,
            "terminal_mismatches": 0,
            "root_value_mismatches": 0,
            "source_identity_mismatches": 0,
            "root_domain_mismatches": 0,
        }
    )
    duration_seconds: float = 0.0
    command: str = ""
    harness_sha256: str = ""
    author_runtime: str = ""
    author_graph_sha256: str = ""


@dataclass
class StateComparisonRecord:
    fen: str
    side_to_move: str
    author_nid: int
    author_memory: str
    indep_memory: str
    author_rule: str
    indep_rule: str
    author_candidates: list[str]
    indep_candidates: list[str]
    matched: bool
    mismatch_reasons: list[str]
    successors: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "fen": self.fen,
            "side_to_move": self.side_to_move,
            "author_nid": self.author_nid,
            "author_memory": self.author_memory,
            "indep_memory": self.indep_memory,
            "author_rule": self.author_rule,
            "indep_rule": self.indep_rule,
            "author_candidates": self.author_candidates,
            "indep_candidates": self.indep_candidates,
            "matched": self.matched,
            "mismatch_reasons": self.mismatch_reasons,
            "successors": self.successors,
        }


class Comparator:
    def __init__(
        self,
        author_graph: AuthorGraph,
        indep_results_path: Optional[str] = None,
        selector_fn: Callable = kf.select_moves,
        next_mem_fn: Callable = kf.next_memory_after_black,
    ):
        self.graph = author_graph
        self.selector_fn = selector_fn
        self.next_mem_fn = next_mem_fn
        self.indep_root_values: dict[str, int] = {}
        if indep_results_path and os.path.exists(indep_results_path):
            self._load_indep_root_values(indep_results_path)

    def _load_indep_root_values(self, path: str) -> None:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            f.readline()  # header
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 5:
                    self.indep_root_values[parts[1]] = int(parts[4])

    def compare_root_domain(
        self, enumerated_starts: list[tuple[int, int, int]]
    ) -> list[str]:
        """Check exact 1-to-1 correspondence between enumerated starts and author roots."""
        errors: list[str] = []
        if len(enumerated_starts) != 144508:
            errors.append(
                f"Enumerated starts count {len(enumerated_starts)} != 144508"
            )

        author_root_count = sum(1 for n in self.graph.nodes if n.is_root)
        if author_root_count != len(enumerated_starts):
            errors.append(
                f"Author root count {author_root_count} != enumerated starts {len(enumerated_starts)}"
            )

        for wk, wq, bk in enumerated_starts:
            key = pack_kqk(wk, wq, bk)
            if key not in self.graph.roots_by_key:
                b = board_from_kqk(wk, wq, bk)
                errors.append(f"Start key {key} ({b.fen()}) missing from author roots")
                if len(errors) >= 10:
                    break

        return errors

    def compare_root_values(
        self, start_boards: list[chess.Board]
    ) -> tuple[int, list[str]]:
        """Compare independent root L(s) to author root node value."""
        mismatches: list[str] = []
        compared = 0
        for b in start_boards:
            fen = b.fen()
            if fen not in self.indep_root_values:
                continue
            indep_val = self.indep_root_values[fen]
            nid = self.graph.roots_by_fen.get(fen)
            if nid is None:
                mismatches.append(f"FEN {fen} missing in author roots")
                continue
            author_val = self.graph.nodes[nid].value
            compared += 1
            if indep_val != author_val:
                mismatches.append(
                    f"Root L(s) mismatch for {fen}: indep={indep_val}, author={author_val}"
                )
        return compared, mismatches

    def run_traversal(
        self,
        start_triples: list[tuple[int, int, int]],
        emit_mode: str = "mismatches",
        states_out_path: Optional[str] = None,
        all_domain_triples: Optional[list[tuple[int, int, int]]] = None,
    ) -> tuple[ComparisonSummary, list[StateComparisonRecord]]:
        t0 = time.time()
        summary = ComparisonSummary()
        summary.starts_total = len(self.graph.roots_by_key)
        summary.starts_examined = len(start_triples)
        summary.total_author_nodes = len(self.graph.nodes)
        summary.author_runtime = self.graph.runtime_identity
        summary.author_graph_sha256 = self.graph.file_sha256

        # Check root domain completeness against full enumerated domain
        domain_check_starts = all_domain_triples if all_domain_triples is not None else start_triples
        domain_errors = self.compare_root_domain(domain_check_starts)
        if domain_errors:
            summary.mismatches["root_domain_mismatches"] += len(domain_errors)

        start_boards = [board_from_kqk(wk, wq, bk) for wk, wq, bk in start_triples]
        compared_roots, root_val_errors = self.compare_root_values(start_boards)
        summary.compared_root_values = compared_roots
        summary.mismatches["root_value_mismatches"] += len(root_val_errors)

        visited_paired_states: Set[tuple[int, str]] = set()
        visited_author_nodes: Set[int] = set()
        queue: list[tuple[int, kf.MethodMemory, chess.Board]] = []

        # Enqueue all roots
        for b in start_boards:
            key = board_key(b)
            nid = self.graph.roots_by_key[key]
            init_mem = kf.initial_memory()
            visited_paired_states.add((nid, repr(init_mem)))
            visited_author_nodes.add(nid)
            queue.append((nid, init_mem, b))

        mismatch_records: list[StateComparisonRecord] = []
        states_file = None
        if states_out_path and emit_mode != "none":
            states_file = open(states_out_path, "w", encoding="utf-8")

        q_idx = 0
        while q_idx < len(queue):
            author_nid, indep_mem, b = queue[q_idx]
            q_idx += 1
            summary.paired_states_visited += 1

            author_node = self.graph.nodes[author_nid]
            author_fen = author_node.fen
            b_fen = b.fen()
            if normalize_fen(b_fen) != normalize_fen(author_fen):
                summary.mismatches["successor_board_mismatches"] += 1

            # Query independent selector
            res = self.selector_fn(b, indep_mem)
            indep_candidates = res.candidates
            indep_rule = res.selecting_rule

            # Collect author choices
            author_choices = author_node.choices
            summary.compared_white_candidate_sets += 1
            summary.compared_white_candidate_moves += len(indep_candidates)

            # Map author choices by (white_uci)
            author_choices_by_uci: dict[str, list[AuthorChoice]] = {}
            for ac in author_choices:
                author_choices_by_uci.setdefault(ac.white_uci, []).append(ac)

            indep_candidates_by_uci: dict[str, list[kf.MoveCandidate]] = {}
            for c in indep_candidates:
                indep_candidates_by_uci.setdefault(c.move.uci(), []).append(c)

            # Check candidate moves and rule
            author_w_moves = sorted(author_choices_by_uci.keys())
            indep_w_moves = sorted(indep_candidates_by_uci.keys())

            author_rule_norm = (
                author_choices[0].normalized_rule if author_choices else ""
            )
            rule_matched = author_rule_norm == indep_rule
            moves_matched = author_w_moves == indep_w_moves

            reasons: list[str] = []
            if not rule_matched:
                reasons.append(
                    f"Rule mismatch: author={author_rule_norm}, indep={indep_rule}"
                )
                summary.mismatches["selecting_rule_mismatches"] += 1
            if not moves_matched:
                reasons.append(
                    f"Candidate moves mismatch: author={author_w_moves}, indep={indep_w_moves}"
                )
                summary.mismatches["white_candidate_mismatches"] += 1

            successors_log: list[dict[str, Any]] = []

            # Compare all choices and legal replies
            for w_uci in set(author_w_moves) | set(indep_w_moves):
                a_choices_for_move = author_choices_by_uci.get(w_uci, [])
                i_cands_for_move = indep_candidates_by_uci.get(w_uci, [])

                if not a_choices_for_move or not i_cands_for_move:
                    continue

                b_after_w = b.copy()
                move = chess.Move.from_uci(w_uci)
                b_after_w.push(move)

                # Check if terminal mate
                if b_after_w.is_checkmate():
                    for ac in a_choices_for_move:
                        for rep in ac.replies:
                            if rep.black_uci != "-" or rep.target_nid != -1:
                                reasons.append(f"Move {w_uci} is checkmate but author reply is {rep}")
                                summary.mismatches["terminal_mismatches"] += 1
                    for cand in i_cands_for_move:
                        if cand.successor_memory.kind != "finished":
                            reasons.append(f"Move {w_uci} is checkmate but indep memory is {cand.successor_memory}")
                            summary.mismatches["terminal_mismatches"] += 1
                    successors_log.append({
                        "white_uci": w_uci,
                        "terminal": True,
                        "outcome": "checkmate",
                    })
                    continue
                else:
                    # Move is NOT checkmate: verify author does not claim terminal
                    for ac in a_choices_for_move:
                        for rep in ac.replies:
                            if rep.black_uci == "-" or rep.target_nid == -1:
                                reasons.append(f"Move {w_uci} is NOT checkmate but author reply claims terminal: {rep}")
                                summary.mismatches["terminal_mismatches"] += 1

                # Legal Black replies
                legal_black_moves = sorted([m.uci() for m in b_after_w.legal_moves])

                for ac in a_choices_for_move:
                    author_replies_map = {r.black_uci: r.target_nid for r in ac.replies}
                    author_b_replies = sorted(author_replies_map.keys())
                    summary.compared_black_replies += len(author_b_replies)

                    if author_b_replies != legal_black_moves:
                        reasons.append(
                            f"Black reply mismatch for {w_uci}: author={author_b_replies}, legal={legal_black_moves}"
                        )
                        summary.mismatches["black_reply_mismatches"] += 1

                    for cand in i_cands_for_move:
                        for b_uci in legal_black_moves:
                            summary.compared_successor_memories += 1
                            target_nid = author_replies_map.get(b_uci)
                            if target_nid is None or target_nid < 0:
                                reasons.append(f"Missing target node for Black reply {b_uci}")
                                summary.mismatches["black_reply_mismatches"] += 1
                                continue

                            target_author_node = self.graph.nodes[target_nid]
                            b_after_b = b_after_w.copy()
                            b_after_b.push(chess.Move.from_uci(b_uci))

                            # Successor board check
                            if normalize_fen(b_after_b.fen()) != normalize_fen(target_author_node.fen):
                                reasons.append(
                                    f"Successor board mismatch at {target_nid}: indep={b_after_b.fen()} vs author={target_author_node.fen}"
                                )
                                summary.mismatches["successor_board_mismatches"] += 1

                            # Successor memory check
                            succ_mem = self.next_mem_fn(b_after_b, cand)
                            equiv = check_successor_memory_equivalence(
                                b_after_b, target_author_node, succ_mem
                            )
                            if not equiv:
                                reasons.append(
                                    f"Successor memory mismatch at {target_nid}: author={target_author_node.raw_memory} vs indep={succ_mem}"
                                )
                                summary.mismatches["successor_memory_mismatches"] += 1

                            successors_log.append({
                                "white_uci": w_uci,
                                "black_uci": b_uci,
                                "target_author_nid": target_nid,
                                "target_fen": target_author_node.fen,
                                "author_memory": target_author_node.raw_memory,
                                "indep_memory": repr(succ_mem),
                                "semantic_match": equiv,
                            })

                            # Enqueue target pair
                            pair_key = (target_nid, repr(succ_mem))
                            if pair_key not in visited_paired_states:
                                visited_paired_states.add(pair_key)
                                visited_author_nodes.add(target_nid)
                                queue.append((target_nid, succ_mem, b_after_b))

            state_matched = len(reasons) == 0
            rec = StateComparisonRecord(
                fen=b.fen(),
                side_to_move="w",
                author_nid=author_nid,
                author_memory=author_node.raw_memory,
                indep_memory=repr(indep_mem),
                author_rule=author_node.choices[0].rule_label if author_node.choices else "",
                indep_rule=indep_rule,
                author_candidates=author_w_moves,
                indep_candidates=indep_w_moves,
                matched=state_matched,
                mismatch_reasons=reasons,
                successors=successors_log,
            )

            if not state_matched:
                mismatch_records.append(rec)

            if states_file:
                if emit_mode == "all" or (emit_mode == "mismatches" and not state_matched):
                    states_file.write(json.dumps(rec.to_dict()) + "\n")

        if states_file:
            states_file.close()

        summary.examined_author_nodes = len(visited_author_nodes)
        summary.unexamined_author_nodes = (
            summary.total_author_nodes - summary.examined_author_nodes
        )
        summary.duration_seconds = time.time() - t0
        return summary, mismatch_records


# --- CLI Interface ---

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Traverse paired reachable state graph comparing author and independent KQK implementations."
    )
    parser.add_argument(
        "--author-dir",
        type=str,
        default="/work/author-comparison",
        help="Directory containing build-identity.json and author-graph.tsv.gz",
    )
    parser.add_argument(
        "--indep-results",
        type=str,
        default="/work/independent-results/full-independent/work/measurement-per-start.csv.gz",
        help="Path to independent measurement-per-start.csv.gz",
    )
    parser.add_argument(
        "--output-summary",
        type=str,
        default="/work/comparison-summary.json",
        help="Output summary JSON file path",
    )
    parser.add_argument(
        "--output-states",
        type=str,
        default="/work/comparison-states.jsonl",
        help="Output paired states JSONL file path",
    )
    parser.add_argument(
        "--emit-states",
        type=str,
        choices=["mismatches", "all", "none"],
        default="mismatches",
        help="State emission mode: mismatches (default), all, or none",
    )
    parser.add_argument(
        "--roots-limit",
        type=int,
        default=None,
        help="Limit number of roots for bounded smoke check",
    )
    parser.add_argument(
        "--roots-stride",
        type=int,
        default=1,
        help="Stride for sampling starting roots",
    )
    parser.add_argument(
        "--require-full-author-coverage",
        action="store_true",
        help="Assert every author node is examined (use only when full domain is run)",
    )

    args = parser.parse_args()

    # 1. Source identity verification
    print(f"[identity] Verifying author source identity in {args.author_dir}...")
    build_id, graph_sha = verify_author_source_identity(args.author_dir)
    print(f"[identity] Verified runtime={build_id.get('runtime')}, SHA256={graph_sha[:16]}...")

    # 2. Graph loading
    graph_path = os.path.join(args.author_dir, "author-graph.tsv.gz")
    print(f"[graph] Loading author graph from {graph_path}...")
    t0 = time.time()
    graph = load_author_graph(graph_path)
    print(
        f"[graph] Loaded {len(graph.nodes)} nodes, {len(graph.roots_by_key)} roots in {time.time()-t0:.2f}s"
    )

    # 3. Enumeration of starts
    print("[starts] Enumerating legal KQK White-to-move starting domain...")
    all_starts = enumerate_legal_kqk_starts(limit=None)
    print(f"[starts] Total independently enumerated starts: {len(all_starts)}")

    if args.roots_limit is not None:
        starts = all_starts[:: args.roots_stride][: args.roots_limit]
        print(f"[starts] Bounded smoke subset: {len(starts)} starts (stride={args.roots_stride})")
    else:
        starts = all_starts

    # 4. Traversal and comparison
    comparator = Comparator(
        author_graph=graph,
        indep_results_path=args.indep_results,
        selector_fn=kf.select_moves,
        next_mem_fn=kf.next_memory_after_black,
    )

    print("[compare] Traversing paired reachable states...")
    summary, mismatches = comparator.run_traversal(
        start_triples=starts,
        emit_mode=args.emit_states,
        states_out_path=args.output_states,
        all_domain_triples=all_starts,
    )

    harness_path = os.path.abspath(__file__)
    summary.harness_sha256 = compute_sha256(harness_path)
    summary.command = f"python3 comparison.py {' '.join(sys.argv[1:])}"

    print(
        f"[compare] Complete: visited {summary.paired_states_visited} paired states, "
        f"{summary.examined_author_nodes}/{summary.total_author_nodes} author nodes in {summary.duration_seconds:.2f}s"
    )
    print(f"[compare] Total mismatches by category: {summary.mismatches}")

    # Write summary
    summary_dict = {
        "starts_total": summary.starts_total,
        "starts_examined": summary.starts_examined,
        "paired_states_visited": summary.paired_states_visited,
        "examined_author_nodes": summary.examined_author_nodes,
        "total_author_nodes": summary.total_author_nodes,
        "unexamined_author_nodes": summary.unexamined_author_nodes,
        "compared_white_candidate_sets": summary.compared_white_candidate_sets,
        "compared_white_candidate_moves": summary.compared_white_candidate_moves,
        "compared_black_replies": summary.compared_black_replies,
        "compared_successor_memories": summary.compared_successor_memories,
        "compared_root_values": summary.compared_root_values,
        "mismatches": summary.mismatches,
        "duration_seconds": summary.duration_seconds,
        "command": summary.command,
        "full_records_command": "python3 comparison.py --emit-states all --output-states /work/comparison-states.jsonl",
        "harness_sha256": summary.harness_sha256,
        "author_runtime": summary.author_runtime,
        "author_graph_sha256": summary.author_graph_sha256,
    }

    with open(args.output_summary, "w", encoding="utf-8") as f:
        json.dump(summary_dict, f, indent=2)
    print(f"[output] Saved summary to {args.output_summary}")
    print(f"[output] Saved states to {args.output_states} (mode={args.emit_states})")

    if args.require_full_author_coverage:
        if summary.unexamined_author_nodes > 0:
            print(
                f"ERROR: {summary.unexamined_author_nodes} unexamined author nodes remain!",
                file=sys.stderr,
            )
            return 1

    total_mismatches = sum(summary.mismatches.values())
    return 1 if total_mismatches > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
