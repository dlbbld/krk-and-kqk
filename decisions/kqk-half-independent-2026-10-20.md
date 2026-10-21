# KQK half-board: fresh independent review packet

Prepared 2026-10-20 at Daniel's request, after committing and pushing the
completed method refinements to the active development branch.
Source document, production source and packet-builder commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Runtime source identity: `cb118d80c3a47924`.
No AI review or independent measurement is claimed by this preparation.

## Frozen input

The source document is `docs/methods/kqk-half-board-method.md`, LF SHA-256
`a3558733b8086ba6dc9d2bfdef49f46db5d51dbc978b049f4717d6acba255d6d`.
The excerpt starts with Plan of play and stops before Explanations. It
includes The words, the finishing-square table and all How to play rules.
The instruction-only LF SHA-256 is
`cb19b37fdd5f0107dbe82a612ed31773e0a9101f476c49a752410c42ca60b93b`.

The [initial ZIP](evidence/kqk-half-independent-2026-10-20/01-initial.zip)
contains exactly `prompt.md` and `instructions.md`. Its raw SHA-256 is
`9e66634f80286167ea894647a5ccec593e0096ea023e42422f0d9789c2fae124`.
The [manifest](evidence/kqk-half-independent-2026-10-20/manifest.json)
records every input, template, builder and archive identity, the source
commit and the runtime digest. The [coordinator guide](evidence/kqk-half-independent-2026-10-20/README.md)
explains the delivery stages. Existing independent-review packets are unchanged.

## Delivery and isolation

Use separate fresh Gemini and Grok contexts and isolated workspaces outside
the repository. Initially give each only the ZIP's two files. No project
code, tests, prior reviews, results, explanations or example games belong in
the initial workspace. Do not reuse the previous method's conversation or
implementation. Prior project knowledge must be disclosed; an instruction
to forget is not evidence of a fresh context.

The prompt asks for a literal implementation returning every candidate of
the first applicable rule, rule labels and complete method memory. It asks
for at most three actual wording difficulties, distinguishing genuine
uncertainty from alternatives listed for completeness, and explicitly allows
the reviewer to say the text was clear. Player checks, memory, target arrival,
already occupied targets, ties and goals reached by Black's reply are covered.
Do not provide intended resolutions or the other reviewer's findings.

First retain `reading.md`, independent code, `access.md`, all inputs and the
conversation/tool trace when available. Freeze and hash them before giving
the [measurement prompt](evidence/kqk-half-independent-2026-10-20/02-measure.md).
That stage preserves the selector, explores every choice and reply, checks
draw histories and reports reproducible results, failures and harness controls.
Keep revisions as separate versions and freeze the measurement independently.

Only then supply the [comparison prompt](evidence/kqk-half-independent-2026-10-20/03-compare.md)
and [author source](evidence/kqk-half-independent-2026-10-20/03-author-source.zip).
The controller is `src/kqk/half.rs`, CLI `kqk_daniel --half`. The archive
contains exact Git blobs for Cargo build files and production source; it
contains no separate tests, review or measurement directories. Do not open
it during the initial independent derivation or measurement stages.

## Local copies and checks

Coordinator files are copied byte-for-byte to
`C:/temp/kqk-half-review-2026-10-20/`. A separate delivery directory,
`C:/temp/kqk-half-independent-2026-10-20/`, contains only the initial two
files. These are delivery copies; the repository retains the frozen evidence.

Reproduce the packet from its named source commit with:

```text
python -X utf8 -B tools/prepare_independent_review.py --method kqk-half --ref 0e95267ccd2de8123fa6f9c0e6c6be798216103b --date 2026-10-20 --output NEW_DIRECTORY
```

The exporter refuses to overwrite an existing directory. Its exact committed
builder and dependencies reproduced every exported file byte-for-byte. The
initial archive member list and bytes, extraction boundary, local copies and
all author-archive member hashes were checked. The existing six packet
isolation/reproducibility tests and documentation checks pass.

At preparation time the reviewers' readings, implementations, access histories
and measurements were pending. This is development review work; it supplies neither
publication certification nor evidence about human learners.

## Gemini first-stage receipt, 2026-10-20

Frozen received-artifact commit:
`d275b094503d94263de7bfda381a187c1b8b2a5e`.
The [reading](evidence/kqk-half-independent-2026-10-20/gemini-stage1/reading.md),
[independent selector](evidence/kqk-half-independent-2026-10-20/gemini-stage1/kqk_half_board.py)
and [access record](evidence/kqk-half-independent-2026-10-20/gemini-stage1/access.md)
are preserved as received, including original line endings and the source's
extra blank line at EOF. The [receipt](evidence/kqk-half-independent-2026-10-20/gemini-stage1/receipt.json)
records raw hashes and exact copies of both initial inputs. The selector's
raw SHA-256 is
`7b4d04fdc03234f966f24008172e30eff6f98a8b73b0bb88aaa853a7fe29d2ad`;
the reading's is
`0dc337e4933f1736b57ebe28d7a63d5408887c887866648cb062bb347aa9cada`.
Original workspace: `C:/temp/agy-kqk-half-board/`. The coordinator also retains
an exact copy under `received-gemini-stage1/`. The reviewer workspace was
not changed.

### Reading and source findings

- **GH1: B1's candidate sets.** Gemini reports one genuine structural
  question: whether a move creating both cage types participates in both
  minimum selections, and whether the two axes' minimum depths are compared.
  It chooses independent minima and their union, including moves qualifying
  for both. Static inspection of `_phase_one_rules` confirms both lists,
  independent minimization and duplicate-move removal. This is its frozen
  reading, not a new adopted wording or a code-comparison verdict.
