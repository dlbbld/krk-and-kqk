# Gemini high-level review of KQK Knight Follow, 2026-11-26

Candidate commit `cd5a4965c298db770d35e1e5af50b940f49f0143`
Candidate runtime source `c2ae5cb5aed561e8`

Gemini 4 Argon High (`gemini-4-argon-high`, explicit high effort) independently
derived a move selector for the [written method](../docs/methods/kqk-knight-follow-method.md).
This is the [high-level development review](../docs/high-level-review.md).
The separate instruction-only review for this candidate remains pending.

## Inputs and isolation

A fresh Antigravity 1.5.18 profile and conversation received the frozen method
document, explanations, 17 annotated PGNs, 26 SVG diagrams, the companion text
and the review request. The committed builder stripped the measured count and
mean. Under the longest-defence exception, the companion disclosed the
31-move maximum and one longest game. The repository, implementation, tests,
author graph, prior reviews and prior conversation context stayed outside the
reviewer workspace. The WSL filesystem and PID boundary hid the host checkout.
A separate terminal probe verified a different network namespace, and
Antigravity URL and MCP tool permissions denied browsing. Gemini's terminal
used Python 3.14.4 and the unmodified `chess` library 1.11.2. Two model turns
stalled and were interrupted. Both resumed in the same isolated conversation
and model with saved prompts and sanitized access logs.

The coordinator froze Gemini's initial reading and selector at
`e0b96693baede048a945675e4da22b2c2d67daee` and its full measurement sources at
`2aa03cb57abbd864085fe861b6ac9aa094ad0c6a`. The coordinator ran the exact
frozen measurement sources in a separate offline workspace and returned only
their own summary and execution log for Gemini's final assessment.

## Results

| Measure | Result |
| --- | ---: |
| Legal White-to-move starts at half-move clock zero | 144,508 |
| Starts mating under every permitted White choice and legal Black reply | 144,508 |
| Maximum longest line in White moves | 31 |
| Sum of per-start longest lines | 2,078,428 |
| Mean longest line, each start weighted once | 14.382788496 |
| Reached White board and remembered-state combinations | 285,848 |
| Reached White board placements | 144,508 |
| Reached board–move pairs | 461,728 |

The run found no start failures, cycles, instruction gaps, one-move rule
violations, early mates under a rule requiring a reply, or phase exit-state
and continuation mismatches. Actual board history showed no third occurrence
on either turn. The maximum was below the zero-clock fifty-move threshold.
The 31-move witness was replayed through checkmate with its recorded rules and
replies.

The author-side comparison matched every starting placement, its permitted
moves and its longest line. It also matched every reached White board, every
board–move pair and every rule label. The high-level comparison projects out
remembered state. The coordinator also rebuilt the full graph with separate
White and Black nodes from Gemini's frozen selector and independently checked
repetition on both turns. Coordinator controls of the frozen Gemini harness
covered failed choices, a shared descendant with an audit flag, traversal
order, independent White-only and Black-only third occurrences, a second
occurrence and the fifty-move boundary.

## Companion and wording

Gemini replayed 17 supplied PGNs and 18 worked examples in the method
document. It checked all 26 SVGs by parsing their boards, marks and arrows
against the examples. The programmatic replay agreed with the supplied
moves and rule labels. The illustrated 31-move game attains the maximum
remaining length at every displayed choice. Caption readability judgments
are based on text and diagram inspection.

- **CF-01. Show both continuations after 2.2.** The direct advance to phase
  three after Black puts the queen at knight distance is absent from the 17
  supplied PGNs. A checked example starts with White Ke7 and Qd1 against
  Black Ka6. After `1. Qb3` under 2.2, `1...Ka5` advances to phase three
  and `1...Ka7` continues with 2.1.
- **CF-02. Link the 4.1 detour example.** The illustrated text shows the
  ordinary approach. The unlinked king-detour PGN has White Ke8 and Qd7
  against Black Ka8. `1. Ke7` is the permitted straight step when the
  diagonal would enter the cage.
- **CF-03. Link the edge-rank inversion and the three-move preparation.**
  The existing edge-rank PGN shows 3.2. The interior-queen PGN shows
  `1.2 → 1.3 → 1.1` in one game. Both are supplied but unlinked in the
  illustrated companion.
- **CF-04. Clarify captions and lookup wording.** The overview cards can
  name Black's intervening reply, especially before the d7 target-cage
  diagram. The 0.1 caption's specific diagram is correct. Calling it
  “this target-cage position” would make the scope explicit. A verified
  contrast starts from White Kc1 and Qe5 against Black Ka2. After
  `1. Qb5 Ka1`, normal play uses 2.2, while starting from that resulting
  placement allows `Qb2#` under 0.1. The phase-four table can be described
  by its target-cage corner.
- **CF-05. Optional terminology clarification.** Gemini understood “edge
  rank”, “edge file” and “towards” from the text and normal chess usage.
  It suggested spelling out the edge ranks and files. It required no
  supplementary explanation to select a rule in its reading.

The companion findings concern coverage and clarity.

## Evidence

- [Frozen packet and access manifest](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/manifest.json)
  and [isolation record](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/environment.json).
- [Gemini measurement report](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/final-review/measurement.md),
  [companion review](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/final-review/companion-review.md.txt)
  and [text audit](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/final-review/text-gaps.md).
- [Exact statistics and witness](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/measurement/summary.json),
  [full board comparison](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/measurement/author-comparison.json)
  and [reproduction record](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/measurement/reproduction.json).
- [Coordinator checks and finding dispositions](evidence/gemini-high-level-kqk-knight-follow-2026-11-26/coordinator-verification.md).
