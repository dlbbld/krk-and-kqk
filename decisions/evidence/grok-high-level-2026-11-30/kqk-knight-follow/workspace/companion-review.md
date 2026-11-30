# Companion review

The companion was checked against the implementation of the playing instructions. Explanations and captions were not used to add or remove a move. The measured maximum is 31 White moves, the same figure the companion states for the longest defence. Fifty-six legal starts have that length. The published line, from White king a1, queen h3, Black king c2, is one of them: both Qh1 and Qh8 keep a 31-move defence, and the played line has 31 White moves.

## Correctness

All 21 annotated games were replayed from their FEN headers with the remembered continuation updated after every White move:

`adjacent-line`, `along-neighbouring-file`, `another-corner`, `complete`, `corner-finish`, `corner-mate`, `diagonal-straight`, `edge-file`, `edge-file-follow`, `edge-line-cage`, `edge-line-no-cage`, `edge-mate`, `edge-rank`, `follow`, `follow-enlarges`, `guarded-build`, `interior`, `king-detour`, `longest`, `reply-knight-distance`, `two-squares`.

For every White move, the move is one the method permits in the remembered state reached so far, and the `{%rule ...}` comment is a rule that selects it. Every Black reply is legal. Every game ends in checkmate, with result `1-0`, as the headers and the "complete line" statements say. `python-chess` 1.11.1 agreed on those mate and stalemate classifications. It did not choose the method's moves.

The caption claims about particular positions were compared with the same move generator. That includes every "only" claim, every "also permitted" list, the stated corners, cage sizes and file/rank spans, attacked and guarded squares, lock, support and mating squares, and the legal Black replies named in the text. The lists that present themselves as complete match the generator exactly. Examples: the eight 1.2 moves from Kb1, Qd7, Kc3; the nine 1.1 moves from Kd3, Qf3, Kb8; the five 2.2 moves from Ka1, Qg1, Kh8; Qb4, Qb5, Qb6, Qb7 and Qh2 after Kc3, Qg3, Ka2 then 1.Qb8 Ka1; Qb5 and Qc6 under 3.4 after Kd3, Qa4, Kb6 then 1.Qc4 Ka7. Named single replies, such as Kb8 after Qd7+ in the guarded build, are the only legal replies. Fresh-start claims hold: Kc3, Qb8, Ka1 is 0.1 Qb2#, and Kc6, Qc1, Ka8 skips phase zero because the queen cannot reach b7.

These general sentences were checked on the whole permitted graph, not only on the printed games:

- Every inversion under 3.2 or 3.3 changes the cage corner (6,888 such moves).
- Every 3.5 position already has the queen at knight distance.
- Every target cage leaves Black exactly two squares inside the cage that the queen does not attack, and those squares are neighbouring edge squares.
- After 1.3 or 1.4, the next White move is 1.1 and builds a valid quarter cage.
- Phase one is at most three White moves, with 1.3 and 1.4 used at most once between them. Phase two is at most three White moves, at most two of them 2.2.
- A queen move to g6 from Ka1, Qg1, Kh8 is stalemate with Black to move. Kh8, Qc2, Ka1 with Black to move is stalemate. With the Black king on b1 in that diagram, Black is in check and the legal replies are Ka1 and Kxc2.

### Diagrams

All 28 SVG files in `companion/images/` were read as markup. For each file the ASCII board in `<desc>`, the piece coordinates, the orange arrow endpoints, the blue `data-uci` reply, the pale squares (`#c0d7d2` and `#e3eeeb`), the rose circles (`#be6b76`), and the light-orange mate square (`#efc6ae`) were compared with the position and with the valid quarter cage.

Piece coordinates match the ASCII boards. Where a valid quarter cage exists, the pale squares are exactly that cage, including the queen's boundaries. Where no valid cage exists, there is no pale shading. That includes the positions before a cage has been built and the final mate of game 1, where the Black king stands on the queen's file. Orange arrows are the White move named in the caption. Blue arrows are the Black reply named in the caption. Mating positions that have no reply (corner mate, edge mate, and the final mate) have no blue arrow. The three overview pictures are the complete game after 3...Kd3, after 6...Kc2, and after 8...Ka1. Their cages have 42, 15 and 8 squares. Circles appear on the target-cage diagrams that are not themselves the mating move, and they sit on the lock square and the support mating square: d2 and c3 in game 1, c6 and d7 in the king detour, and d2 and c3 in overview 3. The mate diagram highlights b1, the mated king's square, and has no circles.

