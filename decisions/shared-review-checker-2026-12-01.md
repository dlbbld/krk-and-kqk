# Shared checker for independent AI reviews: pilot and adoption, 2026-12-01

**Adopted by Daniel on 2026-12-01.** In an instruction-first review the
reviewer writes its reading and one selector; the coordinator measures and
compares with the project's two programs. The
[review procedure](../docs/instruction-litmus-test.md) and the
[publication gate](../publication-readiness.md) carry the adopted wording.
This record holds the pilot behind the decision and the decisions
themselves. It is not a review of a method and does not count toward the
publication gate's two independent AI reviews.

## Decisions of 2026-12-01

Codex proposed on 2026-12-01 that the reviewer should not build the
measuring and comparing machinery. Daniel decided after the pilot below:

1. **The division of work is adopted.** The reviewer derives the selector in
   the [method-neutral form](../docs/litmus/selector-interface.md). The
   coordinator runs [review_checker.py](../tools/review_checker.py) and
   [review_paired_compare.py](../tools/review_paired_compare.py). The
   reviewer assesses its own blind result before any author material and
   writes no measuring or comparing program.
2. **The reviewer still reads the author's controller against its reading**
   in stage three. Daniel: the principle stays maximum review strength and
   independence. Differences between program and text on moves never reached
   are therefore still looked for.
3. **Claude Code and Codex audit each other.** Whoever writes a review
   program, the other checks it. Claude Code wrote the two programs, so
   Codex audits them before the first live run.
4. **One review instead of two levels.** The check of the explanations and
   the companion, until now part of the separate high-level review, becomes
   an optional fourth stage of the instruction-first review. It starts after
   stage three is frozen and uses the reviewer's frozen selector, so nothing
   is implemented or measured twice. The independent AI review checks the
   playing instructions, and only that part counts for the publication gate.
   Daniel: the check of companion and explanations is valuable but optional.
   The reviewer never receives explanations or companion before stage three
   is frozen; otherwise the review could no longer show that the
   instructions stand alone.

The separate [high-level review](../docs/high-level-review.md) is no longer
run as a routine second review. Its procedure and builder stay until the
first live run with the shared checker has been timed. The saving below is an
estimate from past runs; if the instruction-first review does not become
about as short as estimated, the high-level review keeps its use as the fast
development check. [TASKS.md](../TASKS.md) holds that decision.

## The pilot

The rest of this record is the pilot report of 2026-12-01, written before the
decision as an experiment for it.

Run at `3ebdb4b109ccd807d52211cdbe17c7bcb09878cb` on `codex/post-0.8.0`.
Runtime source identity from `build-id`: `d3244f69d707d36c`. The author's
graphs were exported by `tools/live_checks.py` from the binaries of that
identity and carry it in their header. Python 3.12, python-chess 1.11.1.

## Verdict

Adopt the direction. The pilot checker reproduced every per-start result of
five frozen reviewer programs, by two reviewers, in under a minute each. The
five conditions at the end must hold, or checks are lost.

## What the reviews spent on machinery

Grok's four retained instruction-first runs, from the `usage` records of
their run streams. Stage one is the reading and the selector; stages two and
three are the measuring and comparing programs.

| Run | Stage 1 / 2 / 3 (minutes) | Stages 2+3: share of time | Stages 2+3: share of output tokens |
| --- | --- | --- | --- |
| KRK half-board, 11-18 | 93 / 43 / 46 | 49% | 50% |
| KRK quarter-board, 11-18 | 54 / 62 / 26 | 62% | 56% |
| Knight Follow, 11-18 | 66 / 46 / 28 | 53% | 46% |
| Knight Follow, 11-26 | 57 / 200 / 23 | 80% | 54% |

Gemini's instruction-first KRK half-board review of 2026-12-01 wrote a
selector of 1,445 lines, a measuring program of 1,973 lines with 621 lines of
controls, and a comparing program of 1,271 lines with 431 lines of controls:
three quarters of its code was machinery.

