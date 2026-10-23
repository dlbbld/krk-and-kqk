"""Exclude stalemate candidates globally in the experimental queen half-board.

Filtering occurs before FR1/FF1 depth minimization and before choosing the
first rule that supplies a move. An empty rule supplies nothing; the remaining
existing rules are tried in order. There is no new fallback, early-mate search,
phase zero or optional axis switch. Availability and eventual mate are measured
separately, so a cycle cannot be concealed by complete local move coverage.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

from kqk_half_build_check import build_moves
from kqk_half_startup_check import board_at, cages, outcome
from kqk_half_no_quick_check import (
    edges_for, frame, initial_states, line, policy as baseline_policy,
    unframe, universal_values,
)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import SOURCE_FILES, source_digest

DEPENDENCIES = (
    "tools/checks/kqk_half_no_stalemate_check.py",
    "tools/checks/kqk_half_no_quick_check.py",
    "tools/checks/kqk_half_build_check.py",
    "tools/checks/kqk_half_startup_check.py", "tools/method_tools.py",
)


def nonstalemating(king, queen, black, move):
    nk, nq = ((move.to_square, queen) if move.from_square == king
              else (king, move.to_square))
    return outcome(nk, nq, black)[0] != "stalemate"


def ordinary_candidates(king, queen, black, axis):
    """Supply each rule's legal geometric candidates, before global filtering."""
    legal = list(board_at(king, queen, black, chess.WHITE).legal_moves)
    prefix = "FR" if axis == "rank" else "FF"
    depth = dict(cages(king, queen, black)).get(axis)
    if depth is None:
        return [(prefix + "-lost-cage", [])]
    positive = (king // 8 < black // 8 if axis == "rank"
                else king % 8 < black % 8)
    kx, ky = frame(king, axis, positive)
    qx, qy = frame(queen, axis, positive)
    bx, by = frame(black, axis, positive)
    tightening = [m for m in legal if m.from_square == queen
                  and chess.square_distance(m.to_square, black) > 1
                  and (d := dict(cages(king, m.to_square, black)).get(axis)) is not None
                  and d < depth]
    far = 7 if bx <= 3 else 0
    along_end = chess.Move(queen, unframe(far, qy, axis, positive))
    advance = unframe(qx, qy + 1, axis, positive) if qy < 7 else None
    threatened_advance = (qy + 1 < by and advance not in (None, king, black)
                          and chess.square_distance(advance, black) == 1)
    attacked = chess.square_distance(queen, black) == 1
    check = chess.Move(queen, unframe(qx, by, axis, positive))
    opposition = kx == bx and by - ky == 2
    tx, ty = bx + (1 if bx <= 3 else -1), qy - 1
    sign = lambda n: (n > 0) - (n < 0)
    approach = chess.Move(king, unframe(kx + sign(tx - kx), ky + sign(ty - ky), axis, positive))
    needs_approach = (kx, ky) != (tx, ty)
    waiting_file = (1 if far == 0 else 6) if qx == far else far
    wait = chess.Move(queen, unframe(waiting_file, qy, axis, positive))
    return [
        (prefix + "1", tightening),
        (prefix + "2", [along_end] if threatened_advance and along_end in legal else []),
        (prefix + "3", [along_end] if attacked and along_end in legal else []),
        (prefix + "4", [check] if opposition and check in legal else []),
        (prefix + "5", [approach] if needs_approach and approach in legal else []),
        (prefix + "6", [wait] if wait in legal else []),
    ]


