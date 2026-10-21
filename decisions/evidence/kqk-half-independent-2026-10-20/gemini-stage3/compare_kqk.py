from __future__ import annotations

from collections import deque
import json
from pathlib import Path
import subprocess
from typing import Dict, List, Optional, Set, Tuple

import chess
import kqk_half_board as kqk
from kqk_half_board import MethodState


def parse_author_graph(graph_text: str):
    """Parse the output of `kqk_daniel --half graph`."""
    build_id = None
    method_name = None
    nodes: Dict[int, Dict[str, object]] = {}
    edges_by_node: Dict[int, List[Dict[str, object]]] = {}

    for line in graph_text.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        kind = parts[0]
        if kind == "source":
            build_id = parts[1]
        elif kind == "method":
            method_name = parts[1]
        elif kind == "node":
            idx = int(parts[1])
            is_root = parts[2] == "1"
            failed = parts[3] == "1"
            val = None if parts[4] == "-" else int(parts[4])
            fen = parts[5]
            memory_str = parts[6]
            nodes[idx] = {
                "index": idx,
                "is_root": is_root,
                "failed": failed,
                "value": val,
                "fen": fen,
                "memory": memory_str,
            }
            edges_by_node[idx] = []
        elif kind == "edge":
            idx = int(parts[1])
            choice_idx = int(parts[2])
            white_uci = parts[3]
            black_uci = None if parts[4] == "-" else parts[4]
            target_idx = None if parts[5] == "-" else int(parts[5])
            label = parts[6]
            rule_code = label.split(" ", 1)[0]
            edges_by_node[idx].append(
                {
                    "choice": choice_idx,
                    "white_uci": white_uci,
                    "black_uci": black_uci,
                    "target": target_idx,
                    "label": label,
                    "rule_code": rule_code,
                }
            )

    return build_id, method_name, nodes, edges_by_node


