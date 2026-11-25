# Gemini independent KRK half-board review — 2026-11-18

**Status: complete — independent derivation, exhaustive measurements,
code-aware comparison and final corrected assessment retained.**
Development evidence only; no publication-readiness certification.

Candidate commit: `8cd7d8c8a512ec7efbe200151825634d2599ccd5`.
Associated runtime source identity: `f22ca3c8c77ccf8d`.
Branch: `codex/post-0.7.0`.

Daniel requested a fresh independent Gemini review, then interrupted and
resumed the coordinator after changing its model. No reviewer had been
launched before that interruption. The current method remains unchanged.

The [packet manifest](evidence/gemini-krk-half-review-2026-11-18/packet/manifest.json)
pins the exact committed instructions, templates and builder. The staged
builder's obsolete inclusion of the informal plan was corrected before export;
six instruction-export tests passed. The initial packet contains only the
starting domain, definitions, reading guidance and playing instructions,
including the Note convention. Explanations, companion, examples and results
are excluded. At launch, later measurement and author-comparison inputs remained
outside the reviewer workspace.

The rechecked inventory lists Argon High and Flash High. Argon High returned
HTTP 429 (individual quota exhausted) before reading any files or producing
artifacts. The standing approved fallback, `gemini-3.8-flash-high`, runs with
explicit high effort. This is one review with an operational fallback, not
two independent reviews.

Linux AGY 1.4.7 runs in a fresh profile with only the existing OAuth token
copied; no previous conversations, project configuration or memories are
copied. The filesystem/PID namespace excludes Windows mounts, the host home
and repository. The [probe](evidence/gemini-krk-half-review-2026-11-18/isolation-probe.json)
and [environment record](evidence/gemini-krk-half-review-2026-11-18/environment.json)
retain the boundary and binary/library identities. Provider networking is
available; this is not network isolation. URL/MCP access is denied and project
retrieval is prohibited. Initial terminal execution is denied so that the
prose reading can be frozen before bounded implementation work.

The live WSL directory is
`/home/danie/independent-reviews/gemini-2026-11-18-krk-half`.
Its coordinator status file is live; repository snapshots are historical.
Credentials and private model reasoning are excluded from repository evidence.
The coordinator scripts and exact prompts are retained in the evidence tree.

The [initial prose account](evidence/gemini-krk-half-review-2026-11-18/reading-account/manifest.json)
is frozen before enabling terminal execution. It includes unverified alleged
stalemates and hypothetical boundary concerns, not established method failures.
The next prompt asks the same reviewer to implement literally and check its own
claims using ordinary chess mechanics, preserving corrections as a separate
erratum. No intended resolution or author evidence is supplied. The reviewer's
UTC date is November 17; the coordinator's Zurich review date is November 18.

The [complete first stage](evidence/gemini-krk-half-review-2026-11-18/first-stage/manifest.json)
retains the selector, four annotated games, player-burden predictions and
access addendum. Gemini independently retracted the alleged stalemates after
checking ordinary king attack geometry. Initial artifacts remain unchanged.
The coordinator found that `select_moves` defaults to rank play when both
directions are permitted. A separate reviewer correction and executable game
replay have been requested before measurement. This concerns the independent
implementation, not a correction to the adopted playing instructions.

The [selector revision and replay](evidence/gemini-krk-half-review-2026-11-18/selector-v2/manifest.json)
are frozen separately. The reviewer's direction control exposes both choices
with distinct successor memories. Its four-game replay reports correct moves
and two FEN transcription errors in Game 2, preserved in a separate erratum.
These were bounded reviewer checks, not exhaustive verification or a coordinator
rerun. The same isolated context then prepared its measurement harness and
controls, with an explicit stop before full enumeration for a Git source freeze.

## Continued supervision and measurement preparation

Daniel required active supervision through exhaustive checks, comparison and
delivery on 2026-11-18. The first background preparation had completed without
further coordination overnight; it was not an overnight exhaustive run.
The standing supervision policy is now recorded in PROJECT_DNA.md and the
instruction-review procedure.

