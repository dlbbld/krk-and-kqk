#!/usr/bin/env python3
"""Check each phase's written exit state in an exported method graph.

A phase is left when the next White move comes from a rule of another phase,
or when the game ends. The exit state is checked in the position after
Black's reply, or in the mated position. The predicates are written from the
method documents, not from the controllers.

Usage: exit_state_check.py METHOD graph.tsv [--json out.json]
METHOD is krk-half, krk-quarter, kqk-half, kqk-quarter or kqk-knight-follow.
"""

import argparse
import collections
import json
import re
import sys

import chess


from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

def sq(name):
    return (ord(name[0]) - 97, int(name[1]) - 1)


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class Pos:
    """Our king, our rook or queen, Black's king."""

    def __init__(self, wk, wp, bk):
        self.wk, self.wp, self.bk = wk, wp, bk

    @staticmethod
    def from_fen(fen):
        wk = wp = bk = None
        rows = fen.split()[0].split("/")
        for i, row in enumerate(rows):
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
        return Pos(wk, wp, bk)

    def after(self, uci):
        a, b = sq(uci[:2]), sq(uci[2:4])
        if a == self.wk:
            return Pos(b, self.wp, self.bk)
        return Pos(self.wk, b, self.bk)


# Half-board cages: Black's king on one side of the piece's line, our king on
# the other side.
def half_cage(p):
    if p.wp is None:
        return False
    rank = (p.bk[1] - p.wp[1]) * (p.wk[1] - p.wp[1]) < 0
    file = (p.bk[0] - p.wp[0]) * (p.wk[0] - p.wp[0]) < 0
    return rank or file


# Quarter-board cages: the block from the piece to a corner that holds Black's
# king off the piece's lines, with our king outside the block.
def quarter_cage(p):
    """Return (corner, interior files, interior ranks, size) or None."""
    if p.wp is None:
        return None
    q, b, k = p.wp, p.bk, p.wk
    if b[0] == q[0] or b[1] == q[1]:
        return None
    cf = 0 if b[0] < q[0] else 7
    cr = 0 if b[1] < q[1] else 7
    inside = min(cf, q[0]) <= k[0] <= max(cf, q[0]) and min(cr, q[1]) <= k[1] <= max(cr, q[1])
    if inside:
        return None
    fi, ri = abs(cf - q[0]), abs(cr - q[1])
    return (cf, cr), fi, ri, (fi + 1) * (ri + 1)


def one_line(p):
    c = quarter_cage(p)
    return c is not None and (c[1] == 1 or c[2] == 1)


def kqk_cage(p):
    """KQK quarter-type cage: the queen is not a knight's move from the
    block's corner, which is the same as the block not having six squares."""
    c = quarter_cage(p)
    return c if c is not None and c[3] != 6 else None


def kqk_one_line(p):
    c = kqk_cage(p)
    return c is not None and (c[1] == 1 or c[2] == 1)


def knight_follow_valid_cage(p):
    c = quarter_cage(p)
    return c is not None and c[3] not in (4, 6)


def kqk_final(p):
    """A one-line cage with the queen on its cage lock square."""
    c = quarter_cage(p)
    if c is None:
        return False
    (cf, cr), fi, ri, _ = c
    locks = []
    if ri == 1:  # rank cage: d7 e7 d2 e2
        locks.append((3 if cf == 0 else 4, 6 if cr == 7 else 1))
    if fi == 1:  # file cage: b5 g5 b4 g4
        locks.append((1 if cf == 0 else 6, 4 if cr == 7 else 3))
    return p.wp in locks


def krk_final(p):
    """Rook and king on the final targets, Black's king on the corner or the
    neighbouring edge square."""
    c = quarter_cage(p)
    if c is None:
        return False
    (cf, cr), fi, ri, _ = c
    inward_f = 1 if cf == 0 else -1
    inward_r = 1 if cr == 0 else -1
    if ri == 1:  # rank cage
        rook = (cf + 2 * inward_f, cr + inward_r)
        king = (cf + inward_f, cr + 2 * inward_r)
        black = {(cf, cr), (cf + inward_f, cr)}
        if p.wp == rook and p.wk == king and p.bk in black:
            return True
    if fi == 1:  # file cage
        rook = (cf + inward_f, cr + 2 * inward_r)
        king = (cf + 2 * inward_f, cr + inward_r)
        black = {(cf, cr), (cf, cr + inward_r)}
        if p.wp == rook and p.wk == king and p.bk in black:
            return True
    return False


def knight_distance(p):
    d = sorted((abs(p.wp[0] - p.bk[0]), abs(p.wp[1] - p.bk[1])))
    return d == [1, 2]


