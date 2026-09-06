# Review 12 — independent re-review of the Review 11 response

Date: 2026-08-24

Reviewed commit: `d675fb5a34b5907738b501d85b50becf5bb81cff`
(`Act on Codex review 11: ten findings, ten fixes, and a provenance retraction`),
tree `bb413e0fed727fee0846d3003d9d3282a0f138c9`.

The independently rebuilt Linux release binary has SHA-256
`00f808cd8d258cc78d27fbf03baa1d3ca644a29e243c6c6e686cc51dc46381c7`.
I reviewed the detached remote head, including the history cited for ownership
claims, and changed no implementation or method document. This file is the only
review output.

## Verdict

Both shipped controllers remain universal, legal, symmetric under their stated
frames, and inside the fifty-move budget. Their action maps are byte-for-byte
unchanged from Review 11. The q6, transfer, explicit-no-action, negative-record,
identity, and principal control measurements also reproduce.

The response is nevertheless not complete. I found **seven P1 findings and four
P2 findings**. The most fundamental is an evidence-boundary error in the new
headline: 2,412 / 1.38% is the correct union of six action-map deltas, but it is
not a measured provenance share or choice-point share. Several promised
provenance corrections also remain contradicted in operative text, and two
supposedly fail-closed evidence paths still accept output from failed or
arithmetically impossible diagnostics.

## P1 findings

### P1-1 — 2,412 / 1.38% is action sensitivity, not the “size” of audit authorship

The following claims turn a union of control deltas into a provenance measure:

- `docs/krk-quarter-method-audit.md:840-841,868-870,917,1042-1046`;
- `docs/for-daniel-open-decisions.md:27-29`;
- `docs/review11-brief.md:9-10,53-64`.

The delta arithmetic reproduces exactly:

| control | baseline actions changed |
| --- | ---: |
| `QLSIDE=rev` | 980 |
| `QSHRINKTIE=0` | 1,000 |
| `QCONFINE=cageonly` | 88 |
| `QORD=danielonly` | 324 |
| `QWAITSEL=strict` | 12 |
| `QWTIE=box` | 20 |

The six sets sum to 2,424. Their only overlap is the 12 no-action roots in the
two Wait sets, so the union is **2,412 / 175,168 = 1.376963829%**. That is a
sound baseline-versus-control action-delta result.

It is not the number of shipped decisions at which an audit-authored comparator
participates. Several selector controls leave other Daniel-authored keys active,
and agreement with those keys hides comparator activity:

- the comparator the response classifies as audit-authored separates candidates
  in **2,512 of 8,712 actual shipped shrink outputs**; `QSHRINKTIE=0` changes only 1,000
  because Daniel’s tie-break independently selects the same action in the other
  1,512;
- Manhattan separates candidates in **2,400 of 3,744 actual shipped close-in
  outputs**; the binary’s 2,440 count is consultations, of which 40 fall through
  to another rule. `QORD=danielonly` changes only 324 because Daniel’s opposition
  key and global tie-break remain;
- those two disjoint shipped branches alone contain **4,912 comparator-separation
  outputs, or 2.804165%**, already more than 2,412;
- shipped instrumentation additionally says setup-near separates tied candidates
  in **1,760** direct-setup outputs, although `QSETUPNEAR=0` changes no action
  because the remaining tie-break recreates every choice.

Comparator-separation is not automatically a provenance percentage either. It
is a different evidence level. The defensible label for 2,412 is “actions changed
by these six particular controls.” Calling it the honest size of the method that
is not Daniel-authored conflates action sensitivity, rule participation, and
ownership. The document should report those separately and should not infer one
from another.

### P1-2 — three promised provenance repairs remain contradicted at authoritative locations

The Review 11 response says these locations were corrected. They were not:

1. `docs/krk-quarter-method-audit.md:117-126,642-648,665-669` still calls the
   L target ordering and vertical-first leg ordering audit-authored. The corrected
   provenance at `docs/krk-quarter-method-audit.md:801,853-866,912-915` says
   centre-file-first and vertical-first are Daniel-authored, while only the
   distance ordering between the two fallback side squares is audit-authored.
   `docs/review11-brief.md:65-68` says the audit was rewritten around that
   correction.
