# Fresh KQK cage-knight independent-review packet

Prepared 2026-10-20 at Daniel's request as the next method for independent
Gemini and Grok reviews. Status: both first readings and independent sources
are received and frozen; both completed measurements are received and checked
at the scope below. Later source comparisons remain pending.
No reviewer was contacted or AI run started by the preparer.

## Candidate and exact inputs

Instruction/source and builder commit:
`269baeaec63e8bda4b00f47995ec394b0c8ea486`.
Runtime source identity: `01a53fb57392c40c`, reconstructed from the committed
runtime files in hash order and matched against the checkout.
Source document: `docs/methods/kqk-cage-knight-method.md`.
Source-document SHA-256, UTF-8 LF:
`663352d10d94c3b8db85696c47cb5aa78634c86650b21c2be79508854aa32dee`.

The [initial ZIP](evidence/kqk-cage-knight-independent-2026-10-20/01-initial.zip)
contains only prompt.md and instructions.md. The excerpt runs from Plan of play
to immediately before Explanations: the overview, definitions, finishing-square
table and complete How to play section are retained verbatim. The only added
instruction-document text is the method-name H1 supplied by the exporter.
The development-status paragraph, explanations, example games, project code,
separate tests, history, prior reviews and measurements are not initial inputs.

Initial instructions SHA-256, UTF-8 LF:
`82b8ea6d6df616ab83e97eedf3a1f8a810569885e44a53a9b7e52cb788d934bb`.
Initial prompt SHA-256, UTF-8 LF:
`b48a2b9a9fbe33417e109fdea2c7a152aa708412e842fba28f0eb2987c19669a`.
The [manifest](evidence/kqk-cage-knight-independent-2026-10-20/manifest.json)
records all file/template/archive hashes, extraction boundaries and the exact
Git source files used for the later comparison archive.

## Delivery and isolation

The [coordinator guide](evidence/kqk-cage-knight-independent-2026-10-20/README.md)
states the staged order. Its local copy and the later inputs are at
`C:/temp/kqk-cage-knight-review-2026-10-20/`. Give only 01-initial.zip initially,
not the entire coordinator directory. Identical two-file initial workspaces:

- `C:/temp/agy-kqk-cage-knight/` for Gemini;
- `C:/temp/grok-kqk-cage-knight/` for Grok;
- `C:/temp/kqk-cage-knight-independent-2026-10-20/` as the common delivery copy.

The first two directories existed empty; no existing content was overwritten.
The [delivery receipt](evidence/kqk-cage-knight-independent-2026-10-20/delivery-receipt.json)
records their exact contents and matching hashes. These are prepared local
workspaces, not a claim that an agent's filesystem permissions were restricted.
Use fresh contexts outside the repository and restrict their project access to
the supplied files. If a reviewer retains project knowledge, disclose it and
use a fresh context; asking it to forget does not establish independence.

Ordinary chess knowledge and libraries for legal mechanics are allowed. The
first-stage prompt requires literal implementation, all tied candidates and
required memory; it forbids hidden safeguards or silent repairs. It asks for
the main actual wording uncertainties and player burden, including target
arrival, already occupying a target, phase/rule continuations and goals reached
by Black's reply. The access record must disclose model/version when known,
tools, inputs and automatically loaded context or skills. Unknown identities
or access history must not be invented. Keep the reviewers' findings separate.

## Later stages

First retain and hash each initial reading, selector, access record, games,
conversation/tool trace if available and every additional input. Only then send
the [measurement prompt](evidence/kqk-cage-knight-independent-2026-10-20/02-measure.md).
It requests independently derived legal starts, every White choice and Black
reply, complete memory, actual board-history draw checks on both turns and
per-start longest lines. It now explicitly requests the pre-run harness hash,
original logs, dates, exit status, machine result and a separate access addendum.
Harness controls do not replace the exhaustive run; revisions stay separate.

