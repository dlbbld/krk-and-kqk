"""Check that every written continuation names the rule that is actually played.

Daniel decided on 2026-10-15 that "How to perform the instructions" must not
contain a general check, such as testing the phase Result after every Black
reply. Every exit must stand in the rule that makes the move. This checker
verifies that against the complete exported graph of each method.

For every White move with a Black reply, the rules played at the next state
must be ones the moving rule's written continuation allows. "Proceed to phase
N" allows phase N and the later phases reached by skipping entry conditions.
"Continue with X" allows the named phase's rules from X onwards in order.
A conditional continuation is checked by its written condition: the condition
is evaluated from the position, after White's move or after Black's reply as
the wording places it, and the next rule must belong to the branch it selects.
The predicates are written from each document's definitions, not from the
controllers. Inverting every condition must flag every conditional edge.

`QUARTER`, `KNIGHT_FOLLOW`, `KRK_HALF` and `QUEEN_HALF` give each continuation's
meaning as a set of allowed next rules. They are hand-written, so they are
checked against the documents themselves: `TEXT` records every rule's
continuation word for word, and the run fails if a document's rule has a
different continuation, has none, or is missing from `TEXT`. A rule recorded
as `Ends(...)` has no continuation; it must contain its stated phrase, and if
it is a single-move rule, every one of its moves in the graph must end play.
Every rule with a continuation that the graph labels must have a meaning in
the allowed-rule table. R2's numbered rook step R2.2 inherits its written
continuation from the parent manoeuvre; the king step must lead to that rook
step. A separate geometry check prevents a step label hiding another king move.
KRK quarter-board MR2/MF2 (5.R2/5.F2, a two-move manoeuvre since 2026-11-13)
end play with their second step MR2.2/MF2.2: the waiting move must lead to
that step alone, and that step must mate.
This closes the gap through which KRK half-board FR4
passed until 2026-10-15 with no continuation in the text: the table then
assumed one for all six FR rules. FRn and FFn continuations must mirror each
other; FR4 and FF4 had drifted apart. A continuation "continue with X" whose
next rule is never X is reported for information; the common instruction
scheme deliberately permits restarting at a phase's first rule. The `*_PREVIOUS` tables transcribe the
rules whose continuations changed, as they read before, and serve as a
negative control: they must find exactly the known gaps.

Usage: python tools/checks/explicit_continuations_check.py [--binary-dir DIR]
       [--output PATH]
The default output is target/explicit-continuations.json (ignored).
"""
import argparse
import hashlib
import json
import os
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

ROOT = Path(__file__).resolve().parents[2]


def rules(*names):
    return set(names)


class Branch:
    """'Then if <condition> ... yes; otherwise ... no'. `after` is 'white'
    when the condition precedes "after any Black move" in the wording, else
    'black'. `no` may itself be a Branch, as in knight-follow K2."""

    def __init__(self, condition, after, yes, no):
        self.condition, self.after, self.yes, self.no = condition, after, yes, no


# ---- Geometry from the documents' definitions ------------------------------
# Squares are 0..63 with a1 = 0; file = s % 8, rank = s // 8.


def adjacent(a, b):
    return a != b and max(abs(a % 8 - b % 8), abs(a // 8 - b // 8)) == 1


def beyond(q, b):
    """Interior width and height of the rectangle from the piece's lines to
    the edges on Black's side, and the corner of that rectangle."""
    qf, qr, bf, br = q % 8, q // 8, b % 8, b // 8
    width = qf if bf < qf else 7 - qf
    height = qr if br < qr else 7 - qr
    corner = (0 if bf < qf else 7, 0 if br < qr else 7)
    return width, height, corner


def king_outside(k, q, b):
    """Black strictly inside the rectangle, our king outside it (the
    rectangle includes the piece's rank and file)."""
    qf, qr, bf, br = q % 8, q // 8, b % 8, b // 8
    if qf == bf or qr == br:
        return False
    files = range(0, qf + 1) if bf < qf else range(qf, 8)
    ranks = range(0, qr + 1) if br < qr else range(qr, 8)
    return not (k % 8 in files and k // 8 in ranks)


def quarter_cage(k, r, b):
    return king_outside(k, r, b)


def quarter_one_line(k, r, b):
    width, height, _ = beyond(r, b)
    return quarter_cage(k, r, b) and 1 in (width, height)


def quarter_final(k, r, b):
    """Rook and king on the final targets of a rank or file cage."""
    if not quarter_one_line(k, r, b):
        return False
    width, height, (cf, cr) = beyond(r, b)
    df, dr = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    knight_on_rank = (cf + 2 * df) + 8 * (cr + dr)  # on the rank next to the edge
    knight_on_file = (cf + df) + 8 * (cr + 2 * dr)  # on the file next to the edge
    if height == 1:
        return r == knight_on_rank and k == knight_on_file
    return r == knight_on_file and k == knight_on_rank


def queen_attacks(q, s, blockers):
    qf, qr, sf, sr = q % 8, q // 8, s % 8, s // 8
    df, dr = sf - qf, sr - qr
    if q == s or not (df == 0 or dr == 0 or abs(df) == abs(dr)):
        return False
    step_f, step_r = (df > 0) - (df < 0), (dr > 0) - (dr < 0)
    f, r = qf + step_f, qr + step_r
    while (f, r) != (sf, sr):
        if f + 8 * r in blockers:
            return False
        f, r = f + step_f, r + step_r
    return True


def queen_cage(k, q, b):
    return king_outside(k, q, b) and (not adjacent(q, b) or adjacent(q, k))


def queen_one_line(k, q, b):
    """A valid quarter cage whose squares lie on exactly two ranks or files."""
    width, height, _ = beyond(q, b)
    return geometric_valid_cage(k, q, b) and 1 in (width, height)


def valid_cage(k, q, b):
    width, height, _ = beyond(q, b)
    return queen_cage(k, q, b) and width * height > 2


def geometric_valid_cage(k, q, b):
    width, height, _ = beyond(q, b)
    return king_outside(k, q, b) and (width + 1) * (height + 1) > 6


def queen_final_cage(k, q, b, cage_test=valid_cage):
    """Valid cage in which Black can occupy exactly a corner and its edge
    neighbour."""
    if not cage_test(k, q, b):
        return False
    width, height, (cf, cr) = beyond(q, b)
    files = range(0, cf + width) if cf == 0 else range(8 - width, 8)
    ranks = range(0, cr + height) if cr == 0 else range(8 - height, 8)
    free = {
        f + 8 * r for f in files for r in ranks
        if f + 8 * r == b
        or not (adjacent(f + 8 * r, k) or queen_attacks(q, f + 8 * r, {k}))
    }
    corner = cf + 8 * cr
    neighbours = {corner + (1 if cf == 0 else -1), corner + (8 if cr == 0 else -8)}
    return len(free) == 2 and corner in free and len(free & neighbours) == 1


def knight_follow_final(k, q, b):
    return queen_final_cage(k, q, b, geometric_valid_cage)


def queen_knight_distance(k, q, b):
    return sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8))) == [1, 2]


def queen_half_cage(k, q, b):
    """A queen rank or file cage: the queen's line strictly separates the kings,
    unless Black is in a corner with the queen at knight distance."""
    return not corner_knight(k, q, b) and any(
        min(kc, bc) < qc < max(kc, bc)
        for kc, qc, bc in ((k // 8, q // 8, b // 8), (k % 8, q % 8, b % 8))
    )


def corner_knight(k, q, b):
    return b in (0, 7, 56, 63) and sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8))) == [1, 2]


