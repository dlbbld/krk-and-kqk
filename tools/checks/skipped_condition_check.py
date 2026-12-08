#!/usr/bin/env python3
"""Find rules whose written condition holds while play uses a later rule.

Daniel's requirement (2026-10-25): a rule whose condition holds must supply a
move. A rule that states a fact ("If our king is not on ...", "The rook is not
in a corner: ...") but not that its move exists can be passed over silently by
"use the first one that supplies a candidate". This check looks at every
White decision in an exported graph. For each rule earlier in the scan than
the chosen one, it evaluates that rule's written fact from the method
document. A true fact, or an earlier rule with no condition at all, is a
finding. Rules whose condition already states the move ("if the rook can
move ...") are not checked here: their condition is false when no move exists.

The check also fails when an earlier condition cannot be evaluated, when a
label is neither a scanned rule nor a known later step of a manoeuvre, and,
in the quarter-board rare corner start mate, when the first move's title does
not match the branch and direction the written text prescribes.

Usage: skipped_condition_check.py METHOD graph.tsv
"""

import collections
import json
import sys


from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

def sq(name):
    return (ord(name[0]) - 97, int(name[1]) - 1)


def nm(s):
    return "abcdefgh"[s[0]] + str(s[1] + 1)


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def sign(x):
    return (x > 0) - (x < 0)


def parse(fen):
    wk = wp = bk = None
    for i, row in enumerate(fen.split()[0].split("/")):
        r, f = 7 - i, 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
                continue
            if ch == "K":
                wk = (f, r)
            elif ch in "RQ":
                wp = (f, r)
            elif ch == "k":
                bk = (f, r)
            f += 1
    return wk, wp, bk


def tr(s):
    return (s[1], s[0])


CORNERS = [(0, 0), (0, 7), (7, 0), (7, 7)]


def in_corner(s):
    return s in CORNERS


# ---------------------------------------------------------------- half-board
# Rank-play facts; file play is evaluated on the transposed position.

def half_fr2(wk, p, bk, queen):
    return knight_distance(p, bk) and abs(p[1] - bk[1]) == 2


def krk_fr3(wk, p, bk, queen):
    """The black king attacks the rook."""
    return cheb(bk, p) == 1


def opposition_file(wk, bk):
    return wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2


def fr4(wk, p, bk, queen):
    """The kings stand in opposition. The half-board method dropped "in rank
    play the kings share a file" on 2026-11-14 (Daniel), so the condition is
    the Opposition definition alone: a shared rank or file with one square
    between the kings."""
    return opposition_file(wk, bk) or (wk[1] == bk[1] and abs(wk[0] - bk[0]) == 2)


def fr5(wk, p, bk, queen):
    """Our king is not on the king target / approach square. None if the
    square is not defined."""
    if abs(bk[1] - p[1]) != 1:
        return None
    target = (bk[0] + 1 if bk[0] <= 3 else bk[0] - 1, p[1] - (bk[1] - p[1]))
    return wk != target


def half_fr7(wk, p, bk, queen):
    """2.R5 Check with mate trap: three consecutive ranks with the rook on the
    middle one, Black's king off ranks 1 and 8, and our king on file c with
    Black's king on file a or b, or on file f with Black's king on g or h."""
    consecutive = abs(wk[1] - p[1]) == 1 and abs(bk[1] - p[1]) == 1 and wk[1] != bk[1]
    wing = (wk[0] == 2 and bk[0] in (0, 1)) or (wk[0] == 5 and bk[0] in (6, 7))
    return consecutive and bk[1] not in (0, 7) and wing


def kings_share_file(wk, p, bk, group):
    """0.1 Kings sharing a file; 0.2 follows without a condition."""
    return wk[0] == bk[0]


def piece_not_in_corner(wk, p, bk, queen):
    return not in_corner(p)


# ------------------------------------------------------------- quarter-board

def quarter_cage(wk, p, bk):
    if bk[0] == p[0] or bk[1] == p[1]:
        return None
    c = (0 if bk[0] < p[0] else 7, 0 if bk[1] < p[1] else 7)
    if min(c[0], p[0]) <= wk[0] <= max(c[0], p[0]) and min(c[1], p[1]) <= wk[1] <= max(c[1], p[1]):
        return None
    return c, abs(c[0] - p[0]), abs(c[1] - p[1])


