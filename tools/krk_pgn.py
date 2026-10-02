#!/usr/bin/env python3
"""FEN in, validated PGN out.

Reads FENs (one per line) on stdin, plays the method from each against the
defence that holds out longest, and writes a full PGN with headers and the
starting FEN.  Every move is checked for legality and every game for
checkmate with python-chess, so nothing is ever quoted that does not play.

    printf '8/8/8/8/8/8/k7/1RK5 w - - 0 1\\n' | .venv/bin/python tools/krk_pgn.py --quarter
"""
import os
import re
import subprocess, sys
import hashlib
import chess, chess.pgn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import krk_graph as G

ACTION = r"NO MOVE|[KR][a-h][1-8][a-h][1-8]"


def own(x):
    """Text this wrapper produced itself, exempt from defusing.

    The aggregate rejection message joins problems that already carry their own
    guard codes; running `q()` over them would defuse the codes the evidence
    harness reads.  Marking the operand states that intent, so the defusing
    checks can stay strict rather than making an exception for the call site.
    """
    return str(x)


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


def qrule_labels(binary, flags, env):
    """The label set the binary itself publishes for this method.

    This is the trust anchor for the record grammar, so a call that FAILED
    cannot establish it.  The return code and stderr were not checked, so a
    child that exited 7 with a fatal diagnostic still supplied the whitelist and
    the wrapper rendered artifacts.  (Codex review 12, P1-6.)
    """
    r = subprocess.run(binary.split() + flags + ["qrulelabels"],
                       capture_output=True, text=True, env=env)
    # The two conditions get DISTINCT codes, so a fixture that mutates only the
    # exit status and one that mutates only stderr bind different guards.
    # (Codex review 19, P1-2.)  Child text is prefixed on every line so it can
    # never be mistaken for a wrapper-owned diagnostic.
    prefixed = "\n".join("child stderr: " + l
                         for l in r.stderr.strip()[:200].split("\n")) if r.stderr.strip() else ""
    if r.returncode != 0:
        die(f"krk_pgn.py: [E:06ff21] qrulelabels exited {q(r.returncode)}\n{q(prefixed)}")
    if r.stderr.strip():
        die(f"krk_pgn.py: [E:f15349] qrulelabels wrote to stderr\n{q(prefixed)}")
    labels = [x for x in r.stdout.split("\n") if x.strip()]
    if not labels:
        die("krk_pgn.py: [E:1b193f] qrulelabels returned no labels")
    return labels


def parse_qrule_record(line, fen, labels):
    """Full-match one complete `qrule` record: KNOWN label, exactly ONE action
    field, then this exact FEN.

    The previous grammar used a non-greedy unrestricted label before a
    two-space separator, so backtracking could give back the genuine action and
    read a second no-action token inserted just before the FEN as the action.
    Requiring a published label and exactly one action-shaped token closes
    that.  (Codex review 10, P1-3.)
    """
    tail = " " + fen
    if not line.endswith(tail):
        return None
    rem = line[:-len(tail)]
    if len(re.findall(r"(?<![A-Za-z0-9])(?:" + ACTION + r")(?![A-Za-z0-9])", rem)) != 1:
        return None
    m = re.fullmatch(r"(?P<label>.*?)\s+(?P<action>" + ACTION + r")\s*", rem)
    if not m or m.group("label").strip() not in labels:
        return None
    # The no-action sentinel is typed one way: it pairs ONLY with NO MOVE.  The
    # converse does not hold — the half-board has named branches that
    # legitimately return no action.  (Codex review 14, P1-5.)
    if m.group("label").strip() == "(no rule)" and m.group("action") != "NO MOVE":
        return None
    return m


