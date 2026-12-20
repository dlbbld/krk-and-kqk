"""King-Pursuit general cut experiment. No position table or starting FEN in the selector.

Run from the repository root with python-chess. --pgn FILE exports the examples
and a longest game. See decisions/drafts/krk-king-pursuit-general-experiment.md.
"""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path

import chess
import chess.pgn

import krk_king_pursuit_all_starts as base
import krk_king_pursuit_rc8_experiment as rc8
import krk_king_pursuit_rh1_experiment as rh1


def best_cut(king, rook, black):
    """Orient each edge as file h. The strip lies to the right of the rook."""
    available = base.moves(king, rook, black)
    choices = []
    for way in base.PUSHES:
        bx, by = base.view(black, way)
        kx, ky = base.view(king, way)
        if bx < 4 or kx < bx or (bx == 4 and kx > 5):
            continue
        # Both approved restrictions apply before ranking the cuts.
        if base.on_edge(black) and bx != 7:
            continue
        rx, ry = base.view(rook, way)
        if rx == bx - 1 and ry < by:
            continue
        undecided = bx == 5 and kx == 7
        if by - ky < (0 if undecided else 2):
            continue
        mode = ("middle" if undecided else "E", way)
        for (a, r), replies in available.items():
            if a == king and replies is not None and base.view(r, way)[0] == bx - 1:
                choices.append(((bx, base.steps(r, black)), (king, r, mode)))
    if not choices:
        return []
    best = max(score for score, _ in choices)
    return [move for score, move in choices if score == best]


def choose_side(king, rook, black, mode):
    """Rook on e, our king on h. Keep the option to pursue in either direction."""
    way = mode[1]
    _, ky = base.view(king, way)
    _, ry = base.view(rook, way)
    bx, by = base.view(black, way)
    available = base.moves(king, rook, black)
    if (bx == 5 and abs(ry - by) == 1) or ky == by:
        slides = [r for (a, r), replies in available.items()
                  if a == king and replies is not None and base.view(r, way)[0] == 4]
        far = max(base.steps(r, black) for r in slides)
        return "keep cut", [(king, r, mode) for r in slides if base.steps(r, black) == far]
    direction = way if by > ky else rh1.reverse(way)
    if bx > 5:
        target = base.square_at(bx - 1, ry, way)
        if available.get((king, target)) is not None:
            return "tighten", [(king, target, ("E", direction))]
    step = 1 if by > ky else -1
    gap = abs(by - ky)
    rank = ky + step if gap > 2 else ky if gap == 2 else ky - step
    if gap == 1 and not 1 <= rank <= 6:
        return "shadow", [(base.square_at(7, by, way), rook, mode)]
    return "take middle", [(base.square_at(6, rank, way), rook, ("E", direction))]


def half_board(king, rook, black, mode):
    """A four-file strip. Approach the inner middle file before tightening."""
    way = mode[1]
    (kx, ky), (_, ry), (bx, by) = (base.view(s, way) for s in (king, rook, black))
    label, choices = base.rule_moves(king, rook, black)
    if label in ("mate", "2 opposition", "2 already in opposition"):
        return label, choices
    available = base.moves(king, rook, black)
    if bx == 5 or kx == 6:
        for file in range(min(bx, kx) - 1, 3, -1):
            target = base.square_at(file, ry, way)
            if available.get((king, target)) is not None:
                return "narrow", [(king, target, mode)]
    if bx == 4 and abs(ry - by) <= 1:
        safe = rh1.edge.along_line(king, black, way, (3, ry), available)
        if safe:
            return "slide away", [(king, safe[0], mode)]
    if by >= 2:
        file = 6 if bx >= 6 and abs(ry - by) >= 2 else 5
        target = base.square_at(file, by - 2, way)
        walk = []
        for (a, r), replies in available.items():
            if r != rook or replies is None:
                continue
            x, y = base.view(a, way)
            if x >= 4 and ky <= y < by and base.steps(a, target) < base.steps(king, target):
                walk.append(a)
        if walk:
            near = min(base.steps(a, target) for a in walk)
            return "approach", [(a, rook, mode) for a in walk if base.steps(a, target) == near]
    return rh1.rule_moves(king, rook, black, mode)