The first checker had incorrect repetition counting, history-insensitive
caching and incomplete failure/audit traversal. Its retained outputs are
diagnostic, not full-domain evidence. The [v2 revision](evidence/gemini-krk-half-review-2026-11-18/measurement-v2/manifest.json)
uses graph analysis; its [coordinator control replay](evidence/gemini-krk-half-review-2026-11-18/controls-v2/manifest.json)
completed in a network-disabled environment. Some controls are narrower than
their prose labels; passing them alone does not establish the complete check.
The coordinator interrupted an unproductive sequence of additional probes,
preserved its logs and resumed the same isolated context with a focused request
to save the checker. No author information was supplied.

The [v3 checker](evidence/gemini-krk-half-review-2026-11-18/measurement-v3/manifest.json)
shares a graph across roots but retains excessive per-root path tables. The
[v4 snapshot](evidence/gemini-krk-half-review-2026-11-18/measurement-v4/manifest.json),
committed as `8a394868a6896f5a788098e3807c2fbcc8817ef4`, replaces those tables
with compact backward audit flags and on-demand witness reconstruction.

The same snapshot includes `krk_v3.py`, a separate selector correction. Both
earlier selectors incorrectly implement "our king guards" in 1.1 as an attack
by any White piece, thereby counting the moving rook. Gemini documented and
corrected this coding error, retracting its v2 control's "actual method failure"
label. The original and v2 selectors remain frozen. The corrected selector
differs from v2 only in that king-guard predicate and explanatory comments.
No playing instruction or production controller changed.

The coordinator reran v4 controls successfully from reconstructed committed
source, then launched separate exhaustive runs for original, revised-v2 and
corrected-v3 selectors. Each execution has its own network/PID/filesystem
namespace, no profile or credentials, a six-GiB address-space limit and retained
logs. All source bytes are checked against the cited commit before and after
execution.

## Complete independent exhaustive executions

The three runs finished successfully and were frozen in commit `5ef52e5`
before author exposure. These are coordinator executions of Gemini's exact
committed programs, not coordinator replacement selectors.

| Frozen selector | Legal starts | Universally mating starts | All-start maximum / mean |
| --- | ---: | ---: | --- |
| [Original](evidence/gemini-krk-half-review-2026-11-18/full-original-v4/manifest.json) | 175,168 | 154,716 | Undefined: 20,452 rook-loss failures |
| [Direction-corrected v2](evidence/gemini-krk-half-review-2026-11-18/full-revised-v2-v4/manifest.json) | 175,168 | 154,716 | Undefined: 20,452 rook-loss failures |
| [King-guard-corrected v3](evidence/gemini-krk-half-review-2026-11-18/full-corrected-v4/manifest.json) | 175,168 | 175,168 | 37 / 18.143610705151627 White moves |

The corrected selector's exact sum of per-start longest lines is 3,178,180,
with denominator 175,168. Its graph contains 383,280 states. Reported instruction
gaps, one-move violations, unexpected terminal continuations and prescribed-mate
failures are all zero. Twofold board repetition occurs from 240 starts; no
threefold draw or cycle fails a start. Every longest line is at most 37 White
moves, below the zero-clock fifty-move boundary. Longest and failure witnesses
are retained alongside the complete per-start outputs, compressed losslessly.

The corrected full computation took 217.92 seconds and reported peak resident
memory of 882.57 MiB (Linux `ru_maxrss / 1024`). Original and v2 took 213.28 and
221.58 seconds respectively. These runs overlapped; no eight-hour exhaustive
computation is implied. The graph-metadata export contains all root identifiers
but only 500 sampled nodes, and is not a complete graph or equivalence evidence.

## Independent assessment and first author disclosure

Gemini's [independent assessment](evidence/gemini-krk-half-review-2026-11-18/independent-assessment/work/independent-measurement-assessment.md)
and access addendum were frozen in commit
`aeea4f7c801e53779c419360588163499b6c7ad9` before the first author disclosure.
The [coordinator replay](evidence/gemini-krk-half-review-2026-11-18/assessment-replay/manifest.json)
reconstructed that committed source and passed all four witness checks in a
network-disabled namespace, with source hashes unchanged.

