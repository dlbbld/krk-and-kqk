# Companion review

## Correctness

Every game in `companion/games/` was replayed (15 PGN files, every variation). For each White move the implementation permits that move under the remembered state the game has reached, and the printed base rule is the rule that selects it. Where the comment gives a step, such as `0.1(1)` or `2.R5(2)`, the step matches the manoeuvre step. Every Black reply is a legal move. Every game ends in checkmate with result `1-0`. `python3 krk_half.py pgn` reported `pgn issues 0`, and `python3 krk_half.py test` reported the same after the worked examples.

The stated maximum was checked against the measurement. The companion says the line from `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` ends on White move 37 and is the longest game the method permits. That start has L(s) = 37, the annotated moves are permitted, and the measured maximum is 37. Sixty starts share that length. The sentence still holds: 37 is the maximum, and this line attains it.

Caption claims about cages, depths, approach squares, attacked squares, king-cover squares, "only one reply", and listed alternative White moves were checked on the positions in the games. The lists that present themselves as the permitted set match the program, including:

- Game 1 move 1 permits exactly `c2c1`, `c2a2` and `c2h2` (Rc1, Ra2, Rh2). Move 2 permits exactly Ra1 and Rh1.
- Game 2 is the same list with rank and file exchanged, and the whole main line and the move-5 variation are that exchange of Game 1, move for move.
- `rank.pgn` move 1 permits exactly Rc8, Ra5 and Rh5. `file.pgn` move 1 permits exactly Rh3, Re1 and Re8.
- "Black has only ...Ka2", "Black has only ...Ka3", "Black can only reply ...Ka5" and the other single-reply sentences match the legal-move list.
- Depth sentences match the cage before the move, or the cage after the reply they name. After 5...Kc6 in Game 1 the rank cage has depth four. After 5...Ka4 it is gone. Ka8 and Kb8 after Rd7+ in `both-checks.pgn` both leave depth two; Ka6 removes the cage.
- "Our king c1 covers b1 and b2", "our king c3 covers b2, b3 and b4" and "b4, b5 and b6" are squares that king attacks in the mating positions.
- The positions named under "Positions to compare" match the rules: Kc4/Rd1/Ka6 permits Rb1 and Rd5; Ke3/Rc5/Ka7 permits Rc6 (2.R1) and Rb5 (2.F1); Kb1/Rh1/Kd2 permits Rc1; Kc5/Rb6/Ka7 in rank play permits Rh6 under 2.R3 while the king attacks the rook; Ka3/Rb8/Ka1 is phase 0 and plays Rc8, then Rc7, then Rc1 mate.

On every reached board where 2.R4 or 2.F4 is permitted, an edge check is mate, and every legal reply to an interior check moves into a smaller cage on the same axis. On every reached board, a 2.R5 or 2.F5 check (the move that asks for a reply) is not itself mate. Those two general sentences in the introduction hold for the positions the method reaches.

All 43 diagrams in `companion/images/` were read from the SVG markup: the ASCII board in `<desc>`, piece positions, pale rectangles (`#c0d7d2`, `#e3eeeb`), green rings, orange arrows and blue `data-uci` arrows. The ASCII board matches the piece coordinates in every file. Where a half cage exists, the pale squares are exactly that cage (every square from the rook's line through Black's edge). Rings sit on the king approach square. Orange arrows run from the moving White piece to the annotated destination. Blue arrows are the illustrated Black reply. Mating diagrams that carry pale squares mark the mating line except the black king's square (`complete-rank-15`, `complete-file-15`, `overview-3`). Four mating diagrams leave that line unmarked (`trap-03`, `phase-zero-file-03`, and both variation mates). The introduction says pale squares show the mating line where marked, so an unmarked mate is consistent with that sentence.

`overview-1` is Kc3/Ra4/Kb6 after 3...Kb6, a depth-five cage. `overview-3` is Kf6/Rb8/Kf8, the move-15 mate.

### Wrong or misleading

1. Game: the introduction, not a single move. Quotation: "Black’s king is highlighted in orange." Correction: the black king is drawn in black (`#000`). The only orange in the SVGs is `#bc6525`, and it is the White move arrow. `overview-1`, `overview-3`, the mating diagrams and several other files contain no orange mark at all.

