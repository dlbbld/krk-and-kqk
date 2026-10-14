# Plan: separate the method, the record and the exchange

Written 14 October 2026 for Daniel, at commit **c981af3** of `further-grinding`.
This is a plan to be reviewed, not work already done. Nothing in it has been
executed. Every count below is reproducible with the commands in
[Checking the figures](#checking-the-figures).

## The rules this plan implements

Daniel's instructions, restated so they can be argued with:

1. **A review is throwaway.** Old reviews are deleted, not archived.
2. **Nothing outside the review folder may reference anything inside it.** If a
   review produces something that needs referencing, the content is extracted
   and stored elsewhere first.
3. **One folder holds only the three method documents**, so the instructions can
   be found without picking them out of other material.
4. **Permanent results from reviews live in their own folder**, separate from
   the instructions and from the exchange.
5. **The exchange is numbered files in the repository**, not GitHub issues:
   `review-result-01.md` for a review, `review-answer-01.md` for the response,
   incrementing to 99, and the whole folder deletable at any time.

## Where we are now

| | files |
| --- | ---: |
| `docs/` | 5 markdown + 1 example folder (40 PGNs) |
| `review/` | 272 |
| `review-process/` | 5 |
| `exchange/` | 4 |

Of the 272 files in `review/`:

| | files |
| --- | ---: |
| referenced from outside `review/` | 43 |
| referenced only by another file inside `review/` | 206 |
| referenced only by `review/README.md` | 13 |
| referenced by nothing at all | 10 |

The 43 outside-referenced files break down as: the publication gate (1), five
citations of my own reviews that rule 2 forbids, and 36 decision and
verification records — one of which, `review/README.md`, is a false positive
from substring matching (`RELEASING.md` and `tools/doc_gates.py` mention
"README.md", meaning the root one).

## Target layout

```
docs/
  methods/                       ← rule 3: the three instruction documents, nothing else
    krk-half-board-method.md
    krk-quarter-board-method.md
    kqk-cage-knight-method.md
    examples/                    ← the 40 half-board example PGNs the tool checks
  implementation.md              ← the example-implementation guide
  authorship-and-publication.md  ← the publication plan
decisions/                       ← rule 4: adopted decisions and verification records
  <35 records moved out of review/>
publication-readiness.md         ← the gate, at top level beside RELEASING.md
review/                          ← rule 5: the exchange, nothing else, referenced by nobody
  review-result-NN.md
  review-answer-NN.md
```

`review-process/` and `exchange/` disappear.

### Why the gate moves to the top level

`publication-readiness.md` is cited by `CLAUDE.md`, `AGENTS.md`,
`PROJECT_DNA.md`, `README.md`, `RELEASING.md` and
`docs/authorship-and-publication.md`. It is policy, not a review and not a
method document, and under rule 2 it cannot stay in `review/`. Beside
`RELEASING.md` is where its siblings already are.

### Open question for review

`decisions/` holds 35 files of two different kinds — **adoption records** that
say what the current rules are and why, and **research records** for ideas that
were measured and *not* adopted (`kqk-diagonal-follow.md`,
`kqk-corner-final-cage-research.md`, `krk-quarter-manhattan-distance.md` and
others). They could be one folder or two (`decisions/` and `decisions/rejected/`).
One folder is simpler; two make it obvious which documents describe the method
as it stands. **Recommendation: one folder**, because each file already states
in its first lines whether it was adopted, and a second folder adds a filing
decision to every future round.

## What moves

**35 files from `review/` to `decisions/`.** All are cited from `PROJECT_DNA.md`,
`TASKS.md`, `README.md`, `docs/implementation.md`, `docs/krk-half-board-method.md`
or `tests/`. The links are rewritten to the new path; the content is unchanged.

The 11 KQK records: `kqk-adjacent-cage`, `kqk-adjacent-corner-prep`,
`kqk-adjacent-k1`, `kqk-cage-size`, `kqk-corner-final-cage-research`,
`kqk-diagonal-follow`, `kqk-diagonal-follow-statistics`, `kqk-f4-adoption`,
`kqk-f4-king-freedom`, `kqk-fastest-examples`, `kqk-k2-phase-entry`,
`kqk-knight-adjacent-finish`, `kqk-knight-adjacent-finish-adoption`,
`kqk-one-shrink`, `kqk-phase-three-near-corner-trigger`,
`kqk-three-rule-preparation`.

The half-board records: `krk-half-no-switch`, `krk-half-optional-optimization`,
`krk-half-target-and-continuations`, `krk-half-wait-edge-adoption`.

The quarter-board records: `krk-quarter-five-reduction-rules`,
`krk-quarter-king-distance`, `krk-quarter-king-distance-fallback`,
`krk-quarter-manhattan-distance`, `krk-quarter-manhattan-fallback`,
`krk-quarter-minimum-manhattan`, `krk-quarter-noncrossing-adoption`,
`krk-quarter-noncrossing-shrink`, `krk-quarter-open-cage-task`,
`krk-quarter-phase-zero-connection`, `krk-quarter-r5-adoption`,
`krk-quarter-r5-equal-targets`, `krk-quarter-rook-route-distance`,
`krk-quarter-smallest-shrink`.

The verification records: `provisional-verification`, `release-0.2.0-verification`.

**Their checkers move with them.** A record that says "reproduce with
`python review/x_check.py`" is worthless once the script is gone. The scripts
cited by the 35 records move to `tools/checks/`, and the records' reproduction
commands are updated. **This is the one place where I expect the count to grow
during execution**, because each record has to be read to see which script it
cites; the plan assumes roughly 20–25 scripts and should be checked against
reality at that step.

**Three method documents move to `docs/methods/`**, with the 40 example PGNs to
`docs/methods/examples/`. `tools/krk_half_board_examples.py`,
`tools/doc_gates.py`, `tools/method_tools.py` and
`tests/test_half_board_examples.py` carry hard-coded paths that must change.

## What is deleted

| | files |
| --- | ---: |
| the 10 files referenced by nothing | 10 |
| earlier reviews `review01`–`review07`, responses and artifacts | 13 |
| my reviews `review08`–`review15`, checkers and artifacts | ~34 |
| logs, JSON and PGN evidence dumps not cited by a moved record | ~90 |
| remaining superseded reports cited only inside `review/` | ~60 |
| `review-process/` | 5 |
| `exchange/` and `tools/make_exchange.py` | 5 |

That is roughly **215 files deleted**, leaving `review/` holding only the
current round. The figures each deleted report states are either already in a
moved record, or recoverable by running the checker that moved to
`tools/checks/`, or in git history.

**Accepted cost, stated explicitly:** deletion removes the files from the
working tree, not from history. 289 files have been committed under `review/`
across 66 commits; they remain readable by anyone who can read the repository,
and would be public if the repository is ever made public. Daniel has decided
to accept that for now. It is the reason this plan does not pretend the
clean-up is a privacy measure.

## The five references rule 2 forbids

These must be rewritten before any review is deleted, by writing the content
into the citing document:

| citation | where | action |
| --- | --- | --- |
| `review08.md` | `TASKS.md` | restate the finding; drop the link |
| `review10.md` ×3 | `TASKS.md` | restate; drop |
| `review09` | `docs/implementation.md` | restate; drop |
| `review08-h4-response.md` | `README.md`, `docs/implementation.md` | this is a verification record — move it to `decisions/` instead |
| `review07_check.py` | `docs/implementation.md` | move to `tools/checks/`, update the path |

After this step, `grep -r "review[0-9]" --include='*.md'` outside `review/`
must come back empty. That is the test for rule 2.

## The review protocol, as it would be written into AGENTS.md

> `review/` is the exchange between two assistants and is referenced by nothing
> outside it. A reviewer writes `review/review-result-NN.md`; the implementer
> replies in `review/review-answer-NN.md`, in the same numbered round. `NN` runs
> from 01 upward. The folder may be emptied at any time.
>
> A review states, in its first lines, the commit and the runtime source
> identity it describes, so the implementer can verify it is reading a review of
> the code it has. Figures from patched builds are labelled as such.
>
> Anything that must outlive the round is extracted first: rules into the method
> documents, tasks into `TASKS.md`, standing decisions into `PROJECT_DNA.md`, and
> measured evidence into a record under `decisions/` with its checker under
> `tools/checks/`. A round is finished when the review and the answer can both be
> deleted without losing anything.

The numbered-slot scheme has one consequence worth naming: with
`review-result-NN` and `review-answer-NN` both present, a round's two documents
sit side by side and the pair can be deleted together. It does not give
per-finding threading the way an issue would, so **the answer must address
findings by their identifiers** (`R15-1`, `R15-2`) for the correspondence to
stay legible.

## Execution order

Six phases, each one commit, each independently verifiable. Stop after any of
them.

1. **Delete the 10 orphans.** No references to change. Verify: `doc_gates.py`.
2. **Move the gate to the top level** and rewrite its 6 citations. Verify:
   `doc_gates.py`, plus `grep -rn publication-readiness` showing only the new path.
3. **Create `decisions/`, move the 35 records and their checkers**, rewrite the
   citations in `PROJECT_DNA.md`, `TASKS.md`, `README.md`,
   `docs/implementation.md`, `docs/krk-half-board-method.md` and the three
   `tests/` fixtures. Verify: `doc_gates.py`, then `cargo test --all-targets`
   and `python tests/evidence_harness.py` for the `tests/` fixture edits.
4. **Remove the five forbidden review citations** by restating their content.
   Verify: `grep -r "review[0-9]"` outside `review/` is empty.
5. **Create `docs/methods/`, move the three documents and the examples**, update
   the four tools and tests that hard-code the paths. Verify: `doc_gates.py`,
   `python tools/krk_pgn.py --half-board-examples --check`,
   `cargo test --all-targets`, `python tests/evidence_harness.py`.
6. **Empty `review/`, delete `review-process/`, `exchange/` and
   `tools/make_exchange.py`**, and write the protocol into `AGENTS.md`. Verify:
   `review/` holds only the current round; the full harness passes.

Phases 1–2 are mechanical. Phase 3 is the largest and the one where the file
list should be re-derived rather than trusted from this plan. Phase 5 touches
build tooling and is the one most likely to break a test. Phase 6 is
irreversible only in the working tree.

## What this plan does not do

- It does not rewrite history, so it is not a privacy measure.
- It does not change any method, any rule, or any measured figure. The three
  audits must read 47 / 36 / 32 and the harness must pass unchanged at every
  phase; if any number moves, the phase is wrong.
- It does not decide whether `decisions/` should be split into adopted and
  rejected. That is the open question above.
- It does not address the half-board FR0/FF0 defect from
  [review15.md](review15.md), which is a separate, higher-priority fix.

## Checking the figures

```bash
ls review | wc -l                      # 279 entries, 272 files
ls review-process exchange docs
git log --oneline -- review/ | wc -l   # 66 commits touching review/
./target/release/krk_daniel --half audit
./target/release/krk_daniel --quarter audit
./target/release/kqk_daniel audit
```

The classification counts come from a short script that, for each file in
`review/`, looks for its name in the root documents, `docs/`, `tools/`,
`tests/`, `review/README.md` and the other review documents. It is the same
method used for the `docs/` clean-up on 10 October, which found 11 deletable
files and no false negatives.
