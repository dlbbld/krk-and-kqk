"""Core graph discovery and DP evaluation over (board, remembered_state) for KQK Knight Follow.

Discovers the reachable directed graph from starting positions (all permitted White moves
and all legal Black replies), tracks exact rule labels, instruction gaps, one-move (*)
violations, nonterminal checkmates, exit-state / continuation boundary mismatches
(DEEP RED — INSTRUCTION/CONTINUATION MISMATCH), and computes universal mating success
and longest distance L(s) in White moves.
"""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
import time
from typing import Dict, List, Optional, Set, Tuple
import chess

import kqk_method as km

# Compact board key: (wk, wq, bk) with White to move, each in 0..63
BoardKey = Tuple[int, int, int]
# State key on White's turn: (wk, wq, bk, remembered_state)
StateKey = Tuple[int, int, int, str]


def make_board(wk: int, wq: int, bk: int, turn: chess.Color = chess.WHITE) -> chess.Board:
    b = chess.Board.empty()
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    if wq >= 0:
        b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


def board_to_fen(wk: int, wq: int, bk: int, turn: chess.Color = chess.WHITE) -> str:
    return make_board(wk, wq, bk, turn).fen()


def enumerate_legal_starts(limit: Optional[int] = None) -> List[BoardKey]:
    starts: List[BoardKey] = []
    b = chess.Board.empty()
    for wk in range(64):
        for bk in range(64):
            if wk == bk or chess.square_distance(wk, bk) <= 1:
                continue
            for wq in range(64):
                if wq == wk or wq == bk:
                    continue
                b.clear_board()
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if b.is_valid():
                    starts.append((wk, wq, bk))
                    if limit is not None and len(starts) >= limit:
                        return starts
    return starts


def check_exit_state_mismatch(
    choice: km.MoveChoice,
    wk_after_w: int,
    wq_after_w: int,
    bk_after_w: int,
    is_mate_after_w: bool,
    wk_after_b: Optional[int] = None,
    wq_after_b: Optional[int] = None,
    bk_after_b: Optional[int] = None,
    next_state: Optional[str] = None,
) -> Optional[str]:
    """Audit whether leaving a phase violates the phase's stated Exit state or continuation."""
    if is_mate_after_w:
        if choice.rule not in km.TERMINAL_RULES:
            return (
                f"DEEP RED — INSTRUCTION/CONTINUATION MISMATCH: Rule {choice.rule} delivered "
                f"checkmate on White's move, but rule requires a Black reply and phase {choice.phase} "
                f"exit state does not authorize checkmate here."
            )
        return None

    if choice.rule in km.TERMINAL_RULES:
        return (
            f"DEEP RED — INSTRUCTION/CONTINUATION MISMATCH: Terminal rule {choice.rule} "
            f"did not deliver checkmate."
        )

    if next_state is None or wk_after_b is None or wq_after_b is None or bk_after_b is None:
        return None

    # Audit phase exit states when a phase is left after Black's reply
    if choice.phase == 1 and next_state == km.STATE_PROCEED_2:
        # Phase 1 Exit state: a valid quarter cage.
        if km.get_valid_quarter_cage_corner(wk_after_b, wq_after_b, bk_after_b) is None:
            return (
                f"DEEP RED — INSTRUCTION/CONTINUATION MISMATCH: Left Phase 1 via {choice.rule} "
                f"without a valid quarter cage after Black's reply."
            )
    elif choice.phase == 2 and next_state == km.STATE_PROCEED_3:
        # Phase 2 Exit state: a valid quarter cage in which the queen is at knight distance
        # after Black's move, or in which the queen's last move went to knight distance.
        has_valid = km.get_valid_quarter_cage_corner(wk_after_b, wq_after_b, bk_after_b) is not None
        q_kd_after_b = km.is_knight_distance(wq_after_b, bk_after_b)
        q_kd_after_w = km.is_knight_distance(wq_after_w, bk_after_w)
        if not (has_valid and (q_kd_after_b or q_kd_after_w)):
            return (
                f"DEEP RED — INSTRUCTION/CONTINUATION MISMATCH: Left Phase 2 via {choice.rule} "
                f"violating Phase 2 exit state."
            )
    elif choice.phase == 3 and next_state == km.STATE_CONT_4_1:
        # Phase 3 Exit state: the target cage.
        if km.get_target_cage_corner(wk_after_b, wq_after_b, bk_after_b) is None:
            return (
                f"DEEP RED — INSTRUCTION/CONTINUATION MISMATCH: Left Phase 3 via {choice.rule} "
                f"to 4.1 without a target cage after Black's reply."
            )
    return None


