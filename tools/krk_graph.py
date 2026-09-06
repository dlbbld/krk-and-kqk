#!/usr/bin/env python3
"""The independent KRK graph: enumeration, move generation, action maps and
values, written once and shared by both evidence wrappers.

Everything here is deliberately independent of the Rust engine: it enumerates
the legal roots itself, generates moves itself, and computes each root's length
under a supplied action map.  The wrappers use it to check that a stream really
is the named controller playing against a longest defence.

Written 2026-08-24 after Codex review 9 found the previous inline version
treating STALEMATE as mate — a policy containing a real stalemate passed the
"independent proof".  Terminal nodes are now separated: no reply and in check is
mate; no reply and not in check is a failure, not a win.
"""
import hashlib
import re
import subprocess
import sys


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


def fxy(s):
    return s % 8, s // 8


def adjacent(a, b):
    ax, ay = fxy(a)
    bx, by = fxy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def rook_hits(r, t, blocker):
    """Does the rook on r attack t, with `blocker` the only other piece?"""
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


def legal_root(wk, wr, bk):
    return (len({wk, wr, bk}) == 3 and not adjacent(wk, bk)
            and not rook_hits(wr, bk, wk))


def roots():
    for i in range(64 * 64 * 64):
        wk, wr, bk = i // 4096, (i // 64) % 64, i % 64
        if legal_root(wk, wr, bk):
            yield i


def white_moves(wk, wr, bk):
    """Every legal White move as (nk, nr)."""
    out = []
    kx, ky = fxy(wk)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            x, y = kx + dx, ky + dy
            if not (0 <= x < 8 and 0 <= y < 8):
                continue
            d = y * 8 + x
            if d == wr or d == bk or adjacent(d, bk):
                continue
            out.append((d, wr))
    rx, ry = fxy(wr)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = rx + dx, ry + dy
        while 0 <= x < 8 and 0 <= y < 8:
            d = y * 8 + x
            if d == wk:
                break
            out.append((wk, d))
            if d == bk:
                break
            x += dx
            y += dy
    return [(nk, nr) for (nk, nr) in out if nr != bk]


def black_replies(wk, wr, bk):
    """Legal black king moves after White has moved.  A capture of the rook is
    legal only when the rook is unguarded; it is returned with nr=None."""
    out = []
    bx, by = fxy(bk)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            x, y = bx + dx, by + dy
            if not (0 <= x < 8 and 0 <= y < 8):
                continue
            d = y * 8 + x
            if d == wk or adjacent(d, wk):
                continue
            if d == wr:
                if not adjacent(wr, wk):
                    out.append((wk, None, d))
                continue
            if rook_hits(wr, d, wk):
                continue
            out.append((wk, wr, d))
    return out


def sq_of(name):
    return "abcdefgh".index(name[0]) + (int(name[1]) - 1) * 8


def name_of(sq):
    x, y = fxy(sq)
    return "abcdefgh"[x] + str(y + 1)


def fen_of(wk, wr, bk):
    rows = []
    for r in range(7, -1, -1):
        row, empty = "", 0
        for f in range(8):
            sq = r * 8 + f
            p = "K" if sq == wk else "R" if sq == wr else "k" if sq == bk else None
            if p is None:
                empty += 1
            else:
                if empty:
                    row += str(empty)
                    empty = 0
                row += p
        if empty:
            row += str(empty)
        rows.append(row)
    return "/".join(rows) + " w - - 0 1"


def idx_of_fen(fen):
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
    if None in (wk, wr, bk):
        return None
    return wk * 4096 + wr * 64 + bk


