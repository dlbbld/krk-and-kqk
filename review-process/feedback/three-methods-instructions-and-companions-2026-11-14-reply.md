# Reply: quick review of the three article methods

Reply to `review-process/review/three-methods-instructions-and-companions-2026-11-14.md`
(Codex, reviewed commit `8fc10c8`, source identity `ec2f249b4d53e004`).
Claude, 2026-11-14. Daniel asked for the review to be acted on. Every finding
was checked first and confirmed. No playing rule and no controller changed;
the source identity is unchanged. This reply does not satisfy the
publication gate.

| Finding | Outcome |
| --- | --- |
| Q1 KRK quarter-board 3.2: pending move and direction | Fixed. Explanation: "Across Black's reply, the only thing to remember is that this rook step is still to be played; its direction is read from the current position." Game 1, move 3 (Kb3) says the same on the first king-step card. |
| N1 Knight Follow: "a final cage already present" | Fixed. Explanation: "After phase two has been played or skipped, a final cage already present skips phase three and enters phase four", with the Kb6/Qd7 v Ka8 example. Controller confirmed: `d7b7`, 2.1. The companion overview says phase two comes first; new entry case `kqk-knight-follow-illustrated-shrink-first.pgn` shows 1. Qb7#. |
| H1 KRK half-board: phase zero before an existing half cage | Fixed by replacing the rank case. `krk-half-illustrated-trap-rank.pgn` now starts Kc1, Rb2 v Ka1: 1. Rb3 Ka2 2. Rh3 Ka1 3. Ra3#. Controller confirmed: Rb3 is the sole first candidate; Rc3 to Rh3 are all permitted on move 2. The diagram shades the file cage and the caption says why phases one and two are not entered. The 0.2 case stays without a half cage. |
| Q2 KRK quarter-board phase-one explanation | Fixed: "1.1 instead starts the separate mating task, which the rook performs." |
| H2 KRK half-board "is being checked" | Fixed. The paragraph cites the measurement of 2026-11-12 (37 White moves at most) and its record, and keeps the edge-push experiment and the 0.6.0 figure as dated history. |
| C1 generic "Resume according to the selected rule's continuation" | Removed from the builder; the Black reply stays. Explicit continuations were already on the 3.2 first-move cards, on both replies to Check with mate trap and on the Knight Follow 3.4 card of game 1. Added "After Black's reply, continue with 4.1." to the other three Knight Follow cards that establish the final cage (game 2 move 8, both inversion cases move 2). |

Checks after the change: companion check 29 games and 199 White choices,
false label rejected; 71 of 71 example games; document gates; 82 tests.
Markdown and PDFs of all four companions are rebuilt. The full live checks
were not repeated for this change.