2. Game 1, the overview table, picture `overview-2`. Quotation: "Refusal leads to mate on move 7. Retreat leaves a depth-four cage and a longer game." The picture is Kc3, Rh5, Kc6, with 32 pale squares, which is the position after 5...Kc6, a depth-four cage. Both sentences are true of the game. The picture is the retreat checkpoint. Prediction: a reader can take the pictured cage for the move-7 mate, because that sentence comes first and the cell is titled "The early mate trap".

3. `corner.pgn`, move 2, and the longest-defence caption. Quotations: "After Black replies, choose an available playing direction and keep it." and "after Black's reply, choose and keep file play." After 2.Rc8 in the corner game, every legal reply leaves only a file cage, so the direction is file play. After 2.Rb1 in the longest game, every legal reply leaves only a file cage of depth seven. The selection rules fix the direction. Prediction: "choose" and "available" read as a free choice between rank and file.

Checked completely: all PGN variations; the quantitative caption claims listed above; all diagram boards, arrows, pale squares and rings via the SVG markup.

Checked in part: prose that repeats a PGN comment was checked through the PGN. The introduction's general sentences about opposition checks and mate-trap checks were checked on every reached position where that rule produces the move, which is the play the method permits, and on the illustrated positions one by one.

Could not check: a printable PDF (none is in the folder); the `Source` and `SourceCommit` headers against another program (that program was not used); how the diagrams look in a raster viewer beyond the coordinates and colours in the SVG.

## Coverage

The companion shows the whole method in outline.

- Phase 0, both manoeuvres, including 0.2 while a file cage already exists (`trap-rank.pgn`).
- Phase 1: 1.1, 1.2, 1.3 and 1.4, the last in `corner.pgn` from a rook already on h1.
- All seven rank rules in Game 1, and all seven file rules in Game 2, which is the rank/file exchange of Game 1.
- Both replies to a mate-trap check: retreat keeps a smaller cage; refusal plays the two waiting-and-mate steps. Shown for rank and for file, in the complete games and in the short refusal and retreat games.
- An interior opposition check that does not mate (`interior-check.pgn`) and an edge opposition mate.
- King approach by a diagonal step, by an orthogonal step, and with the king already on the square so that 2.R7 or 2.F7 waits.
- Skipping phase 1 when a cage already exists (`both-checks.pgn`).
- The longest defence, 37 White moves, from Ka1, Rc1, Kb3, with the rule of each White move.

Main gaps, most important first.

1. Tied choices are named and not played. The text says Kc4/Rd1/Ka6 allows Rb1 or Rd5, and Ke3/Rc5/Ka7 allows Rc6 or Rb5, and the games that have several 1.2 or 1.3 moves follow only one. A reader never sees the other branch reach mate. From `8/8/k7/8/2K5/8/8/3R4 w - - 0 1`, one permitted line is `d1b1:1.1 a6a5 b1b2:2.F7 a5a4 b2a2:2.F4` mate, and another is `d1d5:1.1 a6b6 d5d6:2.R5 b6a5 d6h6:2.R5 a5a4 h6a6:2.R5` mate. From `8/k7/8/2R5/8/4K3/8/8 w - - 0 1`, rank play is `c5c6:2.R1 a7b7 c6h6:2.R3 b7a7 e3d4:2.R6 a7b7 d4c5:2.R6 b7a7 h6h7:2.R5 a7a6 h7g7:2.R5 a6a5 g7a7:2.R5` mate, and file play is `c5b5:2.F1 a7a6 b5b1:2.F3 a6a5 e3d4:2.F6 a5a4 d4c5:2.F6 a4a3 c5c4:2.F6 a3a2 b1b8:2.F3 a2a1 c4c3:2.F6 a1a2 b8b7:2.F7 a2a1 c3c2:2.F6 a1a2 b7a7:2.F4` mate. From Game 1's start, Ra2 in place of Rc1 mates as well: `c2a2:1.2 c5b5 a2a1:1.3 b5c5 a1a4:1.1 c5b5 a4h4:2.R3 b5a5 h4h5:2.R5 a5a4 h5g5:2.R5 a4a3 g5a5:2.R5` mate. Black's replies in these lines are one legal reply at each turn.

2. The reversed phase-0 waiting step is one sentence and has no diagram or PGN. Quotation: "With Ka3/Rb8 against Ka1, 1.Rc8 Kb1 puts the rook on rank 8. Its waiting step goes back one square to c7." That line is phase 0 and mates: from `1R6/8/8/8/8/K7/8/k7 w - - 0 1`, `b8c8:0.1 a1b1 c8c7:0.1 b1a1 c7c1:0.1` mate. The three diagrams that do exist go forward (Rc6, Rc7, Rc1) because the rook starts on rank 6.

