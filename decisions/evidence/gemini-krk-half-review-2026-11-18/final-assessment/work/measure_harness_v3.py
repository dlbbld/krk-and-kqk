"""
Shared-Graph Independent Measurement Harness for KRK Half-Board Method (Version 3)
===================================================================================
Constructs ONE shared state graph per selector scope across all evaluated roots.
- Interns (board_fen, turn, memory_tuple) states once.
- Expands permitted White choices and legal Black replies once per unique state.
- Analyzes the resulting shared graph once via:
    1. Cycle detection (Tarjan's / 3-color DFS).
    2. Both-turn position identity and duplicate-node reachability:
       - Chain of 2 nodes sharing (board_fen, turn) is an audit event (2nd occurrence).
       - Chain of 3 nodes sharing (board_fen, turn) is a threefold repetition draw failure.
    3. Backward DAG dynamic programming for universal outcomes and longest mating lines L(s).
    4. Fifty-move bound (100 halfmoves) with terminal checkmate precedence on both turns.
    5. Propagates all failure categories, DEEP RED continuation mismatches, one-move claim
       violations, instruction gaps, and prescribed mate failures to every affected root with
       concrete, replayable witness prefixes.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Any, Set
from collections import deque, defaultdict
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
class MeasurementAuditV3:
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
    nodes_in_shared_graph: int = 0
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
            "nodes_in_shared_graph": self.nodes_in_shared_graph,
            "duration_sec": round(self.duration_sec, 4),
        }


def state_to_tuple(st: Any) -> Optional[Tuple]:
    if st is None:
        return None
    return (st.phase, st.direction, st.continuation_rule, st.manoeuvre_rule, st.manoeuvre_step)


def tuple_to_state(tup: Optional[Tuple], selector_type: str) -> Any:
    if tup is None:
        return None
    st_cls = original_selector.KRKState if selector_type == "original" else revised_selector.KRKState
    return st_cls(
        phase=tup[0],
        direction=tup[1],
        continuation_rule=tup[2],
        manoeuvre_rule=tup[3],
        manoeuvre_step=tup[4]
    )


class SharedKRKGraph:
    """
    Constructs and analyzes ONE shared state graph for KRK half-board measurement.
    """
    def __init__(self, selector_type: str = "revised"):
        assert selector_type in ("original", "revised"), f"Unknown selector {selector_type}"
        self.selector_type = selector_type
        self.scope_label = "original_krk_v1" if selector_type == "original" else "revised_krk_v2"

        # State interning: (board_fen, turn, state_tuple) -> node_idx (int)
        self.state_to_id: Dict[Tuple[str, bool, Optional[Tuple]], int] = {}
        self.id_to_state: List[Tuple[str, bool, Optional[Tuple]]] = []

        # Graph node structures indexed by node_idx
        # edges[u] = list of edge dicts:
        #   {"type": "white"|"black", "move": uci, "san": str, "rule": str, "dest": Optional[int], "terminal": Optional[str]}
        self.edges: List[List[Dict[str, Any]]] = []

        # Local node audits: indexed by node_idx
        self.node_deep_red: List[List[Dict[str, Any]]] = []
        self.node_one_move: List[List[Dict[str, Any]]] = []
        self.node_gaps: List[List[Dict[str, Any]]] = []
        self.node_prescribed_failures: List[List[Dict[str, Any]]] = []

        # Roots: start_fen -> root_node_idx
        self.root_fens: Dict[str, int] = {}

    def intern_state(self, board_fen: str, turn: bool, st_tuple: Optional[Tuple]) -> int:
        key = (board_fen, turn, st_tuple)
        if key in self.state_to_id:
            return self.state_to_id[key]
        idx = len(self.id_to_state)
        self.state_to_id[key] = idx
        self.id_to_state.append(key)
        self.edges.append([])
        self.node_deep_red.append([])
        self.node_one_move.append([])
        self.node_gaps.append([])
        self.node_prescribed_failures.append([])
        return idx

    def get_candidate_choices(self, board: chess.Board, state: Any) -> Tuple[List[Dict[str, Any]], Optional[str], Optional[str]]:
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

    def build_graph(self, start_fens: List[str], progress_interval: int = 50000):
        """
        Builds the shared reachable graph starting from all supplied root FENs.
        Uses a deque for forward BFS. Expands each unique (board_fen, turn, memory) exactly once.
        """
        init_st = original_selector.KRKState() if self.selector_type == "original" else revised_selector.KRKState()
        init_st_tuple = state_to_tuple(init_st)

        queue = deque()

        for fen in start_fens:
            b = chess.Board(fen)
            root_idx = self.intern_state(b.board_fen(), b.turn, init_st_tuple)
            self.root_fens[fen] = root_idx

        # All initial roots enqueued
        for root_idx in self.root_fens.values():
            queue.append(root_idx)

        expanded_set: Set[int] = set()
        count = 0

        while queue:
            u = queue.popleft()
            if u in expanded_set:
                continue
            expanded_set.add(u)
            count += 1

            if progress_interval and count % progress_interval == 0:
                print(f"[Graph Expansion] Expanded {count} nodes, total interned {len(self.id_to_state)}...")

            b_fen, turn, st_tup = self.id_to_state[u]
            b = chess.Board(b_fen)
            b.turn = turn
            st = tuple_to_state(st_tup, self.selector_type)

            if turn == chess.WHITE:
                # White turn
                choices, err, attempted_rule = self.get_candidate_choices(b, st)

                if err:
                    gap_rec = {
                        "rule": attempted_rule or "None",
                        "fen": b.fen(),
                        "state_memory": str(st_tup),
                        "error": err
                    }
                    self.node_gaps[u].append(gap_rec)
                    self.edges[u].append({
                        "type": "terminal_failure",
                        "reason": f"instruction_gap: {err}",
                        "dest": None
                    })
                    continue

                if not choices:
                    self.edges[u].append({
                        "type": "terminal_failure",
                        "reason": "missing_moves",
                        "dest": None
                    })
                    continue

                # Audit one-move claims on starred rules
                rules_count: Dict[str, int] = {}
                for c in choices:
                    r = c["rule"]
                    rules_count[r] = rules_count.get(r, 0) + 1

                for r, r_count in rules_count.items():
                    if r in STARRED_RULES and r_count != 1:
                        viol = {
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(st_tup),
                            "candidate_count": r_count
                        }
                        self.node_one_move[u].append(viol)

                # Process every permitted candidate choice
                for c in choices:
                    wm: chess.Move = c["move"]
                    r: str = c["rule"]
                    next_st: Any = c["next_state"]
                    next_st_tup = state_to_tuple(next_st)

                    # Legality check BEFORE b.san(wm)
                    if wm not in b.legal_moves:
                        self.edges[u].append({
                            "type": "terminal_failure",
                            "reason": f"illegal_move: {wm.uci()} under rule {r}",
                            "move_str": f"{wm.uci()} ({r})",
                            "dest": None
                        })
                        continue

                    w_san = b.san(wm)
                    move_label = f"{w_san} ({r})"

                    b_after_w = b.copy(stack=False)
                    b_after_w.push(wm)

                    # Check checkmate
                    if b_after_w.is_checkmate():
                        if not self.is_rule_authorized_to_mate(r, b_after_w):
                            mismatch = {
                                "rule": r,
                                "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                                "fen": b.fen(),
                                "state_memory": str(st_tup),
                                "move": w_san,
                                "reason": f"Move {w_san} delivered checkmate but rule {r} prescribes a continuation after Black reply"
                            }
                            self.node_deep_red[u].append(mismatch)

                        self.edges[u].append({
                            "type": "white",
                            "move": wm.uci(),
                            "san": w_san,
                            "rule": r,
                            "label": move_label,
                            "dest": None,
                            "terminal": "checkmate"
                        })
                        continue

                    # Check if rule prescribed mate but move didn't mate
                    if self.is_rule_prescribing_mate(r, b):
                        presc_fail = {
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(st_tup),
                            "move": w_san,
                            "reason": f"Rule {r} explicitly prescribes mate, but move {w_san} did not deliver checkmate"
                        }
                        self.node_prescribed_failures[u].append(presc_fail)

                    # Check stalemate
                    if b_after_w.is_stalemate():
                        mismatch = {
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(st_tup),
                            "move": w_san,
                            "reason": f"Move {w_san} resulted in stalemate, preventing prescribed continuation"
                        }
                        self.node_deep_red[u].append(mismatch)
                        self.edges[u].append({
                            "type": "terminal_failure",
                            "reason": "stalemate",
                            "move_str": move_label,
                            "dest": None
                        })
                        continue

                    # Check loss of rook after White move
                    if not b_after_w.pieces(chess.ROOK, chess.WHITE):
                        self.edges[u].append({
                            "type": "terminal_failure",
                            "reason": "loss_of_rook",
                            "move_str": move_label,
                            "dest": None
                        })
                        continue

                    # Transition to Black turn node
                    v = self.intern_state(b_after_w.board_fen(), b_after_w.turn, next_st_tup)
                    self.edges[u].append({
                        "type": "white",
                        "move": wm.uci(),
                        "san": w_san,
                        "rule": r,
                        "label": move_label,
                        "dest": v,
                        "terminal": None
                    })
                    if v not in expanded_set:
                        queue.append(v)

            else:
                # Black turn
                if not b.pieces(chess.ROOK, chess.WHITE):
                    self.edges[u].append({
                        "type": "terminal_failure",
                        "reason": "loss_of_rook",
                        "dest": None
                    })
                    continue

                legal_replies = list(b.legal_moves)
                if not legal_replies:
                    self.edges[u].append({
                        "type": "terminal_failure",
                        "reason": "black_no_moves",
                        "dest": None
                    })
                    continue

                for bm in legal_replies:
                    bm_san = b.san(bm)
                    b_after_b = b.copy(stack=False)
                    b_after_b.push(bm)

                    # Check if White rook was captured by Black
                    if not b_after_b.pieces(chess.ROOK, chess.WHITE):
                        self.edges[u].append({
                            "type": "terminal_failure",
                            "reason": "loss_of_rook",
                            "move_str": bm_san,
                            "dest": None
                        })
                        continue

                    next_st_b = self.update_state_black(b_after_b, st)
                    next_st_b_tup = state_to_tuple(next_st_b)

                    w = self.intern_state(b_after_b.board_fen(), b_after_b.turn, next_st_b_tup)
                    self.edges[u].append({
                        "type": "black",
                        "move": bm.uci(),
                        "san": bm_san,
                        "label": bm_san,
                        "dest": w,
                        "terminal": None
                    })
                    if w not in expanded_set:
                        queue.append(w)

    def analyze_graph(self) -> Dict[str, MeasurementAuditV3]:
        """
        Analyzes the constructed shared graph:
        1. Cycle detection (finds any directed loop).
        2. Reachability of duplicate (board_fen, turn) positions:
           - Chain of 2 = 2nd occurrence audit event.
           - Chain of 3 = 3rd occurrence threefold repetition draw failure.
        3. Backward topological dynamic programming for L(s) and universal outcomes.
        4. Fifty-move bound with checkmate terminal precedence.
        5. Returns {root_fen: MeasurementAuditV3}.
        """
        num_nodes = len(self.id_to_state)

        # ---------------------------------------------------------------------
        # 1. Cycle Detection (DFS on shared graph)
        # ---------------------------------------------------------------------
        color = [0] * num_nodes  # 0: unvisited, 1: active, 2: finished
        is_in_cycle = [False] * num_nodes
        cycle_witnesses: Dict[int, List[str]] = {}

        def cycle_dfs(curr: int, path: List[int], move_path: List[str]):
            color[curr] = 1
            path.append(curr)

            for e in self.edges[curr]:
                dest = e.get("dest")
                if dest is None:
                    continue
                m_label = e.get("label", "")
                next_moves = move_path + [m_label]

                if color[dest] == 1:
                    # Loop detected!
                    cycle_idx = path.index(dest)
                    for n in path[cycle_idx:]:
                        is_in_cycle[n] = True
                    cycle_witnesses[curr] = next_moves + [f"[Cycle detected: loop returning to node {dest}]"]
                elif color[dest] == 0:
                    cycle_dfs(dest, path, next_moves)

            path.pop()
            color[curr] = 2

        for r_idx in self.root_fens.values():
            if color[r_idx] == 0:
                cycle_dfs(r_idx, [], [])

        # ---------------------------------------------------------------------
        # 2. Duplicate Position & Both-Turn Repetition Reachability
        # ---------------------------------------------------------------------
        # Group node IDs by position key (board_fen, turn)
        pos_to_nodes = defaultdict(list)
        for idx, (b_fen, turn, _) in enumerate(self.id_to_state):
            pos_to_nodes[(b_fen, turn)].append(idx)

        dup_positions = {p: nids for p, nids in pos_to_nodes.items() if len(nids) > 1}

        # Build forward adjacency list for reachability queries
        adj_fwd = defaultdict(list)
        for u in range(num_nodes):
            for e in self.edges[u]:
                dest = e.get("dest")
                if dest is not None:
                    adj_fwd[u].append((dest, e.get("label", "")))

        # Cache reachability results between duplicate nodes
        def find_path(src: int, tgt: int) -> Tuple[bool, List[str]]:
            visited = {src}
            q = [(src, [])]
            while q:
                curr, p = q.pop(0)
                if curr == tgt:
                    return True, p
                for nxt, lbl in adj_fwd[curr]:
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append((nxt, p + [lbl]))
            return False, []

        second_occurrence_pairs: List[Tuple[Tuple[str, bool], int, int, List[str]]] = []
        third_occurrence_triplets: List[Tuple[Tuple[str, bool], int, int, int, List[str]]] = []

        if dup_positions:
            for p_key, nids in dup_positions.items():
                for i in range(len(nids)):
                    for j in range(len(nids)):
                        if i != j:
                            reach, path_to_j = find_path(nids[i], nids[j])
                            if reach:
                                second_occurrence_pairs.append((p_key, nids[i], nids[j], path_to_j))
                                for k in range(len(nids)):
                                    if k != i and k != j:
                                        reach3, path_to_k = find_path(nids[j], nids[k])
                                        if reach3:
                                            full_loop = path_to_j + path_to_k
                                            third_occurrence_triplets.append((p_key, nids[i], nids[j], nids[k], full_loop))

        # ---------------------------------------------------------------------
        # 3. Backward DAG Dynamic Programming for Universal Outcome and L(s)
        # ---------------------------------------------------------------------
        # node_res[u] = (is_success, remaining_w_moves, longest_suffix_witness, failure_reason, failure_suffix_witness)
        node_res: Dict[int, Tuple[bool, int, List[str], Optional[str], Optional[List[str]]]] = {}

        def eval_node(u: int) -> Tuple[bool, int, List[str], Optional[str], Optional[List[str]]]:
            if u in node_res:
                return node_res[u]

            if is_in_cycle[u]:
                res = (False, 0, [], "threefold_repetition", cycle_witnesses.get(u, ["[Cycle loop detected]"]))
                node_res[u] = res
                return res

            turn = self.id_to_state[u][1]
            out_edges = self.edges[u]

            if not out_edges:
                res = (False, 0, [], "missing_moves", ["[Terminal node with no outgoing edges]"])
                node_res[u] = res
                return res

            if turn is True:
                # White node: Every permitted choice must succeed!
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
                            m_str = e.get("move_str")
                            first_failure_witness = ([m_str] if m_str else []) + [f"[{e.get('reason')}]"]
                        continue

                    m_label = e.get("label", "")
                    if e.get("terminal") == "checkmate":
                        if 1 > max_w_moves:
                            max_w_moves = 1
                            best_suffix = [m_label]
                        continue

                    dest = e.get("dest")
                    sub_succ, sub_w, sub_suff, sub_fail_r, sub_fail_w = eval_node(dest)
                    if not sub_succ:
                        overall_success = False
                        if first_failure_reason is None:
                            first_failure_reason = sub_fail_r
                            first_failure_witness = [m_label] + (sub_fail_w or [])
                    else:
                        total_w = 1 + sub_w
                        if total_w > max_w_moves:
                            max_w_moves = total_w
                            best_suffix = [m_label] + sub_suff

                if not overall_success:
                    res = (False, 0, [], first_failure_reason, first_failure_witness)
                else:
                    res = (True, max_w_moves, best_suffix, None, None)
                node_res[u] = res
                return res

            else:
                # Black node: Every legal reply must lead to checkmate!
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
                            m_str = e.get("move_str")
                            first_failure_witness = ([m_str] if m_str else []) + [f"[{e.get('reason')}]"]
                        continue

                    b_san = e.get("san", "")
                    dest = e.get("dest")
                    sub_succ, sub_w, sub_suff, sub_fail_r, sub_fail_w = eval_node(dest)
                    if not sub_succ:
                        overall_success = False
                        if first_failure_reason is None:
                            first_failure_reason = sub_fail_r
                            first_failure_witness = [b_san] + (sub_fail_w or [])
                    else:
                        if sub_w > max_w_moves:
                            max_w_moves = sub_w
                            best_suffix = [b_san] + sub_suff

                if not overall_success:
                    res = (False, 0, [], first_failure_reason, first_failure_witness)
                else:
                    res = (True, max_w_moves, best_suffix, None, None)
                node_res[u] = res
                return res

        # ---------------------------------------------------------------------
        # 4. Backward Reachability from Nodes to Roots (For Audit Propagation)
        # ---------------------------------------------------------------------
        # Precompute which roots can reach each node u, along with a witness prefix path
        # root_reach[root_idx] = dict: node_idx -> path_from_root_as_list_of_strings
        root_reach_paths: Dict[int, Dict[int, List[str]]] = {}

        for r_fen, r_idx in self.root_fens.items():
            paths = {r_idx: []}
            q_bfs = deque([r_idx])
            while q_bfs:
                curr = q_bfs.popleft()
                curr_p = paths[curr]
                for e in self.edges[curr]:
                    dest = e.get("dest")
                    if dest is not None and dest not in paths:
                        paths[dest] = curr_p + [e.get("label", "")]
                        q_bfs.append(dest)
            root_reach_paths[r_idx] = paths

        # ---------------------------------------------------------------------
        # 5. Build Final Audits for Each Root
        # ---------------------------------------------------------------------
        results: Dict[str, MeasurementAuditV3] = {}

        for fen, r_idx in self.root_fens.items():
            t0 = time.time()
            succ, longest_w, suff_witness, fail_r, fail_witness = eval_node(r_idx)

            reach_map = root_reach_paths[r_idx]

            # Gather all audit events from reachable nodes
            all_deep_red = []
            all_one_move = []
            all_gaps = []
            all_prescribed_failures = []
            all_reps = []

            for u_node, prefix_path in reach_map.items():
                for dr in self.node_deep_red[u_node]:
                    item = dict(dr)
                    item["witness"] = prefix_path + [item.get("move", "")]
                    all_deep_red.append(item)
                for om in self.node_one_move[u_node]:
                    item = dict(om)
                    item["witness"] = prefix_path
                    all_one_move.append(item)
                for gp in self.node_gaps[u_node]:
                    item = dict(gp)
                    item["witness"] = prefix_path
                    all_gaps.append(item)
                for pf in self.node_prescribed_failures[u_node]:
                    item = dict(pf)
                    item["witness"] = prefix_path + [item.get("move", "")]
                    all_prescribed_failures.append(item)

            # Check for second and third occurrences reachable from this root
            has_threefold = False
            threefold_witness = None

            for p_key, n1, n2, path_n1_n2 in second_occurrence_pairs:
                if n1 in reach_map:
                    # 2nd occurrence reachable from this root!
                    w_witness = reach_map[n1] + path_n1_n2
                    all_reps.append({
                        "board_fen": p_key[0],
                        "turn": "white" if p_key[1] else "black",
                        "occurrences": 2,
                        "witness": w_witness
                    })

            for p_key, n1, n2, n3, full_loop in third_occurrence_triplets:
                if n1 in reach_map:
                    # 3rd occurrence reachable from this root -> threefold repetition failure!
                    has_threefold = True
                    threefold_witness = reach_map[n1] + full_loop + [
                        f"[Threefold repetition on {'white' if p_key[1] else 'black'} turn: {p_key[0]}]"
                    ]
                    break

            if has_threefold:
                succ = False
                fail_r = "threefold_repetition"
                fail_witness = threefold_witness
                longest_w = 0

            # Fifty-move limit check with terminal precedence
            if succ:
                if len(suff_witness) > 100:
                    succ = False
                    fail_r = "fifty_move_limit"
                    fail_witness = suff_witness[:100] + ["[50-move limit reached: 100 halfmoves]"]
                    longest_w = 0

            results[fen] = MeasurementAuditV3(
                start_fen=fen,
                selector_scope=self.scope_label,
                is_success=succ,
                longest_line=longest_w if succ else None,
                failure_reason=fail_r if not succ else None,
                failure_witness=fail_witness if not succ else None,
                longest_line_witness=suff_witness if succ else None,
                deep_red_mismatches=all_deep_red,
                one_move_violations=all_one_move,
                instruction_gaps=all_gaps,
                prescribed_mate_failures=all_prescribed_failures,
                both_turn_repetitions=all_reps,
                nodes_in_shared_graph=num_nodes,
                duration_sec=time.time() - t0
            )

        return results