### Wrong or misleading

One caption is misleading.

- Game: `kqk-knight-follow-illustrated-diagonal-straight.pgn`, move 3, Qd7.
- Quotation: "d7 is the queen cage lock square, so the target cage is now present."
- Correction: d7 is one of the two queen cage lock squares of a8. The other is b5. Qd7 does create the target cage, and the support square c6 and mating square b7 named in the same sentence are the table's squares for a8. Prediction: a reader could take "the queen cage lock square" to mean that a corner has only one.

No other caption, PGN comment, or diagram that was checked disagrees with the instructions.

### What was checked

Checked completely: all 21 game moves, rules, Black replies and endings; the position-specific claims in `companion.md` and in the PGN comments; all 28 diagrams' pieces, arrows, pale cages, circles and the mate highlight.

Checked across the permitted graph, as general claims rather than as one diagram: confinement in a target cage, inversion changing the corner, 3.5 only at knight distance, and the phase-length notes in `method.md`.

Not checked: a printable PDF. The companion names one, and no PDF is in this folder. Print layout and raster anti-aliasing were not inspected; the diagrams were read from their SVG markup.

## Coverage

The companion shows every rule, 0.1 through 4.4, and the remembered continuations that those rules create.

Shown in full games or in the comparison paragraphs:

- Phase zero before anything else, including on a board that is already a target cage (Kc6, Qd7, Ka8 is 0.1, while the same board in phase four is 4.1).
- Building next to both kings, with the guarded square d7 as the only 1.1 move, then skipping phases two and three.
- An edge mate under 1.2, and both replies to the same 1.2 move: Kb4 leaves a cage and enters phase two, Kd2 leaves none and returns to 1.1.
- 1.3 and 1.4, including two legal corners from a queen already on a1.
- 2.1 with two knight-distance squares, and 2.2 along a neighbouring file, including the five moves Qg2, Qg3, Qg4, Qg5 and Qa7.
- A 2.2 reply that establishes knight distance (1.Qd3 Kf4, then 3.4) and, in another game, a 2.2 reply that does not (1.Qf3 Kh8, then 2.2 again).
- Both 3.4 choices after 1.Qc4 Ka7: Qb5 creates the target and resumes at 4.1, Qc6 stays in phase three and is followed by Qd7.
- 3.1 where f2 and g3 would be stalemate, 3.2 and 3.3 changing the corner, 3.4 enlarging a cage from 15 squares to 16, and 3.5 when no queen rule supplies a move (Kf2, with Kg1 and Kg2 also legal).
- 4.4, then 4.2 along a rank and along a file, 4.3 stepping off the queen's diagonal, and 4.1.
- The longest defence, 31 White moves, with the rule of each White move.

That covers the main path: build, reach knight distance, follow, reach a target, bring the king to the support square, and mate. Tied moves are named in the games above. Stalemate squares that 3.4 refuses are named in the corner-finish caption. Edge and corner geometry is present. Phase changes, including skipped phases, are present.

### Missing or brief, most important first

1. A tie in which one permitted move shortens the defence. In the published longest game both first moves, Qh1 and Qh8, keep 31. The companion does not show a legal alternative that makes the longest remaining defence shorter.

   Starting position: White king b8, queen d2, Black king c6. FEN `1K6/8/2k5/8/8/8/3Q4/8 w - - 0 1`. Every permitted first move is rule 1.2. Qh2 is the only one that keeps L(s) = 31. Qa2, Qd8 and Qe1 keep 28; Qa5 keeps 27; Qh6 keeps 25; Qc1 keeps 24; Qd1 keeps 21. The 31-move line, with the rule of each White move:

   1. Qh2 {1.2} Kd5 2. Qh7 {1.1} Ke6 3. Qg7 {2.1} Kf5 4. Qh6 {3.4} Ke4 5. Qf6 {3.4} Kd5 6. Qe7 {3.4} Kc6 7. Ka8 {3.5} Kd5 8. Qf6 {3.4} Ke4 9. Qg5 {3.4} Kf3 10. Qh4 {3.4} Ke2 11. Qf4 {3.4} Kd3 12. Qe5 {3.4} Kc4 13. Qd6 {3.4} Kb5 14. Qc7 {3.4} Ka6 15. Kb8 {3.5} Kb5 16. Qd6 {3.4} Kc4 17. Qe5 {3.4} Kd3 18. Qf4 {3.4} Ke2 19. Qg3 {3.4} Kd1 20. Qe3 {3.4} Kc2 21. Qd4 {3.4} Kb3 22. Qc5 {3.4} Ka4 23. Qb6 {3.4} Ka3 24. Qb5 {3.4} Ka2 25. Qb4 {3.4} Ka1 26. Kc7 {4.4} Ka2 27. Kc6 {4.2} Ka1 28. Kc5 {4.2} Ka2 29. Kc4 {4.2} Ka1 30. Kc3 {4.2} Ka2 31. Qb2 {4.1}.

