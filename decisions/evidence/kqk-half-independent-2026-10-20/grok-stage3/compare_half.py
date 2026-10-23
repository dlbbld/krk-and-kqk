"""Compare author KQK half-board graph edges with the frozen selector.

The author graph is the output of `kqk_daniel --half graph`. The selector is
imported and not modified. Equivalent play is the set of (move, base rule)
pairs. Phase-two prefixes and the Z5->Z6 label are representation only.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict, deque

import chess

sys.path.insert(0, r"C:\temp\grok-kqk-half-board")
from kqk_half_board import Memory, PositionError, select_moves

GRAPH = r"C:\temp\kqk-half-compare-work\author-half-graph.tsv"
OUT = r"C:\temp\kqk-half-compare-work\compare-summary.json"


def base_rule(label: str) -> str:
    token = label.split(" ", 1)[0]
    if "->" in token:
        return token.split("->")[-1]
    return token


def raw_token(label: str) -> str:
    return label.split(" ", 1)[0]


def load_graph(path: str):
    nodes: dict[int, dict] = {}
    parents: dict[int, list[int]] = defaultdict(list)
    order: list[int] = []
    source = ""
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            kind = parts[0]
            if kind == "source":
                source = parts[1]
            elif kind == "node":
                index = int(parts[1])
                nodes[index] = {
                    "root": parts[2] == "1",
                    "failed": parts[3] == "1",
                    "value": None if parts[4] == "-" else int(parts[4]),
                    "fen": parts[5],
                    "memory": parts[6],
                    "groups": {},
                }
                order.append(index)
            elif kind == "edge":
                index = int(parts[1])
                uci = parts[3]
                black = parts[4]
                target = None if parts[5] == "-" else int(parts[5])
                label = parts[6]
                key = (uci, base_rule(label))
                group = nodes[index]["groups"].setdefault(key, {"label": label, "black": {}})
                group["black"][black] = target
                if target is not None:
                    parents[target].append(index)
    return source, nodes, parents, order


def mem_tuple(memory: Memory) -> tuple:
    return (memory.next_rule, memory.direction, memory.corner)


def describe(board: chess.Board, memory: Memory):
    try:
        found = select_moves(board, memory)
    except PositionError as error:
        return None, str(error)
    pairs = []
    states = {}
    raws = {}
    for candidate in found:
        key = (candidate.uci, base_rule(candidate.rule))
        pairs.append(key)
        states[key] = candidate.state
        raws[key] = candidate.rule
    return {"pairs": sorted(set(pairs)), "states": states, "raws": raws, "error": None}, None


def main() -> None:
    source, nodes, _parents, order = load_graph(GRAPH)
    roots = [index for index in order if nodes[index]["root"]]
    root_values = [nodes[index]["value"] for index in roots]
    defined = [value for value in root_values if value is not None]
    print(
        f"author source {source} nodes {len(nodes)} roots {len(roots)} "
        f"valued {len(defined)} sum {sum(defined)} max {max(defined) if defined else None}",
        flush=True,
    )

    queue: deque[tuple[int, str | None, str | None, str | None, int]] = deque()
    pair_parents: list[list[int]] = []
    pair_is_root: list[bool] = []
    for index in roots:
        pair_id = len(pair_parents)
        pair_parents.append([])
        pair_is_root.append(True)
        queue.append((index, None, None, None, pair_id))
    seen: dict[tuple, int] = {}

    compared = 0
    move_mismatch = 0
    reply_mismatch = 0
    terminal_mismatch = 0
    selector_error = 0
    representation = 0
    label_nodes = defaultdict(int)
    author_ids_seen: set[int] = set()
    matched = 0
    examples: dict[str, list] = defaultdict(list)
    pair_hist: dict[str, int] = defaultdict(int)
    mismatch_pair_ids: list[int] = []

    while queue:
        author_id, nxt, direction, corner, pair_id = queue.popleft()
        key = (author_id, nxt, direction, corner)
        if key in seen:
            continue
        seen[key] = pair_id
        node = nodes[author_id]
        memory = Memory(next_rule=nxt, direction=direction, corner=corner)
        board = chess.Board(node["fen"])
        mine, error = describe(board, memory)
        compared += 1
        if compared % 50000 == 0:
            print(
                f"compared {compared} mismatches {move_mismatch} "
                f"replies {reply_mismatch} terminals {terminal_mismatch}",
                flush=True,
            )
        if mine is None:
            selector_error += 1
            if len(examples["selector_error"]) < 8:
                examples["selector_error"].append(
                    {"fen": node["fen"], "memory": mem_tuple(memory), "error": error}
                )
            continue
        author_pairs = sorted(node["groups"])
        author_ids_seen.add(author_id)
        if mine["pairs"] != author_pairs:
            move_mismatch += 1
            mismatch_pair_ids.append(pair_id)
            signature = (
                ",".join(f"{uci}:{rule}" for uci, rule in mine["pairs"])
                + " || "
                + ",".join(f"{uci}:{rule}" for uci, rule in author_pairs)
            )
            pair_hist[signature] += 1
            if len(examples["move_mismatch"]) < 12:
                examples["move_mismatch"].append(
                    {
                        "fen": node["fen"],
                        "author_memory": node["memory"],
                        "independent_memory": {
                            "next_rule": nxt,
                            "direction": direction,
                            "corner": corner,
                        },
                        "independent": [
                            {"uci": uci, "rule": mine["raws"][(uci, rule)], "base": rule}
                            for uci, rule in mine["pairs"]
                        ],
                        "author": [
                            {
                                "uci": uci,
                                "base": rule,
                                "label": node["groups"][(uci, rule)]["label"],
                            }
                            for uci, rule in author_pairs
                        ],
                    }
                )
        else:
            matched += 1
            kinds = set()
            for pair in mine["pairs"]:
                raw = mine["raws"][pair]
                if raw != pair[1]:
                    kinds.add(raw.split("->")[0] if raw.startswith(("S1", "S2", "S3", "Z5")) else raw)
            if kinds:
                representation += 1
                for kind in sorted(kinds):
                    label_nodes[kind] += 1

        shared = set(mine["pairs"]) & set(author_pairs)
        for uci, rule in shared:
            state = mine["states"][(uci, rule)]
            author_black = node["groups"][(uci, rule)]["black"]
            board.push(chess.Move.from_uci(uci))
            if board.is_checkmate() or board.is_stalemate():
                if author_black.keys() != {"-"}:
                    terminal_mismatch += 1
                    if len(examples["terminal_mismatch"]) < 8:
                        examples["terminal_mismatch"].append(
                            {
                                "fen": node["fen"],
                                "uci": uci,
                                "rule": rule,
                                "checkmate": board.is_checkmate(),
                                "stalemate": board.is_stalemate(),
                                "author_black": sorted(author_black),
                            }
                        )
                board.pop()
                continue
            replies = sorted(move.uci() for move in board.legal_moves)
            author_replies = sorted(key for key in author_black if key != "-")
            if replies != author_replies:
                reply_mismatch += 1
                if len(examples["reply_mismatch"]) < 8:
                    examples["reply_mismatch"].append(
                        {
                            "fen": node["fen"],
                            "uci": uci,
                            "rule": rule,
                            "independent_replies": replies,
                            "author_replies": author_replies,
                        }
                    )
            for reply in replies:
                target = author_black.get(reply, "missing")
                board.push(chess.Move.from_uci(reply))
                queen_alive = bool(board.pieces(chess.QUEEN, chess.WHITE))
                playable = queen_alive and board.is_valid() and board.turn == chess.WHITE
                if playable and isinstance(target, int):
                    child_key = (target, state.next_rule, state.direction, state.corner)
                    child_id = seen.get(child_key)
                    if child_id is None:
                        child_id = len(pair_parents)
                        pair_parents.append([])
                        pair_is_root.append(False)
                        queue.append(
                            (target, state.next_rule, state.direction, state.corner, child_id)
                        )
                    pair_parents[child_id].append(pair_id)
                elif playable != isinstance(target, int):
                    terminal_mismatch += 1
                    if len(examples["terminal_mismatch"]) < 8:
                        examples["terminal_mismatch"].append(
                            {
                                "fen": node["fen"],
                                "uci": uci,
                                "reply": reply,
                                "rule": rule,
                                "playable_after_reply": playable,
                                "author_target": target,
                                "child_fen": board.fen(),
                            }
                        )
                board.pop()
            board.pop()

    affected_roots = 0
    stack = list(mismatch_pair_ids)
    reached = set(mismatch_pair_ids)
    while stack:
        current = stack.pop()
        if pair_is_root[current]:
            affected_roots += 1
        for parent in pair_parents[current]:
            if parent not in reached:
                reached.add(parent)
                stack.append(parent)

    summary = {
        "author_build_id": source,
        "author_nodes": len(nodes),
        "author_roots": len(roots),
        "author_valued_roots": len(defined),
        "author_value_sum": sum(defined),
        "author_value_max": max(defined) if defined else None,
        "author_failed_roots": sum(1 for value in root_values if value is None),
        "paired_states": compared,
        "base_rule_matches": matched,
        "representation_labels": representation,
        "representation_kinds": dict(label_nodes),
        "author_nodes_visited": len(author_ids_seen),
        "move_mismatches": move_mismatch,
        "reply_mismatches": reply_mismatch,
        "terminal_mismatches": terminal_mismatch,
        "selector_errors": selector_error,
        "roots_reaching_a_move_mismatch": affected_roots,
        "examples": examples,
        "mismatch_signatures_top": sorted(pair_hist.items(), key=lambda item: -item[1])[:30],
    }
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    print(json.dumps({key: summary[key] for key in summary if key != "examples" and key != "mismatch_signatures_top"}, indent=2))
    print("signatures", len(pair_hist))
    for signature, count in summary["mismatch_signatures_top"][:15]:
        print(f"{count}\t{signature}")


if __name__ == "__main__":
    main()
