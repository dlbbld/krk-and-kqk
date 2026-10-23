"""Exhaustive measurement of the frozen KRK half-board selector.

The method in krk_half.py is not modified. This file only explores the
candidates that selector returns.

    python measure.py
"""

from __future__ import annotations

import hashlib
import sys
import time
from collections import defaultdict, deque

import chess

import krk_half

_ORIG_LEGAL = chess.Board.legal_moves.fget
_ORIG_SAN = chess.Board.san

INSTRUCTIONS = (
    r"C:\Users\danie\Documents\Codex\2026-10-06\so-just-made-a-release-on"
    r"\work\repo\target\instruction-litmus-2026-10-18\five-method-litmus"
    r"\krk-half\01-initial\instructions.md"
)
PROMPT = (
    r"C:\Users\danie\Documents\Codex\2026-10-06\so-just-made-a-release-on"
    r"\work\repo\target\instruction-litmus-2026-10-18\five-method-litmus"
    r"\krk-half\01-initial\prompt.md"
)
READING = r"C:\temp\grok\reading.md"
SOURCE = r"C:\temp\grok\krk_half.py"

# Recorded before the harness was written and before the search ran.
FROZEN_HASHES = {
    "instructions.md": "F9C6BA6C45DB7F2714391435C0E3A3CFE0DD0D151122212B7DC861FACC134532",
    "prompt.md": "6B89B727FF758B9DB011A4408261538306A862335D9C3560631B426CBDC81227",
    "reading.md": "A846D9DFA24CD20E28B13D5D0B931ADC11446147ED3E9D10105782CF879D1F2D",
    "krk_half.py": "0F22265A231F98A4BF81BFA320D15E921F8D97FF9014BF7E98DE66C31874F0A7",
}

MISSING = 1
ILLEGAL = 2
STALEMATE = 4
ROOK = 8
FIFTY = 16
REPEAT = 32
LOOP = 64
WHITE_MATED = 128

FAIL_NAME = (
    (MISSING, "missing instructed move"),
    (ILLEGAL, "illegal instructed move"),
    (STALEMATE, "stalemate"),
    (ROOK, "loss of the rook"),
    (FIFTY, "fifty-move draw"),
    (REPEAT, "repetition draw"),
    (LOOP, "non-terminating play"),
    (WHITE_MATED, "white is checkmated"),
)


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def file_of(sq: int) -> int:
    return sq & 7


def rank_of(sq: int) -> int:
    return sq >> 3


def pack(wk: int, bk: int, rook: int) -> int:
    return (wk << 12) | (bk << 6) | rook


def unpack(value: int) -> tuple[int, int, int]:
    return (value >> 12) & 63, (value >> 6) & 63, value & 63


def chebyshev(a: int, b: int) -> int:
    return max(abs(file_of(a) - file_of(b)), abs(rank_of(a) - rank_of(b)))


def rook_destinations(origin: int, wk: int, bk: int) -> list[int]:
    """Empty squares a rook can reach. The white king and black king block the ray."""
    found = []
    of, orr = file_of(origin), rank_of(origin)
    for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f, r = of + df, orr + dr
        while 0 <= f < 8 and 0 <= r < 8:
            dest = (r << 3) | f
            if dest == wk or dest == bk:
                break
            found.append(dest)
            f += df
            r += dr
    return found


def rook_attacks(rook: int, target: int, blocker: int) -> bool:
    rf, rr = file_of(rook), rank_of(rook)
    tf, tr = file_of(target), rank_of(target)
    if rf != tf and rr != tr:
        return False
    if rook == target:
        return False
    df = (tf > rf) - (tf < rf)
    dr = (tr > rr) - (tr < rr)
    f, r = rf + df, rr + dr
    while (f, r) != (tf, tr):
        if ((r << 3) | f) == blocker:
            return False
        f += df
        r += dr
    return True


def white_in_check(wk: int, bk: int) -> bool:
    return chebyshev(wk, bk) <= 1


def black_in_check(wk: int, bk: int, rook: int) -> bool:
    return white_in_check(wk, bk) or rook_attacks(rook, bk, wk)


def white_legal(wk: int, bk: int, rook: int) -> list[str]:
    moves = []
    wf, wr = file_of(wk), rank_of(wk)
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            f, r = wf + df, wr + dr
            if not (0 <= f < 8 and 0 <= r < 8):
                continue
            dest = (r << 3) | f
            if dest == rook or chebyshev(dest, bk) <= 1:
                continue
            moves.append(chess.Move(wk, dest).uci())
    for dest in rook_destinations(rook, wk, bk):
        # Hanging the rook beside the black king is legal. Capturing the king is not.
        moves.append(chess.Move(rook, dest).uci())
    return moves


def black_legal(wk: int, bk: int, rook: int) -> list[int]:
    """Black king destinations, including an unprotected rook capture."""
    found = []
    bf, br = file_of(bk), rank_of(bk)
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            f, r = bf + df, br + dr
            if not (0 <= f < 8 and 0 <= r < 8):
                continue
            dest = (r << 3) | f
            if dest == wk or chebyshev(dest, wk) <= 1:
                continue
            if dest != rook and rook_attacks(rook, dest, wk):
                continue
            found.append(dest)
    return found


def geo_legal_start(wk: int, bk: int, rook: int) -> bool:
    if white_in_check(wk, bk):
        return False
    # White to move while the rook already checks the black king is illegal.
    if rook_attacks(rook, bk, wk):
        return False
    return True


def empty_board() -> chess.Board:
    return chess.Board("8/8/8/8/8/8/8/8 w - - 0 1")


def load(board: chess.Board, wk: int, bk: int, rook: int, turn: bool) -> None:
    board.clear_board()
    board.set_piece_at(wk, chess.Piece.from_symbol("K"))
    board.set_piece_at(bk, chess.Piece.from_symbol("k"))
    board.set_piece_at(rook, chess.Piece.from_symbol("R"))
    board.turn = turn
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1


