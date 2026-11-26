"""Full measurement driver, actual-history repetition checker, ancestor propagator,
witness extractor, and TSV exporter for KQK Knight Follow.

Uses measure.py and kqk_method.py without modifying the move selector.
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
import json
import os
import time
from typing import Dict, List, Optional, Set, Tuple
import chess

import kqk_method as km
import measure as ms


RULE_QUOTES: Dict[str, str] = {
    "0.1": "0.1 Corner mate. * Move the queen to the square diagonally next to the corner of Black's king. This is mate.",
    "1.1": "1.1 Build a valid quarter cage. If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two.",
    "1.2": "1.2 Reach a king-free edge line. If the queen is neither in a corner nor on a king-free edge line, move it to any king-free edge line, to a square not attacked by Black's king, including a corner - Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1.",
    "1.3": "1.3 Reach a corner. Move the queen to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1.",
    "2.1": "2.1 Move to knight distance. If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three.",
    "2.2": "2.2 Move to an adjacent rank or file. Move the queen to a rank or file next to that of Black's king, to a square guarded by our king or a square not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner - Then after any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1.",
    "3.1": "3.1 Corner finish. * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1.",
    "3.2": "3.2 Invert from edge rank. * If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1.",
    "3.3": "3.3 Invert from edge file. * If the queen stands on an edge file and the queen is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1.",
    "3.4": "3.4 Follow. If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance) - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1.",
    "3.5": "3.5 King waiting move. Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1.",
    "4.1": "4.1 Reach the support mating square. * If our king is not on the support mating square, move it one square... Then after any Black move, continue with 4.1.",
    "4.2": "4.2 Mate. * Move the queen to the mating square. This is mate.",
}


def compute_sccs_and_topo(graph: ms.MeasurementGraph) -> Tuple[List[List[ms.StateKey]], List[ms.StateKey]]:
    """Tarjan's SCC algorithm over StateKey nodes. Returns (cyclic_sccs, reverse_topological_order)."""
    index = 0
    indices: Dict[ms.StateKey, int] = {}
    lowlink: Dict[ms.StateKey, int] = {}
    on_stack: Set[ms.StateKey] = set()
    stack: List[ms.StateKey] = []
    cyclic_sccs: List[List[ms.StateKey]] = []
    rev_topo: List[ms.StateKey] = []

    for start_node in graph.nodes:
        if start_node in indices:
            continue
        call_stack: List[Tuple[ms.StateKey, List[ms.StateKey], int]] = []
        indices[start_node] = lowlink[start_node] = index
        index += 1
        stack.append(start_node)
        on_stack.add(start_node)

        children = [
            next_k
            for e in graph.nodes[start_node].edges
            for _, next_k, rf in e.black_replies
            if rf != "QUEEN_LOST" and next_k in graph.nodes
        ]
        call_stack.append((start_node, children, 0))

        while call_stack:
            u, ch_list, idx_c = call_stack[-1]
            if idx_c < len(ch_list):
                call_stack[-1] = (u, ch_list, idx_c + 1)
                v = ch_list[idx_c]
                if v not in indices:
                    indices[v] = lowlink[v] = index
                    index += 1
                    stack.append(v)
                    on_stack.add(v)
                    v_children = [
                        nk
                        for e in graph.nodes[v].edges
                        for _, nk, rf in e.black_replies
                        if rf != "QUEEN_LOST" and nk in graph.nodes
                    ]
                    call_stack.append((v, v_children, 0))
                elif v in on_stack:
                    if indices[v] < lowlink[u]:
                        lowlink[u] = indices[v]
            else:
                call_stack.pop()
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]
                if lowlink[u] == indices[u]:
                    scc: List[ms.StateKey] = []
                    while True:
                        w = stack.pop()
                        on_stack.remove(w)
                        scc.append(w)
                        rev_topo.append(w)
                        if w == u:
                            break
                    if len(scc) > 1:
                        cyclic_sccs.append(scc)
                    elif len(scc) == 1:
                        only = scc[0]
                        has_self = any(
                            nk == only
                            for e in graph.nodes[only].edges
                            for _, nk, rf in e.black_replies
                            if rf != "QUEEN_LOST"
                        )
                        if has_self:
                            cyclic_sccs.append(scc)

    return cyclic_sccs, rev_topo


