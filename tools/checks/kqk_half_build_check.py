"""Check the proposed KQK half-board B1--B3 against every choice and reply.

B1 excludes capture and stalemate BEFORE taking minimum depth on each axis.
B2/B3 require an unattacked destination, with no implicit stalemate filter.
Only the queen moves. Existing geometric cages skip this phase. Success means
a safe cage after a reply, or checkmate; this is not a full-method mate proof.
"""

import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

from kqk_half_startup_check import board_at, cages, outcome

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import SOURCE_FILES, source_digest

DEPENDENCIES = ("tools/checks/kqk_half_build_check.py",
                "tools/checks/kqk_half_startup_check.py", "tools/method_tools.py")


def empty_edge(square, king, black):
    return any((square % 8 == e and king % 8 != e and black % 8 != e)
               or (square // 8 == e and king // 8 != e and black // 8 != e)
               for e in (0, 7))


def corner(square):
    return square % 8 in (0, 7) and square // 8 in (0, 7)


def build_moves(king, queen, black, mode="full"):
    """Literal queen adaptation, preserving every permitted minimum/tie."""
    board = board_at(king, queen, black, chess.WHITE)
    queens = [m for m in board.legal_moves if m.from_square == queen]
    candidates = []
    for move in queens:
        cs = cages(king, move.to_square, black)
        if cs and outcome(king, move.to_square, black)[0] in ("continue", "mate"):
            candidates.append((move, cs))
    selected = set()
    for axis in ("rank", "file"):
        minimum = min((d for _, cs in candidates for a, d in cs if a == axis),
                      default=None)
        selected.update(m for m, cs in candidates if (axis, minimum) in cs)
    if selected:
        return "B1", sorted(selected, key=lambda m: m.uci())
    already_edge = corner(queen) or empty_edge(queen, king, black)
    if mode == "without_b3" and already_edge:
        return "gap", []
    to_corner = already_edge and mode == "full"
    return ("B3" if to_corner else "B2"), [m for m in queens
            if chess.square_distance(m.to_square, black) > 1
            and (corner(m.to_square) if to_corner
                 else empty_edge(m.to_square, king, black))]


def transitions(position, rule, moves):
    """A terminal child of None is success, a string is a failure."""
    king, queen, black = position
    edges = []
    for move in moves:
        result, replies = outcome(king, move.to_square, black)
        if result in ("capture", "stalemate"):
            edges.append((move.uci(), "-", result))
        elif result == "mate":
            edges.append((move.uci(), "-", None))
        else:
            for reply in replies:
                child = (king, move.to_square, reply)
                # B1 must retain the cage; this also verifies both selectable axes.
                if rule == "B1":
                    before = {a for a, _ in cages(king, move.to_square, black)}
                    after = {a for a, _ in cages(*child)}
                    assert before <= after
                edges.append((move.uci(), chess.square_name(black) + chess.square_name(reply),
                              None if cages(*child) else child))
    if not moves:
        edges.append(("-", "-", "gap"))
    return edges


def solve(nodes):
    """Universal termination: every White choice and every Black reply must end."""
    parents, remaining, worst, values = defaultdict(list), {}, defaultdict(int), {}
    queue = deque()
    for position, (_, edges) in nodes.items():
        children = {child for _, _, child in edges if child is not None}
        remaining[position] = len(children)
        for child in children:
            if isinstance(child, tuple):
                assert child in nodes, child
                parents[child].append(position)
        if not children:
            values[position] = 1
            queue.append(position)
    while queue:
        child = queue.popleft()
        for parent in parents[child]:
            worst[parent] = max(worst[parent], values[child])
            remaining[parent] -= 1
            if remaining[parent] == 0:
                values[parent] = 1 + worst[parent]
                queue.append(parent)
    return values


def witness(nodes, values, start):
    """Retain a longest line, or a failure/cycle if universal termination fails."""
    seen, line, current = {}, [], start
    while current is not None:
        if current in seen:
            return {"line": line, "cycle_returns_to_step": seen[current]}
        seen[current] = len(line)
        rule, edges = nodes[current]
        if current in values:
            edge = max(edges, key=lambda e: values.get(e[2], 0))
        else:
            edge = next(e for e in edges if e[2] is not None and e[2] not in values)
        move, reply, child = edge
        line.append({"fen": board_at(*current, chess.WHITE).fen(),
                     "rule": rule, "queen_move": move, "black_reply": reply})
        if isinstance(child, str):
            return {"line": line, "failure": child}
        current = child
    return {"line": line, "result": "cage or mate"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "target/kqk-half-build.json")
    args = parser.parse_args()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                     text=True).strip()
    hashes = {}
    for relative in (*SOURCE_FILES, *DEPENDENCIES):
        retained = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b"\r\n", b"\n")
        assert retained.replace(b"\r\n", b"\n") == actual, relative
        if relative in DEPENDENCIES:
            hashes[relative] = hashlib.sha256(actual).hexdigest()

    nodes, rule_counts = {}, Counter()
    starts = skipped = 0
    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            if king == queen:
                continue
            for black in chess.SQUARES:
                if black in (king, queen) or chess.square_distance(king, black) <= 1:
                    continue
                board = board_at(king, queen, black, chess.WHITE)
                if not board.is_valid():
                    continue
                starts += 1
                if cages(king, queen, black):
                    skipped += 1
                    continue
                p = king, queen, black
                rule, moves = build_moves(*p)
                nodes[p] = rule, transitions(p, rule, moves)
                rule_counts[rule] += 1
    assert starts == 144508 and len(nodes) == 74060
    variants = {}
    for mode in ("full", "without_b3", "repeat_edge"):
        graph = {}
        for p, (rule, edges) in nodes.items():
            if mode == "full" or rule != "B3":
                graph[p] = rule, edges
            else:
                r, moves = build_moves(*p, mode)
                graph[p] = r, transitions(p, r, moves)
        values = solve(graph)
        failed = [p for p in graph if p not in values]
        maximum = max(values.values(), default=None)
        variants[mode] = {
            "universally_successful_uncaged_starts": len(values),
            "unresolved_or_failed_uncaged_starts": len(failed),
            "maximum_white_moves_successful_starts": maximum,
            "white_move_bound_distribution": dict(sorted(Counter(values.values()).items())),
            "failure_edges": dict(Counter(c for _, edges in graph.values()
                                          for _, _, c in edges if isinstance(c, str))),
            "example": witness(graph, values, failed[0] if failed else
                               next(p for p in graph if values[p] == maximum)),
        }

    # Daniel's supplied position and the two specified replies.
    supplied = tuple(map(chess.parse_square, ("c4", "g4", "a4")))
    r, moves = build_moves(*supplied)
    assert r == "B2" and chess.Move.from_uci("g4h4") in moves
    supplied_result = {"initial_rule": r, "initial_choices": [m.uci() for m in moves]}
    for black in ("a3", "a5"):
        p = chess.C4, chess.H4, chess.parse_square(black)
        r, moves = build_moves(*p)
        assert r == "B3"
        supplied_result[black] = {"rule": r, "choices": [m.uci() for m in moves],
                                 "full_procedure_white_moves_remaining": solve(nodes).get(p)}

    result = {
        "scope": "Phase one only; safe cage or checkmate, not a full mating method.",
        "code_and_checker_commit": commit,
        "contextual_runtime_source_identity": source_digest(),
        "checker_and_dependency_sha256_lf": hashes,
        "python_chess_version": chess.__version__,
        "legal_starts": starts, "already_caged_skipping_phase": skipped,
        "uncaged_starts": len(nodes), "selected_rule_counts": dict(rule_counts),
        "variants": variants, "daniel_example": supplied_result,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