def count_starts(board: chess.Board) -> dict:
    """Geometry and python-chess, counted separately.

    Adjacent kings are subtracted first. A placement that is also a rook
    check is only in the adjacent total, so the two subtractions are disjoint.
    """
    injections = 0
    adjacent = 0
    rook_checks = 0
    geo = 0
    chess_n = 0
    check_compared = 0
    mismatches = []
    white_moves: dict[int, set[str]] = {}
    black_moves: dict[int, tuple[int, ...]] = {}
    for wk in range(64):
        if wk % 16 == 0:
            print(f"counting white king square {wk}", flush=True)
        for bk in range(64):
            if bk == wk:
                continue
            for rook in range(64):
                if rook == wk or rook == bk:
                    continue
                injections += 1
                if white_in_check(wk, bk):
                    adjacent += 1
                    continue
                if rook_attacks(rook, bk, wk):
                    rook_checks += 1
                    load(board, wk, bk, rook, chess.BLACK)
                    b_chess = {m.to_square for m in board.legal_moves}
                    b_geo = set(black_legal(wk, bk, rook))
                    check_compared += 1
                    if b_geo != b_chess and len(mismatches) < 8:
                        mismatches.append(("black-check-moves", board.fen(), sorted(b_geo ^ b_chess)[:8]))
                    continue
                geo += 1
                load(board, wk, bk, rook, chess.WHITE)
                if board.status() == chess.STATUS_VALID:
                    chess_n += 1
                elif len(mismatches) < 8:
                    mismatches.append(("chess-illegal", board.fen(), int(board.status())))
                w_geo = set(white_legal(wk, bk, rook))
                w_chess = {m.uci() for m in board.legal_moves}
                if w_geo != w_chess and len(mismatches) < 8:
                    mismatches.append(("white-moves", board.fen(), sorted(w_geo ^ w_chess)[:8]))
                load(board, wk, bk, rook, chess.BLACK)
                b_chess = {m.to_square for m in board.legal_moves}
                b_geo = set(black_legal(wk, bk, rook))
                if b_geo != b_chess and len(mismatches) < 8:
                    mismatches.append(("black-moves", board.fen(), sorted(b_geo ^ b_chess)[:8]))
                key = pack(wk, bk, rook)
                white_moves[key] = w_geo
                black_moves[key] = tuple(sorted(b_geo))
    return {
        "injections": injections,
        "adjacent_kings": adjacent,
        "rook_already_checks": rook_checks,
        "geometric": geo,
        "python_chess": chess_n,
        "check_compared": check_compared,
        "formula": injections - adjacent - rook_checks,
        "mismatches": mismatches,
        "white_moves": white_moves,
        "black_moves": black_moves,
    }


class Explorer:
    def __init__(self, board: chess.Board, white_moves: dict[int, set[str]], black_moves: dict[int, tuple[int, ...]]):
        self.board = board
        self.white_moves = white_moves
        self.black_moves = black_moves
        self.state_dicts: list[dict] = []
        self.state_ids: dict[tuple, int] = {}
        self.keys: list[tuple[int, int]] = []  # (placement, state id)
        self.node_ids: dict[tuple[int, int], int] = {}
        self.adj: list[list[tuple] | None] = []
        self.parent: list[tuple | None] = []
        self.illegal_samples = []
        self.method_errors = []
        self.fallback_legal = 0
        self.cache_method: dict[tuple[int, int], tuple] = {}
        self.use_move_cache = False

    def intern_state(self, state: dict) -> int:
        key = (
            state.get("phase"),
            state.get("rule"),
            state.get("play"),
            state.get("sequence_step"),
        )
        if key not in self.state_ids:
            self.state_ids[key] = len(self.state_dicts)
            stored = {
                "phase": state.get("phase"),
                "rule": state.get("rule"),
                "play": state.get("play"),
                "sequence_step": state.get("sequence_step"),
            }
            if state.get("reason"):
                stored["reason"] = state["reason"]
            self.state_dicts.append(stored)
        return self.state_ids[key]

    def node(self, placement: int, state_id: int, parent: tuple | None) -> int:
        key = (placement, state_id)
        found = self.node_ids.get(key)
        if found is not None:
            return found
        found = len(self.keys)
        self.node_ids[key] = found
        self.keys.append(key)
        self.adj.append(None)
        self.parent.append(parent)
        return found

    def method_edges(self, placement: int, state_id: int) -> tuple:
        cached = self.cache_method.get((placement, state_id))
        if cached is not None:
            return cached
        wk, bk, rook = unpack(placement)
        load(self.board, wk, bk, rook, chess.WHITE)
        if self.use_move_cache:
            self.board._lm_cache = list(_ORIG_LEGAL(self.board))
        ctx = krk_half.Ctx(self.board, wk, bk, rook, False)
        try:
            candidates, gaps = krk_half.drive(ctx, self.state_dicts[state_id])
        except krk_half.MethodError as exc:
            if len(self.method_errors) < 8:
                self.method_errors.append((self.board.fen(), str(exc)))
            candidates, gaps = [], [str(exc)]
        finally:
            if self.use_move_cache:
                self.board.__dict__.pop("_lm_cache", None)
        legal = self.white_moves.get(placement)
        if legal is None:
            self.fallback_legal += 1
            legal = set(white_legal(wk, bk, rook))
        packed = []
        for cand in candidates:
            uci = cand["uci"]
            rule = cand["rule"]
            if cand.get("phase2_rule"):
                rule = f"{rule} via {cand['phase2_rule']}"
            next_id = self.intern_state(cand["next_state"])
            packed.append((uci, rule, next_id, uci in legal))
        if not candidates:
            kind = "stalemate" if not legal and not white_in_check(wk, bk) else (
                "white-mated" if not legal else "missing"
            )
            packed_result = (tuple(), tuple(gaps), kind)
        else:
            packed_result = (tuple(packed), tuple(gaps), None)
        self.cache_method[(placement, state_id)] = packed_result
        return packed_result

    def expand_all(self, starts: list[int]) -> None:
        root_state = self.intern_state(dict(krk_half.START_STATE))
        stack = []
        for placement in starts:
            stack.append(self.node(placement, root_state, None))
        seen = 0
        while stack:
            index = stack.pop()
            if self.adj[index] is not None:
                continue
            placement, state_id = self.keys[index]
            wk, bk, rook = unpack(placement)
            candidates, gaps, missing_kind = self.method_edges(placement, state_id)
            edges = []
            if missing_kind is not None:
                edges.append((missing_kind, None, (gaps[0] if gaps else None), None, None, None))
            else:
                if gaps:
                    # One tied branch supplied no move. The other branches stay.
                    edges.append(("missing", None, gaps[0], None, None, None))
                if not self.white_moves.get(placement) and not white_legal(wk, bk, rook):
                    kind = "stalemate" if not white_in_check(wk, bk) else "white-mated"
                    edges.append((kind, None, None, None, None, None))
            for uci, rule, next_id, ok in candidates:
                if not ok:
                    if len(self.illegal_samples) < 8:
                        self.illegal_samples.append((self.fen(index), uci, rule))
                    edges.append(("illegal", uci, rule, None, None, None))
                    continue
                frm = chess.parse_square(uci[:2])
                to = chess.parse_square(uci[2:4])
                nwk, nrook = wk, rook
                if frm == wk:
                    nwk = to
                else:
                    nrook = to
                bpos = pack(nwk, bk, nrook)
                dests = self.black_moves.get(bpos)
                if dests is None:
                    dests = tuple(black_legal(nwk, bk, nrook))
                checked = black_in_check(nwk, bk, nrook)
                if not dests and checked:
                    edges.append(("mate", uci, rule, None, bpos, None))
                    continue
                if not dests and not checked:
                    edges.append(("stalemate", uci, rule, None, bpos, None))
                    continue
                for dest in dests:
                    if dest == nrook:
                        edges.append(("rook", uci, rule, chess.square_name(dest), bpos, None))
                        continue
                    child_place = pack(nwk, dest, nrook)
                    child = self.node(
                        child_place,
                        next_id,
                        ("go", uci, rule, chess.square_name(dest), index),
                    )
                    edges.append(("go", uci, rule, chess.square_name(dest), bpos, child))
                    if self.adj[child] is None:
                        stack.append(child)
            self.adj[index] = edges
            seen += 1
            if seen % 50000 == 0:
                print(f"expanded {seen} nodes, stack {len(stack)}", flush=True)
        print(f"expanded {seen} nodes; distinct {len(self.keys)}", flush=True)

    def fen(self, index: int) -> str:
        wk, bk, rook = unpack(self.keys[index][0])
        load(self.board, wk, bk, rook, chess.WHITE)
        return self.board.fen()