# This project's controls, by exact name.  A shape rule ("starts with Q and is
# all caps") strips unrelated variables — it killed QUIET_HOURS — and misses a
# mixed-case spelling on a platform where environment names are case-insensitive.
# One set, shared by every Python evidence path and mirrored in tests/modes.rs.
# (Codex review 18, P2-6; extended to the Python paths in review 19.)
CONTROLS = frozenset(['QADVANCE', 'QAPPROACH', 'QBOX', 'QCAGE', 'QCAGEMAKE', 'QCCTB', 'QCENTRE', 'QCENTRETB', 'QCHECKRULE', 'QCONFINE', 'QCORNER', 'QCREATE', 'QCREATETIE', 'QCTCTB', 'QESCORT', 'QFENCETB', 'QFILE', 'QFORCE', 'QFORCEM', 'QGATE', 'QGUARD', 'QKINGCAGE', 'QLLEG', 'QLROUTE', 'QLSIDE', 'QLTARGETS', 'QLTORD', 'QMATE1', 'QNEARER', 'QOFFLINE', 'QOPP', 'QOPPOK', 'QORD', 'QORIENT', 'QPASSDUMP', 'QPASSTB', 'QPICK', 'QPICKDUMP', 'QPOST', 'QQ6GATE', 'QRANK', 'QSAFE', 'QSAMELINE', 'QSETUP', 'QSETUPCAGE', 'QSETUPNEAR', 'QSHRINK', 'QSHRINKTIE', 'QSIDE', 'QSQUEEZE', 'QSTALE', 'QTARGET', 'QTIE', 'QTIEDUMP', 'QTIGHTTB', 'QTRANSFER', 'QVACATE', 'QWAIT', 'QWAITSEL', 'QWCTRL', 'QWTIE'])


def rowcode(kind, name):
    """A per-ROW guard code, derived from the wrapper's own constant tables.

    Several validator guards live inside a loop over an expected-row table, so
    one literal code served every row and four different fabrications all
    reported the same identity.  The row name comes from the wrapper's own
    constants - never from the child - so the code stays wrapper-owned while
    being unique per row.  (Codex review 19, P1-2.)
    """
    return hashlib.sha256(f"{kind}\x00{name}".encode()).hexdigest()[:6]


def is_control(key):
    return key.upper() in CONTROLS


def strip_controls(env):
    """The environment minus this project's controls."""
    return {k: v for k, v in env.items() if not is_control(k)}


def controls_in(env):
    return sorted(k for k in env if is_control(k))


def load_action_map(binary, flags, env=None):
    """The named controller's complete action map, checked for domain and
    legality — not merely parsed.  (Codex review 9, P1-1.)"""
    r = subprocess.run(binary.split() + flags + ["allmoves"], capture_output=True,
                       text=True, env=env)
    # Status and stderr are SEPARATE conditions with separate codes: one shared
    # `child-failed` meant a nonzero-only probe and a stderr-only probe were
    # indistinguishable, and the same tag was used by three different checks in
    # three files.  (Codex review 20, P1-2.)
    prefixed = ("\n".join("child stderr: " + l
                          for l in r.stderr.strip()[:200].split("\n"))
                if r.stderr.strip() else "")
    if r.returncode != 0:
        die(f"krk_graph: [E:1a455f] allmoves exited "
            f"{q(r.returncode)}\n{q(prefixed)}")
    if r.stderr.strip():
        die(f"krk_graph: [E:f381e7] allmoves wrote to "
            f"stderr\n{q(prefixed)}")
    amap, problems = {}, []
    # An EXACT record grammar, one record per root.  The previous reader split
    # on whitespace and took the first four characters of field two, so an
    # action with trailing junk, a contradictory duplicate index, and an action
    # whose source square held neither white piece all parsed cleanly — the
    # last of those also passed the full official validator.
    # (Codex review 10, P1-2.)
    # `allmoves` deliberately serializes an UNDEFINED controller action as
    # "index NONE".  The exact grammar rejected every such row as malformed, so
    # a genuine no-action configuration produced thousands of parse errors and
    # no artifact at all.  NONE is now a first-class record, mapped to None, and
    # `values` treats it as an explicit failure.  (Codex review 11, P1-2.)
    record = re.compile(r"([0-9]+) (?:NONE|([a-h][1-8])([a-h][1-8]))\Z")
    for ln in r.stdout.split("\n"):
        if not ln.strip():
            continue
        m = record.fullmatch(ln.strip())
        if not m:
            problems.append(f"[E:654add] malformed action record: {q(ln[:50])!r}")
            continue
        i = int(m.group(1))
        if i in amap:
            problems.append(f"[E:a15a6e] duplicate action record for index {q(i)}")
            continue
        wk, wr, bk = i // 4096, (i // 64) % 64, i % 64
        if not legal_root(wk, wr, bk):
            problems.append(f"[E:2103ae] action for a non-root index {q(i)}")
            continue
        if m.group(2) is None:          # an explicit no-action record
            amap[i] = None
            continue
        frm, to = sq_of(m.group(2)), sq_of(m.group(3))
        # the serialized source must BE one of the two white pieces, and the
        # record is then read as moving that piece — never inferred by default
        if frm == wk:
            nk, nr = to, wr
        elif frm == wr:
            nk, nr = wk, to
        else:
            problems.append(f"[E:7ad733] action {q(m.group(2))}{q(m.group(3))} at {q(fen_of(wk, wr, bk))}: "
                            f"the source square holds neither white piece")
            continue
        if (nk, nr) not in white_moves(wk, wr, bk):
            problems.append(f"[E:327a57] illegal action {q(m.group(2))}{q(m.group(3))} "
                            f"at {q(fen_of(wk, wr, bk))}")
            continue
        amap[i] = (nk, nr)
    want = set(roots())
    if set(amap) != want:
        problems.append(f"[E:d8719c] action map covers {q(len(amap))} roots, the legal set has "
                        f"{q(len(want))} (missing {q(len(want - set(amap)))}, "
                        f"extra {q(len(set(amap) - want))})")
    return amap, problems


