# Sample games

Five games from chosen starts. They are here to exercise phase changes, edges and corners, tied choices, a stalemate shape, and a long defence. They are not a claim about every position.

Run them with:

```bash
python3 krk_half.py games
```

One position:

```bash
python3 krk_half.py play --fen "<FEN>" --black central --white alpha
python3 krk_half.py decide --fen "<FEN>" --mode from:2.R1
```

White's moves are the method moves. When several candidates exist, the transcript names every one and then plays one so the game can continue. Policy `alpha` plays the least UCI move, then the least rule id, then direction. That policy is not a method rule.

Black in Games 1–4 uses policy `central`. Among legal replies it prefers, in order: capturing the rook, a more central king square (distance to the nearest edge, larger is more central), a larger distance from the White king, a larger sum of rank-cage and file-cage depths, and then the greatest UCI string. Where only one reply is legal, the policy has nothing to choose. Game 5's replies were chosen by hand; the note on that game says why.

Other checked lines (both directions from a two-cage start, a depth tie, a depth difference, and a 2.R2 start) are summarized in `reading.md`. They are not extra games in this file.

## Game 1. Phase zero beside a corner stalemate

Start FEN: `k7/1R6/K7/8/8/8/8/8 w - - 0 1`

White Ka6, Black Ka8, rook b7. Black is in the corner and the kings are in file opposition. The rook is on the neighbouring file, so phase zero applies even though a rank cage of depth 2 also exists. It is White to move. If it were Black to move, Black would have no legal move and would not be in check: a7 and b7 are unavailable and b8 is attacked by the rook. The phase is the instruction's stalemate manoeuvre for this shape. Black's two replies are the only legal moves. Result: checkmate in 3 White moves. The mate is the mate named by 0.1 step 3.

### Move 1 — Rc7

- FEN before: `k7/1R6/K7/8/8/8/8/8 w - - 0 1`
- Remembered state: `mode=start`
- Candidates: Rc7 only (0.1 step 1)
- Played: Rc7, rule 0.1 step 1
- State after: `mode=p0:0.1:2, phase=0`
- Black: Kb8, the only legal reply

### Move 2 — Rc6

- FEN before: `1k6/2R5/K7/8/8/8/8/8 w - - 2 2`
- Remembered state: `mode=p0:0.1:2, phase=0`
- Candidates: Rc6 only (0.1 step 2)
- Played: Rc6, rule 0.1 step 2
- State after: `mode=p0:0.1:3, phase=0`
- Black: Ka8, the only legal reply

### Move 3 — Rc8#

- FEN before: `k7/8/K1R5/8/8/8/8/8 w - - 4 3`
- Remembered state: `mode=p0:0.1:3, phase=0`
- Candidates: Rc8# only (0.1 step 3)
- Played: Rc8#, rule 0.1 step 3
- State after: `mode=claimed-end:0.1, phase=0`
- Stop: checkmate. The step says mate, and the position is mate.

## Game 2. Phase zero, and the step that would leave the board

Start FEN: `5K1k/R7/8/8/8/8/8/8 w - - 0 1`

White Kf8, Black Kh8, rook a7. Black is in the corner, the kings share rank 8 with one square between them, and the rook is on the neighbouring rank. This is rule 0.2. There is no half cage: both kings are on the same side of the a-file and on the same side of rank 7. Result: checkmate in 3 White moves.

After Kh7, the rook is on a6. One square farther from the h-file would leave the board, so step 2 uses the written alternative and moves the other way, to b6.

### Move 1 — Ra6

- FEN before: `5K1k/R7/8/8/8/8/8/8 w - - 0 1`
- Remembered state: `mode=start`
- Candidates: Ra6 only (0.2 step 1)
- Played: Ra6, rule 0.2 step 1
- State after: `mode=p0:0.2:2, phase=0`
- Black: Kh7, the only legal reply

### Move 2 — Rb6

- FEN before: `5K2/7k/R7/8/8/8/8/8 w - - 2 2`
- Remembered state: `mode=p0:0.2:2, phase=0`
- Candidates: Rb6 only (0.2 step 2)
- Played: Rb6, rule 0.2 step 2
- State after: `mode=p0:0.2:3, phase=0`
- Black: Kh8, the only legal reply

### Move 3 — Rh6#

- FEN before: `5K1k/8/1R6/8/8/8/8/8 w - - 4 3`
- Remembered state: `mode=p0:0.2:3, phase=0`
- Candidates: Rh6# only (0.2 step 3)
- Played: Rh6#, rule 0.2 step 3
- State after: `mode=claimed-end:0.2, phase=0`
- Stop: checkmate. The step says mate, and the position is mate.

