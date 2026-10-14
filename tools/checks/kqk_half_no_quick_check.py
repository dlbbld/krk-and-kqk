"""Investigate omission of phase zero in a literal queen half-board draft.

Use the verified B1--B3 proposal and the rook's core FR1--FR6/FF1--FF6 with
queen legality. Tightening may use any queen move meeting the written cage
condition. All other queen rules retain their stated rank/file movement.
Only B1 has the agreed stalemate exclusion. No early-mate override is added.
The separate corner-start cohort identifies startup issues independently of
ordinary-rule failures elsewhere. No production controller is changed.
"""

import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

from kqk_half_build_check import build_moves
from kqk_half_startup_check import board_at, cages

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import SOURCE_FILES, source_digest

DEPENDENCIES = ("tools/checks/kqk_half_no_quick_check.py",
                "tools/checks/kqk_half_build_check.py",
                "tools/checks/kqk_half_startup_check.py", "tools/method_tools.py")


def frame(square, axis, positive):
    x, y = square % 8, square // 8
    if axis == "file":
        x, y = y, x
    return x, y if positive else 7 - y


def unframe(x, y, axis, positive):
    if not positive:
        y = 7 - y
    if axis == "file":
        x, y = y, x
    return x + 8 * y


def ordinary_moves(king, queen, black, axis):
    """Select the first ordinary rule; do not repair illegal or drawing moves."""
    board = board_at(king, queen, black, chess.WHITE)
    legal = list(board.legal_moves)
    prefix = "FR" if axis == "rank" else "FF"
    depth = dict(cages(king, queen, black)).get(axis)
    if depth is None:
        return prefix + "-lost-cage", []
    positive = (king // 8 < black // 8 if axis == "rank"
                else king % 8 < black % 8)
    kx, ky = frame(king, axis, positive)
    qx, qy = frame(queen, axis, positive)
    bx, by = frame(black, axis, positive)
    queens = [m for m in legal if m.from_square == queen]
    tighten = [(m, dict(cages(king, m.to_square, black)).get(axis)) for m in queens
               if chess.square_distance(m.to_square, black) > 1]
    tighten = [(m, d) for m, d in tighten if d is not None and d < depth]
    if tighten:
        smallest = min(d for _, d in tighten)
        return prefix + "1", [m for m, d in tighten if d == smallest]
    far = 7 if bx <= 3 else 0
    along_end = chess.Move(queen, unframe(far, qy, axis, positive))
    advance = unframe(qx, qy + 1, axis, positive) if qy < 7 else None
    if qy + 1 < by and advance not in (None, king, black) and chess.square_distance(advance, black) == 1:
        return prefix + "2", [along_end] if along_end in legal else []
    if chess.square_distance(queen, black) == 1:
        return prefix + "3", [along_end] if along_end in legal else []
    if kx == bx and by - ky == 2:
        check = chess.Move(queen, unframe(qx, by, axis, positive))
        return prefix + "4", [check] if check in legal else []
    tx, ty = bx + (1 if bx <= 3 else -1), qy - 1
    if (kx, ky) != (tx, ty):
        sign = lambda n: (n > 0) - (n < 0)
        approach = chess.Move(king, unframe(kx + sign(tx - kx), ky + sign(ty - ky), axis, positive))
        return prefix + "5", [approach] if approach in legal else []
    waiting_file = (1 if far == 0 else 6) if qx == far else far
    wait = chess.Move(queen, unframe(waiting_file, qy, axis, positive))
    return prefix + "6", [wait] if wait in legal else []


def initial_states(position):
    axes = [a for a, _ in cages(*position)]
    return [(*position, a) for a in axes] if axes else [(*position, None)]


def policy(state):
    king, queen, black, axis = state
    return (build_moves(king, queen, black) if axis is None else
            ordinary_moves(king, queen, black, axis))


def edges_for(state, rule, moves):
    """Retain each White action and every Black reply, including failures."""
    king, queen, black, axis = state
    board = board_at(king, queen, black, chess.WHITE)
    edges = []
    for move in moves:
        assert move in board.legal_moves
        nk, nq = (move.to_square, queen) if move.from_square == king else (king, move.to_square)
        after = board.copy(stack=False)
        after.push(move)
        replies = list(after.legal_moves)
        if not replies:
            edges.append((move.uci(), "-", None if after.is_check() else "stalemate"))
        for reply in replies:
            if reply.to_square == nq:
                edges.append((move.uci(), reply.uci(), "queen capture"))
                continue
            position = nk, nq, reply.to_square
            if axis is None:
                next_states = initial_states(position)
            elif axis in dict(cages(*position)):
                next_states = [(*position, axis)]
            else:
                next_states = ["held cage lost"]
            for child in next_states:
                edges.append((move.uci(), reply.uci(), child))
    if not moves:
        edges.append(("-", "-", "move gap"))
    return edges