2. `docs/krk-quarter-method-audit.md:817` still prices the confinement extension
   at 92 actions with the confounded `QCONFINE=off`. The isolating result is 88
   with `QCONFINE=cageonly`, correctly stated at lines 153-162 and 833. The four
   extra actions are inside Daniel’s real-cage branch. The response explicitly
   says the provenance row uses 88 at `docs/review11-brief.md:119-123`.
3. `src/bin/krk_daniel.rs:4340-4344` still says the ranks-before-files tighten
   key was applied to that choice by the audit. The corrected method provenance
   at `docs/krk-daniel-method-audit.md:414,420-426` and introducing commit
   `6538dd9b26c5fd45fc6c6f40c32d5ffeaa7b51f8` identify it as part of Daniel’s
   tighten rule. `docs/review11-brief.md:145-147` says the source comment was
   corrected; blame confirms the contradictory comment from `175b2fde` was left
   untouched.

The `QLTORD=rev` 72,076-action delta, `QLLEG=horiz` 47,288-action delta,
isolated-confinement 88-action delta, and `QTIGHTTB=0` 6,916-action delta all
reproduce. The failures are provenance and documentation failures, not numerical
or controller failures.

### P1-3 — the announced introducing-commit standard was not implemented

`docs/review11-brief.md:37-43,192-196` establishes the remedy for repeated
ownership errors: every ownership claim must name the introducing commit, and
the response says the provenance table now does so for each entry.

It does not. The 24 ownership rows at
`docs/krk-quarter-method-audit.md:797-820` cite an introducing commit for only the
L route and the waiting-move tie-break. The shrink row mentions `6538dd9b` only
as a contrast with the half-board method. Setup-near, the quarter shrink
ordering, the confinement extension, Wait’s second path, Manhattan, and almost
all Daniel-attributed rows provide no introducing-commit evidence in the table.

History does support the newly isolated L-side conclusion. Commit `977683cc`
records centre-first, vertical-first, and the side squares as fallback, while no
searched record orders the two side squares against each other. `QLSIDE=rev`
changes exactly 980 actions, and every changed root has both side targets
available at unequal rook distances. The issue is that the response’s new
history-based standard was applied to that one disputed key rather than to the
ownership table it declares complete.

### P1-4 — the “all eight controls” inventory names the wrong entry selector

`docs/krk-daniel-method-audit.md:440-447` claims all eight half-board choice
sites are mapped to their controls, but assigns the 4,944-entry-rook selector to
`QPASSTB`.

That variable occurs only at `src/bin/krk_daniel.rs:4545` and controls Pass
attack safety, as the same document correctly explains at lines 238-240. The
entry selector is controlled by `QTIE=sq` at source lines 4694-4699 and `QPICK`
at lines 4715-4721.

Independent exhaustive measurements make the mismatch observable:

- `QPASSTB=0`: 0 action changes; entry diagnostic remains 4,944 / 0;
- `QPICK=norank`: 0 action changes, but 152 entry choices become unresolved;
- `QPICK=wk`: 928 action changes, 280 reported entry ties, still universal,
  mean 16.375 and worst 33;
- `QTIE=sq`: 152 action changes; this older raw-square branch bypasses the
  entry diagnostic rather than measuring the active key in place.

Thus `docs/review11-brief.md:139-143` is still wrong when it says all eight sites
are listed with their controls. The waiting selector is now priced correctly;
the entry selector’s control remains misidentified in the published inventory.

### P1-5 — the validator accepts impossible censuses as an “exact schema”

`tools/krk_validate.py:197-229` allowlists diagnostic shapes. The supposed exact
schema at lines 311-333 requires live row spellings and cardinality, but it does
not require the allowed approach row, forbids neither that row nor the four dead
quarter rows under either method, and does not validate the rule-row arithmetic.

All of these controlled single mutations exited 0 and still reported 400/400:

- append a syntactically valid dead-quarter-rule row under quarter;
- append that quarter-only row under half-board;
- append a syntactically valid approach row under either method;
- replace every emitted quarter rule count with zero;
- replace every emitted half-board choice count with zero;
- report one consultation and 999,999 ties in a live row, under either method.