def values(amap):
    """Length in White moves for every root, or None where the map does not win.

    Terminal handling, which is the whole point: no Black reply AND the black
    king in check is mate (value 1); no reply and NOT in check is stalemate and
    never a win.  A rook capture is never a win either.
    """
    val, bad = {}, {}
    for i, act in amap.items():
        if act is None:
            bad[i] = "no action: the controller has no move here"
            continue
        nk, nr = act
        wk, wr, bk = i // 4096, (i // 64) % 64, i % 64
        replies = black_replies(nk, nr, bk)
        if not replies:
            if rook_hits(nr, bk, nk):
                val[i] = 1
            else:
                bad[i] = "stalemate"
        elif any(cr is None for (_, cr, _) in replies):
            bad[i] = "rook can be captured"
    changed = True
    while changed:
        changed = False
        for i, act in amap.items():
            if i in val or i in bad or act is None:
                continue
            nk, nr = act
            child = []
            for (ck, cr, cb) in black_replies(nk, nr, bk_of(i)):
                j = ck * 4096 + cr * 64 + cb
                if j in bad:
                    child = None
                    break
                if j not in val:
                    child = None
                    break
                child.append(val[j])
            if child:
                val[i] = 1 + max(child)
                changed = True
    # A root the induction never reaches is one the map never mates from.  These
    # used to end up in NEITHER val nor bad, so a looping configuration produced
    # a partial value map and no complaint at all.
    #
    # The REASON must not be guessed.  Calling every unresolved root a loop was
    # wrong: a root from which Black can force a classified stalemate or rook
    # capture is unwon for that reason and may sit in a wholly acyclic map.
    # Propagate the child's failure kind, and reserve "loops" for roots that
    # reach no classified failure at all.  (Codex review 10, P2-13.)
    cause = {i: r for i, r in bad.items()}   # root cause, never nested
    unresolved = [i for i in amap if i not in val and i not in bad]
    for i in unresolved:
        bad[i] = None
    changed = True
    while changed:
        changed = False
        for i in unresolved:
            if bad[i] is not None:
                continue
            act = amap[i]
            if act is None:
                continue
            nk, nr = act
            for (ck, cr, cb) in black_replies(nk, nr, bk_of(i)):
                j = ck * 4096 + cr * 64 + cb
                if j in cause:
                    cause[i] = cause[j]
                    bad[i] = f"Black can force: {cause[j]}"
                    changed = True
                    break
    for i in unresolved:
        if bad[i] is None:
            bad[i] = "no mate: the action map loops from here"
    return val, bad


def bk_of(i):
    return i % 64


def best_reply_values(amap, val, nk, nr, bk):
    """The value of each legal Black reply, for checking longest defence."""
    out = {}
    for (ck, cr, cb) in black_replies(nk, nr, bk):
        if cr is None:
            out[(ck, cr, cb)] = None
            continue
        out[(ck, cr, cb)] = val.get(ck * 4096 + cr * 64 + cb)
    return out
