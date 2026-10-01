#!/usr/bin/env python3
"""Replay the audit's own games in python-chess, independently of the Rust code.

    .venv/bin/python tools/krk_validate.py --quarter
    .venv/bin/python tools/krk_validate.py --daniel

Runs `krk_daniel <method> full` and then `<method> validate`, and refuses to
report success unless ALL of the following hold:

  * the exhaustive audit itself reports 100% conversion and nothing over the
    fifty-move rule — a sampled replay cannot vouch for a method the audit
    already knows to fail;
  * the game stream is complete: the promised number of games, all terminated,
    all with distinct starting positions, none empty;
  * every move is legal in the position it is played in;
  * every game ends in checkmate, with the length the audit claims;
  * the halfmove clock at mate is under 100.

Rewritten 2026-08-17 after Codex review 2 found the previous version passing a
configuration with 3,252 exhaustive failures: the Rust sampler sorts its
"longest games" half by -length, and a failure sorts behind every success, so
failures could only ever arrive through the uniform stride.  Checking the
population before trusting the sample is the fix; the sampler was corrected too.
"""
import hashlib
import os
import re
import subprocess
import sys

PYEXE = sys.executable

import chess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import krk_graph as G

BIN = "./target/release/krk_daniel"

# The rule labels the binary may print, mirroring QNAMES/HNAMES.  If the binary
# grows a rule, this list must grow with it - a validator that accepts any label
# accepts a fatal message wearing one.  (Codex review 7, P1.)
QUARTER_RULES = [
    "1  check: the rook mates on the black king's edge line", "2  setup: the protected square",
    "2f setup fallback: the file-then-rank route", "2o setup: one move, Daniel's three squares",
    "3  cage creation", "4  shrink", "5  corner finish",
    "6  rook one line from an edge, black king beyond it: come orthogonal",
    "7  close in",
    "8  opposition: which post", "8b opposition: the step toward it",
    "9  waiting move", "2s same line: rook steps off it",
]
HALFBOARD_RULES = [
    "which orientation: the cage to work in", "tighten: which smaller cage",
    "the rook's end of the fence", "the march: which king step",
    "entry: which cage-now square",
]
# Rules in the label table the SHIPPED half-board configuration never consults.
# "entry: which corner to run to" belonged to the corner-transfer rule, DELETED
# by Daniel on 2026-08-29: the choice point no longer arises, so `full` emits no
# row for it and a row appearing would mean the rule came back.
HALFBOARD_DEAD_RULES = {"entry: which corner to run to"}
# Rules that exist in the label table but which the SHIPPED configuration never
# consults, so `full` emits no row for them.
QUARTER_DEAD_RULES = {
    "2o setup: one move, Daniel's three squares", "5  corner finish",
    "8  opposition: which post", "8b opposition: the step toward it",
}
METHODS = ("--quarter", "--daniel")


# The SHIPPED census, fixed here rather than fetched from the candidate.  Asking
# the executable which labels are legitimate, and then checking its census
# against that answer, is authenticating candidate output with more candidate
# output: synchronised forgeries — every label the published sentinel, every
# label `FAKE` with `FAKE` added to the published list — passed cleanly.
# (Codex review 15, P1-1.)
EXPECTED_CENSUS = {
    "--quarter": {
        "2  setup: the protected square": 81384,
        "2f setup fallback: the file-then-rank route": 72640,
        "4  shrink": 8712,
        "3  cage creation": 5964,
        "7  close in": 3864,
        "1  check: the rook mates on the black king's edge line": 1512,
        "6  rook one line from an edge, black king beyond it: come orthogonal": 536,
        "2s same line: rook steps off it": 472,
        "9  waiting move": 84,
    },
    "--daniel": {
        # 2026-09-06: rule 44 (mate in one, ahead of everything) added by
        # Daniel's own instruction, mirroring the quarter-board method's rule 1.
        # Its count (1512) equals the quarter-board method's "1 mate in one" count
        # exactly, because it is a property of the POSITION (does some rook
        # move mate here), not of either method, so both must see the same
        # 1512 of 175,168 roots. Every count below it that could feed a mate
        # dropped by exactly the share rule 44 now intercepts first:
        # cage-now 82404->81108 (-1296), check 1008->840 (-168), knight-post
        # pass 1008->960 (-48); 1296+168+48 = 1512 exactly.
        "30 entry: CAGE-NOW - rook to a non-capturable square that cages": 81108,
        "27 composed: TIGHTEN to a strictly smaller cage": 52540,
        "10 march: the king walks to the knight square": 21548,
        "2  evade: the black king attacks the rook -> the other end of the fence": 7284,
        "32 entry: ENTRY4 - free line, edge, corner, cage": 4956,
        "4  q6: the advance square is attacked -> the other end of the fence": 4420,
        "44 mate in one, ahead of everything (Daniel, 2026-09-06)": 1512,
        "9  in post at the knight square: pass with the rook": 960,
        "5  check: the black king stepped onto our file -> the rook checks": 840,
    },
}
NO_RULE = "(no rule)"

# The SHIPPED diagnostic rows, likewise fixed here.  Bounds alone do not
# authenticate a value: a plausible 100,000 close-in total sits comfortably under
# the 175,168 population bound and was accepted.  (Codex review 15, P1-1.)
# Every LIVE rule/choice row, as an exact (consultations, ties) pair.  Fixing
# only the special rows left fifteen bounded but unbound: mate-in-one at 20,000
# and orientation at 100,000 are both plausible, in-bound, and were accepted.
# (Codex review 16, P1-1.)
# The per-root rule sequence, in root order, as a digest.  The histogram alone
# is not per-root identity: rotating genuine labels among roots changed 8,926
# assignments while preserving every action, position, allowed label and
# aggregate count, and passed.  (Codex review 16, P1-1.)
# The SHIPPED action map, by digest.  "Shipped" used to be decided by matching
# argv, so a flag that changes nothing — `--walk=post`, where post is already
# the default — made every exact binding go quiet while the policy stayed
# byte-identical.  That was an authentication bypass, not weaker evidence for a
# different experiment.  Identity is now decided from the MAP.
# (Codex review 17, P1-1.)
EXPECTED_MAP_DIGEST = {
    "--quarter": "70654a8291e5e656a98c1562bfc92e01f83b7b3f2d03867b24d58735f14218e4",
    # re-derived 2026-09-06 after rule 44 (mate in one) was added to the
    # half-board method, per Daniel's instruction — see EXPECTED_CENSUS above.
    "--daniel": "d7b94ab7480fc02013d168be4b35049289511602dafcad5525d0e5e428bca824",
}


def q(x):
    """Producer text, defused before it is quoted into a wrapper diagnostic.

    Guard codes are literal in the format strings and are wrapper-owned; text
    that came from the child is not.  Without this a child could echo a rival
    guard's `[E:xxxxxx]` into a row this wrapper then quotes, and forge that
    guard's identity to the evidence harness.  (Codex review 19, P1-2.)
    """
    return str(x).replace("[E:", "[E\u2009:")


def die(msg):
    """Exit with a wrapper-owned diagnostic."""
    sys.exit(msg)


def map_digest(amap):
    blob = "\n".join(f"{i} {amap[i][0]} {amap[i][1]}" if amap[i] else f"{i} NONE"
                     for i in sorted(amap))
    return hashlib.sha256(blob.encode()).hexdigest()


