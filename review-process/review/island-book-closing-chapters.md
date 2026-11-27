# Review of the three “Why the method works” chapters

Reviewed book commit `19ded6263ec066e8e3dadc1ad9a9d4ea89c6e6c6` and review-note commit `c35c876ddfa85431fe1dd38ab246a939a902f7e1`.

Runtime source identity `c2ae5cb5aed561e8`.

The corrections agree with the playing instructions. Two passages could still give the reader a wrong expectation about the next move. Both can be fixed in the explanations alone.

## KF-1 — Qualify the reversal in the evidence table

The Knight Follow book correctly says Black *could* reverse direction. The supporting record says that after a king wait the next Follow goes in the reversed direction. The checker counts 4,224 Follow–wait–Follow sequences **in which the cage total stays the same throughout**. Black can also leave knight distance after the wait. [Book example](../../docs/methods/illustrated/kqk-knight-follow-method-book.html#why-the-method-works) · [Evidence table](../../decisions/island-books-why-the-method-works-check-2026-11-28.md) · [Checker](../../tools/checks/why_the_method_works_counts.py)

Use the book’s own example with White Kd8 and Qa7 against Kc4. After **1.Qb6 Kd5 2.Qc7 Ke6 3.Kc8**, the graph permits both continuations:

- **3...Kd5 4.Qb6** reverses the preceding diagonal Follow. The cage total stays at thirteen.
- **3...Kf6 4.Qd7** is a horizontal Follow. The total falls to twelve.

Suggested table wording: “In a Follow–king wait–Follow sequence with unchanged cage total, the second Follow reverses the first.” The limits of one king wait per unchanged-total stretch and three in the whole following phase are correct.

## HB-1 — Clarify what follows a rook slide

The new half-board paragraph correctly explains why the rook sometimes slides along the fence. Its phrase “first sliding along it” can read like the first move of a compulsory slide-then-tighten pair. Black moves between the two, and may remove the opportunity to tighten. [Closing chapter](../../docs/methods/illustrated/krk-half-board-method-book.html#why-the-method-works) · [Rank instructions](../../docs/methods/krk-half-board-method.md#rank-instructions)

With White Ka1 and Rb2 against Kc4, b3 is attacked. The rank rule gives **1.Rh2**. After **1...Kc3**, Black is back beside the fence. The method gives **2.Kb1**, a king approach. Suggested wording: “If Black backs away, the rook tightens the fence when it can. If Black attacks the tightening square, the rook slides to the far end of the fence. Black’s reply determines what comes next.”

## Checks on the other corrections

- **KRK half-board.** The exceptional corner finish takes three rook moves. Of 4,908 starts requiring preparation, 3,080 lack a reachable separating square and 1,828 offer only attacked, unguarded ones. The revised explanation covers both.
- **KRK quarter-board.** Rule 1.4 specifies an unattacked *square* on the king’s rank or file or a neighbouring one. After rule 2.3 and Black’s reply, 1,920 continuations already have a valid cage, 8,992 build it immediately, and eight use the corner finish. The revised chapter retains that exception.
- **KQK Knight Follow.** In the 10,368 distinct Black-to-move positions checked at knight distance, the board edge accounts for every missing reply. The edge inversions reduce the cage total by five or three, respectively, for inward moves of two or four squares. Removing the castling qualification is correct for this material.

All three HTML book checkers reported zero differences. I regenerated the half-board graph from the reviewed runtime under WSL. Rerunning the closing-chapter counts and quarter-board preparation check reproduced both stored JSON results, including the graph hashes. I separately traced the example continuations above through the move graphs. The HTML books remain the editions named in the updated review notes.

One reproducibility detail: the evidence record says every universal statement in its table has a corresponding assertion. Some exact changes in cage total, including the three- or five-point inversion decrease, are collected in a histogram. Comparing the complete output with the stored JSON also checks those values.
