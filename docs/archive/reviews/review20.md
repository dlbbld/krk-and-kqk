# Codex review 20 — independent re-review of the Review 19 response

Date: 2026-08-27

Reviewed remote branch: `origin/the-hard-work-claude-krvk`

Reviewed commit: `2b93bd3fe4a40fa8276cbf943a100ea2a9955e02`

Reviewed tree: `04395661faa2ae3933858055af1ba29a3987423e`

Freshly rebuilt release executable SHA-256:
`4823c2c061e3b9ffb9f2692d903c9f1711e6e298d166c407dbea213fddbaf6e1`

## Verdict

The shipped quarter and half-board action maps reproduce byte for byte.  A
fresh build, regressions, self-test, exhaustive reports, independent graph
reconstruction, and wrapper validation found no action-map, legality, or
fifty-move-budget regression.  **No finding remains against either shipped
policy map at this commit.**

The environment and preset repairs are complete, and the addendum defuses the
four raw interpolations independently exposed before it arrived.  The response
is not a complete repair, however.  Its mechanical `q()` sweep makes three
guard branches raise `ValueError`, and the reason oracle can count a guard tag
printed in the resulting traceback as if the guard had completed.  The new AST
case checks call syntax rather than defusing behaviour; one raw debug channel,
two conflated dependency checks and six uncoded graph guards also remain.  The
second addendum's code inventory omits two emitted derived codes and compares
only the first source-string fragment of shared messages.  The provenance
derivation duplicates and bundles claim identities, unsupported
categorical labels remain in the operative documents and executable report,
and the ledger contradicts both its six-field semantics and its claimed
complete history search.  The new decision-line packet claims coverage it
cannot provide for a zero-action decision.  Both new game publications repeat
move notation outside a complete PGN at the point of use, and their
producer-binary hash cannot be tied to the reviewed executable.  Finally, the
positive PGN regression checks markers rather than a parsed artifact.  There
are **five actionable findings: two P1 and three P2**.

| Review 19 item | disposition |
| --- | --- |
| P1-2, intended rejection reasons | **incomplete** — the addenda fix four raw sites and add a partial uniqueness check, but break three numeric diagnostics; a traceback falsely satisfies the code oracle, one raw debug channel remains, and dependency/graph guards are still conflated, uncoded or absent from the inventory |
| P1-4, provenance | **incomplete** — the published total is not mechanically derived from one-row-per-claim records, unsupported owner labels remain, and the schema/history promises are false |
| P2-6, environment scrub | **fixed** — the current 59-name sets are exact and the case-normalised Python paths reproduce |
| P2-9, preset order | **fixed** — the committed test covers all three evidence surfaces and the broader six-permutation sweep is byte-identical |
| New game publications | **incomplete** — the decision packet covers 9/10 decisions and 10/11 controls while claiming every item; both publications repeat bare move notation outside a complete PGN at the point of use and name an unretained producer binary rather than the reviewed executable |
| Positive PGN cases | **incomplete** — non-empty output is required, but marker-shaped malformed text still passes |

## Findings

### P1-2 — the addendum's guard sweep crashes three branches and the oracle accepts a traceback

The addendum at `docs/review19-brief.md:209-245` correctly identifies and
defuses the formerly raw graph-record, unrequested-position and probe-output
paths.  Its broader rewrite also defuses the independently exposed worst-root
path.  The replacement sweep is too mechanical.  `q()` returns a string at
`tools/krk_validate.py:121-129`, but the sweep changed three numeric
formats to `q(value):.4f` at `tools/krk_validate.py:374,378,917`.  Each affected
branch raises `ValueError: Unknown format code 'f' for object of type 'str'`
before its structured problem is appended.  The addendum's reported
`--daniel --no-manhattan` exit one at `docs/review19-brief.md:237-238` is this
line-374 crash, not a structured negative-control rejection; `--daniel
--no-q6` crashes at the same point.

The official reason oracle then hides one of those crashes.  With only the
committed percentage mutation selected, the validator reached line 378 and
exited on that traceback rather than on guard `6468a5`.  Python printed the
source line containing the literal `[E:6468a5]`; `wrapper_codes()` scans every
non-child-stderr output line at `tests/evidence_harness.py:110-136`, extracted
that source literal, and `matches()` accepted it.  The focused official command
therefore printed `PASS  percentage mutated` and `codes: 6468a5`, while the new
AST case also printed PASS.  This is the exact wrong-reason false green the
response says is closed.  On a runtime that omits traceback source text, the
same case instead goes red for a missing code; neither outcome tests the guard.