Expected saving: roughly 40–50% of the tokens and half or more of the time,
because a short blind assessment and the explanation of differences remain.
Stage one stays at about an hour and 200,000–240,000 output tokens per
method. Whether one quota window is then enough is not shown here; only a
live run can show it.

## Programs and results

Files in the [evidence folder](evidence/shared-review-checker-2026-12-01/):

| File | Lines | What it is |
| --- | --- | --- |
| `selector-interface.md` | 71 | The text a reviewer would receive: three functions, six fields per move. It names no phase, rule, square or remembered fact. |
| `shared_checker.py` | 487 | Walks every option and every Black reply from every legal start. Ordinary chess through python-chess; no method rule. |
| `checker_controls.py` | 109 | Sixteen deliberately faulty toy selectors. |
| `paired_compare.py` | 182 | State-by-state comparison with the author's exported graph. |
| `compare_tables.py` | 37 | Line-by-line comparison of result tables. |
| `adapters/` | 29–46 each | Coordinator code that puts each frozen program behind the interface. No playing rule. |

**Controls.** All sixteen pass ([output](evidence/shared-review-checker-2026-12-01/results/controls.txt)).
They include the three Codex named: a winning option beside a drawing option;
a third occurrence of a board with different memories on a line where every
branch mates; and mate under a rule that requires a reply. The others are a
second occurrence without a third, a cycle of board and memory, stalemate,
loss of the piece, an illegal move, a gap, no move, a stated mate that is not
mate, a one-move rule with two moves, a selector note, a line longer than fifty moves,
and one move with two continuations of which one is a gap.

**Frozen programs.** Each was walked from every legal start, unchanged.

| Frozen program | Starts, all mating | Maximum | Mean | States | Checker | State comparison |
| --- | --- | --- | --- | --- | --- | --- |
| Gemini, KRK half-board, instruction-first 2026-12-01 | 175,168 | 37 | 18.143610705 | 313,984 | 52 s | 48 s |
| Gemini, KRK half-board, high-level 2026-11-30 | 175,168 | 37 | 18.143610705 | 313,984 | 35 s | 32 s |
| Grok, KRK half-board, high-level 2026-11-30 | 175,168 | 37 | 18.143610705 | 313,984 | 25 s | 22 s |
| Grok, KRK quarter-board, high-level 2026-11-30 | 175,168 | 36 | 24.908864633 | 176,672 | 31 s | 30 s |
| Grok, KQK Knight Follow, high-level 2026-11-30 | 144,508 | 31 | 14.381792012 | 288,336 | 35 s | 32 s |

No failure, no gap, no one-move rule with several moves and no game ending
where a reply is required, in any of the five.

**Against the reviewers' own measurements.** The reviewers measured with
programs of their own: Grok with its own chess mechanics, Gemini's high-level
run with a C++ program, Gemini's instruction-first run with its Python
harness.

- For the four high-level programs the checker's `per-start.tsv` and
  `reached.tsv` equal the reviewer's own files in every row: the longest line
  and the permitted moves at every start, and every move with its rule number
  on every reached board.
- For Gemini's instruction-first selector the checker's longest line equals
  Gemini's own at all 175,168 starts.

**Against the author's graph.** `tools/high_level_review_compare.py` finds
moves, lengths and rule numbers equal by board for all five. The paired
comparison finds complete equivalence on every paired state:

| Frozen program | Paired states | Shared moves compared | Successors paired | Differences |
| --- | --- | --- | --- | --- |
| Gemini, half-board, instruction-first | 313,984 | 359,936 | 1,404,656 | 0 |
| Gemini, half-board, high-level | 313,984 | 359,936 | 1,404,656 | 0 |
| Grok, half-board | 313,984 | 359,936 | 1,404,656 | 0 |
| Grok, quarter-board | 176,672 | 509,496 | 2,611,264 | 0 |
| Grok, Knight Follow | 288,336 | 670,920 | 2,082,528 | 0 |