- **GH2: Unattacked versus guarded tightening destinations was clear.**
  Gemini explicitly distinguishes B1's guarded-or-not-attacked destinations
  from FR1/FF1's unattacked destinations. It lists the alternative only for
  completeness and explains why an existing cage prevents our king from
  guarding a tightening square. No new full-domain equivalence measurement
  was performed by the receiving assistant.
- **GH3: The approach square was clear after a geometric inference.**
  Gemini combines the adjacent queen line and knight-distance requirements,
  noting why earlier rules leave Black on the adjacent line when the king
  approach is reached. The implementation uses the resulting coordinate
  formula. The claimed invariant has not been separately remeasured here;
  it is not a demonstrated failure or an additional player check.

The state retains the named continuation, chosen rank/file direction,
original phase-zero corner, active cage lock square and the lock square
blocked in Z2 for Z3/Z4. Source spot-checks confirm direct named-rule
continuation, B2's after-Black cage test, Z5's same-turn transition when the
support square is already occupied, and the per-candidate arrival test after
White moves. S3 retains both directions, including distinct resulting method
states when needed. The reading explicitly audits player checks, calculations,
memory, ties and goals reached by Black's reply.

Only Z1 searches for any legal immediate mate. Z6 executes the fixed table
queen move without a mate filter; FR5/FF5 execute their prescribed standard
checks and mark the stated edge-line case as finished. Their inclusion under
the reading's mating-task heading does not mean those rules call an engine
or search for an alternative mate. No general stalemate filter was found in
the inspected selection paths. This is a limited source inspection, not an
audit of every rule or a successful-game claim.

### Access, checks and next stage

The access record reports Antigravity with the Gemini 4 Argon (High) model
setting, Python 3.12.10 and python-chess 1.11.2. The supplied terminal excerpt
identifies Antigravity CLI 1.4.3. These are reported identities; the exact
underlying checkpoint remains unknown. It reports an initially empty
workspace, only the two expected inputs, no clarifications or earlier
project material, and ordinary system/tool/subagent and skill metadata with
no skills or subagents invoked. Both files at its reported input paths match
the frozen packet byte-for-byte. The partial terminal output and access log
are not a complete conversation/tool trace, so the full access history is
not independently certified.

The received source parses successfully without being imported or executed.
The receiver has not run its CLI, played games, started measurement or compared
candidate sets with the author's controller. No full-domain success or human
usability conclusion follows from this first-stage delivery.

Next give Gemini only the existing `02-measure.md`, retaining this selector
and reading unchanged. Freeze its harness versions, source hashes, controls,
logs, result, games and dated access addendum before author-code comparison.
Keep any revised implementation and findings separately identified. Grok's
first-stage delivery and both independent measurements are still pending;
do not give Gemini's findings to Grok for its initial reading.

## Grok first-stage receipt, 2026-10-20

Frozen received-artifact commit:
`92bf8d47039585201ab2daf1a540fa8f51f79e46`.
The [reading](evidence/kqk-half-independent-2026-10-20/grok-stage1/reading.md),
[selector](evidence/kqk-half-independent-2026-10-20/grok-stage1/kqk_half_board.py),
[own test suite](evidence/kqk-half-independent-2026-10-20/grok-stage1/test_kqk_half_board.py)
and [access record](evidence/kqk-half-independent-2026-10-20/grok-stage1/access.md)
are retained byte-for-byte. The [receipt](evidence/kqk-half-independent-2026-10-20/grok-stage1/receipt.json)
records raw hashes and exact initial inputs. Selector SHA-256:
`c77129a7e317573827ecea71d06b94ce9dbb817feacaf57030b06cfaf668bc1b`.
Reading SHA-256:
`4202940b9831de987c115e59434e9ae350b89d62370e91927aceffd7e6daf025`.
Original workspace: `C:/temp/grok-kqk-half-board/`; the coordinator copy is
under `received-grok-stage1/`. Neither original implementation was changed.

### Three reported interpretation choices

- **XH1: Domain of the king approach square.** Grok applies every written
  condition literally, returning no target if no knight move lands on the
  specified neighbouring line. FR6/FF6 then supplies nothing and the scan
  continues at the existing wait rule. The code checks both coordinate gaps
  and knight geometry. Whether an ordinary method line reaches the approach
  rule with an undefined target remains to be established; a different helper
  result in an arbitrary deeper cage is not a demonstrated playing failure.
- **XH2: Permitted tightening moves.** Grok includes every legal unattacked
  queen move producing a strictly smaller active cage, applies the written
  corner exclusion first, then keeps all minimum-depth destinations. It
  reports an actual choice between this reading and orthogonal moves only.
  `rule_tighten` implements the former without adding a guard exception or
  a general stalemate filter. No alternative was measured by the receiver.
- **XH3: Scanning Z6 versus explicitly continuing at Z6.** Grok adds a
  cage-lock precondition when Z6 is reached by the phase scan; an explicit
  Z6 continuation tries the fixed mating-square move even off the lock.
  `rule_z6` implements that distinction. Z5 redirects immediately when the
  king already occupies support, labelled Z5->Z6. The scan-only lock condition
  is not stated in Z6's own sentence and remains an interpretation for later
  assessment. The report does not establish a complete ordinary method line
  on which that distinction changes a selected move. Preserve it unchanged
  for measurement instead of removing the condition or assuming equivalence.