After freezing that stage, send the
[comparison prompt](evidence/kqk-cage-knight-independent-2026-10-20/03-compare.md)
and [author source archive](evidence/kqk-cage-knight-independent-2026-10-20/03-author-source.zip).
The latter contains exact Git blob bytes for Cargo.toml, Cargo.lock and src,
including modules needed to build the CLI. It excludes separate test/review
directories and result files. The relevant controller is src/kqk/cage_knight.rs;
the command is kqk_daniel. Preserve all initial findings and results during
comparison, distinguishing prose uncertainty, code error and representation.

## Reproduction and checks

Use the exact committed builder and dependencies identified above:

```text
python -X utf8 -B tools/prepare_independent_review.py --method kqk-cage-knight --ref 269baeaec63e8bda4b00f47995ec394b0c8ea486 --date 2026-10-20 --output NEW_DIRECTORY
python -X utf8 -B -m unittest discover -s tests -p test_instruction_litmus.py
```

The packet was rebuilt byte-for-byte, its two-file initial ZIP inspected,
extraction boundaries/table/final rule checked and comparison archive members
verified against the manifest's Git blob hashes. Every initial delivery copy
matches. All six existing isolation/reproducibility tests pass. No method
instructions, runtime source or permitted play were changed in preparing this
packet. Existing frozen packets remain unchanged. Review outcomes and actual
isolation evidence are pending; this preparation does not certify publication
readiness or human usability.

## Gemini first-stage receipt, 2026-10-20

The [reading](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/reading.md),
[independent source](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/kqk_cage_knight.py)
and [access log](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/access.md)
are retained as exact received bytes in commit
`c032f226cfeb0c2b9430d89c5a43809b55b9c760`. The
[receipt](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/receipt.json)
records raw hashes and exact supplied inputs. Selector raw SHA-256:
`e53e96aa0b32bab63f642703ed0e8c91b435434ebef00577a1c0ec9eaff7f97a`.
Both the workspace input copies and the reported input paths under the local
coordinator's extracted 01-initial directory match the frozen ZIP's two files.
The original reviewer workspace and selector were not changed.

The access log reports Antigravity/Google DeepMind with the harness setting
Gemini 4 Argon (High), while explicitly saying the exact underlying checkpoint
is unknown. It reports Python 3.12.10, python-chess 1.11.2, only the two input
files and a workspace directory listing, no clarifications, and no loaded
project rules or memories. It discloses standard environment context and two
skill metadata declarations that were not invoked or read. These are reported
identities and access facts, not independent verification of the provider or
host isolation. No complete conversation/tool trace was supplied.

### Initial reading and limited source checks

- **GC1 — Final-cage recognition and timing.** Gemini reports this as its one
  actual interpretive uncertainty. It requires a valid geometric cage, a
  corner/queen pair from the finishing table and Black on one of that row's
  two confined squares. Source inspection confirms those conditions in
  has_final_cage. The K2/F3 transition is resolved after White moves, while
  C2's conditional transition is resolved after Black replies.
- **GC2 — Queen walls.** Gemini says this was clear in context, listing the
  queen's rank/file and adjacency by a coordinate difference of one. It does
  not claim this was an uncertainty that needed author explanation.
- **GC3 — Reaching knight distance when already there.** Gemini says the
  named-rule convention makes this clear: continue at K1 without repeating
  phase entry and make another legal move to knight distance. It retains
  phase/continuation state instead of restarting the method each turn.

The reading groups Z1 and M2 under mating actions. These are operationally
different in its source: Z1 enumerates legal mates in one; M2 moves only to the
table's prescribed mating square, rather than searching for another mate.
M1 retains every tied minimum-distance king destination outside the cage.
These are source spot-checks of the declared reading, not an all-rule audit
or an author-code equivalence comparison.

One claimed consequence in GC1 needs a scope limit: Qd2 against Kc1 is already
check from the queen. It cannot be an admissible White-to-move starting position,
regardless of whether our king guards the queen. For example,
`7K/8/8/8/8/8/3Q4/2k5 w - - 0 1` fails python-chess validity with
STATUS_OPPOSITE_CHECK. The separate guarded checking construction with White
Ke1/Qd2 and Black Kc1, Black to move,
`8/8/8/8/8/8/3Q4/2k1K3 b - - 1 1`, is valid and has only Kb1 as a legal
reply. These elementary legality checks use python-chess 1.11.2 without
executing the independent selector. They do not demonstrate a failure of
Gemini's chosen interpretation or a required method correction.