def check_actual_history_repetitions(
    graph: ms.MeasurementGraph,
    cyclic_sccs: List[List[ms.StateKey]],
    rev_topo: List[ms.StateKey],
) -> Tuple[Set[ms.StateKey], Set[ms.StateKey], List[dict]]:
    """Check whether any permitted game can repeat a board a 2nd or 3rd time on White's or Black's turn.

    Returns (third_rep_white_states, third_rep_black_states, witnesses).
    A state in third_rep_white_states / third_rep_black_states is the root of a 3rd-repetition chain.
    """
    third_white: Set[ms.StateKey] = set()
    third_black: Set[ms.StateKey] = set()
    witnesses: List[dict] = []

    # 1. Any cyclic SCC causes infinite (hence 3rd) repetition on both turns
    for scc in cyclic_sccs:
        for sk in scc:
            third_white.add(sk)
            third_black.add(sk)
        witnesses.append({"type": "CYCLE_SCC", "sample_state": scc[0], "size": len(scc)})

    # Topological rank: earlier in game has smaller topo_rank
    topo_order = list(reversed(rev_topo))
    topo_rank: Dict[ms.StateKey, int] = {sk: i for i, sk in enumerate(topo_order)}

    # Helper to test if src can reach dst in >= 1 steps in the state graph
    def can_reach_state(src: ms.StateKey, dst: ms.StateKey) -> Optional[List[Tuple[str, str, str]]]:
        if topo_rank.get(src, 0) >= topo_rank.get(dst, -1) and not cyclic_sccs:
            return None
        target_rank = topo_rank.get(dst, len(topo_order))
        q: deque[ms.StateKey] = deque([src])
        parent: Dict[ms.StateKey, Tuple[ms.StateKey, str, str, str]] = {}
        visited: Set[ms.StateKey] = {src}
        while q:
            curr = q.popleft()
            for e in graph.nodes[curr].edges:
                for b_uci, nk, rf in e.black_replies:
                    if rf == "QUEEN_LOST" or nk not in graph.nodes:
                        continue
                    if nk == dst:
                        path = [(e.uci, e.rule, b_uci)]
                        p = curr
                        while p != src:
                            prev, w_u, w_r, b_u = parent[p]
                            path.append((w_u, w_r, b_u))
                            p = prev
                        path.reverse()
                        return path
                    if nk not in visited and (cyclic_sccs or topo_rank[nk] < target_rank):
                        visited.add(nk)
                        parent[nk] = (curr, e.uci, e.rule, b_uci)
                        q.append(nk)
        return None

    # 2. Check White-turn board repetitions across different remembered states
    by_w_board: Dict[ms.BoardKey, List[ms.StateKey]] = defaultdict(list)
    for sk in graph.nodes:
        by_w_board[(sk[0], sk[1], sk[2])].append(sk)

    for bkey, states in by_w_board.items():
        if len(states) < 2:
            continue
        states_sorted = sorted(states, key=lambda s: topo_rank.get(s, 0))
        reach_pairs: List[Tuple[ms.StateKey, ms.StateKey, List[Tuple[str, str, str]]]] = []
        for i in range(len(states_sorted)):
            for j in range(i + 1, len(states_sorted)):
                p = can_reach_state(states_sorted[i], states_sorted[j])
                if p is not None:
                    reach_pairs.append((states_sorted[i], states_sorted[j], p))
        # Check if any 2-chain extends to a 3-chain s1 ->+ s2 ->+ s3
        for s1, s2, p12 in reach_pairs:
            for s2b, s3, p23 in reach_pairs:
                if s2 == s2b:
                    third_white.add(s1)
                    witnesses.append({
                        "type": "THREEFOLD_WHITE",
                        "board": ms.board_to_fen(*bkey, chess.WHITE),
                        "chain": [s1, s2, s3],
                        "path_1_2": p12,
                        "path_2_3": p23,
                    })

    # 3. Check Black-turn board repetitions across all White move transitions
    # A Black-turn occurrence is produced by (src_state, edge_uci, edge_rule) landing on (wk_w, wq_w, bk_w)
    # and transitioning via Black replies to a set of next White states.
    BlackOcc = Tuple[ms.StateKey, str, str, Tuple[Tuple[str, ms.StateKey], ...]]
    by_b_board: Dict[ms.BoardKey, List[BlackOcc]] = defaultdict(list)

    for sk, nd in graph.nodes.items():
        if nd.is_gap or not nd.edges:
            continue
        b_white = ms.make_board(sk[0], sk[1], sk[2], chess.WHITE)
        for e in nd.edges:
            if e.immediate_mate or e.immediate_failure:
                continue
            mv = chess.Move.from_uci(e.uci)
            b_after = b_white.copy(stack=False)
            b_after.push(mv)
            wk_w, wq_w, bk_w = km.extract_pieces(b_after)
            replies = tuple(
                (b_uci, nk)
                for b_uci, nk, rf in e.black_replies
                if rf != "QUEEN_LOST" and nk in graph.nodes
            )
            if replies:
                by_b_board[(wk_w, wq_w, bk_w)].append((sk, e.uci, e.rule, replies))

    for bkey, occs in by_b_board.items():
        if len(occs) < 2:
            continue
        occs_sorted = sorted(occs, key=lambda o: topo_rank.get(o[0], 0))
        b_reach_pairs: List[Tuple[int, int, str, List[Tuple[str, str, str]]]] = []
        for i in range(len(occs_sorted)):
            s1, u1, r1, rep1 = occs_sorted[i]
            for j in range(i + 1, len(occs_sorted)):
                s2, u2, r2, _ = occs_sorted[j]
                if s1 == s2 and u1 == u2:
                    continue
                for b_uci, nk in rep1:
                    if nk == s2:
                        b_reach_pairs.append((i, j, b_uci, []))
                        break
                    p = can_reach_state(nk, s2)
                    if p is not None:
                        b_reach_pairs.append((i, j, b_uci, p))
                        break
        for i1, j1, bu1, p12 in b_reach_pairs:
            for i2, j2, bu2, p23 in b_reach_pairs:
                if j1 == i2:
                    s1 = occs_sorted[i1][0]
                    third_black.add(s1)
                    witnesses.append({
                        "type": "THREEFOLD_BLACK",
                        "board": ms.board_to_fen(*bkey, chess.BLACK),
                        "occ1": (occs_sorted[i1][0], occs_sorted[i1][1], occs_sorted[i1][2], bu1),
                        "occ2": (occs_sorted[j1][0], occs_sorted[j1][1], occs_sorted[j1][2], bu2),
                        "occ3": (occs_sorted[j2][0], occs_sorted[j2][1], occs_sorted[j2][2]),
                        "path_1_2": p12,
                        "path_2_3": p23,
                    })

    return third_white, third_black, witnesses