def analyze(explorer: Explorer, starts: list[int]) -> dict:
    n = len(explorer.keys)
    sys.setrecursionlimit(10000)
    color = [0] * n
    reaches_cycle = [False] * n
    cycle_example = []

    def mark_cycle(path: list[int], back_to: int) -> None:
        if cycle_example:
            return
        if back_to not in path:
            return
        start_at = path.index(back_to)
        cycle_example.extend(path[start_at:])
        cycle_example.append(back_to)

    def dfs_color(start: int) -> None:
        stack = [(start, 0)]
        path = []
        while stack:
            node, ei = stack[-1]
            edges = explorer.adj[node] or []
            if color[node] == 0:
                color[node] = 1
                path.append(node)
            if ei >= len(edges):
                color[node] = 2
                path.pop()
                stack.pop()
                continue
            stack[-1] = (node, ei + 1)
            edge = edges[ei]
            if edge[0] != "go":
                continue
            child = edge[5]
            if color[child] == 1:
                reaches_cycle[child] = True
                mark_cycle(path, child)
            elif color[child] == 0:
                stack.append((child, 0))

    root_state = explorer.intern_state(dict(krk_half.START_STATE))
    start_nodes = []
    for placement in starts:
        start_nodes.append(explorer.node_ids[(placement, root_state)])
    for start in start_nodes:
        if color[start] == 0:
            dfs_color(start)

    reverse: list[list[int]] = [[] for _ in range(n)]
    for index, edges in enumerate(explorer.adj):
        for edge in edges or []:
            if edge[0] == "go":
                reverse[edge[5]].append(index)
    queue = deque(i for i in range(n) if reaches_cycle[i])
    while queue:
        node = queue.popleft()
        for parent in reverse[node]:
            if not reaches_cycle[parent]:
                reaches_cycle[parent] = True
                queue.append(parent)

    dag = [i for i in range(n) if not reaches_cycle[i]]
    indeg = {i: 0 for i in dag}
    for index in dag:
        for edge in explorer.adj[index] or []:
            if edge[0] == "go" and not reaches_cycle[edge[5]]:
                indeg[edge[5]] += 1
    topo = deque(i for i in dag if indeg[i] == 0)
    order = []
    while topo:
        node = topo.popleft()
        order.append(node)
        for edge in explorer.adj[node] or []:
            if edge[0] != "go" or reaches_cycle[edge[5]]:
                continue
            indeg[edge[5]] -= 1
            if indeg[edge[5]] == 0:
                topo.append(edge[5])

    # fail bits, abstract max white moves, best edge index.
    # Length is measured from the node. The clock at a start is zero and
    # never resets on a mating line, so a branch longer than 50 fails the
    # node that plays it, and every ancestor start fails with it.
    fail_bits = [0] * n
    maxlen = [0] * n
    best_edge = [-1] * n
    pure_len = [0] * n
    pure_edge = [-1] * n
    for node in reversed(order):
        bits = 0
        all_mate = True
        pure = True
        longest = 0
        choice = -1
        pure_longest = 0
        pure_choice = -1
        edges = explorer.adj[node] or []
        for ei, edge in enumerate(edges):
            kind = edge[0]
            if kind == "mate":
                length = 1
            elif kind == "go":
                child = edge[5]
                if reaches_cycle[child]:
                    all_mate = False
                    pure = False
                    bits |= LOOP | REPEAT | FIFTY
                    continue
                child_bits = fail_bits[child]
                if child_bits & ~FIFTY:
                    all_mate = False
                    pure = False
                    bits |= child_bits
                    continue
                length = 1 + (pure_len[child] if child_bits else maxlen[child])
                if child_bits & FIFTY:
                    all_mate = False
                    bits |= FIFTY
            elif kind == "stalemate":
                all_mate = False
                pure = False
                bits |= STALEMATE
                continue
            elif kind == "rook":
                all_mate = False
                pure = False
                bits |= ROOK
                continue
            elif kind == "illegal":
                all_mate = False
                pure = False
                bits |= ILLEGAL
                continue
            elif kind == "white-mated":
                all_mate = False
                pure = False
                bits |= WHITE_MATED
                continue
            else:
                all_mate = False
                pure = False
                bits |= MISSING
                continue
            if length > pure_longest:
                pure_longest = length
                pure_choice = ei
            if length > 50:
                all_mate = False
                bits |= FIFTY
                continue
            if length > longest:
                longest = length
                choice = ei
        if pure and edges:
            pure_len[node] = pure_longest
            pure_edge[node] = pure_choice
        if all_mate and edges:
            fail_bits[node] = 0
            maxlen[node] = longest
            best_edge[node] = choice
        else:
            if not edges:
                bits |= MISSING
            fail_bits[node] = bits or MISSING
            maxlen[node] = 0
            best_edge[node] = -1

    # Piece-placement projections. An edge is a legal method continuation.
    # A cycle here is necessary for a repeated placement. It is not sufficient:
    # edges from different histories can meet. The exact test below keeps a
    # repetition only when one play from a start visits the placement three times.
    white_proj: dict[int, set[int]] = defaultdict(set)
    node_out: dict[int, set[int]] = {}
    node_in: dict[int, set[int]] = {}
    for index, edges in enumerate(explorer.adj):
        if not edges:
            continue
        src = explorer.keys[index][0]
        outs: set[int] = set()
        for edge in edges:
            bpos = edge[4]
            if bpos is not None:
                outs.add(bpos)
            if edge[0] != "go":
                continue
            white_proj[src].add(explorer.keys[edge[5]][0])
            node_in.setdefault(edge[5], set()).add(bpos)
        if outs:
            node_out[index] = outs
    black_proj: dict[int, set[int]] = defaultdict(set)
    for index, outs in node_out.items():
        ins = node_in.get(index)
        if not ins:
            continue
        for src_b in ins:
            black_proj[src_b].update(outs)

    print("projection graphs built", flush=True)
    white_cyclic = cyclic_nodes(white_proj)
    black_cyclic = cyclic_nodes(black_proj)
    print(
        f"projection white-cyclic {len(white_cyclic)} black-cyclic {len(black_cyclic)}",
        flush=True,
    )
    white_proj.clear()
    black_proj.clear()
    node_out.clear()
    node_in.clear()
    del white_proj, black_proj, node_out, node_in

    unexpanded = sum(1 for edges in explorer.adj if edges is None)
    dag_n = sum(1 for flag in reaches_cycle if not flag)
    edge_n = sum(len(edges or []) for edges in explorer.adj)
    print(
        f"edges {edge_n} states {len(explorer.state_dicts)} "
        f"topo {len(order)}/{dag_n} unexpanded {unexpanded}",
        flush=True,
    )
    return {
        "start_nodes": start_nodes,
        "fail_bits": fail_bits,
        "maxlen": maxlen,
        "best_edge": best_edge,
        "pure_len": pure_len,
        "pure_edge": pure_edge,
        "reaches_cycle": reaches_cycle,
        "cycle_path_nodes": cycle_example,
        "reverse": reverse,
        "topo_ok": len(order) == dag_n and unexpanded == 0,
        "unexpanded": unexpanded,
        "order_n": len(order),
        "dag_n": dag_n,
        "edge_n": edge_n,
        "white_cyclic": white_cyclic,
        "black_cyclic": black_cyclic,
    }