@dataclass
class EdgeOutcome:
    uci: str
    rule: str
    phase: int
    immediate_mate: bool = False
    nonterminal_mate_flag: bool = False
    immediate_failure: Optional[str] = None  # e.g. "STALEMATE", "QUEEN_LOST", "NONTERMINAL_NO_MATE"
    mismatch_flag: Optional[str] = None
    black_replies: List[Tuple[str, StateKey, Optional[str]]] = field(default_factory=list)
    # Each element in black_replies: (black_uci, next_white_state_key, black_reply_mismatch_or_failure)


@dataclass
class NodeData:
    phase: int
    rule: Optional[str]
    is_gap: bool = False
    gap_reason: Optional[str] = None
    one_move_violation: bool = False
    edges: List[EdgeOutcome] = field(default_factory=list)
    # Computed by DP:
    success: bool = False
    max_len: int = -1  # White moves to mate if success else -1
    fail_reasons: Set[str] = field(default_factory=set)
    audit_flags: Set[str] = field(default_factory=set)


class MeasurementGraph:
    def __init__(self) -> None:
        self.nodes: Dict[StateKey, NodeData] = {}
        self.board_moves: Dict[BoardKey, Set[Tuple[str, str]]] = {}

    def evaluate_node(self, state_key: StateKey) -> NodeData:
        if state_key in self.nodes:
            return self.nodes[state_key]

        wk, wq, bk, rem_state = state_key
        board = make_board(wk, wq, bk, chess.WHITE)
        res = km.select_white_moves(board, rem_state)

        bkey = (wk, wq, bk)
        if bkey not in self.board_moves:
            self.board_moves[bkey] = set()

        node = NodeData(
            phase=res.phase,
            rule=res.rule,
            is_gap=res.is_instruction_gap,
            gap_reason=res.gap_reason,
            one_move_violation=res.one_move_violation,
        )
        if res.is_instruction_gap:
            node.fail_reasons.add(f"INSTRUCTION_GAP:{res.rule or 'NONE'}")
        if res.one_move_violation:
            node.audit_flags.add(f"ONE_MOVE_VIOLATION:{res.rule}:{len(res.choices)}")

        for choice in res.choices:
            uci = choice.move.uci()
            self.board_moves[bkey].add((uci, choice.rule))
            b_after_w = board.copy(stack=False)
            b_after_w.push(choice.move)
            wk_w, wq_w, bk_w = km.extract_pieces(b_after_w)

            is_mate = b_after_w.is_checkmate()
            edge = EdgeOutcome(uci=uci, rule=choice.rule, phase=choice.phase, immediate_mate=is_mate)

            mismatch_w = check_exit_state_mismatch(choice, wk_w, wq_w, bk_w, is_mate)
            if mismatch_w:
                edge.mismatch_flag = mismatch_w
                node.audit_flags.add(f"MISMATCH_WHITE:{choice.rule}")

            if is_mate:
                if choice.rule not in km.TERMINAL_RULES:
                    edge.nonterminal_mate_flag = True
                    node.audit_flags.add(f"NONTERMINAL_MATE:{choice.rule}")
                node.edges.append(edge)
                continue

            if choice.rule in km.TERMINAL_RULES:
                edge.immediate_failure = f"TERMINAL_RULE_NOT_MATE:{choice.rule}"
                node.edges.append(edge)
                continue

            b_legal = list(b_after_w.legal_moves)
            if not b_legal:
                # Not checkmate, so stalemate
                edge.immediate_failure = "STALEMATE"
                node.edges.append(edge)
                continue

            for b_move in b_legal:
                b_uci = b_move.uci()
                if b_move.to_square == wq_w:
                    # Black captures the queen
                    edge.black_replies.append((b_uci, (-1, -1, -1, "QUEEN_LOST"), "QUEEN_LOST"))
                    continue
                b_after_b = b_after_w.copy(stack=False)
                b_after_b.push(b_move)
                wk_b, wq_b, bk_b = km.extract_pieces(b_after_b)
                next_rem = km.next_remembered_state_after_black_move(b_after_b, choice)
                mismatch_b = check_exit_state_mismatch(
                    choice, wk_w, wq_w, bk_w, False, wk_b, wq_b, bk_b, next_rem
                )
                if mismatch_b:
                    node.audit_flags.add(f"MISMATCH_BLACK:{choice.rule}")
                next_key: StateKey = (wk_b, wq_b, bk_b, next_rem)
                edge.black_replies.append((b_uci, next_key, mismatch_b))

            node.edges.append(edge)

        self.nodes[state_key] = node
        return node

    def build_from_starts(self, starts: List[BoardKey]) -> None:
        q: deque[StateKey] = deque()
        for wk, wq, bk in starts:
            sk = (wk, wq, bk, km.STATE_START)
            if sk not in self.nodes:
                self.evaluate_node(sk)
                q.append(sk)

        while q:
            curr = q.popleft()
            node = self.nodes[curr]
            for edge in node.edges:
                for _, next_key, fail_flag in edge.black_replies:
                    if fail_flag == "QUEEN_LOST":
                        continue
                    if next_key not in self.nodes:
                        self.evaluate_node(next_key)
                        q.append(next_key)

    def solve_dp(self) -> None:
        """Compute universal success and max White moves L(s) via reverse topological / fixpoint iteration."""
        # Initialize: terminal checkmate edges have distance 1; all other nodes unresolved
        resolved: Dict[StateKey, int] = {}
        failed: Dict[StateKey, str] = {}

        for sk, node in self.nodes.items():
            if node.is_gap or not node.edges:
                failed[sk] = "INSTRUCTION_GAP" if node.is_gap else "NO_MOVES"

        changed = True
        while changed:
            changed = False
            for sk, node in self.nodes.items():
                if sk in resolved or sk in failed:
                    continue
                all_edges_resolved = True
                max_node_dist = 0
                edge_failed: Optional[str] = None

                for edge in node.edges:
                    if edge.immediate_failure:
                        edge_failed = edge.immediate_failure
                        break
                    if edge.immediate_mate:
                        if 1 > max_node_dist:
                            max_node_dist = 1
                        continue
                    for _, next_key, r_flag in edge.black_replies:
                        if r_flag == "QUEEN_LOST":
                            edge_failed = "QUEEN_LOST"
                            break
                        if next_key in failed:
                            edge_failed = failed[next_key]
                            break
                        if next_key not in resolved:
                            all_edges_resolved = False
                        else:
                            d = 1 + resolved[next_key]
                            if d > max_node_dist:
                                max_node_dist = d
                    if edge_failed:
                        break

                if edge_failed:
                    failed[sk] = edge_failed
                    changed = True
                elif all_edges_resolved:
                    resolved[sk] = max_node_dist
                    changed = True

        # Any node neither in resolved nor in failed is part of or can reach an infinite cycle
        for sk, node in self.nodes.items():
            if sk in resolved:
                node.success = True
                node.max_len = resolved[sk]
                if node.max_len > 50:
                    node.fail_reasons.add("FIFTY_MOVE_LIMIT")
            else:
                node.success = False
                node.max_len = -1
                reason = failed.get(sk, "CYCLE_OR_UNBOUNDED")
                node.fail_reasons.add(reason)


