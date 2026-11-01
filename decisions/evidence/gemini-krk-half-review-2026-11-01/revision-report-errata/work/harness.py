#!/usr/bin/env python3
"""Independent Measurement Harness for KRK Half-Board Method.

Measures the frozen selector (selector.py) across the full KRK domain or bounded subsets.
Implements:
- Complete AND/OR game tree traversal over all permitted White candidates and all legal Black replies.
- Exact threefold board repetition detection and cycle detection across distinct method states.
- Separation of chess outcome success, continuation audit (DEEP RED), and one-move claims (*).
- Strict non-invention: no depth cutoffs to replace draw checks, no arbitrary pruning, no silent repairs.
- Safe memoization preserving all descendant audit events below cached ancestors.
- Explicit opt-in CLI (--full) with bounded default behavior.
"""

from __future__ import annotations

import argparse
import copy
from dataclasses import dataclass, field, asdict
import hashlib
import json
import os
import sys
import time
from typing import Dict, List, Optional, Set, Tuple, Any

# Ensure local workspace is in python path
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

# Rules marked with (*) claiming exactly one move in instructions.md
STARRED_RULES = {
    "1.0",
    "2.R1", "2.R2", "2.R3", "2.R4", "2.R5", "2.R6",
    "2.F1", "2.F2", "2.F3", "2.F4", "2.F5", "2.F6",
}

# Rules that explicitly authorize game termination upon checkmate
EXPLICIT_TERMINAL_RULES = {
    # 2.R4: "A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."
    ("2.R4", "rank", 1),
    ("2.R4", "rank", 8),
    # 2.F4: "A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."
    ("2.F4", "file", 1),
    ("2.F4", "file", 8),
}


def is_explicitly_authorized_mate(rule: str, board_after: chess.Board, direction: Optional[str]) -> bool:
    """Check if checkmate delivered by rule is explicitly authorized to terminate by instructions."""
    bk = board_after.king(chess.BLACK)
    if bk is None:
        return False
    f_b = chess.square_file(bk) + 1
    r_b = chess.square_rank(bk) + 1

    if rule == "2.R4" and r_b in (1, 8):
        return True
    if rule == "2.F4" and f_b in (1, 8):
        return True
    return False


@dataclass
class AuditEvent:
    event_type: str        # "DEEP_RED", "ONE_MOVE_VIOLATION", "INSTRUCTION_GAP"
    rule: str
    fen: str
    message: str
    witness_line: List[str] = field(default_factory=list)


@dataclass
class NodeResult:
    is_success: bool
    failure_reasons: Set[str] = field(default_factory=set)
    longest_line: int = 0  # Number of White moves to checkmate along longest branch
    witness_line: List[str] = field(default_factory=list)  # UCI moves
    audit_events: List[AuditEvent] = field(default_factory=list)
    visited_boards: Set[str] = field(default_factory=set)  # Board FENs in subtree without move counts


