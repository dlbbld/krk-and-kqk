#!/usr/bin/env python3
"""
Exhaustive measurement harness for the frozen KRK quarter-board implementation (`krk_quarter.py`).

Enumerates all legal KRK positions with White to move (half-move clock 0, no castling rights,
no en-passant square), explores every permitted White candidate and every legal Black reply
while preserving full MethodState, and checks for:
  - missing or illegal instructed moves
  - stalemate
  - loss of the rook
  - fifty-move limit (> 50 White moves / half-move clock >= 100)
  - cycles in (board, MethodState)
  - threefold and twofold board repetitions on actual board history on both turns
"""

from __future__ import annotations

import hashlib
import json
from multiprocessing import Pool, cpu_count
import sys
import time
from typing import Dict, List, Optional, Set, Tuple
import chess

import krk_quarter
from krk_quarter import MethodState


BoardKey = Tuple[int, int, int]  # (K_sq, R_sq, k_sq)
NodeKey = Tuple[int, int, int, MethodState]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().upper()


def derive_legal_starts_combinatorially() -> Tuple[int, Dict[str, int]]:
    """
    Independently derive the number of legal KRK positions (White to move) by
    counting for each pair of non-adjacent king squares (K, k) how many of the
    62 remaining squares the White rook R can occupy without giving check to k.
    """
    total = 0
    unshielded_pairs = 0
    shielded_pairs = 0
    shielded_extra_squares = 0

    for k in range(64):
        kf, kr = k & 7, k >> 3
        for K in range(64):
            if K == k:
                continue
            Kf, Kr = K & 7, K >> 3
            if max(abs(Kf - kf), abs(Kr - kr)) <= 1:
                continue
            if Kf != kf and Kr != kr:
                unshielded_pairs += 1
                total += 62 - 14
            else:
                shielded_pairs += 1
                if Kf == kf:
                    behind = (7 - Kr) if Kr > kr else Kr
                else:
                    behind = (7 - Kf) if Kf > kf else Kf
                shielded_extra_squares += behind
                total += 49 + behind

    return total, {
        "king_pairs_not_sharing_line": unshielded_pairs,
        "king_pairs_sharing_line": shielded_pairs,
        "total_valid_king_pairs": unshielded_pairs + shielded_pairs,
        "shielded_rook_placements": shielded_extra_squares,
        "derived_total": total,
    }


