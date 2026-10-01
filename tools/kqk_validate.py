#!/usr/bin/env python3
"""Independent validation of the KQK method's published figures.

    .venv/bin/python tools/kqk_validate.py [--n 400]

The queen method's headline — 100.0000% of 144,508, mean 11.810 White moves,
worst 30 — rested entirely on `kqk_daniel`'s own report.  `tools/krk_validate.py`
has done the equivalent job for the rook methods since review 15, and the reason
it exists is worth repeating here: it once reported "400/400 verified" for a
configuration with 3,252 known failures, because what it checked was the
producer's summary rather than the producer's moves.

So nothing below trusts a summary.  Four independent bindings:

1. **Population.**  The allowed-set map must contain exactly 144,508 legal
   White-to-move positions.  With a queen the black king may not already be in
   check and the queen also attacks the diagonals, so 30,660 placements that are
   legal with a rook are illegal here; a validator that accepted 175,168 would be
   validating the wrong board.
2. **Configuration identity.**  A digest over the whole allowed-set map, compared
   against a pinned constant.  This is what binds every figure below to ONE
   configuration: asking the binary which configuration it is and then checking
   its report against that answer is authenticating candidate output with more
   candidate output.
3. **Replay.**  A sample of games is regenerated and replayed move by move in
   python-chess: every move legal, the final position checkmate, and the number of
   White moves EQUAL to the value the audit publishes for that position.  A line
   that mates in twelve where the audit says eleven must fail.
4. **Aggregates recomputed here.**  Conversion, mean and worst case are computed
   from the per-position values and compared against the pinned constants AND
   against what `audit_l_establish` prints, so a disagreement between the two
   surfaces is itself a failure.

The method is multi-valued, so the map is a SET per position and the value is the
worst over every allowed choice against the toughest defence.  Sampled lines come
from `worst_l_establish`, which plays that worst choice — the line the number is
about.

NOT from `game_worst`: that mode traces `full_solve_q(daniel_kqk)`, the
SINGLE-VALUED policy, while the audit and the value dump are
`full_solve_multi(daniel_kqk_allowed_l_establish)`.  The first version of this
validator compared one against the other and reported 28 length mismatches —
lines of 11 to 25 White moves against values of 30 — which looked like a method
failure and was a mismatched-surface bug in the validator.  The lesson is the
project's own: check that the tool matches the policy before believing a number.
"""
import hashlib
import os
import random
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# `--bin PATH` substitutes the producer, which is how tests/test_kqk_validate.py
# feeds this validator stubs that lie.  A validator that has never rejected
# anything is not evidence, and none of the four KQK control variables changes the
# ruled method's allowed-set map, so a stub is the only way to exercise the
# rejection paths.
BIN = os.path.join(ROOT, "target", "release", "kqk_daniel")
if "--bin" in sys.argv:
    BIN = sys.argv[sys.argv.index("--bin") + 1]
PY = sys.executable

# THE SHIPPED CONFIGURATION, pinned here and not fetched from the candidate.
POPULATION = 144508
EXPECTED_MAP_DIGEST = "3cab1c4587ce605a12d30a7deb0404c067e0e1f232490f450fbc5a1e2f32e216"
EXPECTED_CONVERSION = 144508
EXPECTED_MEAN_WHITE = 11.810
EXPECTED_WORST_WHITE = 30
# Daniel, 2026-08-29, via docs/krk-methods-written-out.md.
POPULATION_SOURCE = "docs/krk-methods-written-out.md via Daniel, 2026-08-29"

# THE SHIPPED RULE CENSUS, pinned here.  The rules are named to Daniel's
# convention (groups counting from one, named never numbered) over the four rules
# docs/kqk-cage-knight-method.md states; rule 3, Cage, has four branches and gets
# four names, because a census that lumped them could not show which decides.
#
# The labels come from a sink set at the branch actually taken, not from a second
# implementation that re-derives it — a re-derivation drifts from the function it
# describes and then the census authenticates the wrong thing.
#
# Every label was checked against the document's OWN worked examples before these
# counts were pinned:
#   8/8/8/8/5k2/8/8/K5Q1  -> C1, Qg2 only        ("the queen to g2 builds an L cage")
#   8/8/8/8/8/k7/2Q5/1K6  -> K1, Ka1             ("the method plays our king to a1")
#   8/8/8/8/3k4/8/8/KQ6   -> C3, Qb3 AND Qc2     ("both ... are correct")
#   k7/3Q4/8/5K2/8/8/8/8  -> F1                  (the document's band example)
EXPECTED_CENSUS = {
    "C1 build a cage": 72020,
    "C3 leave a non-L cage": 49272,
    "C2 hold an L cage": 9984,
    "C4 final cage": 8552,
    "M1 mate in one": 2448,
    "K1 king march": 1072,
    "F1 corner finish": 920,
    "K2 knight-post step": 240,
}