def corner_target_reached(k, q, b):
    for c in (0, 7, 56, 63):
        df, dr = (1 if c % 8 == 0 else -1), (1 if c // 8 == 0 else -1)
        at = lambda f, r: c + df * f + 8 * dr * r
        if q == at(3, 1):
            return k == at(1, 2)
        if q == at(1, 3):
            return k == at(2, 1)
    raise AssertionError('Finish must have a listed cage lock square')


# KRK quarter-board.
QC = rules("C1", "C2", "C3", "C4")
QB = rules("B1", "B2", "B4")
QR = rules("R1", "R2", "R3", "R4")
# One shrink rule since 2026-11-14: FR2/FF2 no longer label an edge.
QF = rules("FR1", "FR3", "FR4", "FR5", "FF1", "FF3", "FF4", "FF5")
QM = rules("MR1", "MR2", "MF1", "MF2")
QUARTER = {
    "C2": QR | QF | QM,  # proceed to phase three
    "C3": QB | QR | QF | QM,  # proceed to phase two
    "C4": QC,  # continue with C1
    "B2": QR | QF | QM,
    "B4": Branch(quarter_cage, "black", QR | QF | QM, QB),
    "R1": Branch(quarter_one_line, "white", QF | QM, QR),
    "R2": rules("R2.2"),  # finish the selected two-move manoeuvre
    "R2.2": Branch(quarter_one_line, "white", QF | QM, QR),
    "R3": QR,
    "R4": QR,
    "FR1": rules("FR1", "FR3", "FR4", "FR5"),
    "FR3": rules("MR1", "MR2"),  # continue with MR1
    "FR4": rules("FR1", "FR3", "FR4", "FR5"),
    "FR5": rules("FR1", "FR3", "FR4", "FR5"),
    "FF1": rules("FF1", "FF3", "FF4", "FF5"),
    "FF3": rules("MF1", "MF2"),  # continue with MF1
    "FF4": rules("FF1", "FF3", "FF4", "FF5"),
    "FF5": rules("FF1", "FF3", "FF4", "FF5"),
}
# Before 2026-10-15, B4 always continued with B1, and the single king rule
# "Position the king" (later split into the build, opposition and approach
# rules, now FR3/FF3, FR4/FF4 and FR5/FF5) always continued with FR1/FF1.
# On 2026-10-24 the shrink rule FR1/FF1 was split into FR1/FF1 (reach the
# final rook target) and FR2/FF2 (approach it), renumbering the others.
QUARTER_PREVIOUS = dict(
    QUARTER, B4=QB, FR3=QUARTER["FR1"], FF3=QUARTER["FF1"]
)

# KQK knight follow.
KC = rules("C1", "C2", "C3")
KK = rules("K1", "K2", "K3")
KF = rules("F1", "F2", "F3", "F4", "F5")
KM = rules("M1", "M2")
KNIGHT_FOLLOW_LEGACY = {
    "C1": KK | KF | KM,
    "C2": Branch(king_outside, "black", KK | KF | KM, KC),
    "C3": KC,
    "K1": KF | KM,
    "K2": Branch(knight_follow_final, "white", KM,
                 Branch(queen_knight_distance, "black", KF | KM, KK)),
    "K3": KM,
    "F1": KM,
    "F2": KF,
    "F3": KF,
    "F4": Branch(knight_follow_final, "white", KM, KF),
    "F5": KF,
    "M1": KM,
}
def knight_push_final(k, q, b):
    """Knight Push final cage: a valid quarter cage with the queen on a cage
    lock square of its corner."""
    if not geometric_valid_cage(k, q, b):
        return False
    _, _, (cf, cr) = beyond(q, b)
    df, dr = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    at = lambda f, r: (cf + df * f) + 8 * (cr + dr * r)
    return q in (at(3, 1), at(1, 3))

# KQK knight push: five phases; phase three keeps the chosen rank or file play.
KPC = rules("C1", "C2", "C3")
KPA = rules("A1")
KPR = rules("FR1", "FR2", "FR3", "FR4", "FR5")
KPFF = rules("FF1", "FF2", "FF3", "FF4", "FF5")
KPL = rules("L1", "L2", "L3", "L4")
KPM = rules("M1", "M2")
KNIGHT_PUSH = {
    # Phase four (or five) if one-line cage; otherwise phase two, or phase
    # three when phase two's entry fails.
    "C1": Branch(queen_one_line, "black", KPL | KPM, KPA | KPR | KPFF),
    "C2": Branch(king_outside, "black", KPA | KPR | KPFF | KPL | KPM, KPC),
    "C3": KPC,
    "A1": KPR | KPFF | KPL | KPM,
    "FR1": Branch(knight_push_final, "white", KPM, Branch(queen_one_line, "black", KPL, KPR)),
    "FR2": Branch(knight_push_final, "black", KPM, KPL),  # 5.1 if final; otherwise 4.1
    "FR3": KPR,
    "FR4": KPR,
    "FR5": KPR,
    "FF1": Branch(knight_push_final, "white", KPM, Branch(queen_one_line, "black", KPL, KPFF)),
    "FF2": Branch(knight_push_final, "black", KPM, KPL),  # 5.1 if final; otherwise 4.1
    "FF3": KPFF,
    "FF4": KPFF,
    "FF5": KPFF,
    "L1": KPM,
    "L2": KPL,
    "L3": KPL,
    "L4": KPL,
    "M1": KPM,
}
# Before 2026-10-27, K2 continued with K1 even when Black's reply put the
# queen at knight distance.
KNIGHT_FOLLOW_PREVIOUS = dict(
    KNIGHT_FOLLOW_LEGACY, C2=KC, K2=Branch(knight_follow_final, "white", KM, KK)
)

# The literal maximum-shrink replacement uses one A1 move, then phase three.
# Retain the superseded K2 table above as historical context. The current
# negative control deliberately repeats A1 instead of proceeding forward.
KNIGHT_FOLLOW = dict(KNIGHT_FOLLOW_LEGACY)
for removed in ("K1", "K2", "K3"):
    del KNIGHT_FOLLOW[removed]
# Since 2026-11-25 phase two establishes knight distance: 2.1 (A1) proceeds
# to phase three; 2.2 (A2) proceeds to phase three if Black's reply leaves the
# queen at knight distance and otherwise continues with 2.1. Phase zero's 0.1
# (Z1) ends play.
KA = rules("A1", "A2")
# Since 2026-11-28 phase one has 1.2 Reach the edge (C2), 1.3 Go to a corner
# (C3) and 1.4 Go to another corner (C4); phase four is 4.1 Mate (M2) and the
# king's walk 4.2 to 4.4 (M1, M3, M4), each continuing with 4.1.
KC4 = rules("C1", "C2", "C3", "C4")
KM4 = rules("M2", "M1", "M3", "M4")
KNIGHT_FOLLOW.update(C1=KA | KF | KM4,
                       C2=Branch(king_outside,"black",KA | KF | KM4,KC4),
                       C3=KC4, C4=KC4,
                       A1=KF | KM4,
                       A2=Branch(queen_knight_distance, "black", KF | KM4, KA),
                       F1=KM4,
                       F4=Branch(knight_follow_final, "white", KM4, KF),
                       M1=KM4, M3=KM4, M4=KM4)
# On 2026-11-01 Follow was split into 3.4 Restore (F4) and 3.5 Follow (F5);
# the waiting move became 3.6 (F6). On 2026-11-24 the two were merged again:
# 3.4 Follow (F4) and 3.5 King waiting move (F5), as in the table above.
# The negative control drops 2.2's condition and always continues with 2.1.
KNIGHT_FOLLOW_ALWAYS_CONTINUE_CONTROL = dict(KNIGHT_FOLLOW, A2=KA)

# Half-board methods: B1-B3, then FR/FF play with a held axis.
HB = rules("B1", "B2", "B3")
FR = rules("FR1", "FR2", "FR3", "FR4", "FR5", "FR6", "FR7")
FF = rules("FF1", "FF2", "FF3", "FF4", "FF5", "FF6", "FF7")


def half(b2, fr=FR, ff=FF, hb=HB):
    """B1 proceeds to phase two, selecting an axis before its first playing move."""
    table = {"B1": fr | ff, "B2": b2, "B3": hb}
    if "B4" in hb:
        table["B4"] = hb
    table.update({r: fr for r in fr})
    table.update({r: ff for r in ff})
    return table


HBK = HB | {"B4"}  # the rook half-board splits B3 into B3 and B4
KRK_HALF = half(HBK, hb=HBK)
# Phase zero (2026-11-14): Z1 (kings sharing a rank) and Z2 (sharing a file)
# are three-move manoeuvres; their remembered moves end in mate.
KRK_HALF.update({"Z1.1": {"Z1.2"}, "Z1.2": {"Z1.3"}, "Z2.1": {"Z2.2"}, "Z2.2": {"Z2.3"}})
# 2.R5/2.F5: the check (FR7/FF7) either resumes the rules or starts the
# two-move manoeuvre FR7.2, FR7.3 (FF7.2, FF7.3).
KRK_HALF.update({
    "FR7": Branch(lambda k, r, b: (k // 8 - r // 8) * (b // 8 - r // 8) < 0,
                  "black", FR, {"FR7.2"}),
    "FF7": Branch(lambda k, r, b: (k % 8 - r % 8) * (b % 8 - r % 8) < 0,
                  "black", FF, {"FF7.2"}),
    "FR7.2": {"FR7.3"}, "FF7.2": {"FF7.3"},
})
# The queen half-board uses consecutive rule numbers in both directions.
# On 2026-11-01 check push became FR5/FF5; on 2026-11-02 the queen move to
# knight distance became FR6/FF6, king approach FR7/FF7 and the wait FR8/FF8.
QFR = rules("FR1", "FR2", "FR3", "FR4", "FR5", "FR6", "FR7", "FR8")
QFF = rules("FF1", "FF2", "FF3", "FF4", "FF5", "FF6", "FF7", "FF8")
QHB = HB | {"B4"}
QUEEN_HALF = half(Branch(queen_half_cage, "black", QFR | QFF, QHB), QFR, QFF, hb=QHB)
# Keep the former B2 continuation as the negative control. The B1
# continuation remains current, so this probe isolates the historical B2 gap.
QUEEN_HALF_PREVIOUS = dict(QUEEN_HALF, B2=QHB)

# KQK quarter-board development draft.
QQB = rules("B1", "B2", "B3", "B4")
QQR = rules("R1", "R2", "R5", "R3", "R4")
QQL = rules("L1", "L2", "L3", "L4")
QQM = rules("M1", "M2")
QUEEN_QUARTER = {
    # Phase four (or five) if one-line cage; otherwise phase two, or phase three
    # when phase two's entry fails (phase three's entry then holds).
    "B1": Branch(queen_one_line, "black", QQL | QQM, rules("A1") | QQR),
    "B2": Branch(king_outside, "black", rules("A1") | QQR | QQL | QQM, QQB),
    "B3": QQB,
    "B4": QQB,
    "A1": QQR | QQL | QQM,  # proceed to phase three
    "R1": Branch(queen_final_cage, "black", QQM, QQL),  # M1 if final; otherwise L1
    "R2": QQR,
    "R5": rules("R5.2"),
    "R5.2": Branch(queen_one_line, "white", QQL | QQM, QQR),
    "R3": QQR,
    "R4": QQR,
    "L1": QQM,
    "L2": QQL,
    "L3": QQL,
    "L4": QQL,
    "M1": QQM,
}


class Ends:
    """A rule without continuation: it ends play, or performs a stated task."""

    def __init__(self, phrase, single_move=True):
        self.phrase, self.single_move = phrase, single_move


AFTER = "Then after any Black move, "
# One sentence after a phase's rule list that gives the continuation of every
# king move in that list (KQK knight follow, phase four).
SHARED_KING_CONTINUATION = "After each king move and Black's reply, continue with "
TEXT = {
    "KRK quarter-board": {
        "C1": Ends("perform the rare corner start mate", single_move=False),
        "C2": AFTER + "proceed to phase three.",
        "C3": AFTER + "proceed to phase two.",
        "C4": AFTER + "continue with C1.",
        "B1": Ends("perform the rare corner start mate", single_move=False),
        "B2": AFTER + "proceed to phase three.",
                "B4": "Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with B1.",
        # "If so": immediately after moving the rook, there is a one-line quarter cage.
        "R1": "If so, proceed to phase four after Black's reply. Otherwise, continue with R1 after Black's reply.",
        "R2": "If so, proceed to phase four after Black's reply. Otherwise, continue with R1 after Black's reply.",
        # Document order since 2026-11-29: 3.3 Approach (R4), 3.4 King waiting move (R3).
        "R4": AFTER + "continue with R1.",
        "R3": AFTER + "continue with R1.",
        "FR1": AFTER + "continue with FR1.",
        "FR3": AFTER + "continue with MR1.",
        "FR4": AFTER + "continue with FR1.",
        "FR5": AFTER + "continue with FR1.",
        "FF1": AFTER + "continue with FF1.",
        "FF3": AFTER + "continue with MF1.",
        "FF4": AFTER + "continue with FF1.",
        "FF5": AFTER + "continue with FF1.",
        "MR1": Ends("That is mate."),
        "MR2": Ends("That is mate.", single_move=False),
        "MF1": Ends("That is mate."),
        "MF2": Ends("That is mate.", single_move=False),
    },
    "KRK half-board": {
        "Z1": Ends("Perform this three-move manoeuvre:", single_move=False),
        "Z2": Ends("perform this three-move manoeuvre:", single_move=False),
        "B1": AFTER + "proceed to phase two.",
        "B2": AFTER + "continue with B1.",
        "B3": AFTER + "continue with B1.",
        "B4": AFTER + "continue with B1.",
        "FR1": AFTER + "continue with FR1.",
        "FR2": AFTER + "continue with FR1.",
        "FR3": AFTER + "continue with FR1.",
        "FR4": "If the check is on another rank, then after any Black move, continue with FR1.",
        "FR5": AFTER + "continue with FR1.",
        "FR6": AFTER + "continue with FR1.",
        "FF1": AFTER + "continue with FF1.",
        "FF2": AFTER + "continue with FF1.",
        "FF3": AFTER + "continue with FF1.",
        "FF4": "If the check is on another file, then after any Black move, continue with FF1.",
        "FF5": AFTER + "continue with FF1.",
        "FF6": AFTER + "continue with FF1.",
    },
    "KQK knight follow": {
        "Z1": Ends("This is mate."),
        "C1": AFTER + "proceed to phase two.",
        "C2": "After any Black reply, proceed to phase two if there is a valid quarter cage. Otherwise, continue with C1.",
        "C3": AFTER + "continue with C1.",
        "C4": AFTER + "continue with C1.",
        "A1": AFTER + "proceed to phase three.",
        "A2": "After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with A1.",
        "F1": AFTER + "continue with M2.",
        "F2": AFTER + "continue with F1.",
        "F3": AFTER + "continue with F1.",
        # "If so": immediately after moving the queen, there is a target cage.
        "F4": "If so, continue with M2 after Black's reply. Otherwise, continue with F1 after Black's reply.",
        "F5": AFTER + "continue with F1.",
        # Phase four in document order: 4.1 Mate is M2; the king moves 4.2,
        # 4.3 and 4.4 (M1, M3, M4) share the sentence after the list.
        "M2": Ends("This is mate."),
        "M1": SHARED_KING_CONTINUATION + "M2.",
        "M3": SHARED_KING_CONTINUATION + "M2.",
        "M4": SHARED_KING_CONTINUATION + "M2.",
    },
    "KQK half-board": {
        "B1": "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two.",
        "B2": "Then after Black's move, if there is a valid half cage, proceed to phase two. Otherwise, continue with B1.",
        "B3": AFTER + "continue with B1.",
        "B4": AFTER + "continue with B1.",
        "FR1": AFTER + "continue with FR1.",
        "FR2": AFTER + "continue with FR1.",
        "FR3": AFTER + "continue with FR1.",
        "FR4": "If the check is on another rank, then after any Black move, continue with FR1.",
        "FR5": "Then if this move produces mate, we are finished. Otherwise, after any Black move, continue with FR1.",
        "FR6": AFTER + "continue with FR1.",
        "FR7": AFTER + "continue with FR1.",
        "FR8": "Then if this move produces mate, we are finished. Otherwise, after any Black move, continue with FR1.",
        "FF1": AFTER + "continue with FF1.",
        "FF2": AFTER + "continue with FF1.",
        "FF3": AFTER + "continue with FF1.",
        "FF4": "If the check is on another file, then after any Black move, continue with FF1.",
        "FF5": "Then if this move produces mate, we are finished. Otherwise, after any Black move, continue with FF1.",
        "FF6": AFTER + "continue with FF1.",
        "FF7": AFTER + "continue with FF1.",
        "FF8": "Then if this move produces mate, we are finished. Otherwise, after any Black move, continue with FF1.",
    },
    'KQK knight push': {
        "C1": "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase four if there is a one-line quarter cage; otherwise proceed to phase two.",
        "C2": "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with C1.",
        "C3": AFTER + "continue with C1.",
        "A1": "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three.",
        "FR1": "Then if after White's move there is a final cage, after any Black move, continue with M1. Otherwise, after any Black move, continue with L1 if there is a one-line quarter cage; otherwise continue with FR1.",
        "FR2": "Then after any Black move, continue with M1 if there is a final cage; otherwise continue with L1.",
        "FR3": AFTER + "continue with FR1.",
        "FR4": AFTER + "continue with FR1.",
        "FR5": AFTER + "continue with FR1.",
        "FF1": "Then if after White's move there is a final cage, after any Black move, continue with M1. Otherwise, after any Black move, continue with L1 if there is a one-line quarter cage; otherwise continue with FF1.",
        "FF2": "Then after any Black move, continue with M1 if there is a final cage; otherwise continue with L1.",
        "FF3": AFTER + "continue with FF1.",
        "FF4": AFTER + "continue with FF1.",
        "FF5": AFTER + "continue with FF1.",
        "L1": AFTER + "continue with M1.",
        "L2": AFTER + "continue with L1.",
        "L3": AFTER + "continue with L1.",
        "L4": AFTER + "continue with L1.",
        "M1": AFTER + "continue with M1.",
        "M2": Ends("Move the queen to the mating square."),
    },
}
TEXT["KQK quarter-board"] = {
    "B1": "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase four if there is a one-line quarter cage; otherwise proceed to phase two.",
    "B2": "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with B1.",
    "B3": "Then after any Black move, continue with B1.",
    "B4": "Then after any Black move, continue with B1.",
    "A1": "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three.",
    "R1": "Then after any Black move, continue with M1 if there is a final cage; otherwise continue with L1.",
    "R2": "Then after any Black move, continue with R1.",
    "R5": "If after the queen move there is a one-line quarter cage, then after Black's reply proceed to phase four. Otherwise, after Black's reply continue with R1.",
    "R3": "Then after any Black move, continue with R1.",
    "R4": "Then after any Black move, continue with R1.",
    "L1": "Then after any Black move, continue with M1.",
    "L2": "Then after any Black move, continue with L1.",
    "L3": "Then after any Black move, continue with L1.",
    "L4": "Then after any Black move, continue with L1.",
    "M1": "Then after any Black move, continue with M1.",
    "M2": Ends("This is mate."),
}
for direction, line in (("R", "rank"), ("F", "file")):
    # The trap mate's two moves stand in their own section since 2026-11-30.
    TEXT["KRK half-board"]["F" + direction + "7"] = (
        "Then after Black's reply, if we still have a " + line + " cage, continue with F"
        + direction + f"1. Otherwise perform the trap mate in {line} play.")
DOCS = {
    "KRK quarter-board": "krk-quarter-board-method.md",
    "KRK half-board": "krk-half-board-method.md",
    "KQK knight follow": "kqk-knight-follow-method.md",
    "KQK half-board": "kqk-half-board-method.md",
    "KQK quarter-board": "kqk-quarter-board-method.md",
    'KQK knight push': "kqk-knight-push-method.md",
}
# Rules whose meaning the label check cannot test: they never label a graph
# edge: they start a task
# whose moves carry the task's own label (quarter C1/B1).
UNLABELLED = {
    "KRK quarter-board": {"C1", "B1"},
    "KRK half-board": set(),
    "KQK knight follow": set(),
    "KQK half-board": set(),
    "KQK quarter-board": set(),
    'KQK knight push': set(),
}
# A numbered manoeuvre step belongs to its parent instruction, not another rule.
STEP_PARENTS = {"KRK quarter-board": {"R2.2": "R2", "MR2.2": "MR2", "MF2.2": "MF2"},
                "KRK half-board": {"FR7.2": "FR7", "FF7.2": "FF7"},
                "KQK quarter-board": {"R5.2": "R5"}}
# Moves of a manoeuvre whose rule ends play: they continue within the manoeuvre.
MANOEUVRE_MOVES = {"KRK half-board": {"Z1.1", "Z1.2", "Z2.1", "Z2.2"}}
# KRK half-board FR4 as it read before c3935ad, with no continuation. The text
# check must reject it.
OLD_KRK_HALF_FR4 = """- **FR4 Check.** If the kings stand in opposition, move the rook along its
  file onto the black king's rank to check. If that is rank 1 or rank 8,
  it is mate.
"""

CONTINUATION_MARKERS = (r"after any Black move|without making a move|continue with|"
                        r"proceed to|follow Z\d|follow the \w+ instructions")


def rule_bullets(markdown):
    """Rule label -> whitespace-normalised body, from the instructions only."""
    import re
    markdown = legacy_document(markdown)
    markdown = re.sub(r"\[([^\]]+)\]\(#[a-z0-9-]+\)", r"\1", markdown)
    instructions = re.split(r"^##+ Explanations", markdown, flags=re.M)[0]
    # Uniqueness markers are explanatory typography, not continuation text.
    instructions = instructions.replace(r"\*", "")
    instructions = re.sub(r"(?m)(?<=\*\*) \*(?=[ \t]|$)| \*$", "", instructions)
    # Standalone reader notes remain in review excerpts, outside rule bodies.
    # Block lines such as "**For a one-rank cage …**" and "**Otherwise, for a
    # one-file cage …**" (KRK quarter-board, 2026-10-26) end the rule before them.
    found = re.findall(r"^- \*\*([A-Z]+\d+)\b[^*]*\*\*(.*?)(?=^- \*\*|^#|^\*\*(?:For|Otherwise)\b|^(?:\*\*)?Note:|\Z)",
                       instructions, re.S | re.M)
    bodies = {rule: " ".join(body.split()) for rule, body in found}
    # A sentence after the list that continues every king move of the list:
    # it follows the last rule and also belongs to the earlier king-move rules
    # with the same phase prefix that state no continuation of their own.
    shared = re.compile(re.escape(SHARED_KING_CONTINUATION) + r"[A-Z]+\d+\.$")
    for last, body in list(bodies.items()):
        match = shared.search(body)
        if not match:
            continue
        prefix = last.rstrip("0123456789")
        for rule, other in bodies.items():
            if (rule != last and rule.rstrip("0123456789") == prefix
                    and "move our king" in other and continuation(other) is None):
                bodies[rule] = other + " " + match[0]
    # Manoeuvres stay inside their rule's body: KRK half-board 0.1/0.2 and the
    # two moves after the 2.R5/2.F5 check, like the quarter-board manoeuvres.
    return bodies


def continuation(body):
    """The rule's continuation as written, or None."""
    import re
    if " - Then " in " " + body:
        return body[body.index("- Then ") + 2:]
    mate_or_continue = "Then if this move produces mate, we are finished."
    if mate_or_continue in body:
        return body[body.index(mate_or_continue):]
    sentences = re.split(r"(?<=\.) ", body)
    hits = [s for s in sentences if re.search(CONTINUATION_MARKERS, s)]
    return " ".join(hits) if hits else None


def text_problems(markdown, expected):
    problems = []
    bullets = rule_bullets(markdown)
    for rule, body in bullets.items():
        want, got = expected.get(rule), continuation(body)
        if want is None:
            problems.append(f"{rule}: not recorded in TEXT")
        elif isinstance(want, Ends):
            if got is not None:
                problems.append(f"{rule}: recorded as ending play, but continues: {got}")
            elif want.phrase not in body:
                problems.append(f"{rule}: no continuation and no '{want.phrase}'")
        elif got != want:
            problems.append(f"{rule}: continuation {got!r} differs from TEXT {want!r}")
    for rule in expected:
        if rule not in bullets:
            problems.append(f"{rule}: in TEXT but not in the document")
    return problems


def table_problems(name, table, expected, labels):
    """Every labelled rule with a continuation has a meaning, and vice versa."""
    labelled = {label for labs in labels.values() for label in labs}
    continuing = {r for r, t in expected.items() if not isinstance(t, Ends)}
    continuing |= {step for step, parent in STEP_PARENTS.get(name, {}).items()
                   if parent in continuing}
    continuing |= MANOEUVRE_MOVES.get(name, set())
    problems = [f"{r}: continuation has no meaning in the table"
                for r in sorted(continuing & labelled - set(table) - UNLABELLED[name])]
    problems += [f"{r}: table entry without a continuation in TEXT"
                 for r in sorted(set(table) - continuing)]
    return problems


def ending_problems(expected, labels, edges):
    """Single-move rules recorded as ending play must end play on every edge."""
    wrong = Counter()
    for node, white, black, target, label in edges:
        rule = expected.get(label)
        if isinstance(rule, Ends) and rule.single_move and target != "-":
            wrong[label] += 1
    return dict(sorted(wrong.items()))


def mirrored(text):
    """Rank wording as file wording: FR<->FF, MR<->MF, edge lines swapped."""
    import re
    pairs = [("rank 1 or rank 8", "the a-file or h-file"), ("files a--d", "ranks 1--4"),
             # 2.R5/2.F5 name the edge lines Black's king must be off.
             ("king is not on rank 1 or rank 8", "king is not on file a or file h"),
             ("files e--h", "ranks 5--8"), ("file h", "rank 8"), ("file a", "rank 1"),
             ("file c", "rank 3"), ("file f", "rank 6"),
             ("file a or b", "rank 1 or 2"), ("file g or h", "rank 7 or 8"),
             ("rank", "file"), ("ranks", "files"),
             # Step names: the rank rule's manoeuvre ends with a file mate.
             ("Rank mate", "File mate")]
    swaps = {}
    for one, other in pairs:
        swaps[one], swaps[other] = other, one
    pattern = "|".join(sorted(map(re.escape, swaps), key=len, reverse=True))
    text = re.sub(rf"\b({pattern})\b", lambda m: swaps[m.group(1)], text)
    return re.sub(r"\b([FM])([RF])(?=\d)",
                  lambda m: m.group(1) + ("F" if m.group(2) == "R" else "R"), text)


def symmetry_problems(expected):
    """FRn and FFn continuations must be each other's mirror image."""
    problems = []
    for rule, text in expected.items():
        twin = "FF" + rule[2:] if rule.startswith("FR") else None
        if twin is None or twin not in expected:
            continue
        a, b = expected[rule], expected[twin]
        if isinstance(a, Ends) or isinstance(b, Ends):
            if type(a) is not type(b):
                problems.append(f"{rule}/{twin}: one ends play, the other continues")
        elif mirrored(a) != b:
            problems.append(f"{rule}/{twin}: {a!r} does not mirror {b!r}")
    return problems


# Whole-rule asymmetries Daniel has not yet resolved, reported on every run.
KNOWN_ASYMMETRIES = {
    ("KRK half-board", "FR2/FF2"): "FF2's '(never increases distance to mate)' is an open TASKS item",
}


def body_symmetry_problems(name, markdown):
    """Every FFn rule must be its FRn rule with rank and file swapped."""
    bullets = rule_bullets(markdown)
    problems, known = [], []
    for rule, body in bullets.items():
        twin = "FF" + rule[2:] if rule.startswith("FR") else None
        if twin is None or twin not in bullets or mirrored(body) == bullets[twin]:
            continue
        pair = f"{rule}/{twin}"
        (known if (name, pair) in KNOWN_ASYMMETRIES else problems).append(pair)
    return problems, known


def loose_starts(expected, labels, edges):
    """'continue with X' where the rule played next is never X itself.

    Reported, not failed: the continuation is correct, but it could name a
    later rule. Rule order is the document's order in `TEXT`.
    """
    import re
    order = {rule: i for i, rule in enumerate(expected)}
    seen = defaultdict(set)
    for node, white, black, target, label in edges:
        if target != "-":
            seen[label] |= labels[target]
    report = {}
    for rule, text in expected.items():
        if isinstance(text, Ends):
            continue
        m = re.fullmatch(r"(?:Then |If [^,]*, then )after any Black move, continue with ([A-Z]+\d+)\.", text)
        if not m or rule not in seen:
            continue
        start = m.group(1)
        same_group = [r for r in seen[rule] if r in order and r[:-1] == start[:-1]]
        if same_group and start not in seen[rule]:
            first = min(same_group, key=order.get)
            report[rule] = f"continues with {start}, but the next rule is never before {first}"
    return report


METHODS = [
    ("KRK quarter-board", "krk_daniel", "--quarter", QUARTER, QUARTER_PREVIOUS),
    ("KRK half-board", "krk_daniel", "--half", KRK_HALF, KRK_HALF),
    ("KQK knight follow", "kqk_daniel", "--knight-follow", KNIGHT_FOLLOW, KNIGHT_FOLLOW_ALWAYS_CONTINUE_CONTROL),
    ("KQK knight push", "kqk_daniel", "--knight-push", KNIGHT_PUSH, KNIGHT_PUSH),
    ("KQK half-board", "kqk_daniel", "--half", QUEEN_HALF, QUEEN_HALF_PREVIOUS),
    ("KQK quarter-board", "kqk_daniel", "--quarter", QUEEN_QUARTER, QUEEN_QUARTER),
]

# Gaps the previous wording must show on the CURRENT graphs, per method.
# Removing B3 on 2026-11-16 exposes additional B4 exits, including one-line cages;
# the deliberately wrong B4 -> B1 control must reject all 1,920 of those exits.
EXPECTED_PREVIOUS = {
    "KQK knight push": {},
    "KRK quarter-board": {"B4 -> R1": 1600, "B4 -> FR1": 160, "B4 -> FF1": 160, "FR3 -> MR1": 4, "FR3 -> MR2": 4,
                          "FF3 -> MF1": 4, "FF3 -> MF2": 4},
    "KRK half-board": {},
    # Synthetic wrong-continuation control since 2026-11-25: 2.2 (A2) without
    # its condition, always continuing with 2.1. It must flag the 13,280 exits
    # where Black's reply leaves the queen at knight distance: 6,808 to Follow,
    # 256 to an inversion and 6,216 to phase four (32 to 4.1 Mate, 1,072 to
    # 4.2, 48 to 4.3 and 5,064 to 4.4).
    "KQK knight follow": {"A2 -> F2": 128, "A2 -> F3": 128, "A2 -> F4": 6808,
                            "A2 -> M1": 1072, "A2 -> M2": 32, "A2 -> M3": 48,
                            "A2 -> M4": 5064},
    "KQK half-board": {"B2 -> FF6": 64, "B2 -> FF7": 48, "B2 -> FF8": 16,
                       "B2 -> FR6": 64, "B2 -> FR7": 48, "B2 -> FR8": 16},
    "KQK quarter-board": {},
}


def run(binary, *args):
    command = [str(binary), *args]
    if os.name == "nt":
        native = binary.with_suffix(".exe")
        if native.is_file():
            command = [str(native), *args]
        else:
            path = binary.resolve()
            linux = "/mnt/" + str(path)[0].lower() + "/" + str(path)[3:].replace("\\", "/")
            command = ["wsl", "-d", "Ubuntu", "--", linux, *args]
    output = subprocess.run(command, check=True, capture_output=True, text=True).stdout
    method = ("krk-half" if "--half" in args else "krk-quarter") if "krk" in binary.name else ("kqk-half" if "--half" in args else "kqk-quarter" if "--quarter" in args else "kqk-knight-push" if "--knight-push" in args else "kqk-knight-follow")
    return legacy_text(output, method)


def read_graph(text):
    source, labels, edges = None, defaultdict(set), []
    fens = {}
    for line in text.splitlines():
        parts = line.split("\t")
        if parts[0] == "source":
            source = parts[1]
        elif parts[0] == "node":
            fens[parts[1]] = parts[5]
        elif parts[0] == "edge":
            label = parts[6].split()[0]
            labels[parts[1]].add(label)
            edges.append((parts[1], parts[3], parts[4], parts[5], label))
    return source, fens, labels, edges


def square(name):
    return "abcdefgh".index(name[0]) + 8 * (int(name[1]) - 1)


def pieces(fen):
    """Our king, our rook or queen, and Black's king from a graph FEN."""
    found = {}
    for row, text in enumerate(fen.split()[0].split("/")):
        file = 0
        for ch in text:
            if ch.isdigit():
                file += int(ch)
            else:
                found[ch] = file + 8 * (7 - row)
                file += 1
    return found["K"], found.get("R", found.get("Q")), found["k"]


def after(position, move):
    k, p, b = position
    frm, to = square(move[:2]), square(move[2:4])
    if frm == k:
        return to, p, b
    if frm == p:
        return k, to, b
    assert frm == b, move
    return k, p, to


def gaps(table, fens, labels, edges, invert=False):
    """Edges whose next rules fall outside the written continuation.

    Returns the gaps, an example of each, the edges checked per rule, the
    branch taken per conditional rule and the number of failed edges. With
    invert, every condition is negated; this must flag every conditional edge.
    """
    found, examples, checked, branches = Counter(), {}, Counter(), Counter()
    wrong_edges = 0
    for node, white, black, target, label in edges:
        if target == "-" or label not in table:
            continue
        checked[label] += 1
        allowed = table[label]
        depth = 0
        while isinstance(allowed, Branch):
            position = after(pieces(fens[node]), white)
            if allowed.after == "black":
                position = after(position, black)
            holds = allowed.condition(*position) != invert
            step = "exit" if holds else "restart"
            branches[f"{label} {step}" if depth == 0 else f"{label} {step}-{depth + 1}"] += 1
            allowed = allowed.yes if holds else allowed.no
            depth += 1
        following = labels[target]
        if not following <= allowed:
            wrong_edges += 1
            for rule in sorted(following - allowed):
                key = f"{label} -> {rule}"
                found[key] += 1
                examples.setdefault(key, f"{fens[node]} {white} {black}")
    return (dict(sorted(found.items())), examples, dict(sorted(checked.items())),
            dict(sorted(branches.items())), wrong_edges)


# Rules whose move must (True) or must not (False) leave the final cage.
FINAL_CAGE_CLAIMS = {
    "KRK quarter-board": {"FR3": True, "FF3": True, "FR4": False, "FF4": False,
                          "FR5": False, "FF5": False},
}


def final_cage_claims(claims, fens, edges):
    """Moves (including mating ones) contradicting a final-cage claim."""
    wrong, checked = Counter(), Counter()
    for node, white, black, target, label in edges:
        if label in claims:
            checked[label] += 1
            if quarter_final(*after(pieces(fens[node]), white)) != claims[label]:
                wrong[label] += 1
    return dict(sorted(wrong.items())), dict(sorted(checked.items()))


def conditional_edges(table, checked):
    return sum(c for rule, c in checked.items() if isinstance(table.get(rule), Branch))


def maneuver_problems(name, fens, edges):
    """R2 selects a king move; its mandatory second step is a guarded restoration."""
    if name not in ("KRK quarter-board", "KQK quarter-board"):
        return {}, {}
    king_rule, restore_rule = ("R2", "R2.2") if name == "KRK quarter-board" else ("R5", "R5.2")
    errors, checked, rook_choices = Counter(), Counter(), defaultdict(set)
    for node, white, black, target, label in edges:
        if label not in (king_rule, restore_rule):
            continue
        checked[label] += 1
        before = pieces(fens[node])
        moved = after(before, white)
        if label == king_rule:
            if moved[0] == before[0] or moved[1] != before[1]:
                errors["R2 must move the king"] += 1
            if quarter_cage(*moved):
                errors["R2 king step must open the cage"] += 1
        else:
            rook_choices[node].add(white)
            if moved[0] != before[0] or moved[1] == before[1]:
                errors["R2.2 must move the rook"] += 1
            if not adjacent(moved[0], moved[1]) or not quarter_cage(*moved):
                errors["R2.2 must restore a cage on a guarded square"] += 1
            if name == "KQK quarter-board" and (moved[1] % 8 != before[1] % 8 and moved[1] // 8 != before[1] // 8):
                errors["queen restoration must follow a rank or file"] += 1
    if any(len(choices) != 1 for choices in rook_choices.values()):
        errors["R2.2 restoration is not unique"] += 1
    if name == "KRK quarter-board":
        wait_errors, wait_checked = wait_and_mate_problems(fens, edges)
        errors.update(wait_errors)
        checked.update(wait_checked)
    return dict(errors), dict(checked)


def wait_and_mate_problems(fens, edges):
    """5.R2/5.F2 (MR2/MF2): a rook wait, one Black reply, then the mating step."""
    labels = defaultdict(set)
    for node, white, black, target, label in edges:
        labels[node].add(label)
    errors, checked, replies = Counter(), Counter(), defaultdict(set)
    for node, white, black, target, label in edges:
        if label not in ("MR2", "MF2", "MR2.2", "MF2.2"):
            continue
        checked[label] += 1
        before = pieces(fens[node])
        moved = after(before, white)
        if moved[0] != before[0] or moved[1] == before[1]:
            errors[f"{label} must move the rook"] += 1
        if label in ("MR2", "MF2"):
            step = label + ".2"
            replies[node].add((white, black))
            if abs(moved[1] - before[1]) != (8 if label == "MR2" else 1):
                errors[f"{label} must move the rook one square along its " + ("file" if label == "MR2" else "rank")] += 1
            if not adjacent(moved[0], moved[1]):
                errors[f"{label} must move the rook to a square guarded by our king"] += 1
            if target == "-" or labels[target] != {step}:
                errors[f"{label} must be followed by {step} alone"] += 1
        else:
            same_file = moved[1] % 8 == before[1] % 8
            if same_file != (label == "MR2.2"):
                errors[f"{label} must move the rook along its " + ("file" if label == "MR2.2" else "rank")] += 1
            line = (lambda s: s // 8) if label == "MR2.2" else (lambda s: s % 8)
            if line(moved[1]) != line(before[2]) or line(before[2]) not in (0, 7):
                errors[f"{label} must move the rook onto the black king's edge " + ("rank" if label == "MR2.2" else "file")] += 1
            if target != "-":
                errors[f"{label} must mate"] += 1
    if any(len(pairs) != 1 for pairs in replies.values()):
        errors["MR2/MF2: the wait or Black's reply is not unique"] += 1
    return errors, checked


def maneuver_text_problems(name, markdown):
    if name == "KQK quarter-board":
        required = ("perform this two-move manoeuvre: 1. Move our king to the queen shrink target. "
                    "2. After Black's reply, identify the corner on Black's side of both the "
                    "queen's rank and file. Move the queen along its rank or file to a square "
                    "guarded by our king that restores the valid quarter cage at that corner.")
        return [] if required in rule_bullets(markdown).get("R5", "") else ["R5: two-move manoeuvre steps differ"]
    if name == "KRK half-board":
        # Phase zero as two three-move manoeuvres (Daniel, 2026-11-14). 0.2 is
        # 0.1 with rank and file swapped and without the condition.
        # Step 1 names the rook's destination line since 2026-11-30; the
        # mating move names Black's king's line only.
        rank = ("Perform this three-move manoeuvre: "
                "1. **Prepare rook waiting move.** Move the rook to rank 3 if the kings are on rank 1, "
                "or to rank 6 if the kings are on rank 8. "
                "2. **Rook waiting move.** After Black's reply, move the rook one square along its rank farther "
                "from Black's king's file. If that would leave the board, move it one "
                "square the other way instead. 3. **File mate.** After Black's reply, move the rook "
                "onto Black's king's file: mate.")
        # 0.1, kings sharing a file: the rook mates on Black's king's rank.
        file = "If the kings share a file, perform" + mirrored(rank)[len("Perform"):]
        bodies = rule_bullets(markdown)
        problems = [f"{rule}: three-move manoeuvre steps differ"
                    for rule, required in (("Z1", rank), ("Z2", file)) if bodies.get(rule, "") != required]
        # The trap mate after 2.R5/2.F5, in its own section after phase two.
        import re
        play = ("Perform this two-move manoeuvre: "
                "1. **Rook waiting move.** Move the rook to the edge file farthest from Black's king's file. "
                "If it is already on that file, move it one square inward instead. "
                "2. **File mate.** After Black's reply, move the rook onto Black's king's file: mate.")
        legacy = legacy_document(markdown, "krk-half")
        for axis, parent, required in (("rank", "FR7", play), ("file", "FF7", mirrored(play))):
            heading = f"### Trap mate in {axis} play ({parent})"
            section = re.search(r"^" + re.escape(heading) + r"\n(.*?)(?=^#|\Z)", legacy, re.S | re.M)
            trap = " ".join(section[1].replace(" *\n", "\n").split()) if section else ""
            if trap != required:
                problems.append(f"trap mate in {axis} play: two-move manoeuvre steps differ")
        return problems
    if name != "KRK quarter-board":
        return []
    # Rook step worded from the king's line and Black's side (Daniel, 2026-11-14),
    # replacing the corner lookup of 2026-10-26; still read from the current board.
    required = ("perform this two-move manoeuvre: 1. **King to shrink target.** Move our king to that king shrink target. "
                "2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook "
                "one square along its file towards Black's king's rank. Otherwise move "
                "the rook one square along its rank towards Black's king's file.")
    problems = [] if required in rule_bullets(markdown).get("R2", "") else ["R2: two-move manoeuvre steps differ"]
    # Wait and mate as one manoeuvre (Daniel, 2026-11-13): no remembered corner.
    for rule, along, edge in (("MR2", "file", "rank"), ("MF2", "rank", "file")):
        required = (f"Perform this two-move manoeuvre: 1. **Rook waiting move.** Move the rook one square along its {along} "
                    f"to the square guarded by our king. 2. **{edge.capitalize()} mate.** After Black's reply, move the rook "
                    f"onto Black's king's {edge}. That is mate.")
        if rule_bullets(markdown).get(rule, "") != required:
            problems.append(f"{rule}: two-move manoeuvre steps differ")
    return problems


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--output", type=Path, default=ROOT / "target" / "explicit-continuations.json")
    args = parser.parse_args()
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result = {"checker_sha256_lf": hashlib.sha256(checker).hexdigest(), "methods": {}}
    ok = True
    for name, binary, flag, current, previous in METHODS:
        binary = args.binary_dir / binary
        graph = run(binary, flag, "graph")
        audit = run(binary, flag, "audit").strip().splitlines()
        source, fens, labels, edges = read_graph(graph)
        now, now_examples, checked, branches, _ = gaps(current, fens, labels, edges)
        before, before_examples, _, _, _ = gaps(previous, fens, labels, edges)
        inverted, _, _, _, inverted_edges = gaps(current, fens, labels, edges, invert=True)
        conditional = conditional_edges(current, checked)
        claim_errors, claim_checked = final_cage_claims(
            FINAL_CAGE_CLAIMS.get(name, {}), fens, edges)
        maneuver_errors, maneuver_checked = maneuver_problems(name, fens, edges)
        markdown = legacy_document((ROOT / "docs" / "methods" / DOCS[name]).read_text(), name)
        wording = text_problems(markdown, TEXT[name])
        wording += table_problems(name, current, TEXT[name], labels)
        endings = ending_problems(TEXT[name], labels, edges)
        wording += symmetry_problems(TEXT[name])
        body_problems, body_known = body_symmetry_problems(name, markdown)
        wording += [f"{pair}: rule bodies do not mirror" for pair in body_problems]
        wording += maneuver_text_problems(name, markdown)
        loose = loose_starts(TEXT[name], labels, edges)
        payload = graph.split("\n", 1)[1].encode()
        entry = {
            "source": source,
            "graph_payload_sha256": hashlib.sha256(payload).hexdigest(),
            "audit": audit,
            "edges_checked": checked,
            "conditional_branches": branches,
            "conditional_edges": conditional,
            "inverted_condition_gaps": sum(inverted.values()),
            "inverted_condition_edges_flagged": inverted_edges,
            "text_problems": wording,
            "ending_rules_not_ending": endings,
            "continuations_that_could_start_later": loose,
            "known_body_asymmetries": {p: KNOWN_ASYMMETRIES[(name, p)] for p in body_known},
            "final_cage_claims_checked": claim_checked,
            "final_cage_claim_errors": claim_errors,
            "maneuver_steps_checked": maneuver_checked,
            "maneuver_step_errors": maneuver_errors,
            "gaps_current_wording": now,
            "gaps_current_examples": now_examples,
            "gaps_previous_wording": before,
            "gaps_previous_examples": before_examples,
        }
        result["methods"][name] = entry
        # Branch sets are disjoint, so an inverted condition fails every edge.
        # An uncommitted axis choice can give a successor two rule labels: count a failed edge once,
        # while retaining the per-rule gap counts for diagnostic evidence.
        passed = (not now and before == EXPECTED_PREVIOUS[name]
                  and inverted_edges == conditional
                  and not claim_errors and not maneuver_errors
                  and not wording and not endings
                  and set(claim_checked) == set(FINAL_CAGE_CLAIMS.get(name, {})))
        ok &= passed
        print(f"{name}: {sum(checked.values())} edges checked; "
              f"gaps now {sum(now.values())}, previous wording {sum(before.values())} "
              f"{'(as expected)' if before == EXPECTED_PREVIOUS[name] else '(UNEXPECTED)'}")
        print(f"    conditional edges {conditional}, flagged when inverted "
              f"{inverted_edges}; branches {branches}")
        print(f"    document continuations: {len(TEXT[name])} rules, problems {wording or 'none'}; "
              f"ending rules that do not end play: {endings or 'none'}")
        if body_known:
            print(f"    known body asymmetries (reported): {body_known}")
        if loose:
            print(f"    could start later (reported, not failed): {loose}")
        if claim_checked:
            print(f"    final-cage claims checked {claim_checked}, errors {claim_errors}")
        for key, count in before.items():
            print(f"    previous {key}: {count}  e.g. {before_examples[key]}")
        print(f"    {audit[0]}")
    # Negative control: KRK half-board FR4 as it read before c3935ad.
    import re
    markdown = legacy_document((ROOT / "docs" / "methods" / DOCS["KRK half-board"]).read_text(), "krk-half")
    # FR4 has been titled "Check in king opposition" since e37aa56.
    old = re.sub(r"^- \*\*FR4 Check(?: in king opposition)?\.\*\*.*?(?=^- \*\*)", OLD_KRK_HALF_FR4, markdown,
                 count=1, flags=re.S | re.M)
    assert old != markdown, "old FR4 control did not find the current FR4"
    old_problems = [p for p in text_problems(old, TEXT["KRK half-board"]) if p.startswith("FR4:")]
    # Recording old FR4 as ending play instead must fail on the graph's checks
    # that are not on rank 1 or rank 8.
    as_ending = dict(TEXT["KRK half-board"], FR4=Ends("it is mate."))
    graph = run(args.binary_dir / "krk_daniel", "--half", "graph")
    _, _, half_labels, half_edges = read_graph(graph)
    old_endings = ending_problems(as_ending, half_labels, half_edges)
    # And FR4/FF4 as they read before 497726e must fail the symmetry check.
    drifted = dict(TEXT["KRK half-board"],
                   FR4="If the check is on another rank, then after any Black move, continue with FR2.",
                   FF4=AFTER + "continue with FF1.")
    drift_problems = [p for p in symmetry_problems(drifted) if p.startswith("FR4/FF4")]
    result["drifted_fr4_ff4_control"] = drift_problems
    print(f"drifted FR4/FF4 control: {'detected' if drift_problems else 'NOT DETECTED'}")
    # Whole bodies: FF4 as it read before 497726e (no mate sentence, FF1),
    # and queen half-board FF4's "file a or file h" before this check
    # (the straight check, FF5 before the 55bb4d3 renumbering).
    drifted_ff4 = re.sub(
        r"^- \*\*FF4 Check(?: in king opposition)?\.\*\*.*?(?=^- \*\*)",
        "- **FF4 Check.** If the kings stand in opposition, move the rook along its\n"
        "  rank onto the black king's file to check - Then after any Black move,\n"
        "  continue with FF1.\n", markdown, count=1, flags=re.S | re.M)
    assert drifted_ff4 != markdown, "FF4 control did not find the current FF4"
    queen = legacy_document((ROOT / "docs" / "methods" / DOCS["KQK half-board"]).read_text(), "kqk-half")
    old_ff5 = re.sub(r"A check on the a-file\s+or h-file is mate\.",
                     "A check on file a or file h is mate.", queen, count=1)
    assert old_ff5 != queen, "FF4 control did not find the current wording"
    body_controls = {
        "KRK half-board FF4": "FR4/FF4" in body_symmetry_problems("KRK half-board", drifted_ff4)[0],
        "KQK half-board FF4": "FR4/FF4" in body_symmetry_problems("KQK half-board", old_ff5)[0],
    }
    result["body_symmetry_controls"] = body_controls
    print(f"body symmetry controls: {body_controls}")
    control_ok = (len(old_problems) == 1 and old_endings.get("FR4", 0) > 0
                  and len(drift_problems) == 1 and all(body_controls.values()))
    ok &= control_ok
    result["old_fr4_control"] = {"text_problems": old_problems,
                                 "fr4_moves_not_ending_play": old_endings.get("FR4", 0),
                                 "passed": control_ok}
    print(f"old FR4 control: {old_problems}; as an ending rule, "
          f"{old_endings.get('FR4', 0)} FR4 moves do not end play -> "
          f"{'detected' if control_ok else 'NOT DETECTED'}")
    result["passed"] = ok
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    print("PASS" if ok else "FAIL", "->", args.output)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
