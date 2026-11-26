"""Generic graph builder and universal mating / longest-line solver for KQK Knight Follow.

Checkpoint 1: Core graph builder, universal mating / longest-line solver, and bounded sample runner.
"""

from dataclasses import dataclass, field
import hashlib
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple
import chess
import selector
from selector import InstructionGapError, MethodState, SelectionResult

# Compact representation of a board position: (wk_sq, q_sq, bk_sq, turn_is_white)
BoardKey = Tuple[int, int, int, bool]
# Full White-turn method node key: (wk_sq, q_sq, bk_sq, state_mode, state_target)
NodeKey = Tuple[int, int, int, str, str]


@dataclass
class BranchTransition:
    """Represents one permitted White candidate move from a NodeKey and all legal Black replies."""

    white_move_uci: str
    rule: str
    phase: int
    next_mode: str
    next_target: str
    is_checkmate: bool = False
    is_stalemate_or_draw: bool = False
    is_illegal_move: bool = False
    continuation_mismatch: Optional[str] = None
    # List of (black_move_uci, resulting_child_node_or_None_if_queen_captured, queen_captured_bool)
    black_replies: List[Tuple[str, Optional[NodeKey], bool]] = field(default_factory=list)


@dataclass
class GraphNode:
    """A White-to-move position paired with remembered MethodState."""

    key: NodeKey
    fen: str
    resolved_entry: Optional[str] = None
    phase: Optional[int] = None
    rule: Optional[str] = None
    single_move_claimed: bool = False
    single_move_violation: Optional[str] = None
    instruction_gap_rule: Optional[str] = None
    instruction_gap_msg: Optional[str] = None
    transitions: List[BranchTransition] = field(default_factory=list)


@dataclass
class NodeEvaluation:
    """Universal solver evaluation for a GraphNode."""

    key: NodeKey
    universally_mates: bool
    longest_line_moves: Optional[int] = None  # L(u) in White moves if universally_mates
    worst_witness_line: List[Tuple[str, str, Optional[str]]] = field(default_factory=list)
    failure_reasons: Set[str] = field(default_factory=set)
    has_cycle: bool = False
    has_queen_loss: bool = False
    has_stalemate: bool = False
    has_instruction_gap: bool = False
    has_fifty_move_exceeded: bool = False
    has_continuation_mismatch: bool = False
    has_single_move_violation: bool = False