def connected(p):
    return cheb(p.wk, p.wp) == 1


# Each method: rule -> phase, and phase -> (written result, predicate).
# A predicate gets (entry position, position after White's move, position
# after Black's reply) and is only
# called for exits without mate. MATE marks phases whose result is checkmate
# only; OR_MATE marks results that also allow checkmate. Since 2026-11-12 a
# phase that can end the game must say so: a mate in any other phase fails.
MATE = "mate"


def rule_phase(method, rule):
    if method == "krk-half":
        return {"Z": "0", "B": "1", "FR": "2", "FF": "2"}[re.match(r"[A-Z]+", rule)[0]]
    if method == "krk-quarter":
        if rule == "Quick":
            return "mating task"
        return {"C": "1", "B": "2", "R": "3", "FR": "4", "FF": "4", "MR": "5", "MF": "5"}[
            re.match(r"[A-Z]+", rule)[0]]
    if method == "kqk-half":
        return {"Z": "0", "B": "1", "FR": "2", "FF": "2"}[re.match(r"[A-Z]+", rule)[0]]
    if method == "kqk-quarter":
        return {"Z": "0", "B": "1", "A": "2", "R": "3", "L": "4", "M": "5"}[
            re.match(r"[A-Z]+", rule)[0]]
    if method == "kqk-knight-follow":
        return {"Z": "0", "C": "1", "A": "2", "F": "3", "M": "4"}[re.match(r"[A-Z]+", rule)[0]]
    if method == "kqk-knight-push":
        return {"C": "1", "A": "2", "FR": "3", "FF": "3", "L": "4", "M": "5"}[
            re.match(r"[A-Z]+", rule)[0]]
    raise SystemExit(f"unknown method {method}")


def smaller_cage(entry, white, now):
    a, b = kqk_cage(entry), kqk_cage(now)
    return a is not None and b is not None and b[3] < a[3]


RESULTS = {
    "krk-half": {
        "0": ("checkmate", MATE),
        "1": ("a half cage", lambda e, w, p: half_cage(p)),
        "2": ("checkmate", MATE),
    },
    "krk-quarter": {
        "1": ("our king and rook connected, or checkmate", lambda e, w, p: connected(p)),
        "2": ("a quarter cage, or checkmate", lambda e, w, p: quarter_cage(p) is not None),
        "3": ("a one-line cage", lambda e, w, p: one_line(p)),
        "4": ("the target cage", lambda e, w, p: krk_final(p)),
        "5": ("checkmate", MATE),
        "mating task": ("checkmate", MATE),
    },
    "kqk-half": {
        "1": ("a half cage, or checkmate", lambda e, w, p: half_cage(p)),
        "2": ("checkmate", MATE),
    },
    "kqk-quarter": {
        "1": ("a quarter cage, or checkmate", lambda e, w, p: kqk_cage(p) is not None),
        "2": ("a smaller quarter cage, or checkmate", smaller_cage),
        "3": ("a one-line cage, possibly already the final cage", lambda e, w, p: kqk_one_line(p)),
        "4": ("the final cage", lambda e, w, p: kqk_final(p)),
        "5": ("checkmate", MATE),
    },
    # Since 2026-11-25: phase zero mates; phase two cannot mate and is left
    # with the queen at knight distance, either after Black's move or by the
    # queen's own last move. Since 2026-11-28 phase one can end in checkmate by
    # 1.2 Reach the edge (C2), and its exit state says so.
    "kqk-knight-follow": {
        "0": ("checkmate", MATE),
        "1": ("a valid quarter cage, or checkmate by 1.2", lambda e, w, p: knight_follow_valid_cage(p)),
        "2": ("a valid quarter cage with the queen at knight distance after Black's move, "
              "or reached by the queen's last move",
              lambda e, w, p: knight_follow_valid_cage(p) and (knight_distance(p) or knight_distance(w))),
        "3": ("the final cage", lambda e, w, p: kqk_final(p)),
        "4": ("checkmate", MATE),
    },
    'kqk-knight-push': {
        "1": ("a quarter cage, or checkmate", lambda e, w, p: kqk_cage(p) is not None),
        "2": ("a smaller quarter cage, or checkmate", smaller_cage),
        "3": ("a one-line quarter cage, possibly already the final cage",
              lambda e, w, p: kqk_one_line(p)),
        "4": ("the final cage", lambda e, w, p: kqk_final(p)),
        "5": ("checkmate", MATE),
    },
}

