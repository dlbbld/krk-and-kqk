# Response to Codex review 21

Date: 2026-08-27.  Reviewed commit: `3bececa6` (tree `8b87cf93`).

Six findings — three P1 and three P2.  Every one reproduced here before anything
was changed, every one real, every one fixed.

## P1-1 — the shrink row's semantic check was dead against current output.  FIXED

Reproduced.  Review 20 renamed the shrink report row to carry its ledger claim,
and the rename replaced only **contiguous** occurrences.  The semantic relation
check's pattern is split across two source lines, so it was left behind, and
`if m:` then skipped in silence — the relation was never checked on current
output at all.

Codex's own probe reproduces: a genuine `QSHRINKTIE=0` report with the row's
three counts set to 8,712 / 1 / 2 — impossible, since a separation cannot
outnumber the narrowed sets it is a subset of — passed with guard `0102f5`
never emitted.  After the fix:

    [E:0102f5] shrink census impossible: 8712 consultations, narrows 1, separates 2

Two changes, not one.  The pattern is corrected, and a **missing** row is now a
problem in its own right rather than a silent skip.  And because this class of
defect is invisible by construction, the harness now checks the whole class:
every `re.search(..., full)` pattern in the validator must match the shipped
report of at least one method.

    PASS  every `re.search(..., full)` pattern matches a shipped report

Mutation-checked: retiring the wording inside that one pattern turns it red.
My first two attempts at that mutation edited strings that appear twice and the
assert caught them — which is the only reason the third one is real.

## P1-2 — a syntax error carrying a guard code was still accepted.  FIXED

Reproduced exactly.  `crashed()` recognised the runtime traceback banner only.
A `SyntaxError` prints no banner but **does** echo the offending source line, so
a guard's own literal on that line reached the oracle just as a traceback's did:

    exit: 1 | traceback banner: False | code echoed in stderr: True

The real fix is not a wider crash detector — it is that **the oracle should
never have been reading arbitrary lines**.  A guard reports itself in exactly
one shape: `<wrapper>: [E:xxxxxx] …` from a fatal exit, or `  [E:xxxxxx] …`
inside the `PROBLEMS` block.  `wrapper_codes()` now matches only those
structured rejection records.  `crashed()` is widened as well — signals, source
echoes and bare exception lines — but it is defence in depth, and I checked
that honestly: **each of its three clauses is individually redundant** against
the three probes, so none is independently load-bearing.  The load-bearing
change is the structural oracle, and that is what the mutation shows:

    (wrapper_codes reverted to the any-line scan)
      FAIL  interpreter failures are never a rejection: leaked
    (crashed reverted to banner-only)
      PASS      <- the other clauses still catch it

Three probes are committed — syntax, import and runtime exception, each echoing
`[E:6468a5]` on its own source line:

    PASS  three failure classes: crash detected, no codes read

**One correction to my own crash detector.**  Its first version scanned the
wrapper's raw stderr, including the `child stderr: `-prefixed lines the wrapper
emits precisely so producer text cannot be read as its own.  A child's
traceback then looked like a wrapper crash and eighteen cases went red.  It now
reads only the wrapper's own lines.

## P1-3 — one verdict contradicted the ledger's own rule, and labels still contradicted the boundary.  FIXED

Reproduced, and Codex's reading is right.  `67b834db` states the near-rook key
and **attributes it to the audit** — the same evidence shape as the Manhattan
key, which the ledger already calls `claimed, not established`.  Under the
ledger's own rule that an audit claiming its own authorship is not settlement,
`SETUP-NEAR-ROOK-TIEBREAK` is `claimed, not established`, not `unresolved`, and
`67b834db` belongs in its `evolution`.  The tally is **8 / 5 / 2**, exactly as
Codex derived, and 8/6/1 is withdrawn.

**The checker now encodes the settlement rule**, not just field names and
arithmetic.  A `Daniel's` row whose `credits` and `ratified` both fail to name
Daniel; a `claimed, not established` row with no recorded claim; an `unresolved`
row that does carry one; a `ratified` field holding same-commit evidence — each
is a fault.  Mutation-checked in exactly the three classes Codex showed the old
checker missed:

    blank both settlement fields     FAIL  TIGHTEN-RANKS-BEFORE-FILES: verdict Daniel's but neither credits nor ratified names Daniel
    same-commit text in `ratified`   FAIL  CONFINEMENT-RULE: `ratified` holds same-commit evidence
    a claimed row marked unresolved  FAIL  WAITING-BOX-CAGE-TIEBREAK: unresolved although a record claims it

(The first version of that checker matched "**dis**claims" as a claim and
reported two false faults; the pattern excludes it now.)

**Propagation.**  The tally is corrected in the quarter audit and the decision
packet; the quarter audit's six selectors carry their ledger claim names and
verdicts; the half-board table's **twelve** unsearched rows are now *claimed,
not established* with no owner, which is what that document's own boundary
requires; the packet's unledgered waiting key says so; and the operative
**source comments** name the ledger claim and verdict instead of asserting
audit ownership.

## P2-1 — the inventory could not preserve guard presence or channel isolation.  FIXED

Three separate gaps, all reproduced.

**A deleted guard passed.**  The inventory's only gate was "no faults", which a
deletion satisfies by lowering the total.  `tests/guard-manifest.txt` now
records all 138 codes and the check fails if one disappears — or if a new one
appears unrecorded:

    (a guard deleted)  FAIL  1 guard code(s) in the manifest no longer exist: ['2103ae']

