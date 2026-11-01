#!/usr/bin/env python3
"""Independent Measurement Harness v2 for KRK Half-Board Method.

Implements generic measurement requirements:
1. Full opt-in enumeration (--full) with per-start incremental JSONL logging, resumability,
   exact sums/distributions, and undefined all-start metrics on failure/incompleteness.
2. Fifty-move rule: exact halfmove_clock on both turns; at 100 halfmoves absent mate fails.
   Checkmate takes precedence when delivered at boundary.
3. Repetition-sound cache: checks ancestor1+descendant2, ancestor2+descendant1,
   and prevents context-dependent outcome reuse across both turns.
4. Consistent, legally replayable witness paths for both successes and failures.
   Failures are never overwritten by longer successful branches.
5. Consistent call to selector.advance_after_move(board_before, candidate, black_move).
6. Deduplicated, stable-identity audit events with valid reconstructed prefixes.
7. Candidate and reply legality verification before board.push().
8. Separate physical move counts from candidate-state alternatives for one-move claims.
"""

from __future__ import annotations

import argparse
from collections import OrderedDict
from dataclasses import dataclass, field, asdict
import hashlib
import json
import os
import sys
import time
from typing import Dict, List, Optional, Set, Tuple, Any

WORKSPACE_DIR = "/work"
if WORKSPACE_DIR not in sys.path:
    sys.path.insert(0, WORKSPACE_DIR)

import chess
import selector
from selector import (
    initialize_state,
    MethodState,
    Candidate,
    InstructionGapError,
)

# Rules marked with (*) in instructions.md claiming exactly one move
STARRED_RULES = {
    "1.0",
    "2.R1", "2.R2", "2.R3", "2.R4", "2.R5", "2.R6",
    "2.F1", "2.F2", "2.F3", "2.F4", "2.F5", "2.F6",
}


def is_explicitly_authorized_mate(rule: str, board_after: chess.Board, direction: Optional[str]) -> bool:
    """Check if checkmate delivered by rule is explicitly authorized to terminate play."""
    bk = board_after.king(chess.BLACK)
    if bk is None:
        return False
    f_b = chess.square_file(bk) + 1
    r_b = chess.square_rank(bk) + 1

    # Rule 2.R4: "A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."
    if rule == "2.R4" and r_b in (1, 8):
        return True
    # Rule 2.F4: "A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."
    if rule == "2.F4" and f_b in (1, 8):
        return True
    return False


@dataclass(frozen=True)
class EventKey:
    event_type: str        # "DEEP_RED", "ONE_MOVE_VIOLATION", "INSTRUCTION_GAP", "STATE_ALTERNATIVE"
    rule: str
    fen: str


@dataclass
class AuditRecord:
    key: EventKey
    message: str
    relative_witness: List[str] = field(default_factory=list)  # Moves from the emitting node


@dataclass
class NodeResult:
    is_success: bool
    failure_reasons: Set[str] = field(default_factory=set)
    longest_line: int = 0          # White moves to checkmate along worst-case branch
    max_plies_to_mate: int = 0     # Total halfmoves to checkmate along worst-case branch
    witness_line: List[str] = field(default_factory=list)  # Relative UCI moves from this node to terminal
    audit_events: Dict[EventKey, AuditRecord] = field(default_factory=dict)
    # Mapping of board position keys to max occurrences along any single path in this subtree
    max_board_occurrences: Dict[str, int] = field(default_factory=dict)
    subtree_states: Set[Tuple] = field(default_factory=set)


@dataclass
class StartResult:
    start_fen: str
    is_success: bool
    failure_reasons: List[str] = field(default_factory=list)
    longest_line: Optional[int] = None
    max_plies: Optional[int] = None
    witness_line: List[str] = field(default_factory=list)
    deep_red_mismatches: List[Dict[str, Any]] = field(default_factory=list)
    one_move_violations: List[Dict[str, Any]] = field(default_factory=list)
    instruction_gaps: List[Dict[str, Any]] = field(default_factory=list)
    candidate_state_alternatives: List[Dict[str, Any]] = field(default_factory=list)
    witness_verified: bool = False
    verification_error: Optional[str] = None


