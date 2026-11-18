"""Exhaustive and bounded graph measurement harness for frozen `knight_follow.py`.

Measures the frozen independent selector `/work/knight_follow.py` without modifying
it, exploring ALL permitted White candidates, distinct method memories, and ALL
legal Black replies.

Core correctness properties:
1. Bipartite state graph G = (V_W U V_B, E):
   - White-to-move nodes V_W: `(board_key, MethodMemory)`
   - Black-to-move nodes V_B: `(board_key, post_white_MethodMemory)`
   Every reachable `(board_key, mem)` is evaluated by the selector at most once,
   while preserving exact per-candidate transitions and distinct memories.
2. Cycle & non-termination detection:
   - Iterative Tarjan SCC over G detects every cycle (whether anchored on White's
     or Black's turn) and propagates `cycle_non_terminating` backward to all
     ancestors.
3. Exact threefold board-history repetition across BOTH turns AND distinct memories:
   - Any node that can reach a cycle in G trivially has a threefold repetition.
   - On the remaining acyclic DAG G_dag, a board position `(board_key, turn)` can
     occur 3 times on a path iff there exist 3 distinct non-terminal nodes
     `v1, v2, v3` sharing `(board_key, turn)` (hence 3 distinct memories) with
     `v1 ->+ v2 ->+ v3`. Checked exactly using the DAG topological/depth invariant
     (`max_plies_to_end[v_a] >= max_plies_to_end[v_b] + 2`) and pruned reachability,
     then propagated backward to all affected ancestor starts.
   - Strictly distinguishes twofold board occurrences (not a draw) from threefold
     repetitions (claimable draw failure).
4. Exact 50-move draw accounting on both turns:
   - Counts both plies from each start's initial `halfmove_clock` (0 for standard
     KQK starts). A non-terminal position at `halfmove_clock >= 100` on EITHER
     turn is a 50-move draw failure; checkmate on White's 50th move (`halfmove=99`)
     succeeds, while a non-mating 50th White move followed by Black's 50th reply
     (`halfmove=100`) fails.
5. Complete audit-flag propagation through shared/cached subgraphs:
   - Every local diagnostic (`INSTRUCTION_GAP`, `UNIQUENESS_CLAIM_VIOLATION`,
     `DEEP_RED_TERMINAL_MISMATCH`, `DEEP_RED_NON_MATE_ON_4_2`,
     `DEEP_RED_EXIT_STATE_MISMATCH`, `NOTE_CLAIM_VIOLATION`, `INVARIANT_ANOMALY`)
     and every failure flag is propagated backward over the FULL graph G to every
     affected root start, with concrete replayable witness lines.
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
import csv
from dataclasses import dataclass, field
import datetime
import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Any, Callable, Iterable, Optional

import chess

import knight_follow as kf

FROZEN_FILES: tuple[str, ...] = (
    "/work/instructions.md",
    "/work/reading.md",
    "/work/knight_follow.py",
)

# Exact instruction quotations indexed by rule for witness reports.
RULE_QUOTATIONS: dict[str, str] = {
    "1.1": (
        "If a queen move to a square guarded by our king or a square not attacked by "
        "Black's king can build a valid quarter cage, play it - Then if this move "
        "produces mate, we are finished. Otherwise, after any Black move, proceed to phase two."
    ),
    "1.2": (
        "If the queen is neither in a corner nor on a king-free edge line, move it to "
        "any king-free edge line, to a square not attacked by Black's king, including "
        "a corner - Then after Black's move, if there is a valid quarter cage, proceed "
        "to phase two. Otherwise, continue with 1.1."
    ),
    "1.3": (
        "Move the queen to any free corner not attacked by Black's king - Then after "
        "any Black move, continue with 1.1."
    ),
    "2.1": (
        "Move the queen along its rank, file or diagonal to a square guarded by our "
        "king or a square not attacked by Black's king to make the smallest valid "
        "quarter cage available with the same quarter cage corner - Then if this move "
        "produces mate, we are finished. Otherwise, after any Black move, proceed to phase three."
    ),
    "3.1": (
        "* If Black's king is in a corner, move the queen to a queen cage lock square "
        "of that corner - Then after any Black move, continue with 4.1."
    ),
    "3.2": (
        "* If the queen stands on an edge rank and the queen is at knight distance, "
        "move the queen along its file to knight distance from Black's king - Then "
        "after any Black move, continue with 3.1."
    ),
    "3.3": (
        "* If the queen stands on an edge file and the queen is at knight distance, "
        "move the queen along its rank to knight distance from Black's king - Then "
        "after any Black move, continue with 3.1."
    ),
    "3.4": (
        "If the queen is not at knight distance and you can move it to a square at "
        "knight distance, keeping a valid quarter cage with the same quarter cage "
        "corner, play it - Then if after White's move there is a target cage, after "
        "any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."
    ),
    "3.5": (
        "* If the queen is at knight distance and you can move it to another square at "
        "knight distance, keeping a valid quarter cage with the same quarter cage "
        "corner, play it - Then if after White's move there is a target cage, after "
        "any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."
    ),
    "3.6": (
        "Move our king to any square outside the valid quarter cage - Then after any "
        "Black move, continue with 3.1."
    ),
    "4.1": (
        "* If our king is not on the support mating square, move it one square, "
        "staying outside the valid quarter cage. ... Then after any Black move, continue with 4.1."
    ),
    "4.2": "* Move the queen to the mating square. This is mate.",
}


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def pack_kqk(wk: int, wq: int, bk: int) -> int:
    """Pack (wk, wq, bk) squares (0..63) into a compact 18-bit integer key."""
    return wk | (wq << 6) | (bk << 12)


def unpack_kqk(key: int) -> tuple[int, int, int]:
    return key & 63, (key >> 6) & 63, (key >> 12) & 63


def board_from_kqk(wk: int, wq: int, bk: int, turn: bool = chess.WHITE, halfmove: int = 0) -> chess.Board:
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    b.castling_rights = 0
    b.ep_square = None
    b.halfmove_clock = halfmove
    b.fullmove_number = 1
    return b


def board_key_from_board(board: chess.Board) -> Any:
    """Return a canonical position key (excluding clocks) for KQK or general boards."""
    pm = board.piece_map()
    if len(pm) == 3:
        wk = wq = bk = -1
        for sq, p in pm.items():
            if p.color == chess.WHITE and p.piece_type == chess.KING:
                wk = sq
            elif p.color == chess.WHITE and p.piece_type == chess.QUEEN:
                wq = sq
            elif p.color == chess.BLACK and p.piece_type == chess.KING:
                bk = sq
        if wk >= 0 and wq >= 0 and bk >= 0:
            return pack_kqk(wk, wq, bk)
    # Fallback for any synthetic control board (e.g. KK or extra pieces): exact EPD.
    return board.epd()


def enumerate_legal_kqk_starts(limit: Optional[int] = None) -> list[tuple[int, int, int]]:
    """Independently enumerate every legal KQK White-to-move position.

    Uses direct geometric legality checks (distinct squares, non-adjacent kings,
    Black king not attacked by White queen along an unblocked rank/file/diagonal),
    cross-verified on sample/all positions against `chess.Board.is_valid()`.
    """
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
            # Squares from which a White queen would attack bk (blocked by wk if between).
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


def count_legal_kqk_starts_formula() -> dict[str, int]:
    """Independently derive the exact count of legal KQK White-to-move starts."""
    total_distinct = 64 * 63 * 62
    adj_king_pairs = 0
    non_adj_king_pairs = 0
    in_check_triples = 0
    legal_triples = 0
    king_attacks = chess.BB_KING_ATTACKS
    for wk in range(64):
        wk_bb = chess.BB_SQUARES[wk]
        wk_adj = king_attacks[wk]
        for bk in range(64):
            if bk == wk:
                continue
            if wk_adj & chess.BB_SQUARES[bk]:
                adj_king_pairs += 1
                continue
            non_adj_king_pairs += 1
            occ = wk_bb | chess.BB_SQUARES[bk]
            q_att = (
                chess.BB_RANK_ATTACKS[bk][chess.BB_RANK_MASKS[bk] & occ]
                | chess.BB_FILE_ATTACKS[bk][chess.BB_FILE_MASKS[bk] & occ]
                | chess.BB_DIAG_ATTACKS[bk][chess.BB_DIAG_MASKS[bk] & occ]
            )
            # Exclude wk itself from q_att (wq cannot occupy wk or bk).
            att_count = (q_att & ~occ).bit_count()
            in_check_triples += att_count
            legal_triples += 62 - att_count
    assert (adj_king_pairs * 62) + in_check_triples + legal_triples == total_distinct
    return {
        "total_distinct_triples": total_distinct,
        "adjacent_king_pairs": adj_king_pairs,
        "adjacent_king_triples": adj_king_pairs * 62,
        "non_adjacent_king_pairs": non_adj_king_pairs,
        "black_in_check_triples": in_check_triples,
        "legal_white_to_move_starts": legal_triples,
    }


@dataclass(frozen=True)
class Edge:
    """Directed transition in the bipartite state graph G."""

    move_uci: str
    move_san: str
    dst_nid: int  # >= 0 for a graph node in G, -1 for terminal outcome
    terminal_kind: Optional[str] = None  # 'mate', 'stalemate', 'queen_loss', 'non_mate_4_2', 'error_terminal'
    rule: Optional[str] = None  # selecting rule on W->B edges


@dataclass
class StartOutcome:
    """Per-start verified outcome and audit summary."""

    start_index: int
    fen: str
    initial_halfmove: int
    root_nid: int
    succeeds_every_line: bool
    longest_mating_white_moves: Optional[int]  # L(s) if succeeds_every_line, else None
    max_nonterminal_halfmove: Optional[int]  # None if cycle reachable
    failures: tuple[str, ...]
    audits: tuple[str, ...]


@dataclass
class VerificationReport:
    """Complete result of `verify_graph`."""

    exhaustive_domain: bool
    starts_examined: int
    starts_succeeding: int
    all_start_max_L: Optional[int]
    all_start_sum_L: Optional[int]
    all_start_mean_L: Optional[float]
    success_cohort_max_L: Optional[int]
    success_cohort_sum_L: Optional[int]
    success_cohort_mean_L: Optional[float]
    failure_start_counts: dict[str, int]
    audit_start_counts: dict[str, int]
    audit_position_counts: dict[str, int]
    uniqueness_violations_by_rule: dict[str, int]
    instruction_gaps_by_rule: dict[str, int]
    deep_red_by_rule: dict[str, int]
    graph_stats: dict[str, int]
    witnesses: dict[str, Any]
    per_start: list[StartOutcome]


def _reconstruct_board_from_key(bkey: Any, turn: bool) -> chess.Board:
    if isinstance(bkey, int):
        wk, wq, bk = unpack_kqk(bkey)
        return board_from_kqk(wk, wq, bk, turn=turn, halfmove=0)
    b = chess.Board()
    b.set_epd(str(bkey))
    b.turn = turn
    b.halfmove_clock = 0
    return b


def _pruned_dag_path(
    src: int,
    dst: int,
    node_out: list[list[Edge]],
    in_dag: list[bool],
    topo_idx: list[int],
    max_plies_to_end: list[int],
) -> Optional[list[tuple[int, Edge]]]:
    """Find a directed path src ->+ dst inside G_dag using exact topo & depth pruning."""
    target_topo = topo_idx[dst]
    target_depth = max_plies_to_end[dst]
    if topo_idx[src] >= target_topo or max_plies_to_end[src] < target_depth + 2:
        return None

    parent: dict[int, tuple[int, Edge]] = {}
    stack: list[int] = [src]
    visited: set[int] = {src}

    while stack:
        u = stack.pop()
        for e in node_out[u]:
            v = e.dst_nid
            if v < 0 or not in_dag[v]:
                continue
            if v == dst:
                parent[v] = (u, e)
                path: list[tuple[int, Edge]] = []
                cur = dst
                while cur != src:
                    pu, pe = parent[cur]
                    path.append((pu, pe))
                    cur = pu
                path.reverse()
                return path
            if v in visited:
                continue
            if topo_idx[v] >= target_topo or max_plies_to_end[v] < target_depth + 1:
                continue
            visited.add(v)
            parent[v] = (u, e)
            stack.append(v)
    return None


def _tarjan_scc_iterative(node_out: list[list[Edge]]) -> list[list[int]]:
    """Non-recursive Tarjan strongly connected components algorithm in O(|V| + |E|)."""
    n = len(node_out)
    index = 0
    indices = [-1] * n
    lowlink = [0] * n
    on_stack = [False] * n
    tarjan_stack: list[int] = []
    sccs: list[list[int]] = []

    for start in range(n):
        if indices[start] != -1:
            continue
        call_stack: list[tuple[int, int]] = [(start, 0)]
        indices[start] = lowlink[start] = index
        index += 1
        tarjan_stack.append(start)
        on_stack[start] = True

        while call_stack:
            u, ei = call_stack[-1]
            edges = node_out[u]
            if ei < len(edges):
                call_stack[-1] = (u, ei + 1)
                v = edges[ei].dst_nid
                if v < 0:
                    continue
                if indices[v] == -1:
                    indices[v] = lowlink[v] = index
                    index += 1
                    tarjan_stack.append(v)
                    on_stack[v] = True
                    call_stack.append((v, 0))
                elif on_stack[v]:
                    if indices[v] < lowlink[u]:
                        lowlink[u] = indices[v]
            else:
                call_stack.pop()
                if lowlink[u] == indices[u]:
                    comp: list[int] = []
                    while True:
                        w = tarjan_stack.pop()
                        on_stack[w] = False
                        comp.append(w)
                        if w == u:
                            break
                    sccs.append(comp)
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]
    return sccs


def _reverse_bfs_propagate(
    seeds: Iterable[int],
    rev_adj: list[list[tuple[int, Edge]]],
) -> tuple[set[int], dict[int, Optional[Edge]]]:
    """Propagate a property backward over G, recording shortest next edge toward a seed."""
    reached: set[int] = set()
    next_edge: dict[int, Optional[Edge]] = {}
    q: deque[int] = deque()
    for s in seeds:
        if s not in reached:
            reached.add(s)
            next_edge[s] = None
            q.append(s)
    while q:
        v = q.popleft()
        for u, e in rev_adj[v]:
            if u not in reached:
                reached.add(u)
                next_edge[u] = e
                q.append(u)
    return reached, next_edge


def verify_graph(
    starts: list[tuple[chess.Board, kf.MethodMemory]],
    selector_fn: Callable[[chess.Board, kf.MethodMemory], kf.SelectionResult] = kf.select_moves,
    next_mem_fn: Callable[[chess.Board, kf.MoveCandidate], kf.MethodMemory] = kf.next_memory_after_black,
    exhaustive_domain: bool = False,
    progress_every: int = 5000,
    log_fn: Callable[[str], None] = print,
) -> VerificationReport:
    """Build and exactly verify the complete bipartite state graph for `starts`.

    Note on Black-node caching: Black-to-move nodes are keyed by
    `(chess.BLACK, board_key, candidate.successor_memory)`, assuming `next_mem_fn`
    depends only on `board_after_black` and `candidate.successor_memory` (true
    for `knight_follow.next_memory_after_black`).
    """
    t0 = time.monotonic()

    node_id_map: dict[tuple[bool, Any, kf.MethodMemory], int] = {}
    node_turn: list[bool] = []
    node_bkey: list[Any] = []
    node_mem: list[kf.MethodMemory] = []
    node_rule: list[Optional[str]] = []
    node_out: list[list[Edge]] = []
    node_local_failures: list[set[str]] = []
    node_local_audits: list[set[str]] = []
    node_local_issues: list[tuple[kf.Diagnostic, ...]] = []
    # Representative MoveCandidate stored for Black nodes so next_mem_fn can be called.
    black_rep_cand: dict[int, kf.MoveCandidate] = {}

    bfs_queue: deque[int] = deque()

    def get_or_add_node(
        turn: bool,
        bkey: Any,
        mem: kf.MethodMemory,
        rep_cand: Optional[kf.MoveCandidate] = None,
    ) -> int:
        k = (turn, bkey, mem)
        nid = node_id_map.get(k)
        if nid is None:
            nid = len(node_turn)
            node_id_map[k] = nid
            node_turn.append(turn)
            node_bkey.append(bkey)
            node_mem.append(mem)
            node_rule.append(None)
            node_out.append([])
            node_local_failures.append(set())
            node_local_audits.append(set())
            node_local_issues.append(())
            if turn == chess.BLACK and rep_cand is not None:
                black_rep_cand[nid] = rep_cand
            bfs_queue.append(nid)
        return nid

    start_entries: list[tuple[int, str, int, int]] = []  # (idx, fen, halfmove, root_nid)
    for idx, (board, mem) in enumerate(starts):
        if board.turn != chess.WHITE:
            raise ValueError(f"Start {idx} is not White to move: {board.fen()}")
        bkey = board_key_from_board(board)
        root_nid = get_or_add_node(chess.WHITE, bkey, mem)
        start_entries.append((idx, board.fen(), board.halfmove_clock, root_nid))

    # 1. Expand full reachable bipartite graph G = (V_W U V_B, E).
    expanded_white = 0
    expanded_black = 0
    while bfs_queue:
        nid = bfs_queue.popleft()
        turn = node_turn[nid]
        bkey = node_bkey[nid]
        mem = node_mem[nid]
        board = _reconstruct_board_from_key(bkey, turn)

        if turn == chess.WHITE:
            expanded_white += 1
            res = selector_fn(board, mem)
            node_rule[nid] = res.selecting_rule
            node_local_issues[nid] = res.issues

            for iss in res.issues:
                if iss.code == "INSTRUCTION_GAP":
                    node_local_failures[nid].add("instruction_gap")
                    node_local_audits[nid].add("instruction_gap_audit")
                elif iss.code == "DEEP_RED_TERMINAL_MISMATCH":
                    node_local_audits[nid].add("deep_red_terminal_mismatch")
                elif iss.code == "DEEP_RED_NON_MATE_ON_4_2":
                    node_local_audits[nid].add("deep_red_non_mate_on_4_2")
                    node_local_failures[nid].add("non_mate_on_4_2")
                elif iss.code == "DEEP_RED_EXIT_STATE_MISMATCH":
                    node_local_audits[nid].add("deep_red_exit_state_mismatch")
                elif iss.code == "UNIQUENESS_CLAIM_VIOLATION":
                    node_local_audits[nid].add("uniqueness_claim_violation")
                elif iss.code == "NOTE_CLAIM_VIOLATION":
                    node_local_audits[nid].add("note_claim_violation")
                elif iss.code == "INVARIANT_ANOMALY":
                    node_local_audits[nid].add("invariant_anomaly")

            if res.status == "instruction_gap" or not res.candidates:
                node_local_failures[nid].add("instruction_gap")
                node_local_audits[nid].add("instruction_gap_audit")
                continue

            for cand in res.candidates:
                b_after = board.copy(stack=False)
                b_after.push(cand.move)
                if b_after.is_checkmate():
                    # Chess outcome is checkmate even if a DEEP_RED audit flag fired.
                    node_out[nid].append(
                        Edge(cand.uci, cand.san, -1, terminal_kind="mate", rule=cand.rule)
                    )
                    continue
                if b_after.is_stalemate():
                    node_local_failures[nid].add("stalemate")
                    node_out[nid].append(
                        Edge(cand.uci, cand.san, -1, terminal_kind="stalemate", rule=cand.rule)
                    )
                    continue
                if cand.successor_memory.kind == "error_terminal":
                    if cand.rule == "4.2":
                        node_local_failures[nid].add("non_mate_on_4_2")
                        tkind = "non_mate_4_2"
                    else:
                        node_local_failures[nid].add("error_terminal_other")
                        tkind = "error_terminal"
                    node_out[nid].append(
                        Edge(cand.uci, cand.san, -1, terminal_kind=tkind, rule=cand.rule)
                    )
                    continue
                if cand.successor_memory.kind == "finished":
                    # Non-mate move claiming finished!
                    node_local_failures[nid].add("error_terminal_other")
                    node_out[nid].append(
                        Edge(cand.uci, cand.san, -1, terminal_kind="error_terminal", rule=cand.rule)
                    )
                    continue

                bkey_after = board_key_from_board(b_after)
                bnid = get_or_add_node(chess.BLACK, bkey_after, cand.successor_memory, rep_cand=cand)
                node_out[nid].append(Edge(cand.uci, cand.san, bnid, terminal_kind=None, rule=cand.rule))

            if progress_every > 0 and expanded_white % progress_every == 0:
                elapsed = time.monotonic() - t0
                log_fn(
                    f"[progress] expanded W={expanded_white} B={expanded_black} "
                    f"queue={len(bfs_queue)} total_nodes={len(node_turn)} elapsed={elapsed:.1f}s"
                )
        else:
            expanded_black += 1
            rep_cand = black_rep_cand[nid]
            bmoves = sorted(board.legal_moves, key=lambda m: m.uci())
            if not bmoves:
                # Should not occur because terminal White moves are handled above.
                node_local_failures[nid].add("error_terminal_other")
                continue
            for bm in bmoves:
                bsan = board.san(bm)
                b_after = board.copy(stack=False)
                b_after.push(bm)
                # Detect queen capture / insufficient material.
                if len(b_after.pieces(chess.QUEEN, chess.WHITE)) < 1 and len(
                    board.pieces(chess.QUEEN, chess.WHITE)
                ) >= 1:
                    node_local_failures[nid].add("queen_loss")
                    node_out[nid].append(
                        Edge(bm.uci(), bsan, -1, terminal_kind="queen_loss", rule=None)
                    )
                    continue
                next_mem = next_mem_fn(b_after, rep_cand)
                if next_mem.kind in ("error_terminal", "finished"):
                    node_local_failures[nid].add("error_terminal_other")
                    node_out[nid].append(
                        Edge(bm.uci(), bsan, -1, terminal_kind="error_terminal", rule=None)
                    )
                    continue
                wkey_after = board_key_from_board(b_after)
                wnid = get_or_add_node(chess.WHITE, wkey_after, next_mem)
                node_out[nid].append(Edge(bm.uci(), bsan, wnid, terminal_kind=None, rule=None))

    n_nodes = len(node_turn)
    n_edges = sum(len(es) for es in node_out)
    log_fn(
        f"[graph] built V={n_nodes} (W={expanded_white}, B={expanded_black}) "
        f"E={n_edges} in {time.monotonic() - t0:.2f}s"
    )

    # Reverse adjacency for backward propagation.
    rev_adj: list[list[tuple[int, Edge]]] = [[] for _ in range(n_nodes)]
    for u, edges in enumerate(node_out):
        for e in edges:
            if e.dst_nid >= 0:
                rev_adj[e.dst_nid].append((u, e))

    # 2. Iterative Tarjan SCC + cycle propagation.
    sccs = _tarjan_scc_iterative(node_out)
    directly_cyclic: set[int] = set()
    for comp in sccs:
        if len(comp) > 1:
            directly_cyclic.update(comp)
        else:
            u = comp[0]
            if any(e.dst_nid == u for e in node_out[u]):
                directly_cyclic.add(u)

    can_reach_cycle, cycle_step = _reverse_bfs_propagate(directly_cyclic, rev_adj)
    in_dag = [nid not in can_reach_cycle for nid in range(n_nodes)]
    log_fn(
        f"[scc] sccs={len(sccs)} directly_cyclic={len(directly_cyclic)} "
        f"can_reach_cycle={len(can_reach_cycle)}"
    )

    # 3. Propagate all local failures and audit flags backward over FULL graph G.
    failure_names = (
        "instruction_gap",
        "stalemate",
        "queen_loss",
        "non_mate_on_4_2",
        "error_terminal_other",
    )
    audit_names = (
        "deep_red_terminal_mismatch",
        "deep_red_non_mate_on_4_2",
        "deep_red_exit_state_mismatch",
        "uniqueness_claim_violation",
        "note_claim_violation",
        "instruction_gap_audit",
        "invariant_anomaly",
    )

    reaches_failure: dict[str, set[int]] = {}
    failure_step: dict[str, dict[int, Optional[Edge]]] = {}
    for fname in failure_names:
        seeds = [u for u in range(n_nodes) if fname in node_local_failures[u]]
        reaches_failure[fname], failure_step[fname] = _reverse_bfs_propagate(seeds, rev_adj)

    reaches_audit: dict[str, set[int]] = {}
    audit_step: dict[str, dict[int, Optional[Edge]]] = {}
    for aname in audit_names:
        seeds = [u for u in range(n_nodes) if aname in node_local_audits[u]]
        reaches_audit[aname], audit_step[aname] = _reverse_bfs_propagate(seeds, rev_adj)

    # 4. Topological sort and exact bottom-up DP on G_dag.
    indeg = [0] * n_nodes
    for u in range(n_nodes):
        if not in_dag[u]:
            continue
        for e in node_out[u]:
            if e.dst_nid >= 0 and in_dag[e.dst_nid]:
                indeg[e.dst_nid] += 1

    topo_order: list[int] = []
    q_topo: deque[int] = deque(u for u in range(n_nodes) if in_dag[u] and indeg[u] == 0)
    while q_topo:
        u = q_topo.popleft()
        topo_order.append(u)
        for e in node_out[u]:
            v = e.dst_nid
            if v >= 0 and in_dag[v]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q_topo.append(v)

    assert len(topo_order) == sum(1 for x in in_dag if x), "Cycle remained inside G_dag!"
    topo_idx = [-1] * n_nodes
    for i, u in enumerate(topo_order):
        topo_idx[u] = i

    max_plies_to_end = [0] * n_nodes
    longest_nonterm_edge: list[Optional[Edge]] = [None] * n_nodes
    max_white_moves: list[Optional[int]] = [None] * n_nodes
    longest_mate_edge: list[Optional[Edge]] = [None] * n_nodes

    for u in reversed(topo_order):
        # Longest path in plies within G_dag (equals max non-terminal plies from u).
        best_p = 0
        best_pe: Optional[Edge] = None
        for e in node_out[u]:
            v = e.dst_nid
            if v >= 0 and in_dag[v]:
                cand_p = 1 + max_plies_to_end[v]
                if cand_p > best_p:
                    best_p = cand_p
                    best_pe = e
        max_plies_to_end[u] = best_p
        longest_nonterm_edge[u] = best_pe

        # Exact longest mating line in White moves (only if ALL branches mate without local fail).
        if node_local_failures[u] or not node_out[u]:
            max_white_moves[u] = None
            continue
        if node_turn[u] == chess.WHITE:
            ok = True
            best_w = -1
            best_we: Optional[Edge] = None
            for e in node_out[u]:
                if e.terminal_kind == "mate":
                    wlen = 1
                elif e.dst_nid >= 0 and in_dag[e.dst_nid] and max_white_moves[e.dst_nid] is not None:
                    wlen = 1 + max_white_moves[e.dst_nid]  # type: ignore[operator]
                else:
                    ok = False
                    break
                if wlen > best_w:
                    best_w = wlen
                    best_we = e
            if ok:
                max_white_moves[u] = best_w
                longest_mate_edge[u] = best_we
        else:
            ok = True
            best_w = -1
            best_we = None
            for e in node_out[u]:
                if e.dst_nid >= 0 and in_dag[e.dst_nid] and max_white_moves[e.dst_nid] is not None:
                    wlen = max_white_moves[e.dst_nid]  # type: ignore[assignment]
                else:
                    ok = False
                    break
                if wlen > best_w:
                    best_w = wlen
                    best_we = e
            if ok:
                max_white_moves[u] = best_w
                longest_mate_edge[u] = best_we

    # 5. Exact acyclic threefold board-history repetition detector on G_dag (BOTH turns!).
    bkey_groups: dict[tuple[bool, Any], list[int]] = defaultdict(list)
    for u in topo_order:
        bkey_groups[(node_turn[u], node_bkey[u])].append(u)

    groups_ge3 = 0
    groups_checked_dfs = 0
    # Maps triggering node v1 -> (turn, bkey, v1, v2, v3, path_12, path_23)
    acyclic_threefold_triggers: dict[int, tuple[bool, Any, int, int, int, list[tuple[int, Edge]], list[tuple[int, Edge]]]] = {}

    for (turn_g, bkey_g), members in bkey_groups.items():
        if len(members) < 3:
            continue
        groups_ge3 += 1
        # `members` is already in topological order because we iterated `topo_order`.
        # Instant O(k) depth-chain filter: need i < j < l with depth[i] >= depth[j]+2 >= depth[l]+4.
        k = len(members)
        has_depth_chain = False
        for i in range(k - 2):
            di = max_plies_to_end[members[i]]
            for j in range(i + 1, k - 1):
                dj = max_plies_to_end[members[j]]
                if di < dj + 2:
                    continue
                for l in range(j + 1, k):
                    if dj >= max_plies_to_end[members[l]] + 2:
                        has_depth_chain = True
                        break
                if has_depth_chain:
                    break
            if has_depth_chain:
                break
        if not has_depth_chain:
            continue

        groups_checked_dfs += 1
        # Compute exact reachability between pairs in `members`.
        pair_paths: dict[tuple[int, int], list[tuple[int, Edge]]] = {}
        for i in range(k - 1):
            vi = members[i]
            for j in range(i + 1, k):
                vj = members[j]
                p = _pruned_dag_path(vi, vj, node_out, in_dag, topo_idx, max_plies_to_end)
                if p is not None:
                    pair_paths[(i, j)] = p

        # Find every i having j, l (i < j < l) with i ->+ j ->+ l.
        for i in range(k - 2):
            found_for_i = False
            for j in range(i + 1, k - 1):
                if (i, j) not in pair_paths:
                    continue
                for l in range(j + 1, k):
                    if (j, l) in pair_paths:
                        vi, vj, vl = members[i], members[j], members[l]
                        acyclic_threefold_triggers[vi] = (
                            turn_g,
                            bkey_g,
                            vi,
                            vj,
                            vl,
                            pair_paths[(i, j)],
                            pair_paths[(j, l)],
                        )
                        found_for_i = True
                        break
                if found_for_i:
                    break

    reaches_acyclic_3fold, acyclic_3fold_step = _reverse_bfs_propagate(
        acyclic_threefold_triggers.keys(), rev_adj
    )
    log_fn(
        f"[repetition] dag_board_groups_ge3={groups_ge3} dfs_checked={groups_checked_dfs} "
        f"acyclic_3fold_triggers={len(acyclic_threefold_triggers)} "
        f"reaches_acyclic_3fold={len(reaches_acyclic_3fold)}"
    )

    return _assemble_report(
        starts_entries=start_entries,
        exhaustive_domain=exhaustive_domain,
        node_turn=node_turn,
        node_bkey=node_bkey,
        node_mem=node_mem,
        node_rule=node_rule,
        node_out=node_out,
        node_local_audits=node_local_audits,
        node_local_issues=node_local_issues,
        directly_cyclic=directly_cyclic,
        can_reach_cycle=can_reach_cycle,
        cycle_step=cycle_step,
        reaches_failure=reaches_failure,
        failure_step=failure_step,
        reaches_audit=reaches_audit,
        audit_step=audit_step,
        in_dag=in_dag,
        max_plies_to_end=max_plies_to_end,
        longest_nonterm_edge=longest_nonterm_edge,
        max_white_moves=max_white_moves,
        longest_mate_edge=longest_mate_edge,
        acyclic_threefold_triggers=acyclic_threefold_triggers,
        reaches_acyclic_3fold=reaches_acyclic_3fold,
        acyclic_3fold_step=acyclic_3fold_step,
        graph_stats={
            "nodes_total": n_nodes,
            "nodes_white": expanded_white,
            "nodes_black": expanded_black,
            "edges_total": n_edges,
            "sccs_total": len(sccs),
            "directly_cyclic_nodes": len(directly_cyclic),
            "can_reach_cycle_nodes": len(can_reach_cycle),
            "dag_board_groups_ge3": groups_ge3,
            "dag_board_groups_dfs_checked": groups_checked_dfs,
            "acyclic_3fold_trigger_nodes": len(acyclic_threefold_triggers),
        },
    )


def _trace_step_map(
    start_nid: int,
    step_map: dict[int, Optional[Edge]],
) -> tuple[list[tuple[int, Edge]], int]:
    """Follow reverse-BFS next edges from `start_nid` to a seed node."""
    path: list[tuple[int, Edge]] = []
    cur = start_nid
    seen: set[int] = {cur}
    while True:
        e = step_map.get(cur)
        if e is None:
            return path, cur
        path.append((cur, e))
        cur = e.dst_nid
        assert cur >= 0 and cur not in seen, "Cycle detected in shortest witness path!"
        seen.add(cur)


def _find_cycle_from(
    cyc_nid: int,
    node_out: list[list[Edge]],
    directly_cyclic: set[int],
) -> list[tuple[int, Edge]]:
    """Find a concrete shortest directed cycle starting and ending at `cyc_nid`."""
    q: deque[int] = deque()
    parent: dict[int, tuple[int, Edge]] = {}
    for e in node_out[cyc_nid]:
        v = e.dst_nid
        if v == cyc_nid:
            return [(cyc_nid, e)]
        if v >= 0 and v in directly_cyclic and v not in parent:
            parent[v] = (cyc_nid, e)
            q.append(v)
    while q:
        u = q.popleft()
        for e in node_out[u]:
            v = e.dst_nid
            if v == cyc_nid:
                path: list[tuple[int, Edge]] = [(u, e)]
                cur = u
                while cur != cyc_nid:
                    pu, pe = parent[cur]
                    path.append((pu, pe))
                    cur = pu
                path.reverse()
                return path
            if v >= 0 and v in directly_cyclic and v not in parent:
                parent[v] = (u, e)
                q.append(v)
    raise AssertionError(f"Node {cyc_nid} marked directly_cyclic had no cycle!")


def _replay_line_to_witness(
    start_fen: str,
    start_mem: kf.MethodMemory,
    steps: list[tuple[int, Edge]],
    node_mem: list[kf.MethodMemory],
    node_rule: list[Optional[str]],
    terminal_nid: Optional[int] = None,
) -> dict[str, Any]:
    """Replay a move list on `chess.Board` to validate legality & build a PGN/step witness."""
    board = chess.Board(start_fen)
    pgn_tokens: list[str] = []
    trace_steps: list[dict[str, Any]] = []

    for nid, e in steps:
        move = chess.Move.from_uci(e.move_uci)
        assert move in board.legal_moves, f"Illegal witness move {e.move_uci} at {board.fen()}"
        san = board.san(move)
        turn_str = "W" if board.turn == chess.WHITE else "B"
        if board.turn == chess.WHITE:
            rule_tag = e.rule or node_rule[nid] or "?"
            pgn_tokens.append(f"{board.fullmove_number}. {san} {{{rule_tag}}}")
        else:
            pgn_tokens.append(san)
        trace_steps.append(
            {
                "fen_before": board.fen(),
                "turn": turn_str,
                "memory": node_mem[nid].label(),
                "rule": e.rule or node_rule[nid],
                "move_san": san,
                "move_uci": e.move_uci,
                "terminal_kind": e.terminal_kind,
            }
        )
        board.push(move)

    end_info: dict[str, Any] = {
        "start_fen": start_fen,
        "start_memory": start_mem.label(),
        "end_fen": board.fen(),
        "end_halfmove_clock": board.halfmove_clock,
        "end_is_checkmate": board.is_checkmate(),
        "end_is_stalemate": board.is_stalemate(),
        "end_is_repetition_2": board.is_repetition(2),
        "end_is_repetition_3": board.is_repetition(3),
        "end_can_claim_threefold": board.can_claim_threefold_repetition(),
        "end_can_claim_fifty_moves": board.can_claim_fifty_moves(),
        "plies": len(steps),
        "pgn_with_rules": " ".join(pgn_tokens),
        "steps": trace_steps,
    }
    if terminal_nid is not None and terminal_nid >= 0:
        end_info["target_memory"] = node_mem[terminal_nid].label()
        end_info["target_rule"] = node_rule[terminal_nid]
        if node_rule[terminal_nid] in RULE_QUOTATIONS:
            end_info["rule_quotation"] = RULE_QUOTATIONS[node_rule[terminal_nid]]  # type: ignore[index]
    return end_info


def _assemble_report(
    starts_entries: list[tuple[int, str, int, int]],
    exhaustive_domain: bool,
    node_turn: list[bool],
    node_bkey: list[Any],
    node_mem: list[kf.MethodMemory],
    node_rule: list[Optional[str]],
    node_out: list[list[Edge]],
    node_local_audits: list[set[str]],
    node_local_issues: list[tuple[kf.Diagnostic, ...]],
    directly_cyclic: set[int],
    can_reach_cycle: set[int],
    cycle_step: dict[int, Optional[Edge]],
    reaches_failure: dict[str, set[int]],
    failure_step: dict[str, dict[int, Optional[Edge]]],
    reaches_audit: dict[str, set[int]],
    audit_step: dict[str, dict[int, Optional[Edge]]],
    in_dag: list[bool],
    max_plies_to_end: list[int],
    longest_nonterm_edge: list[Optional[Edge]],
    max_white_moves: list[Optional[int]],
    longest_mate_edge: list[Optional[Edge]],
    acyclic_threefold_triggers: dict[int, tuple[bool, Any, int, int, int, list[tuple[int, Edge]], list[tuple[int, Edge]]]],
    reaches_acyclic_3fold: set[int],
    acyclic_3fold_step: dict[int, Optional[Edge]],
    graph_stats: dict[str, int],
) -> VerificationReport:
    n_nodes = len(node_turn)
    per_start: list[StartOutcome] = []

    failure_start_counts: dict[str, int] = {
        "instruction_gap": 0,
        "stalemate": 0,
        "queen_loss": 0,
        "non_mate_on_4_2": 0,
        "error_terminal_other": 0,
        "cycle_non_terminating": 0,
        "threefold_repetition": 0,
        "fifty_move_draw": 0,
    }
    audit_start_counts: dict[str, int] = {
        "deep_red_terminal_mismatch": 0,
        "deep_red_non_mate_on_4_2": 0,
        "deep_red_exit_state_mismatch": 0,
        "uniqueness_claim_violation": 0,
        "note_claim_violation": 0,
        "instruction_gap_audit": 0,
        "invariant_anomaly": 0,
    }

    # Count distinct reached positions with each audit type & breakdown by rule.
    audit_position_counts: dict[str, int] = {k: 0 for k in audit_start_counts}
    uniqueness_by_rule: dict[str, int] = defaultdict(int)
    gaps_by_rule: dict[str, int] = defaultdict(int)
    deep_red_by_rule: dict[str, int] = defaultdict(int)
    for u in range(n_nodes):
        for a in node_local_audits[u]:
            audit_position_counts[a] += 1
        seen_dr_rules: set[str] = set()
        seen_uq_rules: set[str] = set()
        seen_gap_rules: set[str] = set()
        for iss in node_local_issues[u]:
            r = iss.rule or "none"
            if iss.code == "UNIQUENESS_CLAIM_VIOLATION":
                seen_uq_rules.add(r)
            elif iss.code == "INSTRUCTION_GAP":
                seen_gap_rules.add(r)
            elif iss.code in (
                "DEEP_RED_TERMINAL_MISMATCH",
                "DEEP_RED_NON_MATE_ON_4_2",
                "DEEP_RED_EXIT_STATE_MISMATCH",
            ):
                seen_dr_rules.add(r)
        for r in seen_uq_rules:
            uniqueness_by_rule[r] += 1
        for r in seen_gap_rules:
            gaps_by_rule[r] += 1
        for r in seen_dr_rules:
            deep_red_by_rule[r] += 1

    succeeds_count = 0
    success_sum_L = 0
    success_max_L: Optional[int] = None
    longest_success_entry: Optional[tuple[int, str, int, int]] = None

    first_failure_entry: dict[str, tuple[int, str, int, int]] = {}
    first_audit_entry: dict[str, tuple[int, str, int, int]] = {}

    for entry in starts_entries:
        s_idx, s_fen, init_hm, root_nid = entry
        fails: list[str] = []
        if root_nid in can_reach_cycle:
            fails.append("cycle_non_terminating")
            fails.append("threefold_repetition")
            fails.append("fifty_move_draw")
            max_nt_hm: Optional[int] = None
        else:
            if root_nid in reaches_acyclic_3fold:
                fails.append("threefold_repetition")
            max_nt_hm = init_hm + max_plies_to_end[root_nid]
            if max_nt_hm >= 100:
                fails.append("fifty_move_draw")

        for fname in ("instruction_gap", "stalemate", "queen_loss", "non_mate_on_4_2", "error_terminal_other"):
            if root_nid in reaches_failure[fname]:
                fails.append(fname)

        auds: list[str] = []
        for aname in audit_start_counts:
            if root_nid in reaches_audit[aname]:
                auds.append(aname)

        # Deduplicate while preserving order.
        fails_t = tuple(dict.fromkeys(fails))
        auds_t = tuple(dict.fromkeys(auds))

        for f in fails_t:
            failure_start_counts[f] += 1
            if f not in first_failure_entry:
                first_failure_entry[f] = entry
        for a in auds_t:
            audit_start_counts[a] += 1
            if a not in first_audit_entry:
                first_audit_entry[a] = entry

        if not fails_t:
            L_val = max_white_moves[root_nid]
            assert L_val is not None, f"Start {s_fen} had no failure flags yet max_white_moves is None!"
            succeeds_count += 1
            success_sum_L += L_val
            if success_max_L is None or L_val > success_max_L:
                success_max_L = L_val
                longest_success_entry = entry
            ok = True
        else:
            L_val = None
            ok = False

        per_start.append(
            StartOutcome(
                start_index=s_idx,
                fen=s_fen,
                initial_halfmove=init_hm,
                root_nid=root_nid,
                succeeds_every_line=ok,
                longest_mating_white_moves=L_val,
                max_nonterminal_halfmove=max_nt_hm,
                failures=fails_t,
                audits=auds_t,
            )
        )

    starts_examined = len(starts_entries)
    all_ok_and_complete = exhaustive_domain and (succeeds_count == starts_examined) and starts_examined > 0

    all_max_L = success_max_L if all_ok_and_complete else None
    all_sum_L = success_sum_L if all_ok_and_complete else None
    all_mean_L = (success_sum_L / starts_examined) if all_ok_and_complete else None

    cohort_max_L = success_max_L if succeeds_count > 0 else None
    cohort_sum_L = success_sum_L if succeeds_count > 0 else None
    cohort_mean_L = (success_sum_L / succeeds_count) if succeeds_count > 0 else None

    # Build concrete replayable witnesses.
    witnesses: dict[str, Any] = {}

    if longest_success_entry is not None:
        _, s_fen, _, root_nid = longest_success_entry
        steps: list[tuple[int, Edge]] = []
        cur = root_nid
        while cur >= 0:
            e = longest_mate_edge[cur]
            assert e is not None
            steps.append((cur, e))
            cur = e.dst_nid
        w = _replay_line_to_witness(s_fen, node_mem[root_nid], steps, node_mem, node_rule)
        assert w["end_is_checkmate"], "Longest mating line witness did not end in checkmate!"
        w["L_white_moves"] = success_max_L
        witnesses["longest_mating_line"] = w

    # Witness for cycle / non-terminating loop.
    if "cycle_non_terminating" in first_failure_entry:
        _, s_fen, _, root_nid = first_failure_entry["cycle_non_terminating"]
        prefix, cyc_nid = _trace_step_map(root_nid, cycle_step)
        cyc = _find_cycle_from(cyc_nid, node_out, directly_cyclic)
        # Repeat cycle twice so the repeated (board, mem) occurs 3 times (start + 2 loops).
        full_steps = prefix + cyc + cyc
        w = _replay_line_to_witness(s_fen, node_mem[root_nid], full_steps, node_mem, node_rule, cyc_nid)
        w["repeated_board_fen"] = _reconstruct_board_from_key(node_bkey[cyc_nid], node_turn[cyc_nid]).fen()
        w["repeated_memory"] = node_mem[cyc_nid].label()
        w["cycle_length_plies"] = len(cyc)
        witnesses["failure_cycle_non_terminating"] = w

    # Witness for acyclic threefold repetition (distinct memories).
    if "threefold_repetition" in first_failure_entry:
        # Prefer an acyclic threefold witness if one exists among starts; else reference cycle.
        acyc_entry = next(
            (e for e in starts_entries if e[3] in reaches_acyclic_3fold), None
        )
        if acyc_entry is not None:
            _, s_fen, _, root_nid = acyc_entry
            prefix, trig_nid = _trace_step_map(root_nid, acyclic_3fold_step)
            turn_g, bkey_g, v1, v2, v3, p12, p23 = acyclic_threefold_triggers[trig_nid]
            full_steps = prefix + p12 + p23
            w = _replay_line_to_witness(s_fen, node_mem[root_nid], full_steps, node_mem, node_rule, v3)
            w["repetition_type"] = "acyclic_across_distinct_memories"
            w["repeated_turn"] = "White" if turn_g == chess.WHITE else "Black"
            w["repeated_board_fen"] = _reconstruct_board_from_key(bkey_g, turn_g).fen()
            w["distinct_memories"] = [node_mem[v1].label(), node_mem[v2].label(), node_mem[v3].label()]
            assert w["end_is_repetition_3"], "Acyclic threefold witness failed is_repetition(3)!"
            witnesses["failure_threefold_repetition"] = w
        elif "failure_cycle_non_terminating" in witnesses:
            witnesses["failure_threefold_repetition"] = {
                "repetition_type": "via_cycle",
                "see": "failure_cycle_non_terminating",
            }

    # Witness for 50-move draw on a non-cyclic start.
    noncyc_50 = next(
        (e for e in starts_entries if (e[3] not in can_reach_cycle) and (e[2] + max_plies_to_end[e[3]] >= 100)),
        None,
    )
    if noncyc_50 is not None:
        _, s_fen, init_hm, root_nid = noncyc_50
        steps = []
        cur = root_nid
        hm = init_hm
        while hm < 100:
            e = longest_nonterm_edge[cur]
            assert e is not None and e.dst_nid >= 0
            steps.append((cur, e))
            cur = e.dst_nid
            hm += 1
        w = _replay_line_to_witness(s_fen, node_mem[root_nid], steps, node_mem, node_rule, cur)
        assert w["end_halfmove_clock"] >= 100 and w["end_can_claim_fifty_moves"]
        witnesses["failure_fifty_move_draw"] = w

    # Local failure witnesses.
    for fname in ("instruction_gap", "stalemate", "queen_loss", "non_mate_on_4_2", "error_terminal_other"):
        if fname in first_failure_entry:
            _, s_fen, _, root_nid = first_failure_entry[fname]
            prefix, target_nid = _trace_step_map(root_nid, failure_step[fname])
            extra: list[tuple[int, Edge]] = []
            if fname in ("stalemate", "queen_loss", "non_mate_on_4_2", "error_terminal_other"):
                tk_map = {
                    "stalemate": "stalemate",
                    "queen_loss": "queen_loss",
                    "non_mate_on_4_2": "non_mate_4_2",
                    "error_terminal_other": "error_terminal",
                }
                for e in node_out[target_nid]:
                    if e.terminal_kind == tk_map[fname]:
                        extra.append((target_nid, e))
                        break
            w = _replay_line_to_witness(
                s_fen, node_mem[root_nid], prefix + extra, node_mem, node_rule, target_nid
            )
            w["diagnostics"] = [
                {"code": d.code, "rule": d.rule, "move_uci": d.move_uci, "reply_uci": d.black_reply_uci, "message": d.message}
                for d in node_local_issues[target_nid]
            ]
            witnesses[f"failure_{fname}"] = w

    # Audit witnesses (DEEP RED, uniqueness, instruction gaps, etc.).
    for aname in audit_start_counts:
        if aname in first_audit_entry:
            _, s_fen, _, root_nid = first_audit_entry[aname]
            prefix, target_nid = _trace_step_map(root_nid, audit_step[aname])
            extra = []
            # If the audit diagnostic cites a specific move_uci (e.g. DEEP RED terminal move), include it!
            code_map = {
                "deep_red_terminal_mismatch": "DEEP_RED_TERMINAL_MISMATCH",
                "deep_red_non_mate_on_4_2": "DEEP_RED_NON_MATE_ON_4_2",
                "deep_red_exit_state_mismatch": "DEEP_RED_EXIT_STATE_MISMATCH",
                "uniqueness_claim_violation": "UNIQUENESS_CLAIM_VIOLATION",
                "note_claim_violation": "NOTE_CLAIM_VIOLATION",
                "instruction_gap_audit": "INSTRUCTION_GAP",
                "invariant_anomaly": "INVARIANT_ANOMALY",
            }
            matching_diags = [d for d in node_local_issues[target_nid] if d.code == code_map[aname]]
            if matching_diags and matching_diags[0].move_uci:
                muci = matching_diags[0].move_uci
                for e in node_out[target_nid]:
                    if e.move_uci == muci:
                        extra.append((target_nid, e))
                        if matching_diags[0].black_reply_uci and e.dst_nid >= 0:
                            bruci = matching_diags[0].black_reply_uci
                            for be in node_out[e.dst_nid]:
                                if be.move_uci == bruci:
                                    extra.append((e.dst_nid, be))
                                    break
                        break
            w = _replay_line_to_witness(
                s_fen, node_mem[root_nid], prefix + extra, node_mem, node_rule, target_nid
            )
            w["flagged_node_fen"] = _reconstruct_board_from_key(node_bkey[target_nid], node_turn[target_nid]).fen()
            w["flagged_node_memory"] = node_mem[target_nid].label()
            w["flagged_rule"] = node_rule[target_nid]
            w["diagnostics"] = [
                {"code": d.code, "rule": d.rule, "move_uci": d.move_uci, "reply_uci": d.black_reply_uci, "message": d.message}
                for d in matching_diags
            ]
            witnesses[f"audit_{aname}"] = w

    return VerificationReport(
        exhaustive_domain=exhaustive_domain,
        starts_examined=starts_examined,
        starts_succeeding=succeeds_count,
        all_start_max_L=all_max_L,
        all_start_sum_L=all_sum_L,
        all_start_mean_L=all_mean_L,
        success_cohort_max_L=cohort_max_L,
        success_cohort_sum_L=cohort_sum_L,
        success_cohort_mean_L=cohort_mean_L,
        failure_start_counts=failure_start_counts,
        audit_start_counts=audit_start_counts,
        audit_position_counts=audit_position_counts,
        uniqueness_violations_by_rule=dict(sorted(uniqueness_by_rule.items())),
        instruction_gaps_by_rule=dict(sorted(gaps_by_rule.items())),
        deep_red_by_rule=dict(sorted(deep_red_by_rule.items())),
        graph_stats=graph_stats,
        witnesses=witnesses,
        per_start=per_start,
    )


def write_per_start_csv(path: str | Path, per_start: list[StartOutcome]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            ["start_index", "fen", "initial_halfmove", "succeeds_every_line", "L_white_moves", "max_nonterminal_halfmove", "failures", "audits"]
        )
        for s in per_start:
            writer.writerow(
                [
                    s.start_index,
                    s.fen,
                    s.initial_halfmove,
                    int(s.succeeds_every_line),
                    "" if s.longest_mating_white_moves is None else s.longest_mating_white_moves,
                    "" if s.max_nonterminal_halfmove is None else s.max_nonterminal_halfmove,
                    ";".join(s.failures),
                    ";".join(s.audits),
                ]
            )


def report_to_json_dict(
    report: VerificationReport,
    command: str,
    started_utc: str,
    finished_utc: str,
    hashes: dict[str, str],
    domain_derivation: dict[str, int],
) -> dict[str, Any]:
    return {
        "command": command,
        "started_utc": started_utc,
        "finished_utc": finished_utc,
        "sha256_hashes": hashes,
        "domain_derivation": domain_derivation,
        "exhaustive_domain": report.exhaustive_domain,
        "starts_examined": report.starts_examined,
        "starts_succeeding": report.starts_succeeding,
        "all_start_max_L": report.all_start_max_L,
        "all_start_sum_L": report.all_start_sum_L,
        "all_start_mean_L": report.all_start_mean_L,
        "all_start_mean_L_exact": (
            f"{report.all_start_sum_L}/{report.starts_examined}"
            if report.all_start_sum_L is not None
            else None
        ),
        "success_cohort_max_L": report.success_cohort_max_L,
        "success_cohort_sum_L": report.success_cohort_sum_L,
        "success_cohort_mean_L": report.success_cohort_mean_L,
        "success_cohort_mean_L_exact": (
            f"{report.success_cohort_sum_L}/{report.starts_succeeding}"
            if report.success_cohort_sum_L is not None and report.starts_succeeding > 0
            else None
        ),
        "failure_start_counts": report.failure_start_counts,
        "audit_start_counts": report.audit_start_counts,
        "audit_position_counts": report.audit_position_counts,
        "uniqueness_violations_by_rule": report.uniqueness_violations_by_rule,
        "instruction_gaps_by_rule": report.instruction_gaps_by_rule,
        "deep_red_by_rule": report.deep_red_by_rule,
        "graph_stats": report.graph_stats,
        "witnesses": report.witnesses,
    }


def format_report_markdown(summary: dict[str, Any]) -> str:
    rep_all_max = "undefined" if summary["all_start_max_L"] is None else str(summary["all_start_max_L"])
    if summary["all_start_mean_L"] is None:
        rep_all_mean = "undefined"
    else:
        rep_all_mean = f"{summary['all_start_mean_L']:.6f} (exact: `{summary['all_start_mean_L_exact']}`)"

    fcounts = {k: v for k, v in summary["failure_start_counts"].items() if v > 0}
    fail_str = "None (0)" if not fcounts else ", ".join(f"{k}: {v}" for k, v in fcounts.items())

    dr_counts = {
        k: summary["audit_start_counts"][k]
        for k in ("deep_red_terminal_mismatch", "deep_red_non_mate_on_4_2", "deep_red_exit_state_mismatch")
        if summary["audit_start_counts"][k] > 0
    }
    dr_str = "None (0)" if not dr_counts else ", ".join(f"{k}: {v}" for k, v in dr_counts.items())

    uq_starts = summary["audit_start_counts"]["uniqueness_claim_violation"]
    uq_pos = summary["audit_position_counts"]["uniqueness_claim_violation"]
    uq_str = (
        "None (0)"
        if uq_starts == 0 and uq_pos == 0
        else f"{uq_pos} position(s), {uq_starts} affected start(s), rules={summary['uniqueness_violations_by_rule']}"
    )

    gap_starts = summary["audit_start_counts"]["instruction_gap_audit"]
    gap_pos = summary["audit_position_counts"]["instruction_gap_audit"]
    gap_str = (
        "None (0)"
        if gap_starts == 0 and gap_pos == 0
        else f"{gap_pos} position(s), {gap_starts} affected start(s), rules={summary['instruction_gaps_by_rule']}"
    )

    complete_str = (
        "Yes (exhaustive legal KQK White-to-move domain; exact cycle, acyclic threefold on both turns across distinct memories, and 50-move draw checks complete)"
        if summary["exhaustive_domain"]
        else f"No (bounded partial run of {summary['starts_examined']} starts; exhaustive run not executed)"
    )

    lines = [
        "# Measurement Result: Frozen KQK Knight Follow Implementation",
        "",
        f"- **Command:** `{summary['command']}`",
        f"- **Started (UTC):** `{summary['started_utc']}`",
        f"- **Finished (UTC):** `{summary['finished_utc']}`",
        "",
        "## Frozen File & Harness SHA-256 Hashes",
        "",
        "| File | SHA-256 |",
        "| --- | --- |",
    ]
    for path, h in summary["sha256_hashes"].items():
        lines.append(f"| `{path}` | `{h}` |")

    d = summary["domain_derivation"]
    lines.extend(
        [
            "",
            "## Independent Legal Starting Position Derivation",
            "",
            f"- Distinct `(WK, WQ, BK)` triples: `64 × 63 × 62 = {d['total_distinct_triples']}`",
            f"- Excluded adjacent-king triples: `{d['adjacent_king_pairs']} × 62 = {d['adjacent_king_triples']}`",
            f"- Non-adjacent king pairs: `{d['non_adjacent_king_pairs']}`",
            f"- Excluded Black-king-in-check triples (accounting for White king ray-blocking): `{d['black_in_check_triples']}`",
            f"- **Legal KQK White-to-move starts:** `{d['legal_white_to_move_starts']}`",
            "",
            "## Summary Indicators",
            "",
            "| Indicator | Result |",
            "| --- | --- |",
            f"| Legal starting positions examined | {summary['starts_examined']} |",
            f"| Starts that mate under every choice and reply | {summary['starts_succeeding']} |",
            f"| Maximum L(s) across all starts | {rep_all_max} |",
            f"| Mean L(s), weighting each starting position once | {rep_all_mean} |",
            f"| Failure types and number of affected starts | {fail_str} |",
            f"| DEEP RED instruction/continuation mismatches and affected starts | {dr_str} |",
            f"| One-move claim violations, rules and affected starts | {uq_str} |",
            f"| Instruction-gap results, rules and affected starts | {gap_str} |",
            f"| Exhaustive run and draw checks complete? | {complete_str} |",
            "",
        ]
    )

    if summary["all_start_max_L"] is None and summary["starts_succeeding"] > 0:
        lines.extend(
            [
                "## Universally Successful Starts Cohort",
                "",
                f"- **Cohort denominator:** `{summary['starts_succeeding']}` universally successful starts (out of `{summary['starts_examined']}` examined).",
                f"- **Cohort maximum L(s):** `{summary['success_cohort_max_L']}`",
                f"- **Cohort exact sum of L(s):** `{summary['success_cohort_sum_L']}`",
                f"- **Cohort mean L(s):** `{summary['success_cohort_mean_L']:.6f}` (exact: `{summary['success_cohort_mean_L_exact']}`)",
                "",
            ]
        )

    lines.extend(["## Graph Statistics", ""])
    for k, v in summary["graph_stats"].items():
        lines.append(f"- `{k}`: `{v}`")
    lines.append("")

    if summary["witnesses"]:
        lines.extend(["## Concrete Witnesses", ""])
        for wname, wdata in summary["witnesses"].items():
            lines.append(f"### `{wname}`")
            lines.append("")
            if "see" in wdata:
                lines.append(f"- See `{wdata['see']}` ({wdata.get('repetition_type')}).")
                lines.append("")
                continue
            lines.append(f"- **Start FEN:** `{wdata['start_fen']}` (`{wdata['start_memory']}`)")
            lines.append(f"- **End FEN:** `{wdata['end_fen']}` (plies={wdata['plies']}, halfmove={wdata['end_halfmove_clock']}, mate={wdata['end_is_checkmate']}, stalemate={wdata['end_is_stalemate']}, rep3={wdata['end_is_repetition_3']}, fifty={wdata['end_can_claim_fifty_moves']})")
            if "L_white_moves" in wdata:
                lines.append(f"- **L(s):** `{wdata['L_white_moves']}` White moves")
            if "flagged_rule" in wdata:
                lines.append(f"- **Flagged position:** `{wdata['flagged_node_fen']}` | memory=`{wdata['flagged_node_memory']}` | rule=`{wdata['flagged_rule']}`")
            if "rule_quotation" in wdata:
                lines.append(f"- **Instruction quotation:** > {wdata['rule_quotation']}")
            if "repeated_board_fen" in wdata:
                lines.append(f"- **Repeated board:** `{wdata['repeated_board_fen']}`")
            if "distinct_memories" in wdata:
                lines.append(f"- **Distinct memories on repeat:** `{wdata['distinct_memories']}`")
            if "repeated_memory" in wdata:
                lines.append(f"- **Repeated memory:** `{wdata['repeated_memory']}` (cycle plies={wdata['cycle_length_plies']})")
            if "diagnostics" in wdata and wdata["diagnostics"]:
                for diag in wdata["diagnostics"]:
                    lines.append(f"- **Diagnostic:** `[{diag['code']}]` rule={diag['rule']} move={diag['move_uci']} reply={diag['reply_uci']}: {diag['message']}")
            lines.append(f"- **Rule-labelled PGN:** `{wdata['pgn_with_rules']}`")
            lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Measure frozen KQK Knight Follow selector on bounded or full legal domain."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--limit",
        type=int,
        help="Bounded smoke run over the first N enumerated legal starts (marks run incomplete).",
    )
    mode.add_argument(
        "--full",
        action="store_true",
        help="Run over the COMPLETE enumerated legal KQK White-to-move domain.",
    )
    parser.add_argument(
        "--stride",
        type=int,
        default=1,
        help="Optional stride when using --limit to sample spread-out starts (default: 1).",
    )
    parser.add_argument(
        "--progress-every",
        type=int,
        default=5000,
        help="Log graph expansion progress every K White nodes (default: 5000).",
    )
    parser.add_argument("--output-json", help="Write machine-readable JSON summary to PATH.")
    parser.add_argument("--output-md", help="Write Markdown report to PATH.")
    parser.add_argument("--per-start-csv", help="Write per-start CSV outcomes to PATH.")
    args = parser.parse_args()

    started_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cmd = " ".join(sys.argv)

    hashes = {p: sha256_file(p) for p in FROZEN_FILES}
    self_path = str(Path(__file__).resolve())
    hashes[self_path] = sha256_file(self_path)

    print(f"[start] {started_utc} cmd={cmd}")
    for p, h in hashes.items():
        print(f"[sha256] {h}  {p}")

    derivation = count_legal_kqk_starts_formula()
    print(f"[domain] exact_legal_starts={derivation['legal_white_to_move_starts']} (derivation={derivation})")

    if args.full:
        triples = enumerate_legal_kqk_starts(limit=None)
        assert len(triples) == derivation["legal_white_to_move_starts"]
        exhaustive = True
    else:
        if args.stride <= 1:
            triples = enumerate_legal_kqk_starts(limit=args.limit)
        else:
            all_triples = enumerate_legal_kqk_starts(limit=None)
            triples = all_triples[:: args.stride][: args.limit]
        exhaustive = False

    starts: list[tuple[chess.Board, kf.MethodMemory]] = []
    init_mem = kf.initial_memory()
    for wk, wq, bk in triples:
        b = board_from_kqk(wk, wq, bk, turn=chess.WHITE, halfmove=0)
        if not exhaustive or len(starts) < 500:
            assert b.is_valid(), f"Enumerated illegal KQK position: {b.fen()}"
        starts.append((b, init_mem))

    print(f"[enumerate] prepared {len(starts)} start(s) (exhaustive={exhaustive})")
    report = verify_graph(
        starts=starts,
        selector_fn=kf.select_moves,
        next_mem_fn=kf.next_memory_after_black,
        exhaustive_domain=exhaustive,
        progress_every=args.progress_every,
        log_fn=print,
    )

    finished_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    summary = report_to_json_dict(report, cmd, started_utc, finished_utc, hashes, derivation)

    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2)
        print(f"[wrote] {args.output_json}")
    if args.per_start_csv:
        write_per_start_csv(args.per_start_csv, report.per_start)
        print(f"[wrote] {args.per_start_csv}")
    if args.output_md:
        with open(args.output_md, "w", encoding="utf-8") as fh:
            fh.write(format_report_markdown(summary))
        print(f"[wrote] {args.output_md}")

    print(
        f"[done] {finished_utc} examined={report.starts_examined} "
        f"succeeding={report.starts_succeeding} "
        f"all_max_L={report.all_start_max_L} cohort_max_L={report.success_cohort_max_L} "
        f"cohort_sum_L={report.success_cohort_sum_L} "
        f"failures={report.failure_start_counts} audits={report.audit_start_counts}"
    )


if __name__ == "__main__":
    main()
