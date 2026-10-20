"""Exhaustive measurement of the frozen KQK cage-knight selector.

The selector is cage_knight.decide. This file does not rank or filter its
candidates and does not change the selector. Draw rules are applied here, to
the searched lines.

  python -u measure.py --controls-only
  python -u measure.py > measurement-v2.log 2>&1

The official run requires measure.sha256 to be the SHA-256 of this file,
written before the run and not stored inside this file.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time
import traceback
from collections import Counter
from datetime import datetime, timezone

import chess

from cage_knight import decide, initial_state

MATE = 0
FAIL = 1
GO = 2

# A white node reached after 50 completed white moves has halfmove clock 100.
# python-chess can_claim_fifty_moves is true there whenever a legal move exists.
# Mate on white move 50 is reached by 49 completed white moves and is allowed.
CLAIM_PRIOR_WHITE_MOVES = 50
INF = 10**9

# Frozen before this harness was written. The run recomputes and compares.
FROZEN_SHA256 = {
    "instructions": (
        r"C:\temp\kqk-cage-knight-review-2026-10-20\01-initial\instructions.md",
        "82b8ea6d6df616ab83e97eedf3a1f8a810569885e44a53a9b7e52cb788d934bb",
    ),
    "prompt": (
        r"C:\temp\kqk-cage-knight-review-2026-10-20\01-initial\prompt.md",
        "b48a2b9a9fbe33417e109fdea2c7a152aa708412e842fba28f0eb2987c19669a",
    ),
    "reading": (
        r"C:\temp\grok-kqk-cage-knight\reading.md",
        "b30cc6908df6256bf7c45247dbf9fe8ae62de7091f6a64388d490addbb70dc86",
    ),
    "selector": (
        r"C:\temp\grok-kqk-cage-knight\cage_knight.py",
        "9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6",
    ),
    "access": (
        r"C:\temp\grok-kqk-cage-knight\access.md",
        "9a9979a2c2a4f27e9597e6ec0302bbdeebd6d384cfe9dd58534e75a825b00d31",
    ),
    "measure-spec": (
        r"C:\temp\kqk-cage-knight-review-2026-10-20\02-measure.md",
        "2f1b076348c2ce68db6147ba36637c371d8a703e9a22209aa77b2b2409de2c77",
    ),
}

RECORDED_COMMAND = 'cmd /c "python -u measure.py > measurement-v4.log 2>&1"'
_SELECTOR_ERROR_PRINTED = False
QUEEN_PIECE = chess.Piece.from_symbol("Q")
WHITE_KING_PIECE = chess.Piece.from_symbol("K")
BLACK_KING_PIECE = chess.Piece.from_symbol("k")


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def chebyshev(a: int, b: int) -> int:
    return max(abs((a & 7) - (b & 7)), abs((a >> 3) - (b >> 3)))


def queen_attacks(queen: int, black: int, white: int) -> bool:
    """Queen attacks the black king, with the white king as the only blocker."""
    queen_file, queen_rank = queen & 7, queen >> 3
    black_file, black_rank = black & 7, black >> 3
    file_delta = black_file - queen_file
    rank_delta = black_rank - queen_rank
    if file_delta == 0 and rank_delta == 0:
        return False
    if file_delta != 0 and rank_delta != 0 and abs(file_delta) != abs(rank_delta):
        return False
    step_file = 0 if file_delta == 0 else (1 if file_delta > 0 else -1)
    step_rank = 0 if rank_delta == 0 else (1 if rank_delta > 0 else -1)
    file_i = queen_file + step_file
    rank_i = queen_rank + step_rank
    white_file, white_rank = white & 7, white >> 3
    while (file_i, rank_i) != (black_file, black_rank):
        if file_i == white_file and rank_i == white_rank:
            return False
        file_i += step_file
        rank_i += step_rank
    return True


def pack_placement(white_king: int, queen: int, black_king: int) -> int:
    return (white_king << 12) | (queen << 6) | black_king


def placement_parts(packed: int) -> tuple[int, int, int]:
    return (packed >> 12) & 63, (packed >> 6) & 63, packed & 63


def pack_move(from_sq: int, to_sq: int) -> int:
    if from_sq < 0:
        return -1
    return (from_sq << 6) | to_sq


def unpack_move(move_key: int) -> tuple[int, int]:
    if move_key < 0:
        return -1, -1
    return (move_key >> 6) & 63, move_key & 63


def move_uci(move_key: int) -> str:
    from_sq, to_sq = unpack_move(move_key)
    if from_sq < 0:
        return ""
    return chess.square_name(from_sq) + chess.square_name(to_sq)


def each_start_placement():
    """Legal WTM KQ vs K placements, derived without the selector.

    Distinct squares, Chebyshev distance between the kings at least 2, and the
    queen does not attack the black king through an otherwise empty line. That
    is the same condition as "Black is not in check" when White is to move,
    castling rights are absent and there is no en passant square.
    """
    for white_king in range(64):
        for black_king in range(64):
            if black_king == white_king or chebyshev(white_king, black_king) <= 1:
                continue
            for queen in range(64):
                if queen == white_king or queen == black_king:
                    continue
                if queen_attacks(queen, black_king, white_king):
                    continue
                yield pack_placement(white_king, queen, black_king)


def count_starts_library() -> tuple[int, int, list[str]]:
    valid = 0
    disagreements = 0
    examples: list[str] = []
    board = chess.Board(None)
    for white_king in range(64):
        if white_king % 16 == 0:
            print(f"library count white-king {white_king}", flush=True)
        for black_king in range(64):
            if black_king == white_king or chebyshev(white_king, black_king) <= 1:
                continue
            for queen in range(64):
                if queen == white_king or queen == black_king:
                    continue
                geometric = not queen_attacks(queen, black_king, white_king)
                board.clear()
                board.turn = chess.WHITE
                board.castling_rights = 0
                board.ep_square = None
                board.halfmove_clock = 0
                board.fullmove_number = 1
                board.set_piece_at(queen, QUEEN_PIECE)
                board.set_piece_at(white_king, WHITE_KING_PIECE)
                board.set_piece_at(black_king, BLACK_KING_PIECE)
                library_ok = board.is_valid()
                if library_ok:
                    valid += 1
                if library_ok != geometric:
                    disagreements += 1
                    if len(examples) < 8:
                        examples.append(board.fen())
    return valid, disagreements, examples


def fen_of(placement: int, side: int, halfmove: int = 0, fullmove: int = 1) -> str:
    white_king, queen, black_king = placement_parts(placement)
    board = chess.Board(None)
    board.set_piece_at(queen, QUEEN_PIECE)
    board.set_piece_at(white_king, WHITE_KING_PIECE)
    board.set_piece_at(black_king, BLACK_KING_PIECE)
    board.turn = chess.WHITE if side == 0 else chess.BLACK
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = halfmove
    board.fullmove_number = fullmove
    return board.fen()


def load_board(board: chess.Board, placement: int, side: int) -> None:
    white_king, queen, black_king = placement_parts(placement)
    board.clear()
    board.turn = chess.WHITE if side == 0 else chess.BLACK
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    board.set_piece_at(queen, QUEEN_PIECE)
    board.set_piece_at(white_king, WHITE_KING_PIECE)
    board.set_piece_at(black_king, BLACK_KING_PIECE)


class Graph:
    """Nodes are (side, placement, method state). Repetition ignores the state."""

    def __init__(self) -> None:
        self.state_text: list[str] = []
        self.state_of: dict[str, int] = {}
        self.rules: list[str] = []
        self.rule_of: dict[str, int] = {}
        self.node_of: dict[tuple[int, int, int], int] = {}
        self.rep: list[int] = []
        self.side: list[int] = []
        self.place: list[int] = []
        self.state: list[int] = []
        self.edges: list[list[tuple]] = []
        self.roots: list[int] = []

    def intern_state(self, state: dict | None) -> int:
        if state is None:
            state = initial_state()
        text = json.dumps(state, sort_keys=True)
        found = self.state_of.get(text)
        if found is not None:
            return found
        found = len(self.state_text)
        self.state_of[text] = found
        self.state_text.append(text)
        return found

    def intern_rule(self, name: str) -> int:
        found = self.rule_of.get(name)
        if found is not None:
            return found
        found = len(self.rules)
        self.rule_of[name] = found
        self.rules.append(name)
        return found

    def node(self, side: int, placement: int, state_id: int) -> int:
        key = (side, placement, state_id)
        found = self.node_of.get(key)
        if found is not None:
            return found
        found = len(self.rep)
        self.node_of[key] = found
        # side is part of the repetition key; method state is not.
        self.rep.append((side << 18) | placement)
        self.side.append(side)
        self.place.append(placement)
        self.state.append(state_id)
        self.edges.append([])
        return found


def build_graph(placements, progress: bool, expand_limit: int | None = None) -> tuple[Graph, dict]:
    graph = Graph()
    start_state = graph.intern_state(initial_state())
    pending: list[int] = []
    for placement in placements:
        root = graph.node(0, placement, start_state)
        graph.roots.append(root)
        pending.append(root)

    board = chess.Board(None)
    seen: set[int] = set()
    expanded = 0
    mate_edges = 0
    fail_edges = 0
    go_edges = 0
    truncated = False
    t0 = time.perf_counter()

    while pending:
        node = pending.pop()
        if node in seen:
            continue
        if expand_limit is not None and expanded >= expand_limit:
            truncated = True
            break
        seen.add(node)
        expanded += 1
        if progress and expanded % 20000 == 0:
            print(
                f"expanded {expanded} nodes {len(graph.rep)} pending {len(pending)} "
                f"elapsed {time.perf_counter() - t0:.1f}s",
                flush=True,
            )
        side = graph.side[node]
        load_board(board, graph.place[node], side)
        if side == 0:
            mate_edges, fail_edges, go_edges = _expand_white(
                graph, board, node, pending, seen, mate_edges, fail_edges, go_edges
            )
        else:
            mate_edges, fail_edges, go_edges = _expand_black(
                graph, board, node, pending, seen, mate_edges, fail_edges, go_edges
            )

    stats = {
        "expanded": expanded,
        "nodes": len(graph.rep),
        "roots": len(graph.roots),
        "states": len(graph.state_text),
        "mate_edges": mate_edges,
        "fail_edges": fail_edges,
        "go_edges": go_edges,
        "truncated": truncated,
        "pending": len(pending),
    }
    return graph, stats


def _expand_white(graph, board, node, pending, seen, mate_edges, fail_edges, go_edges):
    if board.is_checkmate():
        graph.edges[node].append((FAIL, "white-checkmated", -1, -1))
        return mate_edges, fail_edges + 1, go_edges
    if board.is_stalemate():
        graph.edges[node].append((FAIL, "stalemate", -1, -1))
        return mate_edges, fail_edges + 1, go_edges
    state = json.loads(graph.state_text[graph.state[node]])
    try:
        decision = decide(board, state)
    except Exception:
        global _SELECTOR_ERROR_PRINTED
        if not _SELECTOR_ERROR_PRINTED:
            traceback.print_exc()
            _SELECTOR_ERROR_PRINTED = True
        graph.edges[node].append((FAIL, "selector-error", -1, -1))
        return mate_edges, fail_edges + 1, go_edges
    if decision.status != "candidates" or not decision.candidates or decision.rule is None:
        reason = "missing-move"
        if decision.status == "terminal" and board.is_stalemate():
            reason = "stalemate"
        elif decision.status == "terminal" and board.is_checkmate():
            reason = "white-checkmated"
        elif decision.status == "error":
            reason = "selector-error"
        graph.edges[node].append((FAIL, reason, -1, -1))
        return mate_edges, fail_edges + 1, go_edges
    if decision.next_state is None:
        graph.edges[node].append((FAIL, "selector-error", -1, -1))
        return mate_edges, fail_edges + 1, go_edges
    rule_id = graph.intern_rule(decision.rule)
    next_state = graph.intern_state(decision.next_state)
    for candidate in decision.candidates:
        move = candidate.move
        if not board.is_legal(move):
            graph.edges[node].append((FAIL, "illegal-move", pack_move(move.from_square, move.to_square), rule_id))
            fail_edges += 1
            continue
        board.push(move)
        move_key = pack_move(move.from_square, move.to_square)
        legal = list(board.legal_moves)
        if not legal:
            if board.is_check():
                graph.edges[node].append((MATE, None, move_key, rule_id))
                mate_edges += 1
            else:
                graph.edges[node].append((FAIL, "stalemate", move_key, rule_id))
                fail_edges += 1
            board.pop()
            continue
        queen_squares = board.pieces(chess.QUEEN, chess.WHITE)
        if not queen_squares:
            graph.edges[node].append((FAIL, "queen-loss", move_key, rule_id))
            fail_edges += 1
            board.pop()
            continue
        # Placement after the move. The queen square is read from the pushed board.
        white_king = board.king(chess.WHITE)
        black_king = board.king(chess.BLACK)
        queen_now = next(iter(queen_squares))
        child = graph.node(1, pack_placement(white_king, queen_now, black_king), next_state)
        graph.edges[node].append((GO, child, move_key, rule_id))
        go_edges += 1
        if child not in seen:
            pending.append(child)
        board.pop()
    return mate_edges, fail_edges, go_edges


def _expand_black(graph, board, node, pending, seen, mate_edges, fail_edges, go_edges):
    next_state = graph.state[node]
    legal = list(board.legal_moves)
    if not legal:
        reason = "white-checkmated" if board.is_check() else "stalemate"
        graph.edges[node].append((FAIL, reason, -1, -1))
        return mate_edges, fail_edges + 1, go_edges
    for move in legal:
        board.push(move)
        move_key = pack_move(move.from_square, move.to_square)
        queen_squares = board.pieces(chess.QUEEN, chess.WHITE)
        if not queen_squares:
            graph.edges[node].append((FAIL, "queen-loss", move_key, -1))
            fail_edges += 1
            board.pop()
            continue
        reply = list(board.legal_moves)
        if not reply:
            reason = "white-checkmated" if board.is_check() else "stalemate"
            graph.edges[node].append((FAIL, reason, move_key, -1))
            fail_edges += 1
            board.pop()
            continue
        white_king = board.king(chess.WHITE)
        black_king = board.king(chess.BLACK)
        queen_now = next(iter(queen_squares))
        child = graph.node(0, pack_placement(white_king, queen_now, black_king), next_state)
        graph.edges[node].append((GO, child, move_key, -1))
        go_edges += 1
        if child not in seen:
            pending.append(child)
        board.pop()
    return mate_edges, fail_edges, go_edges


def _edge_move(edge: tuple) -> int:
    return edge[2]


def _edge_rule(edge: tuple) -> int:
    return edge[3] if len(edge) > 3 else -1


def evaluate_graph(rep_keys: list, edges: list[list[tuple]], roots: list[int], weights: list[int]) -> dict:
    """Universal success, longest white-move mate, cycles, fifty-move, threefold.

    weights[node] is 1 when a move from that node counts as a White move, else 0.
    Repetition keys do not include method memory. A second visit of a key is not
    a draw. A third visit on a simple path is a claimable threefold. A cycle is
    non-terminating; one extra lap makes a third visit of the repeated board.
    """
    node_count = len(rep_keys)
    root_lookup = set(roots)
    color = [0] * node_count
    ok = [False] * node_count
    maxlen = [-1] * node_count
    arrival = [-1] * node_count
    arrival_choice = [-1] * node_count
    reasons: dict[int, set[str]] = {}
    best: list[tuple | None] = [None] * node_count
    came_from: list[tuple | None] = [None] * node_count
    finish_order: list[int] = []
    back_edges: set[tuple[int, int]] = set()
    gray_stack: list[int] = []
    cycle_example: dict | None = None
    fail_examples: dict[str, dict] = {}

    def add_reason(node: int, reason: str) -> None:
        found = reasons.get(node)
        if found is None:
            reasons[node] = {reason}
        else:
            found.add(reason)

    def has_reason(node: int, reason: str) -> bool:
        found = reasons.get(node)
        return found is not None and reason in found

    def snapshot(node: int, reason: str, extra_edge: tuple | None = None) -> None:
        if reason in fail_examples:
            return
        chain = []
        cursor: int | None = node
        guard = 0
        while cursor is not None and guard <= node_count:
            chain.append(cursor)
            previous = came_from[cursor]
            cursor = None if previous is None else previous[0]
            guard += 1
        chain.reverse()
        fail_examples[reason] = {"nodes": chain, "edge": extra_edge, "at": node}

    stack: list[tuple[int, int]] = [(root, 0) for root in reversed(roots)]
    while stack:
        node, phase = stack.pop()
        if phase == 0:
            if color[node] != 0:
                continue
            color[node] = 1
            gray_stack.append(node)
            stack.append((node, 1))
            for edge in edges[node]:
                if edge[0] != GO:
                    continue
                child = edge[1]
                if color[child] == 0:
                    if child not in root_lookup and came_from[child] is None:
                        came_from[child] = (node, edge)
                    stack.append((child, 0))
                elif color[child] == 1:
                    back_edges.add((node, child))
                    add_reason(node, "non-terminating")
                    if cycle_example is None:
                        index = gray_stack.index(child)
                        cycle_example = {
                            "cycle": list(gray_stack[index:]) + [child],
                            "prefix": list(gray_stack[:index]),
                            "from": node,
                        }
        else:
            gray_stack.pop()
            if color[node] == 2:
                continue
            weight = weights[node]
            all_ok = not has_reason(node, "non-terminating")
            best_len = -1
            best_key = None
            best_edge = None
            arrival_best = 0 if weight >= 1 else -1
            choice = -1
            unbounded = has_reason(node, "non-terminating")
            if not edges[node]:
                all_ok = False
                add_reason(node, "missing-move")
                snapshot(node, "missing-move")
            for edge in edges[node]:
                kind = edge[0]
                move_key = _edge_move(edge)
                if kind == FAIL:
                    all_ok = False
                    add_reason(node, edge[1])
                    snapshot(node, edge[1], edge)
                elif kind == MATE:
                    length = weight
                    if length > best_len or (length == best_len and (best_key is None or move_key < best_key)):
                        best_len = length
                        best_key = move_key
                        best_edge = edge
                else:
                    child = edge[1]
                    if (node, child) in back_edges or color[child] != 2:
                        all_ok = False
                        unbounded = True
                        add_reason(node, "non-terminating")
                        snapshot(node, "non-terminating", edge)
                        continue
                    child_arrival = arrival[child]
                    if child_arrival >= INF:
                        unbounded = True
                        arrival_best = INF
                        choice = child
                    elif child_arrival >= 0:
                        candidate = weight + child_arrival
                        if candidate > arrival_best:
                            arrival_best = candidate
                            choice = child
                    if not ok[child]:
                        all_ok = False
                        child_reasons = reasons.get(child)
                        if child_reasons:
                            bucket = reasons.get(node)
                            if bucket is None:
                                reasons[node] = set(child_reasons)
                            else:
                                bucket.update(child_reasons)
                    else:
                        length = weight + maxlen[child]
                        if length > best_len or (length == best_len and (best_key is None or move_key < best_key)):
                            best_len = length
                            best_key = move_key
                            best_edge = edge
            if unbounded:
                arrival_best = INF
            ok[node] = all_ok and best_len >= 1
            maxlen[node] = best_len if ok[node] else -1
            arrival[node] = arrival_best
            arrival_choice[node] = choice
            best[node] = best_edge
            if not ok[node]:
                for reason in list(reasons.get(node, ())):
                    snapshot(node, reason)
            color[node] = 2
            finish_order.append(node)

    def reason_list(node: int) -> list[str]:
        found = reasons.get(node)
        return sorted(found) if found else []

    for root in roots:
        if arrival[root] >= CLAIM_PRIOR_WHITE_MOVES:
            add_reason(root, "fifty-move")
            if ok[root]:
                ok[root] = False
                maxlen[root] = -1
            snapshot(root, "fifty-move")

    forward: list[list[int]] = [[] for _ in range(node_count)]
    indegree = [0] * node_count
    for parent, node_edges in enumerate(edges):
        for edge in node_edges:
            if edge[0] == GO and (parent, edge[1]) not in back_edges:
                forward[parent].append(edge[1])
                indegree[edge[1]] += 1

    hot_counts = Counter(rep_keys)
    hot_keys = {key for key, count in hot_counts.items() if count >= 3}
    hot_index = {key: index for index, key in enumerate(hot_keys)}
    index_to_key = {index: key for key, index in hot_index.items()}
    repetition_complete = True
    threefold_roots: list[int] = []
    threefold_key = None
    threefold_root = None

    if hot_keys:
        print(f"repetition keys with 3 or more nodes: {len(hot_keys)}", flush=True)
        # Each signature is the max count, on one simple path, of every hot key
        # reachable from that node. Identical signatures are stored once.
        # Counts are capped at 3. A single-child node reuses its child's id.
        signatures: list[tuple] = [()]
        signature_ids: dict[tuple, int] = {(): 0}
        node_sig = [0] * node_count

        def intern(pairs: tuple) -> int:
            found = signature_ids.get(pairs)
            if found is not None:
                return found
            found = len(signatures)
            signatures.append(pairs)
            signature_ids[pairs] = found
            return found

        for step, node in enumerate(finish_order):
            kids = forward[node]
            own = hot_index.get(rep_keys[node])
            if len(kids) == 1 and own is None:
                node_sig[node] = node_sig[kids[0]]
            else:
                if not kids:
                    merged = {}
                elif len(kids) == 1:
                    merged = dict(signatures[node_sig[kids[0]]])
                else:
                    merged = {}
                    for child in kids:
                        for key, value in signatures[node_sig[child]]:
                            if value > merged.get(key, 0):
                                merged[key] = value
                if own is not None:
                    merged[own] = min(3, 1 + merged.get(own, 0))
                node_sig[node] = intern(tuple(sorted(merged.items()))) if merged else 0
            if step % 50000 == 0:
                print(f"repetition dp nodes {step} signatures {len(signatures)}", flush=True)
            if len(signatures) > 3000000:
                repetition_complete = False
                print("repetition signatures exceeded the memory guard", flush=True)
                break
        print(f"repetition signatures {len(signatures)}", flush=True)
        if repetition_complete:
            for root in roots:
                hit = None
                for index, value in signatures[node_sig[root]]:
                    if value >= 3:
                        hit = index
                        break
                if hit is None:
                    continue
                threefold_roots.append(root)
                if threefold_key is None:
                    threefold_key = index_to_key[hit]
                    threefold_root = root
                add_reason(root, "threefold")
                if ok[root]:
                    ok[root] = False
                    maxlen[root] = -1
                snapshot(root, "threefold")
        else:
            threefold_roots = []
            threefold_key = None
            threefold_root = None

    if cycle_example is not None:
        cycle_nodes = cycle_example["cycle"]
        body = cycle_nodes[:-1]
        prefix = cycle_example["prefix"]
        third = list(prefix) + list(body) + list(body) + [body[0]]
        counts = Counter(rep_keys[item] for item in third)
        cycle_example["second_visit_is_not_enough"] = True
        cycle_example["third_path_counts"] = {
            str(key): count for key, count in counts.items() if count >= 3
        }
        # Any directed cycle of reversible moves can be lapped until the
        # repeated board is the third occurrence. Roots that reach a cycle
        # already carry non-terminating.
        if cycle_example["third_path_counts"]:
            for root in roots:
                if has_reason(root, "non-terminating"):
                    add_reason(root, "threefold")
                    if ok[root]:
                        ok[root] = False
                        maxlen[root] = -1

    root_results = [
        {
            "root": root,
            "ok": ok[root],
            "length": maxlen[root] if ok[root] else None,
            "reasons": reason_list(root),
            "arrival": arrival[root],
        }
        for root in roots
    ]
    return {
        "roots": root_results,
        "best": best,
        "ok": ok,
        "maxlen": maxlen,
        "arrival": arrival,
        "arrival_choice": arrival_choice,
        "reasons": reasons,
        "fail_examples": fail_examples,
        "cycle_example": cycle_example,
        "back_edges": len(back_edges),
        "hot_keys": len(hot_keys),
        "threefold_roots": threefold_roots,
        "threefold_key": threefold_key,
        "threefold_root": threefold_root,
        "came_from": came_from,
        "finish_order": finish_order,
        "forward": forward,
        "repetition_complete": repetition_complete,
        "max_multiplicity": max(hot_counts.values()) if hot_counts else 0,
    }


def find_go(edges: list[list[tuple]], source: int, target: int) -> tuple | None:
    for edge in edges[source]:
        if edge[0] == GO and edge[1] == target:
            return edge
    return None


def moves_along(graph: Graph, nodes: list[int], final_edge: tuple | None = None) -> list[dict]:
    moves: list[dict] = []
    for source, target in zip(nodes, nodes[1:]):
        edge = find_go(graph.edges, source, target)
        if edge is None:
            break
        _append_edge_move(graph, moves, source, edge)
    if final_edge is not None and nodes:
        _append_edge_move(graph, moves, nodes[-1], final_edge)
    for item in moves:
        item.pop("pending_black_node", None)
    return moves


def _append_edge_move(graph: Graph, moves: list[dict], node: int, edge: tuple) -> None:
    uci = move_uci(_edge_move(edge))
    rule_id = _edge_rule(edge)
    rule_name = graph.rules[rule_id] if 0 <= rule_id < len(graph.rules) else None
    if graph.side[node] == 0:
        moves.append({"rule": rule_name, "white": uci, "black": None, "kind": edge[0], "reason": edge[1] if edge[0] == FAIL else None})
    elif moves:
        moves[-1]["black"] = uci
        moves[-1]["black_kind"] = edge[0]
        if edge[0] == FAIL:
            moves[-1]["reason"] = edge[1]


def walk_best(graph: Graph, best: list, root: int) -> list[dict]:
    moves: list[dict] = []
    node = root
    seen: set[int] = set()
    while node not in seen:
        seen.add(node)
        edge = best[node]
        if edge is None:
            break
        _append_edge_move(graph, moves, node, edge)
        if edge[0] == MATE:
            break
        if edge[0] != GO:
            break
        node = edge[1]
    for item in moves:
        item.pop("pending_black_node", None)
    return moves


def pgn_of(fen: str, moves: list[dict]) -> str:
    board = chess.Board(fen)
    parts = ['[SetUp "1"]', f'[FEN "{fen}"]', ""]
    san_bits = []
    number = 1
    for item in moves:
        white = item.get("white") or ""
        if not white:
            continue
        move = chess.Move.from_uci(white)
        san = board.san(move)
        rule = item.get("rule") or "?"
        board.push(move)
        black = item.get("black") or ""
        if black:
            black_move = chess.Move.from_uci(black)
            black_san = board.san(black_move)
            board.push(black_move)
            san_bits.append(f"{number}. {san} {{{rule}}} {black_san}")
        else:
            san_bits.append(f"{number}. {san} {{{rule}}}")
        number += 1
    parts.append(" ".join(san_bits))
    return "\n".join(parts)


def replay_selector(fen: str, moves: list[dict], expect_mate: bool) -> None:
    board = chess.Board(fen)
    state = initial_state()
    for item in moves:
        decision = decide(board, state)
        white = item.get("white") or ""
        if decision.status != "candidates" or decision.rule != item.get("rule"):
            raise AssertionError(f"replay rule {decision.rule} != {item.get('rule')} at {board.fen()}")
        chosen = chess.Move.from_uci(white)
        if chosen not in {candidate.move for candidate in decision.candidates}:
            raise AssertionError(f"replay move {white} is not a candidate at {board.fen()}")
        board.push(chosen)
        black = item.get("black") or ""
        if black:
            reply = chess.Move.from_uci(black)
            if reply not in board.legal_moves:
                raise AssertionError(f"replay black move {black} is illegal at {board.fen()}")
            board.push(reply)
            state = decision.next_state
        elif expect_mate:
            if not board.is_checkmate():
                raise AssertionError(f"replay expected checkmate at {board.fen()}")
        elif item.get("reason") == "stalemate":
            if not board.is_stalemate():
                raise AssertionError(f"replay expected stalemate at {board.fen()}")


def witness_threefold(evaluated: dict, rep_keys: list, root: int) -> list[int] | None:
    """One simple path from root on which threefold_key occurs three times."""
    target = evaluated.get("threefold_key")
    if target is None:
        return None
    finish_order = evaluated["finish_order"]
    forward = evaluated["forward"]
    down = [0] * len(rep_keys)
    choice = [-1] * len(rep_keys)
    for node in finish_order:
        best = 0
        pick = -1
        for child in forward[node]:
            value = down[child]
            if value > best:
                best = value
                pick = child
        if rep_keys[node] == target:
            best = min(3, best + 1)
        down[node] = best
        choice[node] = pick
    if down[root] < 3:
        return None
    path = []
    node = root
    seen: set[int] = set()
    seen_key = 0
    while node not in seen and node >= 0:
        path.append(node)
        if rep_keys[node] == target:
            seen_key += 1
            if seen_key >= 3:
                return path
        seen.add(node)
        node = choice[node]
    return None


def witness_fifty(evaluated: dict, weights: list[int], root: int) -> list[int]:
    choice = evaluated["arrival_choice"]
    path = [root]
    depth = 0
    node = root
    seen = {root}
    guard = 0
    while guard < 10000:
        guard += 1
        if weights[node] >= 1 and depth >= CLAIM_PRIOR_WHITE_MOVES:
            break
        child = choice[node]
        if child < 0 or child in seen:
            break
        depth += weights[node]
        node = child
        path.append(node)
        seen.add(node)
    return path


def position_record(graph: Graph, node: int, halfmove: int) -> dict:
    fullmove = halfmove // 2 + 1
    return {
        "node": node,
        "side": "white" if graph.side[node] == 0 else "black",
        "fen": fen_of(graph.place[node], graph.side[node], halfmove, fullmove),
        "state": json.loads(graph.state_text[graph.state[node]]),
    }


def halfmoves_along(graph: Graph, nodes: list[int]) -> list[int]:
    clocks = [0]
    clock = 0
    for node in nodes[:-1]:
        clock += 1
        clocks.append(clock)
    return clocks


def render_markdown(summary: dict) -> str:
    table = summary["table"]
    lines = [
        "# Measurement of the frozen KQK cage-knight selector",
        "",
        f"Command: `{summary['command']}`",
        f"Working directory: `{summary['workdir']}`",
        f"Started: {summary['started']}",
        f"Ended: {summary['ended']}",
        f"Exit status: {summary['exit_status']}",
        f"Elapsed seconds: {summary['elapsed_sec']}",
        "",
        "## Identities",
        "",
        "SHA-256, lowercase hex. The harness identity was recorded in `measure.sha256` before this run and checked against this file at startup.",
        "",
    ]
    for name, digest in summary["hashes"].items():
        lines.append(f"- {name}: `{digest}`")
    lines.extend([
        "",
        "## Starts",
        "",
        "A start is a legal position with exactly one white king, one white queen and one black king, White to move, halfmove clock 0, no castling rights and no en passant square.",
        "",
        "Geometric count, independent of python-chess and of the selector: three distinct squares, Chebyshev distance between the kings at least 2, and the queen does not attack the black king with the white king as the only possible blocker.",
        "",
        f"Geometric starts: {summary['geometric']}",
        f"python-chess `is_valid` starts: {summary['library']}",
        f"Disagreements: {summary['disagreements']}",
        "",
        "The selector was `cage_knight.decide` with the state it returned. Every candidate and every legal Black reply was expanded. UCI order was not used as a preference.",
        "",
        "## Result",
        "",
        "| Indicator | Result |",
        "| --- | --- |",
        f"| Legal starting positions examined | {table['examined']} |",
        f"| Starts that mate under every choice and reply | {table['universal']} |",
        f"| Maximum L(s) across all starts | {table['maximum']} |",
        f"| Mean L(s), weighting each starting position once | {table['mean']} |",
        f"| Failure types and number of affected starts | {table['failures']} |",
        f"| Exhaustive run and draw checks complete? | {table['complete']} |",
        "",
        summary["prose"],
        "",
        "## Draw checks",
        "",
        "Repetition is the piece placement plus the side to move. It matches python-chess `_transposition_key` for this material because castling rights stay empty and there is no en passant square. Method memory is not part of the key, so the same board with different method states still counts. Both sides are nodes in the graph, so both turns are checked.",
        "",
        "A second occurrence of a board on a simple path is not a failure. Arriving at the third occurrence is a failure, including when the only instructed move would be checkmate, because the draw can be claimed before that move. This matches `Board.is_repetition(3)` at the arrived position. A directed cycle is non-terminating. The edge that closes it is the second visit of the repeated node; one further lap is the third visit, so the same starts are also threefold and, because the moves are reversible, fifty-move.",
        "",
        "The fifty-move test uses the structural length from a clock of 0. Every move in this endgame is a non-capture and a non-pawn move until the queen is lost, and queen loss stops that branch. Mate on White's 50th move is a success. A line on which some White node is reached after 50 completed White moves has clock 100 with White to move; `can_claim_fifty_moves` is then true if White has a legal move. That includes a pure mate in 51, because the claim is available before the mating move. Categories overlap and are not added into a total.",
        "",
        f"Repetition check completed: {summary['repetition_checked']}",
        f"Fifty-move check completed: {summary['fifty_checked']}",
        f"Back edges: {summary['back_edges']}",
        f"Repetition keys with three or more distinct nodes: {summary['hot_keys']}",
        f"Maximum number of nodes sharing one repetition key: {summary['max_multiplicity']}",
        "",
        "## Line",
        "",
        summary["line_section"],
        "",
        "## Not tested",
        "",
        summary["untested"],
        "",
        "## Artifacts",
        "",
        "- `measure.py`: harness whose SHA-256 is the identity above.",
        "- `measure.sha256`: that digest, written before the run.",
        "- `measurement-v4.log`: original stdout and stderr of this run.",
        "- Harness v3, SHA-256 `4968aec13a4761aa3f8de6e577b056497bb147f271fde53019e1626c260db030`, wrote `measurement-v3.log`, `measurement-v3.md` and `measurement-summary-v3.json`, and exited 0. Its length aggregate is the histogram in that summary. The PGN it printed is the longest line of the smallest placement, 20 white moves, not a start whose L(s) is the maximum. Preserved as `measure-v3.py` and `measure-v3.sha256`.",
        "- Harness v1, SHA-256 `e53db50285dc3fbc525a1b216959cecb3e00892761649248866d820093ac5758`, wrote `measurement-v1.log` and exited 1 before the search. Its recorded digest of `access.md` contained an extra `e`. The file on disk was unchanged. That run examined no positions. Preserved as `measure-v1.py` and `measure-v1.sha256`.",
        "- Harness v2, SHA-256 `632a5699e00255194260bbdbef117c1b8e5b65c2135e683e0b9dd5213d169ad4`, wrote `measurement-v2.log`, `measurement-v2.md` and `measurement-summary-v2.json`. The graph and the fifty-move pass finished. The repetition pass stopped at its memory guard, so v2 left the all-start maximum and mean undefined and exited 2. Preserved as `measure-v2.py` and `measure-v2.sha256`.",
        "- `measurement-summary.json`: aggregates from this run. The game graph was not serialized.",
        "- Per-start rows were not written. The indicators were computed from the full root set in this process.",
        "",
    ])
    return "\n".join(lines)


def write_outputs(summary: dict) -> None:
    payload = dict(summary)
    with open("measurement-summary.json", "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    with open("measurement.md", "w", encoding="utf-8") as handle:
        handle.write(render_markdown(summary))
        if not summary["markdown_ends_with_newline"]:
            handle.write("\n")


def check_frozen_inputs() -> dict[str, str]:
    found = {}
    for name, (path, expected) in FROZEN_SHA256.items():
        actual = sha256_file(path)
        if actual != expected:
            raise SystemExit(f"frozen hash mismatch for {name}: {actual} != {expected}")
        found[name] = actual
    return found


def require_harness_hash() -> str:
    actual = sha256_file(os.path.abspath(__file__))
    path = "measure.sha256"
    if not os.path.exists(path):
        raise SystemExit("measure.sha256 is missing; the harness is not frozen")
    recorded = open(path, encoding="utf-8").read().strip().split()[0].lower()
    if recorded != actual:
        raise SystemExit(f"harness hash mismatch recorded {recorded} actual {actual}")
    return actual


def run_controls() -> None:
    def assert_true(condition: bool, message: str) -> None:
        if not condition:
            raise AssertionError(message)

    def weights_of(count: int) -> list[int]:
        return [1] * count

    rep = [("A", 0), ("B", 0), ("A", 1)]
    edges = [[(GO, 1, (1,), 0)], [(GO, 2, (2,), 0)], [(MATE, None, (3,), 0)]]
    result = evaluate_graph(rep, edges, [0], weights_of(3))
    assert_true(result["roots"][0]["ok"] and result["roots"][0]["length"] == 3, "control success length")
    assert_true("threefold" not in result["roots"][0]["reasons"], "second visit is not threefold")

    rep = [("S", 0)]
    edges = [[(MATE, None, (1,), 0), (FAIL, "stalemate", (2,), 0)]]
    result = evaluate_graph(rep, edges, [0], [1])
    assert_true(not result["roots"][0]["ok"], "failing choice is not hidden")
    assert_true(result["roots"][0]["reasons"] == ["stalemate"], "stalemate reason")

    rep = [("P", 0), ("Q", 0)]
    edges = [[(GO, 1, (1,), 0)], [(GO, 0, (2,), 0)]]
    result = evaluate_graph(rep, edges, [0], [1, 1])
    assert_true(not result["roots"][0]["ok"], "cycle is not success")
    assert_true("non-terminating" in result["roots"][0]["reasons"], "cycle reason")
    assert_true("threefold" in result["roots"][0]["reasons"], "unrolled cycle is threefold")
    assert_true("fifty-move" in result["roots"][0]["reasons"], "cycle is also fifty-move")
    assert_true(result["cycle_example"] is not None and result["cycle_example"]["third_path_counts"], "third lap counted")
    second = result["cycle_example"]["prefix"] + result["cycle_example"]["cycle"]
    second_counts = Counter(rep[item] for item in second)
    assert_true(max(second_counts.values()) == 2, "closing the cycle is the second visit")

    rep = [("K",), ("Z",), ("K",), ("Y",), ("K",)]
    edges = [[(GO, index + 1, (index,), 0)] for index in range(4)] + [[(MATE, None, (5,), 0)]]
    result = evaluate_graph(rep, edges, [0], weights_of(5))
    assert_true(not result["roots"][0]["ok"] and "threefold" in result["roots"][0]["reasons"], "third visit fails")

    rep = [("K",), ("Z",), ("K",)]
    edges = [[(GO, 1, (1,), 0)], [(GO, 2, (2,), 0)], [(MATE, None, (3,), 0)]]
    result = evaluate_graph(rep, edges, [0], weights_of(3))
    assert_true(result["roots"][0]["ok"] and result["roots"][0]["length"] == 3, "two visits may mate")
    assert_true("threefold" not in result["roots"][0]["reasons"], "two visits are not claimable")

    rep = [("W0",), ("B",), ("W1",), ("B",), ("W2",), ("B",)]
    edges = [[(GO, index + 1, (index,), 0)] for index in range(5)] + [[(MATE, None, (6,), 0)]]
    result = evaluate_graph(rep, edges, [0], weights_of(6))
    assert_true(not result["roots"][0]["ok"] and "threefold" in result["roots"][0]["reasons"], "black-turn threefold")

    def chain(length: int) -> tuple[list, list, list]:
        keys = [("C", index) for index in range(length)]
        chain_edges: list[list[tuple]] = [[] for _ in range(length)]
        for index in range(length - 1):
            chain_edges[index] = [(GO, index + 1, (index,), 0)]
        chain_edges[-1] = [(MATE, None, (length,), 0)]
        return keys, chain_edges, weights_of(length)

    keys, chain_edges, chain_weights = chain(50)
    result = evaluate_graph(keys, chain_edges, [0], chain_weights)
    assert_true(result["roots"][0]["ok"] and result["roots"][0]["length"] == 50, "50 white moves may mate")
    assert_true("fifty-move" not in result["roots"][0]["reasons"], "50 does not claim")
    keys, chain_edges, chain_weights = chain(51)
    result = evaluate_graph(keys, chain_edges, [0], chain_weights)
    assert_true(not result["roots"][0]["ok"] and "fifty-move" in result["roots"][0]["reasons"], "51st white move is fifty-move")

    def alternating(white_moves: int) -> tuple[list, list, list]:
        count = 2 * white_moves - 1
        keys = [("P", index) for index in range(count)]
        alt_edges: list[list[tuple]] = [[] for _ in range(count)]
        alt_weights = []
        for index in range(count):
            alt_weights.append(1 if index % 2 == 0 else 0)
            if index == count - 1:
                alt_edges[index] = [(MATE, None, (index,), 0)]
            else:
                alt_edges[index] = [(GO, index + 1, (index,), 0)]
        return keys, alt_edges, alt_weights

    keys, alt_edges, alt_weights = alternating(50)
    result = evaluate_graph(keys, alt_edges, [0], alt_weights)
    assert_true(result["roots"][0]["ok"] and result["roots"][0]["length"] == 50, "alternating 50 mates")
    assert_true(result["roots"][0]["arrival"] == 49, "alternating 50 arrives at move 50")
    keys, alt_edges, alt_weights = alternating(51)
    result = evaluate_graph(keys, alt_edges, [0], alt_weights)
    assert_true(not result["roots"][0]["ok"] and "fifty-move" in result["roots"][0]["reasons"], "alternating 51 claims")
    assert_true(result["roots"][0]["length"] is None, "claimed line has no success length")

    board = chess.Board(None)
    board.set_piece_at(chess.E1, WHITE_KING_PIECE)
    board.set_piece_at(chess.H1, QUEEN_PIECE)
    board.set_piece_at(chess.E8, BLACK_KING_PIECE)
    board.turn = chess.WHITE
    board.halfmove_clock = 98
    assert_true(not board.can_claim_fifty_moves(), "clock 98 is not yet a fifty-move claim")
    quiet = chess.Move.from_uci("h1h2")
    assert_true(quiet in board.legal_moves, "quiet queen step")
    board.push(quiet)
    assert_true(board.halfmove_clock == 99 and board.can_claim_fifty_moves(), "clock 99 can claim")
    board.pop()
    mate_board = chess.Board("k1K5/8/8/8/8/8/8/1Q6 w - - 98 50")
    found_mate = False
    for move in mate_board.legal_moves:
        trial = mate_board.copy(stack=False)
        trial.push(move)
        if trial.is_checkmate():
            found_mate = True
            assert_true(not trial.can_claim_fifty_moves(), "checkmate ends before a fifty-move claim")
            break
    assert_true(found_mate, "control position has a mate")

    repeat = chess.Board(None)
    repeat.set_piece_at(chess.E1, WHITE_KING_PIECE)
    repeat.set_piece_at(chess.H1, QUEEN_PIECE)
    repeat.set_piece_at(chess.E8, BLACK_KING_PIECE)
    repeat.turn = chess.WHITE
    start_key = repeat._transposition_key()
    for uci in ("h1h2", "e8e7", "h2h1", "e7e8"):
        repeat.push(chess.Move.from_uci(uci))
    assert_true(repeat._transposition_key() == start_key, "board returned")
    assert_true(not repeat.is_repetition(3) and not repeat.can_claim_threefold_repetition(), "second occurrence is not claimable")
    for uci in ("h1h2", "e8e7", "h2h1", "e7e8"):
        repeat.push(chess.Move.from_uci(uci))
    assert_true(repeat.is_repetition(3) and repeat.can_claim_threefold_repetition(), "third occurrence is claimable")

    graph = Graph()
    state_a = graph.intern_state({"mode": "start", "phase": None, "rule": None, "finishing": None, "deferred": None})
    state_b = graph.intern_state({"mode": "proceed", "phase": 2, "rule": None, "finishing": None, "deferred": None})
    placement = pack_placement(chess.E1, chess.H1, chess.E8)
    node_a = graph.node(0, placement, state_a)
    node_b = graph.node(0, placement, state_b)
    assert_true(node_a != node_b, "method state is part of the node")
    assert_true(graph.rep[node_a] == graph.rep[node_b], "method state is not part of the repetition key")
    black_node = graph.node(1, placement, state_a)
    assert_true(graph.rep[black_node] != graph.rep[node_a], "turn is part of the repetition key")

    rng = random.Random(20261020)
    sample_board = chess.Board(None)
    checked = 0
    while checked < 3000:
        white_king = rng.randrange(64)
        black_king = rng.randrange(64)
        queen = rng.randrange(64)
        if len({white_king, black_king, queen}) < 3 or chebyshev(white_king, black_king) <= 1:
            continue
        geometric = not queen_attacks(queen, black_king, white_king)
        sample_board.clear()
        sample_board.turn = chess.WHITE
        sample_board.castling_rights = 0
        sample_board.ep_square = None
        sample_board.set_piece_at(queen, QUEEN_PIECE)
        sample_board.set_piece_at(white_king, WHITE_KING_PIECE)
        sample_board.set_piece_at(black_king, BLACK_KING_PIECE)
        if sample_board.is_valid() != geometric:
            raise AssertionError(sample_board.fen())
        checked += 1

    mate_graph, mate_stats = build_graph([pack_placement(chess.C7, chess.B5, chess.A8)], progress=False, expand_limit=30)
    assert_true(not mate_stats["truncated"] and mate_stats["nodes"] <= 4, "mate wiring stayed small")
    mate_weights = [1 if side == 0 else 0 for side in mate_graph.side]
    mate_eval = evaluate_graph(mate_graph.rep, mate_graph.edges, mate_graph.roots, mate_weights)
    assert_true(mate_eval["roots"][0]["ok"] and mate_eval["roots"][0]["length"] == 1, "mate wiring length")
    mate_moves = walk_best(mate_graph, mate_eval["best"], mate_graph.roots[0])
    mate_fen = fen_of(mate_graph.place[mate_graph.roots[0]], 0)
    replay_selector(mate_fen, mate_moves, expect_mate=True)

    open_placement = pack_placement(chess.E1, chess.H1, chess.E8)
    open_graph, _open_stats = build_graph([open_placement], progress=False, expand_limit=1)
    open_root = open_graph.roots[0]
    check_board = chess.Board(None)
    load_board(check_board, open_placement, 0)
    for edge in open_graph.edges[open_root]:
        if edge[0] != GO:
            continue
        child = edge[1]
        load_board(check_board, open_placement, 0)
        check_board.push(chess.Move.from_uci(move_uci(_edge_move(edge))))
        queen_now = next(iter(check_board.pieces(chess.QUEEN, chess.WHITE)))
        expected = pack_placement(check_board.king(chess.WHITE), queen_now, check_board.king(chess.BLACK))
        assert_true(open_graph.place[child] == expected, "black node stores the queen square after the move")
        assert_true(open_graph.side[child] == 1, "reply node is black to move")

    short_graph, short_stats = build_graph(
        [pack_placement(chess.C4, chess.D7, chess.B8)], progress=False, expand_limit=50
    )
    assert_true(not short_stats["truncated"], "short cone truncated")
    short_weights = [1 if side == 0 else 0 for side in short_graph.side]
    short_eval = evaluate_graph(short_graph.rep, short_graph.edges, short_graph.roots, short_weights)
    assert_true(short_eval["roots"][0]["ok"] and short_eval["roots"][0]["length"] == 3, "short cone length")
    assert_true(short_eval["hot_keys"] == 0 and short_eval["back_edges"] == 0, "short cone has no repetition")
    short_moves = walk_best(short_graph, short_eval["best"], short_graph.roots[0])
    assert_true(short_moves[-1]["rule"] == "M2" and short_moves[-1]["black"] is None, "short cone ends on M2")
    replay_selector(fen_of(short_graph.place[short_graph.roots[0]], 0), short_moves, expect_mate=True)

    wide_graph, wide_stats = build_graph([open_placement], progress=False, expand_limit=5000)
    assert_true(not wide_stats["truncated"], "wide cone truncated")
    wide_weights = [1 if side == 0 else 0 for side in wide_graph.side]
    wide_eval = evaluate_graph(wide_graph.rep, wide_graph.edges, wide_graph.roots, wide_weights)
    assert_true(wide_eval["roots"][0]["ok"] and wide_eval["roots"][0]["length"] == 22, "wide cone length")
    assert_true("threefold" not in wide_eval["roots"][0]["reasons"], "wide cone is not threefold")
    assert_true(not _has_rep_chain(wide_graph, wide_eval["forward"], 3), "independent chain check")
    wide_moves = walk_best(wide_graph, wide_eval["best"], wide_graph.roots[0])
    replay_selector(fen_of(wide_graph.place[wide_graph.roots[0]], 0), wide_moves, expect_mate=True)

    # The shorter success has the smaller placement. Selection must still follow length.
    pick = Graph()
    pick_state = pick.intern_state(initial_state())
    pick_rule = pick.intern_rule("M2")
    short_node = pick.node(0, 1, pick_state)
    long_node = pick.node(0, 2, pick_state)
    middle = pick.node(1, 3, pick_state)
    last = pick.node(0, 4, pick_state)
    pick.edges[short_node] = [(MATE, None, pack_move(0, 1), pick_rule)]
    pick.edges[long_node] = [(GO, middle, pack_move(2, 3), pick_rule)]
    pick.edges[middle] = [(GO, last, pack_move(4, 5), -1)]
    pick.edges[last] = [(MATE, None, pack_move(6, 7), pick_rule)]
    pick.roots = [short_node, long_node]
    pick_weights = [1 if side == 0 else 0 for side in pick.side]
    pick_eval = evaluate_graph(pick.rep, pick.edges, pick.roots, pick_weights)
    picked = choose_longest_root(pick, pick_eval["roots"])
    assert_true(picked["root"] == long_node and picked["length"] == 2, "longest line ignores smaller placement")
    print("controls ok", flush=True)


def _has_rep_chain(graph: Graph, forward: list[list[int]], need: int) -> bool:
    """True when some repetition key has `need` nodes on one forward path."""
    counts = Counter(graph.rep)
    for key, count in counts.items():
        if count < need:
            continue
        nodes = [index for index, rep in enumerate(graph.rep) if rep == key]
        reach: dict[int, set[int]] = {}
        for node in nodes:
            found: set[int] = set()
            stack = [node]
            seen = {node}
            while stack:
                current = stack.pop()
                for child in forward[current]:
                    if child in seen:
                        continue
                    seen.add(child)
                    if graph.rep[child] == key:
                        found.add(child)
                    stack.append(child)
            reach[node] = found
        for left in nodes:
            for middle in reach[left]:
                if any(right != left and right != middle for right in reach[middle]):
                    return True
    return False


def _rule_name(graph: Graph, rule_id: int) -> str:
    if 0 <= rule_id < len(graph.rules):
        return graph.rules[rule_id]
    return "?"


def build_line_section(graph: Graph, evaluated: dict, successes: list[dict], failures: list[dict]) -> tuple[str, dict]:
    """Return markdown and a JSON-ready line record. Replay raises on mismatch."""
    record: dict = {"kind": None}
    if failures:
        reason = _pick_failure_reason(evaluated, failures)
        record["kind"] = "failure"
        record["reason"] = reason
        text = _failure_markdown(graph, evaluated, reason, record)
        if successes:
            longest = _longest_record(graph, evaluated, successes)
            replay_selector(longest["fen"], longest["moves"], expect_mate=True)
            record["cohort_line"] = longest
            text += "\n".join([
                "",
                f"Successful cohort only, {len(successes)} starts. This is not the all-start maximum.",
                f"Longest mating line inside that cohort: L(s) = {longest['white_moves']}. Start `{longest['fen']}`.",
                "",
                "```",
                longest["pgn"],
                "```",
                "",
            ])
        return text, record
    if not successes:
        record["kind"] = "empty"
        return "No starting position was examined.", record
    longest = _longest_record(graph, evaluated, successes)
    peak = max(item["length"] for item in successes)
    if longest["white_moves"] != peak:
        raise AssertionError(f"published line has {longest['white_moves']} white moves; maximum L(s) is {peak}")
    replay_selector(longest["fen"], longest["moves"], expect_mate=True)
    record["kind"] = "success"
    record["line"] = longest
    text = "\n".join([
        f"Longest permitted mating line: L(s) = {longest['white_moves']}.",
        f"Tie break among starts with that length: smallest placement, then lowest node id. Chosen start `{longest['fen']}`.",
        "",
        "```",
        longest["pgn"],
        "```",
        "",
        "White moves and the selecting rule:",
        "",
    ])
    for index, item in enumerate(longest["moves"], start=1):
        text += f"{index}. `{item['white']}` rule {item['rule']}"
        if item.get("black"):
            text += f", Black `{item['black']}`"
        text += "\n"
    return text, record


def choose_longest_root(graph: Graph, successes: list[dict]) -> dict:
    """Among maximum-length successes, the smallest placement, then the lowest node id."""
    peak = max(item["length"] for item in successes)
    return min(
        (item for item in successes if item["length"] == peak),
        key=lambda item: (graph.place[item["root"]], item["root"]),
    )


def _longest_record(graph: Graph, evaluated: dict, successes: list[dict]) -> dict:
    chosen = choose_longest_root(graph, successes)
    root = chosen["root"]
    moves = walk_best(graph, evaluated["best"], root)
    fen = fen_of(graph.place[root], 0)
    return {
        "fen": fen,
        "moves": [{key: value for key, value in item.items() if key in {"rule", "white", "black"}} for item in moves],
        "pgn": pgn_of(fen, moves),
        "white_moves": sum(1 for item in moves if item.get("white")),
        "root": root,
    }


def _pick_failure_reason(evaluated: dict, failures: list[dict]) -> str:
    present = {reason for item in failures for reason in item["reasons"]}
    for reason in (
        "non-terminating",
        "threefold",
        "fifty-move",
        "stalemate",
        "queen-loss",
        "missing-move",
        "illegal-move",
        "white-checkmated",
        "selector-error",
    ):
        if reason in present:
            return reason
    return sorted(present)[0]


def _failure_markdown(graph: Graph, evaluated: dict, reason: str, record: dict) -> str:
    if reason in {"non-terminating", "threefold"} and evaluated["cycle_example"] is not None and reason == "non-terminating":
        return _cycle_markdown(graph, evaluated, record)
    if reason == "threefold":
        return _threefold_markdown(graph, evaluated, record)
    if reason == "fifty-move":
        return _fifty_markdown(graph, evaluated, record)
    example = evaluated["fail_examples"].get(reason)
    if example is None:
        record["missing_example"] = True
        return f"Failure type `{reason}` was counted, and no concrete path was retained."
    nodes = example["nodes"]
    root = nodes[0]
    moves = moves_along(graph, nodes, example.get("edge"))
    fen = fen_of(graph.place[root], graph.side[root])
    record["fen"] = fen
    record["moves"] = moves
    record["nodes"] = nodes
    # Replay only the instructed prefix. A terminal failure is checked below.
    if moves and moves[-1].get("white") and reason not in {"missing-move", "selector-error"}:
        replay_selector(fen, moves, expect_mate=False)
    terminal = nodes[-1]
    clocks = halfmoves_along(graph, nodes)
    shown = position_record(graph, terminal, clocks[-1] if clocks else 0)
    parts = [
        f"Failure `{reason}`.",
        f"Start `{fen}`.",
        "",
        "```",
        pgn_of(fen, moves) if moves else "(no move)",
        "```",
        "",
        f"Position where the branch fails: `{shown['fen']}`",
        "",
        "Method state:",
        "",
        "```json",
        json.dumps(shown["state"], indent=2, sort_keys=True),
        "```",
        "",
    ]
    return "\n".join(parts)


def _cycle_markdown(graph: Graph, evaluated: dict, record: dict) -> str:
    cycle = evaluated["cycle_example"]
    nodes = list(cycle["prefix"]) + list(cycle["cycle"])
    repeated = cycle["cycle"][0]
    fen = fen_of(graph.place[nodes[0]], graph.side[nodes[0]])
    moves = moves_along(graph, nodes)
    record["fen"] = fen
    record["moves"] = moves
    record["cycle_nodes"] = cycle["cycle"]
    clocks = halfmoves_along(graph, nodes)
    repeated_views = []
    for index, node in enumerate(nodes):
        if node == repeated:
            repeated_views.append(position_record(graph, node, clocks[index]))
    record["repeated"] = repeated_views
    _replay_cycle(graph, cycle)
    parts = [
        "Failure `non-terminating`. The same graph node repeats, so the board and the method state both repeat.",
        f"Start `{fen}`.",
        "",
        "```",
        pgn_of(fen, moves),
        "```",
        "",
        "Repeated position, shown at its second visit on this path:",
        "",
    ]
    shown = repeated_views[1] if len(repeated_views) > 1 else repeated_views[0]
    parts.extend([
        f"`{shown['fen']}`",
        "",
        "Method state:",
        "",
        "```json",
        json.dumps(shown["state"], indent=2, sort_keys=True),
        "```",
        "",
        "The closing visit above is the second occurrence of that node. One more lap makes the third occurrence of its board. "
        "The second occurrence was not treated as a claimable threefold.",
        "",
    ])
    return "\n".join(parts)


def _replay_cycle(graph: Graph, cycle: dict) -> None:
    nodes = list(cycle["prefix"]) + list(cycle["cycle"])
    board = chess.Board(None)
    load_board(board, graph.place[nodes[0]], graph.side[nodes[0]])
    state = json.loads(graph.state_text[graph.state[nodes[0]]])
    for source, target in zip(nodes, nodes[1:]):
        if graph.side[source] == 0:
            decision = decide(board, state)
            edge = find_go(graph.edges, source, target)
            if edge is None:
                raise AssertionError("cycle edge missing")
            chosen = chess.Move.from_uci(move_uci(_edge_move(edge)))
            if decision.rule != _rule_name(graph, _edge_rule(edge)) or chosen not in {item.move for item in decision.candidates}:
                raise AssertionError("cycle replay diverged from the selector")
            board.push(chosen)
            state = decision.next_state
        else:
            edge = find_go(graph.edges, source, target)
            reply = chess.Move.from_uci(move_uci(_edge_move(edge)))
            if reply not in board.legal_moves:
                raise AssertionError("cycle black reply is illegal")
            board.push(reply)
    repeated = cycle["cycle"][0]
    if pack_placement(*placement_parts(graph.place[repeated])) != graph.place[repeated]:
        raise AssertionError("placement pack drifted")
    if board.king(chess.WHITE) is None:
        raise AssertionError("cycle replay lost the white king")
    arrived = pack_placement(
        board.king(chess.WHITE),
        next(iter(board.pieces(chess.QUEEN, chess.WHITE))),
        board.king(chess.BLACK),
    )
    if arrived != graph.place[repeated] or (0 if board.turn == chess.WHITE else 1) != graph.side[repeated]:
        raise AssertionError("cycle replay did not return to the repeated board")


def _threefold_markdown(graph: Graph, evaluated: dict, record: dict) -> str:
    root = evaluated.get("threefold_root")
    if root is None:
        root = next(item for item in evaluated["roots"] if "threefold" in item["reasons"])["root"]
    path = witness_threefold(evaluated, graph.rep, root)
    if not path:
        record["missing_example"] = True
        return "A start can repeat a board three times, and no witness path was recovered. The repetition result stands; the concrete line was not printed."
    fen = fen_of(graph.place[path[0]], graph.side[path[0]])
    moves = moves_along(graph, path)
    record["fen"] = fen
    record["moves"] = moves
    clocks = halfmoves_along(graph, path)
    target = graph.rep[path[-1]]
    visits = [position_record(graph, node, clocks[index]) for index, node in enumerate(path) if graph.rep[node] == target]
    record["visits"] = visits
    _replay_repetition(graph, path, target)
    parts = [
        "Failure `threefold`. The repetition key is the board and the side to move. Method states may differ.",
        f"Start `{fen}`.",
        "",
        "```",
        pgn_of(fen, moves),
        "```",
        "",
        "The three visits:",
        "",
    ]
    for index, visit in enumerate(visits[:3], start=1):
        parts.append(f"Visit {index}: `{visit['fen']}`")
        parts.append("")
        parts.append("```json")
        parts.append(json.dumps(visit["state"], indent=2, sort_keys=True))
        parts.append("```")
        parts.append("")
    return "\n".join(parts)


def _replay_repetition(graph: Graph, path: list[int], target: int) -> None:
    board = chess.Board(None)
    load_board(board, graph.place[path[0]], graph.side[path[0]])
    state = json.loads(graph.state_text[graph.state[path[0]]])
    seen = 0
    if graph.rep[path[0]] == target:
        seen = 1
    for source, target_node in zip(path, path[1:]):
        edge = find_go(graph.edges, source, target_node)
        if edge is None:
            raise AssertionError("threefold edge missing")
        uci = move_uci(_edge_move(edge))
        if graph.side[source] == 0:
            decision = decide(board, state)
            chosen = chess.Move.from_uci(uci)
            if chosen not in {item.move for item in decision.candidates}:
                raise AssertionError("threefold replay diverged")
            board.push(chosen)
            state = decision.next_state
        else:
            reply = chess.Move.from_uci(uci)
            if reply not in board.legal_moves:
                raise AssertionError("threefold black reply is illegal")
            board.push(reply)
        if graph.rep[target_node] == target:
            seen += 1
            if seen == 2:
                if board.is_repetition(3):
                    raise AssertionError("second visit was reported as threefold by python-chess")
            if seen == 3:
                if not board.is_repetition(3):
                    raise AssertionError("third visit was not threefold in python-chess")
                return
    raise AssertionError("witness did not reach a third visit")


def _fifty_markdown(graph: Graph, evaluated: dict, record: dict) -> str:
    root = next(item for item in evaluated["roots"] if "fifty-move" in item["reasons"])["root"]
    if evaluated["arrival"][root] >= INF and evaluated["cycle_example"] is not None:
        record["note"] = "fifty-move via a cycle"
        return _cycle_markdown(graph, evaluated, record)
    weights = [1 if side == 0 else 0 for side in graph.side]
    path = witness_fifty(evaluated, weights, root)
    fen = fen_of(graph.place[path[0]], 0)
    moves = moves_along(graph, path)
    # The witness stops ON the claim node, before playing its move. Drop a dangling last departure.
    record["fen"] = fen
    record["moves"] = moves
    clocks = halfmoves_along(graph, path)
    claim = position_record(graph, path[-1], clocks[-1])
    record["claim"] = claim
    board = chess.Board(claim["fen"])
    if not board.can_claim_fifty_moves():
        raise AssertionError(f"fifty-move witness cannot claim: {claim['fen']}")
    parts = [
        "Failure `fifty-move`.",
        f"Start `{fen}`.",
        "",
        "```",
        pgn_of(fen, moves) if any(item.get("white") for item in moves) else "(the start itself can claim)",
        "```",
        "",
        f"Claim position: `{claim['fen']}`",
        "",
        "`can_claim_fifty_moves` is true on that position.",
        "",
        "Method state:",
        "",
        "```json",
        json.dumps(claim["state"], indent=2, sort_keys=True),
        "```",
        "",
    ]
    return "\n".join(parts)


def format_mean(total: int | None, count: int | None) -> str:
    if total is None or not count:
        return "undefined"
    if total % count == 0:
        return str(total // count)
    return f"{total}/{count} = {total / count:.6f}"


def main(argv: list[str]) -> int:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    started = datetime.now(timezone.utc).isoformat()
    print("measurement start", started, flush=True)
    t0 = time.perf_counter()
    run_controls()
    if "--controls-only" in argv:
        print("controls-only stop", flush=True)
        return 0

    hashes = check_frozen_inputs()
    hashes["harness"] = require_harness_hash()
    print("harness", hashes["harness"], flush=True)

    geometric = sum(1 for _ in each_start_placement())
    library, disagreements, examples = count_starts_library()
    print(
        f"start counts geometric {geometric} library {library} disagreements {disagreements}",
        flush=True,
    )
    if disagreements or geometric != library:
        print("enumeration disagreement", examples, flush=True)
        summary = _incomplete_summary(started, t0, hashes, geometric, library, disagreements, examples, "enumeration disagreement")
        write_outputs(summary)
        print("measurement end", summary["ended"], "exit", 3, flush=True)
        return 3

    print("building graph", flush=True)
    graph, stats = build_graph(each_start_placement(), progress=True)
    print(
        f"graph nodes {stats['nodes']} roots {stats['roots']} states {stats['states']} "
        f"mate-edges {stats['mate_edges']} fail-edges {stats['fail_edges']} go-edges {stats['go_edges']}",
        flush=True,
    )
    if stats["roots"] != geometric or stats["truncated"]:
        raise SystemExit(f"start recount {stats['roots']} != {geometric}")

    print("evaluating", flush=True)
    weights = [1 if side == 0 else 0 for side in graph.side]
    evaluated = evaluate_graph(graph.rep, graph.edges, graph.roots, weights)
    successes = [item for item in evaluated["roots"] if item["ok"]]
    failures = [item for item in evaluated["roots"] if not item["ok"]]
    reason_counts: dict[str, int] = {}
    for item in failures:
        for reason in item["reasons"]:
            reason_counts[reason] = reason_counts.get(reason, 0) + 1

    repetition_checked = bool(evaluated["repetition_complete"])
    fifty_checked = True
    complete = repetition_checked and fifty_checked and not stats["truncated"]
    cohort_n = len(successes)
    cohort_total = sum(item["length"] for item in successes) if successes else 0
    cohort_max = max((item["length"] for item in successes), default=None)
    maximum: str | int | None = "undefined"
    mean: str = "undefined"
    if complete and not failures and successes:
        maximum = cohort_max
        mean = format_mean(cohort_total, cohort_n)
    failure_text = "none" if not failures else "; ".join(
        f"{name}: {reason_counts[name]}" for name in sorted(reason_counts)
    )
    complete_text = "yes" if complete else "no"
    if failures and complete:
        complete_text = "yes"

    histogram = {}
    if successes and complete:
        hist = Counter(item["length"] for item in successes)
        histogram = {str(key): hist[key] for key in sorted(hist)}

    try:
        line_section, line_record = build_line_section(graph, evaluated, successes if complete else [], failures if complete else failures)
    except Exception:
        traceback.print_exc()
        line_section = "The concrete line failed replay. The aggregate search finished and this published line was not accepted."
        line_record = {"kind": "replay-failed"}
        complete = False
        maximum = "undefined"
        mean = "undefined"
        complete_text = "no"

    cohort_sentence = ""
    if complete and failures and successes:
        cohort_sentence = (
            f"Universally successful cohort: {cohort_n} of {len(graph.roots)} starts. "
            f"Within that cohort the maximum L(s) is {cohort_max} and the mean L(s) is {format_mean(cohort_total, cohort_n)}. "
            "The all-start maximum and mean stay undefined because at least one start fails."
        )
    elif complete and not failures:
        cohort_sentence = "Every examined start is in the universally successful cohort. The maximum and the mean above are that cohort."
    elif not complete:
        cohort_sentence = "Cohort maximum and mean are withheld because the run is incomplete."

    prose = "\n".join([
        f"Nodes: {stats['nodes']}. Method states: {stats['states']}. "
        f"Mate edges: {stats['mate_edges']}. Failure edges: {stats['fail_edges']}. Continuation edges: {stats['go_edges']}.",
        "",
        cohort_sentence,
    ])
    untested = "\n".join([
        "Only the reading implemented by the frozen `cage_knight.py` was measured. Competing readings recorded in `reading.md` were not run as separate results.",
        "The selector does not apply the fifty-move rule or repetition. Those checks belong to this harness, and the lines above say whether they finished.",
        "No optional extension from outside the frozen selector was added.",
        "The author's results and code were not consulted. No comparison with them is in this file.",
        "Controls check the harness on synthetic graphs and on one mating position plus one first-ply placement check. They are not the domain result.",
        "The game graph was not saved. Reproducing a line means running this harness again.",
    ])
    ended = datetime.now(timezone.utc).isoformat()
    table = {
        "examined": len(graph.roots) if complete or failures or successes else "undefined",
        "universal": len(successes) if complete else "undefined",
        "maximum": maximum,
        "mean": mean,
        "failures": failure_text if complete else "undefined",
        "complete": complete_text,
    }
    # Examined count is known whenever the graph finished, even if a draw check did not.
    if stats["roots"] == geometric and not stats["truncated"]:
        table["examined"] = len(graph.roots)
        if complete:
            table["universal"] = len(successes)
            table["failures"] = failure_text
    summary = {
        "command": RECORDED_COMMAND,
        "workdir": os.getcwd(),
        "started": started,
        "ended": ended,
        "elapsed_sec": round(time.perf_counter() - t0, 3),
        "exit_status": 0 if complete or (repetition_checked and fifty_checked) else 2,
        "hashes": hashes,
        "geometric": geometric,
        "library": library,
        "disagreements": disagreements,
        "table": table,
        "prose": prose,
        "line_section": line_section,
        "line": _json_line(line_record),
        "untested": untested,
        "repetition_checked": repetition_checked,
        "fifty_checked": fifty_checked,
        "back_edges": evaluated["back_edges"],
        "hot_keys": evaluated["hot_keys"],
        "max_multiplicity": evaluated["max_multiplicity"],
        "reason_counts": reason_counts,
        "successes": len(successes),
        "failures": len(failures),
        "cohort_n": cohort_n if complete else None,
        "cohort_max": cohort_max if complete else None,
        "cohort_total": cohort_total if complete else None,
        "histogram": histogram,
        "nodes": stats["nodes"],
        "states": stats["states"],
        "markdown_ends_with_newline": True,
        "complete": complete,
    }
    # A finished analysis with failing starts is still exit 0. An incomplete
    # draw check is exit 2, and the table maximum and mean stay undefined.
    if not complete:
        summary["exit_status"] = 2
        summary["table"]["maximum"] = "undefined"
        summary["table"]["mean"] = "undefined"
        summary["table"]["complete"] = "no"
    write_outputs(summary)
    printable = {key: summary[key] for key in summary if key not in {"line_section", "prose", "untested", "line"}}
    print(json.dumps(printable, sort_keys=True), flush=True)
    print("measurement end", ended, "exit", summary["exit_status"], flush=True)
    return summary["exit_status"]


def _json_line(record: dict) -> dict:
    def scrub(value):
        if isinstance(value, dict):
            return {str(key): scrub(item) for key, item in value.items()}
        if isinstance(value, list):
            return [scrub(item) for item in value]
        if isinstance(value, tuple):
            return [scrub(item) for item in value]
        return value
    return scrub(record)


def _incomplete_summary(started, t0, hashes, geometric, library, disagreements, examples, why) -> dict:
    ended = datetime.now(timezone.utc).isoformat()
    return {
        "command": RECORDED_COMMAND,
        "workdir": os.getcwd(),
        "started": started,
        "ended": ended,
        "elapsed_sec": round(time.perf_counter() - t0, 3),
        "exit_status": 3,
        "hashes": hashes,
        "geometric": geometric,
        "library": library,
        "disagreements": disagreements,
        "examples": examples,
        "table": {
            "examined": "undefined",
            "universal": "undefined",
            "maximum": "undefined",
            "mean": "undefined",
            "failures": "undefined",
            "complete": "no",
        },
        "prose": why,
        "line_section": "No line was searched.",
        "line": {},
        "untested": "The domain search did not start.",
        "repetition_checked": False,
        "fifty_checked": False,
        "back_edges": None,
        "hot_keys": None,
        "max_multiplicity": None,
        "reason_counts": {},
        "successes": None,
        "failures": None,
        "cohort_n": None,
        "cohort_max": None,
        "cohort_total": None,
        "histogram": {},
        "nodes": None,
        "states": None,
        "markdown_ends_with_newline": True,
        "complete": False,
    }


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(1)
