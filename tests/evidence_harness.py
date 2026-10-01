#!/usr/bin/env python3
"""The adversarial suite for the KRK evidence wrappers, committed rather than
kept in a scratch directory.

    .venv/bin/python tests/evidence_harness.py

Every case below reproduces a defect a review found in `tools/krk_validate.py`
or `tools/krk_pgn.py`.  Each builds a controlled child stream from the REAL
current output, mutates exactly one thing, and asserts that the wrapper rejects
it — plus a positive control asserting the genuine streams still pass.

Committed 2026-08-24 after Codex review 9 observed that the same classes of
acceptance defect kept reappearing through checker rewrites while the harnesses
that caught them lived only as long as a session.
"""
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)
from atomic_publish import publish as _publish   # noqa: E402
BIN = os.path.join(ROOT, "target/release/krk_daniel")
PY = os.path.join(ROOT, ".venv/bin/python")
sys.path.insert(0, TOOLS)
import krk_graph as G  # noqa: E402

# The harness must not be at the mercy of the shell that starts it: with a Q*
# switch set in the environment, `capture()` would record a MODIFIED stream and
# then assert it is the genuine baseline.  Strip them here, once, and let the
# individual fixtures set what they need explicitly.
for _k in G.controls_in(os.environ):
    del os.environ[_k]

WORK = tempfile.mkdtemp(prefix="krk-harness-")
RESULTS = []


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, **kw)


def must(r, what):
    """A fixture built from a FAILED producer is not a fixture.

    `capture()` kept only the text, so a producer that emitted the genuine
    stream and then exited 7 became a stub that exits 0 — turning a rejection
    into an acceptance and making the whole suite green for the wrong reason.
    (Codex review 13, P1-2.)
    """
    if r.returncode != 0:
        sys.exit(f"harness: {what} exited {r.returncode}: {r.stderr.strip()[:200]}")
    return r


def capture(method):
    """The genuine streams for one method, each from a producer that succeeded."""
    full = must(sh([BIN, method, "--depth=7", "--cut=7", "full"]), f"{method} full")
    val = must(sh([BIN, method, "--depth=7", "--cut=7", "validate"]), f"{method} validate")
    amap = must(sh([BIN, method, "--depth=7", "--cut=7", "allmoves"]), f"{method} allmoves")
    return full.stdout, val.stdout, val.stderr, amap.stdout


def proxy_body(method, modes=("allmoves", "qrulelabels", "qrule", "buildid")):
    """The ONE proxy every fixture uses: stdout, stderr and status all forwarded.

    Three later fixtures each reimplemented this and forwarded stdout alone, so
    a dependency that emitted genuine bytes and exited 7 was laundered into a
    success and the case then passed for the wrong reason.
    (Codex review 14, P1-2.)
    """
    return ("if m in %r:\n"
            "    r=subprocess.run([BIN,%r,m],"
            "input=(sys.stdin.read() if m=='qrule' else None),"
            "capture_output=True,text=True)\n"
            "    sys.stdout.write(r.stdout)\n"
            "    sys.stderr.write(r.stderr)\n"
            "    sys.exit(r.returncode)\n" % (tuple(modes), method))


def stub(name, full, out, err, amap, method="--quarter"):
    """A fake binary replaying the given streams.

    Modes the fixture does not mutate are PROXIED to the real binary, status and
    stderr preserved — the validator now binds its diagnostic rows to the qrule
    census, so a stub that cannot answer `qrule` fails for the wrong reason.
    """
    path = os.path.join(WORK, name)
    with open(path, "w") as f:
        f.write("#!/usr/bin/env python3\nimport sys,subprocess\nm=sys.argv[-1]\n")
        for mode, text in (("full", full), ("allmoves", amap), ("validate", out)):
            f.write(f"if m=={mode!r}:\n    sys.stdout.write({text!r})\n")
        f.write(f"if m=='validate':\n    sys.stderr.write({err!r})\n")
        f.write(f"BIN={BIN!r}\n")
        f.write(proxy_body(method, ("qrule", "qrulelabels", "buildid")))
    return path


ABORT_WRAPPER = None      # set by the abort probe; the wrapper body to run instead


def run_wrapper(tool, stub_path, method, extra=()):
    if ABORT_WRAPPER is not None:
        # A real aborting WRAPPER, driven through whichever consumer called us.
        # Aborting the child does not exercise the crash branch: the wrapper
        # prefixes a child's stderr, so its code never reaches the oracle.
        # (Codex review 25, P2-3.)
        p = os.path.join(WORK, "w_abort_" + tool)
        open(p, "w").write(ABORT_WRAPPER)
        return sh([PY, p, method, *extra], env=dict(os.environ, PYTHONPATH=TOOLS))
    src = open(os.path.join(TOOLS, tool)).read()
    src = re.sub(r'^BIN = .*$', f'BIN = {PY + " " + stub_path!r}', src, count=1, flags=re.M)
    p = os.path.join(WORK, "w_" + tool)
    open(p, "w").write(src)
    env = dict(os.environ, PYTHONPATH=TOOLS)
    return sh([PY, p, method, *extra], env=env)


# The controller stopped being one file on 2026-09-29, when the two methods
# were split into src/board.rs, src/core.rs, src/half.rs and src/quarter.rs.  The digest
# covers the same FIXED ORDER as krk_and_kqk::SOURCE_FILES and hashes their
# concatenation as one byte stream.  src/bin/krk_multi.rs is deliberately not
# covered: every published game is produced through krk_daniel.
SOURCE_FILES = ("src/lib.rs", "src/board.rs", "src/core.rs", "src/half.rs", "src/quarter.rs",
                "src/bin/krk_daniel.rs")


# One source list PER MATERIAL.  CLAUDE.md's standing note — "these constants are
# keyed by METHOD only; adding king-and-queen methods will need them keyed by
# MATERIAL too, or the two will collide" — became real on 2026-09-30, when the
# queen method's example game entered the published corpus.  It carries a digest
# over the shared neutral board plus src/bin/kqk_daniel.rs, and checking it
# against the rook method's source set would
# have rejected a perfectly good artifact.
MATERIAL_SOURCES = {
    "krk": SOURCE_FILES,
    "kqk": ["src/board.rs", "src/bin/kqk_daniel.rs"],
}


def _source_digest(material="krk"):
    """This checkout's source digest FOR ONE MATERIAL, computed here."""
    data = b""
    for rel in MATERIAL_SOURCES[material]:
        try:
            data += open(os.path.join(ROOT, *rel.split("/")), "rb").read()
        except OSError:
            return None
    h = 0xCBF29CE484222325
    for b in data.replace(b"\r\n", b"\n"):
        h ^= b
        h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return f"{h:016x}"


def _material_of(rec):
    """Which material published this record, from its own Site header.

    Read from the RECORD, not from the document it sits in, so a queen game is
    authenticated as a queen game wherever it is published.
    """
    m = re.search(r'^\[Site "([^"]*)"\]', rec, re.M)
    return "kqk" if m and "kqk_daniel" in m.group(1) else "krk"


_AMAP_CACHE = {}

# Producers the harness itself creates.  A stub applies its configuration
# internally and declares none, so its no-action claims cannot be authenticated
# against a declared map; it must be named here rather than every unknown
# producer being waved through.  (Codex review 26, P2-1.)
STUB_PRODUCERS = set()


def _no_action_is_real(game):
    """None if the named configuration truly has no action at this root."""
    # An UNKNOWN producer is an authentication failure, not a pass.  Returning
    # success here let a forged no-action record at a positive root through by
    # simply renaming the producer — and `_is_game()` then exempted it from the
    # notation gate.  The harness-stub accommodation had leaked into the
    # document-facing rule.  (Codex review 26, P2-1.)
    #
    # A stub is a stub only when the caller says so, through STUB_PRODUCERS,
    # which the stub-backed cases set for their own duration.
    ann = game.headers.get("Annotator", "")
    if not ann.startswith("krk_daniel "):
        producer = ann.split()[0] if ann.split() else ""
        if producer in STUB_PRODUCERS:
            return None          # a declared test stub; not a document artifact
        return (f"a no-action record from an unrecognised producer "
                f"({producer[:40]!r}), which cannot be authenticated")
    opening = game.headers.get("Opening", "")
    m_f = re.search(r"flags: (.*?) \|", opening)
    m_e = re.search(r"\| env: (.*)$", opening)
    if not m_f:
        return "a no-action record without an Opening header to authenticate it"
    flags = m_f.group(1).split()
    env = dict(os.environ)
    if m_e and m_e.group(1).strip() != "(none)":
        for tok in m_e.group(1).split():
            if "=" in tok:
                k, v = tok.split("=", 1)
                env[k] = v
    key = (tuple(flags), tuple(sorted((k, v) for k, v in env.items()
                                      if G.is_control(k))))
    if key not in _AMAP_CACHE:
        try:
            _AMAP_CACHE[key] = G.load_action_map(BIN, flags, env=env)[0]
        except SystemExit:
            _AMAP_CACHE[key] = None
    amap = _AMAP_CACHE[key]
    if amap is None:
        return "a no-action record whose configuration's action map is unreadable"
    root = G.idx_of_fen(game.headers.get("FEN", ""))
    if root is None or root not in amap:
        return "a no-action record at a position outside the action map"
    if amap[root] is not None:
        return ("a no-action record at a root where the named method DOES "
                "have an action")
    return None


def positive_artifact_fault(text, expect_records=1, provenance=True):
    """None if `text` is a well-formed PGN artifact, else why it is not.

    Parses with python-chess rather than counting markers.  Two later false
    greens are closed too: python-chess supplies DEFAULT roster headers, so
    `"Event" in g.headers` is true of a record that never wrote one — the RAW
    header set is inspected instead; and a zero-ply record was accepted when
    the no-action phrase appeared anywhere in `str(game)`, including inside the
    Event header, so the phrase is now required as a parsed movetext COMMENT.
    The identity headers a published artifact must carry are required by name,
    and the source identifier by shape.  (Codex review 21, P2-3.)
    """
    import chess.pgn
    stream = io.StringIO(text)
    games, errors = [], []
    while True:
        pos = stream.tell()
        g = chess.pgn.read_game(stream)
        if g is None:
            stream.seek(pos)
            break
        games.append(g)
        errors += list(g.errors)
    if errors:
        return f"python-chess reported {len(errors)} parser error(s)"
    if len(games) != expect_records:
        return f"parsed {len(games)} record(s), expected {expect_records}"
    rest = stream.read()
    if rest.strip():
        return f"trailing non-whitespace after the last record: {rest.strip()[:40]!r}"
    # PER RECORD, not aggregated: a two-record input where only the first
    # supplied the headers passed the aggregate test.  (Codex review 22, P2-3.)
    records = re.split(r"\n\n(?=\[Event )", text.strip())
    if len(records) != expect_records:
        return f"{len(records)} raw record(s), expected {expect_records}"
    for rec in records:
        raw = set(re.findall(r'^\[([A-Za-z]+) "', rec, re.M))
        need = ["Event", "Site", "Round", "White", "Black", "Result",
                "Variant", "SetUp", "FEN"]
        if provenance:
            need += ["Annotator", "Opening"]
        for h in need:
            if h not in raw:
                return f"no raw {h} header (python-chess would supply a default)"
        # `provenance` separates two different questions: is this a COMPLETE
        # game (which an older published line still is), and is it a CURRENT
        # artifact (which only the publication check requires).  Conflating
        # them un-exempted every game in the older decision documents.
        if provenance:
            ann = re.search(r'^\[Annotator "([^"]*)"\]', rec, re.M).group(1)
            m_id = re.search(r"source:([0-9a-f]{16})\b", ann)
            if not m_id:
                return f"Annotator carries no well-formed source id: {ann[:60]!r}"
            # the EXACT current identity, not merely sixteen hex: a hostile
            # child that invented or repeated a digest passed a shape-only test
            mat = _material_of(rec)
            want_id = _source_digest(mat)
            if want_id and m_id.group(1) != want_id:
                return (f"source id {m_id.group(1)} is not this checkout's "
                        f"{mat} id ({want_id})")
        # the header result and the movetext result must agree
        hdr_res = re.search(r'^\[Result "([^"]+)"\]', rec, re.M).group(1)
        body_res = re.findall(r"(1-0|0-1|1/2-1/2|\*)\s*$", rec.strip())
        # the marker is REQUIRED, not merely compared when present: a real mate
        # with its marker removed passed  (Codex review 24, P2-2)
        if not body_res:
            return "the movetext carries no result marker"
        if body_res[-1] != hdr_res:
            return f"header result {hdr_res!r} but movetext ends {body_res[-1]!r}"
    # SEMANTIC replay.  Comparing the header and body result tokens says nothing
    # about the board: a one-action record whose position is still ongoing, with
    # headers claiming a win, passed every structural check.  Replay from the
    # raw FEN and require the final board to be what the record claims.
    # (Codex review 23, P2-2.)
    for g in games:
        board = g.board()
        plies = 0
        for mv in g.mainline_moves():
            if mv not in board.legal_moves:
                return f"illegal action at ply {plies + 1}"
            board.push(mv)
            plies += 1
        result = g.headers.get("Result", "*")
        comments = [g.comment] + [v.comment for v in g.mainline()]
        no_action = any("no move here" in c for c in comments if c)
        if plies == 0:
            if not no_action:
                return "zero plies and no parsed no-action comment"
            if result != "*":
                return f"a no-action record must carry result '*', not {result!r}"
            # AUTHENTICATE it: the comment is producer text, and adding it to a
            # record at a root where the method does have an action made a
            # forgery pass.  The named configuration's own action map must say
            # None here.  (Codex review 25, P2-2.)
            why = _no_action_is_real(g)
            if why:
                return why
        elif result == "1-0":
            if not board.is_checkmate():
                return (f"result '1-0' but the final board is not checkmate "
                        f"({'stalemate' if board.is_stalemate() else 'ongoing'})")
            if board.turn is not False and board.turn is not True:
                return "unexpected side to move at the end"
            if board.turn:                      # White to move => White is mated
                return "result '1-0' but it is White who is mated"
        elif result == "*":
            if board.is_checkmate():
                return "result '*' but the final board is checkmate"
            # An open result is not a licence for an arbitrary prefix: removing
            # the final ply of a real mate and opening the result produced an
            # "ongoing" record that passed.  A `*` artifact must be one of the
            # producer's own terminal classes.  (Codex review 24, P2-2.)
            # The producer's stop rule is that the FINAL state occurred
            # before.  Accepting a repetition anywhere let a line repeat at
            # ply 8, diverge, and stop at ply 9 on a fresh position.
            # (Codex review 25, P2-2.)
            probe = g.board()
            seen_states = [probe.epd()]
            for mv in g.mainline_moves():
                probe.push(mv)
                seen_states.append(probe.epd())
            final_repeats = seen_states[-1] in seen_states[:-1]
            if not (board.is_stalemate() or final_repeats):
                return ("result '*' but the line is an arbitrary prefix: the "
                        "final position is neither stalemate nor a repetition "
                        "of an earlier one")
        else:
            return f"unexpected result {result!r} for a published artifact"
    return None


def crashed(r):
    """The wrapper died instead of deciding — any interpreter failure class.

    Recognising only the runtime traceback banner was not enough: a SyntaxError
    prints no banner but DOES echo the offending source line, so a guard's own
    literal on that line reached the oracle exactly as a traceback's did.
    Signals, import failures and bare exception text are the same hazard.
    (Codex review 21, P1-2.)
    """
    # Only 0 (accepted) and 1 (rejected) are documented outcomes.  Anything else
    # is abnormal termination, whatever the platform calls it: POSIX reports a
    # signal as a negative status, while a Windows shutdown abort surfaced as
    # 3221226505 AFTER a normal structured diagnostic and was accepted.
    # (Codex review 22, P2-4.)
    if r.returncode not in (0, 1):
        return True
    # Only the WRAPPER's own output counts.  The wrapper prefixes every line of
    # a child's stderr with `child stderr: ` precisely so producer text cannot
    # be read as its own; scanning those lines made a child's traceback look
    # like a wrapper crash, and eighteen cases went red for it.
    err = "\n".join(l for l in r.stderr.split("\n")
                    if not l.startswith("child stderr:"))
    if "Traceback (most recent call last)" in err:
        return True
    if re.search(r'^\s*File "[^"]+", line \d+', err, re.M):   # source echo
        return True
    if re.search(r"^[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Interrupt):", err, re.M):
        return True
    return False


REJECTION = re.compile(
    r"^(?:krk_validate\.py|krk_pgn\.py|krk_graph): \[E:([0-9a-f]{6})\]"
    r"|^\s{2}\[E:([0-9a-f]{6})\]")


def wrapper_codes(r):
    """Codes from STRUCTURED rejection records only.

    Scanning every non-child line for a code let any text that happened to
    contain one satisfy the oracle — a quoted producer row, a traceback's
    source echo, a SyntaxError's source echo.  A guard reports itself in one
    shape: `<wrapper>: [E:xxxxxx] ...` from a fatal exit, or `  [E:xxxxxx] ...`
    inside the PROBLEMS block.  Nothing else counts as the guard having run.
    (Codex review 21, P1-2.)
    """
    codes = set()
    for line in (r.stdout + "\n" + r.stderr).split("\n"):
        if line.startswith("child stderr:"):
            continue
        m = REJECTION.match(line)
        if m:
            codes.add(m.group(1) or m.group(2))
    return codes


# Every code any case names as its expected reason.  A case must observe ITS
# code and must NOT observe another case's, which is the cross-binding property
# a presence-only assertion cannot give.  Codes that legitimately co-fire —
# structurally upstream failures and the aggregate wrapper refusal — are listed
# once, here, rather than silently tolerated everywhere.  (Codex review 21, P2-1.)
def _expected_codes():
    """Every code any case names, read off this file's own AST before the run."""
    import ast as _a
    out = set()
    tree = _a.parse(open(os.path.abspath(__file__)).read())
    for node in _a.walk(tree):
        if not isinstance(node, _a.Call):
            continue
        for kw in node.keywords:
            if kw.arg != "because":
                continue
            v = kw.value
            if isinstance(v, _a.Constant) and isinstance(v.value, str):
                out.add(v.value[3:-1] if v.value.startswith("[E:") else v.value)
            elif (isinstance(v, _a.Call) and isinstance(v.func, _a.Attribute)
                  and v.func.attr == "rowcode"):
                try:
                    out.add(G.rowcode(*[_a.literal_eval(a) for a in v.args]))
                except Exception:
                    pass
    # Codes reaching a case through a VARIABLE — `because=expect`, built in a
    # loop tuple — are invisible to the scan above, and a case that observed
    # one of those was not flagged.  Add every rowcode call and every bare
    # six-hex literal in this file: in this file they are only ever codes, and
    # over-approximating is safe because `ALSO` exists to declare co-fires.
    for node in _a.walk(tree):
        if (isinstance(node, _a.Call) and isinstance(node.func, _a.Attribute)
                and node.func.attr == "rowcode"):
            try:
                out.add(G.rowcode(*[_a.literal_eval(a) for a in node.args]))
            except Exception:
                pass
        elif isinstance(node, _a.Constant) and isinstance(node.value, str) \
                and re.fullmatch(r"[0-9a-f]{6}", node.value):
            out.add(node.value)
    return out