def finish_order(graph: dict[int, set[int]], nodes: list[int]) -> list[int]:
    color: set[int] = set()
    order: list[int] = []
    for start in nodes:
        if start in color:
            continue
        stack = [(start, False)]
        while stack:
            node, done = stack.pop()
            if done:
                order.append(node)
                continue
            if node in color:
                continue
            color.add(node)
            stack.append((node, True))
            for nxt in graph.get(node, ()):
                if nxt not in color:
                    stack.append((nxt, False))
    return order


def cyclic_nodes(graph: dict[int, set[int]]) -> set[int]:
    """Placements that lie on a directed cycle, including a self-loop."""
    nodes = set(graph)
    for dsts in graph.values():
        nodes.update(dsts)
    if not nodes:
        return set()
    order = finish_order(graph, list(nodes))
    transpose: dict[int, set[int]] = defaultdict(set)
    for src, dsts in graph.items():
        for dst in dsts:
            transpose[dst].add(src)
    seen: set[int] = set()
    cyclic: set[int] = set()
    for start in reversed(order):
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        comp = []
        while stack:
            node = stack.pop()
            comp.append(node)
            for nxt in transpose.get(node, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        if len(comp) > 1:
            cyclic.update(comp)
        elif comp[0] in graph.get(comp[0], ()):
            cyclic.add(comp[0])
    return cyclic


def longest_chains(members: list[int], into: dict[int, int]) -> dict[int, int] | None:
    """Longest chain of members on one path.

    into[m] is a bitmask of other members that can reach m. None means the
    reachability relation among these members is cyclic.
    """
    bit = {m: i for i, m in enumerate(members)}
    indeg = {m: into[m].bit_count() for m in members}
    queue = deque(m for m in members if indeg[m] == 0)
    topo = []
    while queue:
        member = queue.popleft()
        topo.append(member)
        flag = 1 << bit[member]
        for other in members:
            if other != member and into[other] & flag:
                indeg[other] -= 1
                if indeg[other] == 0:
                    queue.append(other)
    if len(topo) != len(members):
        return None
    chain = {m: 1 for m in members}
    for member in reversed(topo):
        flag = 1 << bit[member]
        best = 1
        for other in members:
            if other != member and into[other] & flag:
                best = max(best, 1 + chain[other])
        chain[member] = best
    return chain


def propagate_into(explorer: Explorer, members: list[int], blocked: list[bool]) -> dict[int, int]:
    """Bitmask, at each member, of the other members that reach it."""
    bit = {m: i for i, m in enumerate(members)}
    masks = {m: (1 << bit[m]) for m in members}
    queue = deque(members)
    queued = set(members)
    while queue:
        node = queue.popleft()
        queued.discard(node)
        mask = masks[node]
        for edge in explorer.adj[node] or []:
            if edge[0] != "go":
                continue
            child = edge[5]
            if blocked[child]:
                continue
            merged = masks.get(child, 0) | mask
            if merged != masks.get(child, 0):
                masks[child] = merged
                if child not in queued:
                    queued.add(child)
                    queue.append(child)
    return {m: masks.get(m, 0) & ~(1 << bit[m]) for m in members}


def mark_ancestors(reverse: list[list[int]], seeds: list[int]) -> set[int]:
    seen = set(seeds)
    queue = deque(seeds)
    while queue:
        node = queue.popleft()
        for parent in reverse[node]:
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)
    return seen


def path_between(adj, src: int, dst: int, blocked: list[bool]) -> list | None:
    if src == dst:
        return []
    prev = {src: None}
    queue = deque([src])
    while queue:
        node = queue.popleft()
        if node == dst:
            break
        for edge in adj[node] or []:
            if edge[0] != "go":
                continue
            child = edge[5]
            if child in prev or blocked[child]:
                continue
            prev[child] = (node, edge)
            queue.append(child)
    if dst not in prev:
        return None
    edges = []
    cur = dst
    while cur != src:
        parent, edge = prev[cur]
        edges.append(edge)
        cur = parent
    edges.reverse()
    return edges