Every node of each author graph was paired. The comparison was then tested
with three altered copies of the quarter-board selector, each changed at one
state: one permitted move removed, one rule number changed, and one move sent
to another continuation under the same move and rule number. Each was
reported as exactly one difference with its position
([results](evidence/shared-review-checker-2026-12-01/results/mutants/)).

**Board history.** The most occurrences of one board on a single line, with
the same side to move and also across different memories: half-board 2 with
White to move and 1 with Black to move; quarter-board 2 and 2; Knight Follow
1 and 1. No third occurrence in any method. Example of a second occurrence in
both rook methods: White king c1, rook c3, Black king a2, White to move.

**One thing the pilot showed about labels.** Gemini's instruction-first
selector writes a manoeuvre step as `2.F5.1`; the author's graph writes
`2.F5(1)`. Read as rule numbers these differ on 296 moves. With the step in
its own field they agree. The interface has that field.

## Codex's three questions

**1. Does the interface leak method knowledge or hide an ambiguity?**

- Memory is opaque: the reviewer defines it. The interface names nothing.
- The sentence "two choices that make the same move but lead to different
  continuations" must not reach the reviewer as a hint. In the pilot it is a
  property of the data shape: one entry per continuation.
- Competing readings need a switch, so that the checker can run each. The
  pilot has none. Earlier reviewers measured one reading only.
- Blind failures must go back to the reviewer before any author material, so
  that it can say whether each is its coding error or a problem of the text.
  A corrected selector is a separately frozen run, as now.

**2. Which existing checks could be weakened?**

- The one-move, continuation and stated-mate audits depend on three fields
  the reviewer fills from the text (`one_move`, `expect`, `step`). A wrong
  field hides a finding. The reading account must quote the text for each.
- A one-move rule that supplies no move is visible only if the selector
  reports it, as a gap or as a note.
- The exit-state sentences are not tested by the pilot.
- The reviewer no longer reads the author's program. On 2026-11-26 Grok found
  there a test in rule 4.1 that the text does not state, on moves never
  reached. A comparison of reached states cannot find that.
- One checker serves both reviewers, so one defect affects both. Against
  that: it reproduced the per-start results of independently written
  programs here, and the author's side keeps its own Rust audit and graph.
- The reviewer no longer derives the number of starts or the counting
  convention itself.

**3. Smallest changes, if Daniel adopts it.** None was made by the pilot.
The adopted edits follow this list for the instruction-first review; see
"What was adopted" below.

- `docs/litmus/01-implement.md`: deliverable 2 names the interface.
- `docs/litmus/02-measure.md`: becomes a short request to assess the blind
  result.
- `tools/prepare_independent_review.py`: the `03-compare.md` text and the
  packet README; the interface file joins the initial archive.
- `docs/instruction-litmus-test.md`: harness controls and comparison files
  move to the coordinator.
- `docs/high-level-review.md` and `docs/litmus/high-level.md`: task 2
  shrinks; the checker writes the two result files.
- `publication-readiness.md`: "Supply only the candidate definitions and
  playing instructions initially" must also allow the method-neutral
  interface, and the record must name the checker's version.

## Conditions

1. The interface file is fixed and hashed like the instructions, and both
   reviewers receive the same bytes.
2. The checker and the comparison are frozen with their controls before a
   run, and a second assistant audits them once.
3. Blind result first, reviewer's assessment second, author material third,
   each frozen.
4. A decision on the reviewer's reading of the author's program: keep a
   short reading step, or accept the loss.
5. The first live run is timed and its tokens counted against the table
   above.

## What was adopted

The edits were drafted as one patch at `2b5aaa42`, runtime source identity
`aea0023ce999e372`, and applied after Daniel's decision.