def _registry_codes():
    """Every identity in the manifest — the universe a rival must be drawn from.

    The oracle used to intersect observed codes with the ~54 identities SPELLED
    IN CASES, so the other 151 were invisible as rivals: a fixture emitting the
    graph coverage code alongside its own passed the "complete observed set"
    assertion.  (Codex review 23, P1-2.)
    """
    out = set()
    try:
        for line in open(os.path.join(ROOT, "tests/guard-manifest.txt")):
            line = line.strip()
            if line and not line.startswith("#"):
                out.add(line.split()[0])
    except OSError:
        pass
    return out


# TWO SETS, kept apart.  Unioning them made the manifest's coverage promise
# true by definition: `exercised` was seeded from EXPECTED_CODES, so every
# registry row counted as exercised before a case was examined, and marking an
# unexercised code `covered` passed.  (Codex review 24, P1-2.)
CASE_CODES = _expected_codes()          # identities a case actually names
REGISTRY_CODES = _registry_codes()      # every identity in the manifest
# a rival must be drawn from the whole universe, so the oracle uses both
EXPECTED_CODES = CASE_CODES | REGISTRY_CODES

# Structurally upstream failures a fixture cannot avoid, and the PGN wrapper's
# aggregate refusal, which every PGN rejection carries by construction.
CO_FIRE = {
    "7967aa",                       # krk_pgn: "refusing to print, N game(s)"
    G.rowcode("only", "audit summary"),
}


# Codes a fixture legitimately trips besides its own, declared per case so the
# assertion is over the COMPLETE observed set.  Each entry names why.
ALSO = {
    'Evade/Check overlap no longer all unplayable': ('46943e',),
    'all half-board choice counts to 30,000': ('2c9707', '894725', 'dd6ef9', 'e67395', 'f4f043'),
    'all quarter rule counts to 20,000': ('07d67a', '0dc57e', '51fac7', '5aa354', '909843', 'dc91d4', 'df3f6f', 'e67395', 'ff61e4'),
    'budget count nonzero': ('0b5394', 'af5c44'),
    'cage-now census does not add up': ('c4d2ca',),
    'cage-now missed exceeds undefended': ('c4d2ca',),
    'census relabelled FAKE': ('07d67a', '0dc57e', '82cd26', '51fac7', '5aa354', '909843', 'dc91d4', 'df3f6f', 'ff61e4'),
    'close-in components exceed its total': ('e67395',),
    'close-in totals inflated to 999,999': ('3e883c',),
    'every rule count zeroed': ('07d67a', '0dc57e', '82cd26', '51fac7', '5aa354', '909843', 'ce3c31', 'dc91d4', 'df3f6f', 'ff61e4'),
    'longest ranked game omitted': ('1ab37f', '6e2889', 'e3abf1'),
    'orientation row inflated to 999,999': ('2fdcb0', 'b1d312'),
    'rook-end row inflated to 999,999': ('2fdcb0', 'b1d312'),
    'setup census impossible': ('a4a9cd',),
    'shrink census fabricated as 1/1/1': ('e67395',),
    'shrink separations exceed the narrowed sets': ('fbe8ef',),
    'source square holds neither piece': ('d8719c',),
    'stalemating action in the map': ('3cb048', '97f9df'),
    'ties exceed consultations': ('166661', '82cd26', 'ce3c31'),
    'trailing junk on an action': ('d8719c',),
    'two status markers': ('272781',),
}


OBSERVED_CASE_CODES = set()      # codes named by cases that ACTUALLY RAN


def case_verdict(r, expect_reject, because, name):
    """The decision BOTH case paths make, in one place.

    `_case()` and `pgn_case()` each carried their own copy, so a probe could
    only reach one of them, and a mutant that removed the crash rejection from
    either was invisible to a probe driving the other.  One function means one
    thing to mutate and one thing to test.  (Codex review 24, P2-3.)

    Returns (ok, detail).
    """
    rejected = r.returncode != 0
    ok = rejected == expect_reject
    detail = ""
    if because is not None:
        code = because[3:-1] if because.startswith("[E:") else because
        # coverage is what a case OBSERVED, not what the source mentions: a
        # case turned into a dead expression still had its code scanned out of
        # the file and counted as exercised.  (Codex review 25, P1-3.)
        OBSERVED_CASE_CODES.add(code)
        OBSERVED_CASE_CODES.update(ALSO.get(name, ()))
    if ok and crashed(r):
        return False, " (the wrapper CRASHED; a crash is not a rejection)"
    if ok and rejected and because is not None:
        if not matches(r, because):
            return False, f" (rejected, but not for {because!r})"
        leak = rival_leak(r, because, name)
        if leak:
            return False, (f" (observed code set wrong: {leak}; "
                           f"+ seen but undeclared, - declared but absent)")
    return ok, detail


def _also_duplicate_keys():
    """Case keys written twice in ALSO — a dict literal keeps only the last."""
    import ast as _a
    src = open(os.path.abspath(__file__)).read()
    for node in _a.walk(_a.parse(src)):
        if isinstance(node, _a.Assign) and any(
                isinstance(t, _a.Name) and t.id == "ALSO" for t in node.targets):
            keys = []
            for k in node.value.keys:
                try:
                    keys.append(_a.literal_eval(k))   # folds "a" "b" and "a"+"b"
                except Exception:
                    keys.append(_a.unparse(k))
            return sorted({k for k in keys if keys.count(k) > 1})
    return []


def rival_leak(r, because, name=None):
    """Codes this case observed that belong to OTHER cases and were not declared.

    A presence-only assertion cannot tell a fixture that trips exactly its own
    guard from one that trips three.  Each case therefore declares the complete
    set: its own code, plus any it legitimately co-fires, recorded in ALSO.
    (Codex review 21, P2-1.)
    """
    code = because[3:-1] if because.startswith("[E:") else because
    seen = wrapper_codes(r)
    required = {code} | set(ALSO.get(name, ()))
    relevant = (seen & EXPECTED_CODES) - CO_FIRE
    # BOTH directions.  Rejecting only undeclared observations made `ALSO` an
    # allowlist: a declaration that never fires — because the fixture changed,
    # or the guard was removed — was never noticed.  (Codex review 24, P1-2.)
    extra = sorted(relevant - required)
    missing = sorted(required - relevant)
    return ([f"+{c}" for c in extra] + [f"-{c}" for c in missing])


def matches(r, because):
    """`because` is ONE guard code, compared complete.

    No substrings and no qualifiers: every guard in both wrappers emits a code
    that identifies it alone.  Guards that live inside a loop over a constant
    table derive their code from the row name through `G.rowcode()`, so the
    code stays wrapper-owned while being unique per row.  (Codex review 19,
    P1-2.)
    """
    code = because[3:-1] if because.startswith("[E:") else because
    return code in wrapper_codes(r)


def wrapper_says(r):
    """Only what the WRAPPER wrote, never text the producer supplied.

    The oracle used to search stdout+stderr, which includes the child's own
    output where the wrapper embeds it — so a producer could print the phrase a
    test was looking for and make that test pass while the run aborted for an
    unrelated reason.  Child text now arrives on its own `child stderr:` line
    and is excluded here.  (Codex review 17, P1-2.)
    """
    keep = []
    for line in (r.stdout + "\n" + r.stderr).split("\n"):
        if line.startswith("child stderr:"):
            continue
        keep.append(line)
    return "\n".join(keep)


def case(name, expect_reject, tool, stub_path, method, extra=(), because=None):
    # `because` is REQUIRED for a negative case: accepting any nonzero exit let a
    # fixture pass while being rejected by an unrelated guard.  Making it
    # optional left almost every negative case in that state.
    # (Codex review 16, P1-2.)
    if expect_reject and because is None:
        raise AssertionError(f"negative case {name!r} must state its expected reason")
    if not selected(name):
        return
    return _case(name, expect_reject, tool, stub_path, method, extra, because)


ONLY = os.environ.get("KRKONLY")
FORCE_SELECT = False
QUIET_PROBE = False          # a meta-probe's inner verdict is not a result


def selected(name):
    """KRKONLY=<substring> runs one case, for mutation-checking a single guard.

    Verifying that a case binds ITS OWN guard means disabling that guard and
    seeing the case go red; a full run costs ~20 minutes, so without a filter
    the check does not get done, which is how two "regressions committed"
    claims went out untrue.  (Codex review 19, P1-2.)
    """
    # A meta-probe runs a case in order to assert the CASE PATH's verdict, so
    # it must not be filtered out by KRKONLY — otherwise the inner case never
    # runs and the meta-assertion reads an empty result as "accepted".
    return FORCE_SELECT or ONLY is None or ONLY in name


def _case(name, expect_reject, tool, stub_path, method, extra=(), because=None):
    """`because` is the substring the rejection must name.

    Accepting ANY nonzero exit let a case pass for the wrong reason: a fixture
    meant to test a laundered dependency was rejected instead by an unrelated
    lower bound, and reported PASS.  (Codex review 15, P1-2.)
    """
    r = run_wrapper(tool, stub_path, method, extra)
    rejected = r.returncode != 0
    ok, detail = case_verdict(r, expect_reject, because, name)
    RESULTS.append((ok, name, "rejected" if rejected else "accepted"))
    if QUIET_PROBE:
        return
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: "
          f"{'rejected' if rejected else 'accepted'}{detail}")


# The guard manifest's own SHAPE, judged apart from what the source says.
# Lifted out of main() for the same reason the label gate was: the committed
# manifest is well-formed, so a check whose only input is the committed
# manifest cannot show that a weakened schema would be caught — and three
# weakenings were not.  (Codex review 29, P2-2.)
def manifest_structure_faults(text):
    faults = []
    rows = [l.split() for l in text.split("\n")
            if l.strip() and not l.startswith("#")]
    if not rows:
        faults.append("the manifest has no rows")
    import collections as _cm
    dupes = sorted(c for c, n in _cm.Counter(r[0] for r in rows).items() if n > 1)
    if dupes:
        faults.append(f"the manifest repeats {len(dupes)} row(s): {dupes[:5]}")
    # EXACTLY three fields.  Both the state and the origin were read
    # defensively — `r[1] if len(r) > 1` and `if len(r) > 2` — so deleting the
    # origin column from a row silently disabled that row's binding to its call
    # site and produced zero faults.  A schema this file publishes is not
    # optional.
    malformed = [r[0] for r in rows if len(r) != 3]
    if malformed:
        faults.append(f"{len(malformed)} manifest row(s) do not carry the three "
                      f"fields code/state/origin: {malformed[:5]}")
    bad_id = [r[0] for r in rows if not re.fullmatch(r"[0-9a-f]{6}", r[0])]
    if bad_id:
        faults.append(f"{len(bad_id)} manifest row(s) are not a six-hex "
                      f"identity: {bad_id[:5]}")
    states = sorted({r[1] for r in rows if len(r) > 1} - {"covered", "uncovered"})
    if states:
        faults.append(f"the manifest uses unknown coverage state(s): {states}")
    # EXACTLY one of each header.  `re.search` took the first match, so
    # appending a second, bogus coverage header changed nothing and a dump
    # preserved both.
    n_c = len(re.findall(r"# \d+ of \d+ identities are exercised", text))
    if n_c != 1:
        faults.append(f"the manifest publishes {n_c} coverage headers, "
                      f"expected exactly one")
    n_s = len(re.findall(r"^# rowcode call sites: ", text, re.M))
    if n_s != 1:
        faults.append(f"the manifest records {n_s} rowcode call-site "
                      f"signatures, expected exactly one")
    return faults


# One whole manifest per row; `True` means the shape check must fault on it.
_MAN_OK = ("# 2 of 3 identities are exercised by a case that RAN.\n"
           "# rowcode call sites: exactrow:2\n"
           "aaaaaa  covered  literal:x\n"
           "bbbbbb  covered  derived:exactrow\n"
           "cccccc  uncovered  literal:y\n")
MANIFEST_FIXTURES = [
    ("a well-formed manifest", False, _MAN_OK),
    ("a row with its origin column removed", True,
     _MAN_OK.replace("cccccc  uncovered  literal:y", "cccccc  uncovered")),
    ("a row with only its identity", True,
     _MAN_OK.replace("cccccc  uncovered  literal:y", "cccccc")),
    ("a row with a fourth field", True,
     _MAN_OK.replace("cccccc  uncovered  literal:y", "cccccc  uncovered  literal:y  x")),
    ("an unknown coverage state", True,
     _MAN_OK.replace("cccccc  uncovered  literal:y", "cccccc  partly  literal:y")),
    ("a duplicated row", True, _MAN_OK + "cccccc  uncovered  literal:y\n"),
    ("a second, bogus coverage header", True,
     _MAN_OK + "# 3 of 3 identities are exercised by a case that RAN.\n"),
    ("no coverage header", True,
     _MAN_OK.replace("# 2 of 3 identities are exercised by a case that RAN.\n", "")),
    ("a second rowcode call-site signature", True,
     _MAN_OK + "# rowcode call sites: exactrow:99\n"),
    ("no rowcode call-site signature", True,
     _MAN_OK.replace("# rowcode call sites: exactrow:2\n", "")),
]


def manifest_fixture_faults():
    return [(name, must, len(manifest_structure_faults(text)))
            for name, must, text in MANIFEST_FIXTURES]


# The transactional publisher's own fixtures.  A publication that only ever
# succeeds proves nothing about recovery, and the two defects here — a path
# registered only after the write that created it, and a fail-fast rollback
# whose cleanup then deleted the backups it had skipped — are invisible on the
# happy path.  (Codex review 29, P2-2 and P2-3.)
def publisher_fixture_faults(workdir):
    import shutil
    from atomic_publish import publish as _p

    class Boom(Exception):
        pass

    d = os.path.join(workdir, "pubfix")
    out = []

    def setup(n=3, missing=()):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        paths = [os.path.join(d, f"f{i}.txt") for i in range(n)]
        for i, path in enumerate(paths):
            if i not in missing:
                open(path, "w").write(f"old{i}\n")
        return paths

    def state(paths):
        return [open(x).read().strip() if os.path.exists(x) else None
                for x in paths]

    def residue():
        return sorted(f for f in os.listdir(d)
                      if f.endswith((".pub-tmp", ".pub-bak"))
                      or f.endswith("publish-journal"))

    def check(name, want_state, want_residue, probs, paths):
        got_s, got_r = state(paths), residue()
        if got_s != want_state or got_r != want_residue:
            out.append(f"{name}: state {got_s}, residue {got_r}")

    # a clean publish replaces every destination and leaves nothing behind
    paths = setup()
    probs = _p({x: f"new{i}\n" for i, x in enumerate(paths)})
    if probs:
        out.append(f"a clean publish reported {probs}")
    check("a clean publish", ["new0", "new1", "new2"], [], probs, paths)

    # a failure at any stage, on any file, restores every destination
    for stage in ("stage", "backup", "forward"):
        for k in range(3):
            seen = [0]

            def hook(st, path, stage=stage, k=k, seen=seen):
                if st == stage:
                    if seen[0] == k:
                        raise Boom(f"{st} {os.path.basename(path)}")
                    seen[0] += 1
            paths = setup()
            probs = _p({x: f"new{i}\n" for i, x in enumerate(paths)}, hook=hook)
            if not probs:
                out.append(f"{stage} failure on file {k} was not reported")
            check(f"{stage} failure on file {k}",
                  ["old0", "old1", "old2"], [], probs, paths)

    # a destination that did not exist is removed again, not left new
    seen = [0]

    def hook_new(st, path):
        if st == "forward":
            if seen[0] == 2:
                raise Boom("forward")
            seen[0] += 1
    paths = setup(missing=(0,))
    probs = _p({x: f"new{i}\n" for i, x in enumerate(paths)}, hook=hook_new)
    check("a new destination is removed on rollback",
          [None, "old1", "old2"], [], probs, paths)

    # a rollback that itself fails must not abandon the rest, and must keep the
    # backup it could not restore
    seen = {"f": 0, "r": 0}

    def hook_rb(st, path):
        if st == "forward":
            if seen["f"] == 2:
                raise Boom("forward")
            seen["f"] += 1
        if st == "rollback":
            seen["r"] += 1
            if seen["r"] == 1:
                raise Boom("rollback")
    paths = setup()
    probs = _p({x: f"new{i}\n" for i, x in enumerate(paths)}, hook=hook_rb)
    check("a failed rollback keeps its backup and continues",
          ["new0", "old1", "old2"],
          [".publish-journal", "f0.txt.pub-bak"], probs, paths)
    if not any("could not restore" in x for x in probs):
        out.append("a failed rollback was not reported by name")

    # a journal an earlier run left behind refuses the next publication
    paths = setup()
    open(os.path.join(d, ".publish-journal"), "w").write("leftover\n")
    probs = _p({paths[0]: "new0\n"})
    if not probs:
        out.append("a leftover journal did not refuse the publication")
    check("a leftover journal refuses", ["old0", "old1", "old2"],
          [".publish-journal"], probs, paths)
    return out