The frozen assessment contains overstatements that must not be treated as
additional evidence. A witness replay establishes that line, not universality;
the complete graph provides the exhaustive result. The method permits choices.
The 240 twofold flags concern reachability anywhere in a permitted tree, not
necessarily its longest line. Phase-zero starts need not enter phase two.
No human experiment supports the assertion that nobody could be misled by an
editorial defect. The live reviewer's access addendum incorrectly calls its
workspace network-disabled: provider networking remained available, as the
coordinator's environment record states. Only separate frozen-program executions
were network-disabled. Original reports remain unchanged; a final clarification
has been requested. Reported measurements take precedence over preliminary
resource estimates and inconsistent prose timings.

After that freeze, the coordinator supplied the exact candidate's source and
complete production graph, built separately in Ubuntu/WSL with runtime identity
`f22ca3c8c77ccf8d`. This is the first code-aware stage. No native Windows
execution is implied. The independent selectors remain immutable.

The coordinator interrupted the first comparison preparation after inspecting
its saved checker. The [draft](evidence/gemini-krk-half-review-2026-11-18/comparison-draft/manifest.json)
is retained with its nonzero interrupted execution status, not presented as a
completed comparison. It could collapse same-move memory variants, failed to
check destination boards, omitted detailed reply/successor records, and used
an incomplete memory parser and coverage test. The same context was immediately
resumed with a focused request for separate corrected checker files and real
fault-injection controls. The interruption record and exact follow-up prompt
are retained; neither selector nor the playing instructions were changed.

The [revised comparator](evidence/gemini-krk-half-review-2026-11-18/comparison-v2/manifest.json)
was committed as `8baca5866e8d5eb693388b964defc61716ce9707` before full
execution. Gemini's controls caught and corrected its new root-enumeration
error (checking the wrong king) and a faulty manoeuvre fixture. The
[coordinator control replay](evidence/gemini-krk-half-review-2026-11-18/comparison-controls-v2/manifest.json)
passed all ten controls from that exact source. These include actual engine
invocations with missing/extra candidates, a same-move wrong-memory variant,
an omitted Black reply, a same-memory wrong destination board, a wrong
continuation, an invalid terminal edge, and root/length mutations. Some
manoeuvre assertions exercise the mapping helper rather than a complete game;
the exhaustive traversal remains necessary.

A further [500-root coordinator check](evidence/gemini-krk-half-review-2026-11-18/comparison-smoke-v2/manifest.json)
covered 12,594 paired states and 49,583 Black replies, with no missing/extra
candidate variants, destination, memory, reply or terminal discrepancies.
There were 982 normalized selecting-rule differences in that bounded scope.
This was a bounded validation, not the final comparison. Every one of the
175,168 independent per-start lengths matched the corresponding author root.

The revised checker keeps raw rule-name strings separate from normalized
numeric labels. Author strings contain descriptive names while reviewer
strings often contain only numbers, so raw-string mismatches alone are not
semantic disagreements. The normalized R2/R3 and F2/F3 differences must still
be reported. Its `is_complete_run` flag by itself checks root iteration only;
full coverage must also establish all author nodes covered and no unmatched
candidate variants, replies, destinations, memories or terminal edges. The
final assessment is asked to use those actual counts, not that flag alone.

## Complete code-aware comparison

The [full execution](evidence/gemini-krk-half-review-2026-11-18/full-comparison/manifest.json)
finished with exit code zero and unchanged source hashes. Its
[summary](evidence/gemini-krk-half-review-2026-11-18/full-comparison/work/comparison-summary.json)
and [per-state mismatch records](evidence/gemini-krk-half-review-2026-11-18/full-comparison/work/comparison-states.jsonl.gz)
support the following scope:

| Compared item | Coverage | Discrepancies |
| --- | ---: | ---: |
| Legal roots and per-root longest lines | 175,168 | 0 |
| Paired White-to-move states | 313,336 | See rule attribution below |
| Distinct author states reached | 242,840 of 242,840 | 0 omitted |
| White candidate variants | 359,096 | 0 missing or extra |
| Individual Black replies and successor memories | 1,401,040 | 0 |
| Successor boards / destination bounds | Every compared reply | 0 |
| Terminal mating outcomes | 584 | 0 |
| Normalized selecting-rule labels | 359,096 | 23,056 |

