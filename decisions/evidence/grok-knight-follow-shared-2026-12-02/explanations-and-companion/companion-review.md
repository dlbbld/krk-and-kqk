# Companion review: KQK knight follow

The games were replayed with the frozen `selector.py` (SHA-256 `be415946e32125a606132b8a464446b0f8509a8a58a3abdd3c6b7d08ddffc8c7`). Stage two did not produce a corrected selector. The program is `replay_companion.py`.

```text
unzip -d /tmp/kqk-written 04-written-material.zip
python3 replay_companion.py /tmp/kqk-written/companion
```

python-chess supplied legality and the terminal test. The selector chose the moves. Every position named below was checked with that selector before it was reported.

## Correctness

The replay covers 21 games. For every White move the selector permits the played move with the memory the game has reached, the printed rule is the rule that selects it, and the printed phase is that rule's phase. Every Black reply is legal. Every game ends 1-0 in checkmate, and the header's White-move count matches the game. `RulesCovered` matches the distinct rules in the order they first appear. The 12 "Complete line" paragraphs match their PGN files, ignoring check and capture marks. The embedded longest-defence PGN matches the replayed file, including 21...Kb6 and 31.Qb7#.

No wrong move, rule label, Black reply, result, alternate list, or diagram was found in the checks at the end of this section. Two accounts are misleading. The move captions on the positions they concern are accurate.

**The opening account of when the follow ends.** The companion says: "Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares." The plan it points to says to follow "until Black is confined to two neighbouring edge squares." The playing instructions follow until the target cage, which is a valid quarter cage with the queen on a lock of that corner.

The neighbouring-file example starts from a confinement that is not the target. Ka1, Qg1, kh8 (`7k/8/8/8/8/8/8/K5Q1 w - - 0 1`): Black has only h7 and h8, the cage is h8, there is no target, and move 1 is one of Qa7, Qg2, Qg3, Qg4, and Qg5, all rule 2.2. Qg5 is the move that builds the target.

The same split occurs during a follow. Edge-line cage, after 4.Qb4 (`8/8/k7/8/1Q6/8/8/1K6 b`): Black is confined to a6 and a7, the only reply is Ka7, the cage is a8, and there is no target. The next White move is Qb5, rule 3.4, which is the move that creates the target.

A placement check of the three pieces found that every legal target is confined to two orthogonally adjacent edge squares (896 targets, all 896). The "where" clause matches that check. Confinement is not the signal the method uses to stop. The correction is the definition: stop the follow when the queen stands on a lock of the current cage.

**The method document's account of 3.5, against this companion's caption.** This is the method text, not a companion caption. It belongs here because the two documents explain the same rule and the companion is the one a reader of the games will trust. The explanation says that when 3.5 is reached the king occupies the intended diagonal follow square or would stand in the resulting quarter cage. The longest game's move 3 says: "No other knight-distance square it can reach keeps a valid quarter cage with corner a8."

Before that move, Ka1, Qg2, ke3 (`8/8/8/8/8/4k3/6Q1/K7 w - - 4 3`), memory `('phase', 2)`. The only selector move is Kb1, rule 3.5. The king on a1 is not a knight leap from e3. `g2d5` is legal, leaves a valid cage on h1, and leaves the king outside that block. `g2c2` is legal, leaves a valid cage on h8, and leaves the king outside. Neither is a target. The companion's same-corner sentence is the instruction in rule 3.4. The method paragraph's cause does not hold on this position.

### What was checked completely

- All 21 PGN files, move by move, against the frozen selector: permission, selecting rule, printed phase, Black's legality, checkmate, and 1-0.
- The 12 printed complete lines against those files.
- The embedded 31-move PGN against the longest-game file.
- Every White-move comment. Each "only," "also permitted," "are permitted," and "all five" list agrees with the selector's set on that position. The cage sizes 56, 16, 48, 15 to 16, 8, and 49 agree. The interior move-7 caption agrees: the h1 cage is four files by three ranks before Qf4 and three files by four ranks after it, 12 squares both times, corner unchanged.
- The explanation examples and the "Positions to compare" paragraph: the corner mate and the same board under 4.1; the 2×3 stalemate and the check on b1; the 1.2 set from Kb1, Qd7, kc3 and both replies; the five 2.2 moves and Qg6 stalemate; Qe2 against the also-legal Qd5; both 3.4 continuations after Qc4 Ka7, including 3.Qd7 after Qc6 Kb8; Ke7 under 4.3 and Kg6 under 4.4; Qa5 mate; Qd3 under 2.2 and Qe2 under 3.4 after Kf4; Qb8 under 1.1, the five 2.2 moves after Ka1, the fresh 0.1, and the skipped phase zero when the queen cannot reach b7.
- All 28 SVG files, from the markup: the `desc` board and the piece positions, the orange arrow and the blue reply arrow, pale shading equal to the valid-cage rectangle, red rings on the queen's lock and the support square when the depicted position is a target and the diagram is not the mating move, and the light-orange square on the mated king only after mate. Square geometry used: 45px squares, origin (17, 17) at a8, snap within 22px. This was not a raster render.
- Every 3.5 position in the games: the queen is already at knight distance, the king is outside the current cage, and the caption's king-move list is the selector's list.
- One placement check of the target definition: every legal arrangement of the three pieces, White to move. 144508 legal positions, 896 targets, every target confined to two orthogonally adjacent edge squares. That check is not in the replay program and is not a measurement of lines.