OR_MATE = {("krk-quarter", "1"), ("krk-quarter", "2"), ("kqk-half", "1"),
           ("kqk-knight-follow", "1")} | {
    (m, ph) for m in ("kqk-quarter", "kqk-knight-push") for ph in "12"}
# An exit state that names the mating rule: a mate by another rule fails.
MATE_ONLY_BY = {("kqk-knight-follow", "1"): {"C2"}}

# Extra facts reported for phases whose written result fails.
PROBES = {
    "cage": lambda p: kqk_cage(p) is not None,
    "knight distance": knight_distance,
    "final cage": kqk_final,
    "one-line cage": one_line,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("method", choices=sorted(RESULTS))
    ap.add_argument("graph")
    ap.add_argument("--json")
    args = ap.parse_args()
    method = args.method
    results = RESULTS[method]

    fens, roots, edges = {}, set(), []
    with open(args.graph) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if f[0] == "node":
                fens[f[1]] = f[5]
                if f[2] == "1":
                    roots.add(f[1])
            elif f[0] == "edge":
                edges.append((f[1], f[3], f[5], legacy(method, f[6].split()[0])))

    phases_at = collections.defaultdict(set)
    for parent, _, _, rule in edges:
        phases_at[parent].add(rule_phase(method, rule))
    mixed = [n for n, s in phases_at.items() if len(s) > 1]

    # The mating task of the KRK quarter-board method keeps the phase that
    # started it; it must run to mate without leaving its own label.
    task_breaks = 0

    stats = collections.defaultdict(lambda: collections.Counter())
    examples = collections.defaultdict(list)
    for parent, white, target, rule in edges:
        phase = rule_phase(method, rule)
        st = stats[phase]
        st["moves"] += 1
        text, pred = results[phase]
        if target == "-":
            board = chess.Board(fens[parent])
            board.push_uci(white)
            if not board.is_checkmate():
                st["game end without mate"] += 1
                examples[phase].append(("no mate", fens[parent], white))
                continue
            st["exits at mate"] += 1
            if pred is not MATE and ((method, phase) not in OR_MATE
                                     or rule not in MATE_ONLY_BY.get((method, phase), {rule})):
                st["mate exits where the exit state omits checkmate"] += 1
                if len(examples[phase]) < 3:
                    examples[phase].append(("mate, not in exit state", fens[parent], white))
            continue
        nxt = phases_at[target]
        if nxt == {phase}:
            continue
        if method == "krk-quarter" and nxt == {"mating task"}:
            if rule in ("C1", "B1") or phase == "mating task":
                continue
            task_breaks += 1
        if method == "krk-quarter" and phase == "mating task":
            task_breaks += 1
            continue
        st["exits after Black's reply"] += 1
        st["next phase " + "/".join(sorted(nxt))] += 1
        entry = Pos.from_fen(fens[parent])
        after_white = entry.after(white)
        reply = Pos.from_fen(fens[target])
        if pred is MATE:
            st["exits without mate"] += 1
            examples[phase].append(("no mate", fens[parent], white, fens[target]))
            continue
        ok_reply = pred(entry, after_white, reply)
        ok_white = pred(entry, after_white, after_white)
        st["holds after White's move"] += ok_white
        st["holds after Black's reply"] += ok_reply
        if not ok_reply:
            st[f"fails after Black's reply ({rule})"] += 1
            for name, probe in PROBES.items():
                if method.startswith("kqk") or name in ("cage", "one-line cage"):
                    st[f"failing exits with {name} after Black's reply"] += probe(reply)
            if len(examples[phase]) < 3:
                examples[phase].append((rule, fens[parent], white, fens[target]))

    report = {"method": method, "nodes with rules from two phases": len(mixed),
              "mating task breaks": task_breaks, "phases": {}}
    for phase in results:
        st = stats.get(phase, collections.Counter())
        exits = st["exits after Black's reply"]
        holds = st["holds after Black's reply"]
        failing = (exits - holds if results[phase][1] is not MATE else st["exits without mate"])
        failing += st["game end without mate"] + st["mate exits where the exit state omits checkmate"]
        report["phases"][phase] = {
            "result": results[phase][0],
            "verdict": "holds" if failing == 0 and st["moves"] else
                       ("no moves" if not st["moves"] else "FAILS"),
            **dict(sorted(st.items())),
            "examples": examples[phase],
        }
    out = json.dumps(report, indent=1)
    print(out)
    if args.json:
        with open(args.json, "w") as fh:
            fh.write(out + "\n")
    bad = [p for p, r in report["phases"].items() if r["verdict"] != "holds"]
    return 1 if bad or mixed or task_breaks else 0


if __name__ == "__main__":
    sys.exit(main())