def before_corrections(king, rook, black, mode=None):
    if mode is not None:
        if mode[0] == "middle":
            return choose_side(king, rook, black, mode)
        if mode[0] == "E" and base.view(rook, mode[1])[0] == 3:
            return half_board(king, rook, black, mode)
        if mode[0] == "first":
            label, moves = base.rule_moves(king, rook, black, mode[1])
            if label != "mate":
                cut = best_cut(king, rook, black)
                if cut:
                    return "new cut", cut
            return label, moves
        return rh1.rule_moves(king, rook, black, mode)

    label, moves = rc8.rule_moves(king, rook, black)
    if label in ("mate", "cut"):
        return label, moves
    if label == "3 rook beside Black":
        far = max(base.steps(r, black) for _, r, _ in moves)
        moves = [m for m in moves if base.steps(m[1], black) == far]
        if base.in_corner(king):
            return label, moves
    cut = best_cut(king, rook, black)
    if cut:
        return "new cut", cut
    if label == "2 opposition":
        return label, [(a, r, ("first", way)) for a, r, way in moves]
    if label in ("3 king off the edge", "3 out of the corner"):
        near = min(base.steps(a, black) for a, _, _ in moves)
        moves = [m for m in moves if base.steps(m[0], black) == near]
    return label, moves


def escape_with_cut(king, rook, black):
    """At 1.3d, escape an attack on the ground rank by closing rank four."""
    if base.on_edge(black) or chess.square_distance(rook, black) != 1:
        return []
    for way in base.PUSHES:
        (kx, ky), (rx, ry), (bx, by) = (base.view(s, way) for s in (king, rook, black))
        if rx == 7 and bx == 6 and kx >= 5 and by - ky >= 3:
            # Black attacks the third rank on the rook's file.
            target = base.square_at(4, ry, way)
            if base.moves(king, rook, black).get((king, target)) is not None:
                return [(king, target, ("fourth", way))]
    return []


def fourth_rank(king, rook, black, mode):
    """Keep the fourth-rank plan until the ordinary push begins."""
    way = mode[1]
    label, moves = rh1.rule_moves(king, rook, black, ("E", way))
    (kx, ky), (rx, ry), (bx, by) = (base.view(s, way) for s in (king, rook, black))
    # After ...Kh1 in the three-rank cage, Kf2 prepares the corner finish.
    if label == "E.3 corner" and rx == 5 and (kx, ky) == (7, 4):
        return label, [(x, y, mode) for x, y, _ in moves]
    # Mate first, then tighten before taking opposition.
    # Try intermediate lines too, e.g. 1.Rg4 Kf1 2.Rg3 when g2 is attacked.
    if "mate" not in label:
        for line in range(bx - 1, rx, -1):
            target = base.square_at(line, ry, way)
            if (rh1.edge.cut_line_ok((kx, ky), (line, ry), (bx, by))
                    and base.moves(king, rook, black).get((king, target)) is not None):
                return "tighten", [(king, target, mode)]
    if label == "E.6 king walk" and kx == bx == 7 and rx == 6 and ry > by and ky > 0:
        # 8.Ra2. With our king still in the corner this can repeat.
        target = base.square_at(rx, 0, way)
        if base.moves(king, rook, black).get((king, target)) is not None:
            return "return on the cut", [(king, target, mode)]
    return label, [(x, y, mode if q == ("E", way) else q) for x, y, q in moves]


def attacked_edge_cage(king, rook, black):
    """Recognise an existing one-line cage with an attacked, unprotected rook."""
    if chess.square_distance(rook, black) != 1 or chess.square_distance(king, rook) == 1:
        return None
    for way in base.PUSHES:
        kx, ky = base.view(king, way)
        bx, by = base.view(black, way)
        if kx == bx == 7 and ky < by and base.view(rook, way)[0] == 6:
            return way
    return None


def keep_five_file_cage(king, rook, black):
    """At 1.3d keep the e-file against a king on d4, d5 or d6."""
    for way in base.PUSHES:
        # The checker mirrors the a-e picture so the near edge is h.
        if base.view(king, way) not in ((6, 0), (5, 0)):
            continue
        bx, by = base.view(black, way)
        if bx == 4 and 3 <= by <= 5 and base.view(rook, way) == (3, by - 1):
            target = base.square_at(3, 7, way)
            if base.moves(king, rook, black).get((king, target)) is not None:
                return [(king, target, ("E", way))]
    return []


def opening_and_push(king, rook, black, mode):
    if mode and mode[0] == "fourth":
        return fourth_rank(king, rook, black, mode)
    label, moves = before_corrections(king, rook, black, mode)
    if mode is None and label != "mate":
        way = attacked_edge_cage(king, rook, black)
        if way is not None:
            # The cut is in place. Use E.4 now and keep its orientation.
            return rh1.rule_moves(king, rook, black, ("E", way))
    if mode is None and label == "3 rook far away":
        cut = escape_with_cut(king, rook, black)
        if cut:
            return "fourth rank", cut
        cage = keep_five_file_cage(king, rook, black)
        if cage:
            return "keep five-file cage", cage
    if mode is None and label == "3 rook beside Black" and base.in_corner(king):
        for way in base.PUSHES:
            if base.view(king, way) != (7, 0):
                continue
            rx, ry = base.view(rook, way)
            if rx == 7 and 3 <= ry <= 5 and base.view(black, way) == (6, ry + 1):
                return "fourth rank", [(king, base.square_at(4, ry, way), ("fourth", way))]
    if mode and mode[0] == "first" and label not in ("mate", "new cut"):
        # Black stepped towards the rook. Cut one file beyond our own
        # king so both kings stay inside. Reverse the direction of the cut.
        x, y, kind = mode[1]
        way = (-x, y, kind) if kind == "file" else (x, -y, kind)
        (kx, ky), (rx, ry), (bx, by) = (base.view(s, way) for s in (king, rook, black))
        if kx == 5 and bx == 6 and by >= ky + 2 and rx > kx and ry < ky:
            target = base.square_at(kx - 1, ry, way)
            if base.moves(king, rook, black).get((king, target)) is not None:
                return "both kings inside", [(king, target, ("E", way))]
    return label, moves