2. Both outcomes of one 2.2 move. The companion shows a knight-distance reply and a reply that stays out of knight distance, in two different games. It does not show both replies to the same queen move.

   Starting position: White king a1, queen b6, Black king e1. FEN `8/8/1Q6/8/8/8/8/K3k3 w - - 0 1`. One permitted move is 1. Qb2 {2.2}. After 1...Kd1 the queen is at knight distance and the next move is 2. Qc3 {3.4}. After 1...Kf1 the queen is not at knight distance and the next move is 2. Qd2 {2.1}. The start's longest defence is 15 White moves.

3. The stalemate a neighbouring-file move must refuse, and the invalid cage in the definitions. The along-neighbouring-file game lists Qg2, Qg3, Qg4, Qg5 and Qa7 and says that Qg5 builds the target. It does not say why Qg6 is absent. The method's explanation of that same position says Qg6 would stalemate. The corner-finish caption does show the related trap, f2 and g3. The definition example is not drawn: Kh8 and Qc2 against Ka1, Black to move, is stalemate; against Kb1, Black is in check.

   The existing along-neighbouring-file position is the place for the Qg6 sentence. Proposed addition, taken from the method: "Qg6 would stalemate. It is a knight's move from h8, so it is not a valid quarter cage and 2.2 does not offer it."

Rules that the wording marks with (*) each supplied one legal move whenever they applied, so there is no reached position in which a one-move rule offers two moves to illustrate. No permitted game is a stalemate, loses the queen, repeats a board three times, or asks for an instruction-gap result.

## Explanation

Prediction: the diagonal-straight sentence "d7 is the queen cage lock square" would lead a reader to a wrong general conclusion, that the table has one lock square per corner. Proposed wording: "d7 is a queen cage lock square of a8, so the target cage is now present. The other lock square of a8 is b5."

The method and the companion explain the five neighbouring-file moves from Ka1, Qg1, Kh8 differently. The method says Qg6 would stalemate and then lists the five legal squares. The companion lists the five and says that they preserve the h8 cage and that Qg5 builds the target. Both lists are the legal 2.2 moves. The companion omits the stalemate. Proposed wording for that caption: add the Qg6 sentence in the coverage note above.

They also explain two knight-distance moves with different continuations at different positions. The companion uses Kd3, Qa4, Kb6, then 1.Qc4 Ka7, and correctly calls Qb5 and Qc6 moves of 3.4. The method uses Ka1, Qc4, Ka7 and also calls those moves 3.4. That placement occurs under 3.4 when play has resumed at 3.1, and Qb5 and Qc6 are then the 3.4 moves. Set up as a new game, the queen is not at knight distance, phase two applies, and the same two moves are 2.1. Prediction: a reader who places the method's three pieces and starts from phase zero will expect rule 3.4 and will be applying 2.1. Proposed wording in the method explanation: "When play has already resumed at 3.1, with the king on a1, the queen on c4 and Black's king on a7, 3.4 offers Qb5 and Qc6."

The sentence "An inversion crosses Black's line and changes the cage corner" is stated generally in game 1. It holds for every 3.2 and 3.3 move the method reaches. The sentence "A Follow move under 3.4 keeps the corner" restates rule 3.4. The overview sentence that the king walks towards the support mating square matches 4.2 and 4.4, which step closer to that square's rank and file. The 64 applications of 4.3 include steps whose king-move distance to the support stays the same while the distance along a rank or file falls; those steps are the orthogonal step off the queen's edge that 4.3 requires. Prediction: a reader would still be right to treat 4.3 as the way around the queen, which is what the king-detour caption says.