3. Stalemate is named and not shown. The event titles "0.1 stalemate prevention" and "0.2 stalemate prevention first, although a file cage exists" do not include a move that stalemates, and no diagram shows Black with no legal move. From `8/8/8/8/8/8/1R6/k1K5 w - - 0 1` (Kc1, Rb2, Ka1) Black has no legal move and is not in check. Kc2 leaves that true, so it is stalemate. The method plays `b2b3:0.2 a1a2 b3c3:0.2 a2a1 c3a3:0.2` mate. The same "no legal move" fact holds at the start of `trap.pgn` (Ka3, Rb6, Ka1) before Rc6.

4. Two special squares are correct in the text and have no diagram or game. Kb1/Rh1/Kd2, `8/8/8/8/8/8/3k4/1K5R w - - 0 1`, plays `h1c1:1.1` because the king guards c1, then one permitted file line is `h1c1:1.1 d2e2 c1c8:2.F2 e2d1 c8d8:2.F4 d1e1 b1c2:2.F6 e1f1 d8e8:2.F1 f1g1 e8f8:2.F1 g1h1 f8g8:2.F1 h1h2 c2d3:2.F6 h2h1 d3e2:2.F6 h1h2 e2f3:2.F6 h2h1 f3f2:2.F6 h1h2 g8h8:2.F4` mate. Kc5/Rb6/Ka7 in rank play plays Rh6 under 2.R3 while the king attacks the rook. The companion states that fact in one sentence.

What is shown in enough detail to leave off this list: both outcomes of the mate-trap check; the edge and the interior opposition check; the change from phase 1 into phase 2; phase 0 taking priority over a cage; and one maximum-length defence. Other legal replies to an opposition check are not given their own games. In the illustrated positions every such reply shrinks the cage, and the captions for the short retreat games name the other replies. That is thinner than a second game, and it is enough to see that those replies do not change the plan.

## Explanation

Captions that can teach a general conclusion the play does not support:

- The two event titles that call phase 0 "stalemate prevention", and the companion link "0.2 stalemate prevention first, although a file cage exists". The method's explanation of the same position is that phase zero takes priority even when a half cage already exists, and that the rook mates in three moves while the king stays in place. In `trap-rank.pgn` (Kc1, Rb2, Ka1) Black has no move. Kc2 would stalemate. If phase 0 is set aside and file play is applied anyway, the first rule that supplies a move is 2.F3, Rb8, which also gives Black a move. Phase 0 is played because its entry condition holds. Prediction: a reader can conclude that the file-cage plan would stalemate here, and that phase 0 exists to prevent that.

- `interior-check.pgn`, move 1. Quotation: "Continue with 2.R1 after the reply." The next White move in the game is Kd6 under 2.R6, and the next caption says "No earlier rule applies." The instruction uses the same words for a referral: resume at 2.R1 and take the first later rule that supplies a move. Prediction: a reader can conclude that the move after an interior check is itself a tightening move under 2.R1.

The overview-2 pairing in the correctness section is a picture matched to the wrong sentence of a true pair. It does not by itself mis-state how a rule works.

Where the companion and the method document describe the same thing, they agree on these points, and the implementation follows the instructions: phase 0 before a cage; 1.1 may take either cage even when the depths differ; a guarded square is allowed for 1.1 and refused for 1.2; 2.R3 and 2.F3 move the rook even when the king guards it; the king approach square; the trap's reply test (cage remains, resume at 2.R1 or 2.F1; otherwise the two-move mate). The preparation line in the method, 1.Rc8 Kc1 2.Rh8 Kd2 3.Rh3 from Kc4/Rc5/Kb2, is permitted, with rules 1.2, 1.3 and 1.1, and it is the start of `rank.pgn`.

They label manoeuvre steps differently. The method numbers the steps inside 0.1, 0.2, 2.R5 and 2.F5. The companion prints `0.1(1)` and `2.R5(1)`, and it defines that notation. The moves are the same steps.

Proposed wording, as a prediction about readers:

- For the event titles: "Phase zero applies first, even though a file cage already exists. Black has no move; Kc2 would stalemate. The instructed moves are Rb3, Rc3, Ra3 mate."
- For the interior check: "After the reply, resume at 2.R1. In this position 2.R1 through 2.R5 supply no move, so 2.R6 plays Kd6."