def source_digest():
    """The controller source's own FNV-1a, over canonical LF bytes.

    This is the same computation `build_id()` performs in the binary, done
    independently here so the published identity is not a child self-report.
    Returns None when the source is not beside this wrapper.
    """
    # The harness runs a COPY of this wrapper from a scratch directory, so a
    # path relative to __file__ alone would make the check inert exactly where
    # a hostile child is simulated.  Try, in order: beside this file, the
    # working directory, and an explicit override.
    # The controller stopped being one file on 2026-09-29, when the two
    # methods were split apart.  The FIXED ORDER below is the same one
    # krk_and_kqk::SOURCE_FILES declares, and their concatenation is hashed as
    # one byte stream.
    rels = [os.path.join(*r.split("/")) for r in
            ("src/lib.rs", "src/board.rs", "src/core.rs", "src/half.rs", "src/quarter.rs",
             "src/quarter/instructions.rs",
             "src/bin/krk_daniel.rs")]
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # NO AMBIENT OVERRIDE.  `KRKSRC` used to come FIRST, so an environment
    # variable that is neither a declared control nor a reported flag chose
    # which file the "verified" identity was computed from: an ambient fake
    # source plus a matching child published a fabricated id with exit zero.
    # Only paths this wrapper can justify are consulted, and which one was used
    # is reported.  (Codex review 22, P1-3.)
    data = None
    for root in (here, os.getcwd()):
        try:
            blob = b"".join(open(os.path.join(root, rel), "rb").read()
                            for rel in rels)
        except OSError:
            continue
        data = blob.replace(b"\r\n", b"\n")
        break
    if data is None:
        return None
    h = 0xCBF29CE484222325
    for b in data:
        h ^= b
        h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return f"{h:016x}"


def artifact_identity(binary, flags, env):
    """What executable and what configuration produced this evidence.

    A legal, mating PGN says nothing about WHICH build and WHICH switch
    settings it came from, so a --keep-env variant used to carry exactly the
    headers of the shipped method.  (Codex review 9, P2-18.)
    """
    exe = binary.split()[-1]
    try:
        digest = hashlib.sha256(open(exe, "rb").read()).hexdigest()[:16]
    except OSError:
        digest = "unavailable"
    # The binary hash identifies THIS build and nothing else: a reviewer who
    # rebuilds the same commit gets different bytes, so a published artifact
    # could not be tied back to the reviewed source.  The binary's own
    # `buildid` is a digest of the CONTROLLER SOURCE, so it reproduces from the
    # commit on any machine.  Both are published.  (Codex review 20, P2.)
    try:
        bid = subprocess.run(binary.split() + ["buildid"], capture_output=True,
                             text=True, env=env)
        got = bid.stdout.strip() if bid.returncode == 0 else ""
    except OSError:
        got = ""
    # VERIFIED, not merely shaped.  Accepting any sixteen hex characters checked
    # header syntax and nothing else: a child returning `aaaaaaaaaaaaaaaa` had
    # that value published as the source identity.  Recompute the digest here,
    # over the canonical LF bytes of the controller source, and publish the
    # child's answer only if it agrees.  (Codex review 21, P2-2.)
    # An identity that is unavailable or disagreeing is a FAILURE, not a header
    # value: publishing "unavailable" or "DISAGREES" still produced an artifact
    # with exit zero.  A child repeating the public digest is caught by the
    # binary hash the header also carries, which no other executable
    # reproduces.  (Codex review 22, P1-3.)
    expected = source_digest()
    if expected is None:
        die("krk_pgn.py: [E:5eb84d] the controller source is not readable from "
            "here, so the published identity cannot be verified")
    if not re.fullmatch(r"[0-9a-f]{16}", got):
        die(f"krk_pgn.py: [E:9c2b71] the producer gave no well-formed source "
            f"id: {q(got[:40])!r}")
    if got != expected:
        die(f"krk_pgn.py: [E:a4f80e] the producer's source id {q(got)} "
            f"disagrees with the controller source ({q(expected)})")
    source_id = got
    method = ("quarter" if "--quarter" in flags
              else "half-board" if "--daniel" in flags else "unnamed")
    # only this project's own switches, not the ambient environment
    overrides = sorted(f"{k}={env[k]}" for k in G.controls_in(env))
    # A method-changing CLI control is as much a variant as an environment
    # switch: --no-herd used to keep the header "the half-board method" while
    # having a different action map.  (Codex review 10, P2-18.)
    # The wrapper supplies --depth=7 --cut=7 itself; those are the baseline.  Any
    # OTHER depth/cut is a nonbaseline flag and must be classified as a variant
    # like every other control, even though the action maps happen to be
    # identical across depth/cut values for both shipped methods.  The claim was
    # "any nonbaseline CLI flag", so it has to be true of these too.
    # (Codex review 11, P2-10.)
    baseline = {"--quarter", "--daniel", "--depth=7", "--cut=7"}
    cli_variants = [f for f in flags if f not in baseline]
    return {
        "method": method,
        "binary": os.path.basename(exe),
        "sha256_16": digest,
        "source_id": source_id,
        "flags": " ".join(flags) or "(none)",
        "env": " ".join(overrides) or "(none)",
        "cli": " ".join(cli_variants) or "(none)",
        "variant": " ".join(cli_variants + overrides) or "",
    }

