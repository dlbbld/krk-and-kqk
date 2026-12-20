"""Isolated King-Pursuit experiment. Rh1, then cut before choosing the side.

Run from the repository root. Use --pgn FILE to save example games, or
--all for the full comparison with the separate Rc8 experiment.
"""
import argparse
from collections import Counter
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import chess
import chess.pgn

import krk_king_pursuit_all_starts as base
import krk_king_pursuit_rc8_experiment as rc8

DESIGN = (Path(__file__).resolve().parents[2] / "decisions" / "evidence"
          / "krk-king-pursuit-edge-plan-experiment" / "designs" / "daniel.py")
spec = spec_from_file_location("daniel_edge", DESIGN)
edge = module_from_spec(spec)
spec.loader.exec_module(edge)
START = (chess.A1, chess.D1, chess.C2, None)


def reverse(way):
    x, y, kind = way
    return (-x, y, kind) if kind == "rank" else (x, -y, kind)


def opening(king, rook, black):
    # In the example, "along" is distance from the a-file, depth from rank 1.
    if not base.in_corner(king):
        return None
    for way in base.PUSHES:
        if base.view(king, way) != (7, 0):
            continue
        across, along = base.view(black, way)
        depth = 7 - across
        far = base.square_at(7, 7, way)
        if rook != far:
            if (along, depth) == (2, 1) and base.moves(king, rook, black).get((king, far)) is not None:
                return "far corner", [(king, far, None)]
            continue
        if (along, depth) == (1, 2):  # ...Kb3. Cut beside the nearer edge.
            x, y, kind = way
            turned = (-x, -y, "file" if kind == "rank" else "rank")
            return "short cut", [(king, base.square_at(7, 2, way), ("E", turned))]
        if along in (2, 3) and depth in (1, 2):
            stage = "middle" if depth == 2 else "E"
            return "cut", [(king, base.square_at(across - 1, 7, way), (stage, way))]
    return None


def take_middle(king, rook, black, way):
    """On the three-rank strip, step into rank 2, or shadow Black on rank 1."""
    _, x = base.view(king, way)
    rank, u = base.view(black, way)
    direction = way if u > x else reverse(way)
    if rank == 6:
        return "tighten", [(king, base.square_at(5, 7, way), ("E", direction))]
    step = 1 if u > x else -1
    # Choose the closest reachable file at least two files from Black.
    gap = abs(u - x)
    target = x + step if gap > 2 else x if gap == 2 else x - step
    if gap == 1 and target <= 0:
        return "shadow", [(base.square_at(7, u, way), rook, ("middle", way))]
    return "middle rank", [(base.square_at(6, target, way), rook, ("E", direction))]


def rule_moves(king, rook, black, mode=None):
    if mode is None:
        label, options = rc8.rule_moves(king, rook, black)
        if label != "mate":
            entry = opening(king, rook, black)
            if entry:
                return entry
        return label, options
    if mode[0] == "middle":
        return take_middle(king, rook, black, mode[1])
    if mode[0] != "E":
        return rc8.rule_moves(king, rook, black, mode)
    label, options = edge.rule_moves(king, rook, black, mode)
    if label == "E.6 king walk":
        # The rook can cut on our king's line if it lands beyond Black.
        way = mode[1]
        kx, _ = base.view(king, way)
        rx, ry = base.view(rook, way)
        bx, by = base.view(black, way)
        if (kx, rx, bx) == (6, 5, 7) and ry >= by + 2:
            target = base.square_at(6, ry, way)
            if base.moves(king, rook, black).get((king, target)) is not None:
                return "cut level with our king", [(king, target, mode)]
    return label, options


def solve(selector):
    active = set()
    graph = {}
    stages = {}

    def node(a, r, b, mode, black_turn=False):
        board = a + 64*r + 4096*b + 262144*black_turn
        if mode is None:
            tag = stage = 0
        else:
            stage = {"middle": 1, "E": 2, "front": 3, "back": 4,
                     "first": 6, "fourth": 7}.get(mode[0], 5)
            tag = 1 + 8*(stage - 1) + base.PUSHES.index(mode if stage == 5 else mode[1])
        stages[board] = stages.get(board, 0) | (1 << tag)
        return board + 524288*tag

    @lru_cache(None)
    def visit(state):
        if state in active:
            raise ValueError(("cycle", state))
        active.add(state)
        source = node(*state)
        graph[source] = []
        total = before = 0
        for (a, r, q), children in rc8.successors(state, selector):
            mid = node(a, r, state[2], q, True)
            graph[source].append(mid)
            graph[mid] = tuple(node(*child) for child in children)
            for child in children:
                length, setup = visit(child)
                total = max(total, length)
                if q is None:
                    before = max(before, 1 + setup)
        active.remove(state)
        return 1 + total, before

    def check():
        # A push may return to cage play. In an acyclic graph three visits to
        # one board require three distinct (phase, orientation) tags on one path.
        candidates = [b for b, mask in stages.items() if mask.bit_count() >= 3]
        # Use one bit per board. Bound the size of each cached pair, even
        # where many different phase histories lead to the same position.
        for start in range(0, len(candidates), 2048):
            bits = {b: 1 << i for i, b in enumerate(candidates[start:start + 2048])}

            @lru_cache(None)
            def suffix(v):
                once = twice = 0
                for child in graph[v]:
                    x, y = suffix(child)
                    once |= x
                    twice |= y
                board = v % 524288
                flag = bits.get(board, 0)
                if flag & twice:
                    raise ValueError(("threefold", board))
                # Count only this node and a matching descendant, never
                # two occurrences from mutually exclusive continuations.
                return once | flag, twice | (once & flag)

            for v in graph:
                suffix(v)
            suffix.cache_clear()
        print("No cycle or threefold on either turn.", len(graph), "nodes.")
        graph.clear()
        stages.clear()
    return visit, check