The seven games with no diagram are diagonal-straight, edge-file-follow, edge-rank, follow, interior, reply-knight-distance, and two-squares. Corner-finish has a diagram of move 2 only. Edge-line, no cage, has a diagram of move 2 only. The complete game has diagrams of moves 1 through 12; diagram 12 is the position after the mating move. The three overview pictures are the complete game after Black's replies to moves 3, 6, and 8.

### What was checked in part

- "From here on, this game takes at every turn the permitted White move and the Black reply that make the game longest. Where two choices both keep this length, the game plays one of them. It ends on move 31, the longest game the method permits." The played line is legal, the printed rules select the moves, and it mates on move 31. The frozen measurement's maximum length is 31, and this start is one of the starts that attain it. This stage did not walk the alternatives. One other reply was replayed: after 21.Qd5, Kc8 instead of Kb6. Each later White move is the selector's only option, each Black reply in that tail is legal, and it also mates on move 31. The sentence is not reported as false. It was not checked as a proof that every earlier alternative keeps the same length. Kb8 after 21.Qd5 is legal and was not played out.
- The interior reasons "A wall that keeps our king outside must run along the third rank" and "the queen would need the second or third rank, and our king blocks the d-file." The selector finds no building move on those two positions. The unique-rank story was not listed square by square.
- "Shrinks the cage" and similar unnumbered phrases were read with the games. The diagram shading covers the cages that have pictures. Each such phrase was not given its own size assertion beyond the sizes named above.

### What was not checked

- The raster appearance of the SVG files beyond the markup geometry.
- A walk of every legal start to test the phase-length sentences. Inside the 21 games, phase one is at most the interior game's three moves (1.2, 1.3, 1.1), and phase two is at most the adjacent-line game's three moves, two of them 2.2.
- Whether every target arises only at the end of a method line. The placement check is about the geometry of the target, not about the tree.

## Coverage

The companion shows the main line of the method.

| Matter | Where it appears |
| --- | --- |
| Phase 0, rule 0.1 | Corner mate. The same board in phase four is named as 4.1. |
| Phase 1, rules 1.1, 1.2, 1.3, 1.4 | Complete game, guarded build, both edge-line games, edge mate, interior, another corner, longest game. |
| Phase 2, rules 2.1 and 2.2 | Adjacent line (2.2 twice, then 2.1), neighbouring file, reply that establishes knight distance, two-squares, and the follows that begin with 2.1. |
| Phase 3, rules 3.1, 3.2, 3.3, 3.4, 3.5 | Corner finish, complete game, edge rank, edge file, edge-file follow, another corner, interior, longest game. |
| Phase 4, rules 4.1, 4.2, 4.3, 4.4 | The mating games. 4.3 is the king-detour game: only Ke7. |
| Both replies to one 1.2 move | Qh3+ Kb4 proceeds to phase two. Qh3+ Kd2 continues with 1.1. |
| Both tokens of one 3.4 pair | After Qc4 Ka7, Qb5 carries rule 4.1 and Qc6 carries rule 3.1. The two edge-file games play one each. |
| A 2.2 reply that is not knight distance | Adjacent line, move 1, continues at 2.1. |
| A 2.2 move that builds the target | Neighbouring file, Qg5. After Kh7, phase three is skipped. |
| Ties | The "also permitted" lists. They match the selector's full set, including the diagonal Qa7 and the diagonal Qf3. |
| Stalemate squares the rules do not play | Qg6 from Ka1, Qg1, kh8. f2 and g3 after Qf4 Kh1. |
| Phase entry failing | Guarded build skips phases two and three. Another corner skips phase two after Kc1 because the queen is already at knight distance. Longest game, move 3, skips phase two and plays 3.5. |
| Longest defence | The 31-move game. The frozen maximum is 31. |

Rules 0.1, 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, and 4.4 all occur. Remembered facts that occur are a phase resume, a rule resume, both outcomes of the 1.2 token, both outcomes of the 2.2 token, both tokens of 3.4 fixed before the reply, and mate ending the game under 0.1 and under 4.1.

