# Draft for Daniel's decision: the reviewer writes the selector, the coordinator measures and compares

**Not adopted.** Nothing in the repository's review procedure, templates,
packet builders or gate wording has changed. The proposed edits are one
patch, [proposed-procedure.patch](shared-checker-pilot/proposed-procedure.patch),
built and tested on a separate branch that is not pushed. The
[pilot report](shared-checker-pilot.md) gives the evidence behind it.

Drafted at `2b5aaa42` on `codex/post-0.8.0`, runtime source identity
`aea0023ce999e372`. The patch applies to that commit. It concerns the
low-level (instruction-first) review only.

## What changes for a review

| Stage | Today | With the draft |
| --- | --- | --- |
| 1 Reading | Reviewer reads, writes a program of its own shape, plays sample games. | The same, but the program is one file `selector.py` in a fixed, method-neutral form. |
| 2 Measurement | Reviewer writes a measuring program with controls, runs it, reports. | Coordinator runs the shared checker on the frozen selector, about one minute. Reviewer receives its own result and assesses every finding. |
| 3 Comparison | Reviewer builds the author's source, writes a comparing program, reports. | Coordinator runs the paired comparison, about one minute. Reviewer receives the differences, explains each, and reads the author's controller against its reading. |

The freezes stay in the same places: after the reading and selector, after
the blind result and its assessment, and before any author material.

## The edits

| File | Change |
| --- | --- |
| `docs/litmus/selector-interface.md` (new) | The form of the selector, as the reviewer receives it. A test checks that it names nothing of any method. |
| `docs/litmus/01-implement.md` | Third input; deliverable 2 is `selector.py`; no measuring program; the reading quotes the sentence behind `rule`, `step`, `one_move` and `expect`; a second reading is a second file. |
| `docs/litmus/02-measure.md` | Rewritten as "Assess the measured result": classify every finding as coding mistake, own reading or the text; DEEP RED, one-move claims and gaps kept; a corrected selector is a separate file and a separate run. |
| `tools/prepare_independent_review.py` | Initial archive holds three files; `03-compare.md` and the coordinator README rewritten with the exact commands; the manifest records the hashes of both programs. |
| `tools/make_instruction_litmus.py` | Three-method export includes the interface file. |
| `tools/review_checker.py`, `tools/review_paired_compare.py` (new) | The pilot programs, with three additions: one longest line with rule numbers, a file of every paired state and of every difference, and pairing that continues below a move whose rule label differs. |
| `tests/test_review_checker.py` (new), `tests/test_instruction_litmus.py` | 18 controls for both programs; packet tests for three inputs. |
| `docs/instruction-litmus-test.md` | New section "Who writes what"; harness paragraphs replaced; the comparison files are written by the coordinator's program. |
| `docs/high-level-review.md` | One table cell: who compares in the instruction-first review. |
| `publication-readiness.md` | Two bullets, quoted below. |

The instruction excerpt a reviewer receives is unchanged: `instructions.md`
for KRK quarter-board has the same hash, `55b00c59…9c9d`, with and without
the patch.

## Gate wording

In "Review without implementation knowledge", first bullet. Today:

> Supply only the candidate definitions and playing instructions initially.

Proposed:

> Supply only the candidate definitions and playing instructions initially,
> with the request and the method-neutral form in which the reviewer writes
> its selector. That form names no phase, rule, square or remembered fact of
> any method.

New bullet after the one on literal interpretation and freezing:

> The reviewer derives the selector; the coordinator measures it. Play every
> permitted game of the frozen selector with the project's shared checker,
> which contains ordinary chess and no rule of any method, and compare with
> the author's program on every paired state with the project's comparison
> program. Record the version of both programs and the result of their
> controls. Give the reviewer its own blind result to assess before any
> author material, and freeze that assessment. The reviewer writes no
> measuring or comparing program.

`CLAUDE.md` and `AGENTS.md` need no change: the reviewer still derives the
method without project code, and project code is revealed only for the
comparison.

## How the draft was tested

- Python tests: 116 pass with the patch (97 without it; 19 are new).
- `doc_gates.py` and `glossary_gate.py` pass.
- A KRK quarter-board packet builds from the draft commit with three initial
  files and the two program hashes in its manifest.
- The drafted programs were run on Gemini's frozen low-level half-board
  selector against the graph of `aea0023ce999e372`: 175,168 starts, all
  mating, maximum 37, mean 18.143610705; 313,984 paired states, no
  difference; per-start file identical to the pilot's.
- `tools/live_checks.py` on the draft commit: 20 of 20 checks pass.

No reviewer was run with the draft.

## Decisions

1. **Adopt the division of work?** If yes, the patch is applied and the
   placeholder `DATE-OF-DECISION` in `docs/instruction-litmus-test.md` gets
   the date.
2. **Stage three: should the reviewer still read the author's controller
   against its reading?** The draft keeps it, without a comparing program.
   It costs tokens. Without it, differences between program and text on
   moves never reached are no longer looked for.
3. **Who audits the two programs before the first live run?** The pilot
   report asks for one audit by a second assistant.
4. **High-level review.** Not drafted. The same checker could replace task 2
   there; that needs its own decision, because that reviewer would receive
   a program of the project.

## Known limits of the draft

- A one-move rule that supplies no move is seen only if the selector reports
  it. The request says so and asks the reviewer how its selector handles it.
- The phases' exit-state sentences are not tested by the checker. The
  author's own exit-state check covers the author's program only.
- The first live run should be timed and its tokens counted, to confirm the
  saving the pilot report estimates.

## Apply

```text
git apply review-process/review/shared-checker-pilot/proposed-procedure.patch
python -m pytest tests
```