problems = []


def fault(code, msg):
    problems.append(f"[E:{code}] {msg}")


def run(args, stdin=None):
    cmd = ([PY, BIN] if BIN.endswith(".py") else [BIN]) + list(args)
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True,
                       cwd=ROOT)
    if r.returncode != 0:
        fault("4a1c90", f"kqk_daniel {' '.join(args)} exited {r.returncode}: "
                        f"{r.stderr.strip()[:200]}")
    return r.stdout


def fen_of(i):
    wk, wq, bk = i // 4096, (i // 64) % 64, i % 64
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE
    return b.fen()


def main():
    n = 400
    if "--n" in sys.argv:
        n = int(sys.argv[sys.argv.index("--n") + 1])
    promote = "--promote" in sys.argv

    if not os.path.exists(BIN):
        sys.exit("build first: cargo build --release --bin kqk_daniel")
    sha = hashlib.sha256(open(BIN, "rb").read()).hexdigest()[:16]
    src = run(["build"]).strip()
    print(f"artifact: kqk_daniel sha256:{sha}")
    print(f"  source id: {src}")

    # 1 + 2.  the allowed-set map
    amap_text = run(["allmoves"])
    rows = [l for l in amap_text.strip().split("\n") if l.strip()]
    if len(rows) != POPULATION:
        fault("b7e221", f"the allowed-set map has {len(rows)} positions, expected "
                        f"{POPULATION} ({POPULATION_SOURCE})")
    digest = hashlib.sha256(amap_text.encode()).hexdigest()
    none_rows = [l for l in rows if l.endswith(" NONE")]
    if none_rows:
        fault("c0a5d8", f"{len(none_rows)} positions where the method allows no "
                        f"move at all, e.g. index {none_rows[0].split()[0]}")
    if EXPECTED_MAP_DIGEST is None:
        print(f"  allowed-set map digest: {digest}  (NOT PINNED — rerun with "
              f"--promote to pin it)")
        if promote:
            s = open(__file__).read().replace(
                "EXPECTED_MAP_DIGEST = None          # filled on first run; see --promote",
                f'EXPECTED_MAP_DIGEST = "{digest}"', 1)
            open(__file__, "w").write(s)
            print("  pinned.")
    elif digest != EXPECTED_MAP_DIGEST:
        fault("f31e07", f"allowed-set map digest {digest[:16]} is not the shipped "
                        f"{EXPECTED_MAP_DIGEST[:16]} — this is a DIFFERENT "
                        f"configuration, so no figure below describes the shipped one")
    else:
        print(f"  configuration: SHIPPED (allowed-set digest {digest[:16]})")

    # 4.  the per-position values, and the aggregates recomputed from them
    val = {}
    for line in run(["values"]).strip().split("\n"):
        if not line.strip():
            continue
        i, v = line.split()
        val[int(i)] = int(v)
    if len(val) != POPULATION:
        fault("9d2b4e", f"the value dump has {len(val)} positions, expected {POPULATION}")
    bad = {i: v for i, v in val.items() if v <= 0}
    mated = len(val) - len(bad)
    plies = [v for v in val.values() if v > 0]
    mean_white = (sum(plies) / len(plies) / 2) if plies else 0.0
    worst_white = (max(plies) + 1) // 2 if plies else 0
    conversion_pct = (100.0 * mated / len(val)) if val else 0.0
    print(f"audit population: {mated}/{len(val)} = "
          f"{conversion_pct:.4f}%")
    print(f"  mean {mean_white:.3f} white moves, worst {worst_white}")
    if mated != EXPECTED_CONVERSION:
        fault("1f8a62", f"{mated} positions mate, expected {EXPECTED_CONVERSION}"
                        + (f"; e.g. {fen_of(next(iter(bad)))}" if bad else ""))
    if abs(mean_white - EXPECTED_MEAN_WHITE) > 0.0005:
        fault("5c71aa", f"mean {mean_white:.3f} is not the published "
                        f"{EXPECTED_MEAN_WHITE}")
    if worst_white != EXPECTED_WORST_WHITE:
        fault("a903d1", f"worst case {worst_white} is not the published "
                        f"{EXPECTED_WORST_WHITE}")

    # ...and the binary's own summary must AGREE with the recomputation
    summary = run(["audit_l_establish"])
    m = re.search(r"(\d+)/(\d+) mated \(([\d.]+)%\).*?mean [\d.]+ plies = "
                  r"([\d.]+) white moves.*?(\d+) plies = (\d+) white moves",
                  summary, re.S)
    if not m:
        fault("76b0e4", "audit_l_establish printed no parseable summary")
    else:
        if int(m.group(1)) != mated or int(m.group(2)) != len(val):
            fault("2e55fc", f"the binary reports {m.group(1)}/{m.group(2)} but the "
                            f"values give {mated}/{len(val)}")
        if abs(float(m.group(4)) - mean_white) > 0.0005:
            fault("8ab14d", f"the binary reports mean {m.group(4)} but the values "
                            f"give {mean_white:.3f}")
        if int(m.group(6)) != worst_white:
            fault("3d0c97", f"the binary reports worst {m.group(6)} but the values "
                            f"give {worst_white}")

    # 5.  the rule census: every position attributed to a NAMED rule, and the
    #     counts pinned.  A method whose rules are named but whose census is not
    #     fixed can have a rule quietly stop firing.
    census = {}
    for line in run(["rules"]).strip().split("\n"):
        m = re.match(r"\s{2}(\S.*?)\s{2,}(\d+)\s", line + " ")
        if m and not m.group(1).startswith("TOTAL"):
            census[m.group(1).strip()] = int(m.group(2))
    if not census:
        fault("db4c19", "the rules census printed nothing parseable")
    total = sum(census.values())
    if total != POPULATION:
        fault("7e9a03", f"the census sums to {total}, not {POPULATION} — some "
                        f"position is attributed to no rule or to two")
    if "(no rule)" in census:
        fault("18cc7f", f"{census['(no rule)']} positions are attributed to no "
                        f"named rule at all")
    for label, want in sorted(EXPECTED_CENSUS.items()):
        got = census.get(label)
        if got is None:
            fault("c6e240", f"the rule {label!r} did not fire at all, expected "
                            f"{want} — a named rule that decides nothing is either "
                            f"dead or renamed")
        elif got != want:
            fault("9b07e1", f"{label}: {got} positions, expected {want}")
    for label in census:
        if label not in EXPECTED_CENSUS:
            fault("a51f3b", f"the census carries an unpublished label {label!r} "
                            f"({census[label]} positions)")
    print(f"rule census: {len(census)} named rules, {total} positions, sums to "
          f"the population")

    # 3.  replay a sample, uniform plus the longest
    random.seed(20261001)
    live = sorted(val)
    uniform = random.sample(live, min(n // 2, len(live)))
    longest = sorted(live, key=lambda i: -val[i])[:n - len(uniform)]
    sample = sorted(set(uniform) | set(longest))
    fens = [fen_of(i) for i in sample]
    lines = run(["worst_l_establish"], stdin="\n".join(fens) + "\n").strip().split("\n")
    by_fen = {}
    for l in lines:
        if " | " in l:
            f, mv = l.split(" | ", 1)
            by_fen[f.strip()] = mv.split()
    replayed = verified = 0
    for i, f in zip(sample, fens):
        uci = by_fen.get(f)
        if uci is None:
            fault("e4d110", f"no line generated for {f}")
            continue
        board = chess.Board(f)
        white = 0
        for u in uci:
            mv = chess.Move.from_uci(u)
            if mv not in board.legal_moves:
                fault("0b9f3a", f"ILLEGAL move {u} at {board.fen()} (from {f})")
                break
            if board.turn == chess.WHITE:
                white += 1
            board.push(mv)
        else:
            replayed += 1
            if not board.is_checkmate():
                fault("aa7721", f"the line from {f} does not end in checkmate: "
                                f"{board.fen()}")
            elif white * 2 - 1 != val[i]:
                fault("6f2d08", f"the line from {f} takes {white} white moves but "
                                f"the audit values it at {(val[i] + 1) // 2}")
            else:
                verified += 1
    print(f"validate: {len(sample)} sampled games ({len(uniform)} uniform over all "
          f"{POPULATION}, {len(longest)} longest)")
    print(f"replayed {replayed}, {verified} verified: every move legal, every game "
          f"checkmate, every length as audited")

    if problems:
        print(f"\nFAILED with {len(problems)} problem(s):")
        for p in problems[:12]:
            print(" ", p)
        return 1
    print("\nKQK VALIDATED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
