# Codex review 30 — response to review 29

Reviewed commit: `87de46c05f1eab89dca9f6b8a21513ae565fcc6a`

Response range: `10ea9b685354febb0c659a132784a4804a6e3713..87de46c05f1eab89dca9f6b8a21513ae565fcc6a`

## Verdict

The controller remains clean and unchanged. I independently reproduced both
complete action maps, both exhaustive method results, both independent
validators, the publication baseline, the current provenance tally, and the
full 101-case harness. Several repairs named by the response are real: the
ordinary publication command now holds stale output, the named label mutants
fault, the named fence forms are visible, the inventory now binds the full
Event and heading, and the common publisher restores existing destinations for
the injected stage, backup, and forward failures.

The response is not closed, however. A real source change cannot pass the new
promotion gate; the run record can authorize a brief without being bound to a
complete successful run; ordinary operative-label layouts still evade the
label gate; and the shared publisher still has an unrecoverable mixed-state
path. Six further P2 findings remain in parser, brief, historical-evidence,
mutation-census, manifest, and wrapper-replay boundaries. A no-finding
conclusion is therefore not available: **ten actionable findings remain**.

## Findings

### P1-1 — deliberate promotion cannot publish a genuine source or content change

`tools/regen_published_games.py:367-398` builds `observed` from the pending
documents under `KRKDUMP=1`, including the content hash at lines 384-386, and
then compares those rows with the old committed inventory. Any legitimate
change to source identity, Event text, or movetext necessarily changes the
hash. The comparison therefore reports placement faults, the gate at lines
417-423 holds the write, and the pending-document-plus-inventory transaction at
lines 431-433 is never reached.

I replaced only the verified source identity in all 57 pending records. The
document, ordinal, complete heading, configuration, and FEN fields stayed
identical for all 57 rows, but `inventory_faults()` returned a **114-row
symmetric difference** and eight truncated diagnostics. An exact-main
disposable-copy probe confirmed the consequence:

| invocation | exit | files changed | result |
| --- | ---: | ---: | --- |
| ordinary write | 1 | 0 | 57 stale records held |
| `KRKDUMP=1` | 1 | 0 | the same 57 records refused as inventory mismatch |

The second invocation still printed `57 regenerated` through
`tools/regen_published_games.py:439-448`, although lines 419-422 had just said
that nothing was written. The response's successful promotion measurement at
`docs/review29-brief.md:67-80` covers a change whose identity normalisation
returns to the existing inventory; it does not exercise the source-change path
that promotion exists to support.

Validate the committed corpus against the committed inventory first. Once
that old boundary is known clean, validate pending structural placement without
requiring old content hashes, derive a new inventory from the pending corpus,
and publish the documents plus that inventory in one transaction. Report
`regenerated` only after that transaction succeeds.

### P1-2 — `last-run.txt` is neither complete nor bound to the run that a brief cites

`tools/check_brief_claims.py:93-114` accepts every `PASS` and `CODE` line in
`tests/last-run.txt`. It records no reviewed SHA, tree state, run identity,
harness identity, expected-case count, completion marker, or overall result;
it also ignores every `FAIL` line and does not reject conflicting duplicate
outcomes. The comment at line 96 says a stale record is a fault, but the only
implemented freshness condition is that at least one `PASS` exists.

The writer does not produce the complete record claimed at
`docs/review29-brief.md:99-107`. `tests/evidence_harness.py:2950-3050` performs
the last write before the case-inventory result is appended at lines 3093-3098
and before a possible golden-publication failure at lines 3156-3162. The clean
full run reported **101/101**, while the resulting record contains **100 PASS,
0 FAIL, and 84 CODE rows**. The omitted result is the final inventory boundary.

Real-checker probes in a disposable repository measured the security boundary:

- a record containing only `PASS` plus one synthetic case name authorized a
  synthetic `FIXED` section citing only that case, exit 0;
- adding a failing inventory result still authorized the section, exit 0;
- recording both `PASS` and `FAIL` for the cited name still authorized it,
  exit 0.

A crash after an early write, a failing full run, an edited untracked record, or
a record copied from a different commit can therefore authorize later repair
claims. Write one atomic record only after every boundary is known, bind it to
the exact HEAD/tree and harness identities, record the expected count and an
overall-complete status, reject duplicate outcomes, and make the checker verify
that complete binding.