def path_from_start(reverse, adj, start_set: set[int], target: int, blocked: list[bool]):
    if blocked[target]:
        return None
    if target in start_set:
        return target, []
    forward = {}
    seen = {target}
    queue = deque([target])
    origin = None
    while queue:
        node = queue.popleft()
        for parent in reverse[node]:
            if parent in seen or blocked[parent]:
                continue
            seen.add(parent)
            forward[parent] = node
            if parent in start_set:
                origin = parent
                queue.clear()
                break
            queue.append(parent)
    if origin is None:
        return None
    edges = []
    cur = origin
    while cur != target:
        nxt = forward[cur]
        edge = None
        for candidate in adj[cur] or []:
            if candidate[0] == "go" and candidate[5] == nxt:
                edge = candidate
                break
        if edge is None:
            return None
        edges.append(edge)
        cur = nxt
    return origin, edges


def successor(members, into, chain, bit, src):
    flag = 1 << bit[src]
    best = None
    best_chain = -1
    for other in members:
        if other != src and into[other] & flag and chain[other] > best_chain:
            best = other
            best_chain = chain[other]
    return best


def apply_repetition(explorer: Explorer, results: dict) -> dict:
    """Mark nodes that can reach a threefold repetition of a placement.

    Combined-state cycles are already non-terminating. This pass looks only
    at the acyclic part of that graph: the same piece placement under three
    different method states on one line.
    """
    blocked = results["reaches_cycle"]
    reverse = results["reverse"]
    start_set = set(results["start_nodes"])
    marked: set[int] = set()
    complete = True
    notes = []
    example = None
    white_tested = 0
    black_tested = 0

    by_place: dict[int, list[int]] = defaultdict(list)
    for index, (placement, _state) in enumerate(explorer.keys):
        if not blocked[index]:
            by_place[placement].append(index)

    def consider(members: list[int], side: str, placement: int, emitters=None) -> None:
        nonlocal complete, example, white_tested, black_tested
        if len(members) > 256:
            complete = False
            notes.append(f"{side} placement has {len(members)} method states; chain test skipped")
            return
        if side == "white":
            into = propagate_into(explorer, members, blocked)
            white_tested += 1
        else:
            into = propagate_black(explorer, emitters, blocked)
            black_tested += 1
        chain = longest_chains(members, into)
        if chain is None:
            complete = False
            notes.append(f"{side} reachability among one placement was cyclic")
            return
        seeds = [m for m in members if chain[m] >= 3]
        if not seeds:
            return
        marked.update(mark_ancestors(reverse, seeds))
        if example is None:
            example = build_example(
                explorer, results, start_set, blocked, members, into, chain, seeds[0], side, placement, emitters
            )

    for placement in results["white_cyclic"]:
        members = by_place.get(placement, [])
        if len(members) >= 3:
            consider(members, "white", placement)
            if white_tested and white_tested % 200 == 0:
                print(f"white threefold groups {white_tested}", flush=True)
    print(f"white threefold groups tested {white_tested}", flush=True)

    if results["black_cyclic"]:
        emitters_by_bpos: dict[int, dict[int, list]] = defaultdict(lambda: defaultdict(list))
        for index, edges in enumerate(explorer.adj):
            if blocked[index] or not edges:
                continue
            for edge in edges:
                if edge[0] != "go" or edge[4] not in results["black_cyclic"]:
                    continue
                if blocked[edge[5]]:
                    continue
                emitters_by_bpos[edge[4]][index].append(edge)
        for bpos, emitters in emitters_by_bpos.items():
            members = list(emitters)
            if len(members) >= 3:
                consider(members, "black", bpos, emitters)
    print(f"black threefold groups tested {black_tested}", flush=True)

    if not results["white_cyclic"] and not results["black_cyclic"]:
        notes.append(
            "Both placement projections are acyclic, so no line repeats a "
            "white-to-move or black-to-move placement."
        )
    elif complete:
        notes.append(
            "Projection cycles were checked on the real graph. A start is a "
            "repetition failure when one line reaches the same placement three times."
        )
    return {
        "complete": complete,
        "marked": marked,
        "example": example,
        "notes": notes,
        "white_tested": white_tested,
        "black_tested": black_tested,
    }


def propagate_black(explorer: Explorer, emitters: dict[int, list], blocked: list[bool]) -> dict[int, int]:
    members = list(emitters)
    bit = {m: i for i, m in enumerate(members)}
    masks: dict[int, int] = {}
    queue = deque()
    queued: set[int] = set()

    def push(node: int, mask: int) -> None:
        merged = masks.get(node, 0) | mask
        if node in masks and merged == masks[node]:
            return
        masks[node] = merged
        if node not in queued:
            queued.add(node)
            queue.append(node)

    for member, edges in emitters.items():
        flag = 1 << bit[member]
        for edge in edges:
            child = edge[5]
            if not blocked[child]:
                push(child, flag)
    while queue:
        node = queue.popleft()
        queued.discard(node)
        mask = masks[node]
        for edge in explorer.adj[node] or []:
            if edge[0] != "go" or blocked[edge[5]]:
                continue
            push(edge[5], mask)
    return {m: masks.get(m, 0) & ~(1 << bit[m]) for m in members}


def build_example(explorer, results, start_set, blocked, members, into, chain, seed, side, placement, emitters):
    bit = {m: i for i, m in enumerate(members)}
    second = successor(members, into, chain, bit, seed)
    third = successor(members, into, chain, bit, second) if second is not None else None
    if second is None or third is None:
        return None
    opened = path_from_start(results["reverse"], explorer.adj, start_set, seed, blocked)
    if opened is None:
        opened = path_from_start(results["reverse"], explorer.adj, start_set, seed, [False] * len(blocked))
    if opened is None:
        return None
    origin, prefix = opened
    if side == "white":
        mid = path_between(explorer.adj, seed, second, blocked)
        last = path_between(explorer.adj, second, third, blocked)
        if mid is None or last is None:
            return None
        steps = prefix + mid + last
        repeated = piece_fen(explorer.keys[third][0], chess.WHITE)
        return {
            "start": origin,
            "steps": steps,
            "cut_last_black": False,
            "repeated_fen": repeated,
            "side": "white",
            "note": "The position after this line has occurred three times with White to move.",
        }
    first_leave = leave_via(explorer, emitters, seed, second, blocked)
    second_leave = leave_via(explorer, emitters, second, third, blocked)
    third_edge = emitters[third][0] if emitters.get(third) else None
    if first_leave is None or second_leave is None or third_edge is None:
        return None
    edge0, mid0 = first_leave
    edge1, mid1 = second_leave
    steps = prefix + [edge0] + mid0 + [edge1] + mid1 + [third_edge]
    repeated = piece_fen(placement, chess.BLACK)
    return {
        "start": origin,
        "steps": steps,
        "cut_last_black": True,
        "repeated_fen": repeated,
        "side": "black",
        "note": "The position after White's last move has occurred three times with Black to move.",
    }