EXPECTED_CENSUS_DIGEST = {
    # re-derived 2026-10-01: rule 2f's label stopped saying "the L route" and says
    # "the file-then-rank route", because the letter L is reserved for knight
    # distance and naming a rook route after it was misleading.  Only the LABEL
    # changed, in all 72,640 of its records: EXPECTED_MAP_DIGEST is untouched at
    # 70654a8291e5e656 and the qrule moves are identical in all 175,168 positions,
    # which is exactly why only the label digest moved.  `KRKCENSUSDIGEST=1` prints
    # what a checkout computes, so this constant is read off the expression that
    # authenticates it rather than re-derived by a second implementation.
    "--quarter": "b52668217054449f3c48e10e74eb6af6ca41bad27ddda09491428270a5c8ae36",
    # re-derived 2026-09-06 alongside EXPECTED_MAP_DIGEST, same reason.
    "--daniel": "e6ed4f73db45c12ea44b4d8afaf3d4b2171c7dd280f6449931061842334a4219",
}

EXPECTED_RULE_ROWS = {
    "--quarter": {
        "1  check: the rook mates on the black king's edge line": (1512, 0),
        "2  setup: the protected square": (81384, 0),
        "2f setup fallback: the file-then-rank route": (72640, 0),
        "3  cage creation": (5964, 0),
        "4  shrink": (8712, 0),
        "6  rook one line from an edge, black king beyond it: come orthogonal": (536, 0),
        "7  close in": (3928, 0),
        "9  waiting move": (84, 0),
        "2s same line: rook steps off it": (472, 0),
    },
    "--daniel": {
        # re-derived 2026-09-06 alongside EXPECTED_CENSUS, same reason (rule
        # 44, mate in one, added).
        "which orientation: the cage to work in": (87592, 0),
        "tighten: which smaller cage": (52540, 0),
        "the rook's end of the fence": (12664, 0),
        "the march: which king step": (21548, 0),
        "entry: which cage-now square": (81108, 0),
    },
}

EXPECTED_ROWS = {
    "--quarter": [
        (r"shrink: (\d+) consultations; the size key \(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established\) narrows the candidate "
         r"set in (\d+), and separates candidates the ratified tie-break would leave "
         r"tied in (\d+)", (8712, 2512, 2512), "shrink"),
        (r"close-in: (\d+) consultations, Manhattan separates the Chebyshev-tied "
         r"candidates in (\d+), no opposition candidate at all in (\d+)",
         (3928, 2128, 3088), "close-in"),
        (r"setup: (\d+) direct-setup decisions; the nearest-the-rook key \(SETUP-NEAR-ROOK-TIEBREAK, claimed-not-established\) "
         r"separates Daniel's tied candidates in (\d+)", (81384, 1760), "setup"),
    ],
    "--daniel": [
        # re-derived 2026-09-06 alongside EXPECTED_CENSUS, same reason (rule
        # 44, mate in one, added) — some cage-now/check/knight-post-pass
        # decisions are now intercepted by rule 44 before these rows count
        # them; see the note above EXPECTED_CENSUS["--daniel"].
        (r"cage waiting move chosen (\d+) times from 2\+ candidates; UNDETERMINED in (\d+)",
         (960, 0), "cage-wait"),
        (r"entry rook choice made (\d+) times; \S+ was NOT unique in (\d+)",
         (4956, 0), "entry-rook"),
        (r"fence predicates over (\d+) consultations: Evade (\d+), q6 (\d+), "
         r"Check (\d+); overlaps Evade&Check (\d+), Evade&q6 (\d+), q6&Check (\d+)",
         (35052, 7284, 4420, 1176, 336, 0, 0), "fence"),
        (r"q6 consultations (\d+): premise MET \(advance square attacked\) (\d+), "
         r"path blocked (\d+), premise NOT met \(advance clear and safe -> q6 "
         r"declines\) (\d+)", (4420, 4420, 0, 0), "q6"),
        (r"cage-now: (\d+) decisions; destination defended by our king in (\d+), "
         r"undefended in (\d+), undefended although a defended candidate was on "
         r"offer in (\d+)", (81108, 9128, 71980, 18100), "cage-now"),
        (r"Evade and Check both apply in (\d+) consultations; a Check-first order "
         r"would propose an unplayable Check in (\d+)", (336, 336), "Evade/Check"),
    ],
}