The AST check at `tests/evidence_harness.py:636-669` establishes only that each
direct formatted value in four narrowly named sinks is syntactically a call to
bare `q()`.  It counts **261/261** such values (176 validator, 70 PGN, 15 graph)
and confirms the addendum's +86 call delta, but an identity-body mutation to
all three `q()` functions still passes.  So does a raw producer interpolation
expressed with percent formatting.  It does not test `q()` behaviour, aliases,
precomputed messages, keyword arguments, alternate formatting or `print`.

That last omission is live at `tools/krk_validate.py:211-214`: under inherited
`KRKDEBUG`, `rule_census()` prints child stderr raw.  A process probe supplied
`producer [E:6468a5]`, returned the unrelated `68a4f0` failure, and still made
`wrapper_codes()` expose `6468a5`.  The harness strips only the 59 named method
controls at `tests/evidence_harness.py:30-35` and passes other environment
values into wrapper runs at lines 101-107, so this channel reaches the oracle.

The one-code-per-guard discipline is also incomplete.  Nonzero-only and
stderr-only probes both returned `68a4f0` from `rule_census()` at
`tools/krk_validate.py:211-214`; the same two probes both returned
`child-failed` from the graph loader at `tools/krk_graph.py:221-224`.  Its six
parse and semantic guards at `tools/krk_graph.py:243,247,251,264,268,274` have
no structured codes.  Their committed cases at
`tests/evidence_harness.py:517-534` merely test `bool(problems)`: disabling the
malformed-record append left the coverage problem, and that case still passed.
The narrower `qrulelabels` split is sound: status and stderr independently emit
`06ff21` and `f15349`, and injected rival tags are defused.

The second addendum at `docs/review19-brief.md:247-280` correctly withdraws the
unsupported 107 count and adds three useful static consistency checks.  Its
reported **125 literal + 62 derived** universe is incomplete, however.  The
validator's `EXPECTED_ROWS` table at `tools/krk_validate.py:170-197` contains
the `Evade/Check` label, and the executable guards at lines 658 and 662 derive
`360c0e` and `46943e` from it.  The harness hard-codes only eight other labels at
`tests/evidence_harness.py:617-619`, so the actual emitted derived universe has
64 values.  An in-memory mutation adding literal `46943e` still leaves its
literal/derived collision test green.  It also collapses derived origins into a
set at lines 610-627, so it cannot detect two derived origins colliding with one
another: a mutation making all 64 `rowcode()` origins return one value reported
one derived code and zero faults.

The literal inventory at `tests/evidence_harness.py:600-601` also accepts only
six-hex identifiers, while the operative oracle at lines 110-123 additionally
accepts `child-failed` and `child-stderr`.  `child-failed` is shared by three
different checks and messages at `tools/krk_validate.py:304`,
`tools/krk_pgn.py:208` and `tools/krk_graph.py:224`; the new within-file and
cross-file checks never see it.  The addendum therefore lists six shared codes
while omitting a seventh identifier that the oracle actually consumes.

The cross-file comparison is partial too.  Its message regex at
`tests/evidence_harness.py:603-604` stops at the first closing source quote.
For a multi-part shared diagnostic such as `07309c` at
`tools/krk_pgn.py:336-337` and `tools/krk_validate.py:1009-1010`, it never sees
the continuation fragments.  Changing the later message text in one copy still
passes.  The same message map ignores the `return None, "code"` identities that
the literal inventory includes, so sharing a PGN literal with validator return
code `68a4f0` also produces zero faults.  The second addendum's three mutations
include a within-file duplicate, but its cross-file mutation exercises only a
first-fragment drift and its collision mutation only an enumerated derived
code.  The claimed 70/70 therefore does not close these gaps.

A complete independent inventory found no collision in the current production
values and no current full-template drift among the six shared hex codes.  The
true present universe is 125 hex literals plus 64 derived values, all 189
distinct, plus the two named tags consumed by the oracle.  The finding is that
the committed checker cannot preserve that property under the omitted mutation
classes, not that a current production collision already exists.

Format numeric values before defusing them, and make the oracle consume a
dedicated structured reason channel rather than arbitrary process text.  Add a
runtime rival-tag injection test for each `q()` implementation; defuse or
remove the debug echo; split status from stderr; give every graph guard a
distinct wrapper-owned code; derive every dynamic identity and full message
template from the actual AST rather than a manual label subset; and bind each
arm with a single-mutation test that also asserts other cases' codes are absent.

### P1-4 — the provenance derivation duplicates and bundles claims, while unsupported owner labels remain operative