@dataclass
class StartResult:
    start_fen: str
    is_success: bool
    failure_reasons: List[str] = field(default_factory=list)
    longest_line: Optional[int] = None
    witness_line: List[str] = field(default_factory=list)
    deep_red_mismatches: List[Dict[str, Any]] = field(default_factory=list)
    one_move_violations: List[Dict[str, Any]] = field(default_factory=list)
    instruction_gaps: List[Dict[str, Any]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# State and Board Representation for Repetition & Cache
# ---------------------------------------------------------------------------

def board_canonical_key(board: chess.Board) -> str:
    """Return board position representation (piece placement + side to move)."""
    # EP and castling do not exist in KRK; halfmove clock ignored for threefold identity
    return f"{board.board_fen()} { 'w' if board.turn == chess.WHITE else 'b' }"


def state_cache_key(board: chess.Board, state: MethodState) -> Tuple[str, Optional[int], Optional[str], Optional[str], Optional[int]]:
    return (
        board_canonical_key(board),
        state.phase,
        state.direction,
        state.next_rule,
        state.proceed_to_phase,
    )


# ---------------------------------------------------------------------------
# Core Traversal and Evaluation Engine
# ---------------------------------------------------------------------------

class MeasurementEngine:
    def __init__(self, enable_cache: bool = True):
        self.enable_cache = enable_cache
        self.cache: Dict[Tuple, NodeResult] = {}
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

        # Path tracking for cycle and repetition detection
        path_states: Set[Tuple] = set()
        path_board_counts: Dict[str, int] = {}
        path_uci: List[str] = []

        node_res = self._eval_white_node(
            board=board,
            state=start_state,
            white_moves_made=0,
            path_states=path_states,
            path_board_counts=path_board_counts,
            path_uci=path_uci,
        )

        deep_red_list = [asdict(e) for e in node_res.audit_events if e.event_type == "DEEP_RED"]
        one_move_list = [asdict(e) for e in node_res.audit_events if e.event_type == "ONE_MOVE_VIOLATION"]
        gap_list = [asdict(e) for e in node_res.audit_events if e.event_type == "INSTRUCTION_GAP"]

        return StartResult(
            start_fen=start_fen,
            is_success=node_res.is_success,
            failure_reasons=sorted(list(node_res.failure_reasons)),
            longest_line=node_res.longest_line if node_res.is_success else None,
            witness_line=node_res.witness_line,
            deep_red_mismatches=deep_red_list,
            one_move_violations=one_move_list,
            instruction_gaps=gap_list,
        )

    def _eval_white_node(
        self,
        board: chess.Board,
        state: MethodState,
        white_moves_made: int,
        path_states: Set[Tuple],
        path_board_counts: Dict[str, int],
        path_uci: List[str],
    ) -> NodeResult:
        # 1. 50-move rule enforcement (White moves limit)
        if white_moves_made > 50:
            return NodeResult(
                is_success=False,
                failure_reasons={"FIFTY_MOVE_EXCEEDED"},
                witness_line=list(path_uci),
            )

        # 2. Board repetition tracking
        b_key = board_canonical_key(board)
        b_count = path_board_counts.get(b_key, 0) + 1
        if b_count >= 3:
            return NodeResult(
                is_success=False,
                failure_reasons={"THREEFOLD_REPETITION"},
                witness_line=list(path_uci),
            )

        # 3. Direct cycle detection on (board, state)
        s_key = state_cache_key(board, state)
        if s_key in path_states:
            return NodeResult(
                is_success=False,
                failure_reasons={"CYCLE"},
                witness_line=list(path_uci),
            )

        # 4. Check memoization cache (if enabled and safe)
        if self.enable_cache and s_key in self.cache:
            cached = self.cache[s_key]
            # Invariant check: ensure no board in cached subtree creates a 3rd repetition with path history
            can_use_cache = True
            for sub_b in cached.visited_boards:
                if path_board_counts.get(sub_b, 0) >= 2:
                    can_use_cache = False
                    break
            if can_use_cache:
                self.cache_hits += 1
                # Return deep copy of cached result with current path prepended to witness
                return NodeResult(
                    is_success=cached.is_success,
                    failure_reasons=set(cached.failure_reasons),
                    longest_line=cached.longest_line,
                    witness_line=path_uci + cached.witness_line,
                    audit_events=list(cached.audit_events),
                    visited_boards=set(cached.visited_boards),
                )

        self.cache_misses += 1

        # 5. Check White piece presence (loss of rook)
        if not board.pieces(chess.ROOK, chess.WHITE):
            return NodeResult(
                is_success=False,
                failure_reasons={"ROOK_LOST"},
                witness_line=list(path_uci),
            )

        # 6. Candidate selection from selector.py (pass board copy to protect move_stack)
        try:
            candidates = selector.select_candidates(board.copy(), state)
        except InstructionGapError as e:
            gap_event = AuditEvent(
                event_type="INSTRUCTION_GAP",
                rule=e.rule,
                fen=board.fen(),
                message=e.message,
                witness_line=list(path_uci),
            )
            return NodeResult(
                is_success=False,
                failure_reasons={"INSTRUCTION_GAP"},
                witness_line=list(path_uci),
                audit_events=[gap_event],
                visited_boards={b_key},
            )

        if not candidates:
            return NodeResult(
                is_success=False,
                failure_reasons={"NO_CANDIDATE"},
                witness_line=list(path_uci),
                visited_boards={b_key},
            )

        # 7. Check One-Move Claim (*) on selecting rule
        node_audit_events: List[AuditEvent] = []
        selecting_rule = candidates[0].rule
        if selecting_rule in STARRED_RULES and len(candidates) != 1:
            node_audit_events.append(AuditEvent(
                event_type="ONE_MOVE_VIOLATION",
                rule=selecting_rule,
                fen=board.fen(),
                message=f"Rule {selecting_rule} marked (*) supplied {len(candidates)} candidates",
                witness_line=list(path_uci),
            ))

        # Push state onto path tracking
        path_states.add(s_key)
        path_board_counts[b_key] = b_count

        branch_results: List[Tuple[Candidate, NodeResult]] = []
        all_subtree_boards: Set[str] = {b_key}

        # 8. Explore EVERY permitted White candidate
        for cand in candidates:
            board.push(cand.move)
            path_uci.append(cand.move.uci())

            # Evaluate immediate outcome of White's move
            if board.is_checkmate():
                # Checkmate reached!
                # Audit for DEEP RED instruction/continuation mismatch
                if not is_explicitly_authorized_mate(cand.rule, board, cand.next_state.direction):
                    node_audit_events.append(AuditEvent(
                        event_type="DEEP_RED",
                        rule=cand.rule,
                        fen=board.fen(),
                        message=f"Rule {cand.rule} ended game without explicit termination authorization",
                        witness_line=list(path_uci),
                    ))
                cand_res = NodeResult(
                    is_success=True,
                    longest_line=1,
                    witness_line=[cand.move.uci()],
                    audit_events=list(node_audit_events),
                    visited_boards={b_key, board_canonical_key(board)},
                )
            elif board.is_stalemate():
                cand_res = NodeResult(
                    is_success=False,
                    failure_reasons={"STALEMATE"},
                    witness_line=list(path_uci),
                    audit_events=list(node_audit_events),
                    visited_boards={b_key, board_canonical_key(board)},
                )
            else:
                # Game continues; explore Black's replies
                cand_res = self._eval_black_node(
                    board=board,
                    cand_selected=cand,
                    white_moves_made=white_moves_made + 1,
                    path_states=path_states,
                    path_board_counts=path_board_counts,
                    path_uci=path_uci,
                    parent_audit_events=node_audit_events,
                )

            board.pop()
            path_uci.pop()
            branch_results.append((cand, cand_res))
            all_subtree_boards.update(cand_res.visited_boards)

        # Pop state from path tracking
        path_states.remove(s_key)
        if b_count == 1:
            del path_board_counts[b_key]
        else:
            path_board_counts[b_key] = b_count - 1

        # 9. Aggregate White Candidate Results
        # Requirement: "A start fails if any allowed branch fails; never hide an instruction gap or a drawing choice behind a successful mate."
        all_succeed = True
        combined_failure_reasons: Set[str] = set()
        max_longest_line = 0
        best_witness_line: List[str] = []
        combined_audit_events: List[AuditEvent] = list(node_audit_events)

        for cand, res in branch_results:
            combined_audit_events.extend(res.audit_events)
            if not res.is_success:
                all_succeed = False
                combined_failure_reasons.update(res.failure_reasons)
                if not best_witness_line:
                    best_witness_line = res.witness_line
            else:
                if res.longest_line > max_longest_line:
                    max_longest_line = res.longest_line
                    best_witness_line = res.witness_line

        final_res = NodeResult(
            is_success=all_succeed,
            failure_reasons=combined_failure_reasons,
            longest_line=max_longest_line if all_succeed else 0,
            witness_line=best_witness_line if not all_succeed else best_witness_line,
            audit_events=combined_audit_events,
            visited_boards=all_subtree_boards,
        )

        # 10. Store in cache (if enabled and winning without internal repetition)
        if self.enable_cache and all_succeed:
            # Store local witness relative to this node
            local_witness = best_witness_line[len(path_uci):] if len(best_witness_line) >= len(path_uci) else best_witness_line
            self.cache[s_key] = NodeResult(
                is_success=True,
                failure_reasons=set(),
                longest_line=max_longest_line,
                witness_line=local_witness,
                audit_events=list(combined_audit_events),
                visited_boards=all_subtree_boards,
            )

        return final_res

    def _eval_black_node(
        self,
        board: chess.Board,
        cand_selected: Candidate,
        white_moves_made: int,
        path_states: Set[Tuple],
        path_board_counts: Dict[str, int],
        path_uci: List[str],
        parent_audit_events: List[AuditEvent],
    ) -> NodeResult:
        # Track repetition on Black's turn
        b_key = board_canonical_key(board)
        b_count = path_board_counts.get(b_key, 0) + 1
        if b_count >= 3:
            return NodeResult(
                is_success=False,
                failure_reasons={"THREEFOLD_REPETITION"},
                witness_line=list(path_uci),
                audit_events=list(parent_audit_events),
                visited_boards={b_key},
            )

        path_board_counts[b_key] = b_count

        black_legal_moves = list(board.legal_moves)
        if not black_legal_moves:
            # Should have been handled after White's move
            if b_count == 1:
                del path_board_counts[b_key]
            else:
                path_board_counts[b_key] = b_count - 1
            if board.is_checkmate():
                return NodeResult(is_success=True, longest_line=0, witness_line=[], audit_events=list(parent_audit_events))
            return NodeResult(is_success=False, failure_reasons={"STALEMATE"}, witness_line=list(path_uci), audit_events=list(parent_audit_events))

        all_black_succeed = True
        black_failure_reasons: Set[str] = set()
        max_black_line = 0
        best_black_witness: List[str] = []
        combined_audit: List[AuditEvent] = list(parent_audit_events)
        subtree_boards: Set[str] = {b_key}

        # Explore EVERY legal Black reply
        for b_move in black_legal_moves:
            board.push(b_move)
            path_uci.append(b_move.uci())

            next_st = selector.advance_after_move(board, cand_selected, b_move)
            reply_res = self._eval_white_node(
                board=board,
                state=next_st,
                white_moves_made=white_moves_made,
                path_states=path_states,
                path_board_counts=path_board_counts,
                path_uci=path_uci,
            )

            board.pop()
            path_uci.pop()

            combined_audit.extend(reply_res.audit_events)
            subtree_boards.update(reply_res.visited_boards)

            if not reply_res.is_success:
                all_black_succeed = False
                black_failure_reasons.update(reply_res.failure_reasons)
                if not best_black_witness:
                    best_black_witness = reply_res.witness_line
            else:
                if reply_res.longest_line > max_black_line:
                    max_black_line = reply_res.longest_line
                    best_black_witness = reply_res.witness_line

        # Pop Black board from path tracking
        if b_count == 1:
            del path_board_counts[b_key]
        else:
            path_board_counts[b_key] = b_count - 1

        return NodeResult(
            is_success=all_black_succeed,
            failure_reasons=black_failure_reasons,
            longest_line=(1 + max_black_line) if all_black_succeed else 0,
            witness_line=best_black_witness,
            audit_events=combined_audit,
            visited_boards=subtree_boards,
        )


# ---------------------------------------------------------------------------
# KRK Domain Enumeration (All Legal Starts)
# ---------------------------------------------------------------------------

def enumerate_krk_starts():
    """Generator yielding all legal KRK White-to-move positions."""
    for wk in range(64):
        wf, wr = chess.square_file(wk), chess.square_rank(wk)
        for bk in range(64):
            if wk == bk:
                continue
            bf, br = chess.square_file(bk), chess.square_rank(bk)
            # Kings cannot be adjacent
            if max(abs(wf - bf), abs(wr - br)) <= 1:
                continue
            for rk in range(64):
                if rk == wk or rk == bk:
                    continue
                rf, rr = chess.square_file(rk), chess.square_rank(rk)
                # Black king cannot be attacked by rook on White's turn
                if rf == bf or rr == br:
                    # Check if White king blocks the rook attack
                    if rf == bf == wf and min(rr, br) < wr < max(rr, br):
                        pass  # White king shields Black king
                    elif rr == br == wr and min(rf, bf) < wf < max(rf, bf):
                        pass  # White king shields Black king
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


# ---------------------------------------------------------------------------
# File Hashes
# ---------------------------------------------------------------------------

def compute_file_sha256(filepath: str) -> str:
    """Compute exact SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# CLI & Execution Modes
# ---------------------------------------------------------------------------

def run_smoke_test(engine: MeasurementEngine, positions: List[str]) -> List[Dict[str, Any]]:
    print(f"Running bounded smoke test on {len(positions)} explicit method starts...\n")
    results = []
    for idx, fen in enumerate(positions, 1):
        board = chess.Board(fen)
        print(f"[{idx}/{len(positions)}] Evaluating start: {fen}")
        res = engine.evaluate_start(board)
        status = "SUCCESS" if res.is_success else f"FAILED ({', '.join(res.failure_reasons)})"
        print(f"       Outcome: {status} | Longest Line: {res.longest_line} moves")
        print(f"       Deep Red: {len(res.deep_red_mismatches)} | One-Move Violations: {len(res.one_move_violations)} | Gaps: {len(res.instruction_gaps)}")
        results.append(asdict(res))
    print("\nSmoke test complete.")
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Independent KRK Half-Board Measurement Harness (Preparation & Execution)"
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="OPT-IN ONLY: Run exhaustive measurement across all 175,168 legal starts (DO NOT RUN IN PREPARATION TURN)",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run bounded smoke evaluation on at most 5 explicit starts",
    )
    parser.add_argument(
        "--controls",
        action="store_true",
        help="Execute the 6 generic harness controls",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable memoization cache",
    )

    args = parser.parse_args()

    engine = MeasurementEngine(enable_cache=not args.no_cache)

    if args.controls:
        import controls
        controls.run_all_controls(engine)
        return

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
        print("[NOTICE] Full measurement opted in. Initializing full traversal...")
        # Full traversal loop will be executed when explicitly triggered by coordinator
        # In this preparation turn, we do NOT run full traversal.
        print("Full measurement execution is reserved for the full execution turn.")
        return

    # Default behavior: show help and status
    print("=" * 70)
    print("KRK Half-Board Independent Measurement Harness")
    print("=" * 70)
    print("Default invocation is bounded/help only. Full execution is opt-in via --full.")
    print("Available options:")
    print("  --controls : Run the 6 generic controls verifying harness correctness")
    print("  --smoke    : Run bounded smoke verification on 5 explicit starts")
    print("  --full     : OPT-IN ONLY: Run full domain enumeration (175,168 starts)")
    print("=" * 70)


if __name__ == "__main__":
    main()