## Game 3. Three edge squares, then a corner, then rank play

Start FEN: `8/8/8/8/2R1K1k1/8/8/8 w - - 0 1`

White Ke4, Black Kg4, rook c4. Phase zero does not apply. There is no half cage: the kings share the rook's rank, so they are not on opposite sides of it, and both stand on the same side of the c-file. Rule 1.1 cannot put the rook on the file between the kings, because the kings block that rank. The rook is not on a king-free edge line. Rule 1.2 returns three moves. Alpha plays Ra4 because `c4a4` is the least UCI. Result: checkmate in 10 White moves. The final Ra8# is the rank-8 mate named by 2.R4.

### Move 1 — Ra4

- FEN before: `8/8/8/8/2R1K1k1/8/8/8 w - - 0 1`
- Remembered state: `mode=start`
- Candidates, all rule 1.2, state after `mode=resume:1.1, phase=1`:
  - Rc8
  - Ra4
  - Rc1
- Played: Ra4, rule 1.2
- Black: Kg5. Policy central selects Kg5 from Kh5, Kg5, Kh4, Kh3, Kg3.

### Move 2 — Ra1

- FEN before: `8/8/8/6k1/R3K3/8/8/8 w - - 2 2`
- Remembered state: `mode=resume:1.1, phase=1`
- The rook is now on the king-free a-file, so 1.2 does not apply. Rule 1.1 still supplies no cage. Candidates, both rule 1.3, state after `mode=resume:1.1, phase=1`:
  - Ra8
  - Ra1
- Played: Ra1, rule 1.3. Alpha prefers `a4a1` to `a4a8`.
- Black: Kf6. Policy central selects Kf6 from Kh6, Kg6, Kf6, Kh5, Kh4, Kg4.

### Move 3 — Ra5

- FEN before: `8/8/5k2/8/4K3/8/8/R7 w - - 4 3`
- Remembered state: `mode=resume:1.1, phase=1`
- Candidates: Ra5 only (1.1, smallest rank cage depth 4)
- Played: Ra5, rule 1.1
- State after: `mode=enter:2, phase=1`
- Black: Ke6. Policy central selects Ke6 from Kg7, Kf7, Ke7, Kg6, Ke6.

### Move 4 — Ra6+

- FEN before: `8/8/4k3/R7/4K3/8/8/8 w - - 6 4`
- Remembered state: `mode=enter:2, phase=1`
- Candidates: Ra6+ only (2.R4, check not on rank 1 or 8; only a rank cage exists, so the direction becomes rank)
- Played: Ra6+, rule 2.R4
- State after: `mode=from:2.R1, phase=2, direction=rank`
- Black: Kf7. Policy central selects Kf7 from Kf7, Ke7, Kd7.

### Move 5 — Ke5

- FEN before: `8/5k2/R7/8/4K3/8/8/8 w - - 8 5`
- Remembered state: `mode=from:2.R1, phase=2, direction=rank`
- Candidates: Ke5 only (2.R6, toward the approach square e5)
- Played: Ke5, rule 2.R6
- State after: `mode=from:2.R1, phase=2, direction=rank`
- Black: Kg7. Policy central selects Kg7 from Kg8, Kf8, Ke8, Kg7, Ke7.

### Move 6 — Kf5

- FEN before: `8/6k1/R7/4K3/8/8/8/8 w - - 10 6`
- Remembered state: `mode=from:2.R1, phase=2, direction=rank`
- Candidates: Kf5 only (2.R6, toward f5)
- Played: Kf5, rule 2.R6
- State after: `mode=from:2.R1, phase=2, direction=rank`
- Black: Kf7. Policy central selects Kf7 from Kh8, Kg8, Kf8, Kh7, Kf7.

### Move 7 — Ra7+

- FEN before: `8/5k2/R7/5K2/8/8/8/8 w - - 12 7`
- Remembered state: `mode=from:2.R1, phase=2, direction=rank`
- Candidates: Ra7+ only (2.R4, check not on the outer rank)
- Played: Ra7+, rule 2.R4
- State after: `mode=from:2.R1, phase=2, direction=rank`
- Black: Kg8. Policy central selects Kg8 from Kg8, Kf8, Ke8.

### Move 8 — Kf6

- FEN before: `6k1/R7/8/5K2/8/8/8/8 w - - 14 8`
- Remembered state: `mode=from:2.R1, phase=2, direction=rank`
- Candidates: Kf6 only (2.R6, toward f6)
- Played: Kf6, rule 2.R6
- State after: `mode=from:2.R1, phase=2, direction=rank`
- Black: Kh8. Policy central selects Kh8 from Kh8, Kf8.

### Move 9 — Kg6

