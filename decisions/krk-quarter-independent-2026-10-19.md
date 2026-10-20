# Fresh KRK quarter-board review packet

Prepared 2026-10-19 at Daniel's request, as the next method in his independent
review pass. Status: Gemini's and Grok's first readings and implementations
received and retained separately. Gemini's measurement harness is retained;
Daniel reported its run still running on 2026-10-19. Grok's full-domain report
has now been received; its example loop is independently reproduced and traced
to its restoration-memory interpretation. Aggregate-count verification, a
separately corrected Grok run and author-code comparisons remain pending.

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

## Grok measurement received, 2026-10-20

The [measurement report](evidence/krk-quarter-independent-2026-10-19/grok-stage2/measurement.md),
[raw result](evidence/krk-quarter-independent-2026-10-19/grok-stage2/measure_result.json),
harness, logs, selector, reading, access record and expected inputs are retained
under `evidence/krk-quarter-independent-2026-10-19/grok-stage2/`.
The [receipt](evidence/krk-quarter-independent-2026-10-19/grok-stage2/receipt.json)
records every raw hash. All received bytes, including CRLF logs, are preserved.
Git's whitespace attribute recognizes CRLF for those logs; their content is not
normalized or repaired. The unchanged selector and reading match stage one,
the harness matches its reported run hash, and the recorded input hashes match
the retained files. The original access file has not been updated for stage two;
no complete tool/conversation trace has been supplied.

Received-artifact commit: `5e17c2974a0b855d7e3cfbdd4a752d9dc188929b`.
Original independent selector was already retained in
`96bea50db7b69892cc42ed5041eee6afbaff2584`.
Harness raw SHA-256:
`bca5dcf8610d271de07c9965c39a78e74b673918cbfa2f6070cb8beaf1c60794`.

### What Grok reports

For its frozen selector and reading, Grok reports 175,168 legal starts,
361,056 graph nodes and 3,762,136 edges. It reports 8,840 universally mating
starts and 166,328 starts permitting loops; repetition, fifty-move draw and
nontermination describe the same failing cohort. Missing/illegal moves,
stalemate and rook-loss counts are zero. All-start maximum and mean are
correctly left undefined in this failed run. Within the reported successful
cohort only, the maximum is 15 White moves and the mean is 77,648/8,840.

These aggregate figures and the claimed complete draw/coverage checks are
retained reviewer results, not independently rerun full-domain measurements
by the receiving assistant. The successful-cohort maximum is not a bound for
the intended method. The frozen run's failure must remain in the record.

### Independently reproduced loop and restoration diagnosis

The [receiver replay](evidence/krk-quarter-independent-2026-10-19/grok-stage2/receiver-replay.json)
and [identity receipt](evidence/krk-quarter-independent-2026-10-19/grok-stage2/receiver-replay-receipt.json)
use the exact committed checker `tools/checks/krk_quarter_independent_replay.py`
at `afe507a57b420a69d20836f90e50f6324eb9e8fa`. The frozen selector is hash-pinned.
The reported nine-White-move loop replays legally, with every White move and
rule accepted by that selector. Board and method state agree after White moves
one and nine. Repeating the cycle once more gives a third board occurrence
after White move 17, independently confirmed by python-chess. The supplied
15-move successful-cohort example also replays under its rules and ends in mate.

The loop's first restoration error is concrete:

```text
Start: Kd4/Rc3 against Ka1.
1. Kc4 {R5} Kb1 2. Kb3 {R3} Ka1
Now: Kb3/Rc3 against Ka1, continue with R2, had_cage=false.
Grok selects 3. Kc2 {R3}, not the available restoration 3. Rc2 {R2}.
```

Grok's `stamp_after` records whether a cage exists after White's move. R3
intentionally puts our king inside the rook-to-corner block, so it records
false. R2 rejects the position solely because this flag is false. Thus the
frozen reading recognizes loss relative to the previous White-move result,
but misses the cage lost through White's own R3 move. The instruction's explicit
R3-to-R2 continuation is remembered, yet restoration supplies no candidate under
this interpretation and selection falls through to R3 again.

As an isolated one-turn diagnostic, the checker sets `had_cage=true` in a copy
of that state's memory, leaving the selector source unchanged. The same frozen
code then selects only R2 Rc2, which is legal and rebuilds the geometric cage.
This establishes the cause of this witness. It is not an adopted correction,
not a complete corrected implementation and not proof that all reported failures
have the same cause or disappear after a repair.