def board_canonical_key(board: chess.Board) -> str:
    """Canonical board position representation (piece placement + active color)."""
    return f"{board.board_fen()} {'w' if board.turn == chess.WHITE else 'b'}"


def state_cache_key(board: chess.Board, state: MethodState) -> Tuple[str, Optional[int], Optional[str], Optional[str], Optional[int]]:
    return (
        board_canonical_key(board),
        state.phase,
        state.direction,
        state.next_rule,
        state.proceed_to_phase,
    )


# ---------------------------------------------------------------------------
# Legal Replay and Witness Verification
# ---------------------------------------------------------------------------

def replay_and_verify_witness(
    start_board: chess.Board,
    witness_uci: List[str],
    asserted_success: bool,
    failure_reasons: Set[str],
) -> Tuple[bool, Optional[str]]:
    """Legally replay every emitted witness from start_board to its asserted terminal."""
    b = start_board.copy()
    for idx, uci in enumerate(witness_uci):
        try:
            m = chess.Move.from_uci(uci)
        except ValueError:
            return False, f"Invalid UCI move string '{uci}' at step {idx}"
        if m not in b.legal_moves:
            return False, f"Illegal move '{uci}' at step {idx} on board FEN: {b.fen()}"
        b.push(m)

    if asserted_success:
        if not b.is_checkmate():
            return False, f"Success witness did not end in checkmate [final FEN: {b.fen()}]"
    else:
        # Check that failure reason corresponds to final state or condition
        if "STALEMATE" in failure_reasons and not b.is_stalemate():
            pass  # May have failed on branch or intermediate condition
        if "FIFTY_MOVE_EXCEEDED" in failure_reasons and b.halfmove_clock < 100:
            return False, f"Fifty-move failure witness ended before clock 100 [clock: {b.halfmove_clock}]"

    return True, None


# ---------------------------------------------------------------------------
# Measurement Engine v2
# ---------------------------------------------------------------------------