### P1-3 — the operative-label gate still drops ordinary contradictory layouts

`tests/evidence_harness.py:754-765` starts a clause after the nearest semicolon,
table separator, newline, or sentence end, truncates the forward scan at 90
characters, and stops again at the next table separator. That is not a model
of an operative Markdown label.

Against the production function and a ledger verdict of
`claimed-not-established`, I measured:

| layout carrying the wrong `unresolved` label | faults |
| --- | ---: |
| same inline clause | 1 |
| claim id in one table cell, wrong verdict in the next cell | **0** |
| wrong verdict later in the same sentence, beyond 90 characters | **0** |

The committed baseline is genuinely clean — 15 claims across 10 operative
files, 0 conflicts — and all 15 committed fixtures behave as declared. Those
successes do not cover the two false-green layouts above. Parse table rows and
the actual sentence/paragraph structure, define the supported label forms, and
add the adjacent-cell and long-clause controls before claiming that every
operative label is checked.

### P2-1 — a failed rollback can leave a mixed set and erase every recovery artifact

The shared publisher fixes the response's existing-destination example, but
`tools/atomic_publish.py:94-102` records a failed rollback only when a backup
path exists. If a destination did not exist before publication and removing
the newly created destination fails, there is no backup to put in `kept`.
Lines 117-121 then delete the journal because `kept` is empty.

I combined the separately tested missing-destination and failed-rollback
conditions in a three-file probe: forward replacement of the third destination
failed after two destinations had changed, then rollback removal of the
originally absent first destination failed. The return value named both
exceptions, but final state was **new, old, old**, with **zero backups and no
journal**. Nothing remained
from which a later run could recover or even identify the mixed transaction.

A second fault is silently reported as success. Injecting failure only when
the final journal was removed left both destinations new and the journal on
disk, but `publish()` returned `[]`; the immediate next invocation then refused
the leftover journal. This comes from the swallowed `OSError` at lines
117-121. The check-then-create journal acquisition at lines 53-65 is also not
exclusive; a deterministic two-caller schedule left a mixed set with no
recovery artifacts because both publishers used the same temporary and backup
names.

Record original existence as recoverable state, retain the journal after every
failed rollback or cleanup, make cleanup failures part of the returned result,
and acquire the journal exclusively as the transaction lock. The committed
fixture at `tests/evidence_harness.py:1016-1048` tests missing and rollback
failure separately; it must combine them.

### P2-2 — valid CommonMark-indented game fences are missed or corrupted

`tools/md_blocks.py:61-66` requires the first record line to carry exactly the
opening fence's indentation. CommonMark instead removes up to the opener's
indentation from each content line; content with less indentation remains
valid. If the first line does carry the full indentation, `game_blocks()`
already advances past it, after which the publication callers strip the same
indentation a second time at `tools/regen_published_games.py:210-211`, 283-285,
and 378-379.

Focused production-parser measurements were:

| valid fenced form | fences found | games found | regenerated first header |
| --- | ---: | ---: | --- |
| two-space opener, unindented body | 1 | **0** | — |
| two-space opener, one-space body | 1 | **0** | — |
| three-space opener, unindented body | 1 | **0** | — |
| two-space opener, two-space body | 1 | 1 | **first two header characters removed** |

All named zero-indent fence mutants pass, and the current corpus still contains
57 visible records. The four committed parser mutants at
`tests/evidence_harness.py:1124-1135` do not exercise indentation. Normalize a
fenced body according to the opener exactly once and give both publication and
notation consumers that normalized body.

### P2-3 — the brief checker still silently changes the disposition and range scope

There are two independent silent-scope paths.

First, `tools/check_brief_claims.py:47-50` discards everything before the first
level-two heading. The categorical disposition in
`docs/review29-brief.md:3-5` — all eight findings fixed — is therefore outside
the checker. A synthetic brief with `All findings are FIXED` in its preamble
and no disposition or citation in the finding section reported **0 claimed
repairs, 0 unsupported, exit 0**. Removing the eight heading dispositions from
the current brief while retaining the global claim likewise left only **two**
incidental body occurrences checked. The harness at
`tests/evidence_harness.py:3042-3046` requires merely some summary line; it does
not bind the declared count of eight to eight finding sections.