def krk_corner_opposition(wk, p, bk, group):
    """Black's king is in a corner and our king is in opposition along either
    bordering edge (Opposition: one square between the kings)."""
    if not in_corner(bk):
        return False
    return (wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2) or (wk[1] == bk[1] and abs(wk[0] - bk[0]) == 2)


def krk_approach(wk, p, bk, group):
    """3.3 Approach (R4): our king is at king distance two from both king
    shrink targets."""
    targets = [(p[0], p[1] + sign(bk[1] - p[1])), (p[0] + sign(bk[0] - p[0]), p[1])]
    return all(cheb(wk, t) == 2 for t in targets)


def black_in_cage_corner(wk, p, bk, group):
    """5.R1 / 5.F1 Mate: Black's king is in the quarter cage's corner."""
    cage = quarter_cage(wk, p, bk)
    return None if cage is None else bk == cage[0]


def corner_mate_manoeuvre(wk, p, bk):
    """Rare corner start mate, A and B: the rook is on the kings' file or an
    adjacent file (kings sharing a file), or on their rank or an adjacent rank
    (kings sharing a rank). Then the three-move manoeuvre, otherwise the mate."""
    axis = 0 if wk[0] == bk[0] else 1
    return abs(p[axis] - wk[axis]) <= 1


def corner_mate_first_step(wk, p, bk):
    """The title of the first move of the rare corner start mate: the
    preparation of the manoeuvre, or the direct mate, which is a rank mate when
    the kings share a file (A) and a file mate when they share a rank (B)."""
    if corner_mate_manoeuvre(wk, p, bk):
        return "Prepare rook waiting move"
    return "Rank mate" if wk[0] == bk[0] else "File mate"


def krk_fr4(wk, p, bk, group):
    """FR4: the kings share a file with one square between them. FF4: rank."""
    if group == "FR":
        return opposition_file(wk, bk)
    return wk[1] == bk[1] and abs(wk[0] - bk[0]) == 2


# Knight Follow since 2026-11-23: one support mating square per corner, two
# diagonal steps from it, for both queen cage lock squares.
KNIGHT_FOLLOW_SUPPORT = {
    "d7": "c6", "b5": "c6", "e7": "f6", "g5": "f6",
    "d2": "c3", "b4": "c3", "e2": "f3", "g4": "f3",
}


def on_knight_follow_support(wk, p, bk, group):
    """4.1 Mate (M2): our king is on the support mating square."""
    s = KNIGHT_FOLLOW_SUPPORT.get(nm(p))
    if s is None:
        return None
    return wk == sq(s)


def knight_follow_shared_line(wk, p, bk, group):
    """4.2 (M1): our king shares the support mating square's rank or file."""
    s = KNIGHT_FOLLOW_SUPPORT.get(nm(p))
    if s is None:
        return None
    return wk[0] == sq(s)[0] or wk[1] == sq(s)[1]


def knight_follow_beside_queen_on_edge(wk, p, bk, group):
    """4.3 (M3): our king is on the edge of the board and diagonally next to
    our queen."""
    return (wk[0] in (0, 7) or wk[1] in (0, 7)) and abs(wk[0] - p[0]) == 1 and abs(wk[1] - p[1]) == 1


def knight_c2(wk, p, bk, group):
    """1.2 Reach the edge: the queen is off the edge."""
    return all(0 < coordinate < 7 for coordinate in p)


def knight_k2(wk, p, bk, group):
    """Black's king is adjacent to neither the queen's rank nor its file."""
    return abs(bk[1] - p[1]) != 1 and abs(bk[0] - p[0]) != 1


def knight_distance(p, bk):
    return sorted((abs(p[0] - bk[0]), abs(p[1] - bk[1]))) == [1, 2]


def knight_f1(wk, p, bk, group):
    return in_corner(bk)


def knight_f2(wk, p, bk, group):
    return p[1] in (0, 7) and knight_distance(p, bk)