def all_starts(visit):
    # Compare only where a change is reachable. In an unchanged subtree
    # the two selectors have the same moves all the way to mate.
    @lru_cache(None)
    def compare(state):
        if state[3] is not None:
            return visit(state)[0]
        if opening(*state[:3]):
            return previous(state)
        return 1 + max((compare(child)
                        for _, children in rc8.successors(state, rc8.rule_moves)
                        for child in children), default=0)

    @lru_cache(None)
    def previous(state):
        return 1 + max((previous(child)
                        for _, children in rc8.successors(state, rc8.rule_moves)
                        for child in children), default=0)

    totals, setup, changes = Counter(), Counter(), Counter()
    longest = 0
    for a in chess.SQUARES:
        for r in chess.SQUARES:
            for b in chess.SQUARES:
                if len({a, r, b}) < 3 or not base.position(a, r, b).is_valid():
                    continue
                state = (a, r, b, None)
                n, t = visit(state)
                totals[n] += 1
                setup[t] += 1
                changes[n - compare(state)] += 1
                if n > longest:
                    longest, witness = n, state
        if len(base._moves) > 25000:
            base._moves.clear()
        if a % 16 == 15:
            print("Starts checked", sum(totals.values()), flush=True)
    if sum(totals.values()) != base.STARTS:
        raise ValueError("wrong start count")
    for title, counts in [("mate", totals), ("before cut, push or mate", setup)]:
        print(title, "max, count at max, mean", max(counts), counts[max(counts)],
              sum(n*c for n,c in counts.items()) / base.STARTS)
    print("Changes from Rc8", sorted(changes.items()))
    return witness

def game(start, visit, title, prefix="", selector=rule_moves):
    result = chess.pgn.Game()
    board = base.position(*start[:3])
    result.setup(board)
    result.headers.update(Event=title, White="King-Pursuit trial", Black="Defence", Result="1-0")
    node = result
    tokens = iter(prefix.split())
    state = start
    while not board.is_checkmate():
        a, r, b, mode = state
        label, _ = selector(*state)
        white, black = next(tokens, None), next(tokens, None)
        choices = []
        for (x, y, q), children in rc8.successors(state, selector):
            move = chess.Move(a, x) if x != a else chess.Move(r, y)
            if white and white != board.san(move):
                continue
            if not children and not black:
                choices.append((0, move, None, None))
            for child in children:
                reply = chess.Move(b, child[2])
                if not black or black == "K" + chess.square_name(child[2]):
                    choices.append((visit(child)[0], move, reply, child))
        _, move, reply, state = max(choices, key=lambda t: t[0])
        node = node.add_variation(move)
        if label in ("far corner", "short cut", "cut", "tighten", "shadow",
                     "middle rank", "cut level with our king", "new cut", "take middle",
                     "keep cut", "slide away", "approach", "narrow"):
            node.comment = label.capitalize()
        board.push(move)
        if reply:
            node = node.add_variation(reply)
            board.push(reply)
    if next(tokens, None):
        raise ValueError("unused prefix")
    print(title, board.fullmove_number, result.board().variation_san(result.mainline_moves()))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pgn", type=Path)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    visit, check = solve(rule_moves)
    print("Ka1 Rd1 Kc2: longest and setup", visit(START))
    games = [game(START, visit, "After 1.Rh1 " + reply, "Rh1 " + reply)
             for reply in ("Kb3", "Kc3", "Kd2", "Kd3")]
    if args.all:
        witness = all_starts(visit)
        games.append(game(witness, visit, "A longest game across all starts"))
    check()
    if args.pgn:
        args.pgn.write_text("\n\n".join(map(str, games)) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
