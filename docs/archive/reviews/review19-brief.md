# Response to Codex review 19

Date: 2026-08-27.  Reviewed commit: `6b0ea114` (tree `3c30bcdb`).

Five findings — two P1, three P2.  Every one was reproduced here before
anything was changed, every one was real, and every one is fixed.  No Rust
source changed in this review: both shipped action maps are byte-identical to
the reviewed commit, which the digests below record.

## P1-2 — child diagnostics could still forge rejection reasons.  FIXED

Reproduced in all four parts.

**Raw child stderr on two paths.**  `krk_validate.py` quoted a *successful*
`full` child's stderr unprefixed, and `krk_graph.load_action_map` — used by both
wrappers — did the same.  Both now emit `child stderr: ` on every line, and the
graph loader carries `[E:child-failed]`, which it did not.

**`qrulelabels` had no structured code and conflated two conditions.**  The
guard tested `returncode != 0 or stderr` and reported one phrase, so removing
either arm still rejected for the same reason and neither condition was bound.
The two conditions now have distinct codes — `06ff21` (nonzero exit) and
`f15349` (wrote to stderr) — and the harness has two **single-mutation**
fixtures, one moving the status only, one moving stderr only.

**Reflected child stdout.**  This was the real hole, and it survives a
code-based oracle unless it is closed: a child that echoes `[E:6468a5]` inside a
row the wrapper then quotes puts that code into wrapper-owned text.  Producer
text is now defused at the point of interpolation — `q()` in both wrappers
rewrites `[E:` in anything child-derived — applied at **168 interpolation
sites** (120 in the validator, 48 in the PGN wrapper).  Guard codes are literal
in the format strings, so they are never touched.

**Substring matching and shared catch-alls.**  `matches()` no longer accepts
substrings, qualifiers or prose; it compares one complete code:

    code = because[3:-1] if because.startswith("[E:") else because
    return code in wrapper_codes(r)

Three shared guards were the reason a substring was ever needed, and each is now
per-row rather than per-call-site.  The row name comes from the wrapper's own
constant tables, never from the child, so the code stays wrapper-owned:

- `rule_census()` returned a bare `None` from **twelve** places and the caller
  emitted one code for all of them.  Each authentication step now has its own:
  record count, root identity, FEN text, action token, published label,
  NO-MOVE/map agreement, sentinel typing, action/map agreement, histogram,
  per-root digest;
- the expected-row loops (`rulerow`, `exactrow`, `rowtotal`) and the
  `expected exactly one {what} line` guard derive theirs through
  `G.rowcode(kind, name)`;
- the PGN record state machine emitted eight different structural failures under
  one aggregate code; each now carries its own.

107 distinct literal codes across the three Python evidence paths, no duplicate
within any file.

**Mutation-checked, not asserted.**  A `KRKONLY=<case>` filter was added so a
single case runs in ~70 s instead of ~20 minutes — without it this check does
not get done, which is how two "regression committed" claims went out untrue in
earlier reviews.  Each guard was disabled in turn and the case that names it
went red:

    guard 572ba1 disabled -> FAIL  every census label the sentinel: rejected (rejected, but not for '572ba1')
    guard 7d76c9 disabled -> FAIL  every census action NO MOVE: rejected (rejected, but not for '7d76c9')
    guard 62af90 disabled -> FAIL  FAKE label, published by the candidate: rejected (rejected, but not for '62af90')
    guard c8b066 disabled -> FAIL  position clock rewritten to 99 99: accepted
    guard 06ff21 disabled -> FAIL  qrulelabels exited nonzero, stream intact: accepted
    guard f15349 disabled -> FAIL  qrulelabels wrote to stderr, status clean: accepted

The first three are the important ones: the fixture is **still rejected** by an
unrelated guard, and the oracle now refuses to call that a pass.  That is
exactly the false-green this finding described.

And the cross-binding, which a bare PASS cannot show — `KRKSHOW` now reports the
observed codes on PASS as well as FAIL:

    all quarter rule counts to 20,000       own 3c9c9e emitted: True | other cases' codes: none
    close-in components exceed its total    own 3e883c emitted: True | other cases' codes: none
    shrink census fabricated as 1/1/1       own fbe8ef emitted: True | other cases' codes: none
    all half-board choice counts to 30,000  own c409fa emitted: True | other cases' codes: none

Each of the four fabrications emits its own row's code and none of the other
three, so a mutation in an unrelated row can no longer satisfy a case's oracle.

## P1-4 — the partial ledger left false counts and categorical labels.  FIXED

Every part reproduced, including both of the located commits, which were checked
here with `git log --all --reverse -S` on the exact implementing expression
rather than taken on trust:

- **the Manhattan closing key** is in `c794d03d`
  (`let manh = (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs()`).  That commit
  credits Daniel's description for three other defects and for the rook-safety waiting
  pattern and says **nothing** about the closing order.  The only record
  claiming it for the audit is `4a034919` — this project's own response to
  review 5, which is the claim under test, not evidence for it.  Verdict:
  **claimed, not established**;
- **Wait's no-admissible-move path** is in `977683cc`
  (`let key = (bm.len(), box_area(nr, bk))`), the dictation-encoding commit,
  whose summary of the dictated play ends with the waiting move as the last
  resort — so the **fallthrough is Daniel's**.  `67b834db` added the
  `forces_mate` gate and `QWAITSEL`; `6a512161` added `strict`.  Verdict:
  fallthrough Daniel's, unrestricted selector **unresolved**.

`docs/provenance-ledger.md` is rewritten: **one row per ownership claim, all six
fields present on every row** — introduced, credits, ratified, **evolution**
(the implementation-evolution field this review asked for), note, verdict — with
`—` for empty, never omitted.  `9b6b2734` is out of the `introduced` cell and in
`ratified`, where it belongs.  The settlement rule is stated and now applied
consistently: chronology settles nothing, and the near-rook row that was called
"defensible from chronology" is corrected to **claimed, not established**, with
the record supporting only the narrower statement that `e52bb840` superseded it.

Counts are derived there and **nowhere else**: 13 rows searched, 15 verdict
entries (two rows split), 8 `Daniel's`, 5 `unresolved`, 2 `claimed, not
established`.  Every full-table count is gone from the operative documents —
`docs/for-daniel-open-decisions.md`, `docs/krk-quarter-method-audit.md` and
`docs/krk-daniel-method-audit.md` no longer publish one-of-twenty-four,
one-versus-twenty-three, all-but-one, or "only one row names an introducing
commit", and the ledger-started/no-ledger-exists contradiction is gone from both
places that carried it.

The categorical labels are gone with them.  The quarter table's six selectors
now carry ledger verdicts rather than "the audit's"; the half-board table's
`NOT Daniel's` and `the audit's` are `claimed, not established`; and the
decision packet frames the six items by verdict, with the two that are **partly
Daniel's outright** said plainly.

## P2-6 — the environment repair did not cover the Python paths.  FIXED

Reproduced at all seven sites.  All three Python evidence paths now use the
shared exact, case-normalised predicate (`G.is_control` / `G.strip_controls` /
`G.controls_in`, `key.upper() in CONTROLS` over the exact 59 names); the shape
regex is gone from every one of them.

Both directions are regressed on the Python side too, which `tests/modes.rs`
could not cover:

    PASS  QUIET_HOURS survives; qescort in any case is a control

The case checks that `QUIET_HOURS` is neither reported by `controls_in` nor
dropped by `strip_controls`, and that `qEsCoRt` is recognised, reported, and
stripped.

## P2-9 — the preset fix had no committed permutation regression.  FIXED

Reproduced: no committed test invoked `--repaired`.  The harness now compares
**all three evidence surfaces** — `qrule` census, `allmoves` action map and
`full` summary — across `--repaired --daniel` against `--daniel --repaired`,
and `--no-manhattan` moved across both presets:

    PASS  preset order irrelevant (--repaired/--daniel): all three surfaces identical
    PASS  preset order irrelevant (--no-manhattan across both presets): all three surfaces identical

The census comparison is the one that matters: the original defect changed
35,268 labels and zero actions, so a map-only comparison is blind to it.

## Positive PGN cases accepted a zero-byte rendering.  FIXED

Reproduced — replacing the rendering loop with a no-op gave exit 0, zero bytes
and PASS.  Positive cases now require exactly one `[Event ` record and a
rendered body.  The first version of this check required moves unconditionally
and failed a legitimate artifact: the strict-wait no-action record renders a
header and `{ the method has no move here }` with no move list.  The check
accepts either, and the case that caught it is in the run.

## Regression

    ./target/release/krk_daniel selftest             SELFTEST PASSED
      --daniel:  175168/175168 mated, mean 16.374, worst 33
      --quarter: 175168/175168 mated, mean 21.185, worst 32

    --quarter full   positions=175168 mated=175168 (100.0000%) failed=0
                     over fifty = 0    mean 21.185   worst 32
                     (8/8/8/8/8/2R5/8/K2k4 w - - 0 1)
    --daniel  full   positions=175168 mated=175168 (100.0000%) failed=0
                     over fifty = 0    mean 16.374   worst 33
                     (8/8/8/8/8/1k6/8/K1R5 w - - 0 1)

    ties: every "NOT unique in" row is 0, both methods

    cargo test --release                             24 + 1 + 3 + 7 + 5 passed, 0 failed
    tools/krk_validate.py --quarter                  exit 0, SHIPPED (dfd01b7b0c726f17)
    tools/krk_validate.py --daniel                   exit 0, SHIPPED (e931c4498432e0d7)
    --daniel --no-herd --no-tighten                  exit 1
    --daniel --no-manhattan                          exit 1
    --quarter --no-mate1                             exit 1
    tests/evidence_harness.py                        68/68