The loop is a real failure of Grok's frozen implementation. It does not by
itself establish failure of the intended written method. The retained reading
is useful evidence that "the cage was lost" admitted this temporal reading.
Any proposed clarification of the playing instructions still requires Daniel's
agreement; no instruction or production controller is changed here.

### Next work

Grok should retain this run and reconcile its restoration memory with the
already written R3-to-R2 instruction. Any repaired selector is a separately
identified version with a separately reported exhaustive measurement. Reassess
its original target-arrival, dual-cage and other wording questions using reachable
lines after restoration is handled. Record diagnostic feedback as an additional
input and update the access log. The original author-code comparison remains
pending; all original input and output artifacts stay frozen.

Reproduce the receiver's limited checks with:

```text
python -X utf8 -B tools/checks/krk_quarter_independent_replay.py --snapshot decisions/evidence/krk-quarter-independent-2026-10-19/grok-stage2 --output target/grok-krk-quarter-replay.json
```

## Gemini completed measurement received, 2026-10-20

The [completed report](evidence/krk-quarter-independent-2026-10-19/gemini-stage2/measurement.md),
revised harness, unchanged selector, reading and access log, and expected inputs
are retained under `evidence/krk-quarter-independent-2026-10-19/gemini-stage2/`.
The [receipt](evidence/krk-quarter-independent-2026-10-19/gemini-stage2/receipt.json)
records raw hashes and preserves received bytes and line endings. Received
artifact commit: `bf249a38e1cbcfa887414776ac2d36ad4371eedb`.
The instruction packet still describes source commit
`ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`, runtime `5aea58a16fad4193`.
It predates the accepted Q3 wording and R3 two-move presentation; those frozen
inputs and this result must not be relabelled as a reading of the revised text.

The selector, reading and access log exactly match Gemini's frozen first stage.
Selector raw SHA-256:
`89b377d636fc9ef515226b190c2bf42723752394fd56da00c2f497daef0fcbd4`.
The received harness has changed from the earlier retained version. Its new
raw SHA-256 is
`6b39a70772dcfaeeea7a930c0477a36cebe408bc9d1deeba4e7ba36cb4599f5d`.
The report identifies the frozen first-stage hashes but does not give its
measurement harness's run hash. No raw stdout, machine-readable complete
results, stage-two access addendum or complete tool/conversation trace was
supplied. The receiving assistant prepared the earlier harness-feedback note
locally and did not send it to Gemini. Daniel explicitly confirmed on
2026-10-20 that he never provided the feedback about the threefold, failed-choice
statistics and cyclic-start reporting issues to Gemini either. Gemini's harness
revision therefore occurred without that feedback from either participant.
This clarification concerns that specific feedback; the complete stage-two
input history still needs an updated access record.

### What Gemini reports

The report states that all 175,168 legal starts mate under every permitted
choice and reply, with maximum 36 White moves, mean 4,371,608/175,168
(approximately 24.956659), 294,296 board-and-memory states and no cycles,
missing/illegal moves, stalemates, rook losses, fifty-move draws or threefold
repetitions. The reported maximum, mean and longest starting FEN agree with
the author's previously measured controller. Node counts are not directly
comparable when method-memory encodings differ; aggregate agreement alone
does not prove that all move selections agree.

Separately, it reports that 166,632 starts admit a second occurrence of a
White-to-move board, 166,248 a second Black-to-move occurrence and 166,632
either. A second occurrence is not itself a chess draw. Its artificial
no-twofold-repeat condition leaves 8,536 starts, maximum 15 and mean
77,408/8,536; these figures do not replace the standard-chess result. No third
occurrence is reported. These full-domain and draw counts are received claims,
not a second exhaustive measurement by the receiving assistant.

### Receiver checks and remaining harness limits

The [receiver checks](evidence/krk-quarter-independent-2026-10-19/gemini-stage2/receiver-check.json)
and [identity receipt](evidence/krk-quarter-independent-2026-10-19/gemini-stage2/receiver-check-receipt.json)
use `tools/checks/krk_quarter_gemini_measurement_check.py` at exact committed
version `c30d7c575aef3c9f5718b339b2080af816894b38`. This checker pins the received
selector, revised harness and report by raw hash. The earlier harness checker
keeps its original pin and evidence; its findings are not overwritten.

- The revised analyzer detects the old MH1 A–B–A–C–A third-occurrence witness.
  Its White- and Black-turn twofold/threefold answers also agree with exhaustive
  history enumeration on 256 small synthetic DAGs, including branches and
  joins. This supports the revised analyzer, not the unprovided full run graph.