The source parses successfully without execution. Its illustrative play_game
helper fixes choice indices and stops after 60 White moves or game-over; it is
not an exhaustive all-candidate measurement. No full games or full-domain result
were supplied in this receipt. The reported player burden includes remembering
continuation, geometric cage/area checks, safety, knight distance and minimum
distance to the finishing square. Calling the memory burden minimal remains
Gemini's judgment, not evidence from human practice.

### Next input

The initial reading, code and access record are now frozen. Supply only the
existing 02-measure.md next, retaining this selector and all interpretations.
The receiver's observations above have not been sent to Gemini; if later
provided, record them as additional inputs. Any corrected reading or code is
a separate version. Author code and previous results remain later inputs after
the independent measurement is frozen. Keep Grok's first reading separate.

## Grok first-stage receipt, 2026-10-20

The [reading](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage1/reading.md),
[independent source](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage1/cage_knight.py)
and [access log](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage1/access.md)
are retained as exact received bytes in commit
`b1768523d1cd97235047d67dae436927449d6977`. The
[receipt](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage1/receipt.json)
records raw hashes and the exact supplied inputs. Selector raw SHA-256:
`9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`.
Both the reported extracted-input paths and workspace copies match the original
initial ZIP. No reviewer workspace files were changed by the receiver.

The access log reports Grok 4.7/xAI from session text, explicitly declining to
certify the model label or unknown pre-session input history. It reports Python
3.12.10 and python-chess 1.11.2, two supplied files plus workspace/hash checks,
no author code or previous results, and no clarifications. It discloses user
rules, tool/skill/server metadata and empty global/workspace memory indexes;
no memory file, skill or tasks server was opened. This remains a self-reported
access history without a complete supplied conversation/tool trace.

### Grok's declared choices and source spot-checks

- **GK1 — Queen walls.** Grok regards the missing explicit wall definition as
  an implementation choice. It uses the queen's rank/file, with adjacent
  meaning a coordinate difference of exactly one. Standing on that line does
  not count as next to it. Source inspection matches this declared condition.
- **GK2 — Timing of the final-cage branch.** Grok resolves K2 and F3's
  conditional continuation after Black replies, retaining a deferred test.
  This differs from Gemini's after-White test. The source's next_state_for and
  resolve_deferred implement that choice. No assertion of equivalence or of
  a reachable failure is made from this textual difference alone.
- **GK3 — Nearest board edge.** Grok measures from the queen to all four edges
  and returns every legal orthogonal one-square step towards a tied minimum.
  It considered an alternative restricted to the edges of Black's corner.
  Its Qd4 against Ka8 example distinguishes rule-level candidates in supplied
  phase-three continuation memory; no complete line establishes that this
  example is reached by the method from an admissible fresh start.

Grok gives "keeping a valid cage" a before-and-after requirement in K1/F3.
Its crossing predicate excludes passing strictly over a Black line, allowing
landing on it at that predicate level; the separate valid-cage condition then
excludes such a landing. These readings are retained, not silently aligned
with another implementation. A difference in a helper's definition alone
does not establish a difference in selected reachable moves.

Its final-cage test is operational: a valid cage, Black actually on the corner
or its edge neighbour, and each square's only available Black destination being
the other with White's pieces fixed. It derives finishing squares geometrically
and keeps the lock/support/mating squares and rectangle fixed after entering
phase four. Unlike Gemini it does not recognize the cage solely through the
table pairs. Table agreement, large-placement uniqueness checks and any broader
equivalence claims in the reading remain Grok's claims at this stage.

M2 uses only the defined mating square and reports if that legal move is not
mate, rather than filtering it out or searching for another mate. Z1's condition
with no mate, an empty rule scan or an unavailable finishing definition is left
as a gap. There is no automatic restart to conceal such a gap. The CLI does
not prove the fifty-move claim. The source parses without execution; neither
its selftest nor a full-domain measurement was run by the receiving assistant.
Grok's reported selftest checks its coded definitions, not the adopted method's
correctness or human usability. The explicit limits on player evidence are
retained alongside its visual/calculation/memory burden account.

