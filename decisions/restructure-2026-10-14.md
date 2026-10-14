# Separating the method, the record and the exchange

Decision and verification, 2026-10-14. Daniel's instruction: a review is a
throwaway product, nothing outside the review folder may depend on anything
inside it, the three method documents get a folder of their own, permanent
results get theirs, and the exchange is folders in this repository rather than
GitHub issues.

## What changed

| | before | after |
| --- | --- | --- |
| the three instruction documents | `docs/`, mixed with other documents | `docs/methods/`, with their 40 examples in `docs/methods/examples/` |
| adoption and research records | `review/`, among 335 files | `decisions/`, **40** records |
| their measured evidence | `review/` | `decisions/evidence/`, **112** files |
| the checkers records tell you to run | `review/` | `tools/checks/`, 39 scripts |
| the publication gate | `review/publication-readiness.md` | `publication-readiness.md`, top level |
| the exchange | `review/` plus `exchange/` plus `review-process/` and a bundle tool | `review-process/review/` and `review-process/feedback/` |

**157 files were deleted**: 147 from the old `review/` folder, the four-file
exchange bundle with `tools/make_exchange.py`, and the five files of the
superseded `review-process/`.

## How the selection was made

Counting references cannot decide this. The old folder's link graph is strongly
connected — `review/README.md` named 90 of its files by design, and records
linked backwards to superseded reports — so a closure over "is this mentioned"
retained 301 of 335 files and a closure over links retained 305. Three relations
gave three answers over the same files:

| relation | retain | to go |
| --- | ---: | ---: |
| the filename is mentioned anywhere | 301 | 34 |
| hard dependencies, links followed | 305 | 30 |
| **hard dependencies, with a declared cut set** | **191** | **144** |

A *hard dependency* is what a file needs in order to work or to be read: for a
record, the evidence it links, the records it links and the checker its
reproduction command names; for a script, the paths it reads or writes and the
siblings it imports. A mention in prose is not a dependency — it is reworded.

What produced the answer was not the closure but **13 declared cut edges**, each
a decision with an action rather than a measurement:

| cut | reason | action taken |
| --- | --- | --- |
| **A** | the index named every file by design | replaced by the protocol in [AGENTS.md](../AGENTS.md) |
| **B** | review artifacts are throwaway | prose citing a review was reworded; both open `TASKS.md` items were restated in full |
| **C** | the 4 October report was explicitly superseded | its result was extracted into [provisional-verification.md](provisional-verification.md) before deletion |
| **D** | the restructure's own working papers | deleted with the exchange folder |

Three exceptions are recorded, because a naive "delete the reviews" rule would
have broken them:

- `review07_check.py` and `review12_check.py` are **code**: four retained
  quarter-board checkers load the latter as their reference model, and
  `docs/implementation.md` plus three records cite the former. They moved to
  `tools/checks/` and keep their names for now.
- `review08-h4-response.md` was **misfiled**. It is not a review response but the
  record behind the KQK 32 in the README table, so it became
  [kqk-h4-king-distance-adoption.md](kqk-h4-king-distance-adoption.md) with its
  four evidence files renamed to match.

The per-file manifest, with a reason for every one of the 335 files, is
[restructure-2026-10-14-manifest.md](evidence/restructure-2026-10-14-manifest.md).
`144 + 3` accidental duplicates created during the work `= 147` deleted from the
folder, which reconciles with the 157 total above.

Counted after the move: 40 records plus this one, 112 evidence files plus the
manifest beside it, 39 checkers, and the three method documents with their 40
examples.

## Verification

Checks appropriate to each change at each step, and the complete harness at the
end rather than after every file move.

| step | checked |
| --- | --- |
| the gate's move | links in 13 governing documents; its own text no longer sends candidate evidence into a throwaway folder |
| records, evidence and checkers | 56 governing documents' links; all 174 links inside the records; every checker's imports, input paths and output destinations |
| the checkers specifically | **10 of 10 historical guards still refuse today's build with their messages intact**; all 39 scripts behave identically with the old folder moved aside, proving nothing retained read it; three current checkers ran from their new home, wrote to their new evidence paths and reproduced their measurements exactly |
| the method documents' move | the 40 examples regenerate and verify; `cargo test` |
| the final state | the complete harness: four audits, examples, fmt, clippy, tests, full graph replay and sample games |

**No measured figure moved.** The half-board longest line is 47 White moves and
31 with the optional FR0/FF0 optimization, the quarter-board 36 and KQK 32, with
every legal start still mating: 175,168 / 175,168 for the KRK methods and
144,508 / 144,508 for KQK.

## Two costs, stated

**A checker that records a hash of itself cannot be moved.** 26 of the evidence
files embed a `sha256` of the checker that produced them, and 28 of the 39
checkers compute one, so relocating a script invalidates its own recorded
identity. Three regenerated files were reverted to what was recorded rather than
restamped: their measurements were unchanged and only the identity stamps moved,
and restamping would have asserted that a measurement was taken against a build
it was not. `AGENTS.md` now warns about this when a checker is written.

**This is not a privacy measure.** Deletion removes the files from the working
tree, not from history. 339 files were committed under the old folder across 71
commits and remain readable by anyone who can read the repository. Daniel has
accepted that for now.

## A pre-existing defect this surfaced

`tools/checks/review07_check.py` **fails against the current method** — it
asserts on a rule-and-move mismatch at a `ReachKnightDistance` state. This
predates the restructure: the pre-move version from history produces identical
output. It matters because `docs/implementation.md` cites it as independently
matching all 173,468 reachable states, which it no longer does. Unlike the other
historical checkers it carries no pin, so nothing tells a reader that it
describes a superseded method. It needs either a pin to its research commit or a
corrected citation.