def propagate_up_dag(
    graph: ms.MeasurementGraph,
    rev_topo: List[ms.StateKey],
    third_white: Set[ms.StateKey],
    third_black: Set[ms.StateKey],
) -> None:
    """Propagate failure reasons, repetition flags, and audit flags from descendants to all ancestors."""
    for sk in third_white:
        graph.nodes[sk].fail_reasons.add("THREEFOLD_REPETITION_WHITE")
        graph.nodes[sk].audit_flags.add("THREEFOLD_REPETITION_WHITE")
    for sk in third_black:
        graph.nodes[sk].fail_reasons.add("THREEFOLD_REPETITION_BLACK")
        graph.nodes[sk].audit_flags.add("THREEFOLD_REPETITION_BLACK")

    for sk in rev_topo:
        nd = graph.nodes[sk]
        for e in nd.edges:
            if e.immediate_failure:
                nd.fail_reasons.add(e.immediate_failure)
            for _, nk, rf in e.black_replies:
                if rf == "QUEEN_LOST":
                    nd.fail_reasons.add("QUEEN_LOST")
                    continue
                if nk in graph.nodes:
                    child = graph.nodes[nk]
                    if child.fail_reasons:
                        nd.fail_reasons.update(child.fail_reasons)
                    if child.audit_flags:
                        nd.audit_flags.update(child.audit_flags)
        if nd.fail_reasons:
            nd.success = False
            nd.max_len = -1


def find_prefix_from_any_start(
    graph: ms.MeasurementGraph,
    starts: List[ms.BoardKey],
    target: ms.StateKey,
) -> Tuple[Optional[ms.StateKey], List[Tuple[str, str, str]]]:
    """BFS from starting states to reconstruct a shortest replayable prefix to `target`."""
    start_keys = [(wk, wq, bk, km.STATE_START) for wk, wq, bk in starts]
    if target in start_keys:
        return target, []
    q: deque[ms.StateKey] = deque(start_keys)
    visited: Set[ms.StateKey] = set(start_keys)
    parent: Dict[ms.StateKey, Tuple[ms.StateKey, str, str, str]] = {}

    while q:
        curr = q.popleft()
        for e in graph.nodes[curr].edges:
            for b_uci, nk, rf in e.black_replies:
                if rf == "QUEEN_LOST" or nk not in graph.nodes:
                    continue
                if nk not in visited:
                    visited.add(nk)
                    parent[nk] = (curr, e.uci, e.rule, b_uci)
                    if nk == target:
                        path: List[Tuple[str, str, str]] = []
                        p = nk
                        while p in parent:
                            prev, wu, wr, bu = parent[p]
                            path.append((wu, wr, bu))
                            p = prev
                        path.reverse()
                        return p, path
                    q.append(nk)
    return None, []


