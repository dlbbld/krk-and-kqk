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

### Reproducing the manifest

The classifier revision and the input-tree revision are independent, and the
manifest's own header gets this wrong: it names the input tree only. Commit
`1015522` carries an **earlier** classifier, without the cut for this
restructure's working papers or the exception for the four renamed H4 evidence
files, and run there it reports 190 retained and 145 to go. Use this classifier
against that input tree:

```bash
git worktree add --detach /tmp/tree 1015522
cp tools/restructure_manifest.py /tmp/tree/tools/
cd /tmp/tree && python tools/restructure_manifest.py --folder review --expect 191/144
```

The manifest file itself is left byte for byte as it was generated, as evidence
is; these instructions supersede the ones in its header.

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

**Editing a checker gives it a new identity.** 26 of the evidence files embed a
`sha256` of the checker that produced them, and 28 of the 39 checkers compute
one. Relocating a file does not change its hash; **editing it does**, and all 28
were edited here, because repairing a root derivation and the input and output
paths changes the bytes. An earlier version of this record said a hashing checker
could not be moved at all, which was too strong and was corrected after review.

So a record keeps the identity of the checker and build that produced it, and the
current checker has a different one; Git history supplies the original when a
historical measurement must be reproduced. Three regenerated files were reverted
to what was recorded rather than restamped, because their measurements were
unchanged and only the identity stamps moved, and restamping would have asserted
that a measurement was taken against a build it was not. **This does not block
future relocation or the shared-library extraction.**

**This is not a privacy measure.** Deletion removes the files from the working
tree, not from history. 339 files were committed under the old folder across 71
commits and remain readable by anyone who can read the repository. Daniel has
accepted that for now.

## Findings from review, and what was done

Codex reviewed this restructure at commit `ba540e1` and raised four points, all
verified and all correct. Its independent audit reproduced the four bounds, the
58-document gate pass, and confirmed that all 112 retained evidence files match
their pre-cleanup contents byte for byte — including, by comparing the complete
retained set rather than only its count, that the classifier's selection is
right.

| | finding | correction |
| --- | --- | --- |
| R1 | the manifest's reproduction command selects the wrong classifier, and the classifier compared Windows-spelled paths against Git's, reporting 107 of 335 retained there | corrected instructions above; `as_git_path` normalises to Git's separator on every platform |
| R2 | the gate detected one literal but missed `/`-operator joins and Windows separators, and did not search `src/` or the build configuration | both spellings folded before matching, coverage extended, negative controls added in `tests/test_doc_gates.py`, and the claim in `AGENTS.md` narrowed to what is enforced |
| R3 | the disclosed historical checker still describes itself as a current-rule check | its header now states its scope and names the current checker instead |
| R4 | "a hashing checker cannot be moved" is too strong | corrected above |

## A pre-existing defect this surfaced, and its fix

**Found at `ba540e1`.** `tools/checks/review07_check.py` failed against the
current method, asserting on a rule-and-move mismatch at a
`ReachKnightDistance` state. It predated the restructure — the pre-move version
from history produces identical output — but it described itself as an
"Independent current-rule check" and, unlike the ten other historical checkers,
carried no build guard, so nothing told a reader it modelled a superseded
method. `docs/implementation.md` cited it as independently matching all 173,468
reachable KQK states.

**Initial scope fix at `cbd8350`, corrected after review.** That change wrongly
pinned the retained checker to release 0.2.0 (`846b6a64774e8692`), confusing the
tag's original checker with a later model. The retained model actually matches
the F4-adoption source `296768064c0f1e99` at commit `3660e4f`: 171,108 states and
474,760 White choices. Its guard and documentation now name that source.
The release 0.2.0 measurement still belongs to the different checker at its tag.
Its docstring and the citation in `docs/implementation.md` both state its scope.
The implementation guide names `tests/evidence_harness.py` and
`tools/checks/kqk_current_rule_check.py` as current verification.

The 173,468-state count describes the older method and there is no requirement
to reproduce it for today's, which has its own graph and its own scope: the
harness checks 144,508 of 144,508 exported roots with a longest line of 32.
Whether to write a new independent model of the current KQK instructions is a
separate decision, not an unresolved consequence of pinning this one.