def enumerate_legal_starts() -> List[BoardKey]:
    starts: List[BoardKey] = []
    for K in chess.SQUARES:
        for R in chess.SQUARES:
            if K == R:
                continue
            for k in chess.SQUARES:
                if k in (K, R):
                    continue
                if krk_quarter.king_distance(K, k) <= 1:
                    continue
                b = chess.Board(None)
                b.set_piece_at(K, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(R, chess.Piece(chess.ROOK, chess.WHITE))
                b.set_piece_at(k, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if b.is_valid():
                    starts.append((K, R, k))
    return starts


def _eval_batch(
    nodes: List[NodeKey],
) -> List[Tuple[NodeKey, str, int, List[Tuple[int, int, str, MethodState, List[Tuple[int, int, str]]]]]]:
    """
    Evaluate a batch of White-to-move nodes `(K, R, k, state)` using the unmodified
    `krk_quarter.select_candidates`.
    """
    results = []
    for node in nodes:
        K, R, k, state = node
        b = chess.Board(None)
        b.set_piece_at(K, chess.Piece(chess.KING, chess.WHITE))
        b.set_piece_at(R, chess.Piece(chess.ROOK, chess.WHITE))
        b.set_piece_at(k, chess.Piece(chess.KING, chess.BLACK))
        b.turn = chess.WHITE

        try:
            sel = krk_quarter.select_candidates(b, state)
        except Exception as exc:
            results.append((node, f"ERROR:{exc}", -1, []))
            continue

        legal_set = set(b.legal_moves)
        move_outcomes = []
        for m in sel.candidates:
            if m not in legal_set:
                move_outcomes.append((-1, -1, m.uci(), state, [(-1, -1, "ILLEGAL")]))
                continue
            K2 = m.to_square if m.from_square == K else K
            R2 = m.to_square if m.from_square == R else R
            next_st = sel.next_state_by_move[m]
            b.push(m)
            if b.is_checkmate():
                move_outcomes.append((K2, R2, m.uci(), next_st, [(k, 1, "")]))
            elif b.is_stalemate():
                move_outcomes.append((K2, R2, m.uci(), next_st, [(k, 2, "")]))
            elif b.is_game_over():
                move_outcomes.append((K2, R2, m.uci(), next_st, [(k, 4, "")]))
            else:
                replies = []
                for rep in b.legal_moves:
                    if b.is_capture(rep) or rep.to_square == R2:
                        replies.append((rep.to_square, 3, rep.uci()))
                    else:
                        replies.append((rep.to_square, 0, rep.uci()))
                move_outcomes.append((K2, R2, m.uci(), next_st, replies))
            b.pop()

        results.append((node, sel.rule, sel.phase, move_outcomes))
    return results


def main() -> None:
    t_start = time.time()
    hashes = {
        "instructions.md": sha256_file(r"C:\temp\krk-quarter-independent-2026-10-19\instructions.md"),
        "prompt.md": sha256_file(r"C:\temp\krk-quarter-independent-2026-10-19\prompt.md"),
        "reading.md": sha256_file(r"C:\temp\agy-krk-quarter\reading.md"),
        "krk_quarter.py": sha256_file(r"C:\temp\agy-krk-quarter\krk_quarter.py"),
        "access.md": sha256_file(r"C:\temp\agy-krk-quarter\access.md"),
    }
    print("Frozen SHA-256 hashes:", flush=True)
    for name, h in hashes.items():
        print(f"  {name:18s}: {h}", flush=True)

    derived_total, deriv_info = derive_legal_starts_combinatorially()
    starts = enumerate_legal_starts()
    print(f"\nCombinatorially derived legal starts: {derived_total}", flush=True)
    print(f"Derivation breakdown: {deriv_info}", flush=True)
    print(f"Enumerated legal starts:              {len(starts)}", flush=True)
    assert derived_total == len(starts)

    start_state = MethodState(mode="START")
    initial_nodes: List[NodeKey] = [(K, R, k, start_state) for (K, R, k) in starts]

    graph: Dict[NodeKey, Tuple[str, int, List[Tuple[int, int, str, MethodState, List[Tuple[int, int, str]]]]]] = {}
    frontier: List[NodeKey] = initial_nodes

    workers = max(1, min(cpu_count(), 12))
    print(f"\nBuilding exhaustive transition graph with {workers} workers...", flush=True)
    with Pool(processes=workers) as pool:
        layer = 0
        while frontier:
            layer += 1
            t_layer = time.time()
            chunk_size = max(1, min(2000, (len(frontier) + workers - 1) // workers))
            batches = [frontier[i : i + chunk_size] for i in range(0, len(frontier), chunk_size)]
            new_frontier_set: Set[NodeKey] = set()
            for batch_res in pool.imap_unordered(_eval_batch, batches):
                for node, rule, phase, move_outcomes in batch_res:
                    graph[node] = (rule, phase, move_outcomes)
                    for K2, R2, _m_uci, next_st, replies in move_outcomes:
                        for k2, code, _r_uci in replies:
                            if code == 0:
                                next_node: NodeKey = (K2, R2, k2, next_st)
                                if next_node not in graph and next_node not in new_frontier_set:
                                    new_frontier_set.add(next_node)
            frontier = list(new_frontier_set)
            print(
                f"  Layer {layer:2d}: evaluated {len(graph):7d} total nodes, "
                f"next frontier={len(frontier):6d} ({time.time() - t_layer:.2f}s)",
                flush=True,
            )

    non_start_count = len(graph) - len(initial_nodes)
    print(
        f"Total reachable (board, MethodState) nodes: {len(graph)} "
        f"({len(initial_nodes)} start nodes + {non_start_count} continuation nodes) "
        f"in {time.time() - t_start:.2f}s",
        flush=True,
    )

    # 1. Topological sort and cycle detection on NodeKey = (K, R, k, MethodState)
    sys.setrecursionlimit(300000)
    VISITING = 1
    VISITED = 2
    visit_state: Dict[NodeKey, int] = {}
    cycle_nodes: Set[NodeKey] = set()
    topo_order: List[NodeKey] = []

    def dfs_topo(u: NodeKey) -> None:
        visit_state[u] = VISITING
        _rule, _phase, move_outcomes = graph[u]
        for K2, R2, _m_uci, next_st, replies in move_outcomes:
            for k2, code, _r_uci in replies:
                if code == 0:
                    v = (K2, R2, k2, next_st)
                    st = visit_state.get(v, 0)
                    if st == 0:
                        dfs_topo(v)
                        if v in cycle_nodes:
                            cycle_nodes.add(u)
                    elif st == VISITING:
                        cycle_nodes.add(u)
                    elif v in cycle_nodes:
                        cycle_nodes.add(u)
        visit_state[u] = VISITED
        topo_order.append(u)

    for node in initial_nodes:
        if visit_state.get(node, 0) == 0:
            dfs_topo(node)

    print(f"Nodes with a cycle in (board, MethodState): {len(cycle_nodes)}", flush=True)

    # 2. Bottom-up DP over the DAG for failure checks, longest lines L(u), and exact board repetitions!
    # Notice that only continuation nodes (non-START nodes) have incoming edges, so we only store
    # descendant board sets on continuation nodes!
    missing_or_illegal: Set[NodeKey] = set()
    stalemate_nodes: Set[NodeKey] = set()
    rook_lost_nodes: Set[NodeKey] = set()
    other_draw_nodes: Set[NodeKey] = set()
    max_moves: Dict[NodeKey, int] = {}
    worst_choice: Dict[NodeKey, Tuple[str, str, Optional[NodeKey]]] = {}

    desc_white_boards: Dict[NodeKey, Set[BoardKey]] = {}
    desc_black_boards: Dict[NodeKey, Set[BoardKey]] = {}
    # Local 2-fold repeat origins: board at u (or Black board on an edge from u) reappears in u's subtree
    local_2fold_white_boards: Dict[NodeKey, Set[BoardKey]] = {}
    local_2fold_black_boards: Dict[NodeKey, Set[BoardKey]] = {}
    twofold_white_nodes: Set[NodeKey] = set()
    twofold_black_nodes: Set[NodeKey] = set()
    threefold_white_nodes: Set[NodeKey] = set()
    threefold_black_nodes: Set[NodeKey] = set()

    t_dp = time.time()
    for u in topo_order:
        if u in cycle_nodes:
            continue
        K, R, k, st = u
        is_start = (st.mode == "START")
        rule, _phase, move_outcomes = graph[u]
        if rule.startswith("ERROR:") or not move_outcomes:
            missing_or_illegal.add(u)
            continue

        u_max = 0
        u_worst: Tuple[str, str, Optional[NodeKey]] = ("", "", None)
        w_set: Set[BoardKey] = set()
        b_set: Set[BoardKey] = set()
        loc2_w: Set[BoardKey] = set()
        loc2_b: Set[BoardKey] = set()

        for K2, R2, m_uci, next_st, replies in move_outcomes:
            if K2 == -1:
                missing_or_illegal.add(u)
                continue
            b_board: BoardKey = (K2, R2, k)
            edge_b_desc: Set[BoardKey] = set()
            edge_loc2_b: Set[BoardKey] = set()

            for k2, code, r_uci in replies:
                if code == 1:
                    if 1 > u_max:
                        u_max = 1
                        u_worst = (m_uci, "", None)
                elif code == 2:
                    stalemate_nodes.add(u)
                elif code == 3:
                    rook_lost_nodes.add(u)
                elif code == 4:
                    other_draw_nodes.add(u)
                elif code == 0:
                    v: NodeKey = (K2, R2, k2, next_st)
                    if v in missing_or_illegal:
                        missing_or_illegal.add(u)
                    if v in stalemate_nodes:
                        stalemate_nodes.add(u)
                    if v in rook_lost_nodes:
                        rook_lost_nodes.add(u)
                    if v in other_draw_nodes:
                        other_draw_nodes.add(u)
                    if v in twofold_white_nodes:
                        twofold_white_nodes.add(u)
                    if v in twofold_black_nodes:
                        twofold_black_nodes.add(u)
                    if v in threefold_white_nodes:
                        threefold_white_nodes.add(u)
                    if v in threefold_black_nodes:
                        threefold_black_nodes.add(u)

                    w_set.add((K2, R2, k2))
                    if v in desc_white_boards:
                        w_set.update(desc_white_boards[v])
                    if v in desc_black_boards:
                        edge_b_desc.update(desc_black_boards[v])
                    if v in local_2fold_white_boards:
                        loc2_w.update(local_2fold_white_boards[v])
                    if v in local_2fold_black_boards:
                        edge_loc2_b.update(local_2fold_black_boards[v])

                    if v in max_moves:
                        cand_len = 1 + max_moves[v]
                        if cand_len > u_max:
                            u_max = cand_len
                            u_worst = (m_uci, r_uci, v)

            if b_board in edge_b_desc:
                twofold_black_nodes.add(u)
                loc2_b.add(b_board)
                if b_board in edge_loc2_b:
                    threefold_black_nodes.add(u)
            loc2_b.update(edge_loc2_b)
            b_set.add(b_board)
            b_set.update(edge_b_desc)

        w_board: BoardKey = (K, R, k)
        if w_board in w_set:
            twofold_white_nodes.add(u)
            loc2_w.add(w_board)
            if w_board in loc2_w and any(
                w_board in local_2fold_white_boards.get((K2, R2, k2, next_st), set())
                for K2, R2, _m, next_st, reps in move_outcomes
                for k2, code, _r in reps
                if code == 0
            ):
                threefold_white_nodes.add(u)

        if not is_start:
            desc_white_boards[u] = w_set
            desc_black_boards[u] = b_set
            local_2fold_white_boards[u] = loc2_w
            local_2fold_black_boards[u] = loc2_b

        max_moves[u] = u_max
        worst_choice[u] = u_worst

    print(f"Bottom-up DAG analysis completed in {time.time() - t_dp:.2f}s", flush=True)

    # Summarize across the 175,168 initial starts
    start_missing = sum(1 for u in initial_nodes if u in missing_or_illegal)
    start_stalemate = sum(1 for u in initial_nodes if u in stalemate_nodes)
    start_rook_lost = sum(1 for u in initial_nodes if u in rook_lost_nodes)
    start_other_draw = sum(1 for u in initial_nodes if u in other_draw_nodes)
    start_cycle = sum(1 for u in initial_nodes if u in cycle_nodes)
    start_over50 = sum(1 for u in initial_nodes if max_moves.get(u, 0) > 50)
    start_3fold_w = sum(1 for u in initial_nodes if u in threefold_white_nodes)
    start_3fold_b = sum(1 for u in initial_nodes if u in threefold_black_nodes)
    start_3fold_any = sum(
        1 for u in initial_nodes if (u in threefold_white_nodes or u in threefold_black_nodes)
    )
    start_2fold_w = sum(1 for u in initial_nodes if u in twofold_white_nodes)
    start_2fold_b = sum(1 for u in initial_nodes if u in twofold_black_nodes)
    start_2fold_any = sum(
        1 for u in initial_nodes if (u in twofold_white_nodes or u in twofold_black_nodes)
    )

    lengths = [max_moves[u] for u in initial_nodes]
    max_L = max(lengths)
    mean_L = sum(lengths) / len(lengths)

    # Distribution of L(s)
    dist_L: Dict[int, int] = {}
    for l_val in lengths:
        dist_L[l_val] = dist_L.get(l_val, 0) + 1

    # Reconstruct longest line
    max_start = next(u for u in initial_nodes if max_moves[u] == max_L)
    longest_line = []
    curr_u: Optional[NodeKey] = max_start
    while curr_u is not None:
        rule, phase, _ = graph[curr_u]
        m_uci, r_uci, next_u = worst_choice[curr_u]
        longest_line.append((curr_u, rule, phase, m_uci, r_uci))
        curr_u = next_u

    print("\n=== MEASUREMENT SUMMARY ===", flush=True)
    print(f"Legal starting positions examined:        {len(initial_nodes)}", flush=True)
    print(f"Missing or illegal instructed moves:      {start_missing}", flush=True)
    print(f"Stalemate starts:                         {start_stalemate}", flush=True)
    print(f"Loss of rook starts:                      {start_rook_lost}", flush=True)
    print(f"Other draw starts:                        {start_other_draw}", flush=True)
    print(f"Cycle in (board, MethodState) starts:     {start_cycle}", flush=True)
    print(f"Exceeds 50 White moves starts:            {start_over50}", flush=True)
    print(f"Threefold board repetition starts:        {start_3fold_any} (W={start_3fold_w}, B={start_3fold_b})", flush=True)
    print(f"Twofold board repetition starts (White):  {start_2fold_w}", flush=True)
    print(f"Twofold board repetition starts (Black):  {start_2fold_b}", flush=True)
    print(f"Twofold board repetition starts (either): {start_2fold_any}", flush=True)
    print(f"Maximum L(s) across all starts:           {max_L}", flush=True)
    print(f"Mean L(s) across all starts:              {mean_L:.6f} ({sum(lengths)} / {len(lengths)})", flush=True)
    print(f"L(s) distribution:                        {dict(sorted(dist_L.items()))}", flush=True)

    no_2fold_lengths = [
        max_moves[u]
        for u in initial_nodes
        if u not in twofold_white_nodes and u not in twofold_black_nodes
    ]
    if no_2fold_lengths:
        print(
            f"Strictly non-repeating (no 2-fold) cohort: {len(no_2fold_lengths)} / {len(initial_nodes)}, "
            f"max L(s) = {max(no_2fold_lengths)}, mean L(s) = {sum(no_2fold_lengths)/len(no_2fold_lengths):.6f} "
            f"({sum(no_2fold_lengths)} / {len(no_2fold_lengths)})",
            flush=True,
        )

    # Check which rules originate any 2-fold repetition!
    origin_rules: Dict[str, int] = {}
    for u in graph:
        K, R, k, st = u
        rule, _phase, mos = graph[u]
        w_rep = any(
            (K, R, k) == (K2, R2, k2) or (K, R, k) in desc_white_boards.get((K2, R2, k2, nst), set())
            for K2, R2, _m, nst, reps in mos
            for k2, code, _r in reps
            if code == 0
        )
        b_rep = any(
            (K2, R2, k) in desc_black_boards.get((K2, R2, k2, nst), set())
            for K2, R2, _m, nst, reps in mos
            for k2, code, _r in reps
            if code == 0
        )
        if w_rep or b_rep:
            origin_rules[f"{rule} (mode={st.mode})"] = origin_rules.get(f"{rule} (mode={st.mode})", 0) + 1
    print("\nNodes where a 2-fold board repetition originates, by rule:", origin_rules, flush=True)

    # Print longest line details
    K0, R0, k0, _ = max_start
    b0 = chess.Board(None)
    b0.set_piece_at(K0, chess.Piece(chess.KING, chess.WHITE))
    b0.set_piece_at(R0, chess.Piece(chess.ROOK, chess.WHITE))
    b0.set_piece_at(k0, chess.Piece(chess.KING, chess.BLACK))
    b0.turn = chess.WHITE
    print(f"\nLongest-line start FEN (L={max_L}): {b0.fen()}", flush=True)
    pgn_parts = []
    for idx, (_u, rule, phase, m_uci, r_uci) in enumerate(longest_line, 1):
        mv = chess.Move.from_uci(m_uci)
        w_san = b0.san(mv)
        b0.push(mv)
        if r_uci:
            rmv = chess.Move.from_uci(r_uci)
            b_san = b0.san(rmv)
            b0.push(rmv)
            pgn_parts.append(f"{idx}. {w_san} {{{rule}}} {b_san}")
        else:
            pgn_parts.append(f"{idx}. {w_san} {{{rule}}} 1-0")
    print(" ".join(pgn_parts), flush=True)


if __name__ == "__main__":
    main()