- MH2 remains: a toy root with a mating and a rook-losing choice receives a
  failure flag but numeric all-start statistics. MH3 remains: a toy cyclic root
  raises KeyError while reporting lengths. Neither control demonstrates a chess
  failure or invalidates an actually complete, all-successful acyclic run.
- Every move and rule in the supplied 36-White-move PGN is legal and selected
  by the frozen independent implementation; the line ends in checkmate.
- The four-move restoration example Kb4/Rc3 against Kb1 replays as
  Kb3 Ka1, Rc2 Kb1, Rc3 Ka1, Rc1 mate. R3 correctly sets the cage-lost memory
  and R2 restores it. The intermediate boards occur twice on both turns, then
  the changed continuation gives mate. This distinguishes Gemini's remembered
  restoration from Grok's demonstrated refusal to restore in its frozen run.
- The Q1 example Kc1/Rc3 against Ka1 replays as Rc8 Ka2, Rc3 Ka1, Ra3 mate.
  The initial White-to-move board occurs twice while the mating-task budget
  decreases. Again, this is not a third occurrence or nontermination.
- The report's complete length-distribution table adds to 175,168 starts and
  weighted sum 4,371,608, maximum 36. This checks its internal arithmetic,
  not the underlying run's coverage.

At recording time the checker matched its exact retained commit, all received
artifacts matched the frozen snapshot bytes, and the current production runtime
identity remained `01a53fb57392c40c`. No production controller or instruction
was changed during this measurement review. No fresh exhaustive run was started.

Reproduce the limited receiving checks with:

```text
python -X utf8 -B tools/checks/krk_quarter_gemini_measurement_check.py --snapshot decisions/evidence/krk-quarter-independent-2026-10-19/gemini-stage2 --output target/gemini-quarter-receiver-check.json
```

### Round closed by Daniel

On 2026-10-20 Daniel accepted Gemini's feedback as confirming and said this
review round is done. No further Gemini follow-up is requested. Remove its
provenance-request and source-comparison tasks from the active work list;
the prepared follow-up remains a historical artifact, not a pending request.

Closure does not supply the missing raw run output, exact run-harness identity
or stage-two access addendum, nor does it establish a completed author-code
comparison. Retain the limited checks and reporting distinctions above.
Gemini's original C4 route-clearance reading and remaining-budget mating-task
interpretation remain frozen; their alternative-equivalence claims have not
been independently validated here. No playing-instruction change follows
from this closure. A blind reading of the newly worded R3 still requires a
newly identified packet, and these machine checks are not human-practice
evidence or a declaration that the publication gate is satisfied.

## Grok restoration rerun received, 2026-10-20

The [separate report](evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun/measurement_r3r2.md),
[result](evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun/measure_r3r2_result.json),
selector, harness, raw logs, pre-run hashes, target-arrival search artifacts and
updated access addendum are retained under
`evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun/`.
Received artifact commit: `ab8520b8d853eb9b696f97520631fcc09f666a3b`.
The [receipt](evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun/receipt.json)
records every raw hash. Original failed-run artifacts still match their frozen
identities, including selector, reading, original access file, harness, report,
result and logs. Received JSON and logs retain their CRLF bytes; Git whitespace
attributes recognize those endings and preserve deliberate Markdown line breaks.

### A separately identified restoration reading

Grok explicitly says the original code followed its original reading: "the
cage was lost" meant lost relative to the position after White's previous
move, rather than before White's king stepped inside the cage. It does not
describe the failure as a coding slip against its reading. The updated access
record discloses the measurement prompt, the receiver's restoration feedback
and a local long-running-task skill as additional inputs. It reports no author
code, known aggregate results, engine or tablebase access. This is self-reported
access history, not a supplied complete conversation/tool trace.

The new selector remembers a cage present before R3's king step by setting
the copied continuation's had_cage flag. When no cage existed before that
step, it leaves the existing post-move memory unchanged. No other playing
function changed. This remains an implementation of a separately clarified
restoration reading of the original packet, not a new blind first reading of
the subsequently accepted R3 two-move wording.

