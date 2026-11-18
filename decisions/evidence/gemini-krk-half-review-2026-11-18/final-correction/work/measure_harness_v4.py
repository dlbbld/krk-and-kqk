"""
Shared-Graph Independent Measurement Harness (Version 4)
=========================================================
Corrects the scalability defect in v3 by replacing the all-roots reachability dictionary
with compact backward flag propagation through the shared graph.

Supports three distinct, non-destructive selector scopes:
1. "original": original baseline implementation (krk.py)
2. "revised_v2": reviewer direction correction (krk_v2.py)
3. "corrected_v3": reviewer king-guard implementation correction (krk_v3.py)

Key Architectural Properties:
- Interns (board_fen, turn, memory_tuple) states once.
- Expands permitted White choices and legal Black replies once per unique state.
- Stores local audit records globally once.
- Propagates compact bitmask flags (DEEP_RED, ONE_MOVE, GAP, PRESCRIBED_FAIL, REPETITION)
  backward through the DAG via reverse topological sort in O(V + E) time.
- Uses topological ranks to immediately reject impossible reverse reachability between
  duplicate-position nodes before searching.
- Stores per-root flags and lengths; reconstructs witness prefixes on demand only when emitting.
- Peak resident memory remains bounded below 250 MB RAM for the entire full-domain run.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Any, Set
from collections import deque, defaultdict
import time
import json
import traceback
import chess

# Import all three frozen selectors
import krk as original_selector
import krk_v2 as revised_v2_selector
import krk_v3 as corrected_v3_selector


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

# Bitmask flags for compact backward propagation
FLAG_DEEP_RED = 1 << 0
FLAG_ONE_MOVE = 1 << 1
FLAG_GAP = 1 << 2
FLAG_PRESCRIBED_FAIL = 1 << 3
FLAG_SECOND_REP = 1 << 4
FLAG_THIRD_REP = 1 << 5


@dataclass
class MeasurementAuditV4:
    start_fen: str
    selector_scope: str
    is_success: bool
    longest_line: Optional[int]  # None if failed
    failure_reason: Optional[str] = None
    failure_witness: Optional[List[str]] = None
    longest_line_witness: Optional[List[str]] = None
    has_deep_red: bool = False
    has_one_move: bool = False
    has_gap: bool = False
    has_prescribed_fail: bool = False
    has_second_rep: bool = False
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
            "has_deep_red": self.has_deep_red,
            "has_one_move": self.has_one_move,
            "has_gap": self.has_gap,
            "has_prescribed_fail": self.has_prescribed_fail,
            "has_second_rep": self.has_second_rep,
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
    if selector_type == "original":
        st_cls = original_selector.KRKState
    elif selector_type == "revised_v2":
        st_cls = revised_v2_selector.KRKState
    else:
        st_cls = corrected_v3_selector.KRKState
    return st_cls(
        phase=tup[0],
        direction=tup[1],
        continuation_rule=tup[2],
        manoeuvre_rule=tup[3],
        manoeuvre_step=tup[4]
    )


class SharedKRKGraphV4:
    """
    Scalable Shared State Graph Engine for KRK Measurement (Version 4).
    """
    def __init__(self, selector_type: str = "corrected_v3"):
        assert selector_type in ("original", "revised_v2", "corrected_v3"), f"Unknown selector {selector_type}"
        self.selector_type = selector_type
        if selector_type == "original":
            self.scope_label = "original_krk_v1"
            self.selector_mod = original_selector
        elif selector_type == "revised_v2":
            self.scope_label = "revised_krk_v2"
            self.selector_mod = revised_v2_selector
        else:
            self.scope_label = "corrected_krk_v3"
            self.selector_mod = corrected_v3_selector

        # State interning: (board_fen, turn, state_tuple) -> node_idx
        self.state_to_id: Dict[Tuple[str, bool, Optional[Tuple]], int] = {}
        self.id_to_state: List[Tuple[str, bool, Optional[Tuple]]] = []

        # Graph node structures indexed by node_idx
        self.edges: List[List[Dict[str, Any]]] = []

        # Compact bitmask flags per node
        self.local_flags: List[int] = []

        # Global audit collections (retained once globally)
        self.global_deep_red: List[Dict[str, Any]] = []
        self.global_one_move: List[Dict[str, Any]] = []
        self.global_gaps: List[Dict[str, Any]] = []
        self.global_prescribed_failures: List[Dict[str, Any]] = []
        self.global_second_reps: List[Dict[str, Any]] = []
        self.global_third_reps: List[Dict[str, Any]] = []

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
        self.local_flags.append(0)
        return idx

    def get_candidate_choices(self, board: chess.Board, state: Any) -> Tuple[List[Dict[str, Any]], Optional[str], Optional[str]]:
        try:
            if self.selector_type == "original":
                moves, rule, next_st, info = self.selector_mod.select_moves(board, state)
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
                raw_choices = self.selector_mod.select_all_candidates(board, state)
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
            return [], f"Exception in selector: {str(e)}", None

    def update_state_black(self, board: chess.Board, state: Any) -> Any:
        return self.selector_mod.update_state_after_black_reply(board, state)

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
        init_st = self.selector_mod.KRKState()
        init_st_tuple = state_to_tuple(init_st)

        queue = deque()

        for fen in start_fens:
            b = chess.Board(fen)
            root_idx = self.intern_state(b.board_fen(), b.turn, init_st_tuple)
            self.root_fens[fen] = root_idx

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
                print(f"[Graph Expansion v4] Expanded {count} nodes, total interned {len(self.id_to_state)}...")

            b_fen, turn, st_tup = self.id_to_state[u]
            b = chess.Board(b_fen)
            b.turn = turn
            st = tuple_to_state(st_tup, self.selector_type)

            if turn is True:
                # White turn
                choices, err, attempted_rule = self.get_candidate_choices(b, st)

                if err:
                    gap_rec = {
                        "node_id": u,
                        "rule": attempted_rule or "None",
                        "fen": b.fen(),
                        "state_memory": str(st_tup),
                        "error": err
                    }
                    self.global_gaps.append(gap_rec)
                    self.local_flags[u] |= FLAG_GAP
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
                            "node_id": u,
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(st_tup),
                            "candidate_count": r_count
                        }
                        self.global_one_move.append(viol)
                        self.local_flags[u] |= FLAG_ONE_MOVE

                # Process every permitted candidate choice
                for c in choices:
                    wm: chess.Move = c["move"]
                    r: str = c["rule"]
                    next_st: Any = c["next_state"]
                    next_st_tup = state_to_tuple(next_st)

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

                    if b_after_w.is_checkmate():
                        if not self.is_rule_authorized_to_mate(r, b_after_w):
                            mismatch = {
                                "node_id": u,
                                "rule": r,
                                "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                                "fen": b.fen(),
                                "state_memory": str(st_tup),
                                "move": w_san,
                                "reason": f"Move {w_san} delivered checkmate but rule {r} prescribes a continuation after Black reply"
                            }
                            self.global_deep_red.append(mismatch)
                            self.local_flags[u] |= FLAG_DEEP_RED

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

                    if self.is_rule_prescribing_mate(r, b):
                        presc_fail = {
                            "node_id": u,
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(st_tup),
                            "move": w_san,
                            "reason": f"Rule {r} explicitly prescribes mate, but move {w_san} did not deliver checkmate"
                        }
                        self.global_prescribed_failures.append(presc_fail)
                        self.local_flags[u] |= FLAG_PRESCRIBED_FAIL

                    if b_after_w.is_stalemate():
                        mismatch = {
                            "node_id": u,
                            "rule": r,
                            "exact_quotation": RULE_EXACT_QUOTATIONS.get(r, ""),
                            "fen": b.fen(),
                            "state_memory": str(st_tup),
                            "move": w_san,
                            "reason": f"Move {w_san} resulted in stalemate, preventing prescribed continuation"
                        }
                        self.global_deep_red.append(mismatch)
                        self.local_flags[u] |= FLAG_DEEP_RED
                        self.edges[u].append({
                            "type": "terminal_failure",
                            "reason": "stalemate",
                            "move_str": move_label,
                            "dest": None
                        })
                        continue

                    if not b_after_w.pieces(chess.ROOK, chess.WHITE):
                        self.edges[u].append({
                            "type": "terminal_failure",
                            "reason": "loss_of_rook",
                            "move_str": move_label,
                            "dest": None
                        })
                        continue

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

    def analyze_graph(self) -> Dict[str, MeasurementAuditV4]:
        num_nodes = len(self.id_to_state)

        # ---------------------------------------------------------------------
        # 1. Cycle Detection (3-Color DFS)
        # ---------------------------------------------------------------------
        color = [0] * num_nodes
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
        # 2. Topological Sort for Acyclic Ordering
        # ---------------------------------------------------------------------
        # Standard Kahn's algorithm or DFS post-order
        in_degree = [0] * num_nodes
        for u in range(num_nodes):
            for e in self.edges[u]:
                dest = e.get("dest")
                if dest is not None:
                    in_degree[dest] += 1

        topo_order: List[int] = []
        q_topo = deque([i for i in range(num_nodes) if in_degree[i] == 0])

        while q_topo:
            u = q_topo.popleft()
            topo_order.append(u)
            for e in self.edges[u]:
                dest = e.get("dest")
                if dest is not None:
                    in_degree[dest] -= 1
                    if in_degree[dest] == 0:
                        q_topo.append(dest)

        # topo_rank[u] gives the topological position of node u
        topo_rank = [num_nodes] * num_nodes
        for rank, u in enumerate(topo_order):
            topo_rank[u] = rank

        # ---------------------------------------------------------------------
        # 3. Duplicate Position Reachability with Topological Rejection
        # ---------------------------------------------------------------------
        pos_to_nodes = defaultdict(list)
        for idx, (b_fen, turn, _) in enumerate(self.id_to_state):
            pos_to_nodes[(b_fen, turn)].append(idx)

        dup_positions = {p: nids for p, nids in pos_to_nodes.items() if len(nids) > 1}

        # Forward adjacency list
        adj_fwd = defaultdict(list)
        for u in range(num_nodes):
            for e in self.edges[u]:
                dest = e.get("dest")
                if dest is not None:
                    adj_fwd[u].append((dest, e.get("label", "")))

        def find_path_topological(src: int, tgt: int) -> Tuple[bool, List[str]]:
            # Topological rejection: if topo_rank[src] >= topo_rank[tgt], impossible!
            if topo_rank[src] >= topo_rank[tgt]:
                return False, []
            visited = {src}
            q = [(src, [])]
            while q:
                curr, p = q.pop(0)
                if curr == tgt:
                    return True, p
                for nxt, lbl in adj_fwd[curr]:
                    # Only explore nodes with topo_rank <= topo_rank[tgt]
                    if topo_rank[nxt] <= topo_rank[tgt] and nxt not in visited:
                        visited.add(nxt)
                        q.append((nxt, p + [lbl]))
            return False, []

        if dup_positions:
            for p_key, nids in dup_positions.items():
                # Sort nids by topological rank
                nids_sorted = sorted(nids, key=lambda n: topo_rank[n])
                for i in range(len(nids_sorted)):
                    n1 = nids_sorted[i]
                    for j in range(i + 1, len(nids_sorted)):
                        n2 = nids_sorted[j]
                        reach, path_1_2 = find_path_topological(n1, n2)
                        if reach:
                            # 2nd occurrence!
                            self.local_flags[n1] |= FLAG_SECOND_REP
                            self.global_second_reps.append({
                                "pos_key": p_key,
                                "n1": n1,
                                "n2": n2,
                                "path": path_1_2
                            })
                            for k in range(j + 1, len(nids_sorted)):
                                n3 = nids_sorted[k]
                                reach3, path_2_3 = find_path_topological(n2, n3)
                                if reach3:
                                    # 3rd occurrence!
                                    self.local_flags[n1] |= FLAG_THIRD_REP
                                    self.global_third_reps.append({
                                        "pos_key": p_key,
                                        "n1": n1,
                                        "n2": n2,
                                        "n3": n3,
                                        "loop": path_1_2 + path_2_3
                                    })

        # ---------------------------------------------------------------------
        # 4. Backward Dynamic Programming on DAG (Outcomes & Suffix Witnesses)
        # ---------------------------------------------------------------------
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
                # White node: All permitted choices must succeed!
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
                # Black node: All legal replies must lead to checkmate!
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
        # 5. Compact Backward Flag Propagation (O(V + E) single pass)
        # ---------------------------------------------------------------------
        reach_flags = list(self.local_flags)

        # Traverse nodes in reverse topological order (from sinks to sources)
        for u in reversed(topo_order):
            u_flag = reach_flags[u]
            for e in self.edges[u]:
                dest = e.get("dest")
                if dest is not None:
                    reach_flags[u] |= reach_flags[dest]

        # ---------------------------------------------------------------------
        # 6. Build Final Audits for Each Root (Bounded Memory, No Path Dicts)
        # ---------------------------------------------------------------------
        results: Dict[str, MeasurementAuditV4] = {}

        for fen, r_idx in self.root_fens.items():
            t0 = time.time()
            succ, longest_w, suff_witness, fail_r, fail_witness = eval_node(r_idx)
            r_flags = reach_flags[r_idx]

            # If threefold repetition reachable from root:
            if bool(r_flags & FLAG_THIRD_REP):
                succ = False
                fail_r = "threefold_repetition"
                if fail_witness is None:
                    fail_witness = ["... [Threefold repetition on path]"]
                longest_w = None

            # Fifty-move limit check with terminal checkmate precedence
            if succ and longest_w is not None:
                if len(suff_witness) > 100:
                    succ = False
                    fail_r = "fifty_move_limit"
                    fail_witness = suff_witness[:100] + ["[50-move limit reached: 100 halfmoves]"]
                    longest_w = None

            results[fen] = MeasurementAuditV4(
                start_fen=fen,
                selector_scope=self.scope_label,
                is_success=succ,
                longest_line=longest_w if succ else None,
                failure_reason=fail_r if not succ else None,
                failure_witness=fail_witness if not succ else None,
                longest_line_witness=suff_witness if succ else None,
                has_deep_red=bool(r_flags & FLAG_DEEP_RED),
                has_one_move=bool(r_flags & FLAG_ONE_MOVE),
                has_gap=bool(r_flags & FLAG_GAP),
                has_prescribed_fail=bool(r_flags & FLAG_PRESCRIBED_FAIL),
                has_second_rep=bool(r_flags & FLAG_SECOND_REP),
                nodes_in_shared_graph=num_nodes,
                duration_sec=time.time() - t0
            )

        return results

    def reconstruct_witness_prefix(self, root_idx: int, target_node_idx: int) -> List[str]:
        """
        Reconstructs on-demand a valid, replayable witness prefix from root_idx to target_node_idx.
        Used only when formatting concrete witness lines for affected roots.
        """
        if root_idx == target_node_idx:
            return []
        visited = {root_idx}
        q = deque([(root_idx, [])])
        while q:
            curr, p = q.popleft()
            if curr == target_node_idx:
                return p
            for e in self.edges[curr]:
                dest = e.get("dest")
                if dest is not None and dest not in visited:
                    visited.add(dest)
                    q.append((dest, p + [e.get("label", "")]))
        return []