def extract_longest_line(
    graph: ms.MeasurementGraph,
    starts: List[ms.BoardKey],
) -> Optional[dict]:
    """Extract a concrete longest permitted mating line across all successful starts."""
    best_start: Optional[ms.StateKey] = None
    best_len = -1
    for wk, wq, bk in starts:
        sk = (wk, wq, bk, km.STATE_START)
        nd = graph.nodes[sk]
        if nd.success and nd.max_len > best_len:
            best_len = nd.max_len
            best_start = sk

    if best_start is None:
        return None

    moves: List[dict] = []
    curr = best_start
    rem_len = best_len
    while rem_len > 0:
        nd = graph.nodes[curr]
        chosen_edge: Optional[ms.EdgeOutcome] = None
        chosen_black: Optional[str] = None
        chosen_next: Optional[ms.StateKey] = None

        if rem_len == 1:
            for e in nd.edges:
                if e.immediate_mate:
                    chosen_edge = e
                    break
            assert chosen_edge is not None
            moves.append({
                "white_move": chosen_edge.uci,
                "rule": chosen_edge.rule,
                "phase": chosen_edge.phase,
                "black_reply": None,
            })
            break
        else:
            found = False
            for e in nd.edges:
                if e.immediate_mate or e.immediate_failure:
                    continue
                for b_uci, nk, rf in e.black_replies:
                    if rf != "QUEEN_LOST" and nk in graph.nodes and graph.nodes[nk].max_len == rem_len - 1:
                        chosen_edge = e
                        chosen_black = b_uci
                        chosen_next = nk
                        found = True
                        break
                if found:
                    break
            assert chosen_edge is not None and chosen_next is not None
            moves.append({
                "white_move": chosen_edge.uci,
                "rule": chosen_edge.rule,
                "phase": chosen_edge.phase,
                "black_reply": chosen_black,
            })
            curr = chosen_next
            rem_len -= 1

    return {
        "start_fen": ms.board_to_fen(best_start[0], best_start[1], best_start[2], chess.WHITE),
        "length": best_len,
        "line": moves,
    }


def write_tsvs(
    graph: ms.MeasurementGraph,
    starts: List[ms.BoardKey],
    per_start_path: str,
    reached_path: str,
) -> None:
    with open(per_start_path, "w", encoding="utf-8") as f:
        for wk, wq, bk in starts:
            sk = (wk, wq, bk, km.STATE_START)
            nd = graph.nodes[sk]
            fen = ms.board_to_fen(wk, wq, bk, chess.WHITE)
            l_str = str(nd.max_len) if nd.success else "-"
            moves_str = " ".join(sorted(e.uci for e in nd.edges))
            f.write(f"{fen}\t{l_str}\t{moves_str}\n")

    with open(reached_path, "w", encoding="utf-8") as f:
        for (wk, wq, bk), pairs in sorted(graph.board_moves.items()):
            fen = ms.board_to_fen(wk, wq, bk, chess.WHITE)
            pairs_str = " ".join(f"{uci}:{rule}" for uci, rule in sorted(pairs))
            f.write(f"{fen}\t{pairs_str}\n")