Revised selector raw SHA-256:
`4e11b3fb8ed194b7197f16d4dde73da7e3d5294ef8e1bb337e7b0bee5c31cc7a`.
Harness raw SHA-256:
`ca3c7b0c5ce30e7fd86f79c4ff1840b5311a911a07797358d88ca0396587fd91`.
The harness matches the recorded run identity; run-input hashes and the access
addendum's artifact hashes match the retained bytes. The original failed run
remains 8,840 successes and 166,328 looping starts with undefined all-start
maximum and mean. It is not replaced by the new result.

### Reported successful run

The revised run reports all 175,168 legal starts mating under every permitted
choice and legal Black reply, maximum 36 White moves, sum of per-start longest
lines 4,371,608 and mean 546,451/21,896 (approximately 24.956658750456704).
The graph has 298,176 board-and-memory nodes and 3,433,680 edges. Missing/illegal
moves, stalemate, rook loss, repetition, fifty-move draw, nontermination,
selector error and White checkmate counts are all zero. Repetition on both
turns and the fifty-move check are reported complete. The raw stdout ends in
EXIT 0 and agrees with the machine result. The clock audit reports maximum
node arrival 35 White moves, no nodes downstream of cycles and no sensitive
late mating-task nodes.

These maximum, mean and longest starting FEN agree with Gemini and the author's
controller. Distinct memory encodings prevent direct comparison of node totals.
This is convergence in reported measurements, not proof that every independent
candidate set equals the author's. Aggregate coverage, clock and draw figures
were not independently rerun over the full domain by the receiving assistant.

### Independently checked changes and lines

The [receiver checks](evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun/receiver-check.json)
and [identity receipt](evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun/receiver-check-receipt.json)
use `tools/checks/krk_quarter_grok_restoration_check.py`, exact committed version
`702c0bc1c3f1ab69846e388d03f7f0c32cfce89d`. It pins both selectors, the new
harness, the run result and arrival-search result by raw SHA-256.

- AST comparison confirms all executable module statements and functions are
  unchanged except rule_r3 and the self-check. The declared R3 change is the
  pre-move cage memory; there is no additional playing rule or fallback.
- The received harness's synthetic self-tests pass, including failure-branch,
  White/Black repetition, cycle and 50/51-move controls. Additional controls
  detect the nonconsecutive A–B–A–C–A threefold witness and avoid misclassifying
  three equal placements on disjoint branches. Logging is disabled for these
  synthetic tests; received logs are not rewritten.
- Every White move and rule of the reported 36-move example replays under the
  revised selector, every Black reply is legal, and the last move is mate.
  The final half-move clock is 71, after White's mating move; it was 70 before
  that move. The line is safely below the fifty-move boundary.
- The former loop witness Kd4/Rc3 against Ka1 now gives Kc4 Kb1, Kb3 Ka1,
  Rc2 Kb1, Rc3 Ka1, Rc1 mate. The original selector stores had_cage=false
  and selects R3 at the third turn; the revised selector stores true and
  selects only R2 Rc2. This reproduces the intended restoration and its cause.
- Grok supplies a legal 21-White-move line of its original failed selector
  ending Kg3/Rf2 against Kd1, with fixed h1 targets, already on the king
  target and selecting FR4 away from it. Every stated move and rule replays.
  However, that line fails to belong to the revised selector at White move
  two: R2 Re2 is compulsory instead of the supplied R3 Ke2. The earlier target
  claim therefore does not establish a failure of the restoration reading or
  current adopted play. No target-arrival patch was added.

At recording time checker bytes matched the retained commit and received files
matched the exact frozen snapshot. The production runtime identity remained
`01a53fb57392c40c`; no adopted instructions or controller changed in this review.
Reproduce these limited receiving checks with:

```text
python -X utf8 -B tools/checks/krk_quarter_grok_restoration_check.py --snapshot decisions/evidence/krk-quarter-independent-2026-10-19/grok-restoration-rerun --output target/grok-restoration-receiver-check.json
```

### Remaining scope

The original restoration diagnosis and target-arrival follow-up tasks are
resolved at the scope above and removed from the active list. Grok retained
its other readings: R4 requires guarding and permits every other guarding
square next to the attacked target; a simultaneous rank/file cage is treated
as rank; landing on Black's line counts as crossing; R2 may restore any cage.
Its five listed alternatives were not measured. Listing an alternative is not
evidence of a reachable method failure or a reason to adopt it. The original
frozen findings and additional-input history remain part of this review.
The explicit two-move R3 presentation is already adopted and independently
verified as preserving production play in `krk-quarter-r3-maneuver.md`; this
rerun adds corroborating evidence for restoration, not a fresh review of that
new text or evidence of human usability.