The response says the ledger has one row per ownership claim, mechanically
derives 15 verdict entries over 13 rows as 8 Daniel-attributed, 5 unresolved
and 2 claimed-not-established, and removes categorical labels from the
operative documents at `docs/review19-brief.md:86-127`.  The row identity,
derivation and propagation claims do not hold.

`docs/provenance-ledger.md:76-85` records the confinement rule as
Daniel-attributed and its wider geometric entry test as unresolved.  Lines
138-147 repeat the same confinement-rule ownership claim and count it a second
time.  Lines 127-136 also repeat the side-order claim already recorded at
lines 32-41.  Counting every verdict phrase actually present gives **16**
entries: 8 Daniel-attributed, 6 unresolved and 2 claimed-not-established.
Removing the two explicit cross-row repeats gives **14 under the ledger's
current grouping**: 7, 5 and 2.  Conversely, splitting the bundled targets and
vertical-leg ownership at lines 127-136 into two atomic claims makes the unique
total happen to equal **15 = 8 + 5 + 2**.  The ledger does not perform that
atomisation: its coverage explanation at lines 192-196 recognises only two
split rows, omits the side-order verdict carried by lines 127-136, and reaches
eight Daniel-attributed entries by counting the repeated confinement row.
Therefore the published total may be numerically recoverable under an unstated
grouping, but it is not mechanically derived from the advertised
one-row-per-claim records.  That unsupported 8/5/2 derivation is repeated at
`docs/krk-quarter-method-audit.md:856-859`, while
`docs/for-daniel-open-decisions.md:10-29` carries incompatible scope arithmetic:
it calls the list six items but classifies 3 + 2 + 2 entries.  This contradicts
the packet's six-item framing and its claim that only the ledger publishes
provenance counts.

Unsupported categorical labels remain in the exact tables the brief says were
normalised:

- `docs/krk-quarter-method-audit.md:901-902,1014,1016-1017,1019,1043-1049,1121`
  still assigns disputed selectors categorically, although lines 1054-1070 say
  none of the audit attributions is established;
- `docs/krk-daniel-method-audit.md:604-609` says every unsearched row must remain
  claimed-not-established, but lines 621-632 and 638 assign owners to many rows
  the ledger has not searched; the same stale categorical framing also remains
  at lines 141-157, 409-417 and 451-456; and
- `docs/for-daniel-open-decisions.md:180-197` categorically assigns the
  half-board waiting key even though no ledger row covers it, while lines
  210-217 say every label comes from the ledger.  Lines 91-92 also say
  introduction answers ownership, directly contradicting the settlement rule
  restated at lines 231-237; and
- `docs/for-daniel-decision-lines.md:387-390,433-436` and
  `docs/for-daniel-open-decisions.md:51-53,160-161,176-178` categorically call
  the two unledgered half-board composite tie-break sets Daniel's keys.  The
  half-board audit's own boundary at `docs/krk-daniel-method-audit.md:604-609`
  requires unsearched applications to remain claimed-not-established.

The issue reaches executable evidence, not only prose.  The shipped report
still prints categorical audit ownership for the unresolved shrink key and the
claimed-not-established near-rook key at
`src/bin/krk_daniel.rs:3564-3569,3633-3636`; related source comments retain the
same unsupported claim at lines 2519-2523.  Those report rows are then parsed
as expected evidence by `tools/krk_validate.py:170-180`.

Give every atomic ownership claim a stable identity and one ledger row, derive
totals mechanically after deduplication, and drive every audit table, decision
page, source comment and emitted report label from that row's verdict.  No
categorical owner should remain where `credits` and `ratified` do not settle the
claim.

### P2-4 — the ledger's six-field and complete-search promises are only structural

There is real schema progress: all 13 physical headings contain all six field
names.  The meanings are not applied consistently.  `ratified` is defined as
a **later** acceptance record at `docs/provenance-ledger.md:12-19`, but the
field says `same commit` at lines 82, 111, 122, 144, 155 and 166.  Same-commit
attribution belongs in `credits`; absent a later record, `ratified` is empty.

The ledger also says every `introduced` cell was located with exact
`git log --all --reverse -S` history at lines 26-28, while the near-rook row at
line 175 says the introduction was not located.  Independent history search
found the key-order lineage: `977683cc` introduced near-rook as the
direct setup ordering, `77505a69` placed cage size ahead of it, and `e52bb840`
placed the centre key ahead while retaining near-rook at lower priority;
`6a512161` later added the `QSETUPNEAR` control and instrumentation.  The
current executor is at `src/bin/krk_daniel.rs:2514-2532`.

Move same-commit evidence into `credits`, reserve `ratified` for a later record,
record the located near-rook introduction and evolution, then reassess that
row's verdict against the located introduction/evolution and the exact scoped
credit text.  The other named introductions and evolutions checked in this
review agree with history; the finding is limited to the contradictory fields
above.