Grok retains the named continuation, active direction and original phase-zero
corner. It recovers the blocked lock from our king's unchanged square during
Z3/Z4 rather than storing that square separately. Z5 reads support from the
queen's current table row. These are representation choices, not by themselves
new playing instructions. Source spot-checks confirm B1's independent axis
minima, both S3 directions and B2's deferred cage test.

### B1's hypothetical missing fallback

Grok reports no move if a PHASE2 continuation finds no cage and calls the
absence of a further sentence a gap. Its own B1-reply census found zero
such replies. Neither that observation nor the hypothetical branch is a
demonstrated method failure.

The coordinator's geometric assessment is stronger than assuming a fallback:
when B1 creates a rank cage, our king is off the queen's rank, so it does not
block the queen's control of that rank. Black cannot land on that rank and
cannot cross it in one king move. The queen itself cannot be captured on
this reply because B1 explicitly requires a guarded or unattacked destination.
Thus that rank cage persists after any legal Black reply. The file case is
the reflected argument. This uses the existing definition and B1 safety;
it adopts no extra check, filter, fallback or continuation.

The other hypothetical gaps include an empty Z1 mate search and the absence
of instructions for answering a king check. No concrete failing method line
is supplied. A check from the lone black king would require adjacent kings
and hence an illegal starting position. Keep boundary speculation distinct
from demonstrated admissible failures.

### Reported checks, access and next stage

Grok reports 26 passing self-authored tests, 144,508 legal fresh starts all
with a candidate, no cage-losing B1 replies, 960 starts selecting FR2/FF2,
and eight special checks in its continuation scan with no two-move FR4/FF4
choice. These are received local-check claims, not reproduced measurements
by the coordinator. No games were played; the counts do not establish
universal mating, draw avoidance or moves to mate. The receiver only parsed
the source and test syntax and inspected selected functions without execution.

The access record reports Grok 4.7/xAI and an unverified tool-trace string
grok-4.7-build, Python 3.12.10 and python-chess 1.11.2. It explicitly leaves
pre-session history unknown and does not certify isolation. It discloses
empty memory indexes, a skill index with no skill bodies read, an unused MCP
server, one same-session compaction and rereading its own compaction segment.
Both input files match the frozen ZIP byte-for-byte. No author code, reviews,
results, explanations or additional clarification is reported. The complete
conversation/tool trace and compaction segment were not supplied, so that
history remains self-reported rather than independently verified.

Next provide only the existing `02-measure.md`, retaining this selector,
reading and tests unchanged. Freeze exact selector/harness versions, controls,
logs, machine-readable results, longest lines and a dated access addendum
before code comparison. Both initial deliveries are now retained; exhaustive
measurements and any comparison of equivalent method states remain pending.

## Gemini measurement received, 2026-10-20

Original measurement snapshot commit:
`39445636a4d21d4f8081b4c56eea606cb5a09485`.
The [report](evidence/kqk-half-independent-2026-10-20/gemini-stage2/measurement.md),
[harness](evidence/kqk-half-independent-2026-10-20/gemini-stage2/measure_kqk.py),
[summary](evidence/kqk-half-independent-2026-10-20/gemini-stage2/measurement_summary.json),
[run log](evidence/kqk-half-independent-2026-10-20/gemini-stage2/measurement_run.log),
[stage-two access addendum](evidence/kqk-half-independent-2026-10-20/gemini-stage2/access-02-measure.md)
and original stage-one files are retained byte-for-byte. All supplied hashes
match; the selector, reading and original access record still match the
first-stage snapshot. The [received-file receipt](evidence/kqk-half-independent-2026-10-20/gemini-stage2/receipt.json)
records their identities and the exact measurement prompt.

Harness v1 raw SHA-256:
`d1913d7ab15da9708e764c3870cc1f94723a9e43cedb6ff2dfdfae710ed1b795`.
Summary raw SHA-256:
`f774ea10e746c1115ae3ced3cb3b641f808a5d029c3c59fa5613f80f681871c0`.
The report and summary record the run on 2026-10-20 from 23:24:00 to 23:24:48
Europe/Zurich, elapsed 48.864 seconds and exit status zero. The host-retained
transcript, full transcript and background task log were copied from the exact
paths disclosed by the access addendum. They are stored under `session-records/`
with raw hashes in the receipt. The visible transcript has 43 records; its
pre-run file-hash call precedes the measurement launch. Recorded explicit file
reads concern the two initial inputs, the independent selector, the measurement
prompt and the generated summary. Provider identity and automatically loaded
context remain reported rather than certified from these logs.

### Received result and meaning

The frozen reading reports all **144,508** legal starts mating under every
permitted White choice and legal Black reply, with no reported failure.
Maximum L(s): **47 White moves**. Root longest-line sum: **2,782,956**.
Mean: **695,739/36,127 = 19.258144877792233**. Eight starts have L(s) = 47.
The failure counters for missing/illegal moves, stalemate, queen loss,
threefold repetition, cycles and the fifty-move limit are all zero.

This confirms the measured frozen implementation and reading. It does not by
itself establish that every written phrase has a unique reading, candidate
equivalence with the author's controller, or human usability. In particular,
the report's broad claim of formal completeness of the written rules should
be understood within its explicitly chosen B1 interpretation. No alternative
selector or production playing instruction was changed in this receipt.

### Receiver checks

