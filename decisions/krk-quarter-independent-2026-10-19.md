# Fresh KRK quarter-board review packet

Prepared 2026-10-19 at Daniel's request, as the next method in his independent
review pass. Status: Gemini's and Grok's first readings and implementations
received and retained separately. Gemini's measurement harness is retained;
Daniel reports its run is still running. Full-domain results and author-code
comparisons remain pending.

## Candidate and frozen inputs

Instruction and production source commit:
`ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`.
Runtime source identity: `5aea58a16fad4193`, reconstructed from the retained
committed runtime files and matched against the checkout at preparation time.
The source document is `docs/methods/krk-quarter-board-method.md`.

The [coordinator guide](evidence/krk-quarter-independent-2026-10-19/README.md)
and [manifest](evidence/krk-quarter-independent-2026-10-19/manifest.json)
record delivery order, exact extraction boundaries, source identities and hashes.
The [initial ZIP](evidence/krk-quarter-independent-2026-10-19/01-initial.zip)
contains only `instructions.md` and `prompt.md`. The written input starts at
Plan of play and ends immediately before Explanations. It includes the approved
overview, definitions and complete playing instructions; no project code,
explanations, example games, prior reviews or measurement results are supplied.

The prompt requires a fresh context without earlier project knowledge, chats,
saved memories or implementations. Ordinary chess knowledge and libraries for
legality are allowed. Prior remembered project knowledge must be disclosed;
asking a model to forget does not establish independence. The access record must
identify the actual inputs, tools, libraries, model and subsequent clarifications.
Player burden, genuinely unresolved wording, all tied choices, remembered state,
target arrival and conditions reached by Black's reply are explicit review topics.

## Staged procedure

1. Give only the initial ZIP or its two extracted files to a fresh reviewer in
   a separate workspace outside the repository. Retain and hash the reading,
   implementation, access record, full conversation and every additional input.
2. Only after freezing that snapshot, supply
   [the measurement prompt](evidence/krk-quarter-independent-2026-10-19/02-measure.md).
   It requires every permitted White choice and legal Black reply, complete
   state and draw checks, independently derived counts, failures, exact move-count
   conventions and a replayable line. Freeze that stage separately.
3. Only then give the
   [comparison prompt](evidence/krk-quarter-independent-2026-10-19/03-compare.md)
   and [author source archive](evidence/krk-quarter-independent-2026-10-19/03-author-source.zip).
   The archive contains exact Git-blob bytes for Cargo build files and production
   source, including modules required to build the CLI. It has no tests, previous
   reviews or result files. Preserve the independent selector and all differences.

The coordinator's packet is also copied to
`C:/temp/krk-quarter-review-2026-10-19/`. A separate initial workspace at
`C:/temp/krk-quarter-independent-2026-10-19/` contains exactly the two initial
files. These are delivery copies; the permanently retained packet is under
`decisions/evidence/krk-quarter-independent-2026-10-19/`.

## Reproducibility and limits

The committed `tools/make_instruction_litmus.py` supplies `instruction_excerpt`,
`render` and deterministic `archive_bytes`. Select its KRK quarter-board method
with start heading `## Plan of play`, retaining end heading `## Explanations`.
Read the candidate document and both prompt templates from the named source
commit, not a future working tree. The initial ZIP consists of that excerpt and
the rendered first-stage prompt. The source ZIP uses exact `git show` bytes for
each Cargo/src path listed by the manifest's Git command. All archive members,
hashes and local delivery copies were checked. The six existing input-isolation
and reproducibility tests and the documentation/whitespace checks pass.

The coordinator manifest and later-stage files are not initial reviewer inputs.
Existing frozen packets are unchanged. Each genuinely independent repeat uses
a fresh context and separate snapshots; an informed revision remains distinct.
This packet does not certify publication readiness or human usability.

## Gemini first-stage receipt, 2026-10-19

Retained exactly as received:
[reading](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/reading.md),
[independent source](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/krk_quarter.py)
and [access record](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/access.md).
The [receipt](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/receipt.json)
records raw-byte hashes and the exact retained initial inputs. External files
retain their original line endings. The selector SHA-256 is
`89b377d636fc9ef515226b190c2bf42723752394fd56da00c2f497daef0fcbd4`.
The frozen delivery copy is in the coordinator packet's
`received-gemini-stage1/` folder. The original reviewer workspace is untouched.

The access record identifies the reviewer as Google DeepMind Gemini 4 Argon
(High) in Antigravity, with Python 3.12.10 and the chess module reported as
1.11.2. These are reported identities, not independently verified provider or
environment facts. It reports a fresh context, exactly the two expected inputs,
no other project access and no additional clarifications. The input files at
the reported paths match the frozen packet. A complete conversation/tool trace
was not supplied, so this receipt alone does not independently establish the
whole access history or satisfy every publication-readiness evidence requirement.

