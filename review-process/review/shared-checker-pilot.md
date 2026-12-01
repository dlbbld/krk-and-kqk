# Shared checker for independent AI reviews: assessment and pilot, 2026-12-01

**An experiment for Daniel's decision.** No review procedure, prompt template,
packet builder or gate wording was changed. This file answers Codex's
proposal of 2026-12-01 ("the reviewer must not build the machinery") and
reports a pilot of the shared checker. It is not a review of a method and
does not count toward the publication gate's two independent AI reviews.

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

## The pilot

Files in [shared-checker-pilot/](shared-checker-pilot/):

| File | Lines | What it is |
| --- | --- | --- |
| `selector-interface.md` | 71 | The text a reviewer would receive: three functions, six fields per move. It names no phase, rule, square or remembered fact. |
| `shared_checker.py` | 487 | Walks every option and every Black reply from every legal start. Ordinary chess through python-chess; no method rule. |
| `checker_controls.py` | 109 | Sixteen deliberately faulty toy selectors. |
| `paired_compare.py` | 182 | State-by-state comparison with the author's exported graph. |
| `compare_tables.py` | 37 | Line-by-line comparison of result tables. |
| `adapters/` | 29–46 each | Coordinator code that puts each frozen program behind the interface. No playing rule. |

**Controls.** All sixteen pass ([output](shared-checker-pilot/results/controls.txt)).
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
([results](shared-checker-pilot/results/mutants/)).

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

**3. Smallest changes, if Daniel adopts it.** None is made here.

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

## Limits of this pilot

- The adapters are mine and were written knowing each program. In a live
  review the reviewer writes to the interface and no adapter exists.
- Four of the five programs come from high-level reviews. They serve here as
  frozen programs with independently produced result tables, not as
  instruction-first evidence.
- No reviewer was run. Token and time savings are estimates from past runs.
- The pilot does not test exit states and has no switch for readings.

## Reproduce

From `review-process/review/shared-checker-pilot/`, with the author's graphs
exported by `python tools/live_checks.py`:

```text
python checker_controls.py
python shared_checker.py --selector adapters/gemini_low_level_krk_half.py --piece R --output out/half
python paired_compare.py --selector adapters/gemini_low_level_krk_half.py --piece R --graph ../../../target/live/graphs/krk-half.tsv --output out/half/paired.json
```

The other adapters are `gemini_krk_half.py`, `grok_krk_half.py`,
`grok_krk_quarter.py` and `grok_kqk_knight_follow.py` (`--piece Q`). Each
loads its frozen program from the evidence folders under `decisions/`.