def leave_via(explorer, emitters, src, dst, blocked):
    for edge in emitters.get(src, []):
        child = edge[5]
        if child == dst:
            return edge, []
        mid = path_between(explorer.adj, child, dst, blocked)
        if mid is not None:
            return edge, mid
    return None


def piece_fen(placement: int, turn: bool = chess.WHITE) -> str:
    wk, bk, rook = unpack(placement)
    board = empty_board()
    load(board, wk, bk, rook, turn)
    return board.fen()


def pgn_of(explorer: Explorer, start: int, steps: list, result: str, cut_last_black: bool = False) -> str:
    wk, bk, rook = unpack(explorer.keys[start][0])
    board = empty_board()
    load(board, wk, bk, rook, chess.WHITE)
    fen = board.fen()
    san_parts = []
    move_no = 1
    last = len(steps) - 1
    for index, edge in enumerate(steps):
        kind, uci, rule, black_name = edge[0], edge[1], edge[2], edge[3]
        if not uci:
            san_parts.append("{" + str(kind) + "}")
            break
        move = chess.Move.from_uci(uci)
        san = _ORIG_SAN(board, move)
        board.push(move)
        comment = f" {{{rule}}}" if rule else ""
        if kind == "mate" or (cut_last_black and index == last):
            shown = san if san.endswith("#") or kind != "mate" else san + "#"
            san_parts.append(f"{move_no}. {shown}{comment}")
            break
        black = ""
        if black_name:
            bmove = chess.Move(board.king(chess.BLACK), chess.parse_square(black_name))
            try:
                bsan = _ORIG_SAN(board, bmove)
                board.push(bmove)
                black = f" {bsan}"
            except ValueError:
                black = f" {black_name}"
        san_parts.append(f"{move_no}. {san}{comment}{black}")
        move_no += 1
        if kind in ("stalemate", "rook", "illegal", "missing", "white-mated"):
            break
    body = " ".join(san_parts) + f" {result}"
    return (
        f'[Event "KRK half-board measurement"]\n'
        f'[Site "C:/temp/grok"]\n'
        f'[Date "2026.10.18"]\n'
        f'[White "Frozen method"]\n'
        f'[Black "Every legal reply"]\n'
        f'[Result "{result}"]\n'
        f'[SetUp "1"]\n'
        f'[FEN "{fen}"]\n\n'
        f"{body}\n"
    )


def reconstruct_best(explorer: Explorer, results: dict, start: int) -> list:
    steps = []
    node = start
    guard = 0
    while guard < 10000:
        guard += 1
        edge_i = results["best_edge"][node]
        if edge_i < 0:
            break
        edge = explorer.adj[node][edge_i]
        steps.append(edge)
        if edge[0] != "go":
            break
        node = edge[5]
    return steps


def first_failure_line(explorer: Explorer, results: dict, start: int) -> tuple[list, str]:
    steps = []
    node = start
    seen = set()
    while node not in seen and len(steps) < 400:
        seen.add(node)
        edges = explorer.adj[node] or []
        terminal = None
        for edge in edges:
            if edge[0] != "go":
                terminal = edge
                break
        if terminal is not None:
            steps.append(terminal)
            board = empty_board()
            wk, bk, rook = unpack(explorer.keys[node][0])
            load(board, wk, bk, rook, chess.WHITE)
            if terminal[1]:
                board.push(chess.Move.from_uci(terminal[1]))
            return steps, board.fen()
        going = None
        for edge in edges:
            if edge[0] != "go":
                continue
            child = edge[5]
            if results["reaches_cycle"][child] or results["fail_bits"][child]:
                going = edge
                break
        if going is None and results["pure_edge"][node] >= 0 and (results["fail_bits"][node] & FIFTY):
            going = edges[results["pure_edge"][node]]
        if going is None and results["best_edge"][node] >= 0:
            going = edges[results["best_edge"][node]]
        if going is None and edges:
            going = edges[0]
        if going is None:
            return steps, explorer.fen(node)
        steps.append(going)
        if going[0] != "go":
            return steps, explorer.fen(node)
        node = going[5]
    return steps, explorer.fen(node)


def install_speedups() -> None:
    def fget(self):
        cached = self.__dict__.get("_lm_cache")
        if cached is not None:
            return cached
        return _ORIG_LEGAL(self)

    def uci_san(self, move, *args, **kwargs):
        return move.uci()

    chess.Board.legal_moves = property(fget)
    chess.Board.san = uci_san


def restore_board_api() -> None:
    chess.Board.legal_moves = property(_ORIG_LEGAL)
    chess.Board.san = _ORIG_SAN


def sanity_line() -> None:
    board = chess.Board("5K1k/R7/8/8/8/8/8/8 w - - 0 1")
    state = dict(krk_half.START_STATE)
    for step in range(3):
        wk, bk, rook = krk_half.locate(board)
        ctx = krk_half.Ctx(board, wk, bk, rook, False)
        candidates, gaps = krk_half.drive(ctx, state)
        if not candidates:
            raise SystemExit(f"Q1 sanity: no move at step {step + 1}: {gaps}")
        board.push(chess.Move.from_uci(candidates[0]["uci"]))
        state = candidates[0]["next_state"]
        if step < 2:
            replies = list(board.legal_moves)
            if len(replies) != 1:
                raise SystemExit(f"Q1 sanity: expected one black reply, got {len(replies)}")
            board.push(replies[0])
        elif not board.is_checkmate():
            raise SystemExit("Q1 sanity: step 3 did not mate")
    print("q1 sanity ok", flush=True)


def self_test() -> None:
    assert cyclic_nodes({}) == set()
    assert cyclic_nodes({1: {2}, 2: {3}, 3: set()}) == set()
    assert cyclic_nodes({1: {1}}) == {1}
    assert cyclic_nodes({1: {2}, 2: {1}}) == {1, 2}
    reached = cyclic_nodes({1: {2}, 2: {3}, 3: {2}})
    assert reached == {2, 3}, reached
    chain = longest_chains([0, 1, 2], {0: 0, 1: 1 << 0, 2: (1 << 0) | (1 << 1)})
    assert chain == {0: 3, 1: 2, 2: 1}, chain
    diamond = longest_chains([0, 1, 2], {0: 0, 1: 0, 2: (1 << 0) | (1 << 1)})
    assert diamond[0] == 2 and diamond[1] == 2 and diamond[2] == 1
    print("self-test ok", flush=True)