A duplicated required live row correctly rejects. That proves the new logic
enforces some row cardinality, not the full per-method schema or arithmetic truth
claimed at `docs/review11-brief.md:102-110,200-201`. In particular, “present,
unique and arithmetically consistent” is not established by validator success.
Either reconstruct the censuses independently, or enforce every emitted row,
forbid every non-emitted row, and check at least ties ≤ consultations plus the
method-specific totals and partitions.

### P1-6 — the PGN wrapper trusts its label whitelist from a failed subprocess

`tools/krk_pgn.py:23-27` runs `qrulelabels` and returns stdout lines without
checking the child’s return code or stderr. Every other evidence-producing child
mode in the wrapper treats either condition as fatal.

With a controlled child that proxied genuine output but made `qrulelabels` also
write a fatal diagnostic to stderr and exit 7, both of these still exited 0 and
rendered artifacts:

- a genuine positive quarter record;
- a genuine half-board explicit-no-action negative record under
  `--no-entry4 --allow-nomate`.

The label list is the trust anchor used by `parse_qrule_record()` at lines 30-49.
Output from a call that explicitly failed cannot establish that whitelist. The
committed child-injection stub at `tests/evidence_harness.py:281-296` does not
proxy genuine `qrulelabels`, and its malformed response is rejected by the
earlier graph binding before `parse_qrule_record()` is reached. The failed-call
path therefore has no parser regression case.

### P1-7 — the binding sweep is false-green and the response adds two violations

`docs/review11-brief.md:165-173` says the count of the two prohibited whole-word
pronouns is zero across every authored file and that a harness enforces the
claim. The response itself contains two matches at line 168.

The harness at `tests/evidence_harness.py:361-377` reads only stdout from
`git ls-files` and never checks its return code or stderr. In the required
disposable worktree, the documented WSL run produced return code 128, an empty
file list, and a fatal Git-path diagnostic. The harness then reported zero hits
and contributed a false PASS to 37/37.

Running the same 19-file selection through Windows Git in the same disposable
worktree finds the two matches in `docs/review11-brief.md`. Using the broader tracked `*.md`, `*.py`,
and `*.rs` metric from Review 11 gives **162 occurrences in 33 files**, not zero.
The test must fail on Git errors, and its scope must match the scope of the claim.
The response document must also obey `CLAUDE.md:4-17` rather than quote the
prohibited forms while declaring them absent.

## P2 findings

### P2-8 — the “every switch/every live key” quarter inventories omit new controls

`docs/krk-quarter-method-audit.md:732,741-749` says every quarter-reaching switch
is listed, but omits:

- `QLSIDE=rev`, which changes 980 actions;
- `QSTALE=0`, which changes 56 actions and leaves 6,780 / 175,168 converted,
  56 direct stalemates and 168,332 loops.

The “every live key now has a control” table at lines 872-889 also omits the
side-to-side key and `QLSIDE` from its L-route row. The advertised source control
list at `src/bin/krk_daniel.rs:2528-2535` likewise omits `QLSIDE`, although the
control is live at lines 2235-2237. These lists became stale in the same commit
that added the new control.

### P2-9 — the executable tests can certify an unrelated always-failing file

The no-binary early return is gone, but `binary_under_test()` at
`src/bin/krk_daniel.rs:7485-7501` selects the first existing
`CARGO_TARGET_DIR/{release,debug}/krk_daniel` without binding it to the current
build. The two tests at lines 7504-7533 assert only that every invocation returns
nonzero.

Exact reproduction: point the preferred release path at `/bin/false`, then run
`cargo test --bin krk_daniel` with that target directory. Cargo builds the
current test harness, the helper selects `/bin/false`, and all 9 tests pass,
including the purported 703 mode-pair invocations and method-conflict test.

The repair therefore prevents an absent executable from passing, but not a stale
or unrelated executable. Bind the test to a Cargo-built current binary and
assert the expected conflict diagnostic rather than any nonzero exit.

### P2-10 — QWCTRL’s printed figures are correct despite variant-blind instrumentation

The live selector uses the active `QWCTRL` key at
`src/bin/krk_daniel.rs:4529-4555`. The counter below it does not literally reuse
that key:

- the cross-side `kk` closure at line 4564 always uses baseline keys and ignores
  both deletion and inversion;
- the stay-side `k` closure at lines 4561-4563 recognizes deletion only, treating
  inversion as baseline.