The companion covers those aspects. Three items are thin or absent.

**The other reply at the longest game's move 21.** The caption says that where two choices both keep the length, the game plays one of them. It plays 21...Kb6. After 21.Qd5 the legal replies are Kb6, Kb8, and Kc8. Kb7 is illegal. The Kc8 tail below was replayed from `8/2k5/8/3Q4/8/8/8/1K6 b` with memory `('rule', '3.1')`, which is the memory after 21.Qd5 in the companion game. Moves 1–21 are that game's moves. Each White move from 22 on is the selector's only option.

```text
21... Kc8
22. Qd6 {3.4} Kb7 23. Qc5 {3.4} Kb8 24. Qc6 {3.4} Ka7 25. Qb5 {3.4} Ka8
26. Kc2 {4.4} Ka7 27. Kc3 {4.2} Ka8 28. Kc4 {4.2} Ka7 29. Kc5 {4.2} Ka8
30. Kc6 {4.2} Ka7 31. Qb7# {4.1}
```

The final position is `8/kQ6/2K5/8/8/8/8/8 b`, checkmate. This review did not play 21...Kb8.

**A 2.2 reply that keeps a target and leaves the queen off knight distance.** Not shown. The positions that are shown reach phase four because the queen is at knight distance, or because the target already exists, and phase three's entry then fails. The pattern recorded in `reading.md` did not contain a reply that splits the two readings. No position is proposed.

**A starred rule that supplies two moves or none.** Every starred rule the 21 games actually check supplies one legal move. The 3.1 stalemate in `reading.md` is not shown. It requires memory `('rule', '3.1')`. A fresh start on that board plays 0.1 and mates. These are illustrations of the forced memory, not lines from phase zero that this review established.

- `8/8/8/8/1Q6/8/8/k1K5 w - - 0 1`, memory `('rule', '3.1')`: only `b4d2`, rule 3.1, expect reply, and the move is stalemate. Phase zero plays `b4b2`, rule 0.1, checkmate.
- `8/8/8/8/8/8/8/k1K1Q3 w - - 0 1`, memory `('rule', '3.1')`: `e1b4` and `e1d2`, both rule 3.1. `e1b4` builds the a1 target. `e1d2` is stalemate. The starred count fails. Phase zero plays only `e1b4`, rule 1.1.
- `8/8/8/8/8/8/8/k1K2Q2 w - - 0 1`, memory `('rule', '3.1')`: 3.1 supplies no lock move, and 3.5 gaps because no valid quarter cage is named. Phase zero plays `f1b5`, rule 1.1.

No companion position has the queen on a corner while 3.2 or 3.3 is checked. A queen in a corner has no valid quarter cage, so those two rules do not compete inside a cage. No example is proposed. Rule 4.3 with the king in a corner is not proposed either: no lock is diagonally adjacent to a board corner, so that double step does not arise while the queen stands on a lock.

## Explanation

**The opening paragraph and the plan's item 2.** A reader who treats "until Black is confined to two neighbouring edge squares" as the end of the follow will stop when Black has only two edge squares. Prediction: that reader stops at the neighbouring-file start, and stops again after 4.Qb4 in the edge-line-cage game. The method plays 2.2 at the first position and Qb5, rule 3.4, at the second. The companion's following sentence, "until the target cage," matches the instructions. The "where" clause in the opening sentence is the one that blends the lock with the confinement.

**The method's 3.5 paragraph and the longest game's move-3 caption.** Prediction: a reader of the method paragraph will expect 3.5 only when the White king blocks a knight-distance square or would stand inside the cage a knight-distance queen move would make. At Ka1, Qg2, ke3 the king blocks neither, and Qd5 and Qc2 keep a valid cage of another corner with the king outside. The companion caption on that move would not teach that conclusion. It says that no other knight-distance square keeps corner a8.

The other captions that were checked state the selecting rule, the cage corner, and the permitted set. They do not add a second general rule. The interior "wall" sentences are local reasons for two positions where the selector also finds no building move. They were not checked far enough to call them wrong, and they are not offered as a general rule beyond those positions.

### Wording

These are proposals. They are separate from the findings above. Statements about what a reader would conclude are predictions. The replays do not show how a person would manage the positions.

1. In the plan and in the companion's opening paragraph, say that the follow continues until the queen stands on a queen cage lock of that cage. Black is then confined to two neighbouring edge squares.
2. In the method's 3.5 paragraph, use the companion's sentence from the longest game: no other knight-distance square the queen can reach keeps a valid quarter cage with the same corner. The king then steps outside that cage.