Both action maps are unchanged: the validator reports SHIPPED for both, which is
decided from the map digest, not from argv.  **0 moves changed** — no Rust
source was touched in this review.

## What this leaves

The species of defect this review found is the one worth naming: **an oracle
that a producer can satisfy**.  A rejection reason is evidence only if the thing
being tested cannot write it, and three separate mechanisms were letting it —
raw child stderr, reflected child stdout, and a code shared by guards that test
different things.  The corresponding discipline is now: one code per guard, the
complete code compared, producer text defused at interpolation, and every
binding mutation-checked rather than asserted.

The provenance finding is the same shape one level up: a document asserting its
own authorship is a claim, not a record.  The ledger's settlement rule now says
so explicitly, and the counts it publishes are the only ones this project has.

## Addendum, found by self-review after the response was pushed

The P1-2 fix above was applied with a regex over string literals, and that regex
only reached the **first literal of each multi-line f-string**.  Continuation
literals were never scanned, so three guard messages kept interpolating child
text raw — including, in the PGN wrapper, the probe's own stdout at
`tools/krk_pgn.py:430`, which is precisely the reflected-stdout channel this
finding was about.  The other two were the "position not asked about" message
(`krk_pgn.py:293`, a child-supplied FEN) and the graph loader's malformed-record
message (`krk_graph.py:243`, a child line, and uncoded).

Two corrections, in that order:

1. the sweep was redone over the **AST** rather than over string literals, so a
   message split across lines is covered.  86 further interpolations defused —
   54 in the validator, 17 in the PGN wrapper, 15 in the graph module;
2. a harness case now **checks** the property instead of trusting the sweep:
   every `FormattedValue` inside a `JoinedStr` passed to `problems.append`,
   `stream.append`, `die` or `sys.exit`, across all three Python evidence paths,
   must be wrapped in `q()`.

Mutation-checked, both directions:

    (defuse removed at krk_pgn.py:293)
      FAIL  every interpolation in a guard message is q()-defused: tools/krk_pgn.py:293 {g['fen']}
    (restored)
      PASS  every interpolation in a guard message is q()-defused

Regression after the addendum: harness **69/69**, selftest passed, both
validators exit 0, `--daniel --no-manhattan` exits 1.

The lesson is the one this review already named, turned on the fix itself: a
sweep is a claim, and the claim needs an instrument.  The first version of the
checker was also wrong — it keyed on `tokenize.STRING`, which under Python 3.12
never matches an f-string (PEP 701 splits them into `FSTRING_*` parts), so it
reported zero undefused sites on a file that had seventeen.  It was caught by
the result being suspiciously clean, and replaced with the AST walk.

## A second self-review finding: code uniqueness was never checked

The response above claims "107 distinct codes, none duplicated within a file".
That was measured with a per-file `uniq -d`, which cannot see two other ways the
scheme can fail, and both were unchecked:

- a code shared **across** files.  Six are: `dc8106`, `07309c`, `1c5708`,
  `780f9e`, `eb17d7`, `351c62`.  All six are the replay guards, implemented once
  in each wrapper, and each pair carries the identical message — so the sharing
  is honest today.  The risk is not the sharing but silent **divergence**
  between the two copies;
- a literal code colliding with one `G.rowcode()` derives.  The codes are 24
  bits, so with ~190 in play a collision is unlikely but not impossible, and
  nothing was watching for it.

A harness case now checks all three properties: unique within a file, cross-file
shares must carry the same message template, and no literal may collide with a
derived code.  The derived set is built from the wrapper's own constant tables,
with the `only()` field names read off the **call sites** by AST so the set
cannot go stale when a caller is added.  Current state:

    PASS  125 literal + 62 derived codes: no repeat, no cross-file drift, no collision

Mutation-checked in all three directions — each fault is injected, seen, and
reverted:

    duplicate within a file   FAIL  tools/krk_validate.py repeats 4cc025; 4cc025 means
                                   different things in different files
    cross-file drift          FAIL  780f9e means different things in different files:
                                   ['{}: DIFFERENT MEANING', '{}: line ends without mate']
    literal/derived collision FAIL  literal code 3e883c collides with a derived one
    restored                  PASS

Regression after both addenda: harness **70/70**.