- FEN before: `7k/R7/5K2/8/8/8/8/8 w - - 16 9`
- Remembered state: `mode=from:2.R1, phase=2, direction=rank`
- Candidates: Kg6 only (2.R6, toward g6)
- Played: Kg6, rule 2.R6
- State after: `mode=from:2.R1, phase=2, direction=rank`
- Black: Kg8, the only legal reply

### Move 10 — Ra8#

- FEN before: `6k1/R7/6K1/8/8/8/8/8 w - - 18 10`
- Remembered state: `mode=from:2.R1, phase=2, direction=rank`
- Candidates: Ra8# only (2.R4, edge check claimed to be mate)
- Played: Ra8#, rule 2.R4
- State after: `mode=claimed-end:2.R4, phase=2, direction=rank`
- Stop: checkmate. The rank-8 sentence says mate, and the position is mate.

## Game 4. Long defence from a corner rook

Start FEN: `8/8/8/8/8/8/8/R1K1k3 w - - 0 1`

White Kc1, Black Ke1, rook a1. No half cage. The file between the kings is the d-file, and the White king blocks the rook's path along rank 1, so 1.1 cannot build it. Rank 1 is not king-free. The a-file is king-free, so 1.2 does not apply. The rook is already in a corner, so 1.3 does not apply. Rule 1.4 has one square, Ra8. Black's central policy then keeps to the centre side of the board for a long file-play defence. Result: checkmate in 15 White moves. The line uses a corner, the h-file mate, rule 2.F3, and rule 2.F7.

### Move 1 — Ra8

- FEN before: `8/8/8/8/8/8/8/R1K1k3 w - - 0 1`
- Remembered state: `mode=start`
- Candidates: Ra8 only (1.4)
- Played: Ra8, rule 1.4
- State after: `mode=resume:1.1, phase=1`
- Black: Kf2. Policy central selects Kf2 from Kf2, Ke2, Kf1.

### Move 2 — Re8

- FEN before: `R7/8/8/8/8/8/5k2/2K5 w - - 2 2`
- Remembered state: `mode=resume:1.1, phase=1`
- Candidates: Re8 only (1.1, smallest file cage depth 4)
- Played: Re8, rule 1.1
- State after: `mode=enter:2, phase=1`
- Black: Kf3. Policy central selects Kf3 from Kg3, Kf3, Kg2, Kg1, Kf1.

### Move 3 — Kd2

- FEN before: `4R3/8/8/8/8/5k2/8/2K5 w - - 4 3`
- Remembered state: `mode=enter:2, phase=1`
- Candidates: Kd2 only (2.F6, toward d4; only a file cage exists)
- Played: Kd2, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kf4. Policy central selects Kf4 from Kg4, Kf4, Kg3, Kg2, Kf2.

### Move 4 — Kd3

- FEN before: `4R3/8/8/8/5k2/8/3K4/8 w - - 6 4`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Kd3 only (2.F6, toward d5)
- Played: Kd3, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kf5. Policy central selects Kf5 from Kg5, Kf5, Kg4, Kg3, Kf3.

### Move 5 — Kd4

- FEN before: `4R3/8/8/5k2/8/3K4/8/8 w - - 8 5`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Kd4 only (2.F6, toward d4)
- Played: Kd4, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kf6. Policy central selects Kf6 from Kg6, Kf6, Kg5, Kg4, Kf4.

### Move 6 — Kd5

- FEN before: `4R3/8/5k2/8/3K4/8/8/8 w - - 10 6`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Kd5 only (2.F6, toward d5)
- Played: Kd5, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kf5. Policy central selects Kf5 from Kg7, Kf7, Kg6, Kg5, Kf5.

### Move 7 — Rf8+

- FEN before: `4R3/8/8/3K1k2/8/8/8/8 w - - 12 7`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Rf8+ only (2.F4, check not on the a- or h-file)
- Played: Rf8+, rule 2.F4
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kg6. Policy central selects Kg6 from Kg6, Kg5, Kg4.

### Move 8 — Ke5

- FEN before: `5R2/8/6k1/3K4/8/8/8/8 w - - 14 8`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Ke5 only (2.F6, toward e5)
- Played: Ke5, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kg7. Policy central selects Kg7 from Kh7, Kg7, Kh6, Kh5, Kg5.

### Move 9 — Rf1

- FEN before: `5R2/6k1/8/4K3/8/8/8/8 w - - 16 9`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Black on g7 attacks the rook on f8, so 2.F3 applies. The guard sentence says the White king's protection does not matter. The edge rank farthest from rank 7 is rank 1.
- Candidates: Rf1 only (2.F3)
- Played: Rf1, rule 2.F3
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kg6. Policy central selects Kg6 from Kh8, Kg8, Kh7, Kh6, Kg6.