def rule_census(method, flags, amap):
    """Which rule decides each of the 175,168 roots, from the binary's own
    `qrule` mode — authenticated, then used as the counterpart to the rows."""
    env, _ = clean_env()
    # the roots come from the shared graph, not from a sibling script: locating
    # krk_fens.py relative to __file__ breaks for any relocated copy of this
    # validator, which is exactly how the harness runs it.
    fens = "\n".join(G.fen_of(i // 4096, (i // 64) % 64, i % 64) for i in G.roots()) + "\n"
    r = subprocess.run(BIN.split() + flags + ["qrule"], input=fens,
                       capture_output=True, text=True, env=env)
    # Two conditions, two codes.  The KRKDEBUG echo that used to print child
    # stderr RAW here is gone: it put arbitrary producer text - including a
    # rival guard's tag - straight onto the wrapper's stdout, which the reason
    # oracle reads.  (Codex review 20, P1-2.)
    if r.returncode != 0:
        return None, "e67395"
    if r.stderr.strip():
        return None, "311a36"
    # The label itself contains a double space ("7  close in"), so trimming at
    # the first run of two spaces reduced every key to its id and made every
    # census lookup miss silently.  Anchor on the END of the record instead:
    # label, action field, then the six-field FEN.
    # The census is used as the independent counterpart to the binary's own
    # diagnostics, so it must be AUTHENTICATED before it is trusted: the label
    # must be one the binary publishes, the records must answer exactly the
    # roots asked about in order, and the action must agree with the
    # independently parsed action map.  Without that, relabelling every record
    # `FAKE` made the whole binding vanish silently.  (Codex review 14, P1-1.)
    # The allowed labels are OURS, fixed above, not the candidate's.
    exact = (EXPECTED_CENSUS.get(method)
             if map_digest(amap) == EXPECTED_MAP_DIGEST.get(method) else None)
    published = set(EXPECTED_CENSUS.get(method, {})) | {NO_RULE}
    action = re.compile(r"(?:NO MOVE|[KR][a-h][1-8][a-h][1-8])$")
    want = list(G.roots())
    lines = [ln for ln in r.stdout.split("\n") if ln.strip()]
    if len(lines) != len(want):
        return None, "c37781"   # record-count
    counts, order = {}, []
    for ln, root in zip(lines, want):
        parts = ln.rstrip().split()
        if len(parts) < 8:
            return None, "f97116"   # record-too-short
        fen = " ".join(parts[-6:])
        if G.idx_of_fen(fen) != root:               # exact identity and order
            return None, "6a4fa0"   # root-identity
        # the EXACT text we asked about, not a value that merely normalises to
        # the same root: idx_of_fen accepts a rewritten clock field
        if fen != G.fen_of(root // 4096, (root // 64) % 64, root % 64):
            return None, "c8b066"   # fen-text
        rest = ln.rstrip()[:len(ln.rstrip()) - len(fen)].rstrip()
        m = action.search(rest)
        if not m:
            return None, "c8fe0c"   # no-action-token
        name = rest[:m.start()].rstrip()
        if name not in published:
            return None, "62af90"   # unpublished-label
        act = m.group(0)
        entry = amap.get(root)
        # NO MOVE exactly when the independent map has no action, and the
        # sentinel label exactly with NO MOVE
        if (act == "NO MOVE") != (not entry):
            return None, "7d76c9"   # nomove-map-disagreement
        if (name == NO_RULE) and act != "NO MOVE":
            return None, "572ba1"   # sentinel-not-nomove
        if entry:
            wk, wr = root // 4096, (root // 64) % 64
            nk, nr = entry
            piece, frm, to = (("K", G.name_of(wk), G.name_of(nk)) if nk != wk
                              else ("R", G.name_of(wr), G.name_of(nr)))
            if act != piece + frm + to:
                return None, "3cb048"   # action-map-disagreement
        counts[name] = counts.get(name, 0) + 1
        order.append(name)
    # In the SHIPPED configuration the census is a known constant, so require it
    # exactly.  Under any control it is not, and then this function returns
    # counts that are bounded but NOT authenticated — the caller says so.
    if exact is not None:
        if counts != exact:
            return None, "3f2c77"   # histogram
        # and the per-root SEQUENCE, not merely its histogram
        digest = hashlib.sha256("\n".join(order).encode()).hexdigest()
        if digest != EXPECTED_CENSUS_DIGEST.get(method):
            # Report what this checkout computes, the way the source-id check does.
            # Re-deriving this constant by hand after a label rename meant
            # reimplementing the expression it is built from, which is how a
            # re-derivation drifts from the thing it authenticates.
            if os.environ.get("KRKCENSUSDIGEST") == "1":
                print(f"  census digest for {method}: {digest}")
            return None, "3a3c67"   # per-root-digest
    return counts, None


def clean_env():
    """Strip the experiment variables: a named method must mean the shipped
    configuration, not whatever Q* happens to be exported.  A documented
    variant changing 2,520 outputs used to pass as clean evidence for
    --daniel.  (Codex review 6, P2.)"""
    env = G.strip_controls(os.environ)
    dropped = G.controls_in(os.environ)
    return env, dropped


def run(flags, mode):
    env, dropped = clean_env()
    if dropped:
        print(f"krk_validate.py: ignoring experiment variables {' '.join(dropped)}")
    r = subprocess.run(BIN.split() + flags + [mode], capture_output=True, text=True,
                       env=env)
    if r.returncode != 0:
        # the child's stderr goes on its OWN line, prefixed, so a reason oracle
        # can exclude producer-controlled text.  A producer that printed the
        # phrase a test was looking for used to make that test pass while the
        # run aborted for an entirely different reason.  (Codex review 17, P1-2.)
        print(f"krk_validate.py: [E:c69f74] {q(BIN)} {q(mode)} exited {q(r.returncode)}",
              file=sys.stderr)
        # EVERY child line gets the prefix: embedding multi-line stderr behind a
        # single prefix left every line after the first looking wrapper-owned,
        # so a producer could still supply a reason oracle's expected phrase.
        # (Codex review 18, P1-2.)
        for line in r.stderr.strip()[:400].split("\n"):
            print(f"child stderr: {line}", file=sys.stderr)
        sys.exit(1)
    return r


def only(pattern, text, what):
    """Exactly one WHOLE-LINE match, or it is not evidence.  An unanchored
    substring search let a mutated line pass beside the real one, and let a
    longer token sharing a prefix count as the discriminator.  (Codex review 6,
    P1.)"""
    ms = [m for m in (re.fullmatch(pattern, ln.strip()) for ln in text.split("\n")) if m]
    if len(ms) != 1:
        die(f"krk_validate.py: [E:{q(G.rowcode('only', what))}] expected exactly one {q(what)} line, found {q(len(ms))}")
    return ms[0].groups()




def main():
    flags = [a for a in sys.argv[1:] if a.startswith("-")]
    named = [f for f in flags if f in METHODS]
    if len(named) != 1:
        die(f"krk_validate.py: [E:f73184] name exactly ONE method, one of "
                 f"{q(' '.join(METHODS))} (got {q(named or 'none')})")
    if not any(f.startswith("--depth") for f in flags):
        flags += ["--depth=7", "--cut=7"]

    # Identity: a green run says nothing about WHICH build and WHICH switch
    # settings it certified.  Print it before the work, so it appears even when
    # the run then fails.  (Codex review 9, P2-18.)
    quarter = named[0] == "--quarter"
    exe = BIN.split()[-1]
    try:
        digest = hashlib.sha256(open(exe, "rb").read()).hexdigest()[:16]
    except OSError:
        digest = "unavailable"
    overrides = sorted(f"{k}={os.environ[k]}" for k in G.controls_in(os.environ))
    print(f"artifact: {os.path.basename(exe)} sha256:{digest}")
    print(f"  method: {named[0]}   flags: {' '.join(flags)}")
    print(f"  Q-overrides in this shell (STRIPPED from the child): "
          f"{' '.join(overrides) or '(none)'}")

    problems = []

    # 1. the population, before the sample
    rf = run(flags, "full")
    if rf.stderr.strip():
        # Prefixed line by line: a successful child could otherwise put any text
        # into a wrapper diagnostic.  (Codex review 19, P1-2.)
        prefixed = "\n".join("child stderr: " + l
                             for l in rf.stderr.strip()[:200].split("\n"))
        die(f"krk_validate.py: [E:7bd9c4] {q(BIN)} full wrote to stderr\n{q(prefixed)}")
    full = rf.stdout
    m = only(r"FULL METHOD\s+positions=(\d+) mated=(\d+) \(([\d.]+)%\) failed=(\d+)",
             full, "audit summary")
    positions, mated, pct, failed = int(m[0]), int(m[1]), float(m[2]), int(m[3])
    overs = [mm.group(1) for mm in
             (re.fullmatch(r"\s*positions needing more than 50 white moves = (\d+) "
                           r"\([\d.]+%\)\s+mean = [\d.]+ moves", ln)
              for ln in full.split("\n")) if mm]
    over50 = int(overs[0]) if len(overs) == 1 else None
    if failed or mated != positions:
        problems.append(f"[E:464e28] the audit itself reports {q(failed)} failures "
                        f"({q(mated)}/{q(positions)} = {pct:.4f}%)")
    # the printed percentage must agree with the counts beside it: mutating only
    # the percentage used to pass.  (Codex review 6, P1.)
    if abs(pct - 100.0 * mated / positions) > 0.0001:
        problems.append(f"[E:6468a5] the summary's percentage {pct:.4f}% does not match "
                        f"{q(mated)}/{q(positions)}")
    # every line of the audit's stdout must be one the contract knows: an
    # unrecognised line is a place to hide a second, contradictory claim.
    # Every line of the audit's stdout must be one the contract knows AND the
    # claims inside those lines must reconcile.  Recognising a line shape is not
    # verification: nine illegal outputs, a failure breakdown that contradicts
    # the summary, an impossible histogram and a broken budget row all passed a
    # shape-only grammar.  (Codex review 7, P1.)
    fails = only(r"\s*failures: no-move=(\d+) stalemate=(\d+) rook-lost=(\d+) loop=(\d+)",
                 full, "failure breakdown")
    nm, sm, rl, lp = (int(x) for x in fails)
    if nm + sm + rl + lp != failed:
        problems.append(f"[E:4af1a7] failure breakdown {q(nm)}+{q(sm)}+{q(rl)}+{q(lp)} != failed={q(failed)}")
    illegal = only(r"\s*controller outputs checked for legality; illegal = (\d+)",
                   full, "legality row")
    if int(illegal[0]) != 0:
        problems.append(f"[E:5ef6e5] the audit reports {q(illegal[0])} illegal controller outputs")
    hist = only(r"\s*length histogram \(white moves\) (.*)", full, "length histogram")
    buckets = re.findall(r"(\d+)-(\d+|\d+\+?):(\d+)", hist[0]) or \
              re.findall(r"[\d+-]+:(\d+)", hist[0])
    total = sum(int(b[-1] if isinstance(b, tuple) else b) for b in buckets)
    if total != mated:
        problems.append(f"[E:ee5b13] histogram sums to {q(total)}, summary says {q(mated)} mated")
    worst = only(r"\s*worst case = (\d+) white moves\s+\((\S+ w - - \d+ \d+)\)\s+"
                 r"fifty-move rule: (\w+)", full, "worst-case row")
    worst_n, worst_status = int(worst[0]), worst[2]
    # The budget contract, restored: exactly one row, the count zero, the status
    # SATISFIED and the worst case under 51.  The review-7 rewrite left only the
    # relational test, so a deleted row, one over-budget root with a reconciled
    # histogram, and a worst of 59 with status BROKEN all passed.
    # (Codex review 8, P1.)
    if over50 is None:
        problems.append("[E:2f7223] no over-fifty row in the audit output (exactly one required)")
    elif over50 != 0:
        problems.append(f"[E:2676de] the audit reports {q(over50)} positions over the fifty-move rule")
    if worst_n > 50:
        problems.append(f"[E:cde8cd] worst case {q(worst_n)} exceeds the fifty-move budget")
    if worst_status != "SATISFIED":
        problems.append(f"[E:333615] budget status {q(worst_status)!r}, expected SATISFIED")
    # the histogram's SCHEMA, not just its sum: fixed buckets, and nothing above
    # the bucket the worst case falls in
    want_buckets = ["0-9", "10-19", "20-29", "30-39", "40-49", "50-59", "60-69", "70+"]
    hist_pairs = re.findall(r"(\d+-\d+|\d+\+):(\d+)", hist[0])
    if [h[0] for h in hist_pairs] != want_buckets:
        problems.append(f"[E:bf2fee] histogram buckets {q([h[0] for h in hist_pairs])}, "
                        f"expected {q(want_buckets)}")
    else:
        for label, count in hist_pairs:
            lo = int(label.rstrip("+").split("-")[0])
            if lo > worst_n and int(count):
                problems.append(f"[E:d85009] histogram bucket {q(label)} holds {q(count)} games "
                                f"above the reported worst case {q(worst_n)}")
    KNOWN = [
        r"FULL METHOD\s+positions=\d+ mated=\d+ \([\d.]+%\) failed=\d+",
        r"\s*failures: no-move=\d+ stalemate=\d+ rook-lost=\d+ loop=\d+",
        r"\s*length histogram \(white moves\)[\s\d:+-]*",
        r"\s*positions needing more than 50 white moves = \d+ \([\d.]+%\)\s+mean = [\d.]+ moves",
        r"\s*worst case = \d+ white moves\s+\(\S+ w - - \d+ \d+\)\s+fifty-move rule: \w+",
        r"\s*controller outputs checked for legality; illegal = \d+",
        # finite shapes, not a wildcard prefix: a fatal diagnostic could hide
        # behind "quarter rule ..." before this was pinned down
        # the diagnostic rows name a rule from a FIXED set: a wildcard prefix
        # let a fatal message ride behind "quarter rule ...".  (Codex review 7.)
        r"\s*quarter rule (?:" + "|".join(re.escape(n) for n in QUARTER_RULES) +
        r")\s+consulted\s+\d+ times, NOT unique in\s+\d+",
        r"\s*half-board (?:" + "|".join(re.escape(n) for n in HALFBOARD_RULES) +
        r")\s+consulted\s+\d+ times, NOT unique in\s+\d+",
        r"\s*close-in: \d+ consultations, Manhattan separates the Chebyshev-tied "
        r"candidates in \d+, no opposition candidate at all in \d+",
        r"\s*entry rook choice made \d+ times; furthest-then-nearest-the-centre was "
        r"NOT unique in \d+",
        r"\s*cage waiting move chosen \d+ times from 2\+ candidates; UNDETERMINED in \d+",
        r"\s*approach rule fired \d+ times; the lowest-Manhattan square was NOT unique in \d+",
        r"\s*Evade and Check both apply in \d+ consultations; a Check-first order "
        r"would propose an unplayable Check in \d+",
        r"\s*cage-now: \d+ decisions; destination defended by our king in \d+, "
        r"undefended in \d+, undefended although a defended candidate was on "
        r"offer in \d+",
        r"\s*setup: \d+ direct-setup decisions; the nearest-the-rook key \(SETUP-NEAR-ROOK-TIEBREAK, claimed-not-established\) "
        r"separates Daniel's tied candidates in \d+",
        r"\s*shrink: \d+ consultations; the size key \(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established\) narrows the candidate "
        r"set in \d+, and separates candidates the ratified tie-break would leave "
        r"tied in \d+",
        r"\s*q6 consultations \d+: premise MET \(advance square attacked\) \d+, "
        r"path blocked \d+, premise NOT met \(advance clear and safe -> q6 declines\) \d+",
        r"\s*fence predicates over \d+ consultations: Evade \d+, q6 \d+, Check \d+; "
        r"overlaps Evade&Check \d+, Evade&q6 \d+, q6&Check \d+",
    ]
    m = re.search(r"fence predicates over (\d+) consultations: Evade (\d+), q6 (\d+), "
                  r"Check (\d+); overlaps Evade&Check (\d+), Evade&q6 (\d+), q6&Check (\d+)",
                  full)
    if m:
        tot, ev, q6, ch, evch, evq6, q6ch = (int(g) for g in m.groups())
        for name, part in (("Evade", ev), ("q6", q6), ("Check", ch)):
            if part > tot:
                problems.append(f"[E:a8d8cd] fence census impossible: {q(name)} {q(part)} of {q(tot)}")
        for name, ov, a, b2 in (("Evade&Check", evch, ev, ch), ("Evade&q6", evq6, ev, q6),
                                ("q6&Check", q6ch, q6, ch)):
            if ov > min(a, b2):
                problems.append(f"[E:aa893d] fence census impossible: {q(name)} overlap {q(ov)} exceeds "
                                f"min({q(a)},{q(b2)})")
        # the published order Evade, q6, Check is only action-equivalent to the
        # source order while the non-adjacent pairs stay disjoint
        if evq6 or q6ch:
            problems.append(f"[E:f46df4] the published fence order assumes Evade&q6 and q6&Check are "
                            f"disjoint; measured {q(evq6)} and {q(q6ch)}")
    m = re.search(r"q6 consultations (\d+): premise MET \(advance square attacked\) (\d+), "
                  r"path blocked (\d+), premise NOT met \(advance clear and safe -> q6 "
                  r"declines\) (\d+)", full)
    if m:
        tot, met, blocked, notmet = (int(g) for g in m.groups())
        if met + blocked + notmet != tot:
            problems.append(f"[E:f7a2cd] q6 census does not add up: {q(met)}+{q(blocked)}+{q(notmet)} != {q(tot)}")
        # in the SHIPPED configuration q6 must only ever fire on its own premise
        if not any(f.startswith("--no-") or f.startswith("--tie") for f in flags) and notmet:
            problems.append(f"[E:e7b34d] shipped q6 reached {q(notmet)} roots whose advance square is "
                            f"clear and safe, which its published premise excludes")
    # The wording moved with the ledger and this pattern did not, because the
    # rename replaced only CONTIGUOUS occurrences and this one is split across
    # two source lines.  `if m:` then skipped in silence, so the relation was
    # never checked on current output at all.  (Codex review 21, P1-1.)
    m = re.search(r"shrink: (\d+) consultations; the size key "
                  r"\(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established\) narrows the "
                  r"candidate set in (\d+), and separates candidates the ratified "
                  r"tie-break would leave tied in (\d+)", full)
    if quarter and not m:
        problems.append("[E:5b1d20] the shrink census row is absent, so its "
                        "internal relation was never checked")
    if m:
        tot, narrows, seps = (int(g) for g in m.groups())
        if narrows > tot or seps > narrows:
            problems.append(f"[E:0102f5] shrink census impossible: {q(tot)} consultations, narrows "
                            f"{q(narrows)}, separates {q(seps)}")
    m = re.search(r"setup: (\d+) direct-setup decisions; the nearest-the-rook key \(SETUP-NEAR-ROOK-TIEBREAK, claimed-not-established\) "
                  r"separates Daniel's tied candidates in (\d+)", full)
    if m and int(m.group(2)) > int(m.group(1)):
        problems.append(f"[E:62ad8b] setup census impossible: separates {q(m.group(2))} of "
                        f"{q(m.group(1))} decisions")
    # the cage-now census must be internally consistent, not merely present
    m = re.search(r"cage-now: (\d+) decisions; destination defended by our king in (\d+), "
                  r"undefended in (\d+), undefended although a defended candidate was on "
                  r"offer in (\d+)", full)
    if m:
        tot, deff, undef, missed = (int(g) for g in m.groups())
        if deff + undef != tot:
            problems.append(f"[E:e25bb5] cage-now census does not add up: {q(deff)} + {q(undef)} != {q(tot)}")
        if missed > undef:
            problems.append(f"[E:1c9ef6] cage-now census impossible: {q(missed)} missed of {q(undef)} undefended")
    # Not merely allowed — checked.  The published rule list prints Evade before
    # Check on the strength of every overlapping consultation being unplayable
    # for Check; if that ever stops holding, the document is wrong and this must
    # fail rather than wave the line through.  (Codex review 9, P2-12.)
    m = re.search(r"Evade and Check both apply in (\d+) consultations; a Check-first "
                  r"order would propose an unplayable Check in (\d+)", full)
    if m and m.group(1) != m.group(2):
        problems.append(f"[E:61c94e] the Evade-before-Check order is unsupported: "
                        f"{q(m.group(1))} overlapping consultations but only "
                        f"{q(m.group(2))} unplayable for Check")
    for ln in full.split("\n"):
        if not ln.strip():
            continue
        if not any(re.fullmatch(k, ln.rstrip()) for k in KNOWN):
            problems.append(f"[E:33c2f8] unrecognised line in the audit output: {q(ln.strip()[:60])!r}")

    # An ALLOWLIST is not a requirement.  Every row below could be deleted, or
    # duplicated with contradictory counts, and the run still passed 400/400 —
    # so validator acceptance was being presented as support for censuses the
    # validator never demanded.  Each required row must appear EXACTLY ONCE.
    # (Codex review 10, P1-11.)
    # An EXACT per-method schema, not a partial one.  The previous list required
    # the summary plus a handful of censuses and left every emitted rule row,
    # choice row, entry-rook row, cage-waiting row and approach row optional —
    # so nine quarter rows or eight half-board rows could all be deleted, or
    # duplicated, or carried over from the other method, and the run still
    # reported 400/400.  Every row the method emits is now required exactly
    # once, and every row belonging to the other method is forbidden.
    # (Codex review 11, P1-4.)
    common = [
        (r"FULL METHOD\s+positions=", "the FULL METHOD summary"),
        (r"failures: no-move=", "the failure breakdown"),
        (r"length histogram \(white moves\)", "the length histogram"),
        (r"positions needing more than 50 white moves", "the fifty-move budget row"),
        (r"worst case = \d+ white moves", "the worst-case row"),
        (r"controller outputs checked for legality", "the legality row"),
    ]
    quarter_rows = [
        (r"close-in: \d+ consultations,", "the close-in census"),
        (r"setup: \d+ direct-setup decisions;", "the setup-key census"),
        (r"shrink: \d+ consultations;", "the shrink-key census"),
    ] + [(r"quarter rule " + re.escape(n) + r"\s+consulted", f"the quarter rule row {n!r}")
         for n in QUARTER_RULES if n not in QUARTER_DEAD_RULES]
    half_rows = [
        (r"Evade and Check both apply in", "the Evade/Check overlap row"),
        (r"cage-now: \d+ decisions;", "the cage-now census"),
        (r"q6 consultations \d+:", "the q6 premise census"),
        (r"fence predicates over \d+ consultations:", "the fence-predicate census"),
        (r"entry rook choice made \d+ times;", "the entry-rook row"),
        (r"cage waiting move chosen \d+ times", "the cage-waiting row"),
    ] + [(r"half-board " + re.escape(n) + r"\s+consulted", f"the half-board choice row {n!r}")
         for n in HALFBOARD_RULES]
    # Rows the SHIPPED configuration never emits must not appear at all — a
    # syntactically valid dead-rule row, or the control-only approach row, used
    # to be waved through under either method.  The approach row fires only
    # under QAPPROACH=manh, which a named-method run never sets.
    # (Codex review 12, P1-5.)
    dead = [(r"quarter rule " + re.escape(n) + r"\s+consulted", f"the dead quarter row {n!r}")
            for n in QUARTER_DEAD_RULES]
    dead += [(r"half-board " + re.escape(n) + r"\s+consulted", f"the dead half-board row {n!r}")
             for n in HALFBOARD_DEAD_RULES]
    dead += [(r"approach rule fired \d+ times;", "the control-only approach row")]
    mine, theirs = (quarter_rows, half_rows) if quarter else (half_rows, quarter_rows)
    for pat, name in common + mine:
        n = len(re.findall(pat, full))
        if n != 1:
            problems.append(f"[E:6edba1] {q(name)} must appear exactly once, found {q(n)}")
    for pat, name in theirs + dead:
        n = len(re.findall(pat, full))
        if n:
            problems.append(f"[E:c80811] {q(name)} must not appear, found {q(n)}")

    # 2. arithmetic on every live rule/choice row: ties cannot exceed
    #    consultations, and a rule the census says decides positions cannot
    #    report zero consultations.
    for m in re.finditer(r"(?:quarter rule|half-board) (.+?)\s+consulted\s+(\d+) "
                         r"times, NOT unique in\s+(\d+)", full):
        name, consulted, ties = m.group(1).strip(), int(m.group(2)), int(m.group(3))
        if ties > consulted:
            problems.append(f"[E:2f950a] row {q(name)!r}: {q(ties)} ties of {q(consulted)} consultations")
        if consulted == 0:
            problems.append(f"[E:7b87b7] row {q(name)!r} reports 0 consultations but is emitted")
    # A generic lower bound let plausible fabrications through: every live row
    # set to 20,000 consultations still cleared it.  Bind the rows to the actual
    # census instead — `qrule` decides exactly one rule per root, and a rule
    # cannot be consulted fewer times than it decides.  (Codex review 13, P1-3.)
    cenv, _ = clean_env()
    action_map, action_map_problems = G.load_action_map(BIN, flags, cenv)
    # semantic identity, not argv spelling
    shipped_config = map_digest(action_map) == EXPECTED_MAP_DIGEST.get(named[0])
    print(f"  configuration: {'SHIPPED' if shipped_config else 'A VARIANT'} "
          f"(action-map digest {map_digest(action_map)[:16]})")
    if not shipped_config:
        print("  NOTE: the exact census, per-root digest and diagnostic-row "
              "constants apply to the shipped map only; for this configuration "
              "validation is BOUNDS-ONLY and does not authenticate the reported "
              "values.")
    census, census_fail = rule_census(named[0], flags, action_map)
    if census is None:
        # The specific authentication step that refused it, each with its own
        # code, so four different census forgeries no longer report one shared
        # catch-all.  (Codex review 19, P1-2.)
        problems.append(f"[E:{q(census_fail)}] the qrule census failed authentication, "
                        f"so the diagnostic rows are unbound")
    else:
        if sum(census.values()) != 175168:
            problems.append(f"[E:d7abb6] the qrule census sums to {q(sum(census.values()))}, not 175,168")
        for m in re.finditer(r"(?:quarter rule|half-board) (.+?)\s+consulted\s+(\d+) "
                             r"times, NOT unique in\s+(\d+)", full):
            name, consulted = m.group(1).strip(), int(m.group(2))
            if consulted > 175168:
                problems.append(f"[E:2fdcb0] row {q(name)!r} reports {q(consulted)} consultations, more "
                                f"than the 175,168 positions")
            decides = census.get(name)
            if decides is None:
                continue                      # a choice-site row, not a rule row
            if consulted < decides:
                problems.append(f"[E:ce3c31] row {q(name)!r} reports {q(consulted)} consultations but "
                                f"the census says it decides {q(decides)}")
        tot = sum(int(m.group(1)) for m in
                  re.finditer(r"quarter rule .+?\s+consulted\s+(\d+) times", full))
        if quarter and tot and tot < 175168:
            problems.append(f"[E:166661] quarter rule consultations total {q(tot)}, fewer than 175,168")

    # In the SHIPPED configuration every diagnostic row is a known constant, so
    # require it exactly rather than merely bounding it.
    if shipped_config:
        prefix = "quarter rule " if quarter else "half-board "
        for name, (want_c, want_t) in EXPECTED_RULE_ROWS[named[0]].items():
            m = re.search(re.escape(prefix + name) +
                          r"\s+consulted\s+(\d+) times, NOT unique in\s+(\d+)", full)
            if not m:
                problems.append(f"[E:{q(G.rowcode('rulerow-missing', name))}] the row {q(name)!r} is missing")
            elif (int(m.group(1)), int(m.group(2))) != (want_c, want_t):
                problems.append(f"[E:{q(G.rowcode('rulerow', name))}] "
                                f"the row {q(name)!r} reports "
                                f"({q(m.group(1))}, {q(m.group(2))}), the shipped "
                                f"configuration reports ({q(want_c)}, {q(want_t)})")
        for pat, want, label in EXPECTED_ROWS.get(named[0], []):
            m = re.search(pat, full)
            if not m:
                problems.append(f"[E:{q(G.rowcode('exactrow-missing', label))}] the {q(label)} row is missing")
            else:
                got = tuple(int(g) for g in m.groups())
                if got != want:
                    problems.append(f"[E:{q(G.rowcode('exactrow', label))}] "
                                    f"the {q(label)} row reports {q(got)}, the shipped "
                                    f"configuration reports {q(want)}")

    # the three census rows carry their own totals; bind those to the census too
    for pat, label in ((r"close-in: (\d+) consultations", "close-in"),
                       (r"shrink: (\d+) consultations", "shrink"),
                       (r"entry rook choice made (\d+) times", "entry-rook"),
                       (r"cage waiting move chosen (\d+) times", "cage-wait"),
                       (r"cage-now: (\d+) decisions", "cage-now"),
                       (r"setup: (\d+) direct-setup decisions", "setup"),
                       (r"fence predicates over (\d+) consultations", "fence"),
                       (r"q6 consultations (\d+):", "q6")):
        m = re.search(pat, full)
        if m and int(m.group(1)) > 175168:
            problems.append(f"[E:{q(G.rowcode('rowtotal', label))}] the {q(label)} row reports {q(m.group(1))} of at most 175,168")

    for pat, label, key in (
        (r"close-in: (\d+) consultations, Manhattan separates the Chebyshev-tied "
         r"candidates in (\d+), no opposition candidate at all in (\d+)",
         "close-in", "7  close in"),
        (r"shrink: (\d+) consultations; the size key \(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established\) narrows the candidate "
         r"set in (\d+), and separates candidates the ratified tie-break would leave "
         r"tied in (\d+)", "shrink", "4  shrink"),
    ):
        m = re.search(pat, full)
        if m and census is not None and key in census:
            tot_c, a, b = (int(g) for g in m.groups())
            if tot_c < census[key]:
                problems.append(f"[E:20d6f3] the {q(label)} row reports {q(tot_c)} consultations but the "
                                f"census says the rule decides {q(census[key])}")
            if a > tot_c or b > tot_c:
                problems.append(f"[E:8c9611] the {q(label)} row reports a component larger than its "
                                f"own total ({q(a)}, {q(b)} of {q(tot_c)})")
    # The half-board CHOICE rows are not rules, so the census has no key for
    # them and they were unbound: setting all six to 30,000 passed.  Bind the
    # four that have an exact identity elsewhere in the same output.
    # (Codex review 13, P1-3.)
    if not quarter and census is not None:
        def choice_row(name):
            m = re.search(r"half-board " + re.escape(name) + r"\s+consulted\s+(\d+) times",
                          full)
            return int(m.group(1)) if m else None

        def census_by_id(prefix):
            for k, v in census.items():
                if k.startswith(prefix):
                    return v
            return None

        cn = re.search(r"cage-now: (\d+) decisions;", full)
        pairs = [
            ("entry: which cage-now square", int(cn.group(1)) if cn else None,
             "the cage-now census row"),
            ("tighten: which smaller cage", census_by_id("27 "),
             "the tighten rule census"),
            ("the march: which king step", census_by_id("10 "), "the march rule census"),
        ]
        for name in ("which orientation: the cage to work in",
                     "the rook's end of the fence"):
            got = choice_row(name)
            if got is not None and got > 175168:
                problems.append(f"[E:b1d312] the choice row {q(name)!r} reports {q(got)} consultations, "
                                f"more than the 175,168 positions")
        for name, expect, where in pairs:
            got = choice_row(name)
            if got is not None and expect is not None and got != expect:
                problems.append(f"[E:69e481] the choice row {q(name)!r} reports {q(got)} consultations "
                                f"but {q(where)} says {q(expect)}")

    # the entry-rook and cage-wait rows: non-unique cannot exceed the total
    for pat, label in (
        (r"entry rook choice made (\d+) times; \S+ was NOT unique in (\d+)", "entry-rook"),
        (r"cage waiting move chosen (\d+) times from 2\+ candidates; UNDETERMINED in (\d+)",
         "cage-wait"),
    ):
        m = re.search(pat, full)
        if m:
            tot_c, n = int(m.group(1)), int(m.group(2))
            if n > tot_c:
                problems.append(f"[E:4b92db] the {q(label)} row reports {q(n)} of {q(tot_c)}")

    # 2. the sample
    r = run(flags, "validate")
    header = r.stderr.strip()
    if len(header.split("\n")) != 1:
        die(f"krk_validate.py: [E:0e6525] expected exactly one line on stderr, got "
                 f"{q(len(header.split(chr(10))))}")
    promised = only(r"validate: (\d+) games, (\d+) distinct starts \((\d+) uniform over "
                    r"all (\d+) legal positions, (\d+) longest\); failures in the "
                    r"sample: (\d+)", header, "validate header")
    n_promised, n_distinct = int(promised[0]), int(promised[1])
    n_uniform, n_pop, n_longest, n_failsample = (int(promised[2]), int(promised[3]),
                                                 int(promised[4]), int(promised[5]))
    # the whole header, not its first two fields: the composition and the
    # advertised failure count are part of the contract too
    if (n_uniform, n_longest) != (200, 200):
        problems.append(f"[E:3ed0a3] sample composition {q(n_uniform)} uniform + {q(n_longest)} longest, "
                        f"expected 200 + 200")
    if n_pop != 175168:
        problems.append(f"[E:35c20c] header population {q(n_pop)}, expected 175168")
    if n_failsample != 0:
        problems.append(f"[E:317028] header advertises {q(n_failsample)} failures in the sample")

    games, cur, unterminated = [], None, 0
    for ln in r.stdout.split("\n"):
        ln = ln.strip()
        if re.fullmatch(r"GAME -?\d+ \S+ w - - \d+ \d+", ln):
            if cur is not None:
                unterminated += 1
            _, n, fen = ln.split(" ", 2)
            cur = {"n": int(n), "fen": fen, "mv": [], "note": ""}
        elif re.fullmatch(r"M [a-h][1-8][a-h][1-8]", ln) and cur is not None:
            cur["mv"].append(ln[2:])
        elif ln in ("NOMOVE", "BADFEN") and cur is not None:
            cur["note"] = ln
        elif ln == "END" and cur is not None:
            games.append(cur)
            cur = None
        elif ln:
            problems.append(f"[E:4cc025] unknown line in the child stream: {q(ln[:60])!r}")
    if cur is not None:
        unterminated += 1

    # The CONTRACT, not just self-consistency with whatever the child advertised:
    # 175,168 positions, 400 complete games, 400 distinct starts.  Checking the
    # stream only against the child's own header let a 399-distinct sample and a
    # one-position population pass.  (Codex review 3, P1.)
    EXPECT_POSITIONS, EXPECT_GAMES = 175168, 400
    if positions != EXPECT_POSITIONS:
        problems.append(f"[E:114882] population {q(positions)}, expected {q(EXPECT_POSITIONS)}")
    if n_promised != EXPECT_GAMES:
        problems.append(f"[E:e9c121] {q(n_promised)} games promised, expected {q(EXPECT_GAMES)}")
    if n_distinct != EXPECT_GAMES:
        problems.append(f"[E:20ce9b] {q(n_distinct)} distinct starts promised, expected {q(EXPECT_GAMES)}")
    if not games:
        problems.append("[E:e4a9d7] the game stream is empty")
    if len(games) != EXPECT_GAMES:
        problems.append(f"[E:6e2889] {q(len(games))} complete games, {q(EXPECT_GAMES)} expected")
    # Distinctness by BOARD POSITION, not by the FEN string: 400 copies of one
    # position differing only in the fullmove field passed as "400 distinct".
    # Every start must also be an in-scope canonical root - White to move, clock
    # 0, fullmove 1, exactly K+R vs k.  (Codex review 4, P1.)
    boards = []
    for g in games:
        try:
            b = chess.Board(g["fen"])
        except ValueError:
            problems.append(f"[E:12ec67] {q(g['fen'])}: not a FEN")
            continue
        pieces = b.piece_map().values()
        kinds = sorted((p.piece_type, p.color) for p in pieces)
        if (not b.is_valid() or not b.turn or b.halfmove_clock or b.fullmove_number != 1
                or b.castling_rights or b.ep_square or kinds != sorted([
                    (chess.KING, chess.WHITE), (chess.ROOK, chess.WHITE),
                    (chess.KING, chess.BLACK)])):
            problems.append(f"[E:c99d2e] {q(g['fen'])}: not an in-scope canonical KRK start")
            continue
        boards.append(b.board_fen())
    if len(set(boards)) != EXPECT_GAMES:
        problems.append(f"[E:1ab37f] {q(len(set(boards)))} distinct board positions in the "
                        f"stream, {q(EXPECT_GAMES)} expected")
    if unterminated:
        problems.append(f"[E:07e917] {q(unterminated)} game record(s) without an END")

    # The advertised composition, PROVED rather than trusted: a stream of the
    # first 400 legal roots passed under an unchanged "200 uniform + 200
    # longest" header, overlapping the real sample in 1 of 400.
    # (Codex review 7, P1.)
    def legal_roots():
        # mirrors legal_wtm(): distinct squares, kings not adjacent, and the
        # black king NOT already in check from the rook (it is White to act)
        def fxy(sq):
            return sq % 8, sq // 8
        def adjacent(a, b):
            ax, ay = fxy(a)
            bx, by = fxy(b)
            return max(abs(ax - bx), abs(ay - by)) == 1
        def rook_hits(r, t, blocker):
            rx, ry = fxy(r)
            tx, ty = fxy(t)
            bx, by = fxy(blocker)
            if r == t:
                return False
            if rx == tx:
                lo, hi = min(ry, ty), max(ry, ty)
                return not (bx == rx and lo < by < hi)
            if ry == ty:
                lo, hi = min(rx, tx), max(rx, tx)
                return not (by == ry and lo < bx < hi)
            return False
        for i in range(64 * 64 * 64):
            wk, wr, bk = i // 4096, (i // 64) % 64, i % 64
            if len({wk, wr, bk}) < 3 or adjacent(wk, bk):
                continue
            if rook_hits(wr, bk, wk):
                continue
            yield i
    def idx_of(fen):
        board = fen.split()[0]
        wk = wr = bk = None
        r = 7
        for row in board.split("/"):
            f = 0
            for ch in row:
                if ch.isdigit():
                    f += int(ch)
                else:
                    sq = r * 8 + f
                    if ch == "K":
                        wk = sq
                    elif ch == "R":
                        wr = sq
                    elif ch == "k":
                        bk = sq
                    f += 1
            r -= 1
        return wk * 4096 + wr * 64 + bk
    all_roots = list(legal_roots())
    if len(all_roots) != EXPECT_POSITIONS:
        problems.append(f"[E:9d05db] reconstructed {q(len(all_roots))} legal roots, "
                        f"expected {q(EXPECT_POSITIONS)}")
    # the sampler's own rule: stride = len/uniform, take the first `uniform`
    stride = max(len(all_roots) // max(n_uniform, 1), 1)
    want_uniform = {all_roots[k] for k in list(range(0, len(all_roots), stride))[:n_uniform]}
    got = {idx_of(g["fen"]) for g in games}
    missing_uniform = len(want_uniform - got)
    if missing_uniform:
        problems.append(f"[E:e3abf1] {q(missing_uniform)} of the {q(n_uniform)} advertised uniform-stride "
                        f"roots are absent from the stream")

    # Everything the report claims is reconstructed from the action map itself
    # and compared field by field.  Checking shapes, or only some fields, let a
    # histogram with all 175,168 games in one bucket pass beside a worst of 32.
    # (Codex review 9, P1-1, P1-2, P1-3, P1-6.)
    env, _ = clean_env()
    amap, map_problems = action_map, action_map_problems
    problems.extend(map_problems)
    values, bad = G.values(amap)
    for i, why in list(bad.items())[:5]:
        problems.append(f"[E:056d08] {q(G.fen_of(i // 4096, (i // 64) % 64, i % 64))}: {q(why)} "
                        f"under the named controller's own action")
    if bad:
        problems.append(f"[E:97f9df] {q(len(bad))} roots are not wins under the action map")
    if len(values) + len(bad) != len(amap):
        problems.append(f"[E:9fc66a] {q(len(amap) - len(values) - len(bad))} roots unresolved")
    if values and not bad:
        rec_mean = sum(values.values()) / len(values)
        rec_worst = max(values.values())
        rep_mean = float(only(r"\s*positions needing more than 50 white moves = \d+ "
                              r"\([\d.]+%\)\s+mean = ([\d.]+) moves", full,
                              "mean field")[0])
        if abs(rec_mean - rep_mean) > 0.0005:
            problems.append(f"[E:335d22] reconstructed mean {rec_mean:.4f} != reported {q(rep_mean)}")
        if rec_worst != worst_n:
            problems.append(f"[E:3a9b7c] reconstructed worst {q(rec_worst)} != reported {q(worst_n)}")
        # the histogram, rebuilt bucket by bucket
        rec_hist = [0] * 8
        for v in values.values():
            rec_hist[min(v // 10, 7)] += 1
        for (label, count), want_n in zip(hist_pairs, rec_hist):
            if int(count) != want_n:
                problems.append(f"[E:aed25d] histogram bucket {q(label)} says {q(count)}, "
                                f"reconstruction says {q(want_n)}")
        # the over-fifty count and ITS percentage
        rec_over = sum(1 for v in values.values() if v > 50)
        if rec_over != (over50 or 0):
            problems.append(f"[E:af5c44] reconstructed over-fifty {q(rec_over)} != reported {q(over50)}")
        pct_over = float(only(r"\s*positions needing more than 50 white moves = \d+ "
                              r"\(([\d.]+)%\).*", full, "over-fifty percentage")[0])
        if abs(pct_over - 100.0 * rec_over / len(values)) > 0.0001:
            problems.append(f"[E:0b5394] over-fifty percentage {q(pct_over)} does not match "
                            f"{q(rec_over)}/{q(len(values))}")
        # The reported worst root goes through the SAME strict contract as the
        # game starts: krk_graph.idx_of_fen accepts a noncanonical spelling that
        # maps to the same three squares, so a malformed board could satisfy the
        # value check.  (Codex review 10, P2-17.)
        try:
            wb = chess.Board(worst[1])
            ok_fen = (wb.is_valid() and wb.turn and not wb.halfmove_clock
                      and not wb.castling_rights and not wb.ep_square
                      and wb.fullmove_number == 1
                      and sorted((p.color, p.piece_type) for p in wb.piece_map().values())
                      == sorted([(chess.WHITE, chess.KING), (chess.WHITE, chess.ROOK),
                                 (chess.BLACK, chess.KING)])
                      and wb.fen() == worst[1])
        except ValueError:
            ok_fen = False
        if not ok_fen:
            problems.append(f"[E:583650] the reported worst root is not a canonical in-domain "
                            f"FEN: {q(worst[1])!r}")
        worst_idx = G.idx_of_fen(worst[1])
        if worst_idx is None or values.get(worst_idx) != worst_n:
            problems.append(f"[E:6a4ca3] the reported worst root {q(worst[1])} has value "
                            f"{q(values.get(worst_idx))}, not {q(worst_n)}")
        # The ranked half is DETERMINISTIC in the binary, so reproduce it exactly
        # rather than only requiring "every root above the cut".  The Rust order
        # is (failures first, then descending value, then ascending index), with
        # roots the uniform half already took skipped.  Requiring only the
        # strictly-higher roots let an arbitrary substitution among cut-tied
        # roots pass as the advertised sample.  (Codex review 10, P2-16.)
        order = sorted(((0 if k in bad else 1, -v, k)
                        for k, v in list(values.items()) + [(k, 0) for k in bad]),
                       key=lambda t: (t[0], t[1], t[2]))
        expect_ranked, seen = [], set(want_uniform)
        for _, _, k in order:
            if len(expect_ranked) >= n_longest:
                break
            if k in seen:
                continue
            seen.add(k)
            expect_ranked.append(k)
        expect_ranked = set(expect_ranked)
        got_idx = {idx_of(g["fen"]) for g in games}
        got_ranked = got_idx - set(want_uniform)
        if got_ranked != expect_ranked:
            miss = expect_ranked - got_ranked
            extra = got_ranked - expect_ranked
            problems.append(f"[E:d9e3c8] the ranked half is not the sampler's deterministic set: "
                            f"{q(len(miss))} expected root(s) absent, {q(len(extra))} "
                            f"unexpected root(s) present")

    lengths, clocks, verified = [], [], 0
    for g in games:
        if g["note"]:
            problems.append(f"[E:ceca32] {q(g['fen'])}: {q(g['note'])}")
            continue
        if not g["mv"]:
            problems.append(f"[E:55fb2d] {q(g['fen'])}: no moves")
            continue
        b = chess.Board(g["fen"])
        wrong_action = False
        for ply, u in enumerate(g["mv"]):
            mv = chess.Move.from_uci(u)
            if mv not in b.legal_moves:
                problems.append(f"[E:dc8106] {q(g['fen'])}: ILLEGAL MOVE {q(u)}")
                break
            here = idx_of(b.fen())
            if ply % 2 == 0:
                # White's action must be the one the NAMED controller selects
                want = amap.get(here)
                want_uci = (G.name_of(want[0] if want[0] != here // 4096 else want[1]))
                frm = G.name_of(here // 4096 if want and want[0] != here // 4096
                                else (here // 64) % 64)
                if want is None or frm + want_uci != u:
                    problems.append(f"[E:07309c] {q(g['fen'])}: at ply {q(ply)} the stream plays {q(u)}, "
                                    f"the named method plays {q(frm + want_uci)}")
                    wrong_action = True
                    break
            else:
                # Black must hold out longest: the reply must attain the maximum
                # successor value.  Without this a stream could resign early and
                # still be captioned "the defence that holds out longest".
                # (Codex review 9, P1-2.)
                wk, wr, bk = here // 4096, (here // 64) % 64, here % 64
                opts = G.best_reply_values(amap, values, wk, wr, bk)
                played = (wk, wr, G.sq_of(u[2:4]))
                best = (max(opts.values())
                        if opts and all(v is not None for v in opts.values())
                        else None)
                if best is not None and opts.get(played) != best:
                    problems.append(f"[E:1c5708] {q(g['fen'])}: at ply {q(ply)} Black plays {q(u)} "
                                    f"(value {q(opts.get(played))}), a longest defence "
                                    f"is value {q(best)}")
                    wrong_action = True
                    break
            b.push(mv)
        if wrong_action:
            continue
        else:
            if not b.is_checkmate():
                problems.append(f"[E:780f9e] {q(g['fen'])}: line ends without mate")
                continue
            white_moves = (len(g["mv"]) + 1) // 2
            if white_moves != g["n"]:
                problems.append(f"[E:eb17d7] {q(g['fen'])}: length {q(white_moves)} != audited {q(g['n'])}")
                continue
            # and the label must equal the INDEPENDENTLY reconstructed value
            rec = values.get(idx_of(g["fen"]))
            if rec is not None and rec != white_moves:
                problems.append(f"[E:f6fc23] {q(g['fen'])}: length {q(white_moves)} != reconstructed "
                                f"value {q(rec)}")
                continue
            if b.halfmove_clock >= 100:
                problems.append(f"[E:351c62] {q(g['fen'])}: halfmove clock {q(b.halfmove_clock)} at mate")
                continue
            verified += 1
            lengths.append(white_moves)
            clocks.append(b.halfmove_clock)

    print(header)
    print(f"audit population: {mated}/{positions} = {pct:.4f}%, "
          f"{'?' if over50 is None else over50} over fifty")
    print(f"replayed {len(games)} games, {verified} verified: every move legal, "
          f"every game checkmate, every length as audited, clock under 100")
    if lengths:
        print(f"longest {max(lengths)} white moves; worst halfmove clock at mate "
              f"{max(clocks)} of 100")
    if verified != EXPECT_GAMES:
        problems.append(f"[E:324cc3] {q(verified)} verified of {q(EXPECT_GAMES)} expected")
    if problems:
        print(f"PROBLEMS: {len(problems)}")
        for p in problems[:40]:
            print("  " + p)
        if len(problems) > 40:
            print(f"  ... and {len(problems) - 40} more")
        sys.exit(1)


main()
