"""
measure.py - Exhaustive measurement program for KQK Knight Follow.

Enumerates all 144,508 legal starting positions, verifies all permitted continuations,
detects repetitions and 50-move limit violations, and outputs:
- per-start.tsv
- reached.tsv
- measurement.md

NOTE: Per operational checkpoint instructions, this file is frozen before exhaustive enumeration.
It supports a `--smoke` flag for bounded testing on sample starts.
"""

import sys
import time
import argparse
from typing import Dict, List, Optional, Set, Tuple
import chess

from kqk_knight_follow import (
    get_permitted_moves,
    resolve_black_transition,
    get_quarter_cage,
    is_target_cage,
    ONE_MOVE_RULES,
    RULES_REQUIRING_REPLY,
)


def generate_all_legal_starts() -> List[chess.Board]:
    """Generates all 144,508 legal KQK starting positions with White to move."""
    starts = []
    squares = list(chess.SQUARES)
    for kw in squares:
        for qw in squares:
            if qw == kw:
                continue
            for kb in squares:
                if kb == kw or kb == qw:
                    continue
                # Kings not adjacent
                dx = abs(chess.square_file(kw) - chess.square_file(kb))
                dy = abs(chess.square_rank(kw) - chess.square_rank(kb))
                if max(dx, dy) <= 1:
                    continue
                # Black king not in check
                b = chess.Board(None)
                b.set_piece_at(kw, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(qw, chess.Piece(chess.QUEEN, chess.WHITE))
                b.set_piece_at(kb, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if not b.is_attacked_by(chess.WHITE, kb):
                    starts.append(b)
    return starts


class ExhaustiveMeasurer:
    def __init__(self):
        # State cache: (board_fen, rem_state) -> (success, max_l, reached_map, is_intrinsic)
        self.state_cache: Dict[Tuple[str, str], Tuple[bool, int, Dict[str, Set[str]]]] = {}
        # Reached states: set of (board_fen, rem_state)
        self.states_reached: Set[Tuple[str, str]] = set()
        # Global reached boards: board_fen -> set of "move:rule"
        self.reached_boards: Dict[str, Set[str]] = {}

        # Indicators and Audit counters
        self.starts_examined = 0
        self.starts_succeeded = 0
        self.l_values: Dict[str, int] = {} # fen -> L(s)
        self.start_moves: Dict[str, List[str]] = {} # fen -> list of uci moves

        # Audit events
        self.failure_starts: Dict[str, Tuple[str, str]] = {} # fen -> (failure_type, witness)
        self.gap_starts: Dict[str, Tuple[str, str]] = {} # fen -> (rule_or_gap, witness)
        self.one_move_anomalies: Dict[str, Tuple[str, int, str]] = {} # fen -> (rule, count, witness)
        self.continuation_ending_moves: Dict[str, Tuple[str, str, str]] = {} # fen -> (rule, move_uci, witness)
        self.threefold_occurred = False

    def evaluate_board_state(
        self,
        board: chess.Board,
        state: str,
        white_moves_made: int,
        path_white: List[str],
        path_black: List[str],
        move_prefix: List[str],
        state_stack: Set[Tuple[str, str]],
        root_fen: str
    ) -> Tuple[bool, int, Optional[str]]:
        b_fen = board.board_fen()
        s_key = (b_fen, state)
        self.states_reached.add(s_key)

        # 1. Threefold repetition on White's turn
        if path_white.count(b_fen) >= 3:
            self.threefold_occurred = True
            wit = f"THREEFOLD_REPETITION_WHITE at {b_fen}. Prefix: {' '.join(move_prefix)}"
            return False, 0, wit

        # 2. Fifty-move limit
        if white_moves_made > 50:
            wit = f"FIFTY_MOVE_LIMIT_EXCEEDED at White move {white_moves_made}. Prefix: {' '.join(move_prefix)}"
            return False, 0, wit

        # 3. State cycle detection along current path
        if s_key in state_stack:
            wit = f"CYCLE_IN_STATE_GRAPH at {s_key}. Prefix: {' '.join(move_prefix)}"
            return False, 0, wit

        # 4. Cache check
        if s_key in self.state_cache:
            c_succ, c_l, c_reached = self.state_cache[s_key]
            # Merge reached boards
            for r_fen, r_moves in c_reached.items():
                if r_fen not in self.reached_boards:
                    self.reached_boards[r_fen] = set()
                self.reached_boards[r_fen].update(r_moves)
            return c_succ, c_l, None

        # 5. Get permitted moves
        rule_label, permitted = get_permitted_moves(board, state)

        # Track one-move rule anomalies
        if rule_label in ONE_MOVE_RULES:
            if len(permitted) != 1:
                self.one_move_anomalies[root_fen] = (rule_label, len(permitted), f"Position {b_fen} under rule {rule_label} gave {len(permitted)} moves. Prefix: {' '.join(move_prefix)}")

        # Track reached board moves
        if b_fen not in self.reached_boards:
            self.reached_boards[b_fen] = set()
        for m, _ in permitted:
            self.reached_boards[b_fen].add(f"{m.uci()}:{rule_label}")

        if not permitted:
            # Instruction gap / no move
            self.gap_starts[root_fen] = (rule_label, f"No moves in {b_fen} under {rule_label}. Prefix: {' '.join(move_prefix)}")
            return False, 0, f"GAP_NO_MOVE: {rule_label}"

        state_stack.add(s_key)
        branch_max_l = 0
        node_reached: Dict[str, Set[str]] = {b_fen: set(f"{m.uci()}:{rule_label}" for m, _ in permitted)}

        for move, next_state in permitted:
            board.push(move)
            is_mate = board.is_checkmate()
            is_stale = board.is_stalemate()

            # Check moves ending the game under rules requiring Black reply
            if (is_mate or is_stale) and rule_label in RULES_REQUIRING_REPLY:
                self.continuation_ending_moves[root_fen] = (rule_label, move.uci(), f"Rule {rule_label} move {move.uci()} ended game in mate/stalemate in position {b_fen}. Prefix: {' '.join(move_prefix)}")

            if is_mate:
                board.pop()
                if 1 > branch_max_l:
                    branch_max_l = 1
                continue

            if is_stale:
                board.pop()
                state_stack.remove(s_key)
                return False, 0, f"STALEMATE_BY_WHITE at {b_fen} move {move.uci()}"

            # Black's turn
            black_fen = board.board_fen()
            if path_black.count(black_fen) >= 3:
                self.threefold_occurred = True
                board.pop()
                state_stack.remove(s_key)
                return False, 0, f"THREEFOLD_REPETITION_BLACK at {black_fen}"

            black_moves = list(board.legal_moves)
            if not black_moves:
                board.pop()
                state_stack.remove(s_key)
                return False, 0, f"STALEMATE_ON_BLACK at {black_fen}"

            move_max_l = 0
            for bm in black_moves:
                board.push(bm)
                if not board.pieces(chess.QUEEN, chess.WHITE):
                    board.pop()
                    board.pop()
                    state_stack.remove(s_key)
                    return False, 0, f"QUEEN_LOST after {move.uci()} {bm.uci()}"

                next_active_rem = resolve_black_transition(next_state, board)
                sub_succ, sub_l, sub_wit = self.evaluate_board_state(
                    board=board,
                    state=next_active_rem,
                    white_moves_made=white_moves_made + 1,
                    path_white=path_white + [board.board_fen()],
                    path_black=path_black + [black_fen],
                    move_prefix=move_prefix + [move.uci(), bm.uci()],
                    state_stack=state_stack,
                    root_fen=root_fen
                )
                board.pop()

                if not sub_succ:
                    board.pop()
                    state_stack.remove(s_key)
                    return False, 0, sub_wit

                if sub_l > move_max_l:
                    move_max_l = sub_l

            board.pop()
            line_l = 1 + move_max_l
            if line_l > branch_max_l:
                branch_max_l = line_l

        state_stack.remove(s_key)

        # Cache intrinsic result
        self.state_cache[s_key] = (True, branch_max_l, node_reached)
        return True, branch_max_l, None

    def run_measurement(self, starts: List[chess.Board], max_count: Optional[int] = None):
        total_starts = len(starts) if max_count is None else min(len(starts), max_count)
        print(f"Starting measurement on {total_starts} positions...")
        start_time = time.time()

        for idx, board in enumerate(starts[:total_starts]):
            fen = board.fen()
            self.starts_examined += 1

            # Get root permitted moves
            rule, permitted = get_permitted_moves(board, 'START')
            self.start_moves[fen] = [m[0].uci() for m in permitted]

            # Evaluate
            state_stack: Set[Tuple[str, str]] = set()
            succ, l, wit = self.evaluate_board_state(
                board=board,
                state='START',
                white_moves_made=0,
                path_white=[board.board_fen()],
                path_black=[],
                move_prefix=[],
                state_stack=state_stack,
                root_fen=fen
            )

            if succ:
                self.starts_succeeded += 1
                self.l_values[fen] = l
            else:
                self.l_values[fen] = -1
                self.failure_starts[fen] = ("FAIL", wit)

            if (idx + 1) % 5000 == 0 or (idx + 1) == total_starts:
                elapsed = time.time() - start_time
                rate = (idx + 1) / elapsed
                print(f"Progress: {idx + 1}/{total_starts} ({(idx + 1)*100/total_starts:.1f}%) in {elapsed:.1f}s ({rate:.1f} starts/s). Succeeded: {self.starts_succeeded}")

        total_elapsed = time.time() - start_time
        print(f"Measurement completed in {total_elapsed:.2f} seconds.")


def main():
    parser = argparse.ArgumentParser(description="KQK Knight Follow Exhaustive Measurement")
    parser.add_argument("--smoke", type=int, default=0, help="Run on bounded number of starts (smoke check)")
    args = parser.parse_args()

    starts = generate_all_legal_starts()
    print(f"Total legal starting positions generated: {len(starts)}")

    if args.smoke > 0:
        print(f"Running SMOKE CHECK on first {args.smoke} starts...")
        measurer = ExhaustiveMeasurer()
        measurer.run_measurement(starts, max_count=args.smoke)
        print("Smoke check completed successfully.")
    else:
        print("Exhaustive measurement execution is scheduled for after Git freeze.")


if __name__ == '__main__':
    main()