### First-reading findings

- **GQ1: C4's second segment.** Gemini genuinely considered whether a two-move
  rook route must be unobstructed by both kings in the current position, or
  whether a currently blocking Black king may be expected to move after check.
  It implemented the former. The C4 source's second-segment check against both
  kings matches that declared choice. Its reported local position counts and
  claims about the alternative are retained as reviewer claims, not reproduced
  or adopted as project measurements here. This remains a wording question for
  assessment after the frozen selector's measurement and later comparison.
- **GQ2: Mating-task choices.** Gemini considered all moves forcing mate within
  the remaining three/two/one-White-move task budget versus shortest mates only.
  It implemented all moves within the remaining budget, explicitly committing
  to finishing the task. Static inspection of its search agrees with this
  account. Preserve this initial interpretation during subsequent measurement.
- **GQ3: Cage size was clear.** The reviewer reads cage size as the full block
  including its walls. It lists interior area only as an alternative for
  completeness, not a genuine uncertainty it had to resolve. Its claimed
  equivalence of candidate ordering is not newly validated by this receipt.

The reading explicitly identifies named-rule continuation, fixed finishing
targets and a remaining mating-task budget as remembered state. It addresses
target arrival, already satisfied goals and goals reached by Black's reply,
including temporary cage loss after R3 and the final waiting move. It also
identifies player calculations and tactical lookahead. These are AI assessments
of likely player demands, not observations of human learners.

### Verification and next stage

The received Python source parses successfully. It has not been executed or
exhaustively checked by the receiving assistant, and no new universal mating
result is claimed. Its game-playing CLI uses random choices; exhaustive testing
must instead explore all candidates from `select_candidates` while retaining
`MethodState` and each move's continuation. The independent reviewer should now
receive only the already frozen measurement prompt, keeping this selector and
reading unchanged. Retain failures before any separate correction run, then
freeze all measurement outputs before revealing author code or resolutions.
The full conversation/access history should be retained alongside those outputs
if it becomes available. Original packet files remain unchanged.

## Grok first-stage receipt, 2026-10-19

Retained exactly as received:
[reading](evidence/krk-quarter-independent-2026-10-19/grok-stage1/reading.md),
[independent source](evidence/krk-quarter-independent-2026-10-19/grok-stage1/krk_quarter.py)
and [access record](evidence/krk-quarter-independent-2026-10-19/grok-stage1/access.md).
The [receipt](evidence/krk-quarter-independent-2026-10-19/grok-stage1/receipt.json)
records raw-byte hashes and the exact initial inputs. The selector SHA-256 is
`e04d0a779f502adbed769d52695dd179ff7c9a785817e2dc0324822cf523fb4b`.
External files retain their original bytes and line endings. A delivery copy
is in the coordinator packet's `received-grok-stage1/` folder; the original
reviewer workspace is untouched.

The reviewer identifies itself as xAI Grok 4.7 and reports Python 3.12.10 and
python-chess 1.11.2. These are reported identities, not independently verified
provider/environment facts. The access record reports an initially empty
workspace, only the two supplied inputs, no other project access, no web
retrieval and no clarifications. The reading reports no project memory or
earlier implementation used. The files at the reported input paths match the
frozen packet. No full conversation/tool trace was supplied, so the access
history remains self-reported rather than independently established.

### Findings to retain for measurement and later comparison

- **XQ1: R4's other square.** Grok interprets this as another legal king
  destination guarding the rook and at distance one from the same attacked
  shrink target. It also requires the king already to guard the rook. Its
  source explicitly implements that interpretation. It contrasts this with
  moving to the other shrink target or dropping the initial connection
  requirement. These are retained interpretation choices, not newly adopted
  playing conditions or independently validated equivalences.
- **XQ2: A cage qualifying on both axes.** Grok observes that Kc3/Rb2 against
  Ka1 forms both a rank and a file cage. Its target selection chooses rank
  play and marks `ambiguous_both`. The text does not explicitly prioritize
  rank over file. Whether that choice is ever reached during ordinary play,
  after applying the preceding phases and corner mating task, remains to be
  established. A geometric example alone does not settle its behavioral impact.
- **XQ3: Crossing versus landing.** Grok interprets crossing a named Black
  line as including landing on it, and also counts travel along a named
  Black line. Its source contains this interpretation. The alternative permits
  landing without passing. Later assessment must check complete rule conditions,
  including the smaller-cage requirement, rather than assume these readings
  necessarily produce different permitted moves.
