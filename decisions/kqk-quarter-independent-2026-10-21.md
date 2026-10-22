# KQK quarter-board: fresh independent review packet

Prepared 2026-10-21 at Daniel's request for the last method's initial
independent Gemini and Grok review. This prepares inputs; no reviewer was
launched and no new review or measurement is claimed.

## Candidate and exact input

Source and packet-builder commit: `a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Runtime source identity: `cb118d80c3a47924`.
Source document: `docs/methods/kqk-quarter-board-method.md`.
Source document LF SHA-256:
`941b46421679022c8013cd87c9259c777066ad46afe125d636d73ddf4ec55f2f`.

The excerpt is the exact committed Plan of play, The words and How to play,
ending before Explanation. It includes the finishing-square table, all six
phases and all 17 rules: Z1-Z4, B1-B3, A1, R1-R4, L1-L3 and M1-M2.
Explanatory material, example games, source code, tests, previous reviews
and known measurements are not included in the initial inputs.

[01-initial.zip](evidence/kqk-quarter-independent-2026-10-21/01-initial.zip)
contains exactly `prompt.md` and `instructions.md`. Its raw SHA-256 is
`ef0311e40f15038ec11677be0e7c15a61d851fc05b3fcfec03facfbe7534b1dc`.
Instruction input LF SHA-256:
`9eb42a8f5ca5fc38dbdb97c0acaa96969e827378086632f8d83cc7405797c52a`.
Initial prompt LF SHA-256:
`b816000008f675c9f5b50b014230de885b3db52edfde538c89df2d4da3b84d32`.

The [manifest](evidence/kqk-quarter-independent-2026-10-21/manifest.json)
records source identity, boundaries, builder/templates, initial-input hashes
and every later source-archive member. The
[coordinator guide](evidence/kqk-quarter-independent-2026-10-21/README.md)
records staged delivery and retention. Earlier review packets and all method
instructions remain unchanged.

## Delivery and reviewer workspaces

Local coordinator directory: `C:/temp/kqk-quarter-review-2026-10-21`.
Two new reviewer directories were prepared:

- Gemini: `C:/temp/agy-kqk-quarter-board`.
- Grok: `C:/temp/grok-kqk-quarter-board`.

Each contains only the same two initial files. Start a fresh reviewer context
in each directory; do not continue a previous method's conversation. The
prompt requires zero prior project knowledge, disclosure of remembered or
automatically loaded context, and no retrieval of author or previous-review
material. Workspaces and access instructions are not a claim of filesystem
sandboxing or certified freshness. Record actual access and preserve available
conversation/tool traces with the outputs.

The initial task asks for all candidates of the first applicable rule, labels,
state and literal implementation without added safeguards. It asks about
arrival, already-on-target cases, ties, goals reached by Black's reply,
player checks/calculations/memory and at most three genuine wording issues.
Do not force a criticism where the wording was clear. Initial deliverables
are `reading.md`, independent code with a run command, and `access.md`.

After separately retaining and hashing each initial response, give that
reviewer [02-measure.md](evidence/kqk-quarter-independent-2026-10-21/02-measure.md).
It requires the frozen selector, independent legal-start derivation, every
White choice and Black reply, actual board-history repetition on both turns,
fifty-move checks, harness controls, exact per-start longest-line statistics,
original logs, code identities and a stage-two access addendum. Missing moves,
failing branches or incomplete checks must be reported; they are not permission
to repair the selector silently. Keep the reviewers' findings separate.

Only after freezing that reviewer's measurement supply
[03-compare.md](evidence/kqk-quarter-independent-2026-10-21/03-compare.md) and
[03-author-source.zip](evidence/kqk-quarter-independent-2026-10-21/03-author-source.zip).
The later controller is `src/kqk/quarter.rs`, CLI `kqk_daniel --quarter`.
The archive holds the exact committed crate/build sources. Its raw SHA-256 is
`d4c39a10b35a304c319578b2be680007a0a5c4b6db91d0938823f0a25341d1e4`.
Compare corresponding states with each program's own memory, all candidates,
replies, priorities, continuations, targets and delegated mating tasks. Keep
original findings and inputs unchanged. Use approved WSL validation if Windows
executable trust blocks native testing; never change security settings.

## Preparation checks and status

The existing committed `tools/prepare_independent_review.py` built this packet.
A second in-memory build reproduced every output byte. The initial ZIP has
exactly the two expected members; the excerpt equals its committed contiguous
range, contains all six phases and 17 rules, and excludes Explanation and
unrendered template placeholders. Both reviewer folders have only those exact
initial bytes. The first receiver verification draft mistakenly expected 22
rules; its count assertion was corrected to the 17 present in the source,
without any change to the exported instructions or packet builder.

Gemini: initial reading pending. Grok: initial reading pending. Measurements
and later comparisons are pending. A prepared packet or a future machine
success does not establish human usability or publication readiness.


## Grok initial reading received, 2026-10-21

Frozen received snapshot commit:
`868ce227c4c69eb190d646cc2543ec906c96c3e8`.
The [reading](evidence/kqk-quarter-independent-2026-10-21/grok-stage1/reading.md),
[independent selector](evidence/kqk-quarter-independent-2026-10-21/grok-stage1/kqk.py)
and [access record](evidence/kqk-quarter-independent-2026-10-21/grok-stage1/access.md)
are retained byte-for-byte with the inputs, receipt and available session records.
Raw SHA-256 identities:

- Selector: `ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50`.
- Reading: `26eb4f725f5bfa7926d35a01d90a60ffb9212eaf8c18608e323c1b2499bf41de`.
- Access: `bd976f00638d367f4133e3c567f9710feb0df8472727b58c124d1dce5f56c72a`.

The implementation workspace is `C:/temp/grok-kqk-quarter`; the two reported
input paths are in `C:/temp/grok-kqk-quarter-board`. Their current bytes match
the prepared packet exactly. The receiver does not infer certified input
history merely from that match. All received artifact hashes were rechecked
against the exact committed snapshot before recording receiver results.
No method instructions, production controller or received source was edited.

### Interpretation and player obligations

The selector returns every candidate from the first applicable rule, with
rule labels and continuation state. Its demo alone picks a lexicographic
candidate; that ordering is not imposed by the method. Memory stores the
original phase-zero corner and the pending continuation, including deferred
B2 and R1 cage tests after Black's reply. Named rules skip phase-entry tests.
Z1 enumerates all immediate mates; M2 moves the queen to the final cage's
table square. Geometry and every legal king/queen move are implemented with
standard-library Python, without an engine, tablebase or chess library.

The reading explicitly covers initial target occupancy, arrival, ties,
Black's reply achieving a goal, the table and the different L3/M1 behavior
when already on the support square. It identifies geometric/path distance,
rectangle membership, attack/guard tests, minimum cage sizes, rule scanning
and original-corner/continuation memory as burdens on the player. These are
predictions about usability, not observations of human learners.

### Three actual wording choices

**GQ1 — Proceeding and skipping phases.** "Proceed to phase N" resumes
phase scanning at N; a failed entry skips onward. An entered phase with no
candidate stops rather than restarting. This is consistent with the common
entry convention and preserves an actual missing move as a failure. A1 can
already produce a one-line cage, so skipping phase three's failed entry
matters. Grok's concern about an entered but empty phase is hypothetical,
not a demonstrated failure or justification for a new fallback.

**GQ2 — Distance to a queen shrink target.** The chosen route is geometric,
outside the cage except for its endpoint. It is not a hypothetical sequence
of legal moves onto the target; actual king moves still must be legal.
This fits "distance one means guarding the target", including an attacked
target that the king must guard from outside. The alternative legal-route
reading remains recorded; no interpretation was silently replaced.

**GQ3 — What confines Black in the final cage.** The chosen reading counts
the interior squares not attacked by the queen and requires exactly two
side-neighboring edge squares, including the cage corner. White's king does
not remove extra interior squares from that count. This follows the stated
"queen and board edges" restriction and yields the eight table patterns in
Grok's corner-position selfcheck. Counting our king's attacks as well would
be another reading, not a discovered failed line. The corner-position census
is not an all-start mating measurement.

The first choice is a phase-reading convention, the second a distance
interpretation, and the third a confinement interpretation. None currently
establishes a method failure. The exhaustive next stage should retain each
chosen reading and report any reachable empty phase or bad ending without
silently repairing it.

### Receiver verification

Pinned receiver checker: `tools/checks/kqk_quarter_grok_initial_check.py`,
exact commit `82864d1b842902ed59e7cb6c7fd38d2bcd4c1a3f`, LF SHA-256
`a966d6a354f36735f95ab76d011dfcad860cff65b817be724e0c2429adaaa1e3`.
The [receiver receipt](evidence/kqk-quarter-independent-2026-10-21/grok-stage1/receiver-receipt.json)
and [scoped results](evidence/kqk-quarter-independent-2026-10-21/grok-stage1/receiver-checks.json)
record:

- The frozen program's selfcheck reproduces with zero failures. It checks
  table/corner definitions, 360 specified corner-opposition pictures and
  112 sample games; all samples mate within 50, longest 21 White moves.
- The receiver independently replays all 112 games, totaling 922 White
  moves, using python-chess for move legality and final checkmate. These
  samples use one lexicographic White choice and fixed/random Black
  policies, not every permitted branch.
- On 256 deterministic legal positions, all 7,090 legal White moves and
  their 27,709 legal Black replies match python-chess, including 446 queen
  captures. Child piece placement, check, mate and stalemate agree on those
  samples. This is a scoped mechanics check of the custom implementation,
  not an exhaustive proof of either its move generator or method.
- No full draw-history audit was performed. The sample player counts only
  White-turn repetitions; the measurement harness must check both turns,
  across different method memories, and the fifty-move rule as required by
  the separately supplied measurement prompt.

Reproduce these initial checks without author code or all-start measurement:

```text
python -X utf8 -B tools/checks/kqk_quarter_grok_initial_check.py --input decisions/evidence/kqk-quarter-independent-2026-10-21/grok-stage1 --output target/grok-kqk-quarter-initial-check.json
```

### Access scope and next stage

The access record reports Grok 4.7/xAI from its session identity, Python
3.12.10, empty memory indexes, no opened skill bodies and no author project,
review or measurement access. Version/build identity and complete prior
context are not independently certified. The receiver retained six relevant
session files and eleven terminal logs as exact members of `session-records.zip`,
with source paths and raw member hashes in the receipt. The chat-history
snapshot contains 61 records, including 22 tool-result records. Retention
alone is not a certification of every access or hidden host input.

Grok's initial files are frozen. It may now receive the unchanged
`02-measure.md` in the local coordinator directory. The method selector must
remain frozen and the all-start harness must explore every candidate and reply,
validate custom chess mechanics independently, test draw handling and report
any missing move as a failure. Keep all revised harness versions and original
logs separately identified. Do not give the author archive or another
reviewer's results yet. Gemini's initial reading remains pending.


A neutral [stage-two mechanics note](evidence/kqk-quarter-independent-2026-10-21/grok-stage1/stage-two-mechanics-note.md)
was prepared for this custom implementation. Local coordinator file:
`02-grok-mechanics.md`, raw UTF-8 LF SHA-256
`009f683a085f38f4ac25f755110226a9b4df191277e340d9cd49a002b95f76b1`.
Supply it with `02-measure.md`; record actual delivery as an additional input.
It requires independent legal-move/reply validation across the measured graph
and the existing draw controls without changing the frozen selector. It
contains no author results, code, intended move choices or other review.
The original common measurement prompt and initial packet are unchanged.


## Gemini initial reading received after model switch, 2026-10-21

Frozen received snapshot commit:
`7accada0abb54810184cedab73402b65bca6db5f`.
The [reading](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/reading.md),
[independent selector](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/kqk.py)
and [access record](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/access.md)
are retained byte-for-byte. Raw SHA-256 identities:

- Selector: `1cf3cb3e1bd33d5cbd72c21c31d69a8a35d067dd43d015353341ca094920b69c`.
- Reading: `95e0263f992a9fe9966512d3cf15b182c7674ba46973aa7acb1565f0597266b4`.
- Access: `1b76c91b80003659760e9adce37d6abe7d297b06e0af2d891920f0f04ee05a7e`.

Current input files at the reported `agy-kqk-quarter-board` read paths match
the prepared packet exactly. Output files are in `C:/temp/agy-kqk-quarter`.
The [receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/receipt.json)
records both paths, their identities and exact session-archive members.
All snapshot hashes were rechecked against committed Git blobs before
recording the receiver results. Source syntax parses.

### One initial review, two model settings

The session began with Gemini 4 Argon (High). After quota exhaustion Daniel
switched it to Gemini 3.8 Flash (High) and asked it to continue without looping.
The completed files disclose both settings and that user input. This is one
Google-provider review with a model change, not two independent reviewers.
Exact deployed model checkpoint/build identifiers are not certified.

Updated transcripts, task logs and the original `test_sim.py` and
`check_games.py` prototypes are retained in `session-records.zip`. The earlier
trace contains five interrupted-stream errors and automatic continuations.
The original prototype logs report a legal-start initial-move census and
1,000 random games; the completed selector is a different file identity.
Those prototype results must not be presented as an exhaustive measurement
or validation of this frozen final source. The unfinished larger test was
cancelled. No new all-start measurement is claimed by this receipt.

### GGMQ1 — L1 adds a reaching exclusion and omits an instructed mate

This is a concrete discrepancy in the independent reading/implementation,
not a demonstrated failure of the written method.

L1 says "without going past Black's rank or file". Unlike R2, it does not
say "without reaching or crossing". Gemini's first wording point explicitly
chooses the stronger condition for L1 and its helper
`without_crossing_black` rejects destinations on either Black line.

Witness: **White Kc6/Qf7, Black Kd8**, White to move:
`3k4/5Q2/2K5/8/8/8/8/8 w - - 0 1`.
Only phase four's entry holds. The queen can reach d7, the a8 rank-cage lock,
on a guarded square without passing Black's file. **Qd7#** is legal and
checkmates immediately. The frozen implementation instead returns L3 Kb6;
its L1 candidate list is empty.

The reading claims Black can escape from d8 to e8 after Qd7+. That is
incorrect: the queen on d7 attacks e8, and Black actually has no legal reply.
The receiver reproduces this discrepancy in all eight board symmetries.
The written instruction and production controller were not changed to match
the extra restriction. No author-controller comparison was performed here.

### GGMQ2 — Other wording points and implementation scope

The four-square-cage reading follows the explicit definition: only size six
is forbidden. A queen move creating a guarded 2x2 cage with Black in the
corner is mate. The receiver confirms all eight table configurations with
White already on the support square: the fresh scan selects A1's mating
move and produces size four. This is not a reason to forbid that cage or
force the later M2 label.

The phase-four table-row question is useful readability feedback: the table
introduces finishing squares by the final cage, but L1-L3 need the targets
before that cage has been reached. Gemini identifies the row using the
current one-line cage's corner and orientation. That chosen reading is
retained; no additional playing instruction or definition is adopted here.

The reading records priorities, original-corner and continuation memory,
arrival/already-on-target cases, ties, Black-reply goals, route distances,
cage minimization and player burden. Its broad boundary summary should not
turn every "without going past" into R2's stricter reaching prohibition.
Its statements about simulation do not establish either exhaustive success
for this source or observed human usability.

The selector mutates parts of the input state dictionary when initializing
phase zero or resolving some continuations. Any later harness must preserve
state keys and branch copies carefully rather than assuming a pure API.
This is an interface behavior to account for, not a new method rule.

### Receiver evidence

Pinned checker: `tools/checks/kqk_quarter_gemini_initial_check.py`, exact
source commit `522ed297808dd76325b3169e5f2813f0abcd6c21`, LF SHA-256
`3a2ccbe81dc22d2e1c86b137f9bb8f76bbe8dd574894c89a1ccb1db341e7113b`.
The [receiver receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/receiver-receipt.json)
and [witness results](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/receiver-checks.json)
record eight reflected L1 discrepancies and eight four-square mating-cage
checks. The checker imports only the frozen independent code and ordinary
python-chess mechanics. It edits neither the source nor the written rules,
and does not compare the author's implementation or exhaustively measure mate.

### Follow-up before measurement

A [specific L1 question](evidence/kqk-quarter-independent-2026-10-21/gemini-stage1/L1-followup.md)
is prepared locally as
`C:/temp/kqk-quarter-review-2026-10-21/01-gemini-L1-followup.md`, raw UTF-8 LF
SHA-256 `30851a0591239d51df5a6c2d47c4a9d469b656cf3829438d7165e8c55c48162d`.
It asks Gemini to check Qd7 and the claimed e8 escape, classify the discrepancy,
and preserve the frozen first reading. It asks for only the concrete check,
without repeating a census or random-game run. If a revision is made it must
be saved separately under `revision-02`, with source/reading identities and
an access addendum recording this post-initial input. It is not another blind
first reading. Record actual delivery and reply when received.

Do not supply the measurement prompt or author archive yet. Resolve and
separately freeze any revised implementation before choosing which run to
measure; never overwrite the original interpretation or attribute prototype
results to revised code. Grok's independent measurement can proceed without
receiving this finding. The access record reports only the two supplied
project inputs, no author source or other review, and identifies built-in
skills as not read. Retained transcripts support auditing that report but
cannot certify all hidden host context or prior freshness.

## Grok exhaustive measurement received, 2026-10-21

Frozen measurement snapshot commit:
`27fc96de09cad474e6e7853142fa575389e1e57c`.
The [report](evidence/kqk-quarter-independent-2026-10-21/grok-stage2/measurement.md),
[summary](evidence/kqk-quarter-independent-2026-10-21/grok-stage2/measure-summary.json),
both harness versions, original logs and
[stage-two access addendum](evidence/kqk-quarter-independent-2026-10-21/grok-stage2/access-stage2.md)
are retained byte-for-byte. The selector, initial reading and initial access
record match the stage-one snapshot exactly. All reported input hashes match
the retained inputs, including the additional mechanics note. The
[receipt](evidence/kqk-quarter-independent-2026-10-21/grok-stage2/receipt.json)
lists raw identities and 45 exact session/context/terminal/compaction members
in the updated session archive. Every retained file was checked against its
committed Git blob before recording receiver results.

### Result for the frozen independent reading

| Indicator | Result |
| --- | --- |
| Legal starts | 144,508 |
| Starts mating on every permitted branch | 144,508 |
| Maximum White moves | 37 |
| Sum of per-start longest lengths | 2,244,404 |
| Mean, each start once | 561,101/36,127 = 15.53134774545354 |
| Method-memory graph | 294,072 nodes, acyclic |
| White candidate edges / Black replies | 640,656 / 2,119,184 |
| Failures or draw-producing lines | None found |

The 144 longest starts include the lexicographically first FEN
`1Q5K/8/8/2k5/8/8/8/8 w - - 0 1`. The saved line ends in
37. Qg2# under M2. Its 37 White moves, 36 Black replies, SAN, rule labels,
successor placements and final mate were replayed against the frozen selector
and python-chess, with no repetition or fifty-move claim.

The independent source SHA-256 remains
`ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50`.
Harness v2 raw SHA-256 is
`d7eee7b0d93ac5603cecdac9faef88b860099cb12908d4d64a91696c484df475`,
recorded before the reviewer run. That process ran 12:03:29 to 12:08:24
Europe/Zurich and exited zero. V1 aborted in the python-chess queen-capture
comparison and produced no summary. Its only executable difference from v2
is `m.to` becoming `m.to_square`; the other change is the version docstring.
No selector revision is involved. Keep the failed version and log.

### Receiver reproduction and scope

Pinned receiver checker:
`tools/checks/kqk_quarter_grok_measurement_check.py`, exact source commit
`116f6efa9710d4dfced20159485c2caf3c32f082`, raw UTF-8 LF SHA-256
`1c9318f5b78665fc7c376d06b8be49c018a8cba311cb8ea1fcd342fc09ba9597`.
Its [results](evidence/kqk-quarter-independent-2026-10-21/grok-stage2/receiver-checks.json)
and [receiver receipt](evidence/kqk-quarter-independent-2026-10-21/grok-stage2/receiver-receipt.json)
record a fresh full rebuild and analysis using the frozen harness, without
author code. All reported primary counts, the complete length histogram,
draw conclusions, saved longest game and mechanics comparison reproduce.
This is a receiver reproduction of Grok's harness, not another independently
derived selector or an author-controller comparison.

The supplied controls reproduce. A separate path-local toy oracle also agrees
with the actual DAG analyzer on 260 cases: second versus third visits on
both turns, siblings, failure beside mate, empty candidates, the move-50/51
boundary and deterministic generated DAGs. This checks the actual analyzer
in addition to the harness's separate small-graph history evaluator.
The first receiver wrapper commit `24aee91` passed scoped checks but its
full run stopped at Windows worker import before graph evaluation. The pinned
version fixes that import setup; it changes neither frozen source file.

Full chess mechanics checks reproduce: 249,984 distinct placements give the
same 144,508 legal starts; White move sets agree on all starts; Black move
sets agree on all 223,944 nonadjacent-king placements. Check, mate, stalemate
and queen-capture comparisons have zero disagreements, including the 79,500
distinct Black-turn boards emitted by the graph.

**Reporting qualification:** the harness examines repeated-board groups with
at least three memory nodes (White) or emitting parent nodes (Black). Its
zero chains of length three therefore supports no threefold repetition on
either turn. Groups of size two are skipped, so the reported chain maximum
of one does **not** prove the broader sentence that every board occurs at
most once on a line. That sentence remains unestablished by this computation;
the qualification does not affect the mating or no-threefold result.
The longest line is well below the fifty-move boundary. The reviewer's
move-50 convention differs from a library claim flag at clock 99 for some
nonmating moves; no measured line approaches that boundary.

Neither run retains a complete graph or per-start length array as an output
artifact; the source and harness reconstruct them. The retained histogram
does not alone establish per-start equivalence with the author controller.
The access addendum reports Grok 4.7/xAI, custom method mechanics with
python-chess 1.11.2 as reference, the two stage-two inputs and a workflow skill,
with no author source, author results or other review opened. Hidden host
context, exact deployed model identity and prior freshness remain uncertified.

### Next stage

Grok may now receive the prepared `03-compare.md` and `03-author-source.zip`.
Compare every reachable candidate, base rule, legal reply and successor using
each program's own memory, preserving all frozen results and explaining any
differences. This result confirms the measured independent reading; agreement
with the author's implementation and actual human usability are still separate
questions. Gemini's L1 follow-up remains pending and must stay separate.
No method instructions or production controller were changed by this review.

## Gemini L1 follow-up and separate revision received, 2026-10-21

Daniel supplied the prepared L1 follow-up to Gemini and returned its answer.
Gemini confirms that Qf7-d7 is legal and checkmates, that Qd7 attacks e8,
and that importing R2's reaching prohibition into L1 was an interpretation
and implementation discrepancy. The written L1 permits reaching without
going past. No change to the adopted method is needed to resolve this case.

Frozen revision snapshot commit:
`b8ec0cbffb75d89fc6b694cb83712d5be8f4e26f`.
The original selector, reading and access record remain byte-for-byte equal
to the stage-one snapshot, including the original incorrect interpretation.
The separately retained [revised selector](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/kqk.py),
[reading](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/reading.md)
and [access addendum](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/access.md)
match the reported raw SHA-256 identities:

- Source: `0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3`.
- Reading: `de4d87d922e8ab31d10a72800bc03381f7540d0843efdc5c0b49e2e47f3d1601`.
- Access: `3240582858f773a66bb80efc65569099e975ea5c4400be843313122ee2b29e48`.

The new `without_going_past_black` helper permits landing on Black's rank
or file while rejecting destinations strictly beyond it. Only L1 calls it.
After accounting for this helper and call, executable ASTs are equal:
other differences are documentation and removal of a demo comment. The
[source diff](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/source-diff.patch)
is retained. The original stricter helper remains unchanged for other rules.

### Scoped receiver verification

Checker: `tools/checks/kqk_quarter_gemini_revision02_check.py`, source commit
`bcb25680a3382cbffc37c1656346a923677ae6ef`, raw UTF-8 LF SHA-256
`fb8d723566922106b3d27a3dd3133327076c9047bdf2dc86a9db3e10e957e0e4`.
The [results](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/receiver-checks.json)
confirm all eight reflected witnesses: the original selects L3; revision-02
selects the instructed L1 mate. The helper allows reaching but rejects going
past in those reflected cases. All eight earlier four-square A1 mating cases
remain permitted and mate. No census, random-game run, exhaustive measurement
or author-code comparison was performed. All frozen bytes and the checker
were verified against their committed Git blobs before recording results;
the [receiver receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/receiver-receipt.json)
records identities and scope.

A minor explanation error remains in the revised reading/access and pasted
answer: Kc6 does not attack c8 (king distance two). Qd7 attacks c8, so this
does not undermine the mate or the corrected code. Preserve the received
wording and qualify that attribution rather than silently editing the record.

### Provenance and measurement handoff

This is the same Google-provider review continued after a specific receiver
question, not a new blind derivation or another reviewer. The initial
Argon-to-Flash model change remains disclosed. The new access addendum
records the follow-up, witness, revision and preserved originals; it does
not repeat a complete tool/model/environment inventory. An updated trace
archive retains 61 exact session/transcript/task/scratch/input members, with
paths and hashes in the [snapshot receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/receipt.json).
No author source or other review was supplied in this follow-up. Hidden
host context and exact deployed model identity remain uncertified.

Gemini may now measure **revision-02**, with the unchanged common
`02-measure.md` and the specific
[measurement handoff](evidence/kqk-quarter-independent-2026-10-21/gemini-revision02/measurement-handoff.md).
Local handoff file:
`C:/temp/kqk-quarter-review-2026-10-21/02-gemini-revision02.md`, raw UTF-8 LF
SHA-256 `762ba44ea3fc2dfe37dd8ccddb5752d4be5f1974f220623c12e016831a8140f2`.
It binds the run to the revised source/reading/access hashes, keeps all
originals frozen, requires distinct records and a full stage-two access
addendum, and calls out mutable state isolation in the measurement harness.
The actual evaluator must pass draw/failing-choice controls. No result from
the initial prototypes transfers to this source. Record delivery and results
when received. Keep author code closed until this measurement is frozen;
Grok's separate comparison can proceed independently.

## Grok author comparison received and reproduced, 2026-10-21

Frozen comparison snapshot commit:
`2f758e78eda2986454eff549c3433fb2407f31d0`.
The [comparison](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/comparison.md),
[machine report](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/compare-report.json),
comparison harness and [access addendum](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/access-stage3.md)
are retained without editing. Stage-one and stage-two source/reading/access,
both measurement harness versions, logs and results remain byte-identical to
their frozen snapshots. The source archive matches the earlier committed
archive and every extracted source member. An updated session archive retains
68 exact context/conversation/terminal/compaction members, listed in the
[receipt](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/receipt.json).

The [raw author graph](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/author-graph.zip)
is retained as a ZIP member, 144,511,733 bytes, raw SHA-256
`cff7e66ce588ece31f2e3f3f4bc91167fee648659dfcc09ec80dac991409ccf1`.
Its header identifies runtime source `cb118d80c3a47924` and the quarter-board
method. Grok built the unchanged archive with native Windows Cargo/rustc
1.96.1; it reports successful execution without a Smart App Control block
or WSL. The receiver also ran that native author binary successfully and
generated a fresh graph with exactly the same raw hash.

### Complete reachable behavior and each start's length agree

The receiver traverses **294,072 independent states paired with all 293,128
author states**, covering 2,120,312 paired reply/terminal edges. Every White
candidate, selecting base rule, legal Black reply, resulting board and
normalized successor memory agrees. Original-corner memory remains in the
independent state throughout the walk; it is not discarded before selecting.

All author graph lengths satisfy the longest-line recurrence at every node,
with strictly decreasing child lengths. Combined with the complete rooted
paired traversal, this establishes **the same L(s) for every starting FEN**.
The matching histogram alone would not establish that claim. Grok's comparison
script checks child memories but does not explicitly compare each child FEN;
the receiver's additional concrete successor-board checks close that gap.
Four negative controls reject missing/negative targets, wrong boards and wrong
memories. The result remains all 144,508 starts mating, maximum 37, sum
2,244,404 and mean 561,101/36,127. The author's nine-decimal printed mean is
ordinary rounding, and its different printed longest start is another of the
144 starts of length 37.

The raw-memory excess is fully explained: 1,008 independent records carry an
unused corner outside Z4, producing 944 additional copies after normalization.
Those copies add 2,040 M1 and 16 M2 candidate edges. Thus 640,656 raw candidates
become 638,600 normalized candidates, and 1,128 raw mating edges become 1,112.
All other rule tallies agree directly. Terminal memory also differs (null
versus Done), but mate ends the line and no terminal continuation is enqueued.

### Function probes and differences outside the reached graph

A retained Rust probe calls the actual unchanged author library, rather than
only a Python transcription. Across all 144,508 legal White-to-move positions,
both final-cage procedures identify the same 896 cages and the same lock,
support and mating squares. On all 61,824 legal two-target positions, the
nearest-target approach reading and the author's minimum-over-targets filter
give the same candidate king moves. Grok's original route-filter scan was an
unretained one-off command; the receiver supplies a separate reproducible
probe and does not attribute its output to the original comparison harness.

Two injected continuations reproduce the reported differences:

- `8/8/8/8/8/8/4Q3/K5k1 w - - 0 1`, with continuation L1, is already final.
  The independent selector supplies **two alternative L3 moves**, Ka1-b1 and
  Ka1-b2. The author returns no move because its helper rejects an already
  final cage. This is not a two-move sequence. The exact FEN places Black on
  **g1**, despite the report's h1 prose label. The FEN/memory pair is absent
  from the reached graph; ordinary entry chooses the mating phase instead.
- `8/8/8/8/k1K1Q3/8/8/8 w - - 0 1`, scanned from phase three, has no cage.
  The independent entry holds because there is no one-line cage, then stops
  with no candidates. The author requires a cage and skips the phase; it also
  supplies no move. This injected pair is absent from the reached graph.

These are continuation/helper-scope differences outside play from legal fresh
starts. No production or instruction correction is adopted here.

### Receiver identities, execution and remaining scope

Receiver checker and direct-library probe source commit:
`21f0d9cbd4214c37c266d565d786008c2c388fe6`.
Raw UTF-8 LF source SHA-256 identities:

- `tools/checks/kqk_quarter_grok_comparison_check.py`:
  `c41b0bcf9ce4d446d7677f2fd69cabf0ef89855a85264e7485b4b3df1c1b684b`.
- `tools/checks/kqk_quarter_grok_author_probe.rs`:
  `91a0972f387c6e155b80e5c13475e45ae69d7fe3ec218c534f074582af23e78e`.

The [receiver results](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/receiver-checks.json)
and [receiver receipt](evidence/kqk-quarter-independent-2026-10-21/grok-stage3/receiver-receipt.json)
record identities, the per-start length-row digest, exact commands and scope.
All retained source/graph/report hashes were verified against their frozen
Git blobs before recording the result. The native receiver probe uses rustc
1.96.1 for `x86_64-pc-windows-gnu`. Linking initially against the reviewer's
release rlib failed with an unrecognized file-format error; rebuilding the
unchanged archived library with native rustc succeeded. No security setting
was changed and WSL was not needed. Original separate comparison stdout was
not available; retained session logs and reports are not presented as a newly
recreated original run log. Probe stdout has a recorded digest, not a saved
full output artifact; the pinned probe reconstructs it.

This completes Grok's computational review and comparison for this instruction
packet. It is a code-aware stage, not another independent reading or human
trial. This stage does not rerun draw histories: the independent stage-two
draw audit remains the evidence, and the matched concrete paths preserve that
conclusion. Its earlier at-most-once reporting qualification still applies.
Exact deployed model identity and hidden host context remain uncertified.
Gemini's separately frozen revision-02 measurement is still pending; no Grok
source/result should be supplied to that unfinished independent measurement.

## Gemini revision-02 measurement received and separately audited, 2026-10-21

Frozen measurement snapshot commit:
`6f70eb2b577c1e2b298ccbe640727472a15e041d`.
The [report](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/measurement.md),
[machine summary](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/measurement_summary.json),
[per-start length array](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/per_start_lengths.json),
original log, harness and [access addendum](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/access_stage2.md)
are retained byte-for-byte. All three revision-02 files retain their earlier
hashes; the original first-stage files also remain frozen. The retained
[receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/receipt.json)
lists raw identities and 236 exact updated session/transcript/task/input/scratch
members. The pasted response is retained separately. Earlier benchmark and
harness revisions were not all kept as separately frozen named files; their
available traces are not a substitute for missing exact version snapshots.

The reported evaluation ran 13:16:04 to 13:18:30 on 2026-10-21, local time,
with 146.21 seconds reported for evaluation. Original stdout logs successful
report completion; the machine summary does not contain an explicit process
exit-status field. The harness hash was printed before the run:
`28749d78fab9bb63f6ae8db9dbeaf0a94f03f0b63c986b553742b2304719e655`.
The selector remains
`0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3`.

### Reported totals confirmed; original draw-check claim qualified

The report gives all 144,508 legal starts mating, maximum 37 White moves,
mean 15.53134774545354 and no failures. The array contains 144,508 lengths,
sum 2,244,404, exact mean 561,101/36,127, and the stated histogram with 144
starts of length 37. The receiver independently reproduces **each array
entry** from the unchanged selector, in the enumerator's recorded order.
This confirms the totals without an author-controller comparison.

The supplied six controls reproduce, but the received evaluator has a general
cached-history defect. A cached suffix is reused when the current board has
not occurred earlier; a later board in that suffix can nevertheless already
have occurred twice in the prefix. The cache bypasses that third-visit check.

Concrete generic evaluator witness, not a failure of the playing method:
begin at `k7/3Q4/2K5/8/8/8/8/8 b - - 0 1` and play the legal prefix
`a8b8 d7e6 b8a8 e6d7 a8b8 d7d6 b8a8`.
The query is now `k7/8/2KQ4/8/8/8/8/8 w - - 7 5`, with a first occurrence
of this current board. A toy selector plays Qd6-d7, then Qd7-b7# with step
memory. A fresh query without the prefix succeeds in two White moves.
With the prefix's board counts initialized, the uncached evaluator detects
the third Black-turn board after Qd7, returning
`(False, 'threefold_repetition', 4)`. The warmed evaluator instead returns
`(True, None, 2)`. Both calls use the same legal history and current query.
The prefix's earlier method states may be distinct; this control concerns
the evaluator, not the frozen method selector.

Control 6 also replaces `_dfs_white` completely with a mock, so it does not
test the actual evaluator's move-limit handling. The repeated-visit control
does not separately assert both turns or test warmed suffixes. The original
report's general control/draw-completeness claims must therefore be qualified.
The frozen harness and report were not silently repaired or overwritten.

### Separate receiver graph and history audit

The receiver constructs a fresh graph from every legal start using only the
unchanged Gemini selector and ordinary python-chess mechanics. It retains all
state fields, copies mutable state before selection, explores every candidate
and reply, and does not reuse the received evaluator's cached verdicts:

| Indicator | Receiver result |
| --- | --- |
| Reachable board/method states | 407,360 |
| White candidates / Black replies | 804,728 / 2,569,296 |
| Mating edges | 1,352 |
| Topology | Acyclic |
| Per-start length disagreements with saved array | 0 |
| Maximum / sum of root lengths | 37 / 2,244,404 |
| Illegal moves, missing candidates, stalemate or queen loss | None |
| Board histories with a third occurrence | None on either turn |

The reusable history analyzer checks actual path reachability among all board
groups large enough for three occurrences: 51,688 White groups and 67,688
Black groups. None has a third visit on one path. Counts on sibling branches
are not combined, and method memory is absent from the board key. This does
not claim that every board occurs at most once; groups of size two need not
be examined to exclude threefold. The analyzer agrees with an independent
complete-path oracle on 250 small DAGs. Maximum 37 White moves excludes the
fifty-move boundary from the specified zero-clock starts.

The saved PGN starts at `8/8/8/8/8/4k3/8/K6Q w - - 0 1` and ends
37. Qb7# under M2. Every move and White rule label matches the selector,
ordinary legality and final mate; neither draw claim occurs on that line.
The receiver graph is reconstructed in memory, not retained as a full graph
artifact. Gemini's 407,360 memo entries were also not exported as a full graph;
the saved per-start array, source and checkers remain reproducible inputs.

Receiver checker/library source commit:
`94f17f4fcb61b53b995ede8c547925235ae9c241`.
Raw UTF-8 LF SHA-256 identities:

- `tools/checks/kqk_quarter_gemini_measurement_check.py`:
  `755ddc894867f2a3235803a270c1f2cf949469506f073d0070f62475bc071517`.
- `tools/checks/acyclic_board_history.py`:
  `2b67e9b282896a5ebc80c62a54316e1208809e24cdc248da3d47f3024faa7344`.

The [receiver results](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/receiver-checks.json)
and [receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/receiver-receipt.json)
retain the counterexample, reproduced controls, history audit, scoped replay
and identities. Frozen artifacts and both checker sources were verified
against committed Git blobs before the result was recorded. These are separate
receiver findings, not a retroactive repair of the original measurement.

### Proceed to comparison with qualifications preserved

A [comparison handoff](evidence/kqk-quarter-independent-2026-10-21/gemini-stage2/comparison-handoff.md)
is prepared locally as
`C:/temp/kqk-quarter-review-2026-10-21/03-gemini-measurement-feedback.md`, raw
UTF-8 LF SHA-256
`f87c241595679c5fedd2cf6886e452512fb1e77830ac69494c0fcb2c29e26f5a`.
Supply it with the unchanged `03-compare.md` and `03-author-source.zip`.
It asks for a separate clarification/access addendum preserving the original
cache/control limitation, then comparison of all reached candidates, rules,
Black replies, concrete successor FENs and memories. No new full measurement
is required merely to acknowledge the note. The per-start array must be joined
by the frozen enumerator's FENs rather than assumed author row numbers.

The stage-two access record discloses both model settings from the same
Google-provider review, Python 3.12.10/python-chess 1.11.2, the two measurement
inputs and the earlier L1 follow-up. It reports no author source, author results,
engine/tablebase or other reviewer accessed. Exact deployed model identity,
complete hidden host context and prior freshness remain uncertified. The
revision remains a post-initial-question implementation, not another blind
derivation. No adopted instruction or production controller changed. Gemini's
author comparison is pending; this stage confirms the revised independent
implementation's outcomes and does not establish observed human usability.

## Gemini author comparison received; receiver completes full coverage, 2026-10-21

Frozen comparison snapshot commit:
`a5fcc85b18d729bb44ab992a1f9e7d78f178093b`.
The [comparison](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/comparison.md)
and [access addendum](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/access_stage3.md)
are retained without editing. Both copies of the comparison in the reviewer's
workspace are identical. Their actual external raw hashes are:

- Comparison: `e6cd28b31b3fe7d58c3a8944b4f0ac4d5ddd99a1bce133021b86486913a60130`.
- Access: `c2427efe849238c0f4f7a65d7f6a3d7986404d51566018c46229f1c0423614a5`.

Some embedded artifact-hash rows refer to earlier versions and are not the
current external file identities. The receiver uses these freshly checked
hashes and the [receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/receipt.json).
All initial/revision/measurement files match their earlier frozen snapshots,
and the reviewer's pre-comparison snapshot copies match those same bytes.
An updated archive retains 284 exact session/transcript/task/input/scratch
members, including the original comparison outputs. No separately runnable
reviewer comparison harness or machine comparison summary was retained.

### Actual reviewer coverage and receiver completion

The retained [tool outputs](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/reported-scope-tool-outputs.json)
establish narrower coverage than the report's broad later-state claims:

- All 144,508 **starting decisions** have identical moves and rule labels.
- All 144,508 **per-start lengths** are joined by FEN and agree.
- An additional command reports a **10,000-edge sample**.

The trace does not establish a full comparison of every later method state.
Preserve that distinction; the following complete traversal is receiver work,
not a retroactive enlargement of what Gemini ran.

The receiver pairs all **407,360 Gemini states with every one of the 293,128
author states**, keeping the entire dictionary before each selection. It
checks every candidate, base rule, legal Black reply, concrete successor
placement and normalized continuation. All agree. Each saved root length is
also independently joined to its author root by placement; none differs.
The author graph's longest-line recurrence was checked at every node. Thus
the two controllers have equal L(s) separately for every starting position.

All 144,508 starts mate, maximum 37 White moves, sum 2,244,404 and mean
561,101/36,127. The canonical sorted per-start FEN/length rows have UTF-8 LF
SHA-256 `ebc4bd2fdd3485ad8e04ab0905ae93fc6004ba1306457dad96e34c4789e30fd8`.
The same 37-White-move longest line is printed by the author CLI and appears
in Gemini's saved PGN: **73 plies**, ending Qb7#. The report's table says
37 plies, which is a unit error; its detailed 37-White/36-Black description
and move sequence are correct.

### Representation counts and scope corrections

The report puts Gemini's larger raw counts in both controller columns without
identifying duplicated memory. These are valid counts for the paired graph
when an author state is visited once per Gemini memory, but they are not the
native author's normalized graph totals:

| Indicator | Gemini raw memory | Author normalized memory |
| --- | --- | --- |
| Reached states | 407,360 | 293,128 |
| White candidate edges | 804,728 | 638,600 |
| Legal Black reply edges | 2,569,296 | 2,117,144 |
| Mating edges | 1,352 | 1,112 |

The 114,232 additional records retain inactive dictionary fields. Every alias
was actually tested before normalization; no assumption that a field is
irrelevant substitutes for selecting with it. Mating counts are **edges or
candidate choices**, not separate terminal graph nodes. The receiver results
retain all raw, normalized and duplicate rule tallies.

Restrict equivalence to reached play. The report's unconditional phase-three
entry and global equivalence wording is too broad. With no cage, Gemini's
phase-three entry (`not is_one_line_cage`) holds while the author's entry
requires a cage; both return no move in the injected blocked-line example.
On the already-final cage `8/8/8/8/8/8/4Q3/K5k1 w - - 0 1`, a manually
injected L1 continuation gives L3 Ka1-b1/Ka1-b2 in Gemini while the author
returns no move. Those injected pairs are absent from reached play. The
Gemini cases are reproduced here; the unchanged author's counterpart guards
were executed in the earlier pinned Rust probe `21f0d9c` against the same
runtime source. No additional playing correction is adopted.

The stage-three report acknowledges the earlier history-cache and mock-control
limitations. The cache defect remains **demonstrated**, rather than merely
theoretical or limited to cycles in method memory. Acyclic method state alone
does not exclude repetition of a board. The separate stage-two receiver path
audit established no third board occurrence on either turn for this actual
source, and the present concrete-path pairing preserves that result. The
original generic evaluator is not retroactively repaired or re-certified.

### Reproducible receiver identity and completion

Receiver checker source commit:
`5ca8c1e1c5b1f277fc52bf25c3a3d327d93666d8`, raw UTF-8 LF SHA-256
`ee7a9dcf67b188d295e1f819c4c53d98c2b1437222f4cefdc20989c3ae6637e2`,
file `tools/checks/kqk_quarter_gemini_comparison_check.py`.
It reuses only the pinned author-graph reader from
`tools/checks/kqk_quarter_grok_comparison_check.py`, source `21f0d9c`, raw
UTF-8 LF SHA-256
`c41b0bcf9ce4d446d7677f2fd69cabf0ef89855a85264e7485b4b3df1c1b684b`.
No Grok selector is imported or executed in this receiver comparison.

The extracted Gemini author workspace matches every committed source-archive
member. Its native Windows binary reports `cb118d80c3a47924`; the receiver
generates a fresh [author graph](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/author-graph.zip)
with raw SHA-256
`cff7e66ce588ece31f2e3f3f4bc91167fee648659dfcc09ec80dac991409ccf1`.
This is labelled a fresh receiver generation, not an original reviewer dump.
Native execution succeeded without a WSL fallback or security-setting change.

The [receiver results](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/receiver-checks.json)
and [receipt](evidence/kqk-quarter-independent-2026-10-21/gemini-stage3/receiver-receipt.json)
include counts, the longest-line check, four rejected invalid-target controls,
identities and scope. Frozen source/data and checker bytes were verified
against their exact committed Git blobs before recording the result. This
stage does not repeat draw histories or claim another blind review.

The KQK quarter-board computational review cycle is complete for both provider
reviews, with Gemini's missing later-state comparison supplied by the receiver
and all report limitations preserved. The initial Argon-to-Flash history,
specific post-initial L1 revision and model/access uncertainty remain disclosed.
Neither adopted instructions nor the production controller changed here.
No further full AI run is required merely to acknowledge these reporting
qualifications. This completes computational verification of the reviewed
packet, not observed human practice or publication-readiness certification.


## Readability and session-cost retrospective, 2026-10-21

Daniel asked why Gemini's review took unusually long, which follow-ups
concerned instruction wording, and which phrases Grok found difficult.
This is a retrospective of the retained original materials, not a fresh
blind review or an adopted wording amendment. Current runtime remains
`cb118d80c3a47924`; the retrospective starts from commit `c8b4694`.

### What the long Gemini session actually shows

The original stage-one `session-records.zip` transcript records the initial
input at 07:45:51 UTC, followed by five interrupted-stream error records at
07:55:50, 08:05:31, 08:16:27, 08:26:38 and 08:37:08. Resumed responses occur
after each interruption; subsequent tool activity is recorded at 08:45:51.
Thus the reported hour included repeated interruptions and resumptions. The
records do not establish what caused those interruptions or how much elapsed
time was caused by difficulty understanding any particular instruction.
Quota exhaustion and the later Argon-to-Flash switch are disclosed separately.

The retained scratch task logs report a full initial-move census and a
1,000-game sample before final deliverables. Another larger task was cancelled.
There is avoidable checking overhead in the scratch programs: `check_games.py`
imports `test_sim.py`, whose module-level code enumerates legal starts and
selects initial moves for all of them. Importing it therefore repeats that
census before the new 5,000-game loop starts. The larger loop itself has a
55-White-move cap; this inspection is not evidence of an infinite game loop.
Neither this overhead nor the interruption sequence proves the cause of the
whole hour, and prototype checks do not validate the later final selector.

The follow-ups have different purposes. The L1 follow-up corrected one
independent interpretation/implementation error before measurement. The later
measurement feedback concerned a cached-history evaluator defect and weak
controls. The author comparison required qualifications and receiver completion
of later-state coverage. Those later checks were not repeated rescues of
unclear playing instructions.

### Wording findings, distinguished by their significance

1. **Gemini: table targets before the final cage.** The table introduction
   identifies a row using the final cage's corner and queen square, while
   phase four needs those targets before reaching the final cage. Gemini
   correctly inferred the row from the existing one-line cage's corner and
   orientation. This is the strongest structural readability point: explain
   explicitly how the row is selected for the current one-line cage. For
   example, the a8 rank-type cage with Qf7 uses the row whose lock is d7.
   This is a recommendation, not an adopted definition change.
2. **Grok: geometric versus legal route distance.** "Shortest king route"
   could suggest a hypothetical sequence of legal moves, including attack
   avoidance. The chosen reading instead counts a geometric path outside
   the cage, allowing the target only as endpoint. Actual played steps must
   still be legal. Consider an explicit sentence in this distance definition
   distinguishing the calculation from the legality of the actual move.
3. **Gemini: L1 boundary wording.** Gemini incorrectly strengthened "without
   going past" into "without reaching or crossing" by reusing R2's helper.
   Its supposed ...Ke8 escape after Qd7 is a queen-attack error: with Kc6/Qf7
   against Kd8, Qd7 is mate. The wording already permits reaching, and the
   corrected independent implementation and unchanged author agree. An
   explanatory example contrasting reaching with going past could help;
   adding a reaching prohibition would change the method and is not proposed.
4. **Grok: proceeding to a phase.** Grok chose to scan from the named phase,
   skipping failed entry conditions. This matters when A1 already creates
   a one-line cage and phase three must be skipped. The common convention
   supports that reading. An entered phase with no move is a hypothetical
   failure, absent from the full measured domain; add no restart fallback.
5. **Grok: what confines Black.** The final-cage shape is determined by the
   queen and board edges, rather than by also subtracting White king attacks
   from the remaining interior squares. This follows the existing named
   confining pieces and reproduces the eight table patterns. An explanatory
   reminder is optional; there is no demonstrated playing failure here.
6. **Gemini: four-square cages.** The explicit forbidden size is six, so a
   guarded move creating a four-square cage is permitted and mates. Gemini
   followed this reading correctly. An explanation that a shrinking rule
   can itself deliver mate would address the surprise without a new exclusion
   or forcing selection of M2.

The two original readings describe genuine choices; they are not evidence
that every phrase was equally ambiguous or that the whole method was hard to
implement. Grok's listed choices were resolved without changing its selector,
which subsequently matched the full reached author graph. Its brief prose
summary saying L1 landing on Black's line loses the required cage is too broad:
the unchanged original program correctly selects L1 Qf7-d7 in the witness.
Reviewer explanations should therefore also be checked against their actual
selectors and chess geometry.

Priority recommendation: first clarify pre-final table-row identification and
the geometric shrink-target distance. Keep the other points as optional
examples/explanations or already-resolved reading conventions. No method text,
controller, frozen evidence or marker/footnote presentation changes are made
by this retrospective. No new exhaustive measurement is claimed.

## Table-row definition gap: follow-up, 2026-10-22

Daniel correctly distinguishes an omitted selection instruction from awkward
wording. The table introduction identifies the queen square of an already
final cage. L1-L3 require the lock and support squares before that cage
exists. No explicit instruction selects a row from the current one-line
cage's orientation. The earlier description as a readability recommendation
understated this dependency. Agreement between implementations that inferred
the same selection does not establish that the written selection is complete.

Gemini's frozen initial reading explicitly describes that inference and calls
the issue a minor structural ordering ambiguity. Grok's reading states the
inferred selection (one interior rank uses the rank-type lock; one interior
file uses the file-type lock) without identifying the missing instruction.
The reviews did not give the omission sufficient weight.

Daniel's exact second example is Kc6/Qb7 against Kf8:
`5k2/1Q6/2K5/8/8/8/8/8 w - - 0 1`. The cage corner is h8, whose intended
rank-type lock is e7, not either a8 lock. A fresh scan actually enters phase
two and selects A1 Qd7, as checked using the frozen Grok selector. Qb5 is a
legal chess move; an independent python-chess check gives Black the replies
Kg8, Ke8, Kg7, Kf7 and Ke7. It does not establish the final cage. These facts
do not make Qb5 a demonstrated permission of L1: the target is undefined,
rather than explicitly any square in the table. The definition gap remains
regardless of these corrections to the example.

Proposed additional phase-four selection instruction, pending Daniel's
agreement: use the corner of the current cage; with one interior rank,
select the table row whose lock is on the queen's rank; with one interior
file, select the row whose lock is on the queen's file. Use that row's lock
and support squares in L1-L3. This records a recommendation only; no adopted
instructions or controller have changed. Reviewed snapshot `734565a`, runtime
`4dcfaaa6a4cb8464`. No new all-start measurement is claimed.

### Why the other lock does not add an L1 move

Daniel's next example, Kc5/Qb7 against Kg8, has intended lock e7 and the
other h8 lock g5. L1 can reach e7 but not g5. A fresh scan plays A1 Qe7.
The geometric observation generalizes: for an a8 cage with one interior
rank, the queen is on rank seven. The other lock b5 can be reached by a queen
move from that rank only from b7 or d7. With Qb7 the only possible interior
Black square is a8, which the queen attacks, so it is not a legal White-turn
position. Qd7 is already the final cage. Reflection and transposition give
the other seven orientations. Thus the wrong lock is unreachable by L1
from a legal, non-final one-line cage. This is a geometric invariant rather
than evidence that arbitrary table-row choice is completely harmless.

L3 still depends on the support square belonging to the chosen row. A legal
fresh-start witness is Kd3/Qe7 against Kc8:
`2k5/4Q3/8/8/8/3K4/8/8 w - - 0 1`. The frozen Grok selector skips phases
zero through three, finds no L1 or L2 move, and supplies L3 Kc4 or Kd4,
minimizing distance to b6 (the support associated with lock d7). An isolated
in-memory experiment allowing both a8 table rows also supplies Ke4, because
that move minimizes distance to c7 (support associated with lock b5).
Ke4 is farther from the intended support b6 than Kc4 and Kd4. Only the
lock-selection function was replaced in this diagnostic; no frozen file or
production code was edited. This demonstrates different permitted moves,
not a measured mating failure of the experimental interpretation. The
missing row-selection instruction remains relevant beyond L1. These scoped
checks describe snapshot `56519aa`, runtime `4dcfaaa6a4cb8464`.

### Adopted table structure, 2026-10-22

Daniel resolved the missing selection instruction by splitting the eight-row
table into two four-row tables: rank cage (one interior rank) and file cage
(one interior file). The introduction now applies to a one-line cage and
selects the table by its orientation and the row by its current corner.
It no longer requires matching a queen square in an already-final cage.
At Daniel's request, remove the explanatory sentence about Black alternating
and the finishing squares remaining fixed. All eight square configurations
are retained unchanged. This is the approved written selection; production
already selects those rows, so no controller change is required. The original
independent-review packets remain frozen.