def universal_values(nodes):
    parents, remaining, worst, values = defaultdict(list), {}, defaultdict(int), {}
    queue = deque()
    for state, (_, edges) in nodes.items():
        children = {c for _, _, c in edges if c is not None}
        remaining[state] = len(children)
        for child in children:
            if isinstance(child, tuple):
                assert child in nodes
                parents[child].append(state)
        if not children:
            values[state] = 1
            queue.append(state)
    while queue:
        child = queue.popleft()
        for parent in parents[child]:
            worst[parent] = max(worst[parent], values[child])
            remaining[parent] -= 1
            if remaining[parent] == 0:
                values[parent] = 1 + worst[parent]
                queue.append(parent)
    return values


def line(nodes, values, start):
    current, seen, steps = start, {}, []
    while current is not None:
        if current in seen:
            return {"steps": steps, "cycle_returns_to_step": seen[current]}
        seen[current] = len(steps)
        rule, edges = nodes[current]
        if current in values:
            move, reply, child = max(edges, key=lambda e: values.get(e[2], 0))
        else:
            move, reply, child = next(e for e in edges if e[2] is not None and e[2] not in values)
        steps.append({"fen": board_at(*current[:3], chess.WHITE).fen(), "axis": current[3],
                      "rule": rule, "white_move": move, "black_reply": reply})
        if isinstance(child, str):
            return {"steps": steps, "failure": child}
        current = child
    return {"steps": steps, "result": "checkmate"}


def corner_opposition(king, black):
    return (black % 8 in (0, 7) and black // 8 in (0, 7)
            and chess.square_distance(king, black) == 2
            and (king % 8 == black % 8 or king // 8 == black // 8))


def rook_quick_shape(king, queen, black):
    if not corner_opposition(king, black):
        return False
    return (abs(queen % 8 - black % 8) == 1 if king % 8 == black % 8
            else abs(queen // 8 - black // 8) == 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "target/kqk-half-no-quick.json")
    args = parser.parse_args()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in (*SOURCE_FILES, *DEPENDENCIES):
        retained = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b"\r\n", b"\n")
        assert retained.replace(b"\r\n", b"\n") == actual, relative
        if relative in DEPENDENCIES:
            hashes[relative] = hashlib.sha256(actual).hexdigest()
    roots, nodes, corner_starts, old_starts = {}, {}, [], []
    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            if king == queen:
                continue
            for black in chess.SQUARES:
                if black in (king, queen) or chess.square_distance(king, black) <= 1:
                    continue
                position = king, queen, black
                if not board_at(*position, chess.WHITE).is_valid():
                    continue
                states = initial_states(position)
                roots[position] = states
                for state in states:
                    rule, moves = policy(state)
                    nodes[state] = rule, edges_for(state, rule, moves)
                if corner_opposition(king, black):
                    corner_starts.append(position)
                if rook_quick_shape(king, queen, black):
                    old_starts.append(position)
    assert len(roots) == 144508 and len(corner_starts) == 376 and len(old_starts) == 48
    values = universal_values(nodes)

    def cohort(positions):
        successful = [p for p in positions if all(s in values for s in roots[p])]
        failures = [p for p in positions if any(s not in values for s in roots[p])]
        return {"starts": len(positions), "universally_mating_starts": len(successful),
                "failed_or_unresolved_starts": len(failures),
                "maximum_white_moves_successful_starts": max(
                    (max(values[s] for s in roots[p]) for p in successful), default=None),
                "example": line(nodes, values, next(s for s in roots[failures[0]] if s not in values))
                if failures else line(nodes, values, max(
                    (s for p in successful for s in roots[p]), key=values.get))}

    direct = Counter()
    examples = {}
    for state, (rule, edges) in nodes.items():
        for _, _, child in edges:
            if isinstance(child, str):
                direct[rule + ": " + child] += 1
                examples.setdefault(rule + ": " + child, line(nodes, values, state))
    result = {"scope": "Literal queen adaptation, no phase zero, only B1 excludes stalemate.",
              "code_and_checker_commit": commit,
              "contextual_runtime_source_identity": source_digest(),
              "checker_and_dependency_sha256_lf": hashes,
              "python_chess_version": chess.__version__, "method_states": len(nodes),
              "all_starts": cohort(list(roots)), "corner_opposition_starts": cohort(corner_starts),
              "original_rook_startup_shapes": cohort(old_starts),
              "direct_failure_edges_by_rule": dict(sorted(direct.items())),
              "direct_failure_examples": examples}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