def main() -> None:
    parser = argparse.ArgumentParser(description="KQK Knight Follow graph discovery and DP evaluator.")
    parser.add_argument("--limit", type=int, default=200, help="Limit number of starting positions (0 for all).")
    args = parser.parse_args()

    t0 = time.time()
    limit = None if args.limit <= 0 else args.limit
    starts = enumerate_legal_starts(limit=limit)
    g = MeasurementGraph()
    g.build_from_starts(starts)
    g.solve_dp()
    dt = time.time() - t0

    succ = 0
    max_l = 0
    sum_l = 0
    gaps = 0
    one_move_viols = 0
    nonterm_mates = 0

    for wk, wq, bk in starts:
        nd = g.nodes[(wk, wq, bk, km.STATE_START)]
        if nd.success:
            succ += 1
            sum_l += nd.max_len
            if nd.max_len > max_l:
                max_l = nd.max_len

    for nd in g.nodes.values():
        if nd.is_gap:
            gaps += 1
        if nd.one_move_violation:
            one_move_viols += 1
        for af in nd.audit_flags:
            if af.startswith("NONTERMINAL_MATE:"):
                nonterm_mates += 1

    print(
        f"Starts examined: {len(starts)} | Succeeded: {succ} | Reachable states: {len(g.nodes)} | "
        f"Reachable boards: {len(g.board_moves)} | Max L(s): {max_l} | Sum L(s): {sum_l} | "
        f"Gaps: {gaps} | One-move violations: {one_move_viols} | Nonterminal mates: {nonterm_mates} | "
        f"Elapsed: {dt:.2f}s"
    )


if __name__ == "__main__":
    main()