def run_measurement(
    limit: Optional[int],
    per_start_path: str,
    reached_path: str,
    summary_json_path: str,
) -> dict:
    t0 = time.time()
    starts = ms.enumerate_legal_starts(limit=limit)
    print(f"[1/4] Enumerated {len(starts)} legal starting positions in {time.time() - t0:.2f}s", flush=True)

    g = ms.MeasurementGraph()
    g.build_from_starts(starts)
    print(
        f"[2/4] Built reachable graph: {len(g.nodes)} states, {len(g.board_moves)} White boards "
        f"({time.time() - t0:.2f}s)",
        flush=True,
    )

    g.solve_dp()
    cyclic_sccs, rev_topo = compute_sccs_and_topo(g)
    third_w, third_b, rep_witnesses = check_actual_history_repetitions(g, cyclic_sccs, rev_topo)
    propagate_up_dag(g, rev_topo, third_w, third_b)
    print(f"[3/4] Solved DP, repetition checks, and ancestor propagation ({time.time() - t0:.2f}s)", flush=True)

    succ_starts = 0
    sum_l = 0
    max_l = 0
    fail_counts_by_type: Dict[str, int] = defaultdict(int)
    audit_counts_by_type: Dict[str, int] = defaultdict(int)

    for wk, wq, bk in starts:
        nd = g.nodes[(wk, wq, bk, km.STATE_START)]
        if nd.success:
            succ_starts += 1
            sum_l += nd.max_len
            if nd.max_len > max_l:
                max_l = nd.max_len
        for fr in nd.fail_reasons:
            fail_counts_by_type[fr] += 1
        for af in nd.audit_flags:
            audit_counts_by_type[af] += 1

    # Collect state-level intrinsic witnesses for any gap, one-move violation, or nonterminal/continuation mismatch
    state_witnesses: List[dict] = []
    for sk, nd in g.nodes.items():
        has_intrinsic_issue = nd.is_gap or nd.one_move_violation
        edge_issues = [
            e for e in nd.edges
            if e.nonterminal_mate_flag or e.mismatch_flag or e.immediate_failure
            or any(rf is not None for _, _, rf in e.black_replies)
        ]
        if has_intrinsic_issue or edge_issues:
            if len(state_witnesses) < 25:
                s0, prefix = find_prefix_from_any_start(g, starts, sk)
                state_witnesses.append({
                    "fen": ms.board_to_fen(sk[0], sk[1], sk[2], chess.WHITE),
                    "remembered_state": sk[3],
                    "rule": nd.rule,
                    "quote": RULE_QUOTES.get(nd.rule or "", ""),
                    "is_gap": nd.is_gap,
                    "gap_reason": nd.gap_reason,
                    "one_move_violation": nd.one_move_violation,
                    "start_fen": ms.board_to_fen(s0[0], s0[1], s0[2], chess.WHITE) if s0 else None,
                    "prefix": prefix,
                    "edges": [
                        {
                            "uci": e.uci,
                            "rule": e.rule,
                            "nonterminal_mate": e.nonterminal_mate_flag,
                            "mismatch": e.mismatch_flag,
                            "immediate_failure": e.immediate_failure,
                        }
                        for e in edge_issues
                    ],
                })

    longest_witness = extract_longest_line(g, starts)
    write_tsvs(g, starts, per_start_path, reached_path)

    complete_run = (limit is None)
    all_starts_succeeded = (succ_starts == len(starts))
    mean_str = f"{sum_l / len(starts):.9f}" if (complete_run and all_starts_succeeded and len(starts) > 0) else ""
    max_str = str(max_l) if (complete_run and all_starts_succeeded and len(starts) > 0) else ""

    summary = {
        "starts_examined": len(starts),
        "starts_succeeded": succ_starts,
        "all_starts_succeeded": all_starts_succeeded,
        "complete_run": complete_run,
        "max_L": max_str,
        "raw_max_L_observed": max_l,
        "sum_L": sum_l,
        "mean_L": mean_str,
        "states_reached": len(g.nodes),
        "white_boards_reached": len(g.board_moves),
        "cyclic_scc_count": len(cyclic_sccs),
        "threefold_white_root_count": len(third_w),
        "threefold_black_root_count": len(third_b),
        "threefold_possible": bool(cyclic_sccs or third_w or third_b),
        "fail_counts_by_start": dict(fail_counts_by_type),
        "audit_counts_by_start": dict(audit_counts_by_type),
        "repetition_witnesses": rep_witnesses[:10],
        "state_witnesses": state_witnesses,
        "longest_witness": longest_witness,
        "elapsed_seconds": round(time.time() - t0, 3),
    }
    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[4/4] Wrote {per_start_path}, {reached_path}, and {summary_json_path} ({summary['elapsed_seconds']}s)", flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Finish KQK Knight Follow measurement and export TSVs.")
    parser.add_argument("--limit", type=int, default=500, help="Max starting positions (0 for full exhaustive run).")
    parser.add_argument("--per-start", type=str, default="/work/per-start.sample.tsv", help="Output per-start TSV path.")
    parser.add_argument("--reached", type=str, default="/work/reached.sample.tsv", help="Output reached TSV path.")
    parser.add_argument("--summary", type=str, default="/work/summary.sample.json", help="Output summary JSON path.")
    args = parser.parse_args()

    limit = None if args.limit <= 0 else args.limit
    run_measurement(limit, args.per_start, args.reached, args.summary)


if __name__ == "__main__":
    main()