### P2 — the new game publications overstate coverage, repeat bare moves and leave producer identity unbound

The open packet contains ten distinct decisions and eleven controls: seven
quarter-board decisions at `docs/for-daniel-open-decisions.md:60-80`, plus
three half-board decisions and four controls at lines 154-165.  The new line
file has ten control sections at
`docs/for-daniel-decision-lines.md:19,65,111,157,203` and
`docs/for-daniel-decision-lines.md:249,295,341,387,433`, but these cover only
nine distinct decisions: the one transfer decision is presented twice and
`QSETUPNEAR=0` is absent.

That omission directly contradicts the promise that **every item** has a root
where the shipped and control methods differ and both complete games at
`docs/for-daniel-open-decisions.md:38-41` and
`docs/for-daniel-decision-lines.md:3-6`.  The packet itself says the omitted
near-rook control changes zero baseline actions at
`docs/for-daniel-open-decisions.md:75-80`, so the promised differing root
cannot exist.  The accurate coverage is **10/11 controls over 9/10 decisions**,
with the zero-action near-rook decision explicitly excepted.  Commit
`d3ceceb`'s message acknowledges that exception and says the item states it,
but neither document does; the same message also calls the packet ten controls.

The packet also puts a concrete waiting-move comparison in prose at
`docs/for-daniel-open-decisions.md:49-52` without either complete PGN in that
document.  A global link to another file at lines 38-41 does not satisfy the
binding select-and-paste rule at the move mention.  The line file likewise
repeats bare SAN summaries outside its generated blocks at
`docs/for-daniel-decision-lines.md:27,73,119,165,211,257,303,349,395,441`.
The new half-board rule section repeats the same defect at
`docs/krk-daniel-method-audit.md:177,197,217,237,257,277,297,317,337`.
Commit `2b93bd3` nevertheless calls its 29-file result a clean binding-rule
sweep.  The invoked sweep at `tests/evidence_harness.py:700-723` checks only the
forbidden-language regex, not the complete-PGN rule, so it cannot support that
claim.  Commit `d3ceceb`'s own message also repeats a bare comparison outside
generated PGNs.

The 29 fenced artifacts themselves are sound.  Independent python-chess
parsing found zero parser errors or trailing records; all starts are valid
three-piece roots, all moves are legal, 28 games end in checkmate with the
stated result and White-action count, and the remaining record is the stated
zero-ply no-action case.  For the decision-line packet, twelve independently
generated exact-head action maps contained 175,168 records each.  Direct replay
found zero method mismatches over 396 White actions and zero longest-defence
mismatches over 377 Black replies; all root values matched.  Its ten control
deltas independently reproduce as 324, 1,000, 980, 88, 20, 12, 208, 208, 4,020
and 180.  Excluding `Annotator`, the nine added half-board games' semantic
headers and movetext regenerate from the exact executable.  Their complete
action map has 175,168 records; a 175,168-record `qrule` stream has zero
malformed, missing, duplicate or action-disagreeing rows and exactly reproduces
the published 82,196/52,540/21,548/7,284/4,944/4,420/1,008/1,008/220 histogram.
Direct replay found 0/92 White-policy mismatches and 0/83 longest-defence
mismatches, with every selected root value and section label matching.

That semantic verification does not close artifact provenance.  All 29
`Annotator` headers identify producer binary prefix `76f026eec96a3d06`.  The
decision-line occurrences are at
`docs/for-daniel-decision-lines.md:38,56,84,102,130,148,176,194,222,240` and
`docs/for-daniel-decision-lines.md:268,286,314,332,360,378,406,424,452,470`.
The half-board occurrences are at
`docs/krk-daniel-method-audit.md:186,206,226,246,266,286,306,326,346`.  That
binary is not retained or otherwise locatable, while the fresh exact-head
executable identifies
`4823c2c061e3b9ff`.  The games match the reviewed policy at these roots, but the
files' named producer executable cannot be tied to the reviewed commit.

Qualify the coverage promise as action-changing controls, state the omitted
zero-delta decision and exact coverage counts, and remove the redundant SAN
summaries from both publications.  If a move comparison remains in the open
packet, place both complete generated PGNs there at the point of use.  Regenerate
from the exact reviewed executable or retain enough build provenance to
reproduce and bind the named producer binary.  Rename the current narrow sweep
as a forbidden-language check and add a separate complete-PGN-at-point-of-use
check before claiming the full binding rule passes.

### P2 — positive PGN cases still do not require a parseable artifact