| File | Change |
| --- | --- |
| `docs/litmus/selector-interface.md` | The form of the selector, as the reviewer receives it. A test checks that it names nothing of any method. |
| `docs/litmus/01-implement.md` | Third input; deliverable 2 is `selector.py`; no measuring program; the reading quotes the sentence behind `rule`, `step`, `one_move` and `expect`; a second reading is a second file. |
| `docs/litmus/02-measure.md` | "Assess the measured result": every finding is classified as coding mistake, own reading or the text; DEEP RED, one-move claims and gaps are kept; a corrected selector is a separate file and a separate run. |
| `docs/litmus/04-explanations-and-companion.md` | Request of the optional fourth stage. |
| `tools/prepare_independent_review.py` | Initial archive of three files; `03-compare.md` and the coordinator README with the exact commands; the hashes of both programs in the manifest; the request and the written material of stage four. |
| `tools/prepare_high_level_review.py` | The written material can be built without request and without hidden figures, for stage four. |
| `tools/make_instruction_litmus.py` | The three-method export includes the form of the selector. |
| `tools/review_checker.py`, `tools/review_paired_compare.py` | The pilot programs with three additions: one longest line with rule numbers, a file of every paired state and of every difference, and pairing that continues below a move whose rule label differs. |
| `tests/test_review_checker.py`, `tests/test_instruction_litmus.py`, `tests/test_high_level_review.py` | Controls for both programs, 18 at adoption and 39 after the audit; packet tests for three inputs and for stage four. |
| `docs/instruction-litmus-test.md`, `docs/high-level-review.md`, `publication-readiness.md` | Who writes what; the fourth stage; the gate wording. |

The instruction excerpt a reviewer receives is unchanged by the adoption:
`instructions.md` for KRK quarter-board has the same hash, `55b00c59…9c9d`,
with and without the edits.

The adopted programs were run on Gemini's frozen instruction-first
half-board selector against the graph of `aea0023ce999e372`: 175,168 starts,
all mating, maximum 37, mean 18.143610705; 313,984 paired states, no
difference; the per-start file is identical to the pilot's. No reviewer has
been run with the adopted procedure yet.

Known limits of the adopted procedure:

- A one-move rule that supplies no move is seen only if the selector reports
  it. The request says so and asks the reviewer how its selector handles it.
- The phases' exit-state sentences are not tested by the checker. The
  author's own exit-state check covers the author's program only.
- Competing readings are run as separate selector files, not by a switch.

## Audit and corrections

Codex audited both programs at `97116fd1` on 2026-12-01 and requested
changes before the first live run: seven findings, C1 to C7, in the
[audit record](shared-review-checker-audit-2026-12-01.md). Claude Code
corrected the programs at `0f875063`. No reviewer had been run with either
version.

| Finding | Correction |
| --- | --- |
| C1 A third occurrence of a board was counted as a win. | The board history marks every state from which one board can occur three times on a line, for either side to move and across different memories. Every start that reaches such a state fails, has no length, and the run exits with a failure. A second occurrence still wins. |
| C2 Growing memory could keep the checker from ending. | The walk goes level by level and follows no line beyond fifty White moves; the state there fails as "longer than fifty moves" with its line. A state limit (`--max-states`, 5,000,000) stops any other growth with a failure for every start that depends on an unexamined state. |
| C3 A lost piece hid the findings after the other replies. | The loss fails the state; the other replies are followed and their findings reach the start. |
| C4 The comparison could certify absent coverage or overlook fields. | The verdict requires at least one start paired and every author node paired. From the command line the graph's starts are compared with every legal start. A stated mate where the game continues is a difference, and so is a step number that only one side gives. The result lists under `established` what was covered. |
| C5 Two continuations of one move under one rule were not compared. | They are paired by the play that follows from them, in any order and whatever each side remembers. Each continuation of one side needs an equal one on the other side; one without is a difference. |
| C6 A selector with a dataclass memory and postponed annotations did not load. | The selector file is registered as a module before it runs. A control runs the program from the command line on such a file. |
| C7 Findings were missing from the evidence. | A stalemate also reports the stated ending it breaks. `findings.jsonl` holds every finding; the summary keeps five witnesses. A gap at a paired state has a row in the state trace. |

