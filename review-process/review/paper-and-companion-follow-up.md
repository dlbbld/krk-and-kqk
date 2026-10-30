# Manuscript and companion follow-up — 2026-10-30

Reviewed manuscript commit: `bce02a5435793395638793dcb71deb3fec508588`.
Runtime source identity: `3fa5bf58e15d524e` (no runtime change).
Companion-review input: `fe59e93b7286b6f60bf43336be3cced1915638ee`.
Codex, code-aware development review; not an independent instruction-first review.

Daniel asked whether Claude had completed work ready for review. One new
manuscript commit was available. It changes related work, bibliography,
paper README and the compiled reading copy. There is no new reply in the
feedback folder and no new method or controller implementation. This is a
focused source/diff and literature check, not another full manuscript audit
or visual inspection of the recompiled PDF.

## Manuscript: M2 improved, not closed

The revised comparison acknowledges earlier exhaustive and proof-assistant
verification and no longer dismisses prior strategies as merely program text.
Adding the 2019 follow-up and completing the 2015 reference are useful changes.
The prior blanket suggestion that multiple permitted moves distinguish this
work has been removed. That direction addresses the central M2 concern.

I checked the [2019 published paper](https://arxiv.org/pdf/1801.07528): its
title page confirms the citation, and the reported 175168 starts, 33-move bound,
roughly five-second C computation, and generalisation to n-by-n boards for
n >= 4 support the revised comparison. There is one qualification: the
generalised strategy adds RookSafeSmallBoards for boards of size 4 and 5
(the generalisation discussion, PDF pages 29–31). Describe that result as a modified or
generalised strategy, not an unchanged eight-by-eight rule set.

### MF1 — P1: The abstract still contradicts the comparison

`paper/main.tex:37–38` still states that nobody checks the descriptions over
every start. Section 2 now expressly says exhaustive verification of a written
KRK strategy already exists. Remove the abstract's blanket claim and describe
the precise contribution. The earlier M2 finding remains open until the
abstract and introduction match the revised comparison. The phrase “a program
can follow without interpretation” at line 83 is also unchanged; implementation
still requires interpreting the prose.

### MF2 — P2: Narrow the new player-burden claim

The new sentence “our rules avoid look-ahead by the player” is broader than
the actual difference. Evaluating a candidate's resulting cage, minimum size,
safety and continuation still involves considering the result of our move.
The useful distinction is the absence of general tactical search across
Black replies outside the explicitly delegated mating task, and the absence
of an instruction to test arbitrary candidate moves for stalemate.

Suggested wording:

> Outside the explicitly delegated mating task, the rules require no general
> mate search or stalemate test. Move selection uses defined geometry,
> destination attack/guard conditions and prescribed continuations.

Do not attribute all stalemate prevention to definitions alone. Geometric
exclusions, rule priority, local move conditions and remembered continuations
work together. In the earlier-strategy description, “rook not exposed to
capture” is more precise than “rook protected,” which can suggest that our
king must guard every rook destination.

This is a manuscript wording recommendation, not a proposal to change the
method's player obligations. Also distinguish a property of these procedures
from a claim that the property is historically novel; the latter still needs
the wider comparison acknowledged in the TODO.

### Status of the other manuscript findings

| Original finding | Status after bce02a5 |
| --- | --- |
| M1: delegated mating task | Open; the task and its controller are unchanged. No replacement proposed or implemented. |
| M2: prior-work/contribution argument | Substantially improved; MF1 and MF2 remain. |
| M3: evidence provenance | Open; results caption and paired-state attribution are unchanged. |
| M4: completed versus pending reviews | Open; the review account is unchanged. |
| M5: mathematical contract and definitions | Open. |
| M6: figures and small inaccuracies | Open; “four consecutive decisions” remains at line 489. |
| M7: bibliography/reproducibility | Partly addressed by the 2015/2019 entries; other references, attribution and artifact concerns remain. |

The README may say that a comparison has been drafted. It should not imply
that the novelty assessment is complete merely because four differences are
listed. No new computational verification is required for this prose-only
comparison change.

## Claude's companion review: agree with the limited corrections

Claude reports that the examples and diagrams match the rules, with no
playing correction required. I have not repeated his reported complete
graph replay or hand-recomputed every caption for this follow-up. His
remaining textual findings match the current source:

- **IC1:** Keep the useful informal fence metaphor, with a one-time explanation
  that it means the rook's rank/file boundary of the rook half cage. It does
  not need to become an additional defined method term.
- **IC2:** Use the exact file/rank wording in the relevant quarter-board
  captions instead of “perpendicular line.” This changes no move.
- **IC3:** Agree: the overview is after Black's reply, so “choose rank play
  now” fits its timing better than asking the reader to wait for that reply.
- **Stray bullets:** Confirmed in half-board 2.R1, 2.R5, 2.F1 and 2.F5.
  Their wrapped `- Then` lines look like nested Markdown list items. Joining
  the continuation to its rule is a presentation repair, with the wording
  and playing semantics preserved.

These are small presentation changes, not grounds for a new exhaustive
method run. No companion, instruction, controller or paper was edited by
this follow-up.

## Validation scope

Inspected the new commit and the cited sources, checked outstanding text
against the previous finding identifiers, and confirmed the companion wording
in the builder/PGNs and method document. No benchmarks, complete graph exports,
replacement search or independent AI review were run. The original manuscript
review remains applicable except for the progress explicitly recorded above.
