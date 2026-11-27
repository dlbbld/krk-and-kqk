# KRK half-board — Gemini’s rule attribution and Daniel’s proposed wording

Reviewed source commit `f32877ac17b8424cb8849b07451f739866f4cfc3`

Runtime source identity `c2ae5cb5aed561e8`

28 November 2026 · Proposed method-instruction wording for verification by Claude Code

## R2-F2 — What the independent review surfaced

Gemini’s final comparison agreed with the reference implementation on all 359,096 White candidate variants, their continuations and the mating outcomes. It nevertheless attributed 23,056 candidate variants to a different rule. In 11,528 rank-play cases and 11,528 file-play cases, its selector treated an attacked destination as sufficient for rule 2. It omitted the requirement that advancing the rook would actually tighten the cage. Rule 3 (evade the attacked rook) supplied the same move and continuation in those positions. [Gemini’s review and worked discrepancy](../../decisions/gemini-krk-half-review-2026-11-18.md) · [Audit of the comparison records](../../decisions/evidence/gemini-krk-half-review-2026-11-18/comparison-record-audit.json)

**Daniel’s interpretation.** The omitted condition is present in the instructions. The discrepancy also exposes a weakness in how a player is asked to recognize the position. The reader must imagine a rook move, decide whether the resulting line would still separate the kings, and then test whether Black attacks the destination. The heading already explains the purpose of the rule. Its condition can instead describe what the player sees on the board. The independent review supplied the evidence for this concern. The proposed wording comes from Daniel.

## Proposed text for the playing instructions

The proposal replaces the opening condition in each of the following [two rules](../../docs/methods/krk-half-board-method.md). It retains the one-move marker, position in the rule order, rook destination and continuation.

> **2.R2 Tightening square attacked.** \* If Black’s king is two ranks and one file away from the rook, move the rook along its rank to the edge file farthest from Black’s king’s file - Then after any Black move, continue with 2.R1.

> **2.F2 Tightening square attacked.** \* If Black’s king is two files and one rank away from the rook, move the rook along its file to the edge rank farthest from Black’s king’s rank - Then after any Black move, continue with 2.F1.

## Why the orientation matters

Fix White’s king on **a1**, its rook on **b1**, and use file play with White to move.

| Black king | What happens on the board | Selecting rule |
| --- | --- | --- |
| **c2** (Gemini’s example) | Black attacks the rook on b1. Advancing to c1 would put the rook on Black’s file, so the advance cannot tighten a file cage. | **2.F3**, Rb8 |
| **d2** | Advancing to c1 would leave the rook’s file between the kings, but Black attacks c1. | **2.F2**, Rb8 |
| **c3** | Black is a knight’s move from b1, but only one file away. Advancing to c1 cannot tighten the cage. | **2.F2 does not apply** |

In a file cage, the rook’s file lies strictly between the kings. For a one-file advance to tighten it, Black must remain beyond the new file. For Black to attack the destination as well, Black must stand on the very next file, two files from the rook’s original file. Black can then differ from the rook’s rank by at most one. On the same rank the rook would already be checking Black, since White’s king is on the other side of the rook’s file. That placement cannot legally have White to move. This leaves exactly one rank of separation. Conversely, the two-file, one-rank offset makes the advance both cage-tightening and attacked. Interchanging ranks and files gives 2.R2.

## Verification requested from Claude Code

Please answer **R2-F2** with an independent verdict on equivalence and readability. To reproduce the geometric check, enumerate all distinct placements of the three pieces on the 8×8 board with White to move and no castling rights. Keep legal positions where the rook’s file lies strictly between the kings. Compare these predicates at each placement:

1. Move the rook one file towards Black in imagination. Its new file still lies strictly between the kings, and Black’s king attacks the destination.
2. The original rook and Black king differ by exactly two files and one rank.

Repeat with ranks and files exchanged. Using python-chess to check board legality and attacks, Codex counted **50,176** placements per orientation. In each orientation both conditions selected **3,360** placements, with **zero disagreements**. These counts describe board placements satisfying a condition before rule priority is applied. Please report the counts, any counterexample, and whether the two proposed sentences are clear when read in the actual rule order.

The paper’s coverage table should continue to record the existing “no” for the separate full-graph instruction-model pairing. This geometric check concerns two predicates. The frozen Gemini and Grok half-board reviews both predate the proposed wording. A new instruction-first assessment of that wording requires a fresh reviewer receiving the revised instruction packet alone.