Second, the documented invocation at `tools/check_brief_claims.py:20` uses
`--range A..B`, while lines 65-72 recognize only `--range=A..B` and silently
ignore extra positional arguments. Running the documented form with
`definitely-not-a-revision` returned exit 0 and substituted the default response
range; the equals form correctly failed on that invalid revision.

Parse the complete document, bind a declared repair count to one disposition
per finding, use a real argument parser, support the advertised form, and
reject every unknown or extra argument.

### P2-4 — the response leaves the preceding brief's new evidence citation dead

Commit `a3308787` retroactively changed `docs/review28-brief.md:80-87`, after
Review 29 had already been published, to cite the case
`the brief checker rejects an unsupported claim`. The final response commit
then removed that case from both `tests/case-inventory.txt` and
`tests/last-run.txt`, replacing it with `the brief checker reads the whole
section`, without updating the older brief.

Directly re-running the current checker on the exact original Review 28
response range
`2204ea40746a74b758bf0d8c91a6ec9a2d85352f..71a4c553aec9c3e5f6198871e5c880e4cd56240d`
reported **7 claimed repairs, 1 unsupported, exit 1**. P2-1 is the unsupported
section. The latest-only harness never sees the historical regression.

Keep published response briefs immutable, or add explicitly dated addenda bound
to the original run and commit. At minimum, do not leave a retroactively added
case citation after deleting the cited case.

### P2-5 — the new mutant suites can disappear or miss the exact repair while remaining green

The label, manifest, and notation cases are three illustrative new composite
suites with no fixed nested census.
`tests/evidence_harness.py:2161-2185` and 2288-2297 define success only as the
absence of wrong returned rows. Setting each of `LABEL_FIXTURES`,
`MANIFEST_FIXTURES`, or `NOTATION_FIXTURES` to an empty list produced **0 rows,
0 mismatches, and top-level PASS**. The case inventory and run record retain
the same one top-level name, so they do not detect this denominator collapse.

The publisher fixture also does not exercise the partial-write repair that its
comment claims. Every stage and backup hook at
`tests/evidence_harness.py:1000-1014` fires before opening the file. A faithful
mutant that moves both registrations until after each write still returned
`publisher_fixture_faults=[]`. The fixture makes one clean call plus **12**
failure/refusal calls, not the `14 injected failures` printed at lines
2194-2195 and claimed at `docs/review29-brief.md:186-189`.

Finally, no committed fixture executes the exact `KRKDUMP == "1"` authorization
at `tests/evidence_harness.py:3122`; reverting it to ordinary truthiness is
invisible to a normal run. Give every nested corpus an expected identity/count
manifest, inject failures from inside the writes rather than only before them,
and test unset, empty, zero, ordinary nonempty, and exact-one dump values.

### P2-6 — manifest validation and dump rewriting disagree on what a coverage header is

`manifest_structure_faults()` uses the unanchored substring expression at
`tests/evidence_harness.py:910`, whereas dump cleanup at lines 3140-3144 removes
only a line beginning with the canonical header form. I prefixed the sole
coverage header with explanatory comment text. The current structure gate
returned **zero faults** and still read the expected counts. The dump cleanup
preserved that line and appended the canonical line, after which the generated
candidate correctly faulted for **two coverage headers**.

Use one exact, anchored header parser for validation, count extraction, and
replacement. Add the prefixed-header mutant and round-trip every manifest
fixture through the dump transformation.

### P2-7 — regeneration does not replay the CLI configuration recorded in a game

The producer deliberately records every nonbaseline CLI control in `White`
and `Opening` at `tools/krk_pgn.py:182-205` and 380-397. The corresponding
reader, `config_of()` at `tools/regen_published_games.py:75-104`, recovers only
the method and tokens containing `=` as environment variables. `generate()`
then invokes the wrapper with only that method and its internally constructed
extras at lines 143-155. No recorded CLI control is passed back as a CLI
control, and the inventory's configuration field at lines 213-218 omits them
too.

I generated a real, fully validated half-board record with the supported
nonbaseline control `--depth=4` (the Rust CLI is parsed at
`src/bin/krk_daniel.rs:7241-7300`). Its headers correctly classified the
record as `MODIFIED` and recorded `control flags: --depth=4`. Passing those
exact headers to the production reader returned:

`('--daniel', {'--depth': '4'}, ['--keep-env', '--allow-nomate'])`

Thus the depth switch becomes an inert environment key and regeneration runs
the wrapper's default CLI configuration. A companion validated `--no-herd`
record returned `('--daniel', {}, [])`, dropping the action-changing control
entirely.
The current 57-record corpus happens to use no CLI variant, so its clean check
does not expose this future-publication failure. The harness captures its full,
validation, and action-map streams at `--depth=7 --cut=7` at
`tests/evidence_harness.py:61-66`, but the shared fixture proxy at lines 69-83
calls the real binary without either flag. Fixtures therefore combine 7/7
captured streams with dependencies run at the Rust 4/4 defaults; the current
maps merely happen to agree at those depths. No committed fixture binds replay
to the configuration the wrapper actually recorded.

Parse the `flags:` and `control flags:` fields using the producer's exact
grammar, reject disagreement between the duplicated identities, preserve the
full configuration in the inventory, and add round-trip controls for an
assignment flag and a non-assignment flag.

## Independently verified repairs and regression evidence

- The response range changes no Rust source. A fresh exact-head WSL release
  build completed with the existing eight warnings.
- `cargo test --release`: **47 passed, 0 failed** across the release suite; one
  unrelated stateful experiment remains explicitly ignored.
- `krk_daniel selftest`: **PASSED** over all 175,168 legal roots; the optimal
  table had 0 unsolved roots and longest optimal mate 16 white moves.
- Quarter controller: **175,168/175,168**, mean 21.185, worst 32, no failure and
  no position over the fifty-move budget. The independent validator replayed
  **400/400** distinct starts and exhaustively confirmed 175,168/175,168; worst
  clock 63 of 100.
- Half-board controller: **175,168/175,168**, mean 16.374, worst 33, no failure
  and no position over budget. The independent validator replayed **400/400**
  distinct starts and exhaustively confirmed 175,168/175,168; worst clock 65
  of 100.
- Complete action-map SHA-256 values remain quarter
  `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc`
  and half-board
  `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c`.
- `tools/regen_published_games.py --check`: **57 published games, 0 stale or
  differing**, source id `588f9c8158280a6a`.
- The publication inventory contains 57 unique six-field rows, no malformed
  row, and no backslash path. Independent `python-chess` parsing and replay
  found **57/57** records legal and complete for the declared result: 53 mate
  records, four open-result records, 0 parse, legality, result, or source-id
  faults.
- Full exact-head evidence harness: **101/101**. This independently verifies
  the clean baseline, not resistance to the focused mutants above.
- Direct Review 29 brief check over the exact response range: **8 claimed
  repairs, 0 unsupported**. The run-record and scope findings above explain
  why that green result is not sufficient evidence of closure.
- The current operative provenance corpus has 15 claims across 10 files and 0
  conflicts. The committed label fixtures all behave as declared: nine fault,
  six do not. The provenance ledger has 15 unique six-field claims, tally
  **8 Daniel / 0 unresolved / 7 claimed-not-established**; all 15 cited commit
  prefixes exist and are ancestors of the reviewed head.
- The common publisher restores all existing destinations for each of the nine
  injected stage, backup, and forward failures, and retains the backup plus
  journal for the committed existing-destination rollback failure.
- Event-prefix and long-heading-tail changes each alter the corresponding
  inventory row. The response's named bare/tagged/tilde/info/blank-line fence
  matrix behaves as declared, and the corpus exercises one tagged fence.

## Declared boundaries not re-filed

The response accurately leaves executable provenance, citation relevance to a
claim, both verdicts in one clause, historical prose inside one record,
structured ledger fields, and cross-platform executable identity open at
`docs/review29-brief.md:316-335`. Those disclosed boundaries are not counted
again. The findings above are different: they reproduce false-green or
unrecoverable paths outside the declared shapes.

## Evidence boundary

This review changes no controller, wrapper, evidence harness, method document,
publication, provenance verdict, or experiment result. It distinguishes the
independently verified controller and publication baselines from mutation
resistance and from the recoverability of future writes.

No illustrative game is introduced here, so there is no hand-written game line
to validate or publish.