The pinned checker is `tools/checks/kqk_half_gemini_measurement_check.py`.
Its exact source commit and LF SHA-256 are in the
[receiver receipt](evidence/kqk-half-independent-2026-10-20/gemini-stage2/receiver-receipt.json).
The [scoped results](evidence/kqk-half-independent-2026-10-20/gemini-stage2/receiver-checks.json)
record:

- All 249,984 distinct piece placements cross-checked against python-chess,
  including both accepted and rejected geometric placements. Counts are
  26,040 adjacent-king exclusions, 79,436 queen-check exclusions with
  non-adjacent kings and 144,508 legal starts.
- The histogram's count, weighted sum, maximum and exact mean agree with
  the received indicators.
- All six original harness controls reproduced through the same evaluator
  used for the actual search. The receiver's first checker draft compared
  tuple-valued details directly with their JSON list representation; the
  committed correction normalizes that serialization before comparison.
  No received harness or result was changed.
- Sixty-four additional finite toy selectors, with 290 warmed-cache queries,
  agree with an independent complete-path board-history oracle. Additional
  controls verify second versus third occurrences, a third Black-turn
  occurrence in a cached subtree's prefix, mate on White's 50th move, rejection
  of White's 51st move, and refusing a cached two-move finish when only one
  White move remains.
- The entire reported longest line, starting
  `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`, replays against the pinned selector.
  Every White move, selecting rule, trace and Black reply matches; the PGN
  matches the machine-readable steps. It ends **47. Qh8# {FF5}**, 93 plies,
  half-move clock 93, with no repeated board on either turn.

Inspection of memoization found a conservative overlap test: cached summaries
contain unions of all three pieces' square masks, and any possible prefix
overlap forces history-aware expansion. Ignoring the turn in this mask check
can reject safe cache reuse but cannot hide a real matching board. Successful
cached lengths must also fit the remaining move budget. These observations
and controls support the reported draw checks; they are not a general formal
proof of the harness.

The full game graph was held in memory and not serialized. The receiver did
not rerun the exhaustive selector search or recover every per-start row;
the all-start result and histogram remain received measurement claims with
the scoped checks above. No measurement defect was found in these checks.

Reproduce the receiver checks without starting the all-start measurement:

```text
python -X utf8 -B tools/checks/kqk_half_gemini_measurement_check.py --input decisions/evidence/kqk-half-independent-2026-10-20/gemini-stage2 --output target/gemini-kqk-half-measurement-check.json
```

Gemini's measurement is frozen and its next stage may now use the existing
comparison prompt and author-source archive. Preserve the independent selector
and findings during comparison. Grok's exhaustive measurement remains pending;
do not supply the author archive or Gemini's results as input to Grok's
independent measurement.


## Grok measurement received, 2026-10-21

Original measurement snapshot commit:
`ce2fa3b206fbf54ac9ed8c1bac5e257018e32e90`.
The [report](evidence/kqk-half-independent-2026-10-20/grok-stage2/measurement.md),
[v2 harness](evidence/kqk-half-independent-2026-10-20/grok-stage2/measure_kqk.py),
[summary](evidence/kqk-half-independent-2026-10-20/grok-stage2/measure-summary.json),
[run log](evidence/kqk-half-independent-2026-10-20/grok-stage2/measure-log-v2.txt)
and [access addendum](evidence/kqk-half-independent-2026-10-20/grok-stage2/access-stage2.md)
are retained with the original stage-one files, own tests, probe, failed v1,
identity logs and measurement inputs. The selector, reading, initial access
record and tests are byte-identical to the first-stage snapshot. Every retained
file in the original receipt was checked against the committed snapshot.

Harness v2 raw SHA-256:
`39bb6af6ba61621f6e576defd72d4b851a98b5dbbedcc4fa8d1758294902dab3`.
Summary raw SHA-256:
`94e843109a876d2c02761ac81a5ee64c697a68a6f848c78d95caf590b565f9e3`.
The report and progress log record the run on 2026-10-20 from 23:53:36 to
23:55:34 local time; the disclosed terminal transcript records the v2 hash
at 23:53:35 and exit zero. Four disclosed terminal transcripts and the two
compaction segments plus their index are retained under `session-records/`.
The compaction files are exact ZIP members; their original paths, sizes and
raw hashes are in the [receipt](evidence/kqk-half-independent-2026-10-20/grok-stage2/receipt.json).
These retained records are not a complete original tool trace. The access
addendum reports no author-code or author-result access. Model identity,
automatically loaded context and input history before the session are not
independently certified.

### Received result and agreement

The frozen selector reports all **144,508** legal starts mating under every
permitted White choice and legal Black reply, with no failure. Maximum L(s):
**47 White moves**. Root longest-line sum: **2,782,956**. Exact mean:
**695,739/36,127 = 19.258144877792233**. The graph has 249,544 nodes and
selector calls, no illegal steps, no cyclic nodes and no threefold nodes
on either turn. The report states that all draw checks completed.

The start count, universally successful count, maximum, sum and exact mean
agree with Gemini's independently frozen measurement. Grok saved neither a
histogram nor per-start rows, so histogram equality and equality at each root
have not been established. Equal aggregates do not establish that the two
selectors permit identical candidates or match the author's controller.
This result confirms Grok's chosen reading, including its previously recorded
interpretations; it does not settle every wording choice or human usability.

### Receiver checks