The selector form, the assessment request and the coordinator guide were
changed to say the same: a third occurrence fails the start.

**Controls.** 39 controls in `tests/test_review_checker.py`, one or more per
finding. Codex's own observation program, run unchanged on `0f875063`, now
reports the expected result in every case
([output](evidence/shared-review-checker-2026-12-01/corrected-0f875063/audit-observations-after.json)).
Its last case counts the five witnesses kept in the summary; the complete
record is the new findings file.

**Full runs at `0f875063`**, graphs of source identity `aea0023ce999e372`,
Python 3.13.18, python-chess 1.11.1:

| Frozen program | Starts, all mating | Maximum | Mean | States | Paired states | Differences |
| --- | --- | --- | --- | --- | --- | --- |
| Gemini, half-board, instruction-first | 175,168 | 37 | 18.143610705 | 313,984 | 313,984 | 0 |
| Gemini, half-board, high-level | 175,168 | 37 | 18.143610705 | 313,984 | 313,984 | 0 |
| Grok, half-board | 175,168 | 37 | 18.143610705 | 313,984 | 313,984 | 0 |
| Grok, quarter-board | 175,168 | 36 | 24.908864633 | 176,672 | 176,672 | 432 step numbers |
| Grok, Knight Follow | 144,508 | 31 | 14.381792012 | 288,336 | 288,336 | 0 |

No start fails and no third occurrence exists in any of the five. Every
author node was paired, and the graphs' starts equal every legal start. For
Gemini's instruction-first selector the per-start and reached tables are
byte-identical to those of the audited version. The
[summaries](evidence/shared-review-checker-2026-12-01/corrected-0f875063/)
are kept with the hashes of the larger tables. Each program took one to two
minutes with four runs in parallel.

**The 432 step differences** are a property of the pilot's adapter for
Grok's quarter-board program, not of that program. The adapter gave no step
number to the first move of rules 1.1 and 2.1; the author's graph writes
`1.1(1)` and `2.1(1)`. The audited comparison treated a missing step as step
one and so reported nothing. With the first step numbered in a copy of the
adapter, the comparison reports no difference and complete equivalence
([result and change](evidence/shared-review-checker-2026-12-01/corrected-0f875063/grok-quarter/)).
The adapter in the evidence folder is left as the pilot used it.

One consequence for live reviews: the author's graphs number the first step
of some manoeuvres and not of others. KRK quarter-board has `1.1(1)` and
`2.1(1)`, but `3.2`, `5.F2` and `5.R2` carry a number only from their second
move. A reviewer who numbers every first step will therefore see step
differences at those rules. They change no move. [TASKS.md](../TASKS.md)
holds the decision whether to number these first steps in the graph labels.

## Limits of this pilot

- The adapters are mine and were written knowing each program. In a live
  review the reviewer writes to the interface and no adapter exists.
- Four of the five programs come from high-level reviews. They serve here as
  frozen programs with independently produced result tables, not as
  instruction-first evidence.
- No reviewer was run. Token and time savings are estimates from past runs.
- The pilot does not test exit states and has no switch for readings.

## Reproduce

From `decisions/evidence/shared-review-checker-2026-12-01/`, with the author's
graphs exported by `python tools/live_checks.py`:

```text
python checker_controls.py
python shared_checker.py --selector adapters/gemini_low_level_krk_half.py --piece R --output out/half
python paired_compare.py --selector adapters/gemini_low_level_krk_half.py --piece R --graph ../../../target/live/graphs/krk-half.tsv --output out/half/paired.json
```

The other adapters are `gemini_krk_half.py`, `grok_krk_half.py`,
`grok_krk_quarter.py` and `grok_kqk_knight_follow.py` (`--piece Q`). Each
loads its frozen program from the evidence folders under `decisions/`.