**Alternate formatting escaped the sweep.**  The defusing check inspected
f-string nodes only; a guard rewritten with `%` or `.format()` was invisible.
Both forms are now faults — which immediately found a real one, the PGN
wrapper's aggregate refusal.  That one is legitimate: it joins problems that
already carry their own codes, and defusing them would mangle the codes the
oracle reads.  Rather than making an exception at the call site, an explicit
`own()` marker states "this text is wrapper-owned", so the check stays strict.

**Cases asserted presence, not the complete set.**  Every case now declares the
whole observed code set: its own code, plus any it legitimately co-fires,
recorded once in `ALSO` with the reason.  Four such co-fires exist and are
declared; anything else fails the case.

Binding the three graph cases to their own codes immediately caught one passing
for the wrong reason: **"duplicate contradictory record" was rejected by the
legality guard**, because the fixture's prepended record was illegal and never
reached the duplicate check.  It now prepends a genuinely legal alternative
action generated from the graph's own move list.

**What is not closed**, stated plainly: 138 codes exist and far fewer have a
focused case.  The manifest makes the set immovable and every case now binds
its complete observed set, but per-guard case coverage is not complete and this
response does not claim it is.

## P2-2 — published source identity was platform-dependent, self-attested, and incomplete.  FIXED

All three reproduced.

**Platform-dependent.**  `build_id()` hashed the raw `include_str!` bytes, so a
CRLF checkout produced a different id than the Git/LF content — the identifier
could not be reproduced from the commit, which is the one thing it exists for.
It now normalises line endings, and an independent Python computation over the
canonical bytes agrees with the binary:

    ./target/release/krk_daniel buildid   0ae55f7286480d70
    independent Python over LF bytes      0ae55f7286480d70

**Self-attested.**  The wrapper accepted any sixteen hex characters from the
child.  It now recomputes the digest itself and publishes the child's answer
only if it agrees:

    [Annotator "s.py source:DISAGREES (child said aaaaaaaaaaaaaaaa, source is 0ae55f7286480d70) …"]

**Incomplete.**  Review 20 said "all 41 artifacts regenerated"; the true
inventory is **47**, and nine carried no source identity.  That claim is
withdrawn.  `tools/regen_published_games.py` is one explicit coverage
inventory — it finds every game block, fenced or indented, reads each block's
configuration off its own headers, and regenerates it.  All 47 are regenerated
and the harness runs its `--check`:

    PASS  47 published games, 0 stale, source id 0ae55f7286480d70

The nine previously unbound games regenerate with **exactly the mate lengths
the documents already claimed** — 32, 23, 14, DOES-NOT-MATE, 13, 13, 14,
DOES-NOT-MATE — an independent confirmation those historical blocks were
accurate.

## P2-3 — the game-evidence gates accepted prose and artifact false greens.  FIXED

Reproduced.  The notation scanner recognised only numbered SAN and exempted any
fenced or indented text without checking it was a game.  It now exempts a block
only when it **parses** as a complete game, and scans for unnumbered SAN too.
Two bare tokens it had missed are gone from the prose.

Turning it on found 90 hits in one file — every one a false positive from my
own fence regex, which required a bare ` ``` ` opener and so mis-paired
language-tagged fences with later closers, hiding real games.  Fixed, and
mutation-checked in three directions: unnumbered SAN in prose, numbered SAN in
prose, and a fenced block that is not a game.

The positive-artifact predicate had two independent false greens, both real:
python-chess supplies **default** roster headers, so a record that never wrote
one passed; and the zero-ply case searched `str(game)`, so the no-action phrase
in the Event header passed with no comment at all.  It now inspects the **raw**
header set, requires `Annotator` with a well-formed source id, and requires the
no-action marker as a parsed movetext comment:

    Codex's 12-byte noise              -> 'no raw Event header (python-chess would supply a default)'
    no raw headers, parser defaults    -> 'no raw Event header (python-chess would supply a default)'
    no-action phrase only in Event     -> 'zero plies and no parsed no-action comment'
    genuine mating artifact            -> None
    genuine no-action artifact         -> None

## Regression

    selftest                                     PASSED
      --daniel:  175168/175168, mean 16.374, worst 33
      --quarter: 175168/175168, mean 21.185, worst 32

    --quarter full   100.0000%, over fifty 0, mean 21.185, worst 32
    --daniel  full   100.0000%, over fifty 0, mean 16.374, worst 33
    ties             every "NOT unique in" row 0, both methods
    cargo test       47 passed, 0 failed
    validators       --quarter exit 0, --daniel exit 0
    broken configs   --daniel --no-herd --no-tighten   exit 1, no traceback, PROBLEMS, guard 464e28
                     --daniel --no-manhattan           exit 1, no traceback, PROBLEMS, guard 464e28
                     --quarter --no-mate1              exit 1, no traceback, guard c69f74
    harness          76/76
    artifacts        47 published games replayed in python-chess, 0 problems

**Action maps byte-identical to the reviewed commit** — quarter
`f8b480a92b721025…`, half-board `a8372db6b47d72ef…`.  The source edits changed
the build-id computation, report wording and comments: **0 moves changed.**

A note on that broken-configs table.  My first measurement of it reported
`PROBLEMS=0` for all three, and I nearly wrote that down.  The cause was zsh not
word-splitting an unquoted parameter, so each configuration arrived as a single
argument and every run exited 1 on "name exactly ONE method".  Exit code right,
reason wrong — the same shape as the retraction in review 20, caught this time
because the guard code did not match the guard the row was about.

## What this leaves

The through-line of this review is narrower than the last one: **a check that
reads more than it should.**  The reason oracle read any line carrying a code;
the notation scanner read any fence as a game; the positive predicate read
parser defaults as headers; the crash detector read the child's stderr as the
wrapper's.  Each fix is the same move — name the exact channel the evidence is
allowed to come from, and read only that.
