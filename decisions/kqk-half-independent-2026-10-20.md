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