def knight_f3(wk, p, bk, group):
    return p[0] in (0, 7) and knight_distance(p, bk)


def rook_off_edge(wk, p, bk, group):
    return all(0 < coordinate < 7 for coordinate in p)


def q_not_in_corner(wk, p, bk, group):
    return not in_corner(p)


# ------------------------------------------------------------------ methods
# Each scan group: rules in written order. "avail" marks a condition that
# already states the move; "none" marks a rule with no condition.

AV, NONE = "avail", "none"


def half_fact(fn, queen):
    def f(wk, p, bk, group):
        if group == "FF":
            wk, p, bk = tr(wk), tr(p), tr(bk)
        return fn(wk, p, bk, queen)
    return f


METHODS = {
    "krk-half": {
        # Since 2026-12-05 every rule is scanned: phase zero (0.1 is Z2, 0.2 is
        # Z1) and 2.R5 / 2.F5 (FR7 / FF7), which stands between 2.R4 and 2.R6.
        "Z": [("Z2.1", kings_share_file), ("Z1.1", NONE)],
        "B": [("B1", AV), ("B2", rook_off_edge), ("B3", half_fact(piece_not_in_corner, False)), ("B4", NONE)],
        "FR": [("FR1", AV), ("FR2", half_fact(half_fr2, False)), ("FR3", half_fact(krk_fr3, False)),
               ("FR4", half_fact(fr4, False)), ("FR7", half_fact(half_fr7, False)),
               ("FR5", half_fact(fr5, False)), ("FR6", NONE)],
    },
    "krk-quarter": {
        "C": [("C1", krk_corner_opposition), ("C2", AV), ("C3", AV), ("C4", NONE)],
        "B": [("B1", krk_corner_opposition), ("B2", AV), ("B3", AV), ("B4", NONE)],
        # Document order since 2026-11-29: 3.3 Approach (R4) with its own
        # condition, then 3.4 King waiting move (R3) without one.
        "R": [("R1", AV), ("R2", AV), ("R4", krk_approach), ("R3", NONE)],
        "FR": [("FR1", AV), ("FR2", AV), ("FR3", AV), ("FR4", krk_fr4), ("FR5", NONE)],
        # Since 2026-12-05 phase five is scanned too: 5.R1 / 5.F1 (MR1 / MF1)
        # before 5.R2 / 5.F2 (MR2 / MF2). The branch inside the rare corner
        # start mate is checked in main() from the full labels.
        "MR": [("MR1", black_in_cage_corner), ("MR2", NONE)],
        "MF": [("MF1", black_in_cage_corner), ("MF2", NONE)],
    },
    "kqk-knight-follow": {
        # Since 2026-11-28: 1.2 off the edge, 1.3 not in a corner, 1.4 without
        # condition; phase four in document order 4.1 (M2), 4.2 (M1), 4.3 (M3)
        # and 4.4 (M4), the last without condition.
        "C": [("C1", AV), ("C2", knight_c2), ("C3", q_not_in_corner), ("C4", NONE)],
        # Since 2026-11-25: 0.1 alone in phase zero; 2.1 states its own move
        # ("If you can move the queen ..."), 2.2 has no condition.
        "Z": [("Z1", NONE)],
        "A": [("A1", AV), ("A2", NONE)],
        "F": [("F1", knight_f1), ("F2", knight_f2), ("F3", knight_f3), ("F4", AV), ("F5", NONE)],
        "M": [("M2", on_knight_follow_support), ("M1", knight_follow_shared_line),
              ("M3", knight_follow_beside_queen_on_edge), ("M4", NONE)],
    },
}

# The later moves of a manoeuvre continue a rule chosen earlier; no rule is
# scanned for them. Any other label that belongs to no scan group is a finding.
CONTINUATION_STEPS = {
    "krk-half": {"0.1(2)", "0.1(3)", "0.2(2)", "0.2(3)", "2.R5(1)", "2.R5(2)", "2.F5(1)", "2.F5(2)"},
    "krk-quarter": {"1.1(2)", "1.1(3)", "2.1(2)", "2.1(3)", "3.2(2)", "5.R2(2)", "5.F2(2)"},
    "kqk-knight-follow": set(),
}