### Next input and pending comparison

Both initial readings, selectors and access records are frozen separately.
Give Grok only the existing 02-measure.md next and preserve its current choices.
The receiver's comparison with Gemini is not an input to either independent
measurement. In particular, do not ask either reviewer to change the timing
test before measuring its frozen selector. Later tests of another reading are
separate versions. Retain all harness identities, logs, failures and additional
inputs before revealing author source. Results can then establish whether the
timing and other choices affect actual permitted play; they need not be resolved
by an author explanation before the independent run.

## Gemini completed measurement received, 2026-10-20

The [report](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage2/measurement.md),
[machine result](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage2/measurement_summary.json),
three harness versions, original stdout logs, stage-two access addendum, unchanged
first-stage artifacts and the measurement input are frozen in commit
`e12127ef2a58823f6bd70466449647f96d519b02`. The
[receipt](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage2/receipt.json)
records exact raw hashes. It also preserves Daniel's pasted session output.

The selector, reading, access record and both initial inputs still match the
frozen first stage. Final harness raw SHA-256:
`a066916f600b1e01a4c84df1017db078485643ad30589d51cfe0cb5844cdd191`.
This matches the machine result, stdout and stated pre-run identity. Versions
one and two stopped on faulty synthetic fixtures (a blocked checking move and
an illegal queen move); they are retained as failed harness attempts, not method
failures. The final version passed its controls and completed the domain run.

The access addendum identifies the same reported model/provider, explicitly
unknown underlying checkpoint, the measurement prompt as the only additional
user input, created harness/result files, tools and libraries. It reports no
author code, previous measurements or further clarification. The available
transcript.jsonl and transcript_full.jsonl at its exact disclosed session paths
were copied into the snapshot's traces directory (114 JSON records each).
Those raw snapshots are retained for access-history examination; collecting them
alone is not a comprehensive isolation audit or publication certification.

### Reported primary result

All 144,508 legal White-to-move KQK starts mate under every permitted White
choice and legal Black reply. Maximum 33 White moves; sum of per-start longest
lines 2,242,308; mean 560,577/36,127 (approximately 15.516843358153181).
Missing/illegal moves, stalemate, queen capture, state cycles, threefold and
fifty-move failures are reported zero. The graph has 288,792 White board/mode
nodes and 111,372 Black board/mode nodes. No second board occurrence on either
turn is reported, a stronger condition than absence of threefold repetition.

The maximum, mean and longest starting FEN match the author's previously
retained controller result. Different method-memory encodings prevent direct
comparison of graph node counts. Matching aggregate results do not prove that
the complete candidate sets or all timing readings are equivalent. The
receiving assistant did not rerun the full domain or reconstruct the entire
original graph.

### Receiver checks

The [checks](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage2/receiver-check.json)
and [identity receipt](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage2/receiver-check-receipt.json)
use `tools/checks/kqk_cage_knight_gemini_measurement_check.py` at exact commit
`b7a2d98b6f40e660e25bce83f806419dcfe8dbe2`. The checker pins the frozen selector,
final harness and machine result. Its LF SHA-256 is
`b7174c8567d7f7449591a334acbeff4c9ca0631d40c6aff133091041cd7b369f`.

- All nine supplied history-evaluator controls reproduce, including failed tied
  branches, state cycles and second versus third board occurrences on both turns.
- Every move, selecting rule and full listed candidate set in the 33-move line
  replays against the unchanged selector. Black's replies are legal; no board
  repeats on either turn. The final move is checkmate, at half-move clock 65.
- All 896 legal placements recognized by the finishing table as final cages
  were examined with CONT_M1 memory. All 16 M2 positions produce their prescribed
  mate. This checks the terminal label independently: the full graph uses the
  same TERMINAL marker for detected mate and a selector-supplied terminal mode.
- The length distribution sums to 144,508 starts and weighted sum 2,242,308;
  its maximum is 33 and exact mean fraction is consistent. The initial-rule
  distribution also sums to 144,508.