The positive predicate at `tests/evidence_harness.py:346-361` counts one
`[Event ` substring and looks only for one of two body substrings.  It never
parses stdout, despite its comment calling the result parseable.  In an
end-to-end scratch mutation, the current renderer performed its genuine child
and graph verification, then emitted only the two searched markers as **12
bytes** of malformed text and exited zero.  The predicate accepted it.
Python-chess read that payload as an empty default-header game with no real
Event header and no movetext.  Thus the committed regression rejects a
zero-byte renderer but still goes green for marker-shaped noise.

Parse all positive stdout with `chess.pgn.read_game`, require exactly the
expected number of complete records, an empty parser-error list and no trailing
non-whitespace data.  Assert the mandatory headers plus at least one parsed ply
or the parsed explicit no-action comment.  The current production renderer uses
python-chess and the genuine positive cases pass; this finding concerns the
false-green regression boundary, not a claim that current production output is
malformed.

## Independently verified closures and regressions

### Shipped policies and build

- The final `45e30e4..2b93bd3` remote delta changes only
  `docs/for-daniel-decision-lines.md` and
  `docs/for-daniel-open-decisions.md`, plus
  `docs/krk-daniel-method-audit.md`; every implementation, tool and test blob
  used below is unchanged.  The affected authored-file forbidden-language sweep
  was independently rerun at the reviewed head over 29 files with zero forbidden
  terms.
- A fresh WSL release build produced a 1,339,016-byte executable with the
  SHA-256 above.
- `cargo test --release` passed 47 tests with zero failures and one unrelated
  ignored test.  The mode suite also passed 5/5 with an active genuine control
  beside unrelated `QUIET_HOURS`.
- `selftest` enumerated 175,168 legal roots and printed `SELFTEST PASSED`.
  Quarter converted 175,168/175,168 at mean 21.185 and worst 32; half-board
  converted 175,168/175,168 at mean 16.374 and worst 33.
- The quarter action map contains 175,168 records and has SHA-256
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`.
  The half-board action map contains 175,168 records and has SHA-256
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
  Both are byte-identical to the reviewed parent.
- Both exhaustive reports had zero illegal outputs, zero failures and zero
  over-budget roots.  All 17 emitted uniqueness or undetermined counts were
  zero.
- `krk_validate.py --quarter` and `--daniel` both exited zero and accepted
  400/400 generated games.  The reconstructed action-map digests begin
  `dfd01b7b0c726f17` and `e931c4498432e0d7`; worst clocks at mate were 63 and
  65 of 100.
- Direct graph reconstruction of the half-board `--no-q6` negative map found
  digest `f0de68ff18b59e5c` and 80,720 non-winning roots.  The current validator
  does **not** complete that negative control: it crashes at line 374 on the
  broken numeric format described in P1.

### Review 19 repairs independently reproduced

- **Environment:** static extraction found exactly 59 Rust control names.
  That set exactly equals `tests/modes.rs` and `G.CONTROLS`; the shared Python
  helpers preserve unrelated Q-shaped names and recognise genuine controls in
  mixed case.  The exact reviewed docs head adds one file to the
  forbidden-language sweep; its 29-file result remains zero hits.
- **Preset order:** the committed three-surface comparisons pass.  A broader
  sweep of all six orders of the two presets and the Manhattan ablation produced
  byte-identical census, action-map and full-report streams in every order.
- **Reason-code narrow closures:** the `qrulelabels` status and stderr arms emit
  distinct `06ff21` and `f15349` codes, and disabling each arm makes its own
  case fail.  The four focused census-authentication guards likewise depend on
  their intended per-row or per-root codes.  The addendum's +86 direct `q()`
  calls are present and its four previously raw paths are defused.  The complete
  official harness independently reported 70/70.  Its focused percentage case
  nevertheless labels the line-378 traceback as the intended rejection; the P1
  finding above delimits why that total is not valid reason-binding evidence.
  The new uniqueness case also passes its current inventory, but omits two
  emitted derived codes and later fragments of shared multi-part diagnostics.
- **Provenance narrow closures:** every physical ledger row has all six fields;
  the other named introduction/evolution commits checked against history; and
  `4e5fd0c4` added the waiting-key control rather than the underlying key.  The
  P1 and P2 findings concern duplicate claim identity, propagation, field
  semantics and the ledger row still marked unlocated despite locatable history.

## Evidence boundary

This review changed no implementation or method document.  Temporary producer
mutations, reason-code probes, renderer mutations, history queries, exhaustive
streams, fresh build targets and virtual environments existed only for this
audit and were removed.  Experimental false-green probes are evidence about
the wrappers and harness, never about either shipped policy.  No illustrative
game is included.