Independent enumeration of the actual effective keys nevertheless gives the
published results on the current domain: deletion has 672 ties and inversion
has zero, while inversion changes 816 actions. The graphs also reproduce:
30,344 wins and 144,824 failures, comprising 144,768 pure loops, 48
forced-stalemate predecessors and 8 direct stalemates; winning-root mean 9.428,
worst 14.

No published number is wrong today. The comment at lines 4556-4560 claiming the
counter and controller agree structurally is wrong, and a future candidate-set
change could make the counter report false variant evidence. Derive the census
from the same active key used by the sort.

### P2-11 — two half-board method summaries still contradict their own details

`docs/krk-daniel-method-audit.md:88-112` introduces four rules as working on the
cage itself. The same section establishes at lines 114-123 that corner transfer
is a flight rule rather than a cage rule, while entry4 explicitly begins with no
cage at lines 111-112.

The heading at line 224 and sentence at line 232 say “two more clauses,” but
lines 236-243 enumerate three. The correct total of four retained zero-effect clauses
appears only at lines 245-250. These are documentation/counting residues; they do
not affect the controller.

## Independently verified successes

### Shipped policy proofs

| method | action-map SHA-256 | records | graph edges | valued / bad | total White turns | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| quarter | `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc` | 175,168 | 869,344 | 175,168 / 0 | 3,710,992 | 21.185330654001 | 32 |
| half-board | `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c` | 175,168 | 660,148 | 175,168 / 0 | 2,868,188 | 16.373926744611 | 33 |

Independent action checks found zero malformed or missing records, illegal
actions, rook captures, stalemates, or cycles. Horizontal reflection, vertical
reflection and 180-degree covariance each had zero mismatches for both shipped
maps. The quarter method’s directional vertical-first and rank-before-file rules
intentionally prevent diagonal-transpose covariance.

The quarter validator reports 400/400, longest 32 and maximum halfmove clock 63.
The half-board validator reports 400/400, longest 33 and maximum clock 65. The
half-board `--no-q6` validator correctly rejects with 303 problems. `selftest`
passes. Rust tests report 9/9 when run against the real current executable,
subject to P2-9. The evidence harness prints 37/37, subject to the false-green
binding case in P1-7.

### Reproduced Review 11 repairs

- `NONE` is now an exact typed action-map record. Under `--no-entry4`, 4,944
  no-action records parse cleanly and the independent graph reports 170,220
  valued / 4,948 bad roots, matching the intended failure semantics.
- A forged no-action claim at a winning root now rejects, and a genuine
  explicit-no-action negative artifact renders under `--allow-nomate`.
- Trailing action junk, contradictory duplicate indices, empty-source actions,
  incomplete positive graphs, and unbound negative roots reject in the committed
  harness. The current malformed-qrule fixture also rejects, but P1-6 explains
  why it is not a parser regression test.
- Nonbaseline depth/cut flags now appear in artifact identity. The overlap row’s
  Check-first label is consistent across source, validator and method document.
- The q6 premise repair reproduces: shipped 4,420 consultations are all
  premise-met; under `--no-tighten`, 53,424 split into 11,284 met and 42,140
  clear/safe declines, and restoring the old gate changes 40,820 actions.
- `QTRANSFER=0` and `QTRANSFER=after` each change 208 actions, produce the same
  action map, and remain universal at mean 16.372510960906 and worst 33.
- `QLSIDE=rev` changes exactly 980 actions and remains universal at mean
  21.192843441725 and worst 32. The available repository history supports
  treating only the side-to-side distance ordering as unrecorded.
- `QCONFINE=cageonly`, `QSHRINKTIE=0`, `QWTIE=box`, `QWAITSEL=strict`, and
  `QORD=danielonly` reproduce their published individual action and graph
  measurements.

## Evidence boundary

The exhaustive graphs prove the two exact shipped deterministic action maps at
the reviewed binary hash. They do not prove authorship, turn action-map deltas
into a provenance percentage, validate a diagnostic census that the validator
only parses, or make stdout from a failed subprocess trustworthy. Likewise, a
test that invokes an unbound executable establishes nothing about the current
CLI.

No new controller-correctness, legality, symmetry, q6, transfer, or fifty-move
failure was found beyond the evidence, provenance, test-identity, and
documentation findings above.