### Conditional limitation in the graph analyzer

The nine controls exercise evaluate_start_with_history, while the actual
full-domain run uses a separate graph analyzer. On synthetic nonconsecutive
White and Black triple-occurrence paths, that graph analyzer detects second
occurrences but still classifies the root as successful; its returned threefold
counters are literal zeros. Those controls are abstract analyzer graphs, not
legal method failures. A failed-choice flag propagates correctly in the tested
primary-analyzer control.

For this reported acyclic run, the actual graph pass reports zero second
occurrences on both turns. If those counts and coverage are correct, threefold
is impossible independently of the unused general history evaluator. Thus the
conditional limitation does not establish a draw or invalidate the reported
primary success. It does mean the harness cannot use its hardcoded threefold
counters as a general certificate on another graph that admits board repeats.
The exact original harness remains unchanged; no silent repair or new run is
substituted for its result.

### Incorrect ancillary claim about an alternative reading

Section seven repeats and quantifies the original GC1 example as 40 legal
starts with Black on the third square of a cage-lock strip, such as Qd2 versus
Kc1. This class is inadmissible with White to move: the queen already checks
Black diagonally. The receiver enumerated all 448 geometric table-only extra
placements with distinct pieces, nonadjacent kings and White outside the cage;
every one has STATUS_OPPOSITE_CHECK and none is a legal White-to-move start.
This is a legality check of the claimed example class, not a run of an
alternative selector. The claimed 40 legal starts is not supported and must
not be used as evidence that a table-only reading fails on the legal domain.

This error does not alter the main run, which enumerates starts with
python-chess is_valid and uses the frozen confined-squares interpretation.
No playing-instruction change is proposed or adopted. The original incorrect
claim remains preserved; any later corrected report must be separate.

### Next work and reproduction

The primary result is confirming at the stated scope. Preserve the conditional
analyzer limitation and ancillary correction in later discussion. A short
diagnostic note is prepared locally but has not been sent to Gemini. Any such
feedback is an additional input. Gemini's later author-code comparison may now
follow its frozen measurement; Grok's unchanged independent measurement remains
separate. These results do not settle every alternative reading or human burden.

Reproduce the receiving checks with:

```text
python -X utf8 -B tools/checks/kqk_cage_knight_gemini_measurement_check.py --snapshot decisions/evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage2 --output target/gemini-cage-measurement-check.json
```

Exact checker/source bytes and received artifacts were verified against their
retained commits at recording time. The production runtime identity remains
`01a53fb57392c40c`. No method document or controller changed during this review.

## Grok completed measurement received, 2026-10-20

The [v4 report](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage2/measurement.md),
[machine result](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage2/measurement-summary.json),
four harness versions with their digest files, original logs, earlier reports
and summaries, unchanged first-stage inputs/artifacts and stage-two access
addendum are frozen in commit `05307849d3ba1cfd76260e26f0efe8fd3f404073`.
The [receipt](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage2/receipt.json)
records raw hashes and confirms that the original selector, reading and access
file are unchanged. The named v4 copies equal the final output bytes.

Final harness raw SHA-256:
`4e27dc145bb577690f63d2926c1a113503ff0348556ebc8039b35326efe7c3ac`.
This matches the recorded pre-run digest, result and log. The run started at
2026-10-20 18:21:24 UTC and ended at 18:25:18 UTC, exit zero. The access addendum
discloses the measurement prompt, imported unchanged selector, chess-library
draw functions, own harness/result files, a background-task skill and log
watcher. It reports no author code/results or other reviewer's findings.
Model/provider identity remains Grok 4.7/xAI as reported from session text.

The access record reports a compacted session and missing complete original
stage-one tool trace. Its exact disclosed compaction INDEX and two segment
files were copied into the snapshot for later examination. These are retained
context records, not a certification that a full access history was recovered.
Their exact bytes and original names are preserved in
`grok-stage2/compaction/session-records.zip` under this packet's evidence folder;
`compaction-archive-receipt.json` records member hashes and the original loose-file
snapshot commit. This prevents embedded code in verbatim records being parsed
as governing Markdown. The game graph and per-start rows were not
saved by Grok; reproducing those requires another separately identified run.