Thus the corrected independent selector and the author agree on the full
reachable move/continuation behavior, including permitted choices and their
successor states. They do **not** agree completely on selecting-rule attribution.
The run took 296.31 seconds and reported 540.12 MiB peak RSS in Ubuntu/WSL.
The exact LF comparator SHA-256 is
`225f9050d24aec39075823f1040f57a358a568692d0765b50f2388e7254f9478`.
Source reconstruction and the exact execution command are retained in the
execution status. The mismatch-only JSONL contains 21,292 paired-state records;
adding `--all-states` to the recorded command regenerates complete records with
every candidate's Black replies and both successor memories. The author graph
compresses White moves and Black replies into edges; Black reply coverage is
counted explicitly rather than represented as separate top-level graph nodes.

The normalized discrepancies are the reviewer's R2/R3 and F2/F3 attribution
defect. For example, from `8/8/8/8/8/8/2k5/KR6 w - - 0 1`, both selectors
choose `b1b8`. Gemini labels it 2.F2 while the author labels it 2.F3. Moving
one square towards Black's king would place the rook on Black's file and
would not tighten a file cage. The written 2.F2 requires that tightening
condition, which Gemini's predicate omitted; 2.F3 then supplies the same move
and continuation. The independent selector is retained unchanged, so this is
reported as a reviewer coding error discovered at comparison, not silently
corrected or described as cosmetic formatting. The 359,096 raw string
differences additionally reflect the author's descriptive rule names versus
Gemini's numeric labels and must not be confused with those 23,056 actual
attribution differences. No production controller or playing rule changed.

The [coordinator record audit](evidence/gemini-krk-half-review-2026-11-18/comparison-record-audit.json)
reconciles every retained mismatch record with the summary: 11,528 rank-rule
and 11,528 file-rule differences, with no other normalized rule-difference
type. All replies in those records have matching destination boards and
memories. Its source commit and exact input/script hashes are recorded in the
JSON. Reproduce with `python -P` followed by the retained
`coordinator/audit-comparison-records.py` path; `-P` avoids importing the old
historical `inspect.py` helper instead of Python's standard-library module.

## Completed assessment and delivery artifacts

The reviewer's [final assessment](evidence/gemini-krk-half-review-2026-11-18/final-assessment/work/final-review.md)
and [comparison report](evidence/gemini-krk-half-review-2026-11-18/final-assessment/work/comparison.md)
must be read together with its [final factual erratum](evidence/gemini-krk-half-review-2026-11-18/final-correction/work/final-erratum.md)
and the coordinator qualifications in this record. The coordinator requested
that erratum after finding a false concrete FEN example, confusion between
cage depth and coordinate separation, the incorrect claim that the explicit
"would tighten" condition was unwritten, contradictory phase-flow claims, and
unsupported author-rule annotations in the first PGN. Gemini retracted those
claims in the same code-aware context. This correction is not represented as
another independent first reading. The exact follow-up input is retained.

One residual descriptive slip in the erratum is explicitly excluded here:
its section 4 parenthesis calls phase-zero step 2 a king approach. The frozen
instructions prescribe **Prepare rook waiting move, Rook waiting move, then
Rank mate or File mate**. These are rook moves. The correct phase-flow statement
is that phase-zero starts finish within their mating manoeuvre; they do not
enter phases one or two. Neither that prose slip nor the earlier misdescriptions
changes the frozen executable source or the measured result. Raw reviewer prose
is evidence of its interpretation, not an authority overriding the instructions.

The [corrected longest-game PGN](evidence/gemini-krk-half-review-2026-11-18/final-correction/work/longest-game-corrected.pgn)
preserves the 37-White-move/73-ply witness and its independent-selector labels,
with a clear qualification about the attribution defect. It removes speculative
per-move author labels. The [coordinator PGN replay](evidence/gemini-krk-half-review-2026-11-18/corrected-pgn-check/manifest.json)
reconstructed the generator from commit
`582046df12583a2311fd402516174821a7696491`, regenerated the PGN and verified
all 73 plies legal and the final position checkmate. That verifies the witness's
mechanics, not every prose annotation or universal play by itself.