The pinned checker is `tools/checks/kqk_half_grok_measurement_check.py`, exact
source commit `4712cd2e475a60a8d6fcbb3c39937735075e76e2`, LF SHA-256
`0190ff1528b12a89eef051c7ada23eb4e1bae1dd70210a81fffe119d8d01e346`.
The [receiver receipt](evidence/kqk-half-independent-2026-10-20/grok-stage2/receiver-receipt.json)
and [results](evidence/kqk-half-independent-2026-10-20/grok-stage2/receiver-checks.json)
record:

- All 12 original controls reproduce through the actual graph analyzer,
  including a failing permitted choice, stalemate, cycles, missing moves,
  repetition on each turn and mate on White's 50th rather than 51st move.
- Another 130 finite DAG cases give 2,058 root comparisons against an
  independent complete-path history oracle. Running the analyzer at its
  normal chunk width of 8,192 and at width two exercises chunk boundaries
  and oversized whole groups without modifying the received file. These
  checks distinguish separate turns, second from third visits and sibling
  branches from an ordered repeating line. A genuine second Black-turn
  visit is included: the original control with that name contains only one
  live Black-turn visit, although its expected success is correct.
- All 249,984 distinct placements are cross-checked geometrically and with
  python-chess, including rejected placements: 144,508 legal and zero
  disagreements. Reported aggregate arithmetic and Gemini's exact totals
  agree.
- Every White move, selecting rule and incoming memory in the saved PGN
  matches the frozen selector, and every Black reply is legal. The line
  starts `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` and ends **47. Qh8# {FF5}**,
  93 plies, half-move clock 93, with no repeated board on either turn.

The earlier v1 stopped with `repetition bitset is too wide: 244928 nodes`;
it supplied no domain result. Its source and failed log remain retained.
AST comparison confirms that v2 preserves the enumeration, graph builder,
main analyzer, original controls and result calculation. The changed
repetition function and four added helpers perform reachability in chunks
while keeping each placement group intact. Source inspection shows that
all returned candidates and legal replies are retained, method memory is
part of graph identity, and repetition ignores memory and distinguishes
turns. These observations and controls found no measurement defect; they
are not a formal proof of the harness.

The original graph was held in memory and not serialized. The receiver did
not rerun the exhaustive selector search. The all-start claim remains the
received measurement supported by these scoped checks. No adopted playing
instruction or production controller was changed.

Reproduce the receiver checks without running the all-start measurement:

```text
python -X utf8 -B tools/checks/kqk_half_grok_measurement_check.py --input decisions/evidence/kqk-half-independent-2026-10-20/grok-stage2 --output target/grok-kqk-half-measurement-check.json
```

Both measurements are now frozen. Each reviewer may separately receive the
existing `03-compare.md` and `03-author-source.zip`, preserving its independent
selector and explaining differences rather than silently aligning it. Assess
reachable effects of the recorded wording choices during that comparison.
Human practice and the remaining publication-readiness requirements are not
replaced by these numerical results.


## Gemini author-code comparison received, 2026-10-21

Original comparison snapshot commit:
`9980bcde408f7bc99ee9f8f475c4e92b8e197aab`.
The [comparison report](evidence/kqk-half-independent-2026-10-20/gemini-stage3/comparison.md),
[comparison script](evidence/kqk-half-independent-2026-10-20/gemini-stage3/compare_kqk.py),
[summary](evidence/kqk-half-independent-2026-10-20/gemini-stage3/comparison_summary.json)
and [access addendum](evidence/kqk-half-independent-2026-10-20/gemini-stage3/access-03-compare.md)
are retained byte-for-byte. Their reported hashes match. All eight earlier
stage-one and stage-two artifacts, both in the original workspace and its
pre-comparison backup, match their independently frozen snapshot bytes.
The [receipt](evidence/kqk-half-independent-2026-10-20/gemini-stage3/receipt.json)
records those identities and the newly supplied comparison inputs.