### Preserved harness history

- v1 stopped before examining positions because its expected access-file digest
  had a typo; the actual frozen access file was unchanged.
- v2 completed graph construction and its fifty-move pass but stopped repetition
  analysis at a memory guard. Its all-start maximum and mean remain undefined,
  exit two. This incomplete run is not substituted for the final result.
- v3 completed both draw checks and produced the final histogram, maximum and
  mean, but chose a 20-move line from a smaller placement for its report.
- v4 corrected longest-root selection and added the corresponding control. Its
  33-move line is the published maximum. Source AST comparison confirms the
  graph builder, White/Black expanders, evaluator and aggregate main function
  are unchanged between v3 and v4; existing changes concern line selection,
  report rendering and controls. The original 20-move report remains intact.

### Reported result and convergence

All 144,508 legal starts mate under every permitted White candidate and legal
Black reply. Maximum 33 White moves; sum of per-start longest lines 2,242,308;
mean 560,577/36,127 (approximately 15.516843358153181). Sixty-four starts have
length 33. All failure categories are zero; repetition and fifty-move checks
are reported complete. The graph has 412,980 both-turn nodes, 18 method states,
856 mate edges, 1,076,016 continuation edges and no failure edges or back edges.
Independent geometric and python-chess enumeration each report 144,508 with
zero disagreements.

The repetition pass considers board placement and side to move, excluding
method memory. Its 50,280 keys shared by at least three graph nodes (maximum
multiplicity six) are not themselves repetitions along a game: the pass checks
whether the repeated keys occur on the same path. No start is reported to
permit threefold or a fifty-move draw. These aggregate and full-domain draw
counts are received results, not independently rerun by the receiving assistant.

The complete v3/v4 histograms equal Gemini's complete reported histogram,
including the 64 longest starts. Maximum, exact mean and longest starting FEN
also agree with the author controller's previous measurement. This corroborates
both chosen readings, including Grok's after-Black K2/F3 test. It does not prove
per-start length identity or every candidate/continuation choice equal across
the two implementations, nor resolve every recorded alternative reading.

### Receiving checks

The [receiver checks](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage2/receiver-check.json)
and [identity receipt](evidence/kqk-cage-knight-independent-2026-10-20/grok-stage2/receiver-check-receipt.json)
use `tools/checks/kqk_cage_knight_grok_measurement_check.py`, exact committed
version `8d441fa58a6f38e09a01176131a878159191a7c1`. Its LF SHA-256 is
`59fb97678b215018488c07d67cfd251f000ff20eb662fe56751dcc27397a197f`.

The measured harness's own controls reproduce, including cycles, failed tied
choices, second/third occurrences on both turns, 50/51-move boundaries, bounded
graph wiring and correct selection of a longest root. An independent complete
path-history oracle agrees with its actual evaluate_graph on 128 small DAGs
with branch joins, failures and distinct-state board repeats. These controls
exercise the same analyzer used by the full run, without launching another
full-domain measurement.

Every White move and selecting rule in v4's 33-move line is accepted by the
frozen selector, and every Black reply is legal. The last move is checkmate
at half-move clock 65; no board repeats on either turn in that example. The
preserved v3 line also replays and mates in 20 moves, confirming that its defect
was example selection rather than an illegal line. Histogram arithmetic and
cross-report equality pass. At recording time the checker and received files
matched their retained commits, and production runtime identity remained
`01a53fb57392c40c`. No method document or controller changed.

Reproduce the limited receiving checks with:

```text
python -X utf8 -B tools/checks/kqk_cage_knight_grok_measurement_check.py --snapshot decisions/evidence/kqk-cage-knight-independent-2026-10-20/grok-stage2 --output target/grok-cage-measurement-check.json
```

Both independent measurement stages are now frozen and their primary results
are confirming. Later source/wording comparison remains distinct; keep all
initial choices and findings. These machine results are not human-practice
evidence or a declaration that the publication gate is satisfied.