BIN = "./target/release/krk_daniel"

METHODS = ("--quarter", "--daniel")

def main():
    flags = [a for a in sys.argv[1:] if a.startswith("-") and a != "--keep-env"]
    # A line the audit itself marks as a FAILURE cannot end in mate, so the
    # fail-closed check would refuse to print it - which left negative results
    # (a loop under some experimental switch) with no validated PGN at all.
    # --allow-nomate prints those, and only those: every move is still checked
    # for legality, and any game the audit claims MATES must still mate.
    allow_nomate = "--allow-nomate" in flags
    flags = [f for f in flags if f != "--allow-nomate"]
    # A method must be named.  Without one the binary silently ran its default
    # controller, which converts 1.68% of positions - and this tool printed the
    # resulting games as if they were the method's.  (Codex review 1, P1.)
    named = [f for f in flags if f in METHODS]
    if len(named) != 1:
        die(f"krk_pgn.py: [E:22ff4e] name exactly ONE method, one of {q(' '.join(METHODS))}"
                 f" (got {q(named or 'none')})")
    if not any(f.startswith("--depth") for f in flags):
        flags += ["--depth=7", "--cut=7"]
    fens = [l.strip() for l in sys.stdin if l.strip()]
    # The binary parses only the piece placement and re-emits the position as
    # "w - - 0 1".  An input with Black to move, or a nonzero clock, would be
    # silently validated as a different position, so reject it here rather than
    # answer a question that was not asked.  (Codex review 2, P1.)
    canon = []
    for f in fens:
        try:
            b = chess.Board(f)
        except ValueError as e:
            die(f"krk_pgn.py: [E:ec77c3] not a FEN: {q(f)} ({q(e)})")
        if not b.is_valid():
            die(f"krk_pgn.py: [E:223cf0] not a valid position: {q(f)}")
        if not b.turn:
            die(f"krk_pgn.py: [E:0c046b] Black to move is not supported: {q(f)}")
        # Exactly one white king, one white rook, one black king.  python-chess
        # validity does not imply KRK, and krk_graph.idx_of_fen silently ignores
        # any extra piece, so a position with an inert extra piece used to be
        # indexed as the corresponding KRK root and rendered under KRK headers.
        # The validator already had this check; the wrapper must not rely on the
        # child to report it.  (Codex review 10, P1-12.)
        want = {(chess.WHITE, chess.KING): 1, (chess.WHITE, chess.ROOK): 1,
                (chess.BLACK, chess.KING): 1}
        have = {}
        for pc in b.piece_map().values():
            have[(pc.color, pc.piece_type)] = have.get((pc.color, pc.piece_type), 0) + 1
        if have != want:
            die(f"krk_pgn.py: [E:464ce6] not a KRK position (K+R vs k exactly): {q(f)}")
        if b.halfmove_clock:
            die(f"krk_pgn.py: [E:941fd4] nonzero halfmove clock is not supported: {q(f)}")
        # the binary keeps only the piece placement and re-emits "w - - 0 1", so
        # anything else in the FEN would be silently discarded rather than
        # answered.  (Codex review 3, P1: castling rights and the fullmove
        # number were being dropped without a word.)
        if b.castling_rights or b.ep_square or b.fullmove_number != 1:
            die(f"krk_pgn.py: [E:2bbd05] only plain 'w - - 0 1' positions are supported: {q(f)}")
        canon.append(b.fen())
    # Ask for each position once, and compare on the normalised FEN: a legal
    # four-field spelling of the same board is the same question, and asking
    # twice is not an error.  (Self-review, 2026-08-17.)
    fens = list(dict.fromkeys(canon))
    want = set(fens)
    # A named method must mean the shipped configuration: strip the Q*
    # experiment variables rather than let them decide the moves in a PGN
    # labelled with the method's name.  (Codex review 6, P2.)
    env = G.strip_controls(os.environ)
    dropped = G.controls_in(os.environ)
    if dropped and "--keep-env" not in sys.argv[1:]:
        die(f"krk_pgn.py: [E:cb185e] refusing to run with experiment variables set "
                 f"({q(' '.join(dropped))}); unset them, or pass --keep-env to show "
                 f"a variant deliberately")
    if "--keep-env" in sys.argv[1:]:
        env = dict(os.environ)
    r = subprocess.run(BIN.split() + flags + ["game"], input="\n".join(fens) + "\n",
                       capture_output=True, text=True, env=env)
    if r.returncode != 0:
        prefixed = "\n".join("child stderr: " + l for l in r.stderr.strip().split("\n"))
        die(f"krk_pgn.py: [E:b1bcfd] {q(BIN)} exited {q(r.returncode)}\n{q(prefixed)}")
    if r.stderr.strip():
        prefixed = "\n".join("child stderr: " + l for l in r.stderr.strip().split("\n"))
        die(f"krk_pgn.py: [E:9158be] {q(BIN)} wrote to stderr\n{q(prefixed)}")
    out = r.stdout
    # A record state machine, not a scalar: a new GAME while one is open, an
    # unfinished record at end of stream, and a second status marker in one
    # record all used to pass silently.  (Codex review 4, P1.)
    games, cur, stream = [], None, []
    for ln in out.split("\n"):
        ln = ln.strip()
        if re.fullmatch(r"GAME -?\d+ \S+ w - - \d+ \d+", ln):
            if cur is not None:
                stream.append("[E:ae266f] a new GAME began while a record was still open")
            _, n, fen = ln.split(" ", 2)
            cur = {"n": int(n), "fen": fen, "mv": [], "note": ""}
        elif re.fullmatch(r"M [a-h][1-8][a-h][1-8]", ln):
            if cur is None:
                stream.append(f"[E:76b044] a move outside any record: {q(ln)}")
            elif cur["note"]:
                stream.append("[E:151a04] an action after a status marker")
            else:
                cur["mv"].append(ln[2:])
        elif ln in ("NOMOVE", "BADFEN"):
            if cur is None:
                stream.append(f"[E:33b4c2] a status marker outside any record: {q(ln)}")
            elif cur["note"]:
                stream.append(f"[E:272781] two status markers in one record: "
                              f"{q(cur['note'])} then {q(ln)}")
            else:
                # bind the marker to the state it is asserted in: it must fall on
                # a White-to-act boundary, and nothing may follow it.
                cur["note"] = ln
                cur["note_at"] = len(cur["mv"])
        elif ln == "END":
            if cur is None:
                stream.append("[E:3f84c6] an END outside any record")
            else:
                games.append(cur)
                cur = None
        elif ln:
            # Anything else is not part of the contract.  Ignoring unknown lines
            # let a child bury an error, or a second contradictory record, in
            # noise.  (Codex review 5, P1.)
            stream.append(f"[E:1255fe] unknown line in the child stream: {q(ln[:60])!r}")
    if cur is not None:
        stream.append("[E:899268] the stream ended with a record still open")

    rendered, problems = [], list(stream)
    # A PGN captioned "the method" against "the defence that holds out longest"
    # must be exactly that.  Until now the wrapper trusted the child's game
    # stream, so a two-move fake mate at a 13-move root rendered with those
    # headers.  (Codex review 9, P1-4.)
    ident = artifact_identity(BIN, flags, env)
    labels = qrule_labels(BIN, flags, env)
    amap, map_problems = G.load_action_map(BIN, flags, env)
    problems.extend(map_problems)
    gvalues, gbad = G.values(amap)
    # A configuration that fails somewhere is exactly what --allow-nomate exists
    # to display, so only a POSITIVE claim requires the map to win everywhere.
    if gbad and not allow_nomate:
        problems.append(f"[E:a1d257] {q(len(gbad))} roots are not wins under the named action map "
                        f"(pass --allow-nomate to show a failing configuration)")
    # --allow-nomate exempts the MAP, never an individual POSITIVE record.  A
    # record the child labels as a mate must still have a reconstructed root
    # value, match it, and take a maximal valued Black reply at every Black
    # turn, or a bad root could authorise a false longest-defence claim.
    # (Codex review 10, P1-1.)
    # Codex review 3, P1: the parser collected only END-terminated records and
    # nothing checked the count, so a truncated, short or duplicated child
    # stream passed.  Require one complete record per requested FEN, each a
    # position that was asked about, none repeated.
    if len(games) != len(fens):
        problems.append(f"[E:0b66bd] {q(len(games))} complete games for {q(len(fens))} positions")
    seen = [g["fen"] for g in games]
    if len(set(seen)) != len(seen):
        problems.append("[E:f610a4] the same position was returned more than once")
    missing = set(fens) - set(seen)
    if missing:
        problems.append(f"[E:93929b] no game returned for {q(len(missing))} requested position(s)")
    for i, g in enumerate(games, 1):
        if g["note"] == "BADFEN":
            problems.append(f"[E:a73ae1] not a legal KRK position: {q(g['fen'])}"); continue
        if g["fen"] not in want:
            problems.append(f"[E:0928ad] the binary reported a position that was not asked "
                            f"about: {q(g['fen'])}")
            continue
        b = chess.Board(g["fen"])
        game = chess.pgn.Game(); game.headers.clear()
        game.headers["Event"] = ("KRK method - mate in %d white moves" % g["n"]
                                 if g["n"] >= 0 else "KRK method - DOES NOT MATE")
        game.headers["Site"] = "krk_daniel, exhaustive audit"
        game.headers["Round"] = str(i)
        game.headers["White"] = ("the %s method" % ident["method"]
                                 if not ident["variant"] else
                                 "MODIFIED %s method (%s) - NOT the shipped method"
                                 % (ident["method"], ident["variant"]))
        game.headers["Black"] = "the defence that holds out longest"
        # identity: which executable and which configuration this is evidence of
        # `source:` is VERIFIED — recomputed from the controller source here and
        # required to equal what the producer reports.  `binary-sha256:` is an
        # OBSERVATION of the executable that produced this game and is verified
        # against nothing: this wrapper has no trusted build statement, so it
        # cannot tell one conforming executable from another that reports the
        # same source id.  The header says which is which rather than implying
        # the hash proves provenance.  (Codex review 23, P1-1.)
        game.headers["Annotator"] = (
            "%s source:%s (verified) binary-sha256:%s (observed, unverified)"
            % (ident["binary"], ident["source_id"], ident["sha256_16"]))
        game.headers["Opening"] = ("flags: %s | control flags: %s | env: %s"
                                   % (ident["flags"], ident["cli"], ident["env"]))
        game.headers["Result"] = "1-0" if g["n"] >= 0 else "*"
        game.headers["Variant"] = "From Position"
        game.headers["SetUp"] = "1"
        game.headers["FEN"] = g["fen"]
        node = game
        root_idx = G.idx_of_fen(g["fen"])
        positive = g["n"] >= 0
        seen_positions = {b.board_fen() + (" w" if b.turn else " b")}
        seen_before_last = set()
        repeated = False
        illegal = False
        for ply, u in enumerate(g["mv"]):
            m = chess.Move.from_uci(u)
            if m not in b.legal_moves:
                problems.append(f"[E:dc8106] {q(g['fen'])}: ILLEGAL MOVE {q(u)}")
                illegal = True
                break
            here = G.idx_of_fen(b.fen())
            # `amap.get(here)` was falsy for BOTH "the map does not cover this
            # root" and "the map says NO ACTION here", so a no-action root
            # accepted any legal White action and the line was rendered as the
            # named method's.  The two are separated now: on a White ply the
            # root must be covered, and a None entry must reject any action.
            # (Codex review 25, P1-1.)
            if ply % 2 == 0:
                if here is None or here not in amap:
                    problems.append(
                        f"[E:6ab2c6] {q(g['fen'])}: at ply {q(ply)} the "
                        f"position is not a root the named method's action map "
                        f"covers")
                    illegal = True
                    break
                if amap[here] is None:
                    problems.append(
                        f"[E:dc500a] {q(g['fen'])}: at ply {q(ply)} the "
                        f"stream plays {q(u)}, but the named method has NO "
                        f"ACTION at this root")
                    illegal = True
                    break
            if here is not None and amap.get(here):
                wk, wr, bk = here // 4096, (here // 64) % 64, here % 64
                if ply % 2 == 0:
                    nk, nr = amap[here]
                    frm, to = ((G.name_of(wk), G.name_of(nk)) if nk != wk
                               else (G.name_of(wr), G.name_of(nr)))
                    if frm + to != u:
                        problems.append(f"[E:07309c] {q(g['fen'])}: at ply {q(ply)} the stream plays {q(u)}, "
                                        f"the named method plays {q(frm + to)}")
                        illegal = True
                        break
                else:
                    opts = G.best_reply_values(amap, gvalues, wk, wr, bk)
                    # only meaningful when every reply is valued: in a failing
                    # configuration the graph is partial, and --allow-nomate
                    # exists to show exactly that.
                    complete = bool(opts) and all(v is not None for v in opts.values())
                    if positive and not complete:
                        problems.append(f"[E:30901c] {q(g['fen'])}: at ply {q(ply)} the reply values are "
                                        f"incomplete, so a positive record cannot be "
                                        f"bound to longest defence")
                        illegal = True
                        break
                    best = max(opts.values()) if complete else None
                    played = (wk, wr, G.sq_of(u[2:4]))
                    if best is not None and opts.get(played) != best:
                        problems.append(f"[E:1c5708] {q(g['fen'])}: at ply {q(ply)} Black plays {q(u)} "
                                        f"(value {q(opts.get(played))}), a longest defence "
                                        f"is value {q(best)}")
                        illegal = True
                        break
            node = node.add_variation(m)
            b.push(m)
            key = b.board_fen() + (" w" if b.turn else " b")
            seen_before_last = set(seen_positions)
            if key in seen_positions:
                repeated = True
            seen_positions.add(key)
        if illegal:
            continue
        # What the record CLAIMS must match the board it reaches.  Before this
        # the no-move branch ran ahead of the terminal-state test, so a NOMOVE
        # marker on a line that actually mates rendered as "no move here", and a
        # negative record with no moves at all, or one non-repeating move,
        # rendered as "the line repeats".  (Codex review 5, P1.)
        mated = b.is_checkmate()
        # Every NEGATIVE record must start in the reconstructed bad-root set:
        # the caption says the named method does not mate from here, and the
        # graph is the authority on that.  (Codex review 11, P1-1.)
        if not positive and root_idx is not None and root_idx not in gbad:
            problems.append(f"[E:5dc9e1] {q(g['fen'])}: rendered as a failure, but the reconstructed "
                            f"graph wins from this root under the named method")
            continue
        if g["note"] == "NOMOVE":
            if g.get("note_at", 0) % 2 != 0:
                problems.append(f"[E:72ba03] {q(g['fen'])}: NOMOVE asserted with Black to act")
                continue
            # The claim must agree with the action map this wrapper already
            # reconstructed, not merely with a second answer from the same
            # child.  A child that returned the genuine map and forged only the
            # qrule action field produced a "DOES NOT MATE" artifact at a root
            # the graph proves winning.  (Codex review 11, P1-1.)
            here_idx = G.idx_of_fen(b.fen())
            if here_idx is None or amap.get(here_idx, "missing") is not None:
                problems.append(f"[E:4d0279] {q(g['fen'])}: NOMOVE claimed at {q(b.fen())}, but the "
                                f"named method's action map has an action there")
                continue
            # The marker's TRUTH, not just its placement: ask the same binary,
            # in the same configuration, whether the method really has no move
            # in that exact state.  A negative record with an immediate NOMOVE
            # at a root the method actually mates from used to render as
            # verified output.  (Codex review 7, P1.)
            # The probe must itself be well formed: exit 0, empty stderr, exactly
            # one record, bound to this FEN, and the no-action field exact.  An
            # unanchored substring test accepted "NO MOVEMENT", an injected token
            # after a normal answer, and a probe that exited 7 with fatal stderr.
            # (Codex review 8, P1.)  The clock is reset for the query because
            # qrule's contract is the fresh-clock domain; the placement is what
            # is being asked about.
            probe_fen = " ".join(b.fen().split()[:4]) + " 0 1"
            probe = subprocess.run(BIN.split() + flags + ["qrule"],
                                   input=probe_fen + "\n",
                                   capture_output=True, text=True, env=env)
            lines = [x for x in probe.stdout.split("\n") if x.strip()]
            # the ACTION FIELD, not arbitrary line text: a normal answer with
            # the token injected before the FEN used to pass.
            # (Codex review 9, P1-5.)
            # Full-match the WHOLE record with an anchored, non-backtracking
            # label: the previous non-greedy `(.*?)` before a two-space
            # separator could give back the genuine action and treat a second
            # token inserted just before the FEN as the action field.
            # The label must also be one the binary can actually emit.
            # (Codex review 10, P1-3.)
            rec = (parse_qrule_record(lines[0].rstrip(), probe_fen, labels)
                   if lines else None)
            ok = (probe.returncode == 0 and not probe.stderr.strip() and len(lines) == 1
                  and rec is not None and rec.group("action") == "NO MOVE")
            if not ok:
                problems.append(
                    f"[E:22ea39] {q(g['fen'])}: NOMOVE claimed at {q(probe_fen)}, but the probe does not "
                    f"establish it (rc={q(probe.returncode)}, {q(len(lines))} line(s): "
                    f"{(q(lines[0][:50] if lines else ''))!r})")
                continue
            if not allow_nomate:
                problems.append(f"[E:6534f9] {q(g['fen'])}: the method has NO MOVE here")
                continue
            if g["n"] >= 0:
                problems.append(f"[E:f1d3dd] {q(g['fen'])}: NOMOVE on a record the audit says "
                                f"mates in {q(g['n'])}")
                continue
            if mated:
                problems.append(f"[E:d4b5d4] {q(g['fen'])}: NOMOVE on a line that ends in mate")
                continue
            node.comment = "the method has no move here"
        elif g["n"] < 0:
            if not allow_nomate:
                problems.append(f"[E:f848db] {q(g['fen'])}: the audit calls this a failure; "
                                f"pass --allow-nomate to print it")
                continue
            if mated:
                problems.append(f"[E:621336] {q(g['fen'])}: the audit calls this a failure but "
                                f"the line ends in mate")
                continue
            # The caption claims the line REPEATS, so the line must end inside a
            # cycle: the final state must have occurred before.  Requiring only
            # that some state repeated somewhere let a stream repeat once and
            # then diverge while still being captioned as repeating.  (Codex
            # review 6, P1.)
            # A failing configuration can also fail by STALEMATE, which is a
            # terminal position and never repeats.  The tool could not render
            # that at all, so a two-sided comparison the binding rule requires
            # in complete PGNs had to be written as a sentence.
            # (Codex review 10, P2-22.)
            if b.is_stalemate():
                node.comment = ("the audit calls this a failure in this "
                                "configuration: the line stalemates")
            else:
                final_key = b.board_fen() + (" w" if b.turn else " b")
                if not repeated or final_key not in seen_before_last:
                    problems.append(f"[E:4ae396] {q(g['fen'])}: a failing line that does not end in a "
                                    f"repeated state, a stalemate or a NOMOVE "
                                    f"({q(len(g['mv']))} plies)")
                    continue
                node.comment = ("the audit finds no mate from here in this "
                                "configuration: the line repeats")
        else:
            if not mated:
                problems.append(f"[E:780f9e] {q(g['fen'])}: line ends without mate")
                continue
            if positive and (root_idx is None or root_idx in gbad
                             or root_idx not in gvalues):
                problems.append(f"[E:064c92] {q(g['fen'])}: rendered as a mate in {q(g['n'])}, but the "
                                f"reconstructed graph does not win from this root "
                                f"under the named method")
                continue
            if (root_idx is not None and root_idx not in gbad
                    and gvalues.get(root_idx) not in (None, g["n"])):
                problems.append(f"[E:e67cfb] {q(g['fen'])}: labelled {q(g['n'])} but the reconstructed "
                                f"value is {q(gvalues.get(root_idx))}")
                continue
            if (len(g["mv"]) + 1) // 2 != g["n"]:
                problems.append(
                    f"[E:eb17d7] {q(g['fen'])}: length {q((len(g['mv'])+1)//2)} != audited {q(g['n'])}")
                continue
            if b.halfmove_clock >= 100:
                problems.append(f"[E:351c62] {q(g['fen'])}: halfmove clock {q(b.halfmove_clock)} at mate")
                continue
        rendered.append(str(game))
    # Fail CLOSED.  Previously a broken game was printed with a comment, so an
    # illegal or non-mating line still looked like output.  (Codex review 1, P1.)
    if problems:
        # `own()` marks text this wrapper produced itself.  The joined problems
        # are already-coded wrapper messages, so defusing them here would
        # mangle the very codes the oracle reads.  (Codex review 21, P2-1.)
        die("krk_pgn.py: [E:7967aa] refusing to print, %d game(s) did not verify:\n  %s"
                 % (len(problems), own("\n  ".join(problems))))
    for g in rendered:
        print(g); print()

if "--half-board-efficiency" in sys.argv[1:]:
    if any(a not in ("--half-board-efficiency", "--json", "--check") for a in sys.argv[1:]) or ("--json" in sys.argv and "--check" in sys.argv):
        die("--half-board-efficiency accepts either --json or --check")
    from krk_half_board_efficiency import main as efficiency_main
    efficiency_main(as_json="--json" in sys.argv[1:], check="--check" in sys.argv[1:])
elif "--half-board-examples" in sys.argv[1:]:
    if any(a not in ("--half-board-examples", "--json", "--check") for a in sys.argv[1:]) or ("--json" in sys.argv and "--check" in sys.argv):
        die("--half-board-examples accepts either --json or --check")
    from krk_half_board_examples import main as examples_main
    examples_main(as_json="--json" in sys.argv[1:], check="--check" in sys.argv[1:])
else:
    main()