def main() -> None:
    workspace = Path(__file__).resolve().parent
    exe = workspace / "author-workspace" / "target" / "release" / "kqk_daniel.exe"

    print(f"Running {exe} --half graph ...")
    proc = subprocess.run(
        [str(exe), "--half", "graph"],
        capture_output=True,
        text=True,
        check=True,
    )
    build_id, method_name, author_nodes, author_edges = parse_author_graph(proc.stdout)
    print(f"Author build_id: {build_id}")
    print(f"Author method: {method_name}")
    print(f"Author reachable nodes: {len(author_nodes)}")

    # Map root FEN -> author root node index
    author_roots: Dict[str, int] = {}
    for idx, n in author_nodes.items():
        if n["is_root"]:
            author_roots[str(n["fen"])] = idx
    print(f"Author root positions: {len(author_roots)}")

    # Build independent reachable graph from all 144,508 roots and compare via bisimulation / BFS
    # Pair (author_node_idx, (fen, MethodState))
    visited_pairs: Set[Tuple[int, str, MethodState]] = set()
    queue: deque[Tuple[int, str, MethodState]] = deque()

    indep_nodes: Set[Tuple[str, MethodState]] = set()
    state_correspondence: Dict[Tuple[str, str], int] = {}  # (author_memory_kind, indep_state_kind) -> count

    move_or_rule_diffs: List[Dict[str, object]] = []
    black_reply_diffs: List[Dict[str, object]] = []
    root_value_diffs: List[Dict[str, object]] = []

    for fen, a_idx in author_roots.items():
        init_state = MethodState()
        pair = (a_idx, fen, init_state)
        visited_pairs.add(pair)
        queue.append(pair)
        indep_nodes.add((fen, init_state))

    steps = 0
    while queue:
        a_idx, fen, m_state = queue.popleft()
        steps += 1
        a_node = author_nodes[a_idx]
        a_edges = author_edges[a_idx]

        # Summarize state kinds
        a_mem = str(a_node["memory"])
        i_mem = f"cont={m_state.continuation},dir={m_state.direction},corner={m_state.corner is not None},lock={m_state.cage_lock_square is not None},blocked={m_state.blocked_lock_square is not None}"
        state_correspondence[(a_mem, i_mem)] = state_correspondence.get((a_mem, i_mem), 0) + 1

        board = chess.Board(fen)
        cands = kqk.select_candidates(board, m_state)

        # Group author edges by (white_uci, rule_code, target_memory_if_any)
        # Note: in author graph, each Choice has a choice_idx
        a_choices: Dict[int, Dict[str, object]] = {}
        for e in a_edges:
            c_id = int(e["choice"])
            if c_id not in a_choices:
                a_choices[c_id] = {
                    "white_uci": e["white_uci"],
                    "rule_code": e["rule_code"],
                    "replies": {},  # black_uci -> target_node_idx
                }
            a_choices[c_id]["replies"][e["black_uci"]] = e["target"]

        # Compare set of (white_uci, rule_code) between author and independent selector
        a_move_rules = sorted(( str(v["white_uci"]), str(v["rule_code"]) ) for v in a_choices.values())
        i_move_rules = sorted(( c.move.uci(), c.rule ) for c in cands)

        if a_move_rules != i_move_rules:
            move_or_rule_diffs.append(
                {
                    "fen": fen,
                    "author_node": a_idx,
                    "author_memory": a_mem,
                    "indep_state": str(m_state),
                    "author_move_rules": a_move_rules,
                    "indep_move_rules": i_move_rules,
                }
            )
            continue

        # Match each candidate with the corresponding author choice
        # Note: when S3 branches into rank and file, two choices may have the same or different (move, rule).
        # Since rule_code includes FR* vs FF*, (white_uci, rule_code) uniquely identifies both the move and the axis!
        a_by_mr = { (str(v["white_uci"]), str(v["rule_code"])): v for v in a_choices.values() }
        for c in cands:
            mr = (c.move.uci(), c.rule)
            a_ch = a_by_mr[mr]
            a_replies: Dict[Optional[str], Optional[int]] = a_ch["replies"]

            b_after = board.copy(stack=False)
            b_after.push(c.move)
            if b_after.is_checkmate():
                if list(a_replies.keys()) != [None]:
                    black_reply_diffs.append({"fen": fen, "move": mr, "reason": "mate mismatch"})
                continue

            i_replies = {}
            for bm in b_after.legal_moves:
                b_next = b_after.copy(stack=False)
                b_next.push(bm)
                # Normalize FEN to "- - 0 1" as author does
                norm_fen = b_next.board_fen() + " w - - 0 1"
                i_replies[bm.uci()] = norm_fen

            if set(a_replies.keys()) != set(i_replies.keys()):
                black_reply_diffs.append(
                    {
                        "fen": fen,
                        "move": mr,
                        "author_replies": sorted(str(k) for k in a_replies.keys()),
                        "indep_replies": sorted(i_replies.keys()),
                    }
                )
                continue

            for b_uci, next_fen in i_replies.items():
                t_idx = a_replies[b_uci]
                assert t_idx is not None
                indep_nodes.add((next_fen, c.next_state))
                pair = (t_idx, next_fen, c.next_state)
                if pair not in visited_pairs:
                    visited_pairs.add(pair)
                    queue.append(pair)

    print(f"Total bisimulation state-pairs verified: {len(visited_pairs)}")
    print(f"Total distinct independent reachable (FEN, MethodState) nodes: {len(indep_nodes)}")
    print(f"Move or rule label differences across all reachable states: {len(move_or_rule_diffs)}")
    print(f"Black reply differences across all reachable states: {len(black_reply_diffs)}")

    # Also compare root L(s) values between our measurement_summary.json and author graph
    evaluator = kqk.select_candidates
    from measure_kqk import HarnessEvaluator

    ev = HarnessEvaluator(evaluator, max_white_moves=50)
    for fen, a_idx in author_roots.items():
        b = chess.Board(fen)
        wk, wq, bk = kqk.get_pieces(b)
        res = ev.evaluate_start(wk, wq, bk)
        a_val = author_nodes[a_idx]["value"]
        if res.longest_white_moves != a_val:
            root_value_diffs.append(
                {
                    "fen": fen,
                    "author_L": a_val,
                    "indep_L": res.longest_white_moves,
                }
            )

    print(f"Root L(s) value differences across all 144,508 starts: {len(root_value_diffs)}")

    summary = {
        "author_build_id": build_id,
        "author_method_name": method_name,
        "author_reachable_nodes": len(author_nodes),
        "independent_reachable_nodes": len(indep_nodes),
        "bisimulation_pairs_verified": len(visited_pairs),
        "move_or_rule_diffs_count": len(move_or_rule_diffs),
        "black_reply_diffs_count": len(black_reply_diffs),
        "root_value_diffs_count": len(root_value_diffs),
        "state_correspondence_counts": [
            {"author_memory": k[0], "indep_state_kind": k[1], "pair_count": v}
            for k, v in sorted(state_correspondence.items(), key=lambda x: -x[1])
        ],
    }
    out_path = workspace / "comparison_summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