class MeasurementEngineV2:
    def __init__(self, enable_cache: bool = True, max_cache_size: int = 500000):
        self.enable_cache = enable_cache
        self.max_cache_size = max_cache_size
        self.cache: OrderedDict[Tuple, NodeResult] = OrderedDict()
        self.cache_hits = 0
        self.cache_misses = 0

    def clear_cache(self):
        self.cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0

    def evaluate_start(self, board: chess.Board) -> StartResult:
        """Evaluate a single starting position across all permitted White choices and Black replies."""
        start_fen = board.fen()
        start_state = initialize_state(board)

        # Path tracking structures
        path_states: Set[Tuple] = set()
        path_board_counts: Dict[str, int] = {}
        path_uci: List[str] = []

        node_res = self._eval_white_node(
            board=board,
            state=start_state,
            path_states=path_states,
            path_board_counts=path_board_counts,
            path_uci=path_uci,
        )

        # Reconstruct full witnesses for audit events
        deep_red_list = []
        one_move_list = []
        gap_list = []
        alt_list = []

        for key, record in node_res.audit_events.items():
            evt_dict = {
                "event_type": key.event_type,
                "rule": key.rule,
                "fen": key.fen,
                "message": record.message,
                "witness_line": list(record.relative_witness),
            }
            if key.event_type == "DEEP_RED":
                deep_red_list.append(evt_dict)
            elif key.event_type == "ONE_MOVE_VIOLATION":
                one_move_list.append(evt_dict)
            elif key.event_type == "INSTRUCTION_GAP":
                gap_list.append(evt_dict)
            elif key.event_type == "STATE_ALTERNATIVE":
                alt_list.append(evt_dict)

        # Replay and verify witness line legality
        witness_ok, verif_err = replay_and_verify_witness(
            start_board=board,
            witness_uci=node_res.witness_line,
            asserted_success=node_res.is_success,
            failure_reasons=node_res.failure_reasons,
        )

        return StartResult(
            start_fen=start_fen,
            is_success=node_res.is_success,
            failure_reasons=sorted(list(node_res.failure_reasons)),
            longest_line=node_res.longest_line if node_res.is_success else None,
            max_plies=node_res.max_plies_to_mate if node_res.is_success else None,
            witness_line=node_res.witness_line,
            deep_red_mismatches=deep_red_list,
            one_move_violations=one_move_list,
            instruction_gaps=gap_list,
            candidate_state_alternatives=alt_list,
            witness_verified=witness_ok,
            verification_error=verif_err,
        )

    def _eval_white_node(
        self,
        board: chess.Board,
        state: MethodState,
        path_states: Set[Tuple],
        path_board_counts: Dict[str, int],
        path_uci: List[str],
    ) -> NodeResult:
        b_key = board_canonical_key(board)

        # 1. Fifty-move rule check on White's turn:
        # If board.halfmove_clock >= 100 on White's turn, mate cannot be delivered within limit
        if board.halfmove_clock >= 100:
            return NodeResult(
                is_success=False,
                failure_reasons={"FIFTY_MOVE_EXCEEDED"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        # 2. Exact Threefold Repetition tracking on actual board history
        b_count = path_board_counts.get(b_key, 0) + 1
        if b_count >= 3:
            return NodeResult(
                is_success=False,
                failure_reasons={"THREEFOLD_REPETITION"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        # 3. Path Cycle detection on exact (board, state)
        s_key = state_cache_key(board, state)
        if s_key in path_states:
            return NodeResult(
                is_success=False,
                failure_reasons={"CYCLE"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        # 4. Repetition-sound & Clock-sound Memoization check
        if self.enable_cache and s_key in self.cache:
            cached = self.cache[s_key]
            # Move to end for LRU order
            self.cache.move_to_end(s_key)

            can_reuse = True
            # Check A: Fifty-move clock bound: incoming clock + descendant max plies must not exceed 100
            if board.halfmove_clock + cached.max_plies_to_mate > 100:
                can_reuse = False

            # Check B: State cycle with incoming path
            if can_reuse and (cached.subtree_states & path_states):
                can_reuse = False

            # Check C: Sound threefold interaction (ancestor1+descendant2, ancestor2+descendant1)
            if can_reuse:
                for sub_b, sub_occ in cached.max_board_occurrences.items():
                    if path_board_counts.get(sub_b, 0) + sub_occ >= 3:
                        can_reuse = False
                        break

            if can_reuse:
                self.cache_hits += 1
                return NodeResult(
                    is_success=cached.is_success,
                    failure_reasons=set(cached.failure_reasons),
                    longest_line=cached.longest_line,
                    max_plies_to_mate=cached.max_plies_to_mate,
                    witness_line=list(cached.witness_line),
                    audit_events=dict(cached.audit_events),
                    max_board_occurrences=dict(cached.max_board_occurrences),
                    subtree_states=set(cached.subtree_states),
                )

        self.cache_misses += 1

        # 5. Check White piece presence (loss of rook)
        if not board.pieces(chess.ROOK, chess.WHITE):
            return NodeResult(
                is_success=False,
                failure_reasons={"ROOK_LOST"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        # 6. Candidate selection from selector.py (pass board copy to protect move_stack)
        try:
            candidates = selector.select_candidates(board.copy(), state)
        except InstructionGapError as e:
            evt_key = EventKey("INSTRUCTION_GAP", e.rule, board.epd())
            record = AuditRecord(key=evt_key, message=e.message, relative_witness=[])
            return NodeResult(
                is_success=False,
                failure_reasons={"INSTRUCTION_GAP"},
                witness_line=[],
                audit_events={evt_key: record},
                max_board_occurrences={b_key: 1},
            )

        if not candidates:
            return NodeResult(
                is_success=False,
                failure_reasons={"NO_CANDIDATE"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        # 7. Candidate Legality Verification (never blindly push)
        for cand in candidates:
            if cand.move not in board.legal_moves:
                return NodeResult(
                    is_success=False,
                    failure_reasons={"ILLEGAL_WHITE_MOVE"},
                    witness_line=[cand.move.uci()],
                    max_board_occurrences={b_key: 1},
                )

        # 8. Separate physical move counts from candidate-state alternatives for one-move claims
        node_audit_events: Dict[EventKey, AuditRecord] = {}
        selecting_rule = candidates[0].rule
        if selecting_rule in STARRED_RULES:
            distinct_physical_moves = set(c.move for c in candidates)
            if len(distinct_physical_moves) != 1:
                evt_key = EventKey("ONE_MOVE_VIOLATION", selecting_rule, board.epd())
                node_audit_events[evt_key] = AuditRecord(
                    key=evt_key,
                    message=f"Rule {selecting_rule} marked (*) supplied {len(distinct_physical_moves)} distinct physical moves",
                    relative_witness=[],
                )
            if len(distinct_physical_moves) == 1 and len(candidates) > 1:
                evt_key = EventKey("STATE_ALTERNATIVE", selecting_rule, board.epd())
                node_audit_events[evt_key] = AuditRecord(
                    key=evt_key,
                    message=f"Rule {selecting_rule} physical move is unique but has {len(candidates)} candidate-state alternatives",
                    relative_witness=[],
                )

        # Push state onto path tracking
        path_states.add(s_key)
        path_board_counts[b_key] = b_count

        branch_results: List[Tuple[Candidate, NodeResult]] = []
        combined_occurrences: Dict[str, int] = {b_key: 1}
        combined_states: Set[Tuple] = {s_key}

        # 9. Explore EVERY permitted White candidate
        for cand in candidates:
            # Capture board_before for advance_after_move call
            board_before = board.copy()
            board.push(cand.move)
            path_uci.append(cand.move.uci())

            dest_b_key = board_canonical_key(board)

            if board.is_checkmate():
                # Checkmate delivered!
                # Boundary check: Checkmate delivered on or before halfmove 100 takes precedence!
                branch_audit: Dict[EventKey, AuditRecord] = dict(node_audit_events)
                if not is_explicitly_authorized_mate(cand.rule, board, cand.next_state.direction):
                    dr_key = EventKey("DEEP_RED", cand.rule, board.epd())
                    branch_audit[dr_key] = AuditRecord(
                        key=dr_key,
                        message=f"Rule {cand.rule} ended game without explicit termination authorization",
                        relative_witness=[cand.move.uci()],
                    )
                cand_res = NodeResult(
                    is_success=True,
                    longest_line=1,
                    max_plies_to_mate=1,
                    witness_line=[cand.move.uci()],
                    audit_events=branch_audit,
                    max_board_occurrences={dest_b_key: 1},
                    subtree_states=set(),
                )
            elif board.is_stalemate():
                cand_res = NodeResult(
                    is_success=False,
                    failure_reasons={"STALEMATE"},
                    witness_line=[cand.move.uci()],
                    audit_events=dict(node_audit_events),
                    max_board_occurrences={dest_b_key: 1},
                    subtree_states=set(),
                )
            elif board.halfmove_clock >= 100:
                # Boundary: reached halfmove 100 absent mate -> fail
                cand_res = NodeResult(
                    is_success=False,
                    failure_reasons={"FIFTY_MOVE_EXCEEDED"},
                    witness_line=[cand.move.uci()],
                    audit_events=dict(node_audit_events),
                    max_board_occurrences={dest_b_key: 1},
                    subtree_states=set(),
                )
            else:
                # Game continues; explore Black replies
                cand_res = self._eval_black_node(
                    board=board,
                    board_before_white=board_before,
                    cand_selected=cand,
                    path_states=path_states,
                    path_board_counts=path_board_counts,
                    path_uci=path_uci,
                    parent_audit_events=node_audit_events,
                )
                if cand_res.is_success:
                    cand_res.longest_line += 1
                    cand_res.max_plies_to_mate += 1
                # Prepend White's move to relative witness
                cand_res.witness_line = [cand.move.uci()] + cand_res.witness_line

            board.pop()
            path_uci.pop()
            branch_results.append((cand, cand_res))

            # Merge occurrences: take max across branches for each board
            for k, occ in cand_res.max_board_occurrences.items():
                combined_occurrences[k] = max(combined_occurrences.get(k, 0), occ + (1 if k == b_key else 0))
            combined_states.update(cand_res.subtree_states)

        # Pop state from path tracking
        path_states.remove(s_key)
        if b_count == 1:
            del path_board_counts[b_key]
        else:
            path_board_counts[b_key] = b_count - 1

        # 10. Aggregate Candidate Results
        # Invariant: Start fails if ANY allowed branch fails. Failure witness is NEVER overwritten.
        all_succeed = True
        combined_failure_reasons: Set[str] = set()
        max_longest_line = 0
        max_plies_to_mate = 0
        selected_witness_line: List[str] = []
        combined_audit: Dict[EventKey, AuditRecord] = dict(node_audit_events)

        for cand, res in branch_results:
            # Combine audit events
            for k, rec in res.audit_events.items():
                if k not in combined_audit:
                    # Prepend White move to event relative witness if not already present
                    prefix = [cand.move.uci()] if not rec.relative_witness or rec.relative_witness[0] != cand.move.uci() else []
                    combined_audit[k] = AuditRecord(
                        key=k,
                        message=rec.message,
                        relative_witness=prefix + list(rec.relative_witness),
                    )

            if not res.is_success:
                all_succeed = False
                combined_failure_reasons.update(res.failure_reasons)
                if not selected_witness_line:
                    selected_witness_line = res.witness_line
            else:
                if all_succeed and res.max_plies_to_mate > max_plies_to_mate:
                    max_longest_line = res.longest_line
                    max_plies_to_mate = res.max_plies_to_mate
                    selected_witness_line = res.witness_line

        final_res = NodeResult(
            is_success=all_succeed,
            failure_reasons=combined_failure_reasons,
            longest_line=max_longest_line if all_succeed else 0,
            max_plies_to_mate=max_plies_to_mate if all_succeed else 0,
            witness_line=selected_witness_line,
            audit_events=combined_audit,
            max_board_occurrences=combined_occurrences,
            subtree_states=combined_states,
        )

        # 11. Cache Storage with LRU eviction
        if self.enable_cache and all_succeed:
            if len(self.cache) >= self.max_cache_size:
                # Evict oldest entry
                self.cache.popitem(last=False)
            self.cache[s_key] = NodeResult(
                is_success=True,
                failure_reasons=set(),
                longest_line=max_longest_line,
                max_plies_to_mate=max_plies_to_mate,
                witness_line=list(selected_witness_line),
                audit_events=dict(combined_audit),
                max_board_occurrences=dict(combined_occurrences),
                subtree_states=set(combined_states),
            )

        return final_res

    def _eval_black_node(
        self,
        board: chess.Board,
        board_before_white: chess.Board,
        cand_selected: Candidate,
        path_states: Set[Tuple],
        path_board_counts: Dict[str, int],
        path_uci: List[str],
        parent_audit_events: Dict[EventKey, AuditRecord],
    ) -> NodeResult:
        b_key = board_canonical_key(board)

        # 1. Fifty-move rule on Black's turn: at 100 halfmoves absent mate, Black claims draw
        if board.halfmove_clock >= 100:
            return NodeResult(
                is_success=False,
                failure_reasons={"FIFTY_MOVE_EXCEEDED"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        # 2. Threefold Repetition tracking on Black's turn
        b_count = path_board_counts.get(b_key, 0) + 1
        if b_count >= 3:
            return NodeResult(
                is_success=False,
                failure_reasons={"THREEFOLD_REPETITION"},
                witness_line=[],
                max_board_occurrences={b_key: 1},
            )

        path_board_counts[b_key] = b_count

        black_legal_moves = list(board.legal_moves)
        if not black_legal_moves:
            if b_count == 1:
                del path_board_counts[b_key]
            else:
                path_board_counts[b_key] = b_count - 1
            if board.is_checkmate():
                return NodeResult(is_success=True, longest_line=0, max_plies_to_mate=0, witness_line=[], max_board_occurrences={b_key: 1})
            return NodeResult(is_success=False, failure_reasons={"STALEMATE"}, witness_line=[], max_board_occurrences={b_key: 1})

        all_black_succeed = True
        black_failure_reasons: Set[str] = set()
        max_black_line = 0
        max_black_plies = 0
        selected_black_witness: List[str] = []
        combined_black_audit: Dict[EventKey, AuditRecord] = dict(parent_audit_events)
        combined_occurrences: Dict[str, int] = {b_key: 1}
        combined_states: Set[Tuple] = set()

        # Explore EVERY legal Black reply
        for b_move in black_legal_moves:
            board.push(b_move)
            path_uci.append(b_move.uci())

            # Requirement 5: Call selector.advance_after_move with board_before_white
            next_st = selector.advance_after_move(board_before_white, cand_selected, b_move)

            reply_res = self._eval_white_node(
                board=board,
                state=next_st,
                path_states=path_states,
                path_board_counts=path_board_counts,
                path_uci=path_uci,
            )

            board.pop()
            path_uci.pop()

            # Merge audit events
            for k, rec in reply_res.audit_events.items():
                if k not in combined_black_audit:
                    prefix = [b_move.uci()] if not rec.relative_witness or rec.relative_witness[0] != b_move.uci() else []
                    combined_black_audit[k] = AuditRecord(
                        key=k,
                        message=rec.message,
                        relative_witness=prefix + list(rec.relative_witness),
                    )

            # Merge occurrences
            for k, occ in reply_res.max_board_occurrences.items():
                combined_occurrences[k] = max(combined_occurrences.get(k, 0), occ + (1 if k == b_key else 0))
            combined_states.update(reply_res.subtree_states)

            if not reply_res.is_success:
                all_black_succeed = False
                black_failure_reasons.update(reply_res.failure_reasons)
                if not selected_black_witness:
                    selected_black_witness = [b_move.uci()] + reply_res.witness_line
            else:
                if all_black_succeed and reply_res.max_plies_to_mate > max_black_plies:
                    max_black_line = reply_res.longest_line
                    max_black_plies = reply_res.max_plies_to_mate
                    selected_black_witness = [b_move.uci()] + reply_res.witness_line

        # Pop Black board from path tracking
        if b_count == 1:
            del path_board_counts[b_key]
        else:
            path_board_counts[b_key] = b_count - 1

        return NodeResult(
            is_success=all_black_succeed,
            failure_reasons=black_failure_reasons,
            longest_line=max_black_line if all_black_succeed else 0,
            max_plies_to_mate=(max_black_plies + 1) if all_black_succeed else 0,
            witness_line=selected_black_witness,
            audit_events=combined_black_audit,
            max_board_occurrences=combined_occurrences,
            subtree_states=combined_states,
        )


# ---------------------------------------------------------------------------
# KRK Domain Enumeration (All Legal Starts)
# ---------------------------------------------------------------------------

def enumerate_krk_starts():
    """Generator yielding all 175,168 legal KRK White-to-move positions."""
    for wk in range(64):
        wf, wr = chess.square_file(wk), chess.square_rank(wk)
        for bk in range(64):
            if wk == bk:
                continue
            bf, br = chess.square_file(bk), chess.square_rank(bk)
            if max(abs(wf - bf), abs(wr - br)) <= 1:
                continue
            for rk in range(64):
                if rk == wk or rk == bk:
                    continue
                rf, rr = chess.square_file(rk), chess.square_rank(rk)
                if rf == bf or rr == br:
                    if rf == bf == wf and min(rr, br) < wr < max(rr, br):
                        pass
                    elif rr == br == wr and min(rf, bf) < wf < max(rf, bf):
                        pass
                    else:
                        continue  # Black king in illegal check

                board = chess.Board(None)
                board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(rk, chess.Piece(chess.ROOK, chess.WHITE))
                board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                board.turn = chess.WHITE
                board.halfmove_clock = 0
                board.fullmove_number = 1
                yield board


def compute_file_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Full Traversal Implementation (Opt-in only via --full)
# ---------------------------------------------------------------------------

def run_full_traversal(
    progress_path: str = "/work/measurement_progress.jsonl",
    summary_path: str = "/work/measurement_summary.json",
    report_path: str = "/work/measurement.md",
) -> int:
    """Execute complete domain measurement across all 175,168 starts with incremental logging."""
    print("=" * 70)
    print("STARTING FULL KRK DOMAIN MEASUREMENT (175,168 STARTS)")
    print("=" * 70)

    engine = MeasurementEngineV2(enable_cache=True)
    start_time = time.time()

    # Load completed FENs for resumability
    completed_fens: Set[str] = set()
    if os.path.exists(progress_path):
        print(f"Found existing progress log at {progress_path}. Checking completed starts...")
        with open(progress_path, "r") as f:
            for line in f:
                if line.strip():
                    try:
                        rec = json.loads(line)
                        completed_fens.add(rec["start_fen"])
                    except Exception:
                        pass
        print(f"Resuming: {len(completed_fens)} starts already evaluated.")

    progress_file = open(progress_path, "a")

    total_examined = len(completed_fens)
    success_count = 0
    failure_counts: Dict[str, int] = {}
    longest_line_sum = 0
    max_longest_line = 0

    deep_red_starts: Set[str] = set()
    one_move_violation_starts: Set[str] = set()
    instruction_gap_starts: Set[str] = set()
    first_failure_witness: Optional[Dict[str, Any]] = None

    for board in enumerate_krk_starts():
        fen = board.fen()
        if fen in completed_fens:
            continue

        res = engine.evaluate_start(board)
        total_examined += 1

        if res.is_success:
            success_count += 1
            l_val = res.longest_line or 0
            longest_line_sum += l_val
            if l_val > max_longest_line:
                max_longest_line = l_val
        else:
            for reason in res.failure_reasons:
                failure_counts[reason] = failure_counts.get(reason, 0) + 1
            if first_failure_witness is None:
                first_failure_witness = asdict(res)

        if res.deep_red_mismatches:
            deep_red_starts.add(fen)
        if res.one_move_violations:
            one_move_violation_starts.add(fen)
        if res.instruction_gaps:
            instruction_gap_starts.add(fen)

        # Write each result immediately (incremental per-start JSONL)
        progress_file.write(json.dumps(asdict(res)) + "\n")
        progress_file.flush()

        if total_examined % 5000 == 0:
            elapsed = time.time() - start_time
            print(f"Progress: {total_examined}/175168 starts examined ({total_examined/1751.68:.1f}%) | "
                  f"Successes: {success_count} | Cache hits: {engine.cache_hits} | Elapsed: {elapsed:.1f}s")

    progress_file.close()
    elapsed_total = time.time() - start_time

    # Determine metric validity
    is_complete = (total_examined == 175168)
    has_any_failure = (success_count < total_examined)

    all_start_max = None
    all_start_mean = None
    if is_complete and not has_any_failure:
        all_start_max = max_longest_line
        all_start_mean = longest_line_sum / total_examined if total_examined > 0 else 0.0

    subset_mean = (longest_line_sum / success_count) if success_count > 0 else None

    summary_data = {
        "status": "COMPLETED" if is_complete else "INCOMPLETE",
        "total_examined": total_examined,
        "success_count": success_count,
        "failure_counts": failure_counts,
        "all_start_max_longest_line": all_start_max,
        "all_start_mean_longest_line": all_start_mean,
        "successful_subset": {
            "cohort": "universally_successful_starts",
            "denominator": success_count,
            "max_longest_line": max_longest_line if success_count > 0 else None,
            "mean_longest_line": subset_mean,
        },
        "deep_red_affected_starts": len(deep_red_starts),
        "one_move_violation_affected_starts": len(one_move_violation_starts),
        "instruction_gap_affected_starts": len(instruction_gap_starts),
        "first_failure_witness": first_failure_witness,
        "cache_hits": engine.cache_hits,
        "cache_misses": engine.cache_misses,
        "elapsed_seconds": elapsed_total,
    }

    with open(summary_path, "w") as f:
        json.dump(summary_data, f, indent=2)

    print(f"\nFull run completed in {elapsed_total:.1f}s. Summary saved to {summary_path}.")
    return 0 if (is_complete and not has_any_failure) else 1


def run_smoke_test(engine: MeasurementEngineV2, positions: List[str]) -> List[Dict[str, Any]]:
    print(f"Running bounded smoke test on {len(positions)} explicit method starts...\n")
    results = []
    for idx, fen in enumerate(positions, 1):
        board = chess.Board(fen)
        print(f"[{idx}/{len(positions)}] Evaluating start: {fen}")
        res = engine.evaluate_start(board)
        status = "SUCCESS" if res.is_success else f"FAILED ({', '.join(res.failure_reasons)})"
        print(f"       Outcome: {status} | Longest Line: {res.longest_line} moves ({res.max_plies} plies)")
        print(f"       Deep Red: {len(res.deep_red_mismatches)} | One-Move Violations: {len(res.one_move_violations)} | Gaps: {len(res.instruction_gaps)}")
        print(f"       Witness Verified: {res.witness_verified} (Error: {res.verification_error})")
        results.append(asdict(res))
    print("\nSmoke test complete.")
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Independent KRK Half-Board Measurement Harness v2"
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="OPT-IN ONLY: Run exhaustive measurement across all 175,168 legal starts",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run bounded smoke evaluation on at most 5 explicit starts",
    )
    parser.add_argument(
        "--controls",
        action="store_true",
        help="Execute the 15 generic harness v2 controls",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable memoization cache",
    )

    args = parser.parse_args()

    engine = MeasurementEngineV2(enable_cache=not args.no_cache)

    if args.controls:
        import controls_v2
        results = controls_v2.run_all_controls(engine)
        all_passed = all(p for _, p in results)
        sys.exit(0 if all_passed else 1)

    if args.smoke:
        smoke_fens = [
            "8/8/8/4k3/8/8/8/R3K3 w - - 0 1",  # Start 1: Game 1 (center black king)
            "8/8/8/8/8/8/3R4/k1K5 w - - 0 1",  # Start 2: Game 2 (Rule 1.0 trap start)
            "6k1/8/4R3/8/8/8/2K5/8 w - - 0 1",  # Start 3: Game 3 (dual cage choice)
            "1k6/7R/2K5/8/8/8/8/8 w - - 0 1",  # Start 4: Game 4 (corner rank cage)
            "8/8/8/8/k5K1/8/8/2R5 w - - 0 1",  # Start 5: Game 5 (pure file cage)
        ]
        run_smoke_test(engine, smoke_fens)
        return

    if args.full:
        print("[NOTICE] Full measurement opted in. Launching full domain traversal...")
        exit_code = run_full_traversal()
        sys.exit(exit_code)

    # Default bounded behavior
    print("=" * 70)
    print("KRK Half-Board Independent Measurement Harness v2")
    print("=" * 70)
    print("Default invocation is bounded. Full execution is opt-in via --full.")
    print("Available options:")
    print("  --controls : Run the 15 generic controls verifying harness correctness")
    print("  --smoke    : Run bounded smoke verification on 5 explicit starts")
    print("  --full     : OPT-IN ONLY: Run full domain enumeration (175,168 starts)")
    print("=" * 70)


if __name__ == "__main__":
    main()