def format_types(type_counts: dict) -> str:
    return "; ".join(f"{name}: {type_counts[name]}" for _mask, name in FAIL_NAME)


def main() -> int:
    started = time.perf_counter()
    self_test()
    paths = {
        "instructions.md": INSTRUCTIONS,
        "prompt.md": PROMPT,
        "reading.md": READING,
        "krk_half.py": SOURCE,
    }
    print("hash check", flush=True)
    for name, path in paths.items():
        digest = sha256(path)
        expect = FROZEN_HASHES[name]
        if digest != expect:
            print(f"HASH MISMATCH {name}: now {digest} frozen {expect}", flush=True)
            return 2
        print(f"{digest}  {name}", flush=True)
    sanity_line()

    board = empty_board()
    print("counting starts", flush=True)
    counted = count_starts(board)
    print(
        f"injections {counted['injections']} adjacent {counted['adjacent_kings']} "
        f"rook-checks {counted['rook_already_checks']} geo {counted['geometric']} "
        f"chess {counted['python_chess']} check-compared {counted['check_compared']} "
        f"mismatches {len(counted['mismatches'])}",
        flush=True,
    )
    if counted["mismatches"]:
        print(counted["mismatches"][:4], flush=True)
        raise SystemExit("legality generators disagree; measurement stopped")
    if counted["geometric"] != counted["python_chess"] or counted["geometric"] != counted["formula"]:
        raise SystemExit("start counts disagree")
    if counted["injections"] != 64 * 63 * 62:
        raise SystemExit("injection count is not 64*63*62")

    starts = sorted(counted["white_moves"])
    explorer = Explorer(board, counted["white_moves"], counted["black_moves"])
    explorer.use_move_cache = True
    install_speedups()
    print("expanding method graph", flush=True)
    try:
        explorer.expand_all(starts)
        print("analyzing", flush=True)
        results = analyze(explorer, starts)
        print("repetition", flush=True)
        repetition = apply_repetition(explorer, results)
    finally:
        restore_board_api()

    for node in repetition["marked"]:
        results["fail_bits"][node] |= REPEAT

    type_counts = {name: 0 for _mask, name in FAIL_NAME}
    success_L = []
    success_nodes = []
    failures = []
    for start in results["start_nodes"]:
        bits = results["fail_bits"][start]
        if results["reaches_cycle"][start]:
            bits |= LOOP | REPEAT | FIFTY
            results["fail_bits"][start] = bits
        if bits == 0:
            success_L.append(results["maxlen"][start])
            success_nodes.append(start)
        else:
            results["fail_bits"][start] = bits
            failures.append(start)
            for mask, name in FAIL_NAME:
                if bits & mask:
                    type_counts[name] += 1

    examined = len(starts)
    search_complete = bool(results["topo_ok"]) and repetition["complete"] and not counted["mismatches"]
    universal = len(success_L) if search_complete else None
    all_ok = search_complete and universal == examined
    maximum = max(success_L) if all_ok else None
    total_L = sum(success_L) if all_ok else 0
    mean = (total_L / universal) if all_ok and universal else None

    end_hashes = {name: sha256(path) for name, path in paths.items()}
    hashes_held = end_hashes == FROZEN_HASHES
    if not hashes_held:
        search_complete = False
        all_ok = False
        maximum = None
        mean = None

    priority = (MISSING, ILLEGAL, STALEMATE, ROOK, WHITE_MATED, LOOP, FIFTY, REPEAT)
    shown = None
    if failures:
        for mask in priority:
            chosen = [node for node in failures if results["fail_bits"][node] & mask]
            if chosen:
                shown = (min(chosen, key=lambda node: explorer.keys[node][0]), mask)
                break

    detail = ""
    if all_ok and success_nodes:
        best_start = min(
            (node for node in success_nodes if results["maxlen"][node] == maximum),
            key=lambda node: explorer.keys[node][0],
        )
        steps = reconstruct_best(explorer, results, best_start)
        length_ok = len(steps) == maximum and steps and steps[-1][0] == "mate"
        if not length_ok:
            search_complete = False
            all_ok = False
            maximum = None
            mean = None
            detail = (
                f"Longest-line reconstruction from `{piece_fen(explorer.keys[best_start][0])}` "
                f"produced {len(steps)} white moves; the recorded length was inconsistent, "
                "so the all-start maximum and mean are undefined.\n"
            )
        else:
            detail = (
                f"Longest line starts at `{piece_fen(explorer.keys[best_start][0])}` "
                f"and takes {maximum} white moves. "
                f"Ties between starts use the smallest packed placement.\n\n"
                f"```\n{pgn_of(explorer, best_start, steps, '1-0')}```\n"
            )
    elif shown is not None:
        start, mask = shown
        label = dict(FAIL_NAME)[mask]
        if mask == REPEAT and repetition["example"] is not None:
            ex = repetition["example"]
            detail = (
                f"Repetition from `{piece_fen(explorer.keys[ex['start']][0])}`. "
                f"{ex['note']} Repeated position: `{ex['repeated_fen']}`.\n\n"
                f"```\n{pgn_of(explorer, ex['start'], ex['steps'], '1/2-1/2', ex['cut_last_black'])}```\n"
            )
        else:
            fail_steps, fail_fen = first_failure_line(explorer, results, start)
            names = [name for bit, name in FAIL_NAME if results["fail_bits"][start] & bit]
            detail = (
                f"Failure from `{piece_fen(explorer.keys[start][0])}` "
                f"({', '.join(names)}). The displayed type is {label}.\n\n"
                f"Position at the failure: `{fail_fen}`\n\n"
                f"```\n{pgn_of(explorer, start, fail_steps, '*')}```\n"
            )

    cycle_text = ""
    if results["cycle_path_nodes"]:
        rows = []
        for node in results["cycle_path_nodes"]:
            placement, state_id = explorer.keys[node]
            state = explorer.state_dicts[state_id]
            rows.append(f"{piece_fen(placement)}  state {krk_half.state_compact(state)}")
        cycle_text = (
            "Repeated board and method state on a combined-state cycle:\n\n```\n"
            + "\n".join(rows)
            + "\n```\n"
        )

    cohort = ""
    if success_L and not all_ok and search_complete:
        cohort_max = max(success_L)
        cohort_sum = sum(success_L)
        cohort_mean = cohort_sum / len(success_L)
        cohort = (
            f"\nCohort of starts with no recorded failure: {len(success_L)} of {examined}. "
            f"Maximum L in that cohort: {cohort_max}. "
            f"Mean L in that cohort: {cohort_mean:.6f} ({cohort_sum}/{len(success_L)}). "
            "These starts have an empty failure set. The all-start maximum and mean stay undefined.\n"
        )
    elif success_L and not search_complete:
        cohort = (
            f"\nStarts with no detected failure bit: {len(success_L)} of {examined}. "
            "The draw check or the graph order is incomplete, so this cohort is not a certified mate count.\n"
        )

    def cell(value):
        return "undefined" if value is None else str(value)

    mean_text = "undefined" if mean is None else f"{mean:.6f} ({total_L}/{universal})"
    success_cell = str(len(success_L)) if search_complete else "undefined"
    complete_cell = "yes" if search_complete and hashes_held else "no"
    harness_hash = sha256(r"C:\temp\grok\measure.py")
    hash_rows = "\n".join(f"| `{name}` | `{FROZEN_HASHES[name]}` |" for name in FROZEN_HASHES)
    rep_notes = " ".join(repetition["notes"])
    q1_pack = pack(chess.parse_square("f8"), chess.parse_square("h8"), chess.parse_square("a7"))
    q1_node = explorer.node_ids.get((q1_pack, explorer.intern_state(dict(krk_half.START_STATE))))
    if q1_node is None:
        q1_text = "The canonical Q1 position was not in the graph."
    else:
        q1_text = (
            f"Canonical Q1 start `5K1k/R7/8/8/8/8/8/8 w - - 0 1` has failure bits "
            f"{results['fail_bits'][q1_node]} and recorded length {results['maxlen'][q1_node]}."
        )

    doc = f"""# KRK half-board measurement

Frozen before the search. Recomputed at the start of this run and again after it.

| File | SHA-256 |
| --- | --- |
{hash_rows}

End-of-run hashes match the freeze: {hashes_held}.

`prompt.md` is the stage-1 brief. The instruction input whose rules were implemented is `instructions.md`. The method source is `krk_half.py`. It was not edited for this run. The harness is `measure.py`, SHA-256 `{harness_hash}` at the time this file was written.

## How the starts were counted

White king, white rook and black king on three distinct squares, White to move, half-move clock zero, no castling rights, no en-passant square.

- Injective placements: {counted['injections']} = 64×63×62.
- Kings in contact (Chebyshev distance at most 1), rook on any other square: {counted['adjacent_kings']}. Counted here even if the rook also attacks the black king, so the next line does not include them.
- Kings apart, rook attacking the black king along a clear rank or file: {counted['rook_already_checks']}.
- Geometric legal starts: {counted['injections']} − {counted['adjacent_kings']} − {counted['rook_already_checks']} = {counted['formula']}.

python-chess `Board.status()` on those geometric placements, with clock 0 and empty castling and en-passant fields, accepted {counted['python_chess']}. White and black legal-move sets were compared with python-chess on every geometric start. Black replies in rook-check positions were compared on {counted['check_compared']} placements. Disagreements: {len(counted['mismatches'])}.

## Search

Every geometric start was expanded. At each White turn the frozen `krk_half.drive` selector supplied every candidate and the remembered state stored with that candidate. Every legal Black king reply was applied, including a capture of the rook. Phase, rule, play and sequence step are part of the graph node.

A gap returned beside other candidates is a missing move on that branch. The branches that do have moves are still explored.

Graph size: {len(explorer.keys)} nodes, {results['edge_n']} edges, {len(explorer.state_dicts)} method states. Combined-state cycles: {bool(results['cycle_path_nodes'])}. Topological order covers the acyclic nodes: {results['topo_ok']} ({results['order_n']}/{results['dag_n']}).

Repetition is the FIDE position: piece placement, side to move, no castling rights and no en-passant square. It is checked for the position White faces and the position Black faces. A draw by repetition is three occurrences of one of those positions on a single line. A combined-state cycle repeats forever, so those starts are also counted under repetition and the fifty-move limit.

{rep_notes}

White cyclic placements: {len(results['white_cyclic'])}. Black cyclic placements: {len(results['black_cyclic'])}. Groups tested for a real threefold: white {repetition['white_tested']}, black {repetition['black_tested']}.

The fifty-move limit uses the clock from the start. A mating line has no pawn move, and a rook capture is itself a failure, so the clock equals the ply count. Mate on White's 50th move is a mate. A line of 51 white moves can be claimed drawn before that move. The limit is applied to every branch, and a shorter branch does not cancel it.

Fallback legal-move computations for placements outside the start table: {explorer.fallback_legal}. Selector exceptions: {len(explorer.method_errors)}. {q1_text}

During the search, python-chess legal moves for each unchanging position were cached, and SAN generation inside the selector returned UCI. Move choice still comes from the frozen rules and from python-chess legality. PGN SAN below uses the original SAN routine.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | {examined} |
| Starts that mate under every choice and reply | {success_cell} |
| Maximum L(s) across all starts | {cell(maximum)} |
| Mean L(s), weighting each starting position once | {mean_text} |
| Failure types and number of affected starts | {format_types(type_counts)} |
| Exhaustive run and draw checks complete? | {complete_cell} |

Failure counts overlap. A start may be in more than one type. The type counts are not a partition of the failing starts.
{cohort}
{detail}
{cycle_text}
## Untested interpretations

Only the frozen reading in `reading.md` was executed. These recorded alternatives were not separate runs:

- B1 keeping only the globally smaller of the two cage types.
- Running B1 even after Black's reply has already made a cage.
- Restarting at Q1 on every White turn.
- A king target defined without the knight-move condition.
- "Farther" measured by king distance, with both ends kept when that distance ties.
- Holding the king outside both cages when both exist.
- Fixing the three corner-mate squares before Black replies.
- A waiting move that aims at the king target. FR6 and FF6 were executed as written, and the target sentence was not turned into a second rule.

No author result or author implementation was consulted.

## Command

```
python measure.py
```

The selector file hashed above is the one this command imports. Elapsed seconds: {time.perf_counter() - started:.1f}.
"""
    out = r"C:\temp\grok\measurement.md"
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(doc)
    print(doc)
    print(f"wrote {out}", flush=True)
    return 0 if hashes_held else 2


if __name__ == "__main__":
    sys.exit(main())