# Which group a label belongs to, and the mirrored file groups.
MIRROR = {"FF": "FR"}


def group_of(method, rule):
    groups = METHODS[method]
    for g, rules in groups.items():
        if rule in [r for r, _ in rules]:
            return g, g
    if rule.startswith("FF"):
        mirrored = "FR" + rule[2:]
        if "FR" in groups and mirrored in [r for r, _ in groups["FR"]]:
            return "FF", "FR"
    return None, None


def main():
    method, path = sys.argv[1], sys.argv[2]
    fens, chosen, titles = {}, collections.defaultdict(set), collections.defaultdict(set)
    unknown, continuations = collections.Counter(), collections.Counter()
    with open(path) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if f[0] == "node":
                fens[f[1]] = f[5]
            elif f[0] == "edge":
                chosen[f[1]].add(legacy(method, f[6].split()[0]))
                titles[f[1]].add(f[6])
    for node, labels in titles.items():
        for label in labels:
            number = label.split()[0]
            if group_of(method, legacy(method, number))[0] is not None:
                continue
            if number in CONTINUATION_STEPS[method]:
                continuations[number] += 1
            else:
                unknown[label] += 1

    stats = collections.Counter()
    findings = collections.defaultdict(list)
    counts = collections.Counter()
    undefined = collections.Counter()
    control = collections.Counter()
    evaluated = collections.Counter()
    for node, rules in chosen.items():
        wk, p, bk = parse(fens[node])
        for rule in rules:
            group, table = group_of(method, rule)
            if group is None:
                continue
            order = METHODS[method][table]
            names = [r if group != "FF" else "FF" + r[2:] for r, _ in order]
            idx = names.index(rule)
            stats[f"decisions by {rule}"] += 1
            own = order[idx][1]
            if own not in (AV, NONE):
                value = own(wk, p, bk, group)
                control[f"{rule}: own condition {value}"] += 1
            for (name, fact), shown in zip(order[:idx], names[:idx]):
                if fact == AV:
                    continue
                if fact == NONE:
                    counts[f"{shown} has no condition and was passed over"] += 1
                    findings[shown].append((fens[node], rule))
                    continue
                value = fact(wk, p, bk, group)
                evaluated[shown] += 1
                if value is None:
                    undefined[f"{shown} condition undefined while {rule} was used"] += 1
                elif value:
                    counts[f"{shown} condition true while {rule} was used"] += 1
                    if len(findings[shown]) < 3:
                        findings[shown].append((fens[node], rule))
    branch = collections.Counter()
    if method == "krk-quarter":
        for node, labels in titles.items():
            for label in labels:
                number, title = label.split(" ", 1)
                if number not in ("1.1(1)", "2.1(1)"):
                    continue
                # Since 2026-12-06 (Codex's audit) the direct mate must also
                # carry its direction: rank mate in A, file mate in B.
                expected = corner_mate_first_step(*parse(fens[node]))
                agrees = title == expected
                branch[("agrees: " if agrees else "DIFFERS: ") + title] += 1
                if not agrees:
                    counts["rare corner start mate: wrong branch or direction"] += 1
                    findings["rare corner start mate"].append((fens[node], label))
    report = {
        "method": method,
        "decisions": sum(v for k, v in stats.items()),
        "passed-over true conditions": dict(counts),
        "undefined conditions": dict(undefined),
        "positive control (a rule's own condition where it is chosen)": dict(sorted(control.items())),
        "passed-over evaluations per rule": dict(sorted(evaluated.items())),
        "rare corner start mate, branch and direction": dict(sorted(branch.items())),
        "unknown rule labels": dict(sorted(unknown.items())),
        "continuation steps, not scanned": dict(sorted(continuations.items())),
        "examples": dict(findings),
    }
    print(json.dumps(report, indent=1))
    bad_control = any(" own condition False" in k or " own condition None" in k for k in control)
    # Since 2026-12-06 (Codex's audit) an earlier condition the check cannot
    # evaluate, or a label that is no rule or step it knows, fails the check.
    return 1 if counts or bad_control or undefined or unknown else 0


if __name__ == "__main__":
    sys.exit(main())
