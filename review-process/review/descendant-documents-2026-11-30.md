# Review of Claude Code’s changes to the three article methods

Reviewed commits `45e561ca` through `392b33a8cdb3ade946fe61419fdef07e69e3340c` on 30 November 2026. The measured controller is commit `2db6041f4b1908c7cd7ac045b1ad6c0fdab53fe8`, runtime source identity `893b5879864c4c90`. I used a separate checkout of the reviewed tip.

The Rust programs, the three Lean models and the checked instructional games agree on play. I recommend keeping the playing rules. The glossary decision, the attribution of the paper’s results and the handoff for the next reviewer are separate matters.

## Q1. Remove the unused KRK term and keep the two-by-two exception

Phase two asks whether a **valid quarter cage** exists. Its definition already excludes a quarter cage of two times two squares. No playing rule uses **invalid quarter cage**. The geometry still matters. With White Kb3 and Rb2 against Ka1, Black to move would be stalemated. With White to move there is no corner opposition, and 2.2 permits Rc2 to build the target cage. The two-by-two shape alone does not call the rare corner start mate.

Keep the definition of *valid quarter cage*. Remove the separate KRK definition of *invalid quarter cage* and put this note directly under the valid definition:

> If our king guards the rook in a quarter cage of two times two squares, Black’s king in the corner has no legal move with Black to play.

Use the dimensions in any explanation that still names the removed term. Change the KRK entry in the shared glossary and inventory and regenerate Appendix B. The KQK term has its own definition. I reproduced the failure and tested this edit in memory. Both the unused-definition and shared-glossary checks accepted it without a checker exception. [Quarter-board definitions](../../docs/methods/krk-quarter-board-method.md#quarter-cages) · [Shared glossary](../../docs/glossary.md) · [Inventory](../../tools/glossary_inventory.json)

## P1. Cite the source that produces the Knight Follow results

The results table gives **195,148** nodes but attributes the row to `b18c781`, whose program gives **195,172**. Both means round to 14.38. The current mean is **14.381792012**, with 56 starts attaining 31. Cite `2db6041f` for the new row. The development document-model pairing now covers **288,336** state pairs with zero discrepancies. The paper gives **288,744** for the earlier model. Distinguish these runs and update the manuscript notes and development-snapshot citation so a reader can reproduce the current table. The distributed PDF contains the same attribution. [Results table and caption](../../paper/main.tex) · [Manuscript notes](../../paper/README.md) · [Software citation](../../paper/references.bib)

## P2. Distinguish the independently reviewed text from Appendix C

The paper says the Knight Follow text reviewed by Grok and Gemini is “reproduced in Appendix C”. Later in the same paragraph it correctly says their reviews predate subsequent revisions. Grok’s frozen excerpt hash starts with `0348b325`; the current Appendix C excerpt starts with `2fbe63a2`. The appendix includes 1.4 “Go to another corner” and 4.3 “Walk around the queen”. Say the two reviewers received the same **earlier** text. Appendix C gives the current instructions. Also confine “None of these later changes alters a permitted move” to the quarter-board revisions. Half-board 1.2 did change the move set. [Paper, independent reviews](../../paper/main.tex) · [Grok’s frozen input](../../decisions/grok-kqk-knight-follow-review-2026-11-26.md) · [Half-board comparison](../../decisions/krk-half-reach-edge-2026-11-28.md)

## P3. Make Figure 3 reproducible from its inputs

The checked-in figure and caption illustrate **7.Qc4** from a4 against Kb6. The figure builder takes the middle panel from move **7** of the companion’s main game. That game now plays **7.Qd4**. The inversion happens at **5.Qe3**. Regenerating all 13 figure PDFs into an empty directory changed precisely the three Knight Follow panels. The distributed PDF depicts the older example consistently, but the documented rebuild would change the diagrams under the same caption. Either pin the older diagrams explicitly or use the new game’s move 5 for the inversion and update all three panel descriptions. [Figure builder](../../paper/tools/make_figures.py) · [Figure 3 caption](../../paper/main.tex) · [Current companion game](../../docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn)

## B1. Point the next book reviewer to the intended edition and game

All three island-book review briefs point to `19ded626`. Those pins can describe the historical edition. A new review needs matching pins for the current books and their formal instructions. The Knight Follow brief asks for a 15-move game and a wait on move 4. The current island book plays **3.Ke1** and ends **14.Qb7#**. The linked companion PGN plays **6.Kf2** and ends **12.Qb2#**. Both current games are valid. Point the island-book reviewer to its own copyable 14-move score. [Review brief](../../docs/methods/illustrated/kqk-knight-follow-method-book-notes.md) · [Island-book game](../../docs/methods/illustrated/kqk-knight-follow-method-book.html#game) · [Companion PGN](../../docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn)

## V1. Correct a comparison count in the proof notes

The Knight Follow comparison section gives **313,336** as the result of applying the same comparison to half-board. With the current half-board files, both comparison scripts give **313,984** and **1,405,240** compared edges. The half-board table later in the document already has the current number. Update the cross-reference or date the historical figure. [Proof notes](../../proof/README.md)

## Verification on the reviewed commit

| Method | Mating starts | Longest game, White moves | Mean longest line | Lean states or state pairs compared with Rust |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 | 37 | 18.143610705 | 313,984 |
| KRK quarter-board | 175,168 | 36 | 24.908864633 | 289,888 |
| KQK Knight Follow | 144,508 | 31 | 14.381792012 | 288,336 |

- Built the Rust release controllers and ran the Rust tests in Ubuntu/WSL. Rebuilt the default Lean targets using the pinned Lean 4.36.0, including all three mating and threefold-repetition proofs. Compared each exported Lean table with its Rust graph. All three comparisons found zero differences and detected all four injected errors per method.
- The quarter-board and Knight Follow development document models agreed with the programs on all compared states. The terminal-choice check found eight Knight Follow graph mating choices under 1.2. All 2,464 move/reply pairs under 1.3 or 1.4 lead to 1.1.
- All 142 Python tests passed. All 109 example PGNs replayed. The illustrated-guide checker agreed on all 555 White moves and their rule labels in 64 games. All three island-book checkers returned zero differences for their current-method material. The optional comparison with the historical 47-move half-board graph was outside this rerun.
- The three article methods passed checks of phase exits, skipped conditions, move-choice markers and board history on both turns. The unused-definition failure was reproducible. On Windows the continuation and rule-form checks also needed UTF-8 decoding of their subprocess output. Both passed with `PYTHONUTF8=1`. The documentation gate passed.
- Regenerated all three LaTeX instruction appendices without a diff, built trial high-level packets for all three methods, and inspected the compiled paper and illustrated companion PDFs. The reviewed branch predates the separate local edits to the method explanations. When combining the work, keep the two current phase-zero example captions (“kings sharing a rank” and “kings sharing a file”) so they match Claude’s updated generator and PGNs. Build the real review packets from the final commit.
- Rechecked the island book’s restart claim on the current Knight Follow graph. Merging identical White-to-move placements across all their ordinary memories still gives a longest path of **31 White moves**. At every placement, every move and selecting rule available on re-entering an earlier phase occurs in this merged graph. It therefore bounds repeated restarts at a phase entry followed by the guide’s rule order. An uninterrupted 31-move game attains the bound. [Reproducible restart check](knight_follow_restart_review.py)

This was a development review of the implementation and its dependent documents. The instruction-first Gemini review still needs its own frozen input.
