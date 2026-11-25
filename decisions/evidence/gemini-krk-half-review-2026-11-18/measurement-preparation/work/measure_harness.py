"""
Generic Independent Measurement Harness for KRK Half-Board Method
==================================================================
Supports both the original frozen selector (krk.py) and the revised selector (krk_v2.py).
Evaluates every permitted White choice and every legal Black reply.
Audits chess outcomes, repetition on both turns, 50-move limit, DEEP RED mismatches,
one-move claims, and instruction gaps.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Any, Set
import time
import json
import chess

# Import both selectors
import krk as original_selector
import krk_v2 as revised_selector


@dataclass
class BranchResult:
    is_success: bool
    remaining_w_moves: int
    failure_reason: Optional[str] = None
    failure_witness: List[str] = field(default_factory=list)
    longest_witness: List[str] = field(default_factory=list)
    deep_red_mismatches: List[Dict[str, Any]] = field(default_factory=list)
    one_move_violations: List[Dict[str, Any]] = field(default_factory=list)
    instruction_gaps: List[Dict[str, Any]] = field(default_factory=list)
    both_turn_repetitions: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class MeasurementAudit:
    start_fen: str
    selector_scope: str
    is_success: bool
    longest_line: Optional[int]  # None if failed
    failure_reason: Optional[str] = None
    failure_witness: Optional[List[str]] = None
    longest_line_witness: Optional[List[str]] = None
    deep_red_mismatches: List[Dict[str, Any]] = field(default_factory=list)
    one_move_violations: List[Dict[str, Any]] = field(default_factory=list)
    instruction_gaps: List[Dict[str, Any]] = field(default_factory=list)
    both_turn_repetitions: List[Dict[str, Any]] = field(default_factory=list)
    nodes_evaluated: int = 0
    duration_sec: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "start_fen": self.start_fen,
            "selector_scope": self.selector_scope,
            "is_success": self.is_success,
            "longest_line": self.longest_line,
            "failure_reason": self.failure_reason,
            "failure_witness": self.failure_witness,
            "longest_line_witness": self.longest_line_witness,
            "deep_red_mismatches_count": len(self.deep_red_mismatches),
            "deep_red_mismatches": self.deep_red_mismatches,
            "one_move_violations_count": len(self.one_move_violations),
            "one_move_violations": self.one_move_violations,
            "instruction_gaps_count": len(self.instruction_gaps),
            "instruction_gaps": self.instruction_gaps,
            "both_turn_repetitions_count": len(self.both_turn_repetitions),
            "nodes_evaluated": self.nodes_evaluated,
            "duration_sec": round(self.duration_sec, 4),
        }


STARRED_RULES = {
    '0.1.1', '0.1.2', '0.1.3',
    '0.2.1', '0.2.2', '0.2.3',
    '2.R1', '2.R2', '2.R3', '2.R4', '2.R5', '2.R6', '2.R7',
    '2.F1', '2.F2', '2.F3', '2.F4', '2.F5', '2.F6', '2.F7',
    '2.R5.step1', '2.R5.step2', '2.F5.step1', '2.F5.step2'
}

EXPLICIT_MATE_AUTHORIZED_RULES = {
    '0.1.3', '0.2.3', '2.R5.step2', '2.F5.step2'
}


class KRKMeasurementHarness:
    """
    Generic independent measurement harness for KRK half-board methods.
    """
    def __init__(self, selector_type: str = "revised"):
        assert selector_type in ("original", "revised"), f"Unknown selector {selector_type}"
        self.selector_type = selector_type
        self.scope_label = "original_krk_v1" if selector_type == "original" else "revised_krk_v2"

    def get_candidate_choices(self, board: chess.Board, state: Any) -> Tuple[List[Any], Optional[str]]:
        """
        Retrieves candidate choices according to the chosen selector.
        Returns (list_of_choice_objects, error_string).
        """
        if self.selector_type == "original":
            moves, rule, next_st, info = original_selector.select_moves(board, state)
            err = info.get("error")
            if err:
                return [], err
            choices = []
            is_starred = (rule in STARRED_RULES or info.get("claimed_single_move", False))
            for m in moves:
                choices.append({
                    "move": m,
                    "rule": rule,
                    "next_state": next_st,
                    "claimed_single_move": is_starred,
                    "info": info
                })
            return choices, None
        else:
            raw_choices = revised_selector.select_all_candidates(board, state)
            choices = []
            for c in raw_choices:
                is_starred = (c.rule in STARRED_RULES or c.info.get("claimed_single_move", False))
                choices.append({
                    "move": c.move,
                    "rule": c.rule,
                    "next_state": c.next_state,
                    "claimed_single_move": is_starred,
                    "info": c.info
                })
            return choices, None

    def update_state_black(self, board: chess.Board, state: Any) -> Any:
        if self.selector_type == "original":
            return original_selector.update_state_after_black_reply(board, state)
        else:
            return revised_selector.update_state_after_black_reply(board, state)

    def evaluate_start(self, start_fen: str, max_halfmoves: int = 100) -> MeasurementAudit:
        t0 = time.time()
        board = chess.Board(start_fen)
        state = original_selector.KRKState() if self.selector_type == "original" else revised_selector.KRKState()

        node_count = 0
        memo: Dict[Tuple[str, Any], BranchResult] = {}

        # Top-level collections
        all_deep_red: List[Dict[str, Any]] = []
        all_one_move_viol: List[Dict[str, Any]] = []
        all_instruction_gaps: List[Dict[str, Any]] = []
        all_repetitions: List[Dict[str, Any]] = []

        def search(b: chess.Board, st: Any, path_boards: List[str], halfmove_clock: int, witness_prefix: List[str]) -> BranchResult:
            nonlocal node_count
            node_count += 1

            # 1. Fifty-move boundary check (100 half-moves)
            if halfmove_clock >= max_halfmoves:
                return BranchResult(
                    is_success=False,
                    remaining_w_moves=0,
                    failure_reason="fifty_move_limit",
                    failure_witness=witness_prefix + ["[50-move limit reached: 100 halfmoves]"]
                )

            # 2. Both-turn board repetition on current path
            curr_b_fen = b.board_fen()
            occ_count = path_boards.count(curr_b_fen)
            if occ_count >= 2:
                # 3rd occurrence on path -> threefold repetition draw
                rep_record = {"board_fen": curr_b_fen, "occurrences": 3, "turn": "white", "fen": b.fen()}
                return BranchResult(
                    is_success=False,
                    remaining_w_moves=0,
                    failure_reason="threefold_repetition",
                    failure_witness=witness_prefix + [f"[Threefold repetition on White turn: {curr_b_fen}]"],
                    both_turn_repetitions=[rep_record]
                )
            elif occ_count == 1:
                # 2nd occurrence: noted for audit, but not a draw
                all_repetitions.append({"board_fen": curr_b_fen, "occurrences": 2, "turn": "white", "fen": b.fen()})

            # Check memoization (scoped per-start to ensure zero cross-start leak)
            # Use tuple of state fields so both frozen and mutable KRKState dataclasses are hashable
            st_key = (st.phase, st.direction, st.continuation_rule, st.manoeuvre_rule, st.manoeuvre_step) if st else None
            state_key = (curr_b_fen, st_key)
            if curr_b_fen not in path_boards[:-1] and state_key in memo:
                cached = memo[state_key]
                # If cached was successful, use it directly
                if cached.is_success:
                    return cached

            # 3. White candidate generation
            choices, err = self.get_candidate_choices(b, st)

            if err:
                gap_rec = {"rule": "None", "fen": b.fen(), "witness": witness_prefix, "error": err}
                all_instruction_gaps.append(gap_rec)
                return BranchResult(
                    is_success=False,
                    remaining_w_moves=0,
                    failure_reason=f"instruction_gap: {err}",
                    failure_witness=witness_prefix + [f"[Instruction gap: {err}]"],
                    instruction_gaps=[gap_rec]
                )

            if not choices:
                return BranchResult(
                    is_success=False,
                    remaining_w_moves=0,
                    failure_reason="missing_moves",
                    failure_witness=witness_prefix + [f"[No candidate move supplied at {b.fen()}]"]
                )

            # Audit one-move claims
            rules_seen: Dict[str, int] = {}
            for c in choices:
                r = c["rule"]
                rules_seen[r] = rules_seen.get(r, 0) + 1

            for r, count in rules_seen.items():
                if r in STARRED_RULES and count != 1:
                    viol = {"rule": r, "fen": b.fen(), "candidate_count": count, "witness": witness_prefix}
                    all_one_move_viol.append(viol)

            max_sub_moves = 0
            best_longest_witness: List[str] = []
            node_deep_red: List[Dict[str, Any]] = []
            node_gaps: List[Dict[str, Any]] = []
            node_reps: List[Dict[str, Any]] = []

            # 4. Explore EVERY permitted White candidate choice
            for c in choices:
                wm = c["move"]
                r = c["rule"]
                next_st = c["next_state"]
                w_san = b.san(wm)
                step_witness = witness_prefix + [f"{w_san} ({r})"]

                # Verify move legality
                if wm not in b.legal_moves:
                    return BranchResult(
                        is_success=False,
                        remaining_w_moves=0,
                        failure_reason=f"illegal_move: {w_san} under rule {r}",
                        failure_witness=step_witness + ["[Illegal move chosen]"]
                    )

                b_after_w = b.copy(stack=False)
                b_after_w.push(wm)

                # Check if White move ends the game
                if b_after_w.is_checkmate():
                    # Audit DEEP RED continuation mismatch
                    is_authorized = False
                    if r in EXPLICIT_MATE_AUTHORIZED_RULES:
                        is_authorized = True
                    elif r in ('2.R4', '2.F4'):
                        bk_sq = b_after_w.king(chess.BLACK)
                        coord = chess.square_rank(bk_sq) if '2.R4' in r else chess.square_file(bk_sq)
                        if coord in (0, 7):
                            is_authorized = True

                    if not is_authorized:
                        mismatch = {
                            "rule": r,
                            "fen": b.fen(),
                            "move": w_san,
                            "witness": step_witness,
                            "reason": f"Move {w_san} delivered checkmate but rule {r} prescribes a continuation after Black reply"
                        }
                        node_deep_red.append(mismatch)
                        all_deep_red.append(mismatch)

                    if 1 > max_sub_moves:
                        max_sub_moves = 1
                        best_longest_witness = step_witness
                    continue

                if b_after_w.is_stalemate():
                    return BranchResult(
                        is_success=False,
                        remaining_w_moves=1,
                        failure_reason="stalemate",
                        failure_witness=step_witness + ["[Stalemate]"]
                    )

                # Both-turn repetition check after White move
                w_board_key = b_after_w.board_fen()
                w_occ = path_boards.count(w_board_key)
                if w_occ >= 2:
                    rep_rec = {"board_fen": w_board_key, "occurrences": 3, "turn": "black", "fen": b_after_w.fen()}
                    return BranchResult(
                        is_success=False,
                        remaining_w_moves=1,
                        failure_reason="threefold_repetition",
                        failure_witness=step_witness + [f"[Threefold repetition after White move: {w_board_key}]"],
                        both_turn_repetitions=[rep_rec]
                    )
                elif w_occ == 1:
                    all_repetitions.append({"board_fen": w_board_key, "occurrences": 2, "turn": "black", "fen": b_after_w.fen()})

                # Check loss of rook
                wr_after = b_after_w.pieces(chess.ROOK, chess.WHITE)
                if not wr_after:
                    return BranchResult(
                        is_success=False,
                        remaining_w_moves=1,
                        failure_reason="loss_of_rook",
                        failure_witness=step_witness + ["[Loss of rook]"]
                    )

                # 5. Explore EVERY legal Black reply
                black_legal = list(b_after_w.legal_moves)
                if not black_legal:
                    # Should be mate or stalemate, already handled
                    return BranchResult(
                        is_success=False,
                        remaining_w_moves=1,
                        failure_reason="black_no_moves",
                        failure_witness=step_witness + ["[Black has no legal moves]"]
                    )

                choice_max_moves = 0
                choice_longest_witness: List[str] = []

                for bm in black_legal:
                    b_san = b_after_w.san(bm)
                    b_after_b = b_after_w.copy(stack=False)
                    b_after_b.push(bm)

                    # Update method memory
                    next_st_after_b = self.update_state_black(b_after_b, next_st)
                    b_board_key = b_after_b.board_fen()

                    # Recurse
                    sub_res = search(
                        b_after_b,
                        next_st_after_b,
                        path_boards + [w_board_key, b_board_key],
                        halfmove_clock + 2,
                        step_witness + [b_san]
                    )

                    # If ANY Black reply fails to reach checkmate, this White choice fails!
                    if not sub_res.is_success:
                        return sub_res

                    node_deep_red.extend(sub_res.deep_red_mismatches)
                    node_gaps.extend(sub_res.instruction_gaps)
                    node_reps.extend(sub_res.both_turn_repetitions)

                    total_branch_moves = 1 + sub_res.remaining_w_moves
                    if total_branch_moves > choice_max_moves:
                        choice_max_moves = total_branch_moves
                        choice_longest_witness = sub_res.longest_witness

                if choice_max_moves > max_sub_moves:
                    max_sub_moves = choice_max_moves
                    best_longest_witness = choice_longest_witness

            res = BranchResult(
                is_success=True,
                remaining_w_moves=max_sub_moves,
                longest_witness=best_longest_witness,
                deep_red_mismatches=node_deep_red,
                instruction_gaps=node_gaps,
                both_turn_repetitions=node_reps
            )

            # Safe memoization: only cache if current board not in path ancestors
            if curr_b_fen not in path_boards[:-1]:
                memo[state_key] = res
            return res

        top_res = search(board, state, [board.board_fen()], 0, [])
        duration = time.time() - t0

        return MeasurementAudit(
            start_fen=start_fen,
            selector_scope=self.scope_label,
            is_success=top_res.is_success,
            longest_line=top_res.remaining_w_moves if top_res.is_success else None,
            failure_reason=top_res.failure_reason,
            failure_witness=top_res.failure_witness if not top_res.is_success else None,
            longest_line_witness=top_res.longest_witness if top_res.is_success else None,
            deep_red_mismatches=all_deep_red,
            one_move_violations=all_one_move_viol,
            instruction_gaps=all_instruction_gaps,
            both_turn_repetitions=all_repetitions,
            nodes_evaluated=node_count,
            duration_sec=duration
        )


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Independent KRK Measurement Harness")
    parser.add_argument("--selector", choices=["original", "revised"], default="revised", help="Selector implementation scope")
    parser.add_argument("--fen", default="8/8/8/3k4/8/8/8/R3K3 w - - 0 1", help="Test start FEN")
    args = parser.parse_args()

    harness = KRKMeasurementHarness(selector_type=args.selector)
    print(f"Running test on FEN: {args.fen} using selector scope: {harness.scope_label}...")
    audit = harness.evaluate_start(args.fen)
    print(json.dumps(audit.to_dict(), indent=2))


if __name__ == "__main__":
    main()