### Three review outcomes

- **Understanding:** qualified by the preserved initial chess mistakes and
  implementation omissions, with corrections documented rather than hidden.
- **Independent play/derivation:** complete independent full-domain measurement
  and full subsequent behavioral comparison. Rule attribution remains different
  in the frozen reviewer selector, as quantified above.
- **Readability/player obligations:** explicitly reviewed, with predictions kept
  separate from observations. The player must maintain phase, chosen direction
  and manoeuvre-step memory, follow rule priority and evaluate the stated
  geometry. Practical usability remains untested.

Two optional editorial decisions are retained in TASKS.md: distinguish a
terminal mating exit from an exit after Black's reply in the general exit-state
definition, and consider repeating rule 0.2's rank-sharing condition in its body.
No additional move, safeguard, priority or method change is adopted. The
reviewer's omitted king-guard, allowed-direction and tightening predicates were
already explicit in the instructions and are not recorded as missing rules.

The initial reading's ten findings and three main wording points are reconciled
in the retained assessment and erratum. No correctness defect in the production
method was established by this review. This completes the requested Gemini
review; other independent reviews, clarity decisions and Daniel's exact-candidate
publication decision remain separate requirements.

## Final verification

- `python tools/doc_gates.py`: passed; local links resolve and no enduring
  artifact depends on the review exchange.
- `python -m unittest discover -s tests -p test_doc_gates.py`: 24 passed.
- `python -m unittest discover -s tests -p test_instruction_litmus.py`: 6 passed.
- `git diff --check`: passed.
- The coordinator-regenerated corrected PGN is byte-identical to Gemini's
  frozen corrected PGN, SHA-256
  `9dc194827dcaab73ad486bb396ab48b6dd7e45752f46894fb1f5649835f480dd`.
- At review completion, production `src/`, Cargo files, `build.rs` and the
  KRK half-board method document matched the candidate commit; the review did not
  substitute a later method or patched production build.
- The [final retained-evidence audit](evidence/gemini-krk-half-review-2026-11-18/final-hash-verification.json)
  checked commit `2ee9b0fa126e06daa6d9b9837489e937e8b80d45`: all 726
  retained files across 22 snapshots matched Git, and all 658 cited execution
  source files reconstructed with their recorded hashes.

## Daniel's editorial decision, 2026-11-18

After the review, Daniel approved the proposed exit-state clarification for
all three article methods: KRK half-board, KRK quarter-board and KQK Knight
Follow. Their common definition now reads:

> **Exit state** describes the position in which a phase is left: after Black's
> reply to the phase's last White move, or immediately after that White move if
> it delivers the phase's prescribed checkmate. A phase that can end the game
> says so in its exit state. It adds no check for the player.

This resolves GKRK-W1. It describes explicitly prescribed mating exits without
adding a terminal override, move, player check, rule condition or continuation.
The generated paper instruction excerpts are refreshed from the three method
documents. The other three methods remain frozen.

Daniel chose to leave half-board rule 0.2 unchanged, resolving GKRK-W2 without
an edit. The phase-zero entry condition permits kings sharing a file or a rank;
if 0.1 does not apply, the rank-sharing case follows. This depends on entry and
rule order, not on the heading, which adds no instruction.

Both editorial decisions are closed in TASKS.md and recorded in PROJECT_DNA.md.
The original review inputs, reports, hashes and measured source commits remain
frozen. The source code and playing-rule sections are unchanged, so the existing
computational measurements still describe the same moves and continuations.
The updated explanatory definition is not represented as having received a new
independent review. Publication status and untested practical usability remain
unchanged.

Verification of this editorial follow-up: an exact text comparison confirmed
that only the approved definition changed in each of the three method
documents, including no change to rule 0.2 or any playing-rule section.
Production sources and frozen methods are unchanged. Appendix generation,
`python tools/doc_gates.py`, all six instruction-export tests and
`git diff --check` passed. No new computational measurement was needed or claimed.
