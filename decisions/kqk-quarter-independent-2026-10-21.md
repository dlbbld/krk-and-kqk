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
