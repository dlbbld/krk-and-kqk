"""Exhaustive measurement of the frozen KQK half-board selector.

The selector is imported and not modified. This file is the measurement
harness: controls first, then every legal start.

A start succeeds only when every permitted White candidate and every legal
Black reply ends in checkmate, with no claimable draw along the way.
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict, deque

import chess

from kqk_half_board import Memory, PositionError, select_moves

MATE = "mate"
STALEMATE = "stalemate"
QUEEN = "queen_loss"
NOMOVE = "no_move"
ILLEGAL = "illegal"
PLAY = "play"
CYCLE = "cycle"
FIFTY = "fifty_move"
THREEFOLD = "threefold"

# Mate on White's 50th move is still short of a claimable fifty-move draw.
# White's 51st move is faced with the half-move clock already at 100.
MAX_WHITE_MOVES = 50

# Step: (kind, rule, white_uci, black_uci, child, black_placement)
# child is -1 when the line ends. black_placement is -1 when the resulting
# position is not a live Black-to-move position (mate or stalemate).


def king_dist(a: int, b: int) -> int:
    return max(abs((a & 7) - (b & 7)), abs((a >> 3) - (b >> 3)))


def queen_attacks(wq: int, bk: int, wk: int) -> bool:
    wf, wr = wq & 7, wq >> 3
    bf, br = bk & 7, bk >> 3
    df, dr = bf - wf, br - wr
    if df == 0 and dr == 0:
        return False
    if df != 0 and dr != 0 and abs(df) != abs(dr):
        return False
    step_f = 0 if df == 0 else (1 if df > 0 else -1)
    step_r = 0 if dr == 0 else (1 if dr > 0 else -1)
    file_i, rank_i = wf + step_f, wr + step_r
    while (file_i, rank_i) != (bf, br):
        if file_i + (rank_i << 3) == wk:
            return False
        file_i += step_f
        rank_i += step_r
    return True


def geometric_legal(wk: int, wq: int, bk: int) -> bool:
    return king_dist(wk, bk) >= 2 and not queen_attacks(wq, bk, wk)


def placement_id(wk: int, wq: int, bk: int) -> int:
    return (wk << 12) | (wq << 6) | bk


def squares_of(placement: int) -> tuple[int, int, int]:
    return (placement >> 12) & 63, (placement >> 6) & 63, placement & 63


def fen_of(wk: int, wq: int, bk: int) -> str:
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece.from_symbol("K"))
    board.set_piece_at(wq, chess.Piece.from_symbol("Q"))
    board.set_piece_at(bk, chess.Piece.from_symbol("k"))
    board.turn = chess.WHITE
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board.fen()


def mem_tuple(memory: Memory) -> tuple:
    return (memory.next_rule, memory.direction, memory.corner)


def memory_from_tuple(value: tuple) -> Memory:
    return Memory(next_rule=value[0], direction=value[1], corner=value[2])


# --- abstract analyzer ------------------------------------------------------

def _successors(n_nodes: int, steps: list[list[tuple]]) -> list[list[int]]:
    succ = [[] for _ in range(n_nodes)]
    for node, node_steps in enumerate(steps):
        seen = set()
        for step in node_steps:
            child = step[4]
            if child >= 0 and child not in seen:
                seen.add(child)
                succ[node].append(child)
    return succ


def _finish_order(succ: list[list[int]]) -> list[int]:
    n_nodes = len(succ)
    seen = [False] * n_nodes
    order: list[int] = []
    for start in range(n_nodes):
        if seen[start]:
            continue
        stack = [(start, 0)]
        seen[start] = True
        while stack:
            node, index = stack[-1]
            children = succ[node]
            if index < len(children):
                stack[-1] = (node, index + 1)
                child = children[index]
                if not seen[child]:
                    seen[child] = True
                    stack.append((child, 0))
            else:
                stack.pop()
                order.append(node)
    return order


def _cyclic_nodes(succ: list[list[int]]) -> set[int]:
    """Nodes that lie on a directed cycle, or that can reach one."""
    n_nodes = len(succ)
    order = _finish_order(succ)
    reverse: list[list[int]] = [[] for _ in range(n_nodes)]
    for node, children in enumerate(succ):
        for child in children:
            reverse[child].append(node)

    seen = [False] * n_nodes
    cyclic: set[int] = set()
    for start in reversed(order):
        if seen[start]:
            continue
        stack = [start]
        seen[start] = True
        component = []
        while stack:
            node = stack.pop()
            component.append(node)
            for child in reverse[node]:
                if not seen[child]:
                    seen[child] = True
                    stack.append(child)
        if len(component) > 1:
            cyclic.update(component)
            continue
        node = component[0]
        if node in succ[node]:
            cyclic.add(node)

    reaching = set(cyclic)
    stack = list(cyclic)
    while stack:
        node = stack.pop()
        for parent in reverse[node]:
            if parent not in reaching:
                reaching.add(parent)
                stack.append(parent)
    return reaching


def _ancestors(seeds: set[int], reverse: list[list[int]]) -> set[int]:
    reaching = set(seeds)
    stack = list(seeds)
    while stack:
        node = stack.pop()
        for parent in reverse[node]:
            if parent not in reaching:
                reaching.add(parent)
                stack.append(parent)
    return reaching


def _occurrence_map(steps: list[list[tuple]], dag_nodes: set[int]) -> dict[int, dict[int, list[int]]]:
    """black placement -> from-node -> live children of the moves that reach it.

    One White move is one visit. Mate and stalemate end the game first.
    """
    found: dict[int, dict[int, list[int]]] = defaultdict(lambda: defaultdict(list))
    for node in dag_nodes:
        for step in steps[node]:
            kind, _rule, _white_uci, _black_uci, child, black_placement = step
            if black_placement < 0 or kind in (MATE, STALEMATE):
                continue
            # A queen capture still reaches the Black-to-move position. Keep the
            # node so it can be the third visit, and do not continue past it.
            if child >= 0 and kind == PLAY:
                found[black_placement][node].append(child)
            else:
                found[black_placement][node]
    return found


CHUNK_WIDTH = 8192


def _pack_groups(groups: list[tuple]) -> list[tuple[list[int], list[tuple]]]:
    chunks: list[tuple[list[int], list[tuple]]] = []
    current: list[int] = []
    meta: list[tuple] = []
    for key, nodes in groups:
        if len(nodes) > CHUNK_WIDTH:
            if current:
                chunks.append((current, meta))
                current, meta = [], []
            chunks.append((list(nodes), [(key, list(range(len(nodes))), list(nodes))]))
            continue
        if current and len(current) + len(nodes) > CHUNK_WIDTH:
            chunks.append((current, meta))
            current, meta = [], []
        base = len(current)
        current.extend(nodes)
        meta.append((key, list(range(base, base + len(nodes))), list(nodes)))
    if current:
        chunks.append((current, meta))
    return chunks


def _flood_bits(local_nodes: list[int], sinks_first: list[int], succ: list[list[int]], in_dag: list[bool]) -> list[int]:
    own = [0] * len(succ)
    for bit, node in enumerate(local_nodes):
        own[node] |= 1 << bit
    bits = [0] * len(succ)
    for node in sinks_first:
        acc = own[node]
        for child in succ[node]:
            if not in_dag[child]:
                continue
            child_bits = bits[child]
            if child_bits:
                acc |= child_bits
        if acc:
            bits[node] = acc
    return bits


def _chunked_white_chains(white_members, node_of, sinks_first, succ, dag_nodes, white_chain) -> None:
    groups = [(key, [node_of[bit] for bit in members]) for key, members in white_members.items()]
    chunks = _pack_groups(groups)
    in_dag = [False] * len(succ)
    for node in dag_nodes:
        in_dag[node] = True
    print(f"white repetition chunks {len(chunks)}", flush=True)
    for number, (local_nodes, meta) in enumerate(chunks, start=1):
        started = time.perf_counter()
        bits = _flood_bits(local_nodes, sinks_first, succ, in_dag)
        for _key, local_bits, nodes in meta:
            for bit, node in zip(local_bits, nodes):
                strict = bits[node] & ~(1 << bit)
                for mid_bit in local_bits:
                    if mid_bit == bit or ((strict >> mid_bit) & 1) == 0:
                        continue
                    mid_strict = bits[local_nodes[mid_bit]] & ~(1 << mid_bit)
                    last_bit = next((last for last in local_bits if last != mid_bit and (mid_strict >> last) & 1), None)
                    if last_bit is not None:
                        white_chain[node] = (local_nodes[mid_bit], local_nodes[last_bit])
                        break
        print(
            f"white chunk {number}/{len(chunks)} seconds {time.perf_counter() - started:.1f}",
            flush=True,
        )
        del bits


def _chunked_black_chains(black_members, occurrences, node_of, sinks_first, succ, dag_nodes, black_chain) -> None:
    groups = [(key, [node_of[bit] for bit in members]) for key, members in black_members.items()]
    chunks = _pack_groups(groups)
    in_dag = [False] * len(succ)
    for node in dag_nodes:
        in_dag[node] = True
    print(f"black repetition chunks {len(chunks)}", flush=True)
    for number, (local_nodes, meta) in enumerate(chunks, start=1):
        started = time.perf_counter()
        bits = _flood_bits(local_nodes, sinks_first, succ, in_dag)
        for key, local_bits, nodes in meta:
            by_node = occurrences[key]
            after: dict[int, int] = {}
            for node in nodes:
                acc = 0
                for child in by_node[node]:
                    if in_dag[child]:
                        acc |= bits[child]
                after[node] = acc
            local_set = set(local_bits)
            for bit, node in zip(local_bits, nodes):
                for mid_bit in local_set:
                    if mid_bit == bit or ((after[node] >> mid_bit) & 1) == 0:
                        continue
                    mid_node = local_nodes[mid_bit]
                    last_bit = next(
                        (last for last in local_set if last != mid_bit and last != bit and (after[mid_node] >> last) & 1),
                        None,
                    )
                    if last_bit is not None:
                        black_chain[node] = (mid_node, local_nodes[last_bit], key)
                        break
        print(
            f"black chunk {number}/{len(chunks)} seconds {time.perf_counter() - started:.1f}",
            flush=True,
        )
        del bits


def _find_repetition_chains(
    placement: list[int],
    steps: list[list[tuple]],
    succ: list[list[int]],
    dag_nodes: set[int],
    sinks_first: list[int],
    reverse: list[list[int]],
) -> dict:
    """Paths that visit one chess position three times, ignoring method memory.

    Reachability among the candidate nodes is one DAG sweep. A second visit is
    not a chain. Two visits on different branches are not a chain.
    """
    white_groups: dict[int, list[int]] = defaultdict(list)
    for node in dag_nodes:
        white_groups[placement[node]].append(node)
    occurrences = _occurrence_map(steps, dag_nodes)

    bit_of: dict[int, int] = {}

    def take(node: int) -> int:
        bit = bit_of.get(node)
        if bit is None:
            bit = len(bit_of)
            bit_of[node] = bit
        return bit

    white_members: dict[int, list[int]] = {}
    for key, nodes in white_groups.items():
        if len(nodes) < 3:
            continue
        white_members[key] = [take(node) for node in nodes]
    black_members: dict[int, list[int]] = {}
    for key, by_node in occurrences.items():
        if len(by_node) < 3:
            continue
        black_members[key] = [take(node) for node in by_node]
    specials = len(bit_of)
    print(
        f"repetition candidates white_groups {len(white_members)} "
        f"black_keys {len(black_members)} special_nodes {specials}",
        flush=True,
    )
    white_chain: dict[int, tuple[int, int]] = {}
    black_chain: dict[int, tuple[int, int, int]] = {}
    if specials == 0:
        return {
            "white_nodes": set(),
            "black_nodes": set(),
            "white_chain": white_chain,
            "black_chain": black_chain,
            "specials": 0,
            "white_groups": 0,
            "black_keys": 0,
        }

    # One placement (or one Black-to-move square) can sit on hundreds of
    # memories, so the candidate nodes are most of the graph. Pack whole
    # groups into fixed-width bit chunks and sweep the DAG once per chunk.
    # A second visit, or two visits on different branches, does not qualify.
    node_of_global = [0] * specials
    for node, bit in bit_of.items():
        node_of_global[bit] = node
    _chunked_white_chains(white_members, node_of_global, sinks_first, succ, dag_nodes, white_chain)
    _chunked_black_chains(
        black_members, occurrences, node_of_global, sinks_first, succ, dag_nodes, black_chain
    )

    white_nodes = _ancestors(set(white_chain), reverse)
    black_nodes = _ancestors(set(black_chain), reverse)
    return {
        "white_nodes": white_nodes,
        "black_nodes": black_nodes,
        "white_chain": white_chain,
        "black_chain": black_chain,
        "specials": specials,
        "white_groups": len(white_members),
        "black_keys": len(black_members),
    }


def analyze(
    placement: list[int],
    steps: list[list[tuple]],
) -> dict:
    """Classify every node. A game history used here starts at that node."""
    n_nodes = len(placement)
    succ = _successors(n_nodes, steps)
    cyclic = _cyclic_nodes(succ)
    dag_nodes = set(range(n_nodes)) - cyclic
    reverse: list[list[int]] = [[] for _ in range(n_nodes)]
    indegree = {node: 0 for node in dag_nodes}
    for node in dag_nodes:
        for child in succ[node]:
            if child in dag_nodes:
                reverse[child].append(node)
                indegree[child] += 1
    queue = deque(node for node, degree in indegree.items() if degree == 0)
    sources_first: list[int] = []
    while queue:
        node = queue.popleft()
        sources_first.append(node)
        for child in succ[node]:
            if child not in dag_nodes:
                continue
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if len(sources_first) != len(dag_nodes):
        raise RuntimeError("DAG sort missed a node; a cycle was left in the acyclic set")
    sinks_first = list(reversed(sources_first))
    chains = _find_repetition_chains(placement, steps, succ, dag_nodes, sinks_first, reverse)
    white_triple = chains["white_nodes"]
    black_triple = chains["black_nodes"]

    fail: dict[int, set[str]] = {}
    length: dict[int, int] = {}
    best_step: dict[int, int] = {}
    fifty_step: dict[int, int] = {}

    for node in cyclic:
        # A loop can be claimed as threefold once the board has appeared three
        # times, and, if that claim is not made, continued to a fifty-move claim.
        fail[node] = {CYCLE, THREEFOLD, FIFTY}

    for node in sinks_first:
        kinds: set[str] = set()
        success_lengths: list[tuple[int, int]] = []
        long_mating: tuple[int, int] | None = None
        if not steps[node]:
            kinds.add(NOMOVE)
        for index, step in enumerate(steps[node]):
            kind, _rule, _wuci, _buci, child, _black = step
            if kind == MATE:
                success_lengths.append((1, index))
                if long_mating is None or 1 > long_mating[0]:
                    long_mating = (1, index)
                continue
            if kind in (STALEMATE, QUEEN, NOMOVE, ILLEGAL):
                kinds.add(kind)
                continue
            if kind != PLAY or child < 0:
                kinds.add(ILLEGAL)
                continue
            if child in cyclic:
                kinds.add(CYCLE)
                kinds.add(THREEFOLD)
                kinds.add(FIFTY)
                continue
            child_fail = fail.get(child)
            if child_fail:
                kinds.update(child_fail)
                continue
            child_length = length[child]
            total = 1 + child_length
            if long_mating is None or total > long_mating[0]:
                long_mating = (total, index)
            if total > MAX_WHITE_MOVES:
                kinds.add(FIFTY)
            else:
                success_lengths.append((total, index))
        if node in white_triple or node in black_triple:
            kinds.add(THREEFOLD)
        if kinds:
            fail[node] = kinds
            if long_mating is not None and FIFTY in kinds:
                fifty_step[node] = long_mating[1]
        elif success_lengths:
            best_length, best_index = max(success_lengths)
            length[node] = best_length
            best_step[node] = best_index
        else:
            fail[node] = {NOMOVE}

    # Cyclic nodes were not in the length sweep. Fold in terminal flags that a
    # loop can also reach, so a stalemate branch is not hidden by the loop.
    changed = True
    while changed:
        changed = False
        for node in cyclic:
            kinds = fail[node]
            before = len(kinds)
            for step in steps[node]:
                kind, _rule, _wuci, _buci, child, _black = step
                if kind in (STALEMATE, QUEEN, NOMOVE, ILLEGAL):
                    kinds.add(kind)
                elif kind == PLAY and child >= 0 and child in fail:
                    kinds.update(fail[child])
            if len(kinds) != before:
                changed = True

    return {
        "fail": fail,
        "length": length,
        "best_step": best_step,
        "fifty_step": fifty_step,
        "cyclic": cyclic,
        "succ": succ,
        "reverse": reverse,
        "white_triple": white_triple,
        "black_triple": black_triple,
        "white_chain": chains["white_chain"],
        "black_chain": chains["black_chain"],
        "specials": chains["specials"],
        "white_groups": chains["white_groups"],
        "black_keys": chains["black_keys"],
    }


# --- controls: the harness, not the method ----------------------------------

def _play(child: int, black: int, rule: str = "P", white: str = "a1a2", black_uci: str = "a8a7") -> tuple:
    return (PLAY, rule, white, black_uci, child, black)


def _mate(rule: str = "M") -> tuple:
    return (MATE, rule, "a1a2", None, -1, -1)


def _end(kind: str, rule: str = "X") -> tuple:
    return (kind, rule, "a1a2", None, -1, -1)


def _expect(name: str, condition: bool, detail: str) -> None:
    status = "PASS" if condition else "FAIL"
    print(f"control {status} {name}: {detail}", flush=True)
    if not condition:
        raise SystemExit(f"harness control failed: {name}")


def run_controls() -> None:
    print("controls start", time.strftime("%Y-%m-%d %H:%M:%S"), flush=True)

    # Success: one mating move. L = 1.
    result = analyze([10], [[_mate()]])
    _expect("success", 0 not in result["fail"] and result["length"][0] == 1, "mate in 1")

    # A mating choice does not hide a second choice that loses the queen.
    result = analyze([10], [[_mate(), _end(QUEEN)]])
    _expect(
        "failing choice",
        result["fail"].get(0) == {QUEEN},
        f"flags {result['fail'].get(0)}",
    )

    # Stalemate on one reply, mate on the other white move: still a failure.
    result = analyze([10], [[_mate("A"), _end(STALEMATE, "B")]])
    _expect("stalemate choice", result["fail"].get(0) == {STALEMATE}, f"flags {result['fail'].get(0)}")

    # Cycle across two method states. Non-terminating, and unrolling repeats the board.
    result = analyze(
        [10, 11],
        [[_play(1, 100, "A")], [_play(0, 101, "B")]],
    )
    _expect(
        "cycle",
        result["fail"].get(0, set()) >= {CYCLE, THREEFOLD},
        f"flags {result['fail'].get(0)}",
    )

    # Same placement twice, then mate. Second occurrence is not a draw. L = 2.
    # Memories differ (the analyzer sees them as different nodes).
    result = analyze(
        [7, 7, 8],
        [[_play(1, 50, "mem-a")], [_mate("mem-b")], []],
    )
    # Node 2 is unused. Node 1 mates. Path visits placement 7 twice.
    _expect(
        "second occurrence allowed",
        0 not in result["fail"] and result["length"][0] == 2,
        f"fail {result['fail'].get(0)} length {result['length'].get(0)}",
    )

    # Same placement three times under three method states. Claimable threefold.
    result = analyze(
        [7, 7, 7],
        [[_play(1, 50, "mem-a")], [_play(2, 51, "mem-b")], [_mate("mem-c")]],
    )
    _expect(
        "third occurrence draws",
        THREEFOLD in result["fail"].get(0, ()),
        f"flags {result['fail'].get(0)}",
    )

    # Three visits of one placement that do not lie on one path are not a draw.
    result = analyze(
        [1, 7, 7, 7],
        [
            [_play(1, 10, "to-b"), _play(2, 11, "to-c"), _play(3, 12, "to-d")],
            [_mate()],
            [_mate()],
            [_mate()],
        ],
    )
    _expect(
        "branched repeats are not one line",
        0 not in result["fail"] and result["length"][0] == 2,
        f"fail {result['fail'].get(0)} length {result['length'].get(0)}",
    )

    # Black-to-move placement twice, then mate. Not threefold. White placements differ.
    result = analyze(
        [1, 2, 3],
        [[_play(1, 90, "w1")], [_mate("w2")], []],
    )
    _expect(
        "black second occurrence allowed",
        0 not in result["fail"] and result["length"][0] == 2,
        f"fail {result['fail'].get(0)} length {result['length'].get(0)}",
    )

    # Black-to-move placement on three successive White moves. White placements differ.
    result = analyze(
        [1, 2, 3, 4],
        [
            [_play(1, 90, "w1")],
            [_play(2, 90, "w2")],
            [_play(3, 90, "w3")],
            [_mate("w4")],
        ],
    )
    _expect(
        "black third occurrence draws",
        THREEFOLD in result["fail"].get(0, ()),
        f"flags {result['fail'].get(0)}",
    )

    # Fifty-move boundary. 49 quiet moves plus mate = 50 White moves: success.
    steps = []
    placement = []
    for index in range(49):
        placement.append(1000 + index)
        steps.append([_play(index + 1, 5000 + index, f"m{index}")])
    placement.append(2000)
    steps.append([_mate("last")])
    result = analyze(placement, steps)
    _expect(
        "fifty moves still mates",
        0 not in result["fail"] and result["length"][0] == 50,
        f"fail {result['fail'].get(0)} length {result['length'].get(0)}",
    )

    # 50 quiet moves plus a mating 51st move: the clock is already claimable.
    steps = []
    placement = []
    for index in range(50):
        placement.append(3000 + index)
        steps.append([_play(index + 1, 6000 + index, f"m{index}")])
    placement.append(4000)
    steps.append([_mate("too-late")])
    result = analyze(placement, steps)
    _expect(
        "move 51 is a fifty-move draw",
        result["fail"].get(0) == {FIFTY},
        f"flags {result['fail'].get(0)} length {result['length'].get(0)}",
    )

    # Missing move.
    result = analyze([1], [[]])
    _expect("missing move", result["fail"].get(0) == {NOMOVE}, f"flags {result['fail'].get(0)}")

    print("controls end", time.strftime("%Y-%m-%d %H:%M:%S"), flush=True)


# --- domain build -----------------------------------------------------------

def count_starts() -> tuple[int, int, int, list[tuple[int, int, int]]]:
    """Return placements, geometric legal, library legal, and the legal squares."""
    geometric = 0
    library = 0
    found: list[tuple[int, int, int]] = []
    piece_k = chess.Piece.from_symbol("K")
    piece_q = chess.Piece.from_symbol("Q")
    piece_bk = chess.Piece.from_symbol("k")
    board = chess.Board(None)
    for wk in range(64):
        for bk in range(64):
            if bk == wk:
                continue
            for wq in range(64):
                if wq in (wk, bk):
                    continue
                geo = geometric_legal(wk, wq, bk)
                if geo:
                    geometric += 1
                board.clear()
                board.set_piece_at(wk, piece_k)
                board.set_piece_at(wq, piece_q)
                board.set_piece_at(bk, piece_bk)
                board.turn = chess.WHITE
                board.castling_rights = 0
                board.ep_square = None
                board.halfmove_clock = 0
                board.fullmove_number = 1
                if board.is_valid():
                    library += 1
                    found.append((wk, wq, bk))
                if geo != board.is_valid():
                    raise RuntimeError(f"legality mismatch at {board.fen()}")
    return 64 * 63 * 62, geometric, library, found


def build_domain(starts: list[tuple[int, int, int]]) -> dict:
    print("build start", time.strftime("%Y-%m-%d %H:%M:%S"), "starts", len(starts), flush=True)
    index: dict[tuple, int] = {}
    placement: list[int] = []
    memory: list[tuple] = []
    squares: list[tuple[int, int, int]] = []
    steps: list[list[tuple]] = []
    queue: deque[int] = deque()

    def intern(wk: int, wq: int, bk: int, state: tuple) -> int:
        key = (wk, wq, bk, state)
        node = index.get(key)
        if node is None:
            node = len(placement)
            index[key] = node
            placement.append(placement_id(wk, wq, bk))
            memory.append(state)
            squares.append((wk, wq, bk))
            steps.append([])
            queue.append(node)
        return node

    fresh = (None, None, None)
    start_ids = [intern(wk, wq, bk, fresh) for wk, wq, bk in starts]

    board = chess.Board(None)
    piece_k = chess.Piece.from_symbol("K")
    piece_q = chess.Piece.from_symbol("Q")
    piece_bk = chess.Piece.from_symbol("k")
    selector_calls = 0
    illegal_steps = 0

    while queue:
        node = queue.popleft()
        wk, wq, bk = squares[node]
        board.clear()
        board.set_piece_at(wk, piece_k)
        board.set_piece_at(wq, piece_q)
        board.set_piece_at(bk, piece_bk)
        board.turn = chess.WHITE
        board.castling_rights = 0
        board.ep_square = None
        board.halfmove_clock = 0
        board.fullmove_number = 1
        state = memory[node]
        try:
            found = select_moves(board, memory_from_tuple(state))
        except PositionError:
            steps[node] = [(NOMOVE, "", None, None, -1, -1)]
            continue
        selector_calls += 1
        if not found:
            steps[node] = [(NOMOVE, "", None, None, -1, -1)]
            continue
        node_steps: list[tuple] = []
        for cand in found:
            move = chess.Move.from_uci(cand.uci)
            if move not in board.legal_moves:
                illegal_steps += 1
                node_steps.append((ILLEGAL, cand.rule, cand.uci, None, -1, -1))
                continue
            board.push(move)
            next_state = mem_tuple(cand.state)
            if board.is_checkmate():
                node_steps.append((MATE, cand.rule, cand.uci, None, -1, -1))
                board.pop()
                continue
            if board.is_stalemate():
                node_steps.append((STALEMATE, cand.rule, cand.uci, None, -1, -1))
                board.pop()
                continue
            black_squares = (board.king(chess.WHITE), next(iter(board.pieces(chess.QUEEN, chess.WHITE))), board.king(chess.BLACK))
            assert None not in black_squares
            black_placement = placement_id(*black_squares)  # type: ignore[arg-type]
            replies = list(board.legal_moves)
            if not replies:
                node_steps.append((ILLEGAL, cand.rule, cand.uci, None, -1, -1))
                board.pop()
                continue
            for reply in replies:
                board.push(reply)
                if not board.pieces(chess.QUEEN, chess.WHITE):
                    node_steps.append((QUEEN, cand.rule, cand.uci, reply.uci(), -1, black_placement))
                else:
                    child_wk = board.king(chess.WHITE)
                    child_bk = board.king(chess.BLACK)
                    child_wq = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
                    assert child_wk is not None and child_bk is not None
                    child = intern(child_wk, child_wq, child_bk, next_state)
                    node_steps.append((PLAY, cand.rule, cand.uci, reply.uci(), child, black_placement))
                board.pop()
            board.pop()
        steps[node] = node_steps
        if selector_calls % 20000 == 0:
            print(
                f"expanded {selector_calls} nodes queued {len(queue)} unique {len(placement)}",
                flush=True,
            )

    print(
        f"build end nodes {len(placement)} selector_calls {selector_calls} illegal_steps {illegal_steps}",
        time.strftime("%Y-%m-%d %H:%M:%S"),
        flush=True,
    )
    return {
        "placement": placement,
        "memory": memory,
        "squares": squares,
        "steps": steps,
        "start_ids": start_ids,
        "illegal_steps": illegal_steps,
        "selector_calls": selector_calls,
    }


def _line_from(node: int, step_at: dict[int, int], steps: list[list[tuple]], limit: int = 80) -> list[tuple]:
    line = []
    seen = set()
    while node not in seen and len(line) < limit:
        seen.add(node)
        index = step_at.get(node)
        if index is None:
            break
        step = steps[node][index]
        line.append((node, step))
        child = step[4]
        if step[0] != PLAY or child < 0:
            break
        node = child
    return line


def _pgn(squares: list[tuple[int, int, int]], memory: list[tuple], line: list[tuple], result_tag: str) -> str:
    if not line:
        return ""
    wk, wq, bk = squares[line[0][0]]
    board = chess.Board(fen_of(wk, wq, bk))
    moves = []
    fold = 1
    for _node, step in line:
        kind, rule, white_uci, black_uci, _child, _black = step
        state = memory[_node]
        state_text = f"next={state[0]} dir={state[1]} corner={state[2]}"
        if not white_uci:
            moves.append(f"{{no move {kind} {state_text}}}")
            break
        white = chess.Move.from_uci(white_uci)
        san = board.san(white)
        board.push(white)
        moves.append(f"{fold}. {san} {{{rule} {state_text}}}")
        if kind == MATE:
            break
        if black_uci is None:
            moves.append(f"{{{kind}}}")
            break
        black = chess.Move.from_uci(black_uci)
        black_san = board.san(black)
        board.push(black)
        moves.append(black_san)
        fold += 1
    start = fen_of(*squares[line[0][0]])
    body = " ".join(moves)
    return f'[Event "KQK half-board measurement"]\n[FEN "{start}"]\n[SetUp "1"]\n[Result "{result_tag}"]\n\n{body} {result_tag}\n'


def _cycle_witness(graph: dict, cyclic: set[int]) -> dict | None:
    if not cyclic:
        return None
    succ = _successors(len(graph["placement"]), graph["steps"])
    start_ids = [node for node in graph["start_ids"] if node in cyclic]
    if not start_ids:
        return None
    origin = start_ids[0]
    # Walk until a node repeats: that is a concrete loop from a start.
    node = origin
    trail = []
    seen: dict[int, int] = {}
    while node not in seen and len(trail) < 200:
        seen[node] = len(trail)
        choices = [step for step in graph["steps"][node] if step[4] in cyclic or step[0] in (CYCLE,)]
        play = next((step for step in graph["steps"][node] if step[0] == PLAY and step[4] in cyclic), None)
        if play is None:
            break
        trail.append((node, play))
        node = play[4]
    if node not in seen:
        return None
    loop = trail[seen[node]:]
    repeated = loop[0][0]
    wk, wq, bk = graph["squares"][repeated]
    return {
        "start_fen": fen_of(*graph["squares"][origin]),
        "repeated_fen": fen_of(wk, wq, bk),
        "repeated_memory": {
            "next_rule": graph["memory"][repeated][0],
            "direction": graph["memory"][repeated][1],
            "corner": graph["memory"][repeated][2],
        },
        "pgn": _pgn(graph["squares"], graph["memory"], trail[: seen[node] + len(loop) + 1], "1/2-1/2"),
        "loop_rules": [step[1] for _node, step in loop],
    }


def measure(graph: dict) -> dict:
    print("analyze start", time.strftime("%Y-%m-%d %H:%M:%S"), flush=True)
    analyzed = analyze(graph["placement"], graph["steps"])
    print("analyze end", time.strftime("%Y-%m-%d %H:%M:%S"), flush=True)
    fail = analyzed["fail"]
    length = analyzed["length"]
    counts: dict[str, int] = defaultdict(int)
    success = 0
    success_sum = 0
    success_max = 0
    success_argmax = None
    failed_starts = 0
    for node in graph["start_ids"]:
        flags = fail.get(node)
        if flags:
            failed_starts += 1
            for flag in flags:
                counts[flag] += 1
            continue
        success += 1
        value = length[node]
        success_sum += value
        if value > success_max:
            success_max = value
            success_argmax = node
    all_ok = failed_starts == 0
    featured_failure = None
    if not all_ok:
        featured_failure = _failure_witness(graph, analyzed)
    featured_success = None
    if success_argmax is not None:
        line = _line_from(success_argmax, analyzed["best_step"], graph["steps"])
        featured_success = {
            "fen": fen_of(*graph["squares"][success_argmax]),
            "white_moves": success_max,
            "pgn": _pgn(graph["squares"], graph["memory"], line, "1-0"),
            "cohort": "starts on which every permitted continuation mates",
        }
    cycle_info = _cycle_witness(graph, analyzed["cyclic"]) if analyzed["cyclic"] else None
    return {
        "legal_starts": len(graph["start_ids"]),
        "successful_starts": success,
        "failed_starts": failed_starts,
        "all_starts_succeed": all_ok,
        "maximum_L": success_max if all_ok else None,
        "mean_L_numerator": success_sum if all_ok else None,
        "mean_L_denominator": len(graph["start_ids"]) if all_ok else None,
        "failure_counts": dict(counts),
        "cohort_count": success,
        "cohort_maximum_L": success_max if success else None,
        "cohort_mean_numerator": success_sum if success else None,
        "cohort_mean_denominator": success if success else None,
        "featured_failure": featured_failure,
        "featured_success": featured_success,
        "cycle_witness": cycle_info,
        "cyclic_nodes": len(analyzed["cyclic"]),
        "white_triple_nodes": len(analyzed["white_triple"]),
        "black_triple_nodes": len(analyzed["black_triple"]),
        "repetition_specials": analyzed["specials"],
        "repetition_white_groups": analyzed["white_groups"],
        "repetition_black_keys": analyzed["black_keys"],
        "illegal_steps": graph["illegal_steps"],
        "selector_calls": graph["selector_calls"],
        "unique_nodes": len(graph["placement"]),
    }


def _bfs_line(steps: list[list[tuple]], start: int, goal: int) -> list[tuple] | None:
    if start == goal:
        return []
    previous: dict[int, tuple[int, tuple] | None] = {start: None}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for step in steps[node]:
            child = step[4]
            if child < 0 or child in previous:
                continue
            previous[child] = (node, step)
            if child == goal:
                line = []
                cursor = child
                while previous[cursor] is not None:
                    parent, taken = previous[cursor]
                    line.append((parent, taken))
                    cursor = parent
                line.reverse()
                return line
            queue.append(child)
    return None


def _can_reach(steps: list[list[tuple]], start: int, goal: int) -> bool:
    if start == goal:
        return True
    seen = {start}
    stack = [start]
    while stack:
        node = stack.pop()
        for step in steps[node]:
            child = step[4]
            if child < 0 or child in seen:
                continue
            if child == goal:
                return True
            seen.add(child)
            stack.append(child)
    return False


def _join(parts: list[list[tuple]]) -> list[tuple]:
    line: list[tuple] = []
    for part in parts:
        line.extend(part)
    return line


def _repeat_kind(placement: list[int], line: list[tuple]) -> str | None:
    """Return 'white' or 'black' when a position on the line occurs three times."""
    white_counts: dict[int, int] = defaultdict(int)
    black_counts: dict[int, int] = defaultdict(int)
    if not line:
        return None

    def see_white(node: int) -> bool:
        white_counts[placement[node]] += 1
        return white_counts[placement[node]] >= 3

    if see_white(line[0][0]):
        return "white"
    for node, step in line:
        black_placement = step[5]
        if black_placement is not None and black_placement >= 0:
            black_counts[black_placement] += 1
            if black_counts[black_placement] >= 3:
                return "black"
        child = step[4]
        if child >= 0 and see_white(child):
            return "white"
    return None


def _failure_witness(graph: dict, analyzed: dict) -> dict:
    fail = analyzed["fail"]
    steps = graph["steps"]
    priority = (NOMOVE, ILLEGAL, QUEEN, STALEMATE, FIFTY, THREEFOLD, CYCLE)
    origin = None
    kind = None
    for candidate in priority:
        for node in graph["start_ids"]:
            if candidate in fail.get(node, ()):
                origin = node
                kind = candidate
                break
        if origin is not None:
            break
    if origin is None or kind is None:
        raise RuntimeError("failure witness requested without a failing start")

    line: list[tuple] = []
    note = kind
    if kind in (NOMOVE, ILLEGAL, QUEEN, STALEMATE):
        previous: dict[int, tuple[int, tuple] | None] = {origin: None}
        queue = deque([origin])
        hit_step = None
        while queue and hit_step is None:
            node = queue.popleft()
            for step in steps[node]:
                if step[0] == kind:
                    hit_step = (node, step)
                    break
                child = step[4]
                if step[0] == PLAY and child >= 0 and child not in previous:
                    previous[child] = (node, step)
                    queue.append(child)
        if hit_step is not None:
            cursor = hit_step[0]
            while previous.get(cursor) is not None:
                parent, taken = previous[cursor]
                line.append((parent, taken))
                cursor = parent
            line.reverse()
            line.append(hit_step)
    elif kind == FIFTY:
        node = origin
        seen: set[int] = set()
        while node not in seen and len(line) < 80:
            seen.add(node)
            index = analyzed["fifty_step"].get(node)
            step = None
            if index is not None:
                step = steps[node][index]
            else:
                for candidate_step in steps[node]:
                    child = candidate_step[4]
                    if candidate_step[0] == PLAY and child >= 0 and FIFTY in fail.get(child, ()):
                        step = candidate_step
                        break
            if step is None:
                break
            line.append((node, step))
            if step[0] != PLAY or step[4] < 0:
                break
            node = step[4]
        note = f"fifty_move white_moves {len(line)}"
    elif kind == THREEFOLD:
        reachable = {origin}
        stack = [origin]
        while stack:
            node = stack.pop()
            for child in analyzed["succ"][node]:
                if child not in reachable:
                    reachable.add(child)
                    stack.append(child)
        stitched = None
        for first, (mid, last) in analyzed["white_chain"].items():
            if first not in reachable:
                continue
            parts = [
                _bfs_line(steps, origin, first),
                _bfs_line(steps, first, mid),
                _bfs_line(steps, mid, last),
            ]
            if all(part is not None for part in parts):
                stitched = _join(parts)  # type: ignore[arg-type]
                note = "white-to-move placement occurred three times"
                break
        if stitched is None:
            for first, (mid, last, key) in analyzed["black_chain"].items():
                if first not in reachable:
                    continue
                stitched = _black_triple_line(steps, origin, first, mid, last, key)
                if stitched is not None:
                    note = "black-to-move placement occurred three times"
                    break
        line = stitched or []
    else:
        cycle = _cycle_witness(graph, analyzed["cyclic"])
        return {
            "fen": fen_of(*graph["squares"][origin]),
            "failure_types_at_start": sorted(fail[origin]),
            "demonstrated": CYCLE,
            "verified": cycle is not None,
            "pgn": "" if cycle is None else cycle["pgn"],
            "repeated_fen": None if cycle is None else cycle["repeated_fen"],
            "repeated_memory": None if cycle is None else cycle["repeated_memory"],
            "note": "method state repeated; the board can be claimed drawn by repetition",
        }

    verified = True
    if kind == THREEFOLD:
        verified = _repeat_kind(graph["placement"], line) is not None
    if kind == FIFTY:
        verified = len(line) > MAX_WHITE_MOVES
    if kind in (NOMOVE, ILLEGAL, QUEEN, STALEMATE):
        verified = bool(line) and line[-1][1][0] == kind
    return {
        "fen": fen_of(*graph["squares"][origin]),
        "failure_types_at_start": sorted(fail[origin]),
        "demonstrated": kind,
        "verified": verified,
        "note": note,
        "pgn": _pgn(graph["squares"], graph["memory"], line, "1/2-1/2"),
    }


def _black_triple_line(steps, origin, first, mid, last, key) -> list[tuple] | None:
    def step_towards(node: int, goal: int) -> tuple | None:
        for step in steps[node]:
            if step[5] != key or step[4] < 0:
                continue
            if step[4] == goal or _can_reach(steps, step[4], goal):
                return step
        return None

    opening = _bfs_line(steps, origin, first)
    first_step = step_towards(first, mid)
    if opening is None or first_step is None:
        return None
    after_first = first_step[4]
    middle = [] if after_first == mid else _bfs_line(steps, after_first, mid)
    mid_step = step_towards(mid, last)
    if middle is None or mid_step is None:
        return None
    after_mid = mid_step[4]
    closing = [] if after_mid == last else _bfs_line(steps, after_mid, last)
    if closing is None:
        return None
    claim = next((step for step in steps[last] if step[5] == key), None)
    if claim is None:
        return None
    # Black can claim when this move produces the third occurrence, before replying.
    claim_step = (claim[0], claim[1], claim[2], None, -1, claim[5])
    return _join([opening, [(first, first_step)], middle, [(mid, mid_step)], closing, [(last, claim_step)]])


def main() -> None:
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    print("measurement start", started, flush=True)
    run_controls()
    placements, geometric, library, starts = count_starts()
    print(
        f"starts placements {placements} geometric {geometric} library {library}",
        flush=True,
    )
    if not (geometric == library == len(starts)):
        raise SystemExit("start counts disagree")
    graph = build_domain(starts)
    report = measure(graph)
    report["started"] = started
    report["ended"] = time.strftime("%Y-%m-%d %H:%M:%S")
    report["placements"] = placements
    report["geometric"] = geometric
    report["library"] = library
    report["max_white_moves_allowed"] = MAX_WHITE_MOVES
    path = "measure-summary.json"
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print("summary written", path, flush=True)
    print(json.dumps({key: report[key] for key in (
        "legal_starts",
        "successful_starts",
        "failed_starts",
        "all_starts_succeed",
        "maximum_L",
        "mean_L_numerator",
        "failure_counts",
        "cohort_count",
        "cohort_maximum_L",
        "cohort_mean_numerator",
        "cohort_mean_denominator",
        "cyclic_nodes",
        "unique_nodes",
    )}, indent=2), flush=True)
    print("measurement end", report["ended"], flush=True)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(1)