Comparison script raw SHA-256:
`75fd3cbc9fdbb82251ba03edcb29879d9efef05439e6109567bc0de5fffd1127`.
Comparison summary raw SHA-256:
`955049c25eedfd6081c655cfa9dbef85756d5f50e30b0cef640f7d320833fe7f`.
The archive remains `d4c39a10b35a304c319578b2be680007a0a5c4b6db91d0938823f0a25341d1e4`,
from candidate source commit `0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
All 21 extracted source/archive files match after line-ending normalization.
The reported and receiver-executed author runtime identity is
`cb118d80c3a47924`.

### Result and state representation

Gemini reports zero differences in White candidate moves and selecting rule
codes, legal Black replies and each legal root's longest mating length.
Its relation covers **249,576 independent position-and-memory states** and
**202,836 author states**, from all **144,508 legal starts**. It reports
maximum **47**, sum **2,782,956**, exact mean **695,739/36,127**.
The independent B1 interpretation as the union of the separate minimum-depth
rank and file choices matches the author's implementation, including moves
that form both cages.

The extra 46,740 independent states reflect finer memory representation on
this reachable domain. Root entry, B1/B2 continuations, the post-check FR6/FF6
continuation and the fixed corner finish are normalized differently by the
author controller. The verified relation accounts for the entire state-count
difference; identical memory layouts are not required. This conclusion is
about reachable play from the complete legal-start domain, not arbitrarily
constructed memory states.

### Receiver's full transition-relation check

The pinned checker is `tools/checks/kqk_half_gemini_comparison_check.py`, exact
source commit `b68ef45410cc7764a1813ece94b9d505ba04dc54`, LF SHA-256
`c8c67073a9a7f7be28d12bd6e70d700da9779e6a0f54c95bbaf3af5c51d38749`.
The [receiver receipt](evidence/kqk-half-independent-2026-10-20/gemini-stage3/receiver-receipt.json)
and [results](evidence/kqk-half-independent-2026-10-20/gemini-stage3/receiver-checks.json)
record a new complete paired traversal, using the frozen independent selector
and freshly exported author graph from the supplied native Windows binary.
The binary executed successfully; no security setting was changed. Its binary
and raw graph identities are recorded in the result.

The received script follows every matching move and reply, but does not
explicitly assert that an author target node contains the independently
resulting FEN. It also builds a dictionary keyed by move/rule, which would
collapse duplicate keys with distinct continuations if those existed. These
are limits of the received comparison checker, not demonstrated controller
failures. The receiver's committed checker closes both gaps for this domain:

- All **249,576** paired states and **1,372,320** paired transitions agree
  on White moves, selecting rule codes, complete legal reply sets and exact
  successor boards. Every author node is covered.
- Candidate move/rule keys are unique in both implementations throughout
  the domain, so no alternative continuation was hidden by dictionary keys.
- Each terminal edge independently reaches checkmate, and all author node
  values satisfy the maximum-over-every-choice-and-reply recurrence. Values
  strictly decrease along nonterminal edges. Together with the complete
  transition relation, this verifies equality of L(s) at every root without
  another run of the independent mating evaluator.
- The root histogram equals the frozen stage-two independent histogram,
  including eight starts at 47. Every state-correspondence count in the
  received comparison summary is reproduced.
- The 1,016 rank and 1,016 file post-check states always select FR6/FF6,
  confirming that the author's ordinary-phase normalization preserves the
  written continuation on reachable play.
- Small negative controls reject null, absent and wrong-board successor
  targets. The received selector and comparison script were not modified.

This is a code-aware full transition comparison. It is not a new independent
blind reading or a fresh full draw-history search. The prior independent
measurement and its scoped draw checks remain separately identified. The
exported graph itself is not retained, but its raw hash, exact source archive
and committed reproducer are retained.

### Qualifications to the report's wording

No behavioral implementation defect was found. The report's categorical
"zero code errors" and "zero measurement errors" should be read as no such
error found within this comparison, rather than proof that the programs have
no error outside its scope.

The report's Section 4.4(3) explains B2-B4 by saying a queen on a board edge
cannot separate the two kings. That is overgeneral: **Ka1/Qb1 against Kd2**,
FEN `8/8/8/8/8/8/3k4/KQ6 w - - 0 1`, is a valid position with a queen on
the first rank and a file cage on the b-file. The exhaustive reachable-state
comparison still confirms the B2-B4 continuations. The broad edge-line
argument is not adopted as a geometric fact or a new playing condition.
No change to the adopted instructions or controller follows from this
qualification.

### Access, retention and next stage

The updated disclosed host transcripts have 81 records. Their build/audit
and comparison background-task logs are additionally retained with a
[session receipt](evidence/kqk-half-independent-2026-10-20/gemini-stage3/session-receipt.json).
The build/audit task and comparison task both report exit zero; their launch
and completion records occur at steps 64/66 and 70/72 respectively. Gemini
reports a native Windows cargo build and author-source access only after the
earlier independent stages were frozen. Those earlier retained bytes remain
unchanged. The access record is still not a provider or model-checkpoint
certification, and this source-aware stage is not presented as blind evidence.

Grok's separate author-code comparison remains outstanding. Preserve its
independent selector and chosen readings during that comparison. Human
usability is not established by the agreement of two programs.

Reproduce this transition check using `--input` set to the retained
`gemini-stage3` directory, `--author-exe` pointing to `kqk_daniel` built from
the exact archived source, and `--output` naming an ignored results file.
The native Windows receiver run is recorded separately from the approved
WSL fallback for hosts where native executable trust checks block execution.


## Grok author-code comparison received, 2026-10-21

Original comparison snapshot commit:
`a02b3c4b8e5fe05bee78575562f563b8556d2725`.
The [comparison report](evidence/kqk-half-independent-2026-10-20/grok-stage3/comparison.md),
[comparison script](evidence/kqk-half-independent-2026-10-20/grok-stage3/compare_half.py),
[summary](evidence/kqk-half-independent-2026-10-20/grok-stage3/compare-summary.json),
[latent-formula probe](evidence/kqk-half-independent-2026-10-20/grok-stage3/probe_latent.py)
and [access addendum](evidence/kqk-half-independent-2026-10-20/grok-stage3/access-stage3.md)
are retained byte-for-byte. Reported script and summary hashes match. Every
previous workspace file matches both the frozen stage-two receipt and Grok's
pre-comparison snapshot. Its original snapshot manifest and extracted featured
PGN are retained too. The manifest's raw SHA-256 is
`19f3ea75a4cfedb778cb0357c431ae5ed128621ef6b3f3528244561751997968`.

Comparison script raw SHA-256:
`5aba2fe1c9f1b62842171a856ca968effb136f04a2817412a8f168d92ff22bc1`.
Comparison summary raw SHA-256:
`6f0e2b05c1d89cb627c46be2c9c6d99d21ff8817ea57616af869ecce4ba5a9fa`.
Probe raw SHA-256:
`f06c422d7c11b1ad6137dc765a04d020610b6ee753944ecf119e177c8066384b`.
The [receipt](evidence/kqk-half-independent-2026-10-20/grok-stage3/receipt.json)
records raw file identities, extracted source checks and all retained trace
members. The candidate source and runtime remain
`0e95267ccd2de8123fa6f9c0e6c6be798216103b` / `cb118d80c3a47924`.
The exact comparison input archive and all 21 extracted source files agree
after line-ending normalization. The supplied native Windows binary reports
the expected runtime identity and executes without a security-setting change.

### Reported and receiver-confirmed result

Grok reports zero move/base-rule, legal-reply or terminal-outcome differences,
pairing **249,544 independent states** with all **202,836 author states**
from all **144,508 legal starts**. The author audit has the same maximum
**47**, sum **2,782,956**, exact mean **695,739/36,127**, and featured start
`8/8/8/8/8/7Q/2k5/K7 w - - 0 1` as the independent measurement.
Different longest-line printers choose different legal Black replies after
8. Qb1; this is not a difference in the permitted play.

Unlike the earlier comparison receipt, Grok saved the complete author graph.
Its 71,897,208 exact bytes are retained as a member of
[author-half-graph.zip](evidence/kqk-half-independent-2026-10-20/grok-stage3/author-half-graph.zip).
Raw graph SHA-256:
`24d7f0e3e4b3ef8389c79017ac456f3372666bd47ca03ddb45a42dd52aded59b`.
This is byte-identical to the author graph freshly exported during the Gemini
receiver check. Archive hashes and individual member hashes remain distinct.

The pinned receiver checker is `tools/checks/kqk_half_grok_comparison_check.py`,
exact source commit `2da973c2e99bd6fe232e1a8696db3598a2e38f84`, LF SHA-256
`bbbccb6e8943d44599d913eb86b6c3805c184537c34f257f90800ca6ede19fc8`.
The [receiver receipt](evidence/kqk-half-independent-2026-10-20/grok-stage3/receiver-receipt.json)
and [results](evidence/kqk-half-independent-2026-10-20/grok-stage3/receiver-checks.json)
record:

- A complete traversal of **249,544 paired states** and **1,372,288 paired
  transitions**, covering every author node and legal root. Candidate moves,
  base rules, all legal replies and exact successor boards agree.
- No duplicate move/base-rule key conceals another continuation. The received
  script uses such keys for grouping and follows author target ids without
  explicitly comparing their FENs; the receiver validates both uniqueness
  and each independently resulting target board. Small negative controls
  reject absent, null and incorrect-board targets.
- Every terminal edge reaches actual checkmate. All author length values
  satisfy the longest-over-every-choice-and-reply recurrence and strictly
  decrease along continuing edges. Together with the complete state relation,
  this verifies equal L(s) at each root. The resulting root histogram exactly
  matches Gemini's frozen independent measurement and later comparison.
- **118,232** states have a representational label prefix: 50,960 S1,
  50,960 S2, 16,304 S3 and eight Z5 redirects. Removing the recognized
  zero-move prefixes gives the same selecting rule. Rank/file continuation
  memory is still preserved and compared through every resulting move.
- The 1,016 rank and 1,016 file states with explicit next-rule-six memory
  always select that king approach. Restarting the author's scan at rule
  one therefore does not change reached play after a check.

This receiver check is a complete code-aware transition comparison, not a
new blind derivation or a fresh full draw-history measurement. The independent
stage-two draw checks remain separate evidence. The author solver itself does
not enforce threefold repetition or the fifty-move rule; equality of the
board transitions allows the independently measured histories to apply.

### Initial interpretation findings and latent shortcuts

The independent readings are not rewritten to follow the author code:

- **Approach-square domain (XH1):** the literal definition requires a knight
  move from Black onto the neighboring line. The author calculates a fixed
  one-square lateral offset regardless of that distance. Replaying the exact
  retained probe reproduces **79,744 legal cage-axis scans**, **51,520**
  different formulas and **zero** differing cases selecting rule six.
  Example: Ka1/Qb1 against Kd2, file play. The independent target is absent;
  the author formula names a3, but both play FF2 Qb8. These counts describe
  legal cage-axis scans, not 51,520 demonstrated faulty game states.
- **Tightening (XH2):** allowing every instructed unattacked queen move to
  the minimum smaller depth agrees with the author on all reached choices,
  including diagonal moves. An orthogonal-only alternative was not adopted
  or measured by this review.
- **Scanned Z6 lock condition (XH3):** Grok's initial reading requires the
  queen to occupy a lock when Z6 is encountered during a scan, while an
  explicit Z6 continuation follows the named rule. The complete relation
  finds no resulting candidate difference. This is not approval to add a
  new general lock requirement to the playing instructions.
- Other inspected author shortcuts are a broader Z2/Z3 corner transfer,
  stopping after an applicable Z1 with an empty mate list, simplified FR5/FF5
  check generation and returning no move if a held axis loses its cage.
  The complete reachable-state relation finds no move or terminal difference
  attributable to these shortcuts. No shortcut is adopted as a new rule.

The original approach-square uncertainty is thus explained, and the other
recorded interpretations are behaviorally aligned on the complete legal-start
reachable domain. That does not establish equal behavior under artificially
constructed, unreachable memory states or the uniqueness of all prose readings.

### Report qualifications and access scope

Two small report examples are inconsistent with their own data. The sentence
saying "FR1 and S2->FF2" share base rule FF2 should use **FF2**, since FR1
normalizes to FR1. Also the displayed FEN `1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1`
has Black on **b8**, whereas the accompanying prose says a8. Its remembered
corner is a8, which need not be Black's current square. The actual selectors
and recorded trace correctly give fresh-start FR5 Qd8# and remembered-corner
Z5->Z6 Qb7#. Neither typo changes the comparison result. The received report
is retained unchanged, with these qualifications here.

The disclosed session directory's three compaction files and 41 terminal logs
are preserved as exact ZIP members, with original paths and per-member hashes
in the receipt. The earlier stage-two snapshots remain separately retained.
The access addendum records the source-aware stage, the prior snapshot and the
absence of further author explanation. These records are not a certification
of model version, complete original tool access or prior input freshness.

### Review-cycle status

Both staged computational reviews for this exact KQK half-board candidate
are complete: initial written readings, independently derived selectors,
frozen all-start measurements and subsequent author-code comparisons are
retained. Each independently reports universal success, maximum 47 and mean
695,739/36,127; the receiver checks support both complete state relations.
No production controller or adopted playing instruction changed in this cycle.
Player-burden assessments remain predictions, with actual human practice and
publication-readiness certification outside this computational completion.

Reproduce the Grok transition check using the retained `grok-stage3` directory
as `--input`, `kqk_daniel` built from the exact archived source as `--author-exe`,
and an ignored file as `--output`. The script reads the retained graph and
replays the pinned target-formula probe; it does not rerun the all-start
mating measurement.


## B2 continuation wording aligned, 2026-10-21

At Daniel's explicit request, commit `41273b05d81e290e938f3ed27c1377ff7ed1075f` changes only the placement
of B2's existing post-reply cage test in the playing instructions:
"Then after Black's move, if there is a cage, proceed to phase two.
Otherwise, continue with B1." Previously it said to proceed after any
Black move "if there is a cage; otherwise continue with B1". The timing,
predicate, branches and permitted moves are unchanged. The source document's
new LF SHA-256 is `cc9db273c80aa9e65d6a83c9b0acdde7809ae2a1624e5e40649096c625fa3f87`. The controller/runtime remains
`cb118d80c3a47924`; the original independent input snapshots remain unchanged.
The previous computational review therefore continues to concern the same
playing behavior; no new exhaustive measurement is claimed for this editorial
version. The continuation text checker was aligned with the approved sentence.

Scoped verification checked all KQK half-board continuation sentences against
the text checker and exercised both B2 branches with the retained literal
selector: Kb1/Qd7 against Kc3, Qh3 Kb4 enters phase two and selects S1->FR6;
Kc4/Qg4 against Ka4, Qh4 Ka3 has no cage, resumes B1 and then selects B3.
Document links and the exchange-dependency gate pass. No Rust controller
or independent selector was changed.

The requested readability follow-up finds two worthwhile editorial proposals,
not adopted changes:

1. Define the king approach square only when Black is on the rank next to
   the queen in rank play, or the file next to it in file play, mirroring
   the existing KRK half-board definition's domain. Grok's target-domain
   uncertainty is real at the definition level, even though earlier rules
   prevent it from changing any reached king-approach move. This would
   state the existing geometric scope rather than add a player test.
2. Make FR1/FF1's permission to tighten by a diagonal queen move explicit
   in the playing sentence. Grok considered an orthogonal-only reading;
   the explanatory section already permits queen diagonals. Defining
   tightening as reducing depth, as in KRK half-board, would reinforce
   the same meaning. Any such revision must retain strict depth reduction,
   unattacked destinations, minimum resulting depth, all ties and the
   existing corner exclusions.

B1's current three cases already distinguish independent minima and permit
both cages; Gemini resolved that reading consistently with the author. Z6's
unreachable scan alternatives did not expose a missing instruction or justify
an added lock test. No further amendment is adopted through this follow-up.


## Approach definition and diagonal tightening clarified, 2026-10-21

Daniel approved both readability recommendations. Instruction commit:
`fc39dfb118673e5114c86c325be5fbb22b4b6d42`. Updated document LF SHA-256:
`f5a5feb766ada1d808637e4dcd43c80268a726e9e0fb0aa52a54892f6215a376`. The controller/runtime remains
`cb118d80c3a47924`; all original independent inputs and selectors remain
unchanged.

The king approach square now uses the KRK half-board definition word for
word with queen replacing rook (retaining the queen document's existing
dash encoding). It is defined only when Black is on the rank immediately
next to the queen in rank play, or the file immediately next to it in
file play. This states the construction's existing domain without adding
an entry test or changing a reached move.

FR1 and FF1 now each state: "Diagonal queen moves are allowed." They still
require an unattacked destination, maximum tightening and the same corner
exclusions, and retain all tied candidates. The words now explicitly define
"Tightening a cage" as reducing depth, mirroring KRK half-board. No
orthogonal-only variant was adopted. This makes the previously reviewed
queen move set explicit rather than changing it.

Scoped checks verify the exact KRK/queen definition correspondence, all
KQK half-board continuation sentences and whole-rule rank/file symmetry.
Document links, exchange dependencies and whitespace checks pass. A concrete
example was checked against the unchanged frozen Grok selector and all legal
unattacked orthogonal queen destinations: **Ka1/Qb1 against Kf2**, FEN
`8/8/8/8/8/8/5k2/KQ6 w - - 0 1`. The current file cage has depth six.
FF1 permits **Qe4**, leaving depth three; the best eligible orthogonal move
**Qd1** leaves depth four. The original comparison snapshot retains the
exact selector producing this example; no new selector or full-domain
measurement was created.

These are editorial clarifications of the already measured move set. The
prior independent measurements and state-relation checks remain applicable
to that behavior; this follow-up does not claim a fresh independent reading
or fresh human-usability evidence. The earlier recommendation-only section
is historical and is superseded by this explicit adoption.