def filtered_policy(state, exclude_stalemate=True):
    king, queen, black, axis = state
    if axis is None:
        rule, moves = build_moves(king, queen, black)
        # B1 already filters before minimization. B2 and B3 are mutually
        # exclusive under their existing geometric entry conditions.
        return rule, [m for m in moves if not exclude_stalemate
                      or nonstalemating(king, queen, black, m)]
    for rule, candidates in ordinary_candidates(king, queen, black, axis):
        candidates = [m for m in candidates if not exclude_stalemate
                      or nonstalemating(king, queen, black, m)]
        if not candidates:
            continue
        if rule in ("FR1", "FF1"):
            minimum = min(dict(cages(king, m.to_square, black))[axis] for m in candidates)
            candidates = [m for m in candidates
                          if dict(cages(king, m.to_square, black))[axis] == minimum]
        return rule, candidates
    return "no nonstalemating instructed move", []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "target/kqk-half-no-stalemate.json")
    args = parser.parse_args()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in (*SOURCE_FILES, *DEPENDENCIES):
        retained = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b"\r\n", b"\n")
        assert retained.replace(b"\r\n", b"\n") == actual, relative
        if relative in DEPENDENCIES:
            hashes[relative] = hashlib.sha256(actual).hexdigest()

    roots, nodes = {}, {}
    rule_counts, changes, removed, failures = Counter(), Counter(), Counter(), Counter()
    change_examples, gap_examples = {}, []
    control_states = 0
    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            if king == queen:
                continue
            for black in chess.SQUARES:
                if black in (king, queen) or chess.square_distance(king, black) <= 1:
                    continue
                p = king, queen, black
                if not board_at(*p, chess.WHITE).is_valid():
                    continue
                states = initial_states(p)
                roots[p] = states
                for state in states:
                    old_rule, old_moves = baseline_policy(state)
                    # Disabling the new filter must reproduce every old action.
                    control_rule, control_moves = filtered_policy(state, exclude_stalemate=False)
                    assert (control_rule, set(control_moves)) == (old_rule, set(old_moves)), state
                    control_states += 1
                    removed[old_rule] += sum(not nonstalemating(*p, m) for m in old_moves)
                    rule, moves = filtered_policy(state)
                    rule_counts[rule] += 1
                    assert all(nonstalemating(*p, m) for m in moves)
                    if rule != old_rule or set(moves) != set(old_moves):
                        change = old_rule + " -> " + rule
                        changes[change] += 1
                        change_examples.setdefault(change, {
                            "fen": board_at(*p, chess.WHITE).fen(), "axis": state[3],
                            "old_moves": [m.uci() for m in old_moves],
                            "new_moves": [m.uci() for m in moves],
                        })
                    if not moves and len(gap_examples) < 8:
                        gap_examples.append({"fen": board_at(*p, chess.WHITE).fen(), "axis": state[3]})
                    edges = edges_for(state, rule, moves)
                    failures.update(child for _, _, child in edges if isinstance(child, str))
                    nodes[state] = rule, edges

    assert len(roots) == 144508 and len(nodes) == 153804
    gaps = [s for s, (_, edges) in nodes.items() if any(c == "move gap" for _, _, c in edges)]
    gap_set = set(gaps)
    gap_starts = sum(any(s in gap_set for s in states) for states in roots.values())
    # Progress is a separate diagnostic, not an assumption made from availability.
    values = universal_values(nodes)
    mating = [p for p, states in roots.items() if all(s in values for s in states)]
    unresolved = [p for p, states in roots.items() if any(s not in values for s in states)]
    example_state = (next(s for s in roots[unresolved[0]] if s not in values) if unresolved
                     else max(values, key=values.get))
    result = {
        "scope": "Global stalemate exclusion; local availability and universal mate reported separately.",
        "selection": "Filter before minimization and use the first existing rule with remaining candidates.",
        "code_and_checker_commit": commit, "contextual_runtime_source_identity": source_digest(),
        "checker_and_dependency_sha256_lf": hashes, "python_chess_version": chess.__version__,
        "legal_starts": len(roots), "method_states": len(nodes),
        "baseline_disabled_filter_alignment_states": control_states,
        "states_without_a_move": len(gaps), "starts_with_any_axis_without_a_move": gap_starts,
        "gap_examples": gap_examples, "selected_rule_counts": dict(sorted(rule_counts.items())),
        "removed_baseline_stalemate_choices": {r: n for r, n in sorted(removed.items()) if n},
        "changed_selections": dict(sorted(changes.items())), "change_examples": change_examples,
        "direct_failure_edges": dict(failures),
        "progress_diagnostic": {
            "universally_mating_starts": len(mating), "failed_or_unresolved_starts": len(unresolved),
            "maximum_white_moves_successful_starts": max(
                (max(values[s] for s in roots[p]) for p in mating), default=None),
            "example": line(nodes, values, example_state),
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