def rule_moves(king, rook, black, mode=None):
    """Pursue two lines from the rook when opposition would be next to it."""
    label, moves = opening_and_push(king, rook, black, mode)
    if label not in ("2 opposition", "E.2 start the push", "push: opposition"):
        return label, moves
    choices = []
    for a, r, after in moves:
        # E.2 can also prescribe a rook move when already in opposition.
        if a != king:
            way = after[1] if len(after) == 2 else after
            k_ahead = base.view(king, way)[1]
            cut = base.view(rook, way)[0]
            across, ahead = base.view(black, way)
            # In the three-line cage keep the ordinary corner finish.
            # Wider cages allow parallel pursuit even at the far edge.
            if (cut in (3, 4, 5) and across == cut + 1
                    and ahead == k_ahead + 3 and (cut != 5 or ahead < 7)):
                target = base.square_at(cut + 2, ahead - 2, way)
                if base.moves(king, rook, black).get((target, rook)) is not None:
                    # Keep the cage so a step towards the edge allows a tighter cut.
                    stage = "E" if cut == 3 else "fourth"
                    choices.append((target, rook, (stage, way)))
                    continue
        choices.append((a, r, after))
    return ("parallel pursuit", choices) if choices != moves else (label, moves)


NEW_START = (chess.A1, chess.D1, chess.B3, None)
RC8_START = (chess.B1, chess.F8, chess.B3, None)
RA2_START = (chess.A1, chess.D2, chess.E1, None)
RE8_START = (chess.B1, chess.E3, chess.D4, None)


def measure(visit):
    @lru_cache(None)
    def previous(state):
        return 1 + max((previous(child)
                        for _, children in rc8.successors(state, before_corrections)
                        for child in children), default=0)

    totals, changes, setup, first = Counter(), Counter(), Counter(), Counter()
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
                changes[n - previous(state)] += 1
                label, opts = rule_moves(*state)
                if label in ("cut", "new cut", "fourth rank", "E.4 rook out of reach",
                             "keep five-file cage"):
                    first[8 - base.view(opts[0][1], opts[0][2][1])[0] - 1] += 1
                if n > longest:
                    longest, witness = n, state
        if len(base._moves) > 25000:
            base._moves.clear()
        if a % 16 == 15:
            print("Starts checked", sum(totals.values()), flush=True)
    if sum(totals.values()) != base.STARTS:
        raise ValueError("wrong start count")
    for name, counts in [("mate", totals), ("setup", setup)]:
        print(name, "max, count at max, mean", max(counts), counts[max(counts)],
              sum(n*c for n, c in counts.items()) / base.STARTS)
    print("Immediate cuts by width", sorted(first.items()))
    print("Changes from the previous general cut", sorted(changes.items()))
    print("Shorter, equal, longer", sum(changes[i] for i in changes if i < 0),
          changes[0], sum(changes[i] for i in changes if i > 0))
    print("At most 25", sum(totals[i] for i in totals if i <= 25))
    print("Longest start", base.position(*witness[:3]).fen())
    return witness


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pgn", type=Path)
    parser.add_argument("--examples-only", action="store_true")
    args = parser.parse_args()
    visit, check = rh1.solve(rule_moves)
    games = []
    for start, name in [(NEW_START, "1.Rc1"), (rh1.START, "1.Rh1"),
                        (RC8_START, "Rc8"), (RA2_START, "1.Ra2"), (RE8_START, "1.Re8")]:
        print(name, "mate and setup", visit(start))
        games.append(rh1.game(start, visit, name + " - a longest game", selector=rule_moves))
    for reply in ("Ka3", "Ka4", "Kb4"):
        rh1.game(NEW_START, visit, "After 1.Rc1 " + reply, "Rc1 " + reply, selector=rule_moves)
    if not args.examples_only:
        witness = measure(visit)
        games.append(rh1.game(witness, visit, "A longest game across all starts", selector=rule_moves))
    check()
    if args.pgn:
        args.pgn.write_text("\n\n".join(map(str, games)) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