# PUBLICATION IDENTITY, against committed mutants.  The harness ran one clean
# `--check` and nothing else, so every claim about what publication detects was
# a claim about a run that found nothing.  A full check takes two and a half
# minutes, so these reach the identity logic directly — the same functions the
# tool uses to build the committed inventory.  (Codex review 29, P2-5, P2-6.)
def publication_identity_faults():
    import importlib.util as _iu
    spec = _iu.spec_from_file_location(
        "regen_published_games", os.path.join(TOOLS, "regen_published_games.py"))
    rg = _iu.module_from_spec(spec)
    spec.loader.exec_module(rg)

    base = rg._inventory_of({})
    A = os.path.join(ROOT, "docs/krk-daniel-method-audit.md")
    B = os.path.join(ROOT, "docs/for-daniel-closing-key-decision.md")
    ta, tb = open(A).read(), open(B).read()
    out = []

    def differs(name, mut, want=True):
        got = rg._inventory_of(mut) != base
        if got != want:
            out.append(f"{name}: {'differs' if got else 'identical'}, wanted "
                       f"{'differs' if want else 'identical'}")

    def counts(name, mut, want):
        n = len(rg._inventory_of(mut))
        if n != want:
            out.append(f"{name}: {n} rows, wanted {want}")

    if len(base) != rg.EXPECT_GAMES:
        out.append(f"the baseline inventory is {len(base)} rows, not "
                   f"{rg.EXPECT_GAMES}")
        return out

    # PLACEMENT: the owning heading, its level, and its whole text
    heads = re.findall(r"^#{1,6} .+$", tb, re.M)
    differs("two headings swapped",
            {B: tb.replace(heads[0], "\0MARK\0").replace(heads[1], heads[0])
                  .replace("\0MARK\0", heads[1])})
    anchor0 = rg._anchor(tb, rg.blocks(tb)[0][0])
    owning = "#" * int(anchor0[1]) + " " + anchor0.split(" ", 1)[1]
    differs("the owning heading demoted one level",
            {B: tb.replace(owning, "#" + owning, 1)})
    long_head = ("### 29 entry: corner to corner - rook flight, creates no "
                 "COMPOSED half-board cage")
    if ta.count(long_head) != 1:
        out.append("the 81-character heading fixture no longer matches one line")
    else:
        differs("only the tail past character 70 of an 81-character heading",
                {A: ta.replace(long_head, long_head[:70] + "-a-different-tail")})

    # IDENTITY: the document-owned Event label is part of the record
    ev = re.search(r'\[Event "([^"]*? - [^"]+)"\]', tb)
    if not ev:
        out.append("no prefixed Event header to mutate")
    else:
        lbl = ev.group(1)
        differs("the descriptive Event prefix replaced",
                {B: tb.replace(f'[Event "{lbl}"]',
                               '[Event "an entirely different label - '
                               + lbl.split(" - ", 1)[1] + '"]', 1)})

    # FENCE FORMS: a tag is presentation, so retagging must change nothing —
    # and a game under any valid fence must be VISIBLE, so adding one counts
    for tag in ("pgn", "PGN", "pgn linenums"):
        differs(f"a fence retagged ```{tag}",
                {B: tb.replace("```\n[Event ", f"```{tag}\n[Event ", 1)}, want=False)
    blk = rg.blocks(tb)[0]
    rec = tb[blk[0]:blk[1]]
    for name, added in (
            ("an upper-case PGN tag", "```PGN\n" + rec + "\n```\n"),
            ("a tilde fence", "~~~\n" + rec + "\n~~~\n"),
            ("a two-word info string", "```pgn linenums\n" + rec + "\n```\n"),
            ("a blank line before the first header", "```\n\n" + rec + "\n```\n")):
        counts(f"a game added under {name}",
               {B: tb + "\n\n## Appended\n\n" + added}, len(base) + 1)
    counts("a game deleted", {B: tb[:blk[0]] + tb[blk[1]:]}, len(base) - 1)

    # a game added in a NEW matching document: the glob discovers it, so the
    # count moves.  No file is created — `_inventory_of` reads pending text
    # when it has it, so the document only has to be in DOCS.
    newdoc = "docs/krk-a-new-publication.md"
    rg.DOCS = sorted(rg.DOCS + [newdoc])
    try:
        counts("a game added in a new matching document",
               {os.path.join(ROOT, newdoc): "# New\n\n## A section\n\n```\n"
                + rec + "\n```\n"}, len(base) + 1)
    finally:
        rg.DOCS = [d for d in rg.DOCS if d != newdoc]

    # THE INVENTORY ITSELF: its header and its rows, against the corpus.
    # These go through the tool's own comparison, not a copy of it.
    inv = open(os.path.join(ROOT, "docs/publication-inventory.txt")).read()
    body = [l for l in inv.split("\n") if l.strip() and not l.startswith("#")]
    swapped = inv.replace(body[-2] + "\n" + body[-1],
                          body[-1] + "\n" + body[-2])
    for name, text, must in (
            ("the committed inventory", inv, False),
            ("a missing inventory", None, True),
            ("no count header",
             re.sub(r"^# \d+ published games\.$", "", inv, flags=re.M), True),
            # The wrong count must not be the RIGHT one: this said 56, which was
            # wrong until the corpus grew to 56 on 2026-09-28 and then mutated
            # nothing, so the guard it exists for stopped being exercised.  99 is
            # chosen to be unreachable rather than merely current.
            ("a wrong count header",
             re.sub(r"^# \d+ published games\.$", "# 99 published games.", inv,
                    flags=re.M), True),
            ("a duplicated count header", inv + "# 57 published games.\n", True),
            ("a deleted row", inv.replace(body[-1] + "\n", ""), True),
            ("a substituted row", inv.replace(body[-1], body[-2]), True),
            ("two rows swapped", swapped, True)):
        _probs, n = rg.inventory_faults(text, base)
        if (n > 0) != must:
            out.append(f"inventory mutant, {name}: {n} fault(s), wanted "
                       f"{'>=1' if must else '0'}")

    # PROMOTION compares the placement key and lets the content hash move — a
    # promotion exists to update those hashes.  Both directions are fixtures,
    # because letting the hash move is exactly the loosening that could hide a
    # swap.
    hashonly = [r.rsplit("\t", 1)[0] + "\t" + "0" * 16 for r in base]
    for name, obs, must in (("a hash-only change", hashonly, False),
                            ("two rows swapped", [base[1], base[0]] + base[2:], True),
                            ("a deleted row", base[:-1], True)):
        _probs, n = rg.inventory_faults(inv, obs, promoting=True)
        if (n > 0) != must:
            out.append(f"promotion mutant, {name}: {n} fault(s), wanted "
                       f"{'>=1' if must else '0'}")
    return out


# The BINDING-RULE notation gate: its expressions and its scan, at module
# scope so committed fixtures go through the same code the documents do.
#
# The review-28 repair to the coordinate expression was real and no operative
# document violates the rule — but the only case that exercised it scanned the
# current documents, where the expression has zero raw hits.  Deleting `coord`
# from the scan therefore left the case green.  A rule with no positive input
# is not tested.  (Codex review 29, P2-4.)

# COORDINATE and LONG ALGEBRAIC action forms.  These are unambiguous — a
# four-character file-rank-file-rank token is never a square name, and a piece
# letter with an origin and a destination is never prose — so unlike the bare
# quiet pawn move they can be required outright.  They do NOT take the dot and
# slash exclusions the SAN rule needs to protect two-character square names:
# keeping those meant a move number or a slash immediately before or after hid
# the action.  (Codex reviews 27 and 28.)
# The file sets the two binding-rule gates scan, as MODULE constants so
# tools/doc_gates.py reads this definition instead of keeping a second copy.  A
# gate restated in two places is a gate that drifts.
#
# `src/*.rs` and not just `src/bin/krk_daniel.rs`: on 2026-09-29 the two methods
# were split into a library, and a pattern naming one file would have quietly
# stopped checking every comment that moved out of it.  A file move disarms a
# guard exactly the way a rename does.  `src/bin/kqk_daniel.rs` is still NOT
# covered and carries 18 hits; that is the king-and-queen method's own debt,
# recorded rather than smuggled in here.
LANGUAGE_PATTERNS = ["docs/krk-*.md", "docs/kqk-*.md", "docs/for-daniel-*.md",
                     "docs/review*-brief.md", "src/*.rs", "src/bin/*.rs",
                     "tools/*.py", "tests/*.py"]
DOC_PATTERNS = ["docs/krk-*.md", "docs/kqk-*.md", "docs/for-daniel-*.md",
                "docs/review*-brief.md"]

# PHYSICAL DEPENDENCY BOUNDARIES (Daniel, 2026-09-30).
#
# This describes code dependencies, not words in comments or documentation.
# The half-board and quarter-board methods may use the KRK core, and KQK may use
# only the material-neutral board primitives.  The KRK core itself may use only
# that board layer.  Thus all three method implementations remain physically
# independent while genuinely common geometry, coordinates, naming, indexing,
# and three-piece FEN formatting have one implementation.
METHOD_COMPONENTS = {
    "board": ("src/board.rs", set()),
    "krk-core": ("src/core.rs", {"board"}),
    "half-board": ("src/half.rs", {"core"}),
    "quarter-board": ("src/quarter.rs", {"core"}),
    "kqk": ("src/bin/kqk_daniel.rs", {"board"}),
}


def _rust_code_only(text):
    """Remove comments and string/character literals before dependency scans."""
    token = re.compile(
        r"//[^\n]*|/\*.*?\*/|br(?P<bh>\#*)\".*?\"(?P=bh)"
        r"|r(?P<rh>\#*)\".*?\"(?P=rh)|b?\"(?:\\.|[^\"\\])*\""
        r"|b?'(?:\\.|[^'\\])*'",
        re.DOTALL,
    )
    return token.sub(" ", text)


def method_boundary_faults(overrides=None):
    """Return direct dependency violations between the method components.

    `overrides` supports the adversarial tests below: a guard that cannot
    detect a deliberately injected crossing is itself a failing guard.
    """
    overrides = overrides or {}
    faults = []
    dep_re = re.compile(
        r"\b(?:crate|krk_and_kqk)\s*::\s*(board|core|half|quarter)\b"
    )
    root_import_re = re.compile(
        r"\b(?:use|pub\s+use)\s+(?:crate|krk_and_kqk)\s*(?:\{|;|\bas\b)"
    )
    extern_alias_re = re.compile(r"\bextern\s+crate\s+krk_and_kqk\b")

    for component, (rel, expected) in METHOD_COMPONENTS.items():
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            faults.append(f"{component}: missing {rel}")
            continue
        body = overrides.get(rel)
        if body is None:
            with open(path, encoding="utf-8") as fh:
                body = fh.read()
        code = _rust_code_only(body)
        found = set(dep_re.findall(code))
        if found != expected:
            faults.append(
                f"{component}: depends on {sorted(found)}, expected {sorted(expected)}"
            )
        # Grouped imports and crate-root aliases can hide the selected module
        # from the simple path scan, so they are forbidden in guarded files.
        if root_import_re.search(code) or extern_alias_re.search(code):
            faults.append(f"{component}: imports or aliases a crate root")

    lib = open(os.path.join(ROOT, "src/lib.rs"), encoding="utf-8").read()
    declared = set(re.findall(r"(?m)^pub\s+mod\s+(board|core|half|quarter)\s*;", lib))
    expected_modules = {"board", "core", "half", "quarter"}
    if declared != expected_modules:
        faults.append(
            f"library declares {sorted(declared)}, expected {sorted(expected_modules)}"
        )
    return faults

NOTATION_COORD = re.compile(r"(?<![\w-])"
                            r"(?:[KQRBN]?[a-h][1-8]-?[a-h][1-8](?:=[QRBN])?)"
                            r"[+#]?[!?]?(?![\w-])")
# Pawn forms are included, but a BARE `e4` is not counted: this project names
# squares constantly ("nearest of d4/d5/e4/e5"), and a bare square is not
# notation.  A quiet pawn move counts only when it carries a move number;
# captures and promotions count either way.  (Codex review 22, P2-3.)
NOTATION_SAN = re.compile(r"(?<![\w./-])(?:"
                          r"(?:\d+\.{1,3}\s*)"
                          r"(?:[KQRBN][a-h]?[1-8]?x?[a-h][1-8]|[a-h]?x?[a-h][1-8]"
                          r"(?:=[QRBN])?|[O0]-[O0](?:-[O0])?)"
                          r"|(?:[KQRBN][a-h]?[1-8]?x?[a-h][1-8]"
                          r"|[a-h]x[a-h][1-8](?:=[QRBN])?"
                          r"|[a-h][1-8]=[QRBN]"
                          r"|[O0]-[O0](?:-[O0])?)"
                          r")[+#]?[!?]?(?![\w/-])")


def notation_hits(text, is_game):
    """Every move token in `text` that sits outside a complete game block.

    `is_game(chunk)` decides whether a fenced or indented block is exactly one
    complete published game; only such a block is exempt.
    """
    import md_blocks as _mdb
    kept, pos = [], 0
    for cs, ce, _ind, _info in _mdb.fenced_blocks(text):
        kept.append(text[pos:cs])
        kept.append("" if is_game(text[cs:ce]) else text[cs:ce])
        pos = ce
    kept.append(text[pos:])
    stripped = "".join(kept)
    _keep, last = [], 0
    for m in re.finditer(r"(?:^ {4}\[Event (?:.*\n)*?.*?(?:1-0|\*)$)", stripped,
                         re.M):
        chunk = "\n".join(l[4:] for l in m.group(0).split("\n"))
        _keep.append(stripped[last:m.start()])
        _keep.append("" if is_game(chunk) else m.group(0))
        last = m.end()
    _keep.append(stripped[last:])
    stripped = "".join(_keep)
    out = []
    for pat in (NOTATION_SAN, NOTATION_COORD):
        for m in pat.finditer(stripped):
            tok = m.group(0)
            # a bare four-char coordinate pair is an action; a bare square name
            # is not, and `d4/d5` style lists are excluded by the boundaries
            if pat is NOTATION_COORD and len(tok.rstrip("+#!?")) < 4:
                continue
            out.append((stripped[:m.start()].count("\n") + 1, tok))
    return out


# The six punctuation forms Review 28 asked for and the three negatives that
# must stay silent, as DATA fed through the expressions above.
NOTATION_FIXTURES = [
    ("a move number and a dot",            True,  "The move 1.b1b2 wins."),
    ("a black reply after an ellipsis",    True,  "After 1...a4a3 the rook holds."),
    ("two actions separated by a slash",   True,  "Either b1b2/c1c2 keeps the cage."),
    ("an action in parentheses",           True,  "The move (b1b2) is forced."),
    ("an action before a comma",           True,  "Play b1b2, then bring our king."),
    ("long algebraic with a piece letter", True,  "The move Kb1-b2 is the only one."),
    ("a bare square name",                 False, "The target square is d4."),
    ("a list of centre squares",           False, "The nearest of d4/d5/e4/e5."),
    ("a version string",                   False, "Toolchain 1.2.3 is required."),
]


def notation_fixture_faults():
    return [(name, must, len(notation_hits(text, lambda _c: False)))
            for name, must, text in NOTATION_FIXTURES]