def make_board_from_squares(wk_sq: int, q_sq: int, bk_sq: int, turn: bool = chess.WHITE) -> chess.Board:
    b = chess.Board.empty()
    b.set_piece_at(wk_sq, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(q_sq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk_sq, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.halfmove_clock = 0
    b.fullmove_number = 1
    return b


def enumerate_kqk_starts(limit: Optional[int] = None) -> List[Tuple[int, int, int]]:
    """Enumerates legal KQK starting positions (wk_sq, q_sq, bk_sq) with White to move."""
    starts: List[Tuple[int, int, int]] = []
    for wk in chess.SQUARES:
        for q in chess.SQUARES:
            if q == wk:
                continue
            for bk in chess.SQUARES:
                if bk == wk or bk == q:
                    continue
                if chess.square_distance(wk, bk) <= 1:
                    continue
                b = make_board_from_squares(wk, q, bk, chess.WHITE)
                if not b.is_valid():
                    continue
                starts.append((wk, q, bk))
                if limit is not None and len(starts) >= limit:
                    return starts
    return starts


class MethodGraphBuilder:
    """Builds the directed state graph of all reachable (board, MethodState) configurations."""

    def __init__(
        self,
        selector_fn: Callable[[chess.Board, MethodState], SelectionResult] = selector.select_moves,
    ):
        self.selector_fn = selector_fn
        self.nodes: Dict[NodeKey, GraphNode] = {}

    def expand_from_starts(self, starts: Sequence[Tuple[int, int, int]]) -> List[NodeKey]:
        start_keys: List[NodeKey] = []
        stack: List[NodeKey] = []
        for wk, q, bk in starts:
            k: NodeKey = (wk, q, bk, "phase", "0")
            start_keys.append(k)
            if k not in self.nodes:
                stack.append(k)

        while stack:
            key = stack.pop()
            if key in self.nodes:
                continue
            node = self._build_node(key)
            self.nodes[key] = node
            for tr in node.transitions:
                for _, child_key, queen_captured in tr.black_replies:
                    if not queen_captured and child_key is not None and child_key not in self.nodes:
                        stack.append(child_key)

        return start_keys

    def _build_node(self, key: NodeKey) -> GraphNode:
        wk, q, bk, mode, target = key
        board = make_board_from_squares(wk, q, bk, chess.WHITE)
        fen = board.fen()
        state = MethodState(mode, target)

        try:
            res = self.selector_fn(board, state)
        except InstructionGapError as e:
            return GraphNode(
                key=key,
                fen=fen,
                instruction_gap_rule=e.rule,
                instruction_gap_msg=e.message,
            )

        node = GraphNode(
            key=key,
            fen=fen,
            resolved_entry=res.resolved_entry,
            phase=res.phase,
            rule=res.rule,
            single_move_claimed=res.single_move_claimed,
            single_move_violation=res.single_move_violation,
        )

        legal_set = set(board.legal_moves)
        for cand in res.candidates:
            w_move = cand.move
            next_mode = cand.next_state.mode
            next_target = cand.next_state.target
            if w_move not in legal_set:
                node.transitions.append(
                    BranchTransition(
                        white_move_uci=w_move.uci(),
                        rule=res.rule,
                        phase=res.phase,
                        next_mode=next_mode,
                        next_target=next_target,
                        is_illegal_move=True,
                    )
                )
                continue

            b2 = board.copy(stack=False)
            b2.push(w_move)

            is_mate = b2.is_checkmate()
            is_over = b2.is_game_over()
            mismatch: Optional[str] = None
            if next_mode == "terminal":
                if not is_mate:
                    mismatch = (
                        f"Rule {res.rule} move {w_move.uci()} claims terminal mate "
                        f"but position is not checkmate."
                    )
            else:
                if is_over:
                    outcome = "checkmate" if is_mate else "stalemate/draw"
                    mismatch = (
                        f"DEEP RED: Rule {res.rule} move {w_move.uci()} prescribes "
                        f"continuation {cand.next_state.describe()} after Black's move, "
                        f"but White's move ends the game immediately by {outcome}."
                    )

            tr = BranchTransition(
                white_move_uci=w_move.uci(),
                rule=res.rule,
                phase=res.phase,
                next_mode=next_mode,
                next_target=next_target,
                is_checkmate=is_mate,
                is_stalemate_or_draw=(is_over and not is_mate),
                continuation_mismatch=mismatch,
            )

            if not is_over:
                wk2 = wk if w_move.from_square != wk else w_move.to_square
                q2 = q if w_move.from_square != q else w_move.to_square
                for bm in b2.legal_moves:
                    bk2 = bm.to_square
                    if bk2 == q2:
                        tr.black_replies.append((bm.uci(), None, True))
                    else:
                        child_key: NodeKey = (wk2, q2, bk2, next_mode, next_target)
                        tr.black_replies.append((bm.uci(), child_key, False))

            node.transitions.append(tr)

        return node


class UniversalSolver:
    """Evaluates universal checkmate success and longest mating line L(u) across all branches."""

    def __init__(self, nodes: Dict[NodeKey, GraphNode]):
        self.nodes = nodes
        self.evals: Dict[NodeKey, NodeEvaluation] = {}
        self._color: Dict[NodeKey, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def solve_all(self, target_keys: Optional[Sequence[NodeKey]] = None) -> Dict[NodeKey, NodeEvaluation]:
        keys = list(target_keys) if target_keys is not None else list(self.nodes.keys())
        for k in keys:
            if self._color.get(k, 0) == 0:
                self._dfs(k)
        return self.evals

    def _dfs(self, key: NodeKey) -> NodeEvaluation:
        self._color[key] = 1
        node = self.nodes[key]
        ev = NodeEvaluation(key=key, universally_mates=True)

        if node.single_move_violation:
            ev.has_single_move_violation = True

        if node.instruction_gap_rule is not None or not node.transitions:
            ev.universally_mates = False
            ev.has_instruction_gap = True
            ev.failure_reasons.add(f"instruction_gap:{node.instruction_gap_rule or 'empty'}")
            self._color[key] = 2
            self.evals[key] = ev
            return ev

        max_moves = 0

        for tr in node.transitions:
            if tr.continuation_mismatch:
                ev.has_continuation_mismatch = True

            if tr.is_illegal_move:
                ev.universally_mates = False
                ev.failure_reasons.add("illegal_move")
                continue

            if tr.is_checkmate:
                if 1 > max_moves:
                    max_moves = 1
                continue

            if tr.is_stalemate_or_draw:
                ev.universally_mates = False
                ev.has_stalemate = True
                ev.failure_reasons.add("stalemate_or_draw")
                continue

            if tr.next_mode == "terminal":
                ev.universally_mates = False
                ev.failure_reasons.add("non_mating_terminal_rule")
                continue

            if not tr.black_replies:
                ev.universally_mates = False
                ev.failure_reasons.add("no_black_replies_non_mate")
                continue

            for bm_uci, child_key, queen_captured in tr.black_replies:
                if queen_captured or child_key is None:
                    ev.universally_mates = False
                    ev.has_queen_loss = True
                    ev.failure_reasons.add("loss_of_queen")
                    continue

                c_color = self._color.get(child_key, 0)
                if c_color == 1:
                    # Cycle in (board, MethodState) graph
                    ev.universally_mates = False
                    ev.has_cycle = True
                    ev.failure_reasons.add("cycle")
                    continue

                child_ev = self.evals[child_key] if c_color == 2 else self._dfs(child_key)

                # Propagate audit flags reachable on any permitted branch
                if child_ev.has_continuation_mismatch:
                    ev.has_continuation_mismatch = True
                if child_ev.has_single_move_violation:
                    ev.has_single_move_violation = True
                if child_ev.has_instruction_gap:
                    ev.has_instruction_gap = True

                if not child_ev.universally_mates:
                    ev.universally_mates = False
                    ev.failure_reasons.update(child_ev.failure_reasons)
                    ev.has_cycle = ev.has_cycle or child_ev.has_cycle
                    ev.has_queen_loss = ev.has_queen_loss or child_ev.has_queen_loss
                    ev.has_stalemate = ev.has_stalemate or child_ev.has_stalemate
                else:
                    assert child_ev.longest_line_moves is not None
                    cand_len = 1 + child_ev.longest_line_moves
                    if cand_len > max_moves:
                        max_moves = cand_len

        if ev.universally_mates:
            ev.longest_line_moves = max_moves
            if max_moves > 50:
                ev.universally_mates = False
                ev.has_fifty_move_exceeded = True
                ev.failure_reasons.add("exceeds_50_white_moves")

        self._color[key] = 2
        self.evals[key] = ev
        return ev


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def run_bounded_sample(sample_size: int = 250) -> None:
    print("=== Frozen First-Stage File SHA-256 Hashes ===")
    for p in ["/work/instructions.md", "/work/reading.md", "/work/selector.py"]:
        print(f"  {p}: {file_sha256(p)}")

    starts = enumerate_kqk_starts(limit=sample_size)
    print(f"\n=== Running Bounded Sample ({len(starts)} legal KQK starts) ===")
    builder = MethodGraphBuilder()
    start_keys = builder.expand_from_starts(starts)
    print(f"Expanded reachable graph nodes: {len(builder.nodes)}")

    solver = UniversalSolver(builder.nodes)
    evals = solver.solve_all(start_keys)

    succ = [evals[k] for k in start_keys if evals[k].universally_mates]
    fail = [evals[k] for k in start_keys if not evals[k].universally_mates]
    max_l = max((e.longest_line_moves for e in succ if e.longest_line_moves is not None), default=None)
    mean_l = (
        sum(e.longest_line_moves for e in succ if e.longest_line_moves is not None) / len(succ)
        if succ
        else None
    )
    red_count = sum(1 for k in start_keys if evals[k].has_continuation_mismatch)
    one_move_count = sum(1 for k in start_keys if evals[k].has_single_move_violation)
    gap_count = sum(1 for k in start_keys if evals[k].has_instruction_gap)

    print(f"Sample starts examined: {len(start_keys)}")
    print(f"Starts universally mating (<=50 White moves): {len(succ)}")
    print(f"Failing starts in sample: {len(fail)}")
    print(f"Sample Max L(s): {max_l}")
    print(f"Sample Mean L(s): {mean_l:.3f}" if mean_l is not None else "Sample Mean L(s): N/A")
    print(f"Sample DEEP RED mismatches: {red_count}")
    print(f"Sample One-move (*) violations: {one_move_count}")
    print(f"Sample Instruction gaps: {gap_count}")


if __name__ == "__main__":
    run_bounded_sample(250)