### Move 10 — Rf2

- FEN before: `8/8/6k1/4K3/8/8/8/5R2 w - - 18 10`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- The file-play approach square is e5. The White king is already on e5, so 2.F6 does not apply. The waiting rule does.
- Candidates: Rf2 only (2.F7)
- Played: Rf2, rule 2.F7
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kg7. Policy central selects Kg7 from Kh7, Kg7, Kh6, Kh5, Kg5.

### Move 11 — Ke6

- FEN before: `8/6k1/8/4K3/8/8/5R2/8 w - - 20 11`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Ke6 only (2.F6, toward e6)
- Played: Ke6, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kg6. Policy central selects Kg6 from Kh8, Kg8, Kh7, Kh6, Kg6.

### Move 12 — Rg2+

- FEN before: `8/8/4K1k1/8/8/8/5R2/8 w - - 22 12`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Rg2+ only (2.F4, check not on the outer file)
- Played: Rg2+, rule 2.F4
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kh7. Policy central selects Kh7 from Kh7, Kh6, Kh5.

### Move 13 — Kf6

- FEN before: `8/7k/4K3/8/8/8/6R1/8 w - - 24 13`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Kf6 only (2.F6, toward f6)
- Played: Kf6, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kh8. Policy central selects Kh8 from Kh8, Kh6.

### Move 14 — Kf7

- FEN before: `7k/8/5K2/8/8/8/6R1/8 w - - 26 14`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Kf7 only (2.F6, toward f7)
- Played: Kf7, rule 2.F6
- State after: `mode=from:2.F1, phase=2, direction=file`
- Black: Kh7, the only legal reply

### Move 15 — Rh2#

- FEN before: `8/5K1k/8/8/8/8/6R1/8 w - - 28 15`
- Remembered state: `mode=from:2.F1, phase=2, direction=file`
- Candidates: Rh2# only (2.F4, edge check claimed to be mate)
- Played: Rh2#, rule 2.F4
- State after: `mode=claimed-end:2.F4, phase=2, direction=file`
- Stop: checkmate on the h-file. The rule says that check is mate, and the position is mate.

## Game 5. The mate trap after Black leaves the cage

Start FEN: `8/8/8/8/8/k7/2R5/2K5 w - - 0 1`

White Kc1, Black Ka3, rook c2. A rank cage already exists, depth 7 under the edge count, so phase two starts in rank play. The trap conditions hold, and the only candidate is Rc3+.

Black's legal replies are Kb4, Ka4, and Ka2. Policy `central` would play Kb4. Policy `corner` would play Ka4. Both of those keep a rank cage: Kb4 continues at 2.R3 with Rh3, and Ka4 continues at 2.R6 with Kb2. Ka2 was chosen by hand so the written branch that loses the rank cage would be the one on the page. Ka1, after the waiting move, is the only legal reply. Result: checkmate in 3 White moves. The mate is step 2 of the 2.R5 manoeuvre, not the first check.

Replay this branch with:

```bash
python3 krk_half.py play --fen "8/8/8/8/8/k7/2R5/2K5 w - - 0 1" --black-moves Ka2,Ka1
```

### Move 1 — Rc3+

- FEN before: `8/8/8/8/8/k7/2R5/2K5 w - - 0 1`
- Remembered state: `mode=start`
- Candidates: Rc3+ only (2.R5, mate-trap check; direction rank because only a rank cage exists)
- Played: Rc3+, rule 2.R5
- State after: `mode=cond:2.R5, phase=2, direction=rank`
- Black: Ka2, chosen by hand from Kb4, Ka4, and Ka2. This is the reply that leaves no rank cage.

### Move 2 — Rh3

- FEN before: `8/8/8/8/8/2R5/k7/2K5 w - - 2 2`
- Remembered state: `mode=cond:2.R5, phase=2, direction=rank`
- The rank cage is gone, so the manoeuvre starts. The edge file farthest from the a-file is the h-file.
- Candidates: Rh3 only (2.R5 step 1)
- Played: Rh3, rule 2.R5 step 1
- State after: `mode=man:2.R5:2, phase=2, direction=rank`
- Black: Ka1, the only legal reply. The script named that move.

### Move 3 — Ra3#

- FEN before: `8/8/8/8/8/7R/8/k1K5 w - - 4 3`
- Remembered state: `mode=man:2.R5:2, phase=2, direction=rank`
- Candidates: Ra3# only (2.R5 step 2)
- Played: Ra3#, rule 2.R5 step 2
- State after: `mode=claimed-end:2.R5 step 2, phase=2, direction=rank`
- Stop: checkmate. The manoeuvre says mate, and the position is mate.
