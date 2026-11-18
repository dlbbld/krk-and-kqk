"""
Generic Independent Measurement Harness for KRK Half-Board Method (Version 2)
==============================================================================
Revised to address coordinator feedback:
1. Exact both-turn position identity (board_fen, turn) and correct history tracking
   distinguishing 1st, 2nd, and 3rd (threefold) occurrences without self-counting.
2. Explicit finite state graph per start: evaluates bounded reachable state DAG/graph,
   eliminating cross-start cache leakage, ancestor corruption, and prefix leaks.
3. Full branch exploration: explores all permitted White choices and all legal Black
   replies; no early exit so that all sibling audits and failure types are preserved.
4. Move legality checked before b.san; selector exceptions and zero-candidate starred
   rules audited with exact quotation and memory witness.
5. Captures loss of rook immediately after Black's move.
6. Fifty-move limit with terminal checkmate precedence on both turns.
7. Audits explicitly prescribed mate failures and DEEP RED continuation mismatches.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Any, Set
import time
import json
import traceback
import chess

# Import both frozen selectors
import krk as original_selector
import krk_v2 as revised_selector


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

RULE_EXACT_QUOTATIONS = {
    '0.1.1': "1. Prepare rook waiting move. Move the rook along its rank one square further from the kings' file. *",
    '0.1.2': "2. Rook waiting move. After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. *",
    '0.1.3': "3. Rank mate. After Black's reply, move the rook along its file onto Black's king's rank: mate. *",
    '0.2.1': "1. Prepare rook waiting move. Move the rook along its file one square further from the kings' rank. *",
    '0.2.2': "2. Rook waiting move. After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. *",
    '0.2.3': "3. File mate. After Black's reply, move the rook along its rank onto Black's king's file: mate. *",
    '1.1': "1.1 Half cage now. If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two.",
    '1.2': "1.2 Move along rank. Move the rook along its rank to a square not attacked by Black's king that minimises the king-rook distance - Then after any Black move, continue with 1.1.",
    '1.3': "1.3 Move along file. Move the rook along its file to a square not attacked by Black's king that minimises the king-rook distance - Then after any Black move, continue with 1.1.",
    '1.4': "1.4 Go to another corner. Move the rook to another corner where Black's king does not attack it - Then after any Black move, continue with 1.1.",
    '2.R1': "2.R1 Shrink rank cage. * If the rook can move along its file to reduce the rank cage's depth without being attacked by Black's king, make that move - Then after any Black move, continue with 2.R1.",
    '2.R2': "2.R2 Move rook to edge. * If Black's king attacks the rook (whether our own king guards it or not), move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.",
    '2.R3': "2.R3 Move rook away from approaching king. * If Black's king is one square from the rook along its rank and could move onto the rook's square (whether our own king guards it or not), move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.",
    '2.R4': "2.R4 Check in king opposition. * If the kings stand in opposition, move the rook along its file onto Black's king's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1.",
    '2.R5': "2.R5 Check with mate trap. * If the rank cage has depth greater than two... continue with this two-move manoeuvre:",
    '2.R5.step1': "1. Rook waiting move. Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. *",
    '2.R5.step2': "2. File mate. After Black's reply, move the rook along its rank onto Black's king's file: mate. *",
    '2.R6': "2.R6 King approach. * Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.R1.",
    '2.R7': "2.R7 Rook waiting move. * Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead - Then after any Black move, continue with 2.R1.",
    '2.F1': "2.F1 Shrink file cage. * If the rook can move along its rank to reduce the file cage's depth without being attacked by Black's king, make that move - Then after any Black move, continue with 2.F1.",
    '2.F2': "2.F2 Move rook to edge. * If Black's king attacks the rook (whether our own king guards it or not), move the rook along its file to the edge rank farthest from Black's king's rank - Then after any Black move, continue with 2.F1.",
    '2.F3': "2.F3 Move rook away from approaching king. * If Black's king is one square from the rook along its file and could move onto the rook's square (whether our own king guards it or not), move the rook along its file to the edge rank farthest from Black's king's rank - Then after any Black move, continue with 2.F1.",
    '2.F4': "2.F4 Check in king opposition. * If the kings stand in opposition, move the rook along its rank onto Black's king's file to check. A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1.",
    '2.F5': "2.F5 Check with mate trap. * If the file cage has depth greater than two... continue with this two-move manoeuvre:",
    '2.F5.step1': "1. Rook waiting move. Move the rook along its file to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead. *",
    '2.F5.step2': "2. Rank mate. After Black's reply, move the rook along its file onto Black's king's rank: mate. *",
    '2.F6': "2.F6 King approach. * Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.F1.",
    '2.F7': "2.F7 Rook waiting move. * Move the rook along its file to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead - Then after any Black move, continue with 2.F1."
}


@dataclass
class MeasurementAuditV2:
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
    prescribed_mate_failures: List[Dict[str, Any]] = field(default_factory=list)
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
            "prescribed_mate_failures_count": len(self.prescribed_mate_failures),
            "prescribed_mate_failures": self.prescribed_mate_failures,
            "both_turn_repetitions_count": len(self.both_turn_repetitions),
            "both_turn_repetitions": self.both_turn_repetitions,
            "nodes_evaluated": self.nodes_evaluated,
            "duration_sec": round(self.duration_sec, 4),
        }


def state_to_tuple(st: Any) -> Optional[Tuple]:
    if st is None:
        return None
    return (st.phase, st.direction, st.continuation_rule, st.manoeuvre_rule, st.manoeuvre_step)


class KRKMeasurementHarnessV2:
    """
    Revised Generic Measurement Harness for KRK half-board methods.
    """
    def __init__(self, selector_type: str = "revised"):
        assert selector_type in ("original", "revised"), f"Unknown selector {selector_type}"
        self.selector_type = selector_type
        self.scope_label = "original_krk_v1" if selector_type == "original" else "revised_krk_v2"

    def get_candidate_choices(self, board: chess.Board, state: Any) -> Tuple[List[Dict[str, Any]], Optional[str], Optional[str]]:
        """
        Retrieves candidate choices according to the chosen selector.
        Returns (choices, error_string, attempted_rule).
        """
        try:
            if self.selector_type == "original":
                moves, rule, next_st, info = original_selector.select_moves(board, state)
                err = info.get("error") if isinstance(info, dict) else None
                if err:
                    return [], err, rule
                choices = []
                is_starred = (rule in STARRED_RULES or (isinstance(info, dict) and info.get("claimed_single_move", False)))
                for m in moves:
                    choices.append({
                        "move": m,
                        "rule": rule,
                        "next_state": next_st,
                        "claimed_single_move": is_starred,
                        "info": info
                    })
                return choices, None, rule
            else:
                raw_choices = revised_selector.select_all_candidates(board, state)
                choices = []
                for c in raw_choices:
                    is_starred = (c.rule in STARRED_RULES or (isinstance(c.info, dict) and c.info.get("claimed_single_move", False)))
                    choices.append({
                        "move": c.move,
                        "rule": c.rule,
                        "next_state": c.next_state,
                        "claimed_single_move": is_starred,
                        "info": c.info
                    })
                return choices, None, None
        except Exception as e:
            tb = traceback.format_exc()
            return [], f"Exception in selector: {str(e)}", None

    def update_state_black(self, board: chess.Board, state: Any) -> Any:
        if self.selector_type == "original":
            return original_selector.update_state_after_black_reply(board, state)
        else:
            return revised_selector.update_state_after_black_reply(board, state)

    def is_rule_authorized_to_mate(self, rule: str, board_after: chess.Board) -> bool:
        if rule in EXPLICIT_MATE_AUTHORIZED_RULES:
            return True
        bk_sq = board_after.king(chess.BLACK)
        if bk_sq is not None:
            if rule == '2.R4' and chess.square_rank(bk_sq) in (0, 7):
                return True
            if rule == '2.F4' and chess.square_file(bk_sq) in (0, 7):
                return True
        return False

    def is_rule_prescribing_mate(self, rule: str, board_before: chess.Board) -> bool:
        if rule in EXPLICIT_MATE_AUTHORIZED_RULES:
            return True
        bk_sq = board_before.king(chess.BLACK)
        if bk_sq is not None:
            if rule == '2.R4' and chess.square_rank(bk_sq) in (0, 7):
                return True
            if rule == '2.F4' and chess.square_file(bk_sq) in (0, 7):
                return True
        return False

    def evaluate_start(self, start_fen: str, max_halfmoves: int = 100) -> MeasurementAuditV2:
        t0 = time.time()
        start_board = chess.Board(start_fen)
        init_state = original_selector.KRKState() if self.selector_type == "original" else revised_selector.KRKState()

        # Audit collections
        all_deep_red: List[Dict[str, Any]] = []
        all_one_move_viol: List[Dict[str, Any]] = []
        all_instruction_gaps: List[Dict[str, Any]] = []
        all_prescribed_mate_failures: List[Dict[str, Any]] = []
        all_repetitions: List[Dict[str, Any]] = []

        # Graph representations
        # Nodes identified by node_id: (board_fen, turn, state_tuple)
        root_node_id = (start_board.board_fen(), start_board.turn, state_to_tuple(init_state))
        
        # graph_nodes: node_id -> {"board": chess.Board, "state": Any, "turn": chess.Color, "reachable_witness": List[str]}
        graph_nodes: Dict[Tuple, Dict[str, Any]] = {}
        # edges: node_id -> List of edge dicts:
        # For White turn: {"type": "white", "move": chess.Move, "san": str, "rule": str, "dest_id": Optional[Tuple], "terminal": Optional[str]}
        # For Black turn: {"type": "black", "move": chess.Move, "san": str, "dest_id": Optional[Tuple], "terminal": Optional[str]}
        edges: Dict[Tuple, List[Dict[str, Any]]] = {}

        # ---------------------------------------------------------------------
        # 1. Forward Graph Construction (Explores ALL branches & audits all nodes)
        # ---------------------------------------------------------------------
        queue = [root_node_id]
        graph_nodes[root_node_id] = {
            "board": start_board,
            "state": init_state,
            "turn": start_board.turn,
            "witness": []
        }
        edges[root_node_id] = []

        nodes_evaluated = 0

        while queue:
            u_id = queue.pop(0)
            u_data = graph_nodes[u_id]
            b: chess.Board = u_data["board"]
            st: Any = u_data["state"]
            w_prefix: List[str] = u_data["witness"]
            nodes_evaluated += 1

            if b.turn == chess.WHITE:
                # White candidate choice generation
                choices, err, attempted_rule = self.get_candidate_choices(b, st)

                if err:
                    gap_rec = {
                        "rule": attempted_rule or "None",
                        "fen": b.fen(),
                        "state_memory": str(state_to_tuple(st)),
                        "witness": w_prefix,
                        "error": err
                    }
                    all_instruction_gaps.append(gap_rec)
                    edges[u_id].append({
                        "type": "terminal_failure",
                        "reason": f"instruction_gap: {err}",
                        "witness": w_prefix + [f"[Instruction gap: {err}]"]
                    })
                    continue

                if not choices:
                    edges[u_id].append({
                        "type": "terminal_failure",
                        "reason": "missing_moves",
                        "witness": w_prefix + ["[No candidate moves supplied]"]
                    })
                    continue

                # Audit one-move claims on starred rules
                rules_count: Dict[str, int] = {}
                for c in choices:
                    r = c["rule"]
                    rules_count[r] = rules_count.get(r, 0) + 1

                for r, count in rules_count.items():
                    if r in STARRED_RULES and count != 1:
                        viol = {
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(state_to_tuple(st)),
                            "candidate_count": count,
                            "witness": w_prefix
                        }
                        all_one_move_viol.append(viol)

                # Process every permitted White candidate choice
                for c in choices:
                    wm: chess.Move = c["move"]
                    r: str = c["rule"]
                    next_st: Any = c["next_state"]

                    # Legality check BEFORE b.san(wm)
                    if wm not in b.legal_moves:
                        illegal_witness = w_prefix + [f"{wm.uci()} ({r})", "[Illegal move chosen]"]
                        edges[u_id].append({
                            "type": "terminal_failure",
                            "reason": f"illegal_move: {wm.uci()} under rule {r}",
                            "witness": illegal_witness
                        })
                        continue

                    w_san = b.san(wm)
                    step_witness = w_prefix + [f"{w_san} ({r})"]

                    b_after_w = b.copy(stack=False)
                    b_after_w.push(wm)

                    # Check checkmate
                    if b_after_w.is_checkmate():
                        if not self.is_rule_authorized_to_mate(r, b_after_w):
                            mismatch = {
                                "rule": r,
                                "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                                "fen": b.fen(),
                                "state_memory": str(state_to_tuple(st)),
                                "move": w_san,
                                "witness": step_witness,
                                "reason": f"Move {w_san} delivered checkmate but rule {r} prescribes a continuation after Black reply"
                            }
                            all_deep_red.append(mismatch)

                        edges[u_id].append({
                            "type": "white",
                            "move": wm,
                            "san": w_san,
                            "rule": r,
                            "dest_id": None,
                            "terminal": "checkmate",
                            "witness": step_witness
                        })
                        continue

                    # If rule explicitly prescribed mate, but move is not mate
                    if self.is_rule_prescribing_mate(r, b):
                        presc_fail = {
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(state_to_tuple(st)),
                            "move": w_san,
                            "witness": step_witness,
                            "reason": f"Rule {r} explicitly prescribes mate, but move {w_san} did not deliver checkmate"
                        }
                        all_prescribed_mate_failures.append(presc_fail)

                    # Check stalemate after White move
                    if b_after_w.is_stalemate():
                        # Also a continuation mismatch if rule prescribed continuation
                        mismatch = {
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(state_to_tuple(st)),
                            "move": w_san,
                            "witness": step_witness,
                            "reason": f"Move {w_san} resulted in stalemate, preventing prescribed continuation"
                        }
                        all_deep_red.append(mismatch)
                        edges[u_id].append({
                            "type": "terminal_failure",
                            "reason": "stalemate",
                            "witness": step_witness + ["[Stalemate]"]
                        })
                        continue

                    # Check loss of rook after White move
                    if not b_after_w.pieces(chess.ROOK, chess.WHITE):
                        edges[u_id].append({
                            "type": "terminal_failure",
                            "reason": "loss_of_rook",
                            "witness": step_witness + ["[Loss of rook]"]
                        })
                        continue

                    # Next node: Black's turn
                    dest_id = (b_after_w.board_fen(), b_after_w.turn, state_to_tuple(next_st))
                    edges[u_id].append({
                        "type": "white",
                        "move": wm,
                        "san": w_san,
                        "rule": r,
                        "dest_id": dest_id,
                        "terminal": None,
                        "witness": step_witness
                    })

                    if dest_id not in graph_nodes:
                        graph_nodes[dest_id] = {
                            "board": b_after_w,
                            "state": next_st,
                            "turn": b_after_w.turn,
                            "witness": step_witness
                        }
                        edges[dest_id] = []
                        queue.append(dest_id)

            else:
                # Black turn
                # First check if White rook is missing (e.g. captured)
                if not b.pieces(chess.ROOK, chess.WHITE):
                    edges[u_id].append({
                        "type": "terminal_failure",
                        "reason": "loss_of_rook",
                        "witness": w_prefix + ["[Loss of rook]"]
                    })
                    continue

                legal_replies = list(b.legal_moves)
                if not legal_replies:
                    edges[u_id].append({
                        "type": "terminal_failure",
                        "reason": "black_no_moves",
                        "witness": w_prefix + ["[Black has no legal moves]"]
                    })
                    continue

                # Explore EVERY legal Black reply
                for bm in legal_replies:
                    bm_san = b.san(bm)
                    step_witness = w_prefix + [bm_san]

                    b_after_b = b.copy(stack=False)
                    b_after_b.push(bm)

                    # Explicitly check if White's rook was captured by Black's move
                    if not b_after_b.pieces(chess.ROOK, chess.WHITE):
                        edges[u_id].append({
                            "type": "terminal_failure",
                            "reason": "loss_of_rook",
                            "witness": step_witness + ["[Loss of rook: captured by Black]"]
                        })
                        continue

                    # Update method memory
                    next_st_b = self.update_state_black(b_after_b, st)
                    dest_id = (b_after_b.board_fen(), b_after_b.turn, state_to_tuple(next_st_b))

                    edges[u_id].append({
                        "type": "black",
                        "move": bm,
                        "san": bm_san,
                        "dest_id": dest_id,
                        "terminal": None,
                        "witness": step_witness
                    })

                    if dest_id not in graph_nodes:
                        graph_nodes[dest_id] = {
                            "board": b_after_b,
                            "state": next_st_b,
                            "turn": b_after_b.turn,
                            "witness": step_witness
                        }
                        edges[dest_id] = []
                        queue.append(dest_id)

        # ---------------------------------------------------------------------
        # 2. Cycle Detection (DFS on constructed graph)
        # ---------------------------------------------------------------------
        # color: 0 = unvisited, 1 = visiting (on active path), 2 = visited
        color: Dict[Tuple, int] = {nid: 0 for nid in graph_nodes}
        cycle_witness: Optional[List[str]] = None

        def detect_cycle_dfs(curr_id: Tuple, current_path: List[Tuple], move_path: List[str]) -> bool:
            nonlocal cycle_witness
            color[curr_id] = 1
            current_path.append(curr_id)

            for e in edges[curr_id]:
                dest = e.get("dest_id")
                if dest is None:
                    continue
                move_str = e.get("san")
                if e.get("type") == "white":
                    move_str = f"{move_str} ({e.get('rule')})"
                next_moves = move_path + [move_str]

                if color.get(dest, 0) == 1:
                    # Cycle detected!
                    cycle_start_idx = current_path.index(dest)
                    loop_states = current_path[cycle_start_idx:]
                    cycle_witness = next_moves + [f"[Cycle detected returning to {dest[0]} turn={dest[1]}]"]
                    return True
                elif color.get(dest, 0) == 0:
                    if detect_cycle_dfs(dest, current_path, next_moves):
                        return True

            current_path.pop()
            color[curr_id] = 2
            return False

        has_cycle = detect_cycle_dfs(root_node_id, [], [])

        if has_cycle:
            duration = time.time() - t0
            return MeasurementAuditV2(
                start_fen=start_fen,
                selector_scope=self.scope_label,
                is_success=False,
                longest_line=None,
                failure_reason="threefold_repetition",
                failure_witness=cycle_witness,
                longest_line_witness=None,
                deep_red_mismatches=all_deep_red,
                one_move_violations=all_one_move_viol,
                instruction_gaps=all_instruction_gaps,
                prescribed_mate_failures=all_prescribed_mate_failures,
                both_turn_repetitions=all_repetitions,
                nodes_evaluated=nodes_evaluated,
                duration_sec=duration
            )

        # ---------------------------------------------------------------------
        # 3. Path Repetition and History Auditing (Both Turns)
        # ---------------------------------------------------------------------
        # In an acyclic graph (DAG), a position pos_key = (board_fen, turn) can repeat
        # along a path if and only if multiple nodes share the same pos_key and one
        # is reachable from another.
        from collections import defaultdict
        pos_to_nodes = defaultdict(list)
        for nid in graph_nodes:
            pos_key = (nid[0], nid[1])
            pos_to_nodes[pos_key].append(nid)

        rep_failure_witness: Optional[List[str]] = None

        # Filter to positions that appear in more than 1 node across different memories
        dup_positions = {p: nids for p, nids in pos_to_nodes.items() if len(nids) > 1}

        if dup_positions:
            adj_fwd = defaultdict(list)
            for u_id, out_e in edges.items():
                for e in out_e:
                    d = e.get("dest_id")
                    if d is not None:
                        adj_fwd[u_id].append((d, e.get("san"), e.get("rule")))

            def find_path_between(src: Tuple, target: Tuple) -> Tuple[bool, List[str]]:
                visited_r = set([src])
                q_r = [(src, [])]
                while q_r:
                    curr, p_r = q_r.pop(0)
                    if curr == target:
                        return True, p_r
                    for nxt, san, r in adj_fwd[curr]:
                        if nxt not in visited_r:
                            visited_r.add(nxt)
                            m_str = f"{san} ({r})" if r else san
                            q_r.append((nxt, p_r + [m_str]))
                return False, []

            for p_key, nids in dup_positions.items():
                for i in range(len(nids)):
                    for j in range(len(nids)):
                        if i != j:
                            reach, path_to_v = find_path_between(nids[i], nids[j])
                            if reach:
                                # 2nd occurrence on a reachable path
                                w_witness = graph_nodes[nids[i]]["witness"] + path_to_v
                                all_repetitions.append({
                                    "board_fen": p_key[0],
                                    "turn": "white" if p_key[1] else "black",
                                    "occurrences": 2,
                                    "witness": w_witness
                                })
                                for k in range(len(nids)):
                                    if k != i and k != j:
                                        reach3, path_to_w = find_path_between(nids[j], nids[k])
                                        if reach3:
                                            # 3rd occurrence on path -> threefold repetition failure
                                            rep_failure_witness = w_witness + path_to_w + [
                                                f"[Threefold repetition on {'white' if p_key[1] else 'black'} turn: {p_key[0]}]"
                                            ]
                                            break

        if rep_failure_witness is not None:
            duration = time.time() - t0
            return MeasurementAuditV2(
                start_fen=start_fen,
                selector_scope=self.scope_label,
                is_success=False,
                longest_line=None,
                failure_reason="threefold_repetition",
                failure_witness=rep_failure_witness,
                longest_line_witness=None,
                deep_red_mismatches=all_deep_red,
                one_move_violations=all_one_move_viol,
                instruction_gaps=all_instruction_gaps,
                prescribed_mate_failures=all_prescribed_mate_failures,
                both_turn_repetitions=all_repetitions,
                nodes_evaluated=nodes_evaluated,
                duration_sec=duration
            )

        # ---------------------------------------------------------------------
        # 4. Universal Outcome & Longest Line Analysis (DAG Dynamic Programming)
        # ---------------------------------------------------------------------
        # Since graph is acyclic, compute bottom-up evaluation on topological sort
        # memo_dag: node_id -> (is_success, remaining_w_moves, longest_suffix_witness, failure_reason, failure_witness)
        memo_dag: Dict[Tuple, Tuple[bool, int, List[str], Optional[str], Optional[List[str]]]] = {}

        def eval_dag(curr_id: Tuple, halfmove_depth: int) -> Tuple[bool, int, List[str], Optional[str], Optional[List[str]]]:
            if curr_id in memo_dag:
                return memo_dag[curr_id]

            u_turn = curr_id[1]
            out_edges = edges[curr_id]

            if not out_edges:
                res = (False, 0, [], "missing_moves", ["[Terminal node with no outgoing edges]"])
                memo_dag[curr_id] = res
                return res

            if u_turn == chess.WHITE:
                # White node: Every permitted choice must succeed!
                # If any choice fails, this node fails!
                overall_success = True
                first_failure_reason: Optional[str] = None
                first_failure_witness: Optional[List[str]] = None
                max_w_moves = 0
                best_suffix: List[str] = []

                for e in out_edges:
                    if e.get("type") == "terminal_failure":
                        overall_success = False
                        if first_failure_reason is None:
                            first_failure_reason = e.get("reason")
                            first_failure_witness = e.get("witness")
                        continue

                    w_san = e.get("san")
                    r = e.get("rule")
                    w_label = f"{w_san} ({r})"

                    if e.get("terminal") == "checkmate":
                        # Checkmate reached
                        if 1 > max_w_moves:
                            max_w_moves = 1
                            best_suffix = [w_label]
                        continue

                    dest = e.get("dest_id")
                    sub_succ, sub_w_moves, sub_suff, sub_fail_r, sub_fail_w = eval_dag(dest, halfmove_depth + 1)
                    if not sub_succ:
                        overall_success = False
                        if first_failure_reason is None:
                            first_failure_reason = sub_fail_r
                            first_failure_witness = sub_fail_w
                    else:
                        total_w = 1 + sub_w_moves
                        if total_w > max_w_moves:
                            max_w_moves = total_w
                            best_suffix = [w_label] + sub_suff

                if not overall_success:
                    res = (False, 0, [], first_failure_reason, first_failure_witness)
                else:
                    res = (True, max_w_moves, best_suffix, None, None)
                memo_dag[curr_id] = res
                return res

            else:
                # Black node: Every legal reply must lead to checkmate!
                # If any reply fails, this Black node fails.
                overall_success = True
                first_failure_reason: Optional[str] = None
                first_failure_witness: Optional[List[str]] = None
                max_w_moves = 0
                best_suffix: List[str] = []

                for e in out_edges:
                    if e.get("type") == "terminal_failure":
                        overall_success = False
                        if first_failure_reason is None:
                            first_failure_reason = e.get("reason")
                            first_failure_witness = e.get("witness")
                        continue

                    b_san = e.get("san")
                    dest = e.get("dest_id")
                    sub_succ, sub_w_moves, sub_suff, sub_fail_r, sub_fail_w = eval_dag(dest, halfmove_depth + 1)
                    if not sub_succ:
                        overall_success = False
                        if first_failure_reason is None:
                            first_failure_reason = sub_fail_r
                            first_failure_witness = sub_fail_w
                    else:
                        if sub_w_moves > max_w_moves:
                            max_w_moves = sub_w_moves
                            best_suffix = [b_san] + sub_suff

                if not overall_success:
                    res = (False, 0, [], first_failure_reason, first_failure_witness)
                else:
                    res = (True, max_w_moves, best_suffix, None, None)
                memo_dag[curr_id] = res
                return res

        top_succ, top_longest_w, top_witness_suffix, top_fail_r, top_fail_w = eval_dag(root_node_id, 0)

        # ---------------------------------------------------------------------
        # 5. Fifty-Move Limit Analysis with Terminal Checkmate Precedence
        # ---------------------------------------------------------------------
        # In KRK, starting clock is 0. 50 full White moves = 100 halfmoves.
        # Checkmate on or before halfmove 100 is valid checkmate.
        # If any path exceeds 100 halfmoves without checkmate, it fails on fifty-move limit.
        if top_succ and top_longest_w is not None:
            # Check maximum halfmoves in longest mating line
            # Length in plies of longest witness
            if len(top_witness_suffix) > max_halfmoves:
                top_succ = False
                top_fail_r = "fifty_move_limit"
                top_fail_w = top_witness_suffix[:max_halfmoves] + ["[50-move limit reached: 100 halfmoves]"]
                top_longest_w = None

        duration = time.time() - t0

        return MeasurementAuditV2(
            start_fen=start_fen,
            selector_scope=self.scope_label,
            is_success=top_succ,
            longest_line=top_longest_w if top_succ else None,
            failure_reason=top_fail_r if not top_succ else None,
            failure_witness=top_fail_w if not top_succ else None,
            longest_line_witness=top_witness_suffix if top_succ else None,
            deep_red_mismatches=all_deep_red,
            one_move_violations=all_one_move_viol,
            instruction_gaps=all_instruction_gaps,
            prescribed_mate_failures=all_prescribed_mate_failures,
            both_turn_repetitions=all_repetitions,
            nodes_evaluated=nodes_evaluated,
            duration_sec=duration
        )


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Revised KRK Independent Measurement Harness (v2)")
    parser.add_argument("--selector", choices=["original", "revised"], default="revised", help="Selector implementation scope")
    parser.add_argument("--fen", default="8/8/8/3k4/8/8/8/R3K3 w - - 0 1", help="Test start FEN")
    args = parser.parse_args()

    harness = KRKMeasurementHarnessV2(selector_type=args.selector)
    print(f"Running test on FEN: {args.fen} using selector scope: {harness.scope_label}...")
    audit = harness.evaluate_start(args.fen)
    print(json.dumps(audit.to_dict(), indent=2))


if __name__ == "__main__":
    main()