- **XQ4: Claimed final-target arrival gap.** The reading resumes at FR1 with
  Kb3/Rd2 against Ka1 and fixed c2/b3 targets, then gives Rc2 Kb1 Kc3 instead
  of entering phase five. In the cited position Kb3 and Rd2 are at king
  distance two and are not connected. This elementary coordinate fact is
  checked without executing either selector. A full line from an admissible
  start with the stated continuation must establish reachability before this
  is treated as a method failure. Gemini's first reading reaches a different
  conclusion about target arrival; retain both accounts until measurement.

Grok also lists empty mating tasks, B4 without a shared line and phase four
without fixed targets as gaps left open. These are reported rule-level cases,
not yet demonstrated reachable failures. The report explicitly covers player
memory, target arrival, ties, phase entry versus named-rule continuation,
goals reached by Black, and the full remaining mating-task budget. It does not
claim to establish human usability or an exhaustive all-start mating result.

### Checks and next step

The source parses successfully. The receiving assistant has not executed it
or run its self-check or full-domain measurement. The three interpretation
choices above were spot-checked in the source, not audited across all rules.
Input hashes, exact copies and the unchanged original packet were checked.
Next provide only the existing measurement prompt. Preserve the original
selector and reading even if failures arise; any corrected version is a
separate run. Measurement must retain Grok's continuation/target/budget state
and explore all candidates. Freeze that stage before providing author code,
prior reviews or intended resolutions. Keep the two reviewers' evidence separate.

## Gemini measurement harness received, 2026-10-19

Daniel supplied `measure_krk.py` and confirmed that its exhaustive run is still
running. The harness and its receipt are retained under
`evidence/krk-quarter-independent-2026-10-19/gemini-measurement-harness-received/`.
Raw harness SHA-256:
`7b6fc3dc828ce7e3ceac130b81101865b373175f401d83ba8b34088437d118b6`.
The selector, reading and original access file still match the frozen first
stage. No completed run output, measurement report or updated second-stage
access log was present when the harness was received. The receiving assistant
did not start another exhaustive run or alter the original workspace.

### Harness checks, not method measurements

Retained harness and negative-control checker commit:
`fdc145190fc853cb24699d995b4ca677de7b49a8`.
The checker is `tools/checks/krk_quarter_measurement_harness_check.py`, pinned
to the exact raw harness hash. It reconstructs the harness's actual graph
analysis from its syntax tree, omitting only the recursion-limit setting and
returning counters for inspection. It does not import or execute the selector,
build a chess graph or interrupt the separate running process.

The [negative-control results](evidence/krk-quarter-independent-2026-10-19/gemini-measurement-harness-received/negative-controls.json)
and [identity receipt](evidence/krk-quarter-independent-2026-10-19/gemini-measurement-harness-received/negative-controls-receipt.json)
record three reproduced analyzer issues after a trivial mating baseline passes:

- **MH1: Threefold pruning can miss a third occurrence.** The acyclic synthetic
  path A–B–A–C–A has three occurrences of the White-to-move board A with distinct
  method memories. The analyzer detects a twofold repeat but reports zero
  threefold repeats. Its recursive test can prune at C because no repeat remains
  wholly inside C's descendant graph, although A already occurred twice earlier
  on the path. This is a harness defect, not a demonstrated KRK-method line.
- **MH2: Invalid all-start statistics after a failing choice.** A synthetic root
  with one mating choice and one rook-losing choice correctly receives a failure
  flag, yet the analyzer still computes an all-start maximum and mean of one.
  The prompt requires those values to be undefined if any start fails or the run
  is incomplete. The length calculation is not a universal-success certificate.
- **MH3: Cycle reporting crashes.** A cyclic synthetic root is classified into
  the cycle set and skipped while constructing `max_moves`, then indexed
  unconditionally when computing root lengths, raising `KeyError`. This fails
  to produce the requested complete failure report; it is not a false success.

These controls use abstract synthetic graphs, not legal starting positions or
games from the method, and establish no chess failure or all-start bound.
The checker and harness were compared with their exact retained commit before
recording the results. Reproduce with:

```text
python -X utf8 -B tools/checks/krk_quarter_measurement_harness_check.py --harness decisions/evidence/krk-quarter-independent-2026-10-19/gemini-measurement-harness-received/measure_krk.py --output target/krk-quarter-gemini-harness-controls.json
```

### How to assess the running run

Preserve the original stdout and resulting artifacts before any harness repair.
No result has yet been accepted or rejected as a measurement of the method.
The actual counts matter: in a complete acyclic graph with no possible twofold
board repeat, threefold is impossible independently of the flawed recursive
threefold pass. Likewise MH2 is not triggered if every start truly succeeds,
and MH3 does not trigger on an acyclic graph. If the affected cases occur, use
a corrected, separately identified harness with negative controls; keep the
independent selector and initial findings unchanged. Return the requested
measurement report and updated access log. Author code remains a later input.