def main():
    if not os.path.exists(BIN):
        sys.exit("build the binary first: cargo build --release --bin krk_daniel")
    print("validator cases (quarter):")
    full, out, err, amap = capture("--quarter")
    case("genuine baseline accepted", False, "krk_validate.py",
         stub("v_ok.py", full, out, err, amap), "--quarter")
    case("percentage mutated", True, "krk_validate.py",
         stub("v_pct.py", full.replace("(100.0000%)", "(0.0000%)"), out, err, amap), "--quarter",
         because="6468a5")
    case("unknown diagnostic line", True, "krk_validate.py",
         stub("v_diag.py", "DIAGNOSTIC noise\n" + full, out, err, amap), "--quarter",
         because="[E:33c2f8]")
    case("illegal count nonzero", True, "krk_validate.py",
         stub("v_ill.py", full.replace("illegal = 0", "illegal = 9"), out, err, amap), "--quarter",
         because="[E:5ef6e5]")
    case("legality row deleted", True, "krk_validate.py",
         stub("v_nol.py", "\n".join(l for l in full.split("\n") if "legality" not in l),
              out, err, amap), "--quarter",
         because="1d84ba")
    case("failure breakdown contradicts summary", True, "krk_validate.py",
         stub("v_brk.py", full.replace("no-move=0", "no-move=9"), out, err, amap), "--quarter",
         because="4af1a7")
    case("histogram all in one bucket", True, "krk_validate.py",
         stub("v_hist.py", re.sub(r"length histogram \(white moves\).*",
                                  "length histogram (white moves) 0-9:175168 10-19:0 "
                                  "20-29:0 30-39:0 40-49:0 50-59:0 60-69:0 70+:0", full),
              out, err, amap), "--quarter",
         because="aed25d")
    # ONE mutation: the budget count alone, leaving the mean field intact, so
    # the budget guard is the one that fires rather than a missing-field guard.
    # (Codex review 18, P1-2.)
    case("budget count nonzero", True, "krk_validate.py",
         stub("v_bud.py",
              re.sub(r"positions needing more than 50 white moves = 0 \(0\.0000%\)",
                     "positions needing more than 50 white moves = 7 (0.0040%)", full),
              out, err, amap), "--quarter",
         because="[E:2676de]")
    case("header wrapped in text", True, "krk_validate.py",
         stub("v_hdr.py", full, out, "note: " + err.strip() + " (end)\n", amap), "--quarter",
         because="2855f3")
    case("sample-failure count mutated", True, "krk_validate.py",
         stub("v_fail.py", full, out,
              err.replace("failures in the sample: 0", "failures in the sample: 400"),
              amap), "--quarter",
         because="[E:317028]")
    case("GAME discriminator lengthened", True, "krk_validate.py",
         stub("v_tok.py", full, out.replace("GAME ", "GAMES "), err, amap), "--quarter",
         because="[E:4cc025]")
    # a stalemating action injected into an unsampled map record
    m, _ = G.load_action_map(BIN, ["--quarter", "--depth=7", "--cut=7"])
    v, _ = G.values(m)
    inj = None
    for i, val in v.items():
        if val != 1:
            continue
        wk, wr, bk = i // 4096, (i // 64) % 64, i % 64
        for (nk, nr) in G.white_moves(wk, wr, bk):
            if not G.black_replies(nk, nr, bk) and not G.rook_hits(nr, bk, nk):
                inj = (i, nk, nr)
                break
        if inj:
            break
    i, nk, nr = inj
    wk, wr = i // 4096, (i // 64) % 64
    mv = (G.name_of(wk) + G.name_of(nk)) if nk != wk else (G.name_of(wr) + G.name_of(nr))
    bad_map = "\n".join(f"{i} {mv}" if ln.startswith(f"{i} ") else ln
                        for ln in amap.split("\n"))
    case("stalemating action in the map", True, "krk_validate.py",
         stub("v_stale.py", full, out, err, bad_map), "--quarter",
         because="056d08")

    # A configuration whose actions cycle: the induction reaches none of those
    # roots.  They used to land in neither the value map nor the problem map, so
    # every caller that tested "are there problems?" was satisfied by a map that
    # mates from 40% of the board.  (Found 2026-08-24.)
    print("graph case (looping configuration):")
    # The configuration has to be one that ACTUALLY loops.  This fixture used
    # QORD=danielonly against a hardcoded 103,578; once Daniel ruled the
    # adjacency rule back in on 2026-08-29 that configuration converts
    # everything and the case compared 0 against a constant.  Take the
    # configuration that still loops, and read the expected count from the
    # binary's own failure line rather than freezing it here.
    loop_env = {"QGUARD": "safe", "QORD": "danielonly"}
    loop_full = must(sh([BIN, "--quarter", "--depth=7", "--cut=7", "full"],
                        env=dict(os.environ, **loop_env)), "looping full").stdout
    m_loop = re.search(r"failures: no-move=\d+ stalemate=\d+ rook-lost=\d+ loop=(\d+)",
                       loop_full)
    loop_map, _ = G.load_action_map(BIN, ["--quarter", "--depth=7", "--cut=7"],
                                    dict(os.environ, **loop_env))
    _, loop_bad = G.values(loop_map)
    want_loops = int(m_loop.group(1)) if m_loop else None
    ok = want_loops is not None and want_loops > 0 and len(loop_bad) == want_loops
    RESULTS.append((ok, "looping map reported as unwon", f"{len(loop_bad)} bad"))
    print(f"  {'PASS' if ok else 'FAIL'}  looping map reported as unwon: "
          f"{len(loop_bad)} roots flagged (binary reports {want_loops} loops)")

    print("validator cases (half-board grammar):")
    dfull, dout, derr, damap = capture("--daniel")
    case("half-board genuine baseline accepted", False, "krk_validate.py",
         stub("v_dok.py", dfull, dout, derr, damap, "--daniel"), "--daniel")
    case("Evade/Check overlap no longer all unplayable", True, "krk_validate.py",
         stub("v_ce.py", dfull.replace("unplayable Check in 336",
                                       "unplayable Check in 300"),
              dout, derr, damap, "--daniel"), "--daniel",
         because="[E:61c94e]")

    case("cage-now census does not add up", True, "krk_validate.py",
         stub("v_cn.py", dfull.replace("undefended in 71980", "undefended in 70000"),
              dout, derr, damap, "--daniel"), "--daniel",
         because="e25bb5")
    case("cage-now missed exceeds undefended", True, "krk_validate.py",
         stub("v_cn2.py", dfull.replace("on offer in 18100", "on offer in 99999"),
              dout, derr, damap, "--daniel"), "--daniel",
         because="1c9ef6")

    case("setup census impossible", True, "krk_validate.py",
         stub("v_sn.py", full.replace("tied candidates in 1760",
                                      "tied candidates in 999999"),
              out, err, amap), "--quarter",
         because="[E:62ad8b]")

    print("PGN cases (quarter):")
    def pgn_stub(name, game_out):
        """A proxy that PRESERVES the child's status and stderr.

        It used to forward stdout only, so a failing dependency was laundered
        into a successful one.  (Codex review 13, P1-2.)
        """
        path = os.path.join(WORK, name)
        open(path, "w").write(
            "#!/usr/bin/env python3\nimport sys,subprocess\n"
            "m=sys.argv[-1]\n"
            f"BIN={BIN!r}\n"
            + proxy_body("--quarter")
            + f"sys.stdout.write({game_out!r})\n")
        return path

    def pgn_case(name, expect_reject, stub_path, fen, extra=(), because=None):
        if expect_reject and because is None:
            raise AssertionError(f"negative case {name!r} must state its expected reason")
        if not selected(name):
            return
        # SCOPED to this case.  A process-global set accumulated every stub
        # basename ever used, and the document classifier runs later through
        # `_is_game()`: a publication block could borrow an earlier fixture's
        # basename and regain the exemption.  (Codex review 27, P2-1.)
        _owned = os.path.basename(stub_path)
        STUB_PRODUCERS.add(_owned)
        if ABORT_WRAPPER is not None:
            p = os.path.join(WORK, "w_abort_pgn.py")
            open(p, "w").write(ABORT_WRAPPER)
        else:
            src = open(os.path.join(TOOLS, "krk_pgn.py")).read()
            src = re.sub(r'^BIN = .*$', f'BIN = {PY + " " + stub_path!r}', src,
                         count=1, flags=re.M)
            p = os.path.join(WORK, "w_pgn.py")
            open(p, "w").write(src)
        r = sh([PY, p, "--quarter", *extra], input=fen + "\n",
               env=dict(os.environ, PYTHONPATH=TOOLS))
        rejected = r.returncode != 0
        ok, detail = case_verdict(r, expect_reject, because, name)
        if ok and not expect_reject:
            why = positive_artifact_fault(r.stdout, expect_records=1)
            if why:
                ok = False
                detail = f" (exit 0 but {why}; {len(r.stdout)} bytes)"
        STUB_PRODUCERS.discard(_owned)     # authority ends with the case
        RESULTS.append((ok, name, "rejected" if rejected else "accepted"))
        if QUIET_PROBE:
            return
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: "
              f"{'rejected' if rejected else 'accepted'}{detail}")

    real = must(sh([BIN, "--quarter", "--depth=7", "--cut=7", "game"],
                   input="8/8/8/8/8/8/k7/1RK5 w - - 0 1\n"), "quarter game").stdout
    pgn_case("genuine game accepted", False, pgn_stub("p_ok.py", real),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1")
    # DERIVED from the real record, one field mutated: the hand-written fixture
    # this replaced was itself a hand-typed move list, which the binding rule
    # forbids and which cannot track the controller.  (Codex review 10, P2-22.)
    short = real.split("\n")
    head = short[0].split()
    truncated = "\n".join([" ".join([head[0], "2"] + head[2:])] + short[1:4] + ["END"]) + "\n"
    pgn_case("record truncated and relabelled", True,
             pgn_stub("p_short.py", truncated),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",
         because="[E:780f9e]")
    unfinished = "\n".join(short[0:2]) + "\n"
    pgn_case("unfinished record before a good one", True,
             pgn_stub("p_unf.py", unfinished + real),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",
         because="ae266f")   # a new GAME while a record is open
    pgn_case("trailing unfinished record", True,
             pgn_stub("p_trail.py", real + unfinished),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",
         because="899268")   # stream ended with a record open
    neg_head = " ".join([head[0], "-2"] + head[2:])
    pgn_case("two status markers", True,
             pgn_stub("p_two.py", neg_head + "\n" + short[1] + "\nNOMOVE\nBADFEN\nEND\n"),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1", ("--allow-nomate",),
         because="5dc9e1")
    # a GENUINE bad root (strict-wait no-action), so the bad-root guard passes
    # and the named guard is the one that fires
    def strictwait_stub(name, body):
        path = os.path.join(WORK, name)
        open(path, "w").write(
            "#!/usr/bin/env python3\nimport sys,os,subprocess\n"
            f"BIN={BIN!r}\nm=sys.argv[-1]\n"
            "e=dict(os.environ, QWAITSEL='strict')\n"
            "if m in ('allmoves','qrule','qrulelabels','buildid'):\n"
            "    r=subprocess.run([BIN,'--quarter',m],"
            "input=(sys.stdin.read() if m=='qrule' else None),"
            "capture_output=True,text=True,env=e)\n"
            "    sys.stdout.write(r.stdout)\n    sys.stderr.write(r.stderr)\n"
            "    sys.exit(r.returncode)\n"
            f"sys.stdout.write({body!r})\n")
        return path
    SW = "8/8/8/8/8/8/1R6/k1K5 w - - 0 1"
    # To reach the Black-to-act guard the record must be a LEGITIMATE negative:
    # a failing root, whose White ply is the method's own action.  Under
    # QWAITSEL=strict every failing root is precisely a no-action root, so the
    # new no-action guard fires first and the case stops testing what it names.
    # A looping configuration has failing roots that DO act.
    # (Codex review 25, P1-1 changed which guard this fixture reaches.)
    _adv = dict(os.environ, QADVANCE="6")
    _amap6, _ = G.load_action_map(BIN, ["--quarter", "--depth=7", "--cut=7"], env=_adv)
    _vals6, _bad6 = G.values(_amap6)
    _live = next(i for i in sorted(_bad6) if _amap6.get(i) is not None)
    _lk, _lr, _lb = _live // 4096, (_live // 64) % 64, _live % 64
    _nk, _nr = _amap6[_live]
    _act = ((G.name_of(_lk) + G.name_of(_nk)) if _nk != _lk
            else (G.name_of(_lr) + G.name_of(_nr)))
    _lfen = G.fen_of(_lk, _lr, _lb)

    def adv_stub(name, body):
        path = os.path.join(WORK, name)
        open(path, "w").write(
            "#!/usr/bin/env python3\nimport sys,os,subprocess\n"
            f"BIN={BIN!r}\nm=sys.argv[-1]\n"
            "e=dict(os.environ, QADVANCE='6')\n"
            "if m in ('allmoves','qrule','qrulelabels','buildid'):\n"
            "    r=subprocess.run([BIN,'--quarter',m],"
            "input=(sys.stdin.read() if m=='qrule' else None),"
            "capture_output=True,text=True,env=e)\n"
            "    sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)\n"
            "    sys.exit(r.returncode)\n"
            f"sys.stdout.write({body!r})\n")
        return path

    pgn_case("NOMOVE with Black to act", True,
             adv_stub("p_blk.py", f"GAME -2 {_lfen}\nM {_act}\nNOMOVE\nEND\n"),
             _lfen, ("--allow-nomate", "--keep-env"),
         because="[E:72ba03]")
    pgn_case("false NOMOVE at a live root", True,
             pgn_stub("p_false.py", neg_head + "\nNOMOVE\nEND\n"),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1", ("--allow-nomate",),
         because="[E:5dc9e1]")

    # --- the remaining classes Review 9 named -------------------------------
    print("validator cases (sample and length binding):")
    # a game relabelled: the record is real, the announced length is not
    def relabel(text):
        out = []
        for ln in text.split("\n"):
            if ln.startswith("GAME ") and " 8/" in ln:
                a = ln.split()
                if a[1].lstrip("-").isdigit() and int(a[1]) > 2:
                    a[1] = str(int(a[1]) - 1)
                    ln = " ".join(a)
            out.append(ln)
        return "\n".join(out)
    case("game relabelled shorter than its value", True, "krk_validate.py",
         stub("v_len.py", full, relabel(out), err, amap), "--quarter",
         because="[E:eb17d7]")
    # the ranked half missing a root that is strictly above the sampler's cut
    def drop_a_ranked_game(text):
        blocks, cur = [], []
        for ln in text.split("\n"):
            if ln.startswith("GAME ") and cur:
                blocks.append(cur); cur = [ln]
            else:
                cur.append(ln)
        if cur:
            blocks.append(cur)
        best = max(range(len(blocks)),
                   key=lambda i: int(blocks[i][0].split()[1])
                   if blocks[i][0].startswith("GAME ") else -1)
        del blocks[best]
        return "\n".join("\n".join(b) for b in blocks)
    case("longest ranked game omitted", True, "krk_validate.py",
         stub("v_rank.py", full, drop_a_ranked_game(out), err, amap), "--quarter",
         because="324cc3")

    print("PGN cases (no-action grammar and defence):")
    real_nomate = must(sh([BIN, "--quarter", "--depth=7", "--cut=7", "game"],
                          input="8/8/8/8/8/8/7k/KR6 w - - 0 1\n",
                          env=dict(os.environ, QADVANCE="6")), "no-mate game").stdout
    # the child must run the SAME configuration the record came from, or the
    # wrapper's probe rightly calls the no-action claim false
    nm = os.path.join(WORK, "p_nm.py")
    open(nm, "w").write(
        "#!/usr/bin/env python3\nimport sys,os,subprocess\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        "e=dict(os.environ, QADVANCE='6')\n"
        "if m in ('allmoves','qrule','qrulelabels','buildid'):\n"
        "    r=subprocess.run([BIN,'--quarter',m],"
        "input=(sys.stdin.read() if m=='qrule' else None),"
        "capture_output=True,text=True,env=e)\n"
        "    sys.stdout.write(r.stdout)\n"
        "    sys.stderr.write(r.stderr)\n"
        "    sys.exit(r.returncode)\n"
        f"else:\n    sys.stdout.write({real_nomate!r})\n")
    pgn_case("genuine no-mate record accepted", False, nm,
             "8/8/8/8/8/8/7k/KR6 w - - 0 1", ("--allow-nomate", "--keep-env"))
    # the no-action token smuggled into the line rather than the action field
    # On a GENUINE bad root, so the bad-root guard passes and the probe guard is
    # the one that fires — one mutation per fixture.  (Codex review 17, P1-2.)
    inj = os.path.join(WORK, "p_inj.py")
    open(inj, "w").write(
        "#!/usr/bin/env python3\nimport sys,os,subprocess\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        "e=dict(os.environ, QWAITSEL='strict')\n"
        "if m in ('allmoves','qrulelabels','buildid'):\n"
        "    r=subprocess.run([BIN,'--quarter',m],capture_output=True,text=True,env=e)\n"
        "    sys.stdout.write(r.stdout)\n    sys.stderr.write(r.stderr)\n"
        "    sys.exit(r.returncode)\n"
        "if m=='qrule':\n"
        "    r=subprocess.run([BIN,'--quarter','qrule'],input=sys.stdin.read(),"
        "capture_output=True,text=True,env=e)\n"
        "    sys.stderr.write(r.stderr)\n"
        "    if r.returncode: sys.exit(r.returncode)\n"
        "    sys.stdout.write(r.stdout.replace('  ','  NO MOVE ',1))\n"
        "    sys.exit(0)\n"
        "if True:\n"
        "    sys.stdout.write('GAME -2 8/8/8/8/8/8/1R6/k1K5 w - - 0 1\\nNOMOVE\\nEND\\n')\n")
    pgn_case("no-action token injected into the line", True, inj,
             "8/8/8/8/8/8/1R6/k1K5 w - - 0 1", ("--allow-nomate", "--keep-env"),
         because="22ea39")

    # --- Review 10 boundaries -------------------------------------------------
    def _dup_action(idx, genuine):
        """A DIFFERENT legal action for the same root, as `uci`."""
        wk, wr, bk = idx // 4096, (idx // 64) % 64, idx % 64
        for nk, nr in G.white_moves(wk, wr, bk):
            frm, to = ((G.name_of(wk), G.name_of(nk)) if nk != wk
                       else (G.name_of(wr), G.name_of(nr)))
            if frm + to != genuine:
                return frm + to
        raise AssertionError("no alternative legal action at this root")

    print("graph cases (exact action-record grammar):")
    genuine_map = amap
    ml = [l for l in genuine_map.split("\n") if l.strip()]
    i0 = int(ml[0].split()[0])
    free = next(G.name_of(sq) for sq in range(64)
                if sq not in (i0 // 4096, (i0 // 64) % 64, i0 % 64))
    # Each case names the graph guard it must trip.  These used to assert only
    # `bool(problems)`, so disabling the malformed-record guard left the
    # coverage guard firing and the case still passed.  (Codex review 20, P1-2.)
    for label, text, want in (
        ("trailing junk on an action", "\n".join([ml[0] + "XX"] + ml[1:]),
         "654add"),
        # genuinely CONTRADICTORY and genuinely LEGAL: a different legal action
        # for the same root.  The former fixture changed the destination to a
        # fixed square, which made the record ILLEGAL, so the legality guard
        # fired first and the duplicate guard was never reached - the case
        # passed on `bool(problems)` for the wrong reason.
        ("duplicate contradictory record",
         "\n".join([f"{i0} {_dup_action(i0, ml[0].split()[1])}"] + ml),
         "a15a6e"),
        ("source square holds neither piece",
         "\n".join([f"{i0} {free}{ml[0].split()[1][2:4]}"] + ml[1:]),
         "7ad733"),
    ):
        path = os.path.join(WORK, "g_" + label.replace(" ", "_") + ".py")
        open(path, "w").write("#!/usr/bin/env python3\nimport sys\n"
                              "sys.stdout.write(%r)\n" % text)
        _, probs = G.load_action_map(PY + " " + path, [])
        got = {m for p2 in probs for m in re.findall(r"\[E:([0-9a-f]{6})\]", p2)}
        # the SAME complete-set assertion the wrapper cases make: these bypassed
        # `_case` entirely, so two fixtures emitted the coverage code alongside
        # their own and passed without declaring it.  (Codex review 22, P1-2.)
        # The SAME two-sided comparison the wrapper cases make.  Review 25's
        # brief said these already did; they did not — this loop computed only
        # undeclared extras, so a declared co-fire that stopped firing passed.
        # (Codex review 26, P1-2.)
        required = {want} | set(ALSO.get(label, ()))
        relevant = (got & EXPECTED_CODES) - CO_FIRE
        undeclared = ([f"+{c}" for c in sorted(relevant - required)]
                      + [f"-{c}" for c in sorted(required - relevant)])
        OBSERVED_CASE_CODES.update(required & relevant)
        ok = want in got and not undeclared
        RESULTS.append((ok, label, "rejected" if ok else "accepted"))
        print(f"  {'PASS' if ok else 'FAIL'}  {label}: "
              + (f"rejected by {want}" if ok
                 else (f"observed code set wrong: {undeclared}" if want in got
                       else f"NOT rejected by {want} (codes: {sorted(got) or 'none'})")))

    print("graph case (explicit no-action records):")
    # Counts read from the binary's OWN report for the same configuration, not
    # frozen here.  Frozen constants pinned this case to the method as it stood
    # before Daniel's rulings of 2026-08-29, and it then asserted 4956 == 4944.
    na_full = must(sh([BIN, "--daniel", "--no-entry4", "full"]),
                   "--daniel --no-entry4 full").stdout
    m_na = re.search(r"mated=(\d+) ", na_full)
    m_nm = re.search(r"failures: no-move=(\d+)", na_full)
    want_mated = int(m_na.group(1)) if m_na else None
    want_nomove = int(m_nm.group(1)) if m_nm else None
    na_map, na_probs = G.load_action_map(BIN, ["--daniel", "--no-entry4"])
    n_none = sum(1 for v in na_map.values() if v is None)
    ok = not na_probs and want_nomove is not None and n_none == want_nomove
    RESULTS.append((ok, "NONE rows parsed as no-action", f"{n_none} none rows"))
    print(f"  {'PASS' if ok else 'FAIL'}  NONE rows parsed as no-action: "
          f"{n_none} no-action records, {len(na_probs)} problems "
          f"(binary: {want_nomove} with no move)")
    na_v, na_bad = G.values(na_map)
    ok = (want_mated is not None and len(na_v) == want_mated
          and len(na_bad) == want_nomove)
    RESULTS.append((ok, "no-action roots reported unwon", f"{len(na_bad)} bad"))
    print(f"  {'PASS' if ok else 'FAIL'}  no-action roots reported unwon: "
          f"{len(na_v)} valued, {len(na_bad)} bad "
          f"(binary: {want_mated} mated, {want_nomove} with no move)")

    print("PGN cases (negative records bound to the graph):")
    # a forged no-action claim at a root the graph proves winning
    forge = os.path.join(WORK, "p_forge.py")
    open(forge, "w").write(
        "#!/usr/bin/env python3\nimport sys,os,subprocess,re\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        + proxy_body("--quarter", ("allmoves", "qrulelabels", "buildid")) +
        "if m=='qrule':\n"
        "    rr=subprocess.run([BIN,'--quarter','qrule'],input=sys.stdin.read(),"
        "capture_output=True,text=True)\n"
        "    sys.stderr.write(rr.stderr)\n"
        "    if rr.returncode: sys.exit(rr.returncode)\n"
        "    t=rr.stdout\n"
        "    out=[]\n"
        "    for ln in t.split(chr(10)):\n"
        "        mm=re.match(r'^(.*?)\\s{2,}([KR][a-h][1-8][a-h][1-8])\\s+(.*)$',ln)\n"
        "        if mm: ln='%s  %-10s %s'%(mm.group(1),'NO MOVE',mm.group(3))\n"
        "        out.append(ln)\n"
        "    sys.stdout.write(chr(10).join(out))\n"
        "else:\n"
        "    sys.stdout.write('GAME -2 8/8/8/8/8/8/k7/1RK5 w - - 0 1\\nNOMOVE\\nEND\\n')\n")
    pgn_case("forged no-action at a winning root", True, forge,
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1", ("--allow-nomate",),
         because="[E:5dc9e1]")

    # ------------------------------------------------------------------
    # The environment predicate, on the PYTHON side.  (Codex review 19, P2-6.)
    # tests/modes.rs regresses the Rust cleaner; these two probe the shared
    # predicate the validator, PGN wrapper and this harness all use, in both
    # directions: an unrelated key whose NAME merely starts with Q must
    # survive, and a genuine control in the spelling a case-insensitive OS
    # hands back must still be seen as a control.
    # ------------------------------------------------------------------
    # Every producer-derived value quoted into a guard message must be defused.
    # The review-19 fix was applied with a regex over string literals, which
    # only reached the FIRST literal of each multi-line f-string; three
    # continuation literals kept interpolating child text raw, including the
    # PGN probe's own stdout.  This walks the AST instead, so a message split
    # across lines is covered, and it fails on a bare interpolation rather than
    # trusting that the sweep was complete.
    # Codes are 24 bits, and two guards sharing one is exactly the defect
    # review 19 reported.  Three properties, checked rather than assumed:
    # unique within a file; a code shared ACROSS files must denote the same
    # check (the replay guards are implemented in both wrappers, and silent
    # divergence between the two copies is the real risk); and no literal code
    # may collide with a code G.rowcode() can derive from the constant tables.
    # a duplicate case key in ALSO is silently dropped by the dict literal, so
    # a declaration can vanish without trace  (Codex review 24, P1-2)
    dup_keys = _also_duplicate_keys()
    RESULTS.append((not dup_keys, "ALSO has no duplicate case keys",
                    "clean" if not dup_keys else f"{len(dup_keys)} duplicated"))
    print(f"  {'PASS' if not dup_keys else 'FAIL'}  ALSO declares each case once"
          + ("" if not dup_keys else f": {dup_keys}"))

    print("guard messages defuse producer text:")
    import ast as _ast
    bare = []
    for rel in ("tools/krk_validate.py", "tools/krk_pgn.py", "tools/krk_graph.py"):
        tree = _ast.parse(open(os.path.join(ROOT, rel)).read())
        for node in _ast.walk(tree):
            if not isinstance(node, _ast.Call):
                continue
            f = node.func
            hit = ((isinstance(f, _ast.Attribute) and f.attr == "append"
                    and isinstance(f.value, _ast.Name)
                    and f.value.id in ("problems", "stream"))
                   or (isinstance(f, _ast.Name) and f.id == "die")
                   or (isinstance(f, _ast.Attribute) and f.attr == "exit"
                       and isinstance(f.value, _ast.Name) and f.value.id == "sys"))
            if not hit:
                continue
            for a in node.args:
                for sub in _ast.walk(a):
                    if not isinstance(sub, _ast.JoinedStr):
                        continue
                    for v in sub.values:
                        if not isinstance(v, _ast.FormattedValue):
                            continue
                        e = v.value
                        if (isinstance(e, _ast.Call) and isinstance(e.func, _ast.Name)
                                and e.func.id in ("q", "own")):
                            if v.format_spec is not None:
                                bare.append(f"{rel}:{e.lineno} q() under a format "
                                            f"spec: {{{_ast.unparse(e)}:...}}")
                            continue
                        # a value with a format spec is numeric - `q()` returns
                        # a string and `{q(x):.4f}` raises ValueError, which is
                        # exactly what the review-19 sweep did to three guards.
                        # Such values cannot carry a code, so they are exempt
                        # AND must not be wrapped.  (Codex review 20, P1-2.)
                        if v.format_spec is not None:
                            continue
                        bare.append(f"{rel}:{e.lineno} {{{_ast.unparse(e)}}}")
            # Alternate formatting escapes an f-string-only sweep entirely: a
            # guard rewritten as `"...%s" % child_text` or `"...".format(...)`
            # passed every check while interpolating raw producer text.
            # (Codex review 21, P2-1.)
            for a in node.args:
                for sub in _ast.walk(a):
                    if isinstance(sub, _ast.BinOp) and isinstance(sub.op, _ast.Mod) \
                            and not all(isinstance(x, _ast.Call)
                                        and isinstance(x.func, _ast.Name)
                                        and x.func.id in ("q", "own", "len")
                                        for x in (sub.right.elts
                                                  if isinstance(sub.right, _ast.Tuple)
                                                  else [sub.right])) \
                            and isinstance(sub.left, _ast.Constant) \
                            and isinstance(sub.left.value, str) \
                            and "[E:" in sub.left.value:
                        bare.append(f"{rel}:{sub.lineno} percent-formatted guard "
                                    f"message: {_ast.unparse(sub)[:60]}")
                    if isinstance(sub, _ast.Call) and isinstance(sub.func, _ast.Attribute) \
                            and sub.func.attr == "format" \
                            and isinstance(sub.func.value, _ast.Constant) \
                            and isinstance(sub.func.value.value, str) \
                            and "[E:" in sub.func.value.value:
                        bare.append(f"{rel}:{sub.lineno} .format() guard message: "
                                    f"{_ast.unparse(sub)[:60]}")
    # PRECOMPUTED messages: a raw message built into a variable and appended
    # later is invisible to a sink-local sweep.  Any assignment whose value is
    # a guard-coded string built by %-formatting, .format() or concatenation is
    # a fault wherever it sits.  (Codex review 22, P1-2.)
    for rel in ("tools/krk_validate.py", "tools/krk_pgn.py", "tools/krk_graph.py"):
        tree = _ast.parse(open(os.path.join(ROOT, rel)).read())
        for node in _ast.walk(tree):
            if not isinstance(node, (_ast.Assign, _ast.AugAssign)):
                continue
            v = node.value
            coded = False
            for sub in _ast.walk(v):
                if isinstance(sub, _ast.Constant) and isinstance(sub.value, str) \
                        and "[E:" in sub.value:
                    coded = True
            if not coded:
                continue
            if isinstance(v, _ast.BinOp) and isinstance(v.op, (_ast.Mod, _ast.Add)):
                bare.append(f"{rel}:{node.lineno} precomputed guard message: "
                            f"{_ast.unparse(v)[:60]}")
            elif isinstance(v, _ast.Call) and isinstance(v.func, _ast.Attribute) \
                    and v.func.attr in ("format", "join"):
                bare.append(f"{rel}:{node.lineno} precomputed guard message: "
                            f"{_ast.unparse(v)[:60]}")

    ok = not bare
    RESULTS.append((ok, "guard messages defuse producer text",
                    "clean" if ok else f"{len(bare)} bare"))
    print(f"  {'PASS' if ok else 'FAIL'}  every interpolation in a guard message is q()-defused"
          + ("" if ok else ": " + ", ".join(bare[:6])))

    print("environment predicate (shared, case-normalised):")
    ok = True
    if G.is_control("QUIET_HOURS"):
        print("FAIL  QUIET_HOURS treated as a control by the shared predicate")
        ok = False
    if G.controls_in({"QUIET_HOURS": "1", "PATH": "/bin"}):
        print("FAIL  an unrelated Q-shaped key was reported as a control")
        ok = False
    if not G.is_control("qescort"):
        print("FAIL  mixed-case qescort not recognised as a control")
        ok = False
    if G.controls_in({"qEsCoRt": "6"}) != ["qEsCoRt"]:
        print("FAIL  mixed-case control not reported by controls_in")
        ok = False
    if "qEsCoRt" in G.strip_controls({"qEsCoRt": "6", "QUIET_HOURS": "1"}):
        print("FAIL  mixed-case control survived strip_controls")
        ok = False
    if "QUIET_HOURS" not in G.strip_controls({"qEsCoRt": "6", "QUIET_HOURS": "1"}):
        print("FAIL  unrelated key dropped by strip_controls")
        ok = False
    RESULTS.append((ok, "environment predicate, both directions",
                    "correct" if ok else "wrong"))
    if ok:
        print("  PASS  QUIET_HOURS survives; qescort in any case is a control")

    # The ledger's published counts must be RECOVERABLE from its rows.  The
    # previous version's "15 entries over 13 rows" counted one claim twice and
    # left another inside a bundled row, so the total was not derivable from
    # the records it advertised.  (Codex review 20, P1-4.)
    # Every semantic-relation pattern in the validator must MATCH the shipped
    # report of at least one method.  A rename moved the shrink row's wording
    # and left its relation pattern behind; `if m:` then skipped in silence and
    # the check was dead against current output for a whole review cycle.
    # (Codex review 21, P1-1.)
    # A guard has run only if it emitted a STRUCTURED rejection record.  Three
    # interpreter failure classes each echo the offending source line, so a
    # guard's own literal on that line used to satisfy the oracle: a runtime
    # traceback (found in review 20), a SyntaxError (no banner at all), and an
    # ImportError.  Probe all three on both wrapper paths.
    # (Codex review 21, P1-2.)
    # Every published game must carry the CURRENT verified source id.  Review
    # 20 said "all 41 artifacts regenerated"; the true inventory is 47, and
    # nine carried no source identity at all.  One tool now enumerates every
    # block in every publication file and this check runs it.
    # (Codex review 21, P2-2.)
    print("published games all carry the verified source id:")
    rr = sh([PY, os.path.join(ROOT, "tools", "regen_published_games.py"), "--check"])
    tail = [l for l in rr.stdout.strip().split("\n") if "published games" in l]
    # assert the COUNT and the zero, not merely exit zero and some summary
    m_pub = re.search(r"^(\d+) published games, (\d+) stale", tail[0]) if tail else None
    # the expected total is the publication tool's own EXPECT_GAMES, not a
    # second copy of it here: the corpus shrank to 54 when three games moved
    # into docs/archive/ with the provenance sections, and a duplicated
    # constant would have had to be found twice
    _rg_src = open(os.path.join(TOOLS, "regen_published_games.py")).read()
    _want_games = int(re.search(r"^EXPECT_GAMES = (\d+)", _rg_src, re.M).group(1))
    ok = (rr.returncode == 0 and m_pub is not None
          and int(m_pub.group(1)) == _want_games and int(m_pub.group(2)) == 0)
    RESULTS.append((ok, "published games carry the verified source id",
                    "clean" if ok else "stale"))
    print(f"  {'PASS' if ok else 'FAIL'}  {tail[0] if tail else rr.stdout.strip()[:120]}")

    print("interpreter failures are never a rejection:")
    probes, statuses = [], []
    for label, body, expect_no_codes in (
        ("syntax error echoing a guard code",
         'x = "[E:6468a5]" (\n', True),
        ("import error echoing a guard code",
         'import no_such_module_xyz  # [E:6468a5]\n', True),
        ("runtime exception echoing a guard code",
         'raise ValueError("[E:6468a5]")\n', True),
        # a wrapper that emits a NORMAL structured diagnostic and then dies
        # abnormally: the diagnostic is real, the process is not.  A REAL
        # abort, not an arithmetic stand-in — the previous fixture computed
        # `3221226505 % 256 or 134`, which is 9, so it exercised an ordinary
        # status on both hosts and a crashed() mutant recognising only status 9
        # passed it.  os.abort() raises SIGABRT, which the parent reports as
        # -6 on POSIX and as an abort status on Windows.
        # (Codex review 23, P2-3.)
        ("a real abort after a structured diagnostic",
         'import sys, os\n'
         'sys.stderr.write("krk_validate.py: [E:6468a5] a normal diagnostic\\n")\n'
         'sys.stderr.flush()\n'
         'os.abort()\n',
         # the diagnostic here is GENUINE; what disqualifies it is that the
         # process then died abnormally, so only `crashed()` must fire
         False),
        # and a separate ORDINARY nonstandard status, which is a different
        # channel and must not be presented as the abort case
        ("an ordinary nonstandard exit status",
         'import sys\n'
         'sys.stderr.write("krk_validate.py: [E:6468a5] a normal diagnostic\\n")\n'
         'sys.exit(9)\n',
         False),
    ):
        path = os.path.join(WORK, "crash_" + str(abs(hash(label))) + ".py")
        open(path, "w").write(body)
        rr = sh([PY, path])
        bad = []
        if not crashed(rr):
            bad.append(f"crashed() said no (status {rr.returncode})")
        statuses.append(f"{label.split()[0]}={rr.returncode}")
        if expect_no_codes and wrapper_codes(rr):
            bad.append(f"oracle read codes {sorted(wrapper_codes(rr))}")
        probes.append((label, bad))
    ok = all(not bad for _, bad in probes)
    RESULTS.append((ok, "interpreter failures are never a rejection",
                    "clean" if ok else "leaked"))
    print(f"  {'PASS' if ok else 'FAIL'}  {len(probes)} abnormal-termination classes, "
          f"observed statuses {' '.join(statuses)}"
          + ("" if ok else ": " + "; ".join(f"{l}: {', '.join(b)}"
                                            for l, b in probes if b)))

    # The probes above call `crashed()` DIRECTLY, so a mutant that removed the
    # crash rejection from `_case()` or `pgn_case()` left them green while the
    # wrapper-facing paths went blind.  Drive a real abort through BOTH case
    # paths.  (Codex review 24, P2-3.)
    # A real abort of the WRAPPER, driven through the ONE decision both case
    # paths now use.  The earlier fixture aborted the CHILD, whose stderr the
    # wrapper correctly prefixes, so the code never reached the oracle and the
    # crash branch was never exercised — both mutants passed.
    # (Codex review 24, P2-3.)
    # A real abort of the WRAPPER, driven through BOTH consumer paths — not
    # through the shared helper directly, which a call-site mutant bypasses.
    # (Codex review 25, P2-3.)
    print("a real abort is refused by both consumer paths:")
    abort_body = ("#!/usr/bin/env python3\nimport sys, os\n"
                  "sys.stderr.write('krk_validate.py: [E:6468a5] a normal "
                  "diagnostic\\n')\nsys.stderr.flush()\nos.abort()\n")
    for label, run in (
        ("under the validator",
         lambda: case("abort probe (validator)", True, "krk_validate.py",
                      os.path.join(WORK, "unused_stub.py"), "--quarter",
                      because="6468a5")),
        ("under the PGN wrapper",
         lambda: pgn_case("abort probe (PGN wrapper)", True,
                          os.path.join(WORK, "unused_stub.py"),
                          "8/8/8/8/8/8/k7/1RK5 w - - 0 1", because="6468a5")),
    ):
        before = len(RESULTS)
        globals()["ABORT_WRAPPER"] = abort_body
        globals()["FORCE_SELECT"] = True
        globals()["QUIET_PROBE"] = True
        try:
            run()
        finally:
            globals()["ABORT_WRAPPER"] = None
            globals()["FORCE_SELECT"] = False
            globals()["QUIET_PROBE"] = False
        inner = RESULTS[before:]
        del RESULTS[before:]
        refused = bool(inner) and not inner[0][0]
        RESULTS.append((refused, f"a real abort is refused {label}",
                        "refused" if refused else "ACCEPTED"))
        print(f"  {'PASS' if refused else 'FAIL'}  {label}: "
              + ("the consumer refused a crash as a guard result"
                 if refused else "the consumer ACCEPTED a crash as guard 6468a5"))

    print("validator relation patterns are live against the shipped reports:")
    import ast as _a2
    vsrc2 = open(os.path.join(ROOT, "tools/krk_validate.py")).read()
    reports = {}
    for meth in ("--quarter", "--daniel"):
        reports[meth] = must(sh([BIN, meth, "--depth=7", "--cut=7", "full"]),
                             f"{meth} full").stdout
    dead = []
    n_sites = n_literal = dynamic = 0
    for node in _a2.walk(_a2.parse(vsrc2)):
        if not isinstance(node, _a2.Assign):
            continue
        v = node.value
        if not (isinstance(v, _a2.Call) and isinstance(v.func, _a2.Attribute)
                and v.func.attr == "search"):
            continue
        if not (len(v.args) >= 2 and isinstance(v.args[1], _a2.Name)
                and v.args[1].id == "full"):
            continue
        n_sites += 1
        try:
            pat = _a2.literal_eval(v.args[0])
        except Exception:
            # a pattern built at runtime cannot be checked this way; COUNT it
            # rather than skipping in silence while printing "every one"
            dynamic += 1
            continue
        n_literal += 1
        if not any(re.search(pat, r) for r in reports.values()):
            dead.append(f"krk_validate.py:{node.lineno} matches neither shipped report")
    ok = not dead
    RESULTS.append((ok, "validator relation patterns are live",
                    "clean" if ok else f"{len(dead)} dead"))
    print(f"  {'PASS' if ok else 'FAIL'}  {n_literal} of {n_sites} `re.search(..., full)` "
          f"patterns are literal and match a shipped report; {dynamic} are built at "
          f"runtime and are NOT checked here"
          + ("" if ok else ": " + "; ".join(dead[:4])))

    # The provenance ledger and the operative-label gate were archived on
    # 2026-09-06.  They policed WHOSE rule each one was - Daniel's own
    # comprehension check, now finished.  With no ledger the gate has no
    # verdicts to compare and would pass trivially, which is worse than not
    # having it.  Three cases went with them.

    print("PGN wrapper input contract:")
    contract = [
        ("not a FEN at all",                 "not a fen",                      "ec77c3", {}),
        ("a FEN with no kings",              "8/8/8/8/8/8/8/8 w - - 0 1",      "223cf0", {}),
        ("not a KRK material split",         "7k/8/8/8/8/8/8/KQ6 w - - 0 1",   "464ce6", {}),
        ("Black to move",                    "8/8/8/8/8/8/k7/1RK5 b - - 0 1",  "0c046b", {}),
        ("a nonzero halfmove clock",         "8/8/8/8/8/8/k7/1RK5 w - - 3 1",  "941fd4", {}),
        ("a non-plain move-number field",    "8/8/8/8/8/8/k7/1RK5 w - - 0 7",  "2bbd05", {}),
        ("an experiment variable, no --keep-env",
                                             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",  "cb185e",
         {"QORD": "danielonly"}),
    ]
    for label, fen, code, envv in contract:
        rr = sh([PY, os.path.join(TOOLS, "krk_pgn.py"), "--quarter"], input=fen + "\n",
                env=dict(os.environ, PYTHONPATH=TOOLS, **envv))
        seen = wrapper_codes(rr)
        ok = rr.returncode != 0 and not crashed(rr) and code in seen
        if code in seen:
            OBSERVED_CASE_CODES.add(code)   # a direct case observes too
        RESULTS.append((ok, f"input contract: {label}",
                        "rejected" if ok else "wrong"))
        print(f"  {'PASS' if ok else 'FAIL'}  {label}: "
              + (f"rejected by {code}" if ok
                 else f"exit {rr.returncode}, codes {sorted(seen) or 'none'}"))

    # naming no method, and naming two, on both wrappers
    for tool, code in (("krk_pgn.py", "22ff4e"), ("krk_validate.py", "f73184")):
        for label, argv in (("no method named", []),
                            ("both methods named", ["--quarter", "--daniel"])):
            rr = sh([PY, os.path.join(TOOLS, tool), *argv],
                    input="8/8/8/8/8/8/k7/1RK5 w - - 0 1\n",
                    env=dict(os.environ, PYTHONPATH=TOOLS))
            seen = wrapper_codes(rr)
            ok = rr.returncode != 0 and not crashed(rr) and code in seen
            if code in seen:
                OBSERVED_CASE_CODES.add(code)
            RESULTS.append((ok, f"{tool}: {label}", "rejected" if ok else "wrong"))
            print(f"  {'PASS' if ok else 'FAIL'}  {tool}, {label}: "
                  + (f"rejected by {code}" if ok
                     else f"exit {rr.returncode}, codes {sorted(seen) or 'none'}"))

    # Every OPERATIVE label must agree with the ledger.  The ledger was correct
    # while the shipped report, two source comments and six document lines still
    # published the old verdict — a canonical record nothing is derived from is
    # a document, not a control.  (Codex review 22, P1-1.)
    # The guard manifest's SCHEMA, against committed mutants.  Three weakenings
    # — a row with no origin, a second coverage header, a second call-site
    # signature — produced zero faults, and a dump preserved them.
    # (Codex review 29, P2-2.)
    mfx = manifest_fixture_faults()
    mbad = [f"{name}: {n} fault(s), wanted {'>=1' if must else '0'}"
            for name, must, n in mfx if (n > 0) != must]
    ok = not mbad
    RESULTS.append((ok, "the guard-manifest schema is enforced",
                    "clean" if ok else f"{len(mbad)} fixture(s) wrong"))
    print(f"  {'PASS' if ok else 'FAIL'}  {len(mfx)} committed manifest fixtures "
          f"({sum(1 for _, m, _ in mfx if m)} must fault, "
          f"{sum(1 for _, m, _ in mfx if not m)} must not)"
          + ("" if ok else ": " + "; ".join(mbad[:4])))

    # The publisher both golden writes and the publication now go through,
    # against injected failures at every stage.  (Codex review 29, P2-2, P2-3.)
    print("the publisher is one recoverable transaction:")
    pbad = publisher_fixture_faults(WORK)
    ok = not pbad
    RESULTS.append((ok, "the publisher recovers from a failure at any stage",
                    "clean" if ok else f"{len(pbad)} scenario(s) wrong"))
    print(f"  {'PASS' if ok else 'FAIL'}  14 injected failures across stage, "
          f"backup, forward, rollback and journal"
          + ("" if ok else ": " + "; ".join(pbad[:4])))

    # PUBLICATION IDENTITY and the fence parser, against committed mutants.
    # (Codex review 29, P2-5 and P2-6.)
    print("publication identity is bound to placement, label and fence:")
    ibad = publication_identity_faults()
    ok = not ibad
    RESULTS.append((ok, "publication identity detects its mutants",
                    "clean" if ok else f"{len(ibad)} mutant(s) missed"))
    print(f"  {'PASS' if ok else 'FAIL'}  24 committed publication mutants: "
          f"placement, heading level, heading tail, Event label, four fence "
          f"forms, three retaggings, deletion, a new document, and eight "
          f"inventory shapes"
          + ("" if ok else ": " + "; ".join(ibad[:4])))

    print("binding rule, part 1 — forbidden-language check:")
    # Two bugs made this false-green in review 11: it used `git ls-files`, which
    # lists only TRACKED files — so a brand-new brief, the file most likely to
    # contain a fresh violation, was skipped — and it ignored git's exit code,
    # so a failing git reported zero hits.  Walk the working tree directly and
    # fail on any error.  (Codex review 12, P1-7.)
    import glob
    files = sorted({f for pat in LANGUAGE_PATTERNS
                    for f in glob.glob(os.path.join(ROOT, pat))})
    if not files:
        RESULTS.append((False, "forbidden-language check found files", "no files matched"))
        print("  FAIL  forbidden-language check found no files to check")
        files = []
    hits = []
    for f in files:
        with open(f) as fh:
            body = fh.read()
        # the pattern is assembled so this line does not match itself
        pat = r"(?i)\b(?:h" + "is|h" + r"im)\b"
        hits += [(os.path.relpath(f, ROOT), m) for m in re.findall(pat, body)]
    ok = bool(files) and not hits
    RESULTS.append((ok, "no ambiguous possessive in authored files", f"{len(hits)} hits"))
    print(f"  {'PASS' if ok else 'FAIL'}  no ambiguous possessive in authored files: "
          f"{len(hits)} hit(s) over {len(files)} file(s)"
          + (f" — {sorted({h[0] for h in hits})}" if hits else ""))

    # The check above is ONLY the forbidden-possessive rule.  Calling it "the
    # binding-rule sweep" and reporting it as a clean pass over 29 files
    # implied the complete-PGN rule was checked too; it was not, and two
    # publications shipped bare move notation in prose.  (Codex review 20, P2.)
    print("the three methods stay separate (Daniel, 2026-09-30):")
    # Check the real Rust dependency graph.  Then inject every forbidden direct
    # method-to-method dependency once: if any mutation passes, this guard has
    # become silently inert and the result must be red.
    cross_faults = method_boundary_faults()
    mutations = [
        ("src/half.rs", "\nuse crate::quarter::quarter;\n"),
        ("src/quarter.rs", "\nuse crate::half::composed;\n"),
        ("src/bin/kqk_daniel.rs",
         "\nuse krk_and_kqk::quarter::quarter;\n"),
        ("src/bin/kqk_daniel.rs",
         "\nuse krk_and_kqk as method_crate;\n"),
    ]
    for rel, injected in mutations:
        path = os.path.join(ROOT, rel)
        with open(path, encoding="utf-8") as fh:
            changed = fh.read() + injected
        if not method_boundary_faults({rel: changed}):
            cross_faults.append(f"guard missed injected dependency in {rel}")
    ok = not cross_faults
    RESULTS.append((ok, "the three methods name none of each other",
                    "clean" if ok else f"{len(cross_faults)} fault(s)"))
    print(f"  {'PASS' if ok else 'FAIL'}  "
          f"{len(METHOD_COMPONENTS)} guarded components; shared dependencies only"
          + ("" if ok else ": " + "; ".join(cross_faults[:4])))

    print("binding rule, part 2 — no move notation outside a complete PGN:")
    # The first version recognised only NUMBERED SAN and exempted any fenced or
    # indented text without checking it was a game, so two bare unnumbered SAN
    # tokens sat outside any PGN and arbitrary fenced text was a free pass.
    # Exempt a block only when it PARSES as a complete game, and scan for
    # unnumbered SAN too.  (Codex review 21, P2-3.)
    docs = sorted({f for pat in DOC_PATTERNS
                   for f in glob.glob(os.path.join(ROOT, pat))})

    import logging as _lg
    _lg.getLogger("chess.pgn").setLevel(_lg.CRITICAL)

    def _is_game(chunk):
        """A block is exempt only if it is exactly ONE COMPLETE published game.

        Requiring only parsed Event/FEN headers exempted a minimal ongoing
        one-action record, and exempted a valid first record followed by
        trailing bare notation — hiding the trailing material entirely.  Exempt
        a block only when it is a whole artifact: one record, whitespace-only
        EOF, a terminal result, and the provenance a published game carries.
        (Codex review 22, P2-3.)

        python-chess logs a warning for a non-game block, which is expected
        here and would otherwise drown the check's own verdict.
        """
        return positive_artifact_fault(chunk, expect_records=1,
                                       provenance=False) is None

    loose = []
    for f in docs:
        loose += [f"{os.path.relpath(f, ROOT)}:~{ln} {tok!r}"
                  for ln, tok in notation_hits(open(f).read(), _is_game)]
    ok = bool(docs) and not loose
    RESULTS.append((ok, "no move notation outside a complete PGN",
                    f"{len(loose)} loose"))
    print(f"  {'PASS' if ok else 'FAIL'}  no move notation outside a parsed game: "
          f"{len(loose)} hit(s) over {len(docs)} file(s)"
          + ("" if ok else " — " + "; ".join(loose[:6])))

    # …and the same expressions against committed lexical fixtures.  The check
    # above scans documents that contain no violation, so it proves the scan
    # RAN; deleting the coordinate expression outright left it green.
    # (Codex review 29, P2-4.)
    nfx = notation_fixture_faults()
    nbad = [f"{name}: {n} hit(s), wanted {'>=1' if must else '0'}"
            for name, must, n in nfx if (n > 0) != must]
    ok = not nbad
    RESULTS.append((ok, "the notation gate discriminates",
                    "clean" if ok else f"{len(nbad)} fixture(s) wrong"))
    print(f"  {'PASS' if ok else 'FAIL'}  {len(nfx)} committed notation fixtures "
          f"({sum(1 for _, m, _ in nfx if m)} must hit, "
          f"{sum(1 for _, m, _ in nfx if not m)} must not)"
          + ("" if ok else ": " + "; ".join(nbad[:4])))

    print("PGN cases (label whitelist from a failed child):")
    # SINGLE-MUTATION fixtures, one per condition.  The old fixture moved both
    # the exit status AND stderr and matched a generic phrase, so removing
    # either arm of the wrapper's guard still rejected for the same reason and
    # neither condition was independently bound.  (Codex review 19, P1-2.)
    # The wrapper now gives the two conditions distinct codes, and each fixture
    # below moves exactly one of them.
    def faillabels(name, body):
        path = os.path.join(WORK, name)
        open(path, "w").write(
            "#!/usr/bin/env python3\nimport sys,subprocess\n"
            f"BIN={BIN!r}\n"
            "m=sys.argv[-1]\n"
            "args=[a for a in sys.argv[1:] if a.startswith('-')]\n"
            "o=subprocess.run([BIN]+args+[m],"
            "input=(sys.stdin.read() if m=='qrule' else None),"
            "capture_output=True,text=True)\n"
            "sys.stdout.write(o.stdout)\n"
            "sys.stderr.write(o.stderr)\n"
            "if m=='qrulelabels':\n" + body)
        return path

    # (a) nonzero status ONLY: the label table is emitted in full, stderr clean.
    pgn_case("qrulelabels exited nonzero, stream intact", True,
             faillabels("p_labels_status.py", "    sys.exit(7)\n"),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",
         because="06ff21")

    # (b) stderr ONLY: the table is emitted in full and the child exits 0.
    pgn_case("qrulelabels wrote to stderr, status clean", True,
             faillabels("p_labels_stderr.py",
                        "    sys.stderr.write('fatal: label table unavailable\\n')\n"
                        "    sys.exit(0)\n"),
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",
         because="f15349")

    print("dependency-failure cases (genuine text, nonzero status):")
    # The producer emits the real stream and then fails.  The wrapper must
    # reject it; a fixture built from it must not be laundered into a success.
    # (Codex review 13, P1-2.)
    failing = os.path.join(WORK, "p_failstatus.py")
    open(failing, "w").write(
        "#!/usr/bin/env python3\nimport sys,subprocess\n"
        f"BIN={BIN!r}\n"
        "m=sys.argv[-1]\n"
        "args=[a for a in sys.argv[1:] if a.startswith('-')]\n"
        "r=subprocess.run([BIN]+args+[m],"
        "input=(sys.stdin.read() if m=='qrule' else None),"
        "capture_output=True,text=True)\n"
        "sys.stdout.write(r.stdout)\n"
        "sys.stderr.write(r.stderr)\n"
        "sys.exit(7 if m in ('full','validate','allmoves') else r.returncode)\n")
    src = open(os.path.join(TOOLS, "krk_validate.py")).read()
    src = re.sub(r'^BIN = .*$', f'BIN = {PY + " " + failing!r}', src, count=1, flags=re.M)
    wf = os.path.join(WORK, "w_failstatus.py")
    open(wf, "w").write(src)
    r = sh([PY, wf, "--quarter"], env=dict(os.environ, PYTHONPATH=TOOLS))
    ok = r.returncode != 0 and "c69f74" in wrapper_codes(r)
    if ok:
        OBSERVED_CASE_CODES.add("c69f74")   # this path observes too
    RESULTS.append((ok, "validator on a failing producer", "rejected" if ok else "accepted"))
    print(f"  {'PASS' if ok else 'FAIL'}  validator on a failing producer: "
          f"{'rejected for the child failure' if ok else 'not for that reason'}")

    # and the PGN path: genuine game text, nonzero status on a dependency
    failing_pgn = os.path.join(WORK, "p_failpgn.py")
    open(failing_pgn, "w").write(
        "#!/usr/bin/env python3\nimport sys,subprocess\n"
        f"BIN={BIN!r}\n"
        "m=sys.argv[-1]\n"
        "args=[a for a in sys.argv[1:] if a.startswith('-')]\n"
        "r=subprocess.run([BIN]+args+[m],"
        "input=(sys.stdin.read() if m=='qrule' else None),"
        "capture_output=True,text=True)\n"
        "sys.stdout.write(r.stdout)\n"
        "sys.stderr.write(r.stderr)\n"
        "sys.exit(7 if m=='allmoves' else r.returncode)\n")
    pgn_case("PGN on a failing allmoves dependency", True, failing_pgn,
             "8/8/8/8/8/8/k7/1RK5 w - - 0 1",
             because="1a455f")

    print("validator cases (rows that must not appear):")
    dead_row = ("  quarter rule 5  corner finish                    "
                "consulted     100 times, NOT unique in      0")
    appr_row = ("  approach rule fired 100 times; the lowest-Manhattan square "
                "was NOT unique in 0")
    case("dead quarter rule row present", True, "krk_validate.py",
         stub("v_dead.py", full + "\n" + dead_row, out, err, amap), "--quarter",
         because="[E:c80811]")
    case("control-only approach row present", True, "krk_validate.py",
         stub("v_appr.py", full + "\n" + appr_row, out, err, amap), "--quarter",
         because="[E:c80811]")
    case("every rule count zeroed", True, "krk_validate.py",
         stub("v_zero.py", re.sub(r"(quarter rule .+?consulted)\s+\d+",
                                  r"\1       0", full), out, err, amap), "--quarter",
         because="[E:7b87b7]")
    case("ties exceed consultations", True, "krk_validate.py",
         stub("v_ties.py", re.sub(
             r"(quarter rule 1  check: the rook mates on the black king's edge line\s+consulted)\s+\d+"
             r"( times, NOT unique in)\s+\d+", r"\1       1\2 999999", full),
             out, err, amap), "--quarter",
         because="[E:2f950a]")

    print("validator cases (fabricated positive censuses):")
    for label, mutate, meth, expect in (
        ("all quarter rule counts to 20,000",
         lambda t: re.sub(r"(quarter rule .+?consulted)\s+\d+( times, NOT unique in)\s+\d+",
                          r"\1   20000\2      0", t), "--quarter",
         G.rowcode("rulerow", "1  check: the rook mates on the black king's edge line")),
        ("close-in components exceed its total",
         lambda t: re.sub(r"close-in: \d+ consultations, Manhattan separates the "
                          r"Chebyshev-tied candidates in \d+, no opposition candidate "
                          r"at all in \d+",
                          "close-in: 1 consultations, Manhattan separates the "
                          "Chebyshev-tied candidates in 999999, no opposition candidate "
                          "at all in 999999", t), "--quarter",
         G.rowcode("exactrow", "close-in")),
        ("shrink census fabricated as 1/1/1",
         lambda t: re.sub(r"shrink: \d+ consultations; the size key "
                          r"\(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established\) narrows the "
                          r"candidate set in \d+, and separates candidates the ratified "
                          r"tie-break would leave tied in \d+",
                          "shrink: 1 consultations; the size key "
                          "(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established) narrows the "
                          "candidate set in 1, and separates candidates the ratified "
                          "tie-break would leave tied in 1", t), "--quarter",
         G.rowcode("exactrow", "shrink")),
        ("all half-board choice counts to 30,000",
         lambda t: re.sub(r"(half-board .+?consulted)\s+\d+( times, NOT unique in)\s+\d+",
                          r"\1   30000\2      0", t), "--daniel",
         G.rowcode("rulerow", "which orientation: the cage to work in")),
    ):
        base_full, base_out, base_err, base_map = (
            (full, out, err, amap) if meth == "--quarter" else (dfull, dout, derr, damap))
        st = os.path.join(WORK, "v_fab_" + str(abs(hash(label))) + ".py")
        open(st, "w").write(
            "#!/usr/bin/env python3\nimport sys,subprocess\nm=sys.argv[-1]\n"
            + "".join(f"if m=={k!r}:\n    sys.stdout.write({v!r})\n" for k, v in
                      (("full", mutate(base_full)), ("allmoves", base_map),
                       ("validate", base_out)))
            + f"if m=='validate':\n    sys.stderr.write({base_err!r})\n"
            + proxy_body(meth, ("qrule", "qrulelabels", "buildid")))
        # Each fabrication now names the ROW-SPECIFIC code of a guard it must
        # trip, compared complete, so a mutation elsewhere in the census can no
        # longer satisfy it.  (Codex review 19, P1-2.)
        case(label, True, "krk_validate.py", st, meth, because=expect)

    print("validator cases (census authentication):")
    # a relabelled census must not silently disable the binding
    fake = os.path.join(WORK, "v_fakelabel.py")
    open(fake, "w").write(
        "#!/usr/bin/env python3\nimport sys,subprocess,re\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        + "".join(f"if m=={k!r}:\n    sys.stdout.write({v!r})\n" for k, v in
                  (("full", re.sub(r"(quarter rule .+?consulted)\s+\d+"
                                   r"( times, NOT unique in)\s+\d+",
                                   r"\1   20000\2      0", full)),
                   ("allmoves", amap), ("validate", out)))
        + f"if m=='validate':\n    sys.stderr.write({err!r})\n"
        + proxy_body("--quarter", ("qrulelabels", "buildid"))
        + "if m=='qrule':\n"
          "    r=subprocess.run([BIN,'--quarter','qrule'],input=sys.stdin.read(),"
          "capture_output=True,text=True)\n"
          "    sys.stderr.write(r.stderr)\n"
          "    if r.returncode: sys.exit(r.returncode)\n"
          "    o=[]\n"
          "    for ln in r.stdout.split(chr(10)):\n"
          "        if ln.strip():\n"
          "            p2=ln.rstrip().split(); f2=' '.join(p2[-6:])\n"
          "            rest=ln.rstrip()[:len(ln.rstrip())-len(f2)].rstrip()\n"
          "            mm=re.search(r'(?:NO MOVE|[KR][a-h][1-8][a-h][1-8])$',rest)\n"
          "            ln='%-40s %-10s %s'%('FAKE',mm.group(0),f2)\n"
          "        o.append(ln)\n"
          "    sys.stdout.write(chr(10).join(o))\n")
    case("census relabelled FAKE", True, "krk_validate.py", fake, "--quarter",
         because="62af90")   # unpublished label, not a shared catch-all
    case("close-in totals inflated to 999,999", True, "krk_validate.py",
         stub("v_ci999.py", re.sub(
             r"close-in: \d+ consultations, Manhattan separates the Chebyshev-tied "
             r"candidates in \d+, no opposition candidate at all in \d+",
             "close-in: 999999 consultations, Manhattan separates the Chebyshev-tied "
             "candidates in 999999, no opposition candidate at all in 999999", full),
             out, err, amap), "--quarter",
         because=G.rowcode("rowtotal", "close-in"))
    for row, tag in (("which orientation: the cage to work in", "orientation"),
                     ("the rook's end of the fence", "rook-end")):
        case(f"{tag} row inflated to 999,999", True, "krk_validate.py",
             stub(f"v_{tag}.py", re.sub(
                 r"(half-board " + re.escape(row) + r"\s+consulted)\s+\d+",
                 r"\1  999999", dfull), dout, derr, damap, "--daniel"), "--daniel",
             because=G.rowcode("rulerow", row))

    # A no-action ROOT must reject any action record.  `amap.get(here)` was
    # falsy for both "root not covered" and "root has no action", so a stream
    # could supply any legal White action at a no-action root and the line was
    # rendered as the named method's — the probe's action led to stalemate and
    # the wrapper accepted it.  (Codex review 25, P1-1.)
    print("PGN case (an action fabricated at a no-action root):")
    fab = os.path.join(WORK, "p_fabaction.py")
    open(fab, "w").write(
        "#!/usr/bin/env python3\nimport sys,os,subprocess\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        "e=dict(os.environ, QWAITSEL='strict')\n"
        "if m in ('allmoves','qrule','qrulelabels','buildid'):\n"
        "    r=subprocess.run([BIN,'--quarter',m],"
        "input=(sys.stdin.read() if m=='qrule' else None),"
        "capture_output=True,text=True,env=e)\n"
        "    sys.stdout.write(r.stdout); sys.stderr.write(r.stderr)\n"
        "    sys.exit(r.returncode)\n"
        "sys.stdout.write('GAME -2 8/8/8/8/8/8/1R6/k1K5 w - - 0 1\\n"
        "M b2b1\\nEND\\n')\n")
    pgn_case("an action fabricated at a no-action root", True, fab,
             "8/8/8/8/8/8/1R6/k1K5 w - - 0 1", ("--allow-nomate", "--keep-env"),
         because="dc500a")

    print("PGN case (genuine strict-wait no-action record):")
    sw = os.path.join(WORK, "p_strictwait.py")
    open(sw, "w").write(
        "#!/usr/bin/env python3\nimport sys,os,subprocess\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        "e=dict(os.environ, QWAITSEL='strict')\n"
        "r=subprocess.run([BIN,'--quarter',m],"
        "input=(sys.stdin.read() if m in ('qrule','game') else None),"
        "capture_output=True,text=True,env=e)\n"
        "sys.stdout.write(r.stdout)\n"
        "sys.stderr.write(r.stderr)\n"
        "sys.exit(r.returncode)\n")
    pgn_case("genuine strict-wait no-action record", False, sw,
             "8/8/8/8/8/8/1R6/k1K5 w - - 0 1", ("--allow-nomate", "--keep-env"))

    print("variant row-set cases:")
    # Review 14 P2-9 asked for a committed check that the expected row is
    # present with the ACTIVE-key count under the raw control, so a missing row
    # can never again be read as zero.  (Codex review 15, P2-9.)
    for env_over, want, label in (
        ({}, "consulted   12664 times, NOT unique in      0", "baseline"),
        ({"QWCTRL": "raw"}, "consulted   12664 times, NOT unique in  12664", "QWCTRL=raw"),
    ):
        r = sh([BIN, "--daniel", "--depth=7", "--cut=7", "full"],
               env=dict(os.environ, **env_over))
        row = [l for l in r.stdout.split("\n") if "the rook's end of the fence" in l]
        ok = r.returncode == 0 and len(row) == 1 and want in row[0]
        RESULTS.append((ok, f"rook-end row under {label}", "present" if ok else "wrong"))
        print(f"  {'PASS' if ok else 'FAIL'}  rook-end row under {label}: "
              + (row[0].strip()[:70] if row else "ABSENT"))

    print("validator cases (census forgery, review 15):")
    def census_stub(name, mutate_line, extra_label=""):
        path = os.path.join(WORK, name)
        open(path, "w").write(
            "#!/usr/bin/env python3\nimport sys,subprocess,re\n"
            f"BIN={BIN!r}\nm=sys.argv[-1]\n"
            + "".join(f"if m=={k!r}:\n    sys.stdout.write({v!r})\n" for k, v in
                      (("full", full), ("allmoves", amap), ("validate", out)))
            + f"if m=='validate':\n    sys.stderr.write({err!r})\n"
            + "if m=='qrulelabels':\n"
              "    r=subprocess.run([BIN,'--quarter','qrulelabels'],"
              "capture_output=True,text=True)\n"
              f"    sys.stdout.write(r.stdout+{extra_label!r})\n"
              "    sys.stderr.write(r.stderr)\n"
              "    sys.exit(r.returncode)\n"
              "if m=='qrule':\n"
              "    r=subprocess.run([BIN,'--quarter','qrule'],input=sys.stdin.read(),"
              "capture_output=True,text=True)\n"
              "    sys.stderr.write(r.stderr)\n"
              "    if r.returncode: sys.exit(r.returncode)\n"
              "    o=[]\n"
              "    for ln in r.stdout.split(chr(10)):\n"
              "        if ln.strip():\n"
              "            p2=ln.rstrip().split(); f2=' '.join(p2[-6:])\n"
              "            rest=ln.rstrip()[:len(ln.rstrip())-len(f2)].rstrip()\n"
              "            mm=re.search(r'(?:NO MOVE|[KR][a-h][1-8][a-h][1-8])$',rest)\n"
              "            lbl=rest[:mm.start()].rstrip(); act=mm.group(0)\n"
              f"            {mutate_line}\n"
              "            ln='%-40s %-10s %s'%(lbl,act,f2)\n"
              "        o.append(ln)\n"
              "    sys.stdout.write(chr(10).join(o))\n")
        return path
    # Each fixture moves ONE field and names the authentication step that must
    # refuse it.  rule_census() used to return a bare None from eleven places
    # and the caller emitted one shared code, so all four reported the same
    # guard identity.  (Codex review 19, P1-2.)
    for label, mut, extra, expect in (
        ("every census label the sentinel", "lbl='(no rule)'", "", "572ba1"),
        ("every census action NO MOVE", "act='NO MOVE'", "", "7d76c9"),
        ("FAKE label, published by the candidate", "lbl='FAKE'", "FAKE\n", "62af90"),
        ("position clock rewritten to 99 99",
         "f2=' '.join(f2.split()[:4])+' 99 99'", "", "c8b066"),
    ):
        case(label, True, "krk_validate.py",
             census_stub("v_" + str(abs(hash(label))) + ".py", mut, extra), "--quarter",
             because=expect)
    # The shrink census's INTERNAL RELATION: a separation cannot outnumber the
    # narrowed sets it is a subset of.  Every component stays below the total,
    # so the generic upper-bound checks pass and only the relation guard can
    # catch it — and that guard was dead against current output for a whole
    # review cycle.  (Codex review 21, P1-1.)
    case("shrink separations exceed the narrowed sets", True, "krk_validate.py",
         stub("v_shrinkrel.py", re.sub(
             r"shrink: \d+ consultations; (the size key "
             r"\(SHRINK-SMALLEST-CAGE-ORDER, claimed-not-established\) narrows the candidate "
             r"set in) \d+, (and separates candidates the ratified tie-break "
             r"would leave tied in) \d+",
             r"shrink: 8712 consultations; \1 1, \2 2", full),
             out, err, amap), "--quarter",
         because="0102f5")

    case("close-in total inflated to a plausible 100,000", True, "krk_validate.py",
         stub("v_ci100k.py",
              re.sub(r"close-in: \d+ consultations", "close-in: 100000 consultations", full),
              out, err, amap), "--quarter",
         because=G.rowcode("exactrow", "close-in"))

    print("focused regressions for the exact shipped bindings:")
    # Each of these must fail if ITS OWN check is removed — the earlier
    # "committed as harness cases" claim was false twice: the cases in place
    # tripped older bounds instead.  (Codex review 18, P2-1.)
    #
    # 1. the single plausible mate-row mutation, under BOTH the canonical argv
    #    and the default-equivalent flag that bypassed review 17
    mate_mut = re.sub(r"(quarter rule 1  check: the rook mates on the black king's edge line\s+consulted)\s+\d+",
                      r"\1   20000", full)
    for extra, label in (((), "canonical argv"), (("--walk=post",), "--walk=post")):
        case(f"mate row 1,512 -> 20,000 ({label})", True, "krk_validate.py",
             stub("v_mate20k_" + label.replace("-", "").replace(" ", "") + ".py",
                  mate_mut, out, err, amap), "--quarter", extra,
             because=G.rowcode("rulerow", "1  check: the rook mates on the black king's edge line"))
    # 2. the single in-range orientation mutation
    case("orientation 87,808 -> 100,000", True, "krk_validate.py",
         stub("v_orient100k.py",
              re.sub(r"(half-board which orientation: the cage to work in\s+consulted)\s+\d+",
                     r"\1  100000", dfull), dout, derr, damap, "--daniel"), "--daniel",
         because=G.rowcode("rulerow", "which orientation: the cage to work in"))
    # 3. a histogram-preserving per-root label rotation
    rot = os.path.join(WORK, "v_rotate.py")
    open(rot, "w").write(
        "#!/usr/bin/env python3\nimport sys,subprocess,re\n"
        f"BIN={BIN!r}\nm=sys.argv[-1]\n"
        + "".join(f"if m=={k!r}:\n    sys.stdout.write({v!r})\n" for k, v in
                  (("full", full), ("allmoves", amap), ("validate", out)))
        + f"if m=='validate':\n    sys.stderr.write({err!r})\n"
        + proxy_body("--quarter", ("qrulelabels", "buildid"))
        + "if m=='qrule':\n"
          "    r=subprocess.run([BIN,'--quarter','qrule'],input=sys.stdin.read(),"
          "capture_output=True,text=True)\n"
          "    sys.stderr.write(r.stderr)\n"
          "    if r.returncode: sys.exit(r.returncode)\n"
          "    ls=[l for l in r.stdout.split(chr(10)) if l.strip()]\n"
          "    P=[]\n"
          "    for ln in ls:\n"
          "        q=ln.rstrip().split(); f2=' '.join(q[-6:])\n"
          "        rest=ln.rstrip()[:len(ln.rstrip())-len(f2)].rstrip()\n"
          "        mm=re.search(r'(?:NO MOVE|[KR][a-h][1-8][a-h][1-8])$',rest)\n"
          "        P.append((rest[:mm.start()].rstrip(),mm.group(0),f2))\n"
          "    labs=[x[0] for x in P]\n"
          "    # swap the label of the first mate root with the first close-in\n"
          "    a=[i for i,l in enumerate(labs) if l.startswith('1  check')]\n"
          "    b=[i for i,l in enumerate(labs) if l.startswith('7  close')]\n"
          "    n=min(len(a),len(b))\n"
          "    for i in range(n): labs[a[i]],labs[b[i]]=labs[b[i]],labs[a[i]]\n"
          "    sys.stdout.write(chr(10).join('%-40s %-10s %s'%(labs[i],P[i][1],P[i][2])"
          " for i in range(len(P))))\n")
    case("per-root labels rotated, histogram preserved", True, "krk_validate.py",
         rot, "--quarter", because="3a3c67")   # the per-root digest, not the histogram

    print("preset permutation (census, action map, summary):")
    # The preset-order defect changed 35,268 rule labels and ZERO actions, so a
    # map-only comparison cannot see it.  Compare all three surfaces.
    # (Codex review 18 P2-9; regression committed in review 19.)
    fens_in = "\n".join(G.fen_of(i // 4096, (i // 64) % 64, i % 64)
                        for i in G.roots()) + "\n"
    for a, b, label in ((["--repaired", "--daniel"], ["--daniel", "--repaired"],
                         "--repaired/--daniel"),
                        (["--no-manhattan", "--daniel", "--repaired"],
                         ["--daniel", "--repaired", "--no-manhattan"],
                         "--no-manhattan across both presets")):
        surf = []
        for flags in (a, b):
            cen = must(sh([BIN] + flags + ["qrule"], input=fens_in), f"{flags} qrule").stdout
            mp = must(sh([BIN] + flags + ["allmoves"]), f"{flags} allmoves").stdout
            fu = must(sh([BIN] + flags + ["full"]), f"{flags} full").stdout
            surf.append(tuple(hashlib.sha256(x.encode()).hexdigest() for x in (cen, mp, fu)))
        ok = surf[0] == surf[1]
        names = ("census", "action map", "summary")
        differing = [n for n, x, y in zip(names, surf[0], surf[1]) if x != y]
        RESULTS.append((ok, f"preset order irrelevant ({label})",
                        "same" if ok else "differs"))
        print(f"  {'PASS' if ok else 'FAIL'}  preset order irrelevant ({label}): "
              + ("all three surfaces identical" if ok
                 else "DIFFERS in " + ", ".join(differing)))

    print("graph case (failure-kind attribution):")
    gm, _ = G.load_action_map(BIN, ["--quarter", "--depth=7", "--cut=7"])
    gv, _ = G.values(gm)
    import collections
    predc = collections.Counter()
    for idx, (nk, nr) in gm.items():
        for (ck, cr, cb) in G.black_replies(nk, nr, idx % 64):
            predc[ck * 4096 + cr * 64 + cb] += 1
    hit = None
    for idx, val in gv.items():
        if val != 1 or not predc[idx]:
            continue
        wk, wr, bk = idx // 4096, (idx // 64) % 64, idx % 64
        st = [(a, b) for (a, b) in G.white_moves(wk, wr, bk)
              if not G.black_replies(a, b, bk) and not G.rook_hits(b, bk, a)]
        if st:
            hit = (idx, st[0])
            break
    mm = dict(gm)
    mm[hit[0]] = hit[1]
    _, bb = G.values(mm)
    ok = bool(bb) and not any("loops" in r for r in bb.values())
    RESULTS.append((ok, "stalemate downstream not called a loop",
                    "correct" if ok else "mislabelled"))
    print(f"  {'PASS' if ok else 'FAIL'}  stalemate downstream not called a loop: "
          f"{len(bb)} bad, reasons {sorted(set(bb.values()))}")

    print("guard codes are unique:")
    # Codes are 24 bits, and two guards sharing one is the defect review 19
    # reported.  Everything below is derived from the SOURCE, never from a
    # hand-kept list: review 20 found the manual label subset missing the
    # Evade/Check rows, so two live derived codes were outside the checked
    # universe entirely.
    #
    # Four properties: unique within a file; a code shared across files must
    # carry the same FULL message template (the old regex stopped at the first
    # source-string fragment, so drift in a continuation line passed); no
    # literal may collide with a derived code; and no two DERIVED origins may
    # collide with each other (the old set collapse could not see that).
    # (Codex review 20, P1-2.)
    import collections as _c
    import ast as _ast

    def _template(node):
        """The full message template of a JoinedStr: every fragment, values blanked."""
        out = []
        for v in node.values:
            if isinstance(v, _ast.Constant):
                out.append(str(v.value))
            else:
                out.append("{}")
        return re.sub(r"\s+", " ", "".join(out)).strip()

    per_file, msg = {}, _c.defaultdict(set)
    # Each identity's SINK (which file emits it) or ORIGIN (which kind/name it
    # derives from).  Without these, swapping two identities between sinks, or
    # changing a derived sink from its row kind to the missing-row kind,
    # produced zero faults.  (Codex review 27 open list.)
    origin_of = {}
    for rel in ("tools/krk_validate.py", "tools/krk_pgn.py", "tools/krk_graph.py"):
        text = open(os.path.join(ROOT, rel)).read()
        tree = _ast.parse(text)
        codes = []
        # An f-string and its own constant parts are BOTH visited by walk(), so
        # collect the JoinedStr nodes first and skip everything inside them;
        # otherwise every code in an f-string is counted twice and reported as
        # a within-file repeat.
        joined = [n for n in _ast.walk(tree) if isinstance(n, _ast.JoinedStr)]
        inside = set()
        for j in joined:
            for sub in _ast.walk(j):
                if sub is not j:
                    inside.add(id(sub))
        for j in joined:
            t = _template(j)
            for c in re.findall(r"\[E:([0-9a-f]{6})\]", t):
                codes.append(c)
                msg[c].add(t)
        for node in _ast.walk(tree):
            if id(node) in inside or not isinstance(node, _ast.Constant):
                continue
            if not isinstance(node.value, str):
                continue
            for c in re.findall(r"\[E:([0-9a-f]{6})\]", node.value):
                codes.append(c)
                msg[c].add(re.sub(r"\s+", " ", node.value).strip())
        # the `return None, "code"` identities the message map used to ignore
        for m in re.finditer(r'return None, "([0-9a-f]{6})"\s*(?:#\s*(\S+))?', text):
            codes.append(m.group(1))
            msg[m.group(1)].add("return-none:" + (m.group(2) or "?"))
        per_file[rel] = _c.Counter(codes)
        for c in set(codes):
            origin_of.setdefault(c, set()).add("literal:" + os.path.basename(rel))

    faults = [f"{rel} repeats {c}" for rel, cc in per_file.items()
              for c, n in cc.items() if n > 1]
    faults += [f"{c} means different things in different places: {sorted(v)}"
               for c, v in msg.items() if len(v) > 1]
    literal = set().union(*(set(c) for c in per_file.values()))

    # Every derived identity, read off the ACTUAL call sites and constant
    # tables rather than a manual subset.
    vsrc = open(os.path.join(ROOT, "tools/krk_validate.py")).read()
    vtree = _ast.parse(vsrc)
    ns = {}
    exec(re.search(r"EXPECTED_RULE_ROWS = \{.*?\n\}\n", vsrc, re.S).group(0), ns)
    exec(re.search(r"EXPECTED_ROWS = \{.*?\n\}\n", vsrc, re.S).group(0), ns)
    origins = []
    for rows in ns["EXPECTED_RULE_ROWS"].values():
        for name in rows:
            origins += [("rulerow", name), ("rulerow-missing", name)]
    for rows in ns["EXPECTED_ROWS"].values():
        for row in rows:
            label = row[-1]
            origins += [("exactrow", label), ("exactrow-missing", label)]
    # the row-total labels and the only() field names, from their call sites
    for node in _ast.walk(vtree):
        if not isinstance(node, _ast.Call) or not isinstance(node.func, _ast.Name):
            continue
        if node.func.id == "only" and len(node.args) == 3 and \
                isinstance(node.args[2], _ast.Constant):
            origins.append(("only", node.args[2].value))
    for m in re.finditer(r'\(r"[^"]*", "([a-z0-9-]+)"\)', vsrc):
        origins.append(("rowtotal", m.group(1)))

    seen = _c.defaultdict(set)
    for kind, name in origins:
        code_k = G.rowcode(kind, name)
        seen[code_k].add((kind, name))
        origin_of.setdefault(code_k, set()).add(f"derived:{kind}")
    derived = set(seen)
    faults += [f"two derived origins share {c}: {sorted(v)}"
               for c, v in seen.items() if len(v) > 1]
    faults += [f"literal code {c} collides with derived {sorted(seen[c])}"
               for c in sorted(literal & derived)]

    # A COMMITTED MANIFEST, so deleting a guard fails instead of quietly
    # lowering a displayed total.  The inventory's only gate used to be
    # "no faults", which a deletion satisfies.  (Codex review 21, P2-1.)
    man_path = os.path.join(ROOT, "tests/guard-manifest.txt")
    current = sorted(literal)
    try:
        rows_m = [l.split() for l in open(man_path) if l.strip()
                  and not l.startswith("#")]
    except OSError:
        rows_m = None
    if rows_m is None:
        faults.append("tests/guard-manifest.txt is missing")
    else:
        # PHYSICAL rows, not just the dictionary: duplicating a row gave 206
        # physical lines that collapsed to 205 keys and passed.
        # (Codex review 23, P1-2.)
        faults += manifest_structure_faults(open(man_path).read())
        recorded = {r[0]: (r[1] if len(r) > 1 else "uncovered") for r in rows_m}
        rec_origin = {r[0]: r[2] for r in rows_m if len(r) > 2}
        for c, org in sorted(rec_origin.items()):
            now = "|".join(sorted(origin_of.get(c, ()))) or "(gone)"
            if now != org:
                faults.append(f"identity {c} moved: manifest says {org}, "
                              f"the source says {now}")
        # DERIVED identities belong in the manifest too.  Comparing literals
        # only meant deleting an expected row removed two derived codes, dropped
        # the derived count from 64 to 62, and left zero faults — after which a
        # plausible mutation of that row passed the validator with no code at
        # all.  (Codex review 22, P1-2.)
        current = sorted(set(current) | derived)
        gone = sorted(set(recorded) - set(current))
        added = sorted(set(current) - set(recorded))
        if gone:
            faults.append(f"{len(gone)} guard code(s) in the manifest no longer "
                          f"exist: {gone[:5]}")
        if added:
            faults.append(f"{len(added)} guard code(s) not in the manifest: "
                          f"{added[:5]}")
        # coverage may only go UP: a code recorded as covered must still be
        # named by a case
        # What cases ACTUALLY OBSERVED, never the source text: a case turned
        # into a dead expression still had its code scanned out of the file and
        # counted as exercised.  The manifest check runs after the cases, so
        # this set is complete by the time it is read.  A filtered run
        # (KRKONLY) cannot speak to coverage, and says so.
        # (Codex review 25, P1-3.)
        exercised = set(OBSERVED_CASE_CODES)
        # both directions: a row downgraded to `uncovered` while a case still
        # observes it is a drift too, not only the reverse
        lost = sorted(c for c, st in recorded.items()
                      if st == "covered" and c in current and c not in exercised)
        gained = sorted(c for c, st in recorded.items()
                        if st != "covered" and c in exercised)
        if gained and ONLY is None:
            faults.append(f"{len(gained)} identity(ies) are observed but the "
                          f"manifest calls them uncovered: {gained[:4]}")
        if ONLY is not None:
            lost = []            # a filtered run exercises only what it selected
        if lost:
            faults.append(f"{len(lost)} guard(s) lost their case: {lost[:5]}")
        n_cov = sum(1 for c, st in recorded.items() if st == "covered")
        # the COUNTS; the shape check above already required exactly one
        hdrs_c = re.findall(r"# (\d+) of (\d+) identities are exercised",
                            open(man_path).read())
        if len(hdrs_c) == 1 and (int(hdrs_c[0][0]), int(hdrs_c[0][1])) != (n_cov, len(recorded)):
            faults.append(f"the manifest says {hdrs_c[0][0]}/{hdrs_c[0][1]} covered, "
                          f"its rows say {n_cov}/{len(recorded)}")
    # The KINDS actually used at each rowcode call site.  The derived universe
    # comes from the constant tables, so changing a sink from `exactrow` to
    # `exactrow-missing` left it unchanged and passed.  (Codex review 27 open
    # list.)
    site_kinds = _c.Counter()
    for node in _a2.walk(_a2.parse(vsrc)):
        if (isinstance(node, _a2.Call) and isinstance(node.func, _a2.Attribute)
                and node.func.attr == "rowcode" and node.args
                and isinstance(node.args[0], _a2.Constant)):
            site_kinds[node.args[0].value] += 1
    site_sig = " ".join(f"{k}:{n}" for k, n in sorted(site_kinds.items()))
    m_sites = re.findall(r"^# rowcode call sites: (.*)$", open(man_path).read(), re.M)
    if len(m_sites) == 1 and m_sites[0].strip() != site_sig:
        faults.append(f"rowcode call sites changed: manifest "
                      f"{m_sites[0].strip()!r}, source {site_sig!r}")

    ok = not faults
    RESULTS.append((ok, "guard codes unique and consistent",
                    "clean" if ok else f"{len(faults)} fault(s)"))
    print(f"  {'PASS' if ok else 'FAIL'}  {len(literal)} literal + {len(derived)} derived "
          f"codes from {len(set(origins))} distinct origins"
          + (": no repeat, no drift, no collision" if ok
             else ": " + "; ".join(faults[:4])))

    # The AST case proves each value is SYNTACTICALLY wrapped; it cannot see an
    # identity-body `q()`.  Exercise the real function in each module and
    # require it to actually neutralise a rival guard's tag.
    # (Codex review 20, P1-2.)
    print("q() actually defuses, per module:")
    import importlib.util as _il
    qfaults = []
    for rel in ("tools/krk_validate.py", "tools/krk_pgn.py", "tools/krk_graph.py"):
        name = os.path.basename(rel)[:-3] + "_probe"
        spec = _il.spec_from_file_location(name, os.path.join(ROOT, rel))
        mod = _il.module_from_spec(spec)
        # the wrappers run main() at import; read the function without executing
        src = open(os.path.join(ROOT, rel)).read()
        ns = {"re": re, "sys": sys, "os": os}
        m = re.search(r"^def q\(x\):.*?(?=^\S)", src, re.S | re.M)
        if not m:
            qfaults.append(f"{rel} has no q()")
            continue
        exec(m.group(0), ns)
        qf = ns["q"]
        for probe in ("[E:6468a5]", "prefix [E:abcdef] suffix", "[E:000000][E:111111]"):
            got = qf(probe)
            if re.search(r"\[E:[0-9a-f]{6}\]", got):
                qfaults.append(f"{rel}: q({probe!r}) -> {got!r} still carries a tag")
        if qf(123) != "123":
            qfaults.append(f"{rel}: q(123) -> {qf(123)!r}, not '123'")
    ok = not qfaults
    RESULTS.append((ok, "q() defuses at runtime, all three modules",
                    "clean" if ok else f"{len(qfaults)} fault(s)"))
    print(f"  {'PASS' if ok else 'FAIL'}  three q() implementations neutralise a rival tag"
          + ("" if ok else ": " + "; ".join(qfaults[:3])))


    # A machine-readable record of what this run actually did, so a brief's
    # citations can be bound to an OBSERVED result rather than to the mere
    # presence of a name.  Written every run, including failing ones — it
    # describes the run, it is not a golden boundary.
    def _write_run_record():
        if ONLY is not None:
            return
        with open(os.path.join(ROOT, "tests/last-run.txt"), "w") as f:
            f.write("# What the last full harness run did: one row per case,\n"
                    "# `PASS`/`FAIL` and the case name, then the identities the\n"
                    "# run observed.  Not a golden file — it is regenerated by\n"
                    "# every run and describes that run.\n")
            for ok_r, name_r, _ in RESULTS:
                f.write(f"{'PASS' if ok_r else 'FAIL'}\t{name_r}\n")
            for c in sorted(OBSERVED_CASE_CODES):
                f.write(f"CODE\t{c}\n")

    # Written THREE times: once so the brief checker's fixtures can read this
    # run's results, once after them so the fixture case is itself citable, and
    # once at the end so the file left on disk is complete.  The checker both consumes the record and produces a result,
    # which is a real circularity and this is the honest way out of it.
    _write_run_record()

    # FIXTURES for the brief checker, fed through the real tool.  One negative
    # section proved the checker was not vacuous; it could not show WHICH
    # layouts it reads, and two common ones — a heading that says NOT FIXED
    # with a later body FIXED, and a FIXED past character 400 — were skipped in
    # silence.  Each row is a whole synthetic brief.  (Codex review 29, P2-1.)
    print("the KQK validator rejects a lying producer:")
    # The queen method got an independent validator on 2026-10-01, and a validator
    # is only worth the lies it catches — `krk_validate.py` once reported
    # "400/400 verified" for a configuration with 3,252 known failures.
    #
    # tests/test_kqk_validate.py builds stubs that forward every mode to the real
    # kqk_daniel and corrupt exactly ONE thing each, then asserts the expected
    # rejection code.  It lived outside this harness for one commit, which meant
    # nothing ran it and nothing recorded that it had run; KQK's documents and
    # provenance were gated and its validator was not.  One case per rejection
    # path, so a single stub cannot pass for the wrong reason.
    kqk_rows = []
    if not os.path.exists(os.path.join(ROOT, "target", "release", "kqk_daniel")):
        for nm in ("missing position", "altered allowed set", "unresolved value",
                   "summary contradicts values", "truncated line"):
            RESULTS.append((False, f"KQK validator rejects: {nm}", "kqk_daniel not built"))
            print(f"  FAIL  KQK validator rejects: {nm}: kqk_daniel not built")
    else:
        rk = sh([PY, os.path.join(ROOT, "tests", "test_kqk_validate.py")])
        for line in rk.stdout.split("\n"):
            m = re.match(r"\s+(PASS|FAIL)\s+(.+?):\s", line)
            if m:
                kqk_rows.append((m.group(1) == "PASS", m.group(2).strip()))
        # the NAMES are fixed here, not read from the child: a child that printed
        # fewer rows would otherwise shrink its own denominator
        want = ["a position missing from the allowed-set map",
                "an allowed set altered, population intact",
                "a position valued as unresolved",
                "the summary contradicts the values",
                "a generated line truncated",
                "a rule count altered",
                "a named rule no longer fires"]
        got = {n: ok for ok, n in kqk_rows}
        for nm in want:
            ok = got.get(nm, False)
            RESULTS.append((ok, f"KQK validator rejects: {nm}",
                            "rejected" if ok else "NOT bound"))
            print(f"  {'PASS' if ok else 'FAIL'}  KQK validator rejects: {nm}")

    print("the brief checker reads the whole section:")
    live_case = next((r[1] for r in RESULTS if r[0]), None)
    _pad = "Context that says nothing about a disposition.  " * 12   # >400 chars
    brief_fixtures = [
        ("a claim with no citation", True,
         "# Synthetic\n\n## P9-9 — a claim with no evidence.  FIXED\n\n"
         "It was fixed.  Nothing here names a case, a code, or a path.\n"),
        ("NOT FIXED in the heading, FIXED later in the body", True,
         "# Synthetic\n\n## P9-9 — NOT FIXED\n\n"
         "On reflection this is FIXED after all, and nothing is cited.\n"),
        ("FIXED past the first 400 characters of the body", True,
         f"# Synthetic\n\n## P9-9 — the finding\n\n{_pad}\n\n"
         "This is FIXED, and nothing is cited.\n"),
        ("a heading that only says NOT FIXED asserts nothing", False,
         "# Synthetic\n\n## P9-9 — NOT FIXED\n\n"
         "This is not done and this brief does not claim otherwise.\n"),
        ("a claim citing a case that passed in THIS run", False,
         "# Synthetic\n\n## P9-9 — the finding.  FIXED\n\n"
         f"Fixed and verified: the case `{live_case}` passed.\n"),
    ]
    bf_bad = []
    for label, must_reject, body in brief_fixtures:
        synth = os.path.join(WORK, "review999-brief.md")
        open(synth, "w").write(body)
        rr2 = sh([PY, os.path.join(ROOT, "tools", "check_brief_claims.py"), synth,
                  "--range=HEAD..HEAD"])
        rejected = rr2.returncode != 0 and "unsupported" in rr2.stdout
        if rejected != must_reject:
            bf_bad.append(f"{label}: exit {rr2.returncode}")
    ok = not bf_bad and live_case is not None
    RESULTS.append((ok, "the brief checker reads the whole section",
                    "clean" if ok else f"{len(bf_bad)} fixture(s) wrong"))
    print(f"  {'PASS' if ok else 'FAIL'}  {len(brief_fixtures)} committed brief "
          f"fixtures ({sum(1 for _, m, _ in brief_fixtures if m)} must be "
          f"rejected, {sum(1 for _, m, _ in brief_fixtures if not m)} must not)"
          + ("" if ok else ": " + "; ".join(bf_bad[:4])))

    # again, so the brief may cite the fixture case above.  The record is
    # written before the fixtures so they can cite a case from THIS run, and
    # again here so the fixture case is itself citable — a brief that names it
    # would otherwise be reported unsupported for citing a case the record did
    # not yet contain.
    _write_run_record()

    # AFTER the run record is written: the checker binds citations to what
    # this run observed, so it cannot run before the record exists.
    # Every FIXED (or PARTLY) disposition in the LATEST brief must point at
    # committed evidence: a case name, a covered guard code, or a path that
    # changed in the response's own range.  Twice a brief claimed a repair that
    # was not in the diff, and both times the section was written from intent.
    # Both of those sections said "PARTLY", which is why this checks them too.
    print("the latest brief's claims are backed by committed evidence:")
    import glob as _g2
    # by BASENAME.  Keying on the full path meant a worktree directory
    # containing "review28" gave every brief the same key and the glob order
    # chose an arbitrary one.  (Codex review 28, P2-1.)
    briefs = sorted(_g2.glob(os.path.join(ROOT, "docs/review*-brief.md")),
                    key=lambda f: int(re.search(r"review(\d+)",
                                                os.path.basename(f)).group(1)))
    latest = os.path.relpath(briefs[-1], ROOT) if briefs else None
    if latest is None:
        # No brief is not a failure.  The review record moved to
        # docs/archive/reviews/ on 2026-09-06: those briefs answered reviews of
        # the previous repository and cite cases that no longer run.  The
        # checker itself is still exercised, by the committed fixtures above.
        RESULTS.append((True, "the latest brief's claims are backed",
                        "no brief to check"))
        print("  PASS  no brief in docs/ — the review record is archived; the "
              "checker is exercised by its fixtures")
    else:
        rr = sh([PY, os.path.join(ROOT, "tools", "check_brief_claims.py"), latest])
        tail = [l for l in rr.stdout.strip().split("\n") if "claimed repair" in l]
        ok = rr.returncode == 0 and bool(tail)
        RESULTS.append((ok, "the latest brief's claims are backed",
                        "clean" if ok else "unsupported"))
        print(f"  {'PASS' if ok else 'FAIL'}  {latest}: "
              + (tail[0] if tail else rr.stdout.strip()[:120]))

    _write_run_record()          # complete, including the brief cases

    # A FIXED case inventory.  The total was computed from whatever RESULTS
    # survived, so deleting a case lowered the denominator instead of failing.
    # (Codex review 25, P1-3.)
    inv_path = os.path.join(ROOT, "tests/case-inventory.txt")
    ran = [r[1] for r in RESULTS]
    inv_faults = []
    try:
        expected_cases = [l.strip() for l in open(inv_path)
                          if l.strip() and not l.startswith("#")]
    except OSError:
        expected_cases = None
        inv_faults.append("tests/case-inventory.txt is missing")
    if expected_cases is not None:
        missing = [c for c in expected_cases if c not in ran]
        added = [c for c in ran if c not in expected_cases]
        dupes = sorted({c for c in ran if ran.count(c) > 1})
        # duplicates on the EXPECTED side too, and the published header: a
        # deletion could be hidden by replacing the removed row with a copy of
        # another, keeping 93 physical rows and 92 unique names.
        # (Codex review 27, P1-2.)
        exp_dupes = sorted({c for c in expected_cases
                            if expected_cases.count(c) > 1})
        if exp_dupes:
            inv_faults.append(f"the inventory repeats {len(exp_dupes)} row(s): "
                              f"{exp_dupes[:4]}")
        hdrs = re.findall(r"^# (\d+) cases\.$", open(inv_path).read(), re.M)
        if len(hdrs) != 1:
            inv_faults.append(f"the inventory publishes {len(hdrs)} case-count "
                              f"headers, expected exactly one")
        m_hdr = re.match(r"(\d+)", hdrs[0]) if hdrs else None
        if not m_hdr:
            pass
        elif int(m_hdr.group(1)) != len(expected_cases):
            inv_faults.append(f"the inventory says {m_hdr.group(1)} cases, its "
                              f"rows are {len(expected_cases)}")
        if missing:
            inv_faults.append(f"{len(missing)} case(s) did not run: {missing[:4]}")
        if added:
            inv_faults.append(f"{len(added)} case(s) not in the inventory: {added[:4]}")
        if dupes:
            inv_faults.append(f"{len(dupes)} case name(s) used twice: {dupes[:4]}")
    if ONLY is None:                 # a filtered run cannot satisfy the inventory
        RESULTS.append((not inv_faults, "the case inventory is complete",
                        "clean" if not inv_faults else f"{len(inv_faults)} fault(s)"))
        print(f"\n  {'PASS' if not inv_faults else 'FAIL'}  case inventory: "
              f"{len(ran)} cases ran"
              + ("" if not inv_faults else " — " + "; ".join(inv_faults[:3])))

    # KRKDUMP=1 writes the two committed inventories from what this run
    # actually did, so they are never hand-maintained.
    # NEVER rewrite a golden file on a failing run.  The dump ran BEFORE the
    # failure was computed, so a run that correctly failed at 91/93 had already
    # reduced the inventory to 92 entries and flipped a guard to uncovered —
    # the failing run rewrote the boundary that made it fail.
    # (Codex review 27, P1-2.)
    # EVERY failed result is a hard no-write condition.  Exempting the golden
    # files' own checks was exactly backwards: when the inventory was the sole
    # fault — a case that stopped running, a duplicated row, a wrong header —
    # the dump was authorised to replace the boundary that had just caught it,
    # and the next ordinary run passed.  An executed set cannot prove its own
    # smaller case list is intentional.
    #
    # The cost is that introducing a NEW golden field cannot bootstrap itself:
    # that first write is a deliberate, reviewed edit, which is the right shape
    # for a change to an evidence boundary.  (Codex review 28, P1-2.)
    _bad_now = [r for r in RESULTS if not r[0]]
    # EXACTLY "1", as the files themselves instruct.  Any nonempty value
    # authorised the write, so `KRKDUMP=0` — which reads as "off" everywhere
    # else in this project — replaced both golden files.
    # (Codex review 29, P2-2.)
    if os.environ.get("KRKDUMP") == "1" and ONLY is None and not _bad_now:
        inv_text = ("# Every case the evidence harness must run, by name.\n#\n"
                    "# The run's total used to be computed from whatever RESULTS\n"
                    "# survived, so DELETING a case lowered the denominator instead\n"
                    "# of failing.  The harness fails if a case here does not run, if\n"
                    "# a case runs that is not here, or if a name is used twice.\n"
                    "# Regenerate with KRKDUMP=1.  (Codex review 25, P1-3.)\n"
                    f"#\n# {len(ran)} cases.\n" + "".join(c + "\n" for c in ran))
        man = open(man_path).read().split("\n")
        head = [l for l in man if l.startswith("#")]
        # from the SOURCE, not from the file being replaced: deriving rows from
        # the old manifest meant an added identity stayed "added" and a deleted
        # one stayed "gone" after a dump.  (Codex review 27, P1-2.)
        rows_all = sorted(set(current) | derived)
        n_cov = sum(1 for c in rows_all if c in OBSERVED_CASE_CODES)
        # rebuilt, not patched: a second bogus coverage header used to survive
        # a dump because the substitution rewrote every matching line and kept
        # them both.  (Codex review 29, P2-2.)
        head = [l for l in head
                if not re.match(r"# \d+ of \d+ identities are exercised", l)
                and not l.startswith("# rowcode call sites:")]
        head.append(f"# {n_cov} of {len(rows_all)} identities are exercised by a "
                    f"case that RAN.")
        head.append(f"# rowcode call sites: {site_sig}")
        man_text = "\n".join(head) + "\n"
        for c in rows_all:
            org = "|".join(sorted(origin_of.get(c, ()))) or "(gone)"
            man_text += (f"{c}  "
                         f"{'covered' if c in OBSERVED_CASE_CODES else 'uncovered'}  "
                         f"{org}\n")
        # ONE transaction.  The inventory was written in place and then the
        # manifest was written in place, so a failure between them left the
        # inventory fully new and the manifest partly new with no way back.
        # (Codex review 29, P2-2.)
        probs = _publish({inv_path: inv_text, man_path: man_text},
                         tmp=".dump-tmp", bak=".dump-bak")
        if probs:
            for pr in probs:
                print(f"  (KRKDUMP FAULT: {pr})")
            RESULTS.append((False, "the golden dump published both files",
                            f"{len(probs)} problem(s)"))
        else:
            print(f"  (KRKDUMP: {len(ran)} cases, {n_cov}/{len(rows_all)} "
                  f"identities covered)")


    bad = [r for r in RESULTS if not r[0]]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} harness cases behaved as required")
    if bad:
        for _, name, got in bad:
            print(f"  FAILED: {name} was {got}")
        sys.exit(1)


# Guarded so the production gates above can be IMPORTED by a fixture and fed
# controlled inputs.  While the file ran main() at import there was no way to
# exercise a gate on anything but the live corpus.  (Codex review 29, P2-4.)
if __name__ == "__main__":
    main()
