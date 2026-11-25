# Demonstration games

Five games from chosen starts. Each White move lists the FEN before it, the remembered state, the selecting rule, and the move. Tied candidates are listed in full. Unique candidates are named.

These games exercise a phase-1 build, a shrink, phase 3, a long walk to the support square, an invalid cage with the black king already in a corner, a three-way edge tie played both ways, and the waiting-king choice. They are not a sample of all KQK positions. All five ended in checkmate under rules that authorize it. No stalemate occurred. Rules 1.3, 3.1, and 3.3 were not selected in these five games.

The interpreter recomputes cages from the position. The remembered state is only the continuation.

## How the moves were chosen

White's tie-break is a demonstration device. It is not a rule of the method. `first` plays the smallest UCI among the candidates the rule returned. `last` plays the largest UCI. Every tied candidate is still a permitted move.

Black's replies use the policy called `stay`:

- If a legal reply keeps a valid quarter cage, play the one that maximizes the black king's distance from that cage's corner, then centrality (distance from the edge, then distance from the white king), then the smallest UCI.
- Otherwise play the central reply: maximize distance from the edge, then distance from the white king, then the smallest UCI.

A sixth, shorter line of game 5's start uses central replies instead, so that Black steps into the corner and 2.1 mates. It is recorded after game 5. It is the same start under a different Black policy, not an extra required game.

The halfmove clock starts at 0, as the instructions assume.

## Game 1 — phases under a black king that stays in the cage when it can

Start: `8/8/8/4k3/8/8/8/4K2Q w - - 0 1`. White king e1, queen h1, black king e5. No quarter cage. White tie-break: smallest UCI. Black: stay.

Line: 1. Qf3 Kd4 2. Qe2 Kc3 3. Qd1 Kb2 4. Qd3 Kc1 5. Ke2 Kb2 6. Qc4 Ka3 7. Qb5 Ka2 8. Qb4 Ka1 9. Kd2 Ka2 10. Kc2 Ka1 11. Qb2#.

Checkmate in 11 White moves. Final FEN: `8/8/8/8/8/8/1QK5/k7 b - - 21 11`.

### White move 1

FEN: `8/8/8/4k3/8/8/8/4K2Q w - - 0 1`

Remembered state: enter phase 1 (check its entry, then later phases).

Derived: no quarter cage. The queen is in a corner, so 1.2's condition is false.

Selecting rule: **1.1**, five candidates, all continuing "if this move produces mate, finished; otherwise enter phase 2." Cage sizes after the move:

- Qh4 (`h1h4`), size 40
- Qh3 (`h1h3`), size 48
- Qf3 (`h1f3`), size 36
- Qh2+ (`h1h2`), size 56
- Qg2 (`h1g2`), size 49

Played: **Qf3** (`h1f3`). Smallest UCI. That move also builds the smallest of these five cages. The rule does not ask for the smallest size. Game 3 is the case where smallest UCI is not the smallest cage.

Exit check: after Black, a valid quarter cage is present. Phase 1's exit holds.

Black played: Kd4.

### White move 2

FEN: `8/8/8/8/3k4/5Q2/8/4K3 w - - 2 2`

Remembered state: enter phase 2.

Derived: valid quarter cage, corner a8, size 36.

Selecting rule: **2.1**. The only smaller safe size is 35.

Played: **Qe2** (`f3e2`). Continuation: if this move produces mate, finished; otherwise enter phase 3.

Exit check: after Black, a valid cage of size 35 is present, smaller than 36. Phase 2's exit holds.

Black played: Kc3.

### White move 3

FEN: `8/8/8/8/8/2k5/4Q3/4K3 w - - 4 3`

Remembered state: enter phase 3.

Derived: valid cage, corner a8, size 35. Queen at knight distance. Not a target.

Rules checked: 3.1, 3.2, 3.3, and 3.4 do not apply. Selecting rule: **3.5**.

Played: **Qd1** (`e2d1`). Continuation: continue at 3.1. The move does not create a target cage.

Black played: Kb2.

### White move 4

FEN: `8/8/8/8/8/8/1k6/3QK3 w - - 6 4`

Remembered state: continue at rule 3.1 (phase entry is not rechecked).

Derived: valid cage, corner a8, size 32. Queen on d1, an edge rank, at knight distance. Black's king is not in a corner, so 3.1 does not apply.

Selecting rule: **3.2**.

Played: **Qd3** (`d1d3`). Continuation: continue at 3.1.

Black played: Kc1.

### White move 5

FEN: `8/8/8/8/8/3Q4/8/2k1K3 w - - 8 5`

Remembered state: continue at rule 3.1.

Derived: valid cage, corner a1, size 12. Queen at knight distance, not on an edge rank or edge file. Rules 3.1 through 3.5 do not apply.

Selecting rule: **3.6**, three candidates, each continuing at 3.1:

- Kf2 (`e1f2`)
- Ke2 (`e1e2`)
- Kf1 (`e1f1`)

Played: **Ke2** (`e1e2`). Smallest UCI.

Black played: Kb2.

### White move 6

FEN: `8/8/8/8/8/3Q4/1k2K3/8 w - - 10 6`

Remembered state: continue at rule 3.1.

Derived: valid cage, corner a1, size 12. Queen at knight distance.

Selecting rule: **3.5**.

Played: **Qc4** (`d3c4`). Continuation: continue at 3.1.

Black played: Ka3.

### White move 7

FEN: `8/8/8/8/2Q5/k7/4K3/8 w - - 12 7`

Remembered state: continue at rule 3.1.

Derived: valid cage, corner a1, size 12. Queen at knight distance.

Selecting rule: **3.5**.

Played: **Qb5** (`c4b5`). Continuation: continue at 3.1.

Black played: Ka2.

### White move 8

FEN: `8/8/8/1Q6/8/8/k3K3/8 w - - 14 8`

Remembered state: continue at rule 3.1.

Derived: valid one-file cage, corner a1, size 10. Queen not at knight distance.

Selecting rule: **3.4**.

Played: **Qb4** (`b5b4`). After this move the queen stands on b4, a lock square of a1. Continuation: continue at 4.1.

Exit check: after Black, the target cage is present. Phase 3's exit holds.

Black played: Ka1.

### White move 9

FEN: `8/8/8/8/1Q6/8/4K3/k7 w - - 16 9`

Remembered state: continue at rule 4.1.

Derived: target cage, corner a1, size 8, one-file, support c2, mating square b2.

Selecting rule: **4.1**, one candidate.

Played: **Kd2** (`e2d2`). Continuation: continue at 4.1.

Black played: Ka2.

### White move 10

FEN: `8/8/8/8/1Q6/8/k2K4/8 w - - 18 10`

Remembered state: continue at rule 4.1.

Derived: the same target cage. Queen now at knight distance from the black king. The continuation stays at 4.1 and does not reopen phase 3.

Selecting rule: **4.1**, one candidate.

Played: **Kc2** (`d2c2`). The white king arrives on the support square. Continuation: continue at 4.1.

Black played: Ka1.

### White move 11

FEN: `8/8/8/8/1Q6/8/2K5/k7 w - - 20 11`

Remembered state: continue at rule 4.1.

Derived: the same target cage. The white king is on c2, so 4.1's condition is false.

Selecting rule: **4.2**.

Played: **Qb2#** (`b4b2`). The rule says "This is mate." The position is checkmate, so finishing here is authorized. There is no Black reply.

## Game 2 — the target cage is already present, and the white king starts on g1

Start: `k7/3Q4/8/8/8/8/8/6K1 w - - 0 1`. Queen d7, black king a8, white king g1. Target cage, corner a8, size 8, one-rank, support b6, mating square b7. White tie-break: smallest UCI. Black: stay.

The only smaller valid cage of corner a8 is queen b7. That square is next to the black king on a8, and g1 does not guard it, so phase 2's entry fails. Phase 3's entry fails because the target is present. The fresh scan selects 4.1.

Line: 1. Kf2 Kb8 2. Ke3 Ka8 3. Kd4 Kb8 4. Kc5 Ka8 5. Kb6 Kb8 6. Qb7#.

Checkmate in 6 White moves. Final FEN: `1k6/1Q6/1K6/8/8/8/8/8 b - - 11 6`.

From a8, Black's only legal move is Kb8. From b8, the stay policy returns to a8. The white king walks g1–f2–e3–d4–c5–b6, one 4.1 step each time, and each candidate set has one move. Every 4.1 continuation is "continue at 4.1." The phase entry is not rechecked, including after the king reaches b6, where a fresh scan would have been able to shrink by 2.1 `Qb7`. Rule 4.2 plays that same queen move.

### White move 1

FEN: `k7/3Q4/8/8/8/8/8/6K1 w - - 0 1`

Remembered state: enter phase 1, which fails forward into phase 4 as described above.

Played: **Kf2** (`g1f2`), rule **4.1**.

Black played: Kb8.

### White move 2

FEN: `1k6/3Q4/8/8/8/8/5K2/8 w - - 2 2`

Remembered state: continue at rule 4.1.

Played: **Ke3** (`f2e3`), rule **4.1**.

Black played: Ka8.

### White move 3

FEN: `k7/3Q4/8/8/8/4K3/8/8 w - - 4 3`

Remembered state: continue at rule 4.1.

Played: **Kd4** (`e3d4`), rule **4.1**.

Black played: Kb8.

### White move 4

FEN: `1k6/3Q4/8/8/3K4/8/8/8 w - - 6 4`

Remembered state: continue at rule 4.1.

Played: **Kc5** (`d4c5`), rule **4.1**.

Black played: Ka8.

### White move 5

FEN: `k7/3Q4/8/2K5/8/8/8/8 w - - 8 5`

Remembered state: continue at rule 4.1.

Played: **Kb6** (`c5b6`), rule **4.1**. The king arrives on the support square.

Black played: Kb8.

### White move 6

FEN: `1k6/3Q4/1K6/8/8/8/8/8 w - - 10 6`

Remembered state: continue at rule 4.1. Rule 4.1 does not apply.

Played: **Qb7#** (`d7b7`), rule **4.2**. Checkmate, authorized by "This is mate."

## Game 3 — invalid quarter cage, black king in the corner

Start: `k7/2Q5/8/1K6/8/8/8/8 w - - 0 1`. Queen c7, black king a8, white king b5. One invalid quarter cage, corner a8, size 6: the queen is a knight's move from a8. The note says that with Black to move and the black king in that corner, Black would have no legal move. It is White to move, so the position is legal, and phase 1 applies. White tie-break: smallest UCI. Black: stay.

Line: 1. Qc6+ Ka7 2. Ka4 Kb8 3. Qd7 Ka8 4. Kb5 Kb8 5. Kb6 Ka8 6. Qb7#.

Checkmate in 6 White moves. Final FEN: `k7/1Q6/1K6/8/8/8/8/8 b - - 11 6`. No stalemate.

### White move 1

FEN: `k7/2Q5/8/1K6/8/8/8/8 w - - 0 1`

Remembered state: enter phase 1.

Selecting rule: **1.1**, seven candidates. Sizes after the move, all corner a8:

- Qh7 (`c7h7`), size 16, one-rank
- Qg7 (`c7g7`), size 14, one-rank
- Qf7 (`c7f7`), size 12, one-rank
- Qe7 (`c7e7`), size 10, one-rank
- Qd7 (`c7d7`), size 8, the target (support b6, mating square b7)
- Qd6 (`c7d6`), size 12
- Qc6+ (`c7c6`), size 9

Played: **Qc6+** (`c7c6`). Smallest UCI. The target-building `Qd7` is a permitted 1.1 move and is not the one this tie-break plays. Size 9 is also not the smallest cage in the set.

Continuation: if this move produces mate, finished; otherwise enter phase 2. The move is check, not mate.

Exit check: after Black, a valid quarter cage is present. Phase 1's exit holds.

Black played: Ka7.

### White move 2

FEN: `8/k7/2Q5/1K6/8/8/8/8 w - - 2 2`

Remembered state: enter phase 2.

Derived: valid cage, corner a8, size 9. Phase 2's entry does not hold: no safe queen move makes a smaller valid cage of the same corner. Phase 3 applies. Rules 3.1 through 3.5 do not apply.

Selecting rule: **3.6**, five candidates, each continuing at 3.1:

- Kc5 (`b5c5`)
- Ka5 (`b5a5`)
- Kc4 (`b5c4`)
- Kb4 (`b5b4`)
- Ka4 (`b5a4`)

Played: **Ka4** (`b5a4`). Smallest UCI.

Black played: Kb8.

### White move 3

FEN: `1k6/8/2Q5/8/K7/8/8/8 w - - 4 3`

Remembered state: continue at rule 3.1.

Derived: valid cage, corner a8, size 9. Queen at knight distance. Black's king is not in a corner.

Selecting rule: **3.5**.

Played: **Qd7** (`c6d7`). The move creates the target cage. Continuation: continue at 4.1.

Exit check: after Black, the target cage is present. Phase 3's exit holds.

Black played: Ka8.

### White move 4

FEN: `k7/3Q4/8/8/K7/8/8/8 w - - 6 4`

Remembered state: continue at rule 4.1.

Derived: target cage, corner a8, size 8, support b6, mating square b7.

Played: **Kb5** (`a4b5`), rule **4.1**, one candidate. Continuation: continue at 4.1.

Black played: Kb8.

### White move 5

FEN: `1k6/3Q4/8/1K6/8/8/8/8 w - - 8 5`

Remembered state: continue at rule 4.1.

Played: **Kb6** (`b5b6`), rule **4.1**, one candidate.

Black played: Ka8.

### White move 6

FEN: `k7/3Q4/1K6/8/8/8/8/8 w - - 10 6`

Remembered state: continue at rule 4.1. The king is on the support square, so 4.1 does not apply.

Played: **Qb7#** (`d7b7`), rule **4.2**. Checkmate, authorized.

This is the same mating picture as the scripted 2.1 position `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`, where a fresh scan selects 2.1 `Qb7` because the king already guards b7. Here the continuation has stayed on 4.1, so the queen move is labelled 4.2. Both rules authorize the mate.

## Game 4 — three tied moves to a king-free edge, smallest UCI

Start: `k7/8/K7/Q7/8/8/8/8 w - - 0 1`. Queen a5, white king a6, black king a8. No quarter cage. King-free edge lines: rank 1 and the h-file. The queen is neither in a corner nor on a king-free edge line. White tie-break: smallest UCI. Black: stay.

Line: 1. Qa1 Kb8 2. Qg7 Kc8 3. Qe7 Kb8 4. Qd7 Ka8 5. Kb6 Kb8 6. Qb7#.

Checkmate in 6 White moves. Final FEN: `1k6/1Q6/1K6/8/8/8/8/8 b - - 11 6`.

### White move 1

FEN: `k7/8/K7/Q7/8/8/8/8 w - - 0 1`

Remembered state: enter phase 1. Rule 1.1 does not apply.

Selecting rule: **1.2**, three candidates, each storing "after 1.2: if there is a valid quarter cage, enter phase 2; otherwise continue at 1.1":

- Qh5 (`a5h5`), on the h-file
- Qe1 (`a5e1`), on rank 1
- Qa1 (`a5a1`), on rank 1

`Qa1` is legal even though the white king stands on the a-file. Rank 1 is king-free, and a corner belongs to that line. Squares next to the black king are excluded; guarded-but-attacked squares are not offered by 1.2.

Played: **Qa1** (`a5a1`). Smallest UCI. After the move there is still no quarter cage.

Black played: Kb8. That reply also leaves no valid quarter cage, so the stored branch resumes at 1.1. The other branch, enter phase 2, is not taken.

### White move 2

FEN: `1k6/8/K7/8/8/8/8/Q7 w - - 2 2`

Remembered state: after 1.2, no valid cage, so continue at 1.1.

Derived: no quarter cage. The queen is in a corner.

Selecting rule: **1.1**, one candidate.

Played: **Qg7** (`a1g7`). Continuation: if mate, finished; otherwise enter phase 2.

Exit check: after Black, a valid quarter cage is present. Phase 1's exit holds.

Black played: Kc8.

### White move 3

FEN: `2k5/6Q1/K7/8/8/8/8/8 w - - 4 3`

Remembered state: enter phase 2.

Derived: valid one-rank cage, corner a8, size 14.

Selecting rule: **2.1**, one candidate.

Played: **Qe7** (`g7e7`). The resulting size, after Black, is 10.

Exit check: a smaller valid cage is present. Phase 2's exit holds.

Black played: Kb8.

### White move 4

FEN: `1k6/4Q3/K7/8/8/8/8/8 w - - 6 4`

Remembered state: enter phase 3.

Derived: valid one-rank cage, corner a8, size 10. Queen not at knight distance.

Selecting rule: **3.4**.

Played: **Qd7** (`e7d7`). The move creates the target. Continuation: continue at 4.1.

Exit check: after Black, the target cage is present.

Black played: Ka8.

### White move 5

FEN: `k7/3Q4/K7/8/8/8/8/8 w - - 8 5`

Remembered state: continue at rule 4.1.

Derived: target cage, corner a8, support b6, mating square b7. The white king is on a6, one step from b6.

Played: **Kb6** (`a6b6`), rule **4.1**, one candidate.

Black played: Kb8.

### White move 6

FEN: `1k6/3Q4/1K6/8/8/8/8/8 w - - 10 6`

Remembered state: continue at rule 4.1.

Played: **Qb7#** (`d7b7`), rule **4.2**. Checkmate, authorized.

## Game 5 — the same edge tie, largest UCI

Start: `k7/8/K7/Q7/8/8/8/8 w - - 0 1`. The same position as game 4. White tie-break: largest UCI. Black: stay.

The first candidate set is the same three 1.2 moves. Largest UCI plays `Qh5` instead of `Qa1`. The games meet again at move 4.

Line: 1. Qh5 Kb8 2. Qh7 Kc8 3. Qe7 Kb8 4. Qd7 Ka8 5. Kb6 Kb8 6. Qb7#.

Checkmate in 6 White moves. Final FEN: `1k6/1Q6/1K6/8/8/8/8/8 b - - 11 6`.

### White move 1

FEN: `k7/8/K7/Q7/8/8/8/8 w - - 0 1`

Remembered state: enter phase 1. Rule 1.1 does not apply.

Selecting rule: **1.2**. Candidates: Qh5 (`a5h5`), Qe1 (`a5e1`), Qa1 (`a5a1`). Same continuation branch as game 4.

Played: **Qh5** (`a5h5`). Largest UCI. No cage after the move.

Black played: Kb8. Still no valid cage, so the next turn resumes at 1.1.

### White move 2

FEN: `1k6/8/K7/7Q/8/8/8/8 w - - 2 2`

Remembered state: after 1.2, continue at 1.1.

Selecting rule: **1.1**, two candidates:

- Qh7 (`h5h7`)
- Qf7 (`h5f7`)

Played: **Qh7** (`h5h7`). Largest UCI. Continuation: if mate, finished; otherwise enter phase 2.

Exit check: after Black, a valid quarter cage is present.

Black played: Kc8.

### White move 3

FEN: `2k5/7Q/K7/8/8/8/8/8 w - - 4 3`

Remembered state: enter phase 2.

Derived: valid one-rank cage, corner a8, size 16.

Played: **Qe7** (`h7e7`), rule **2.1**, one candidate. Size after Black: 10.

Exit check: a smaller valid cage is present.

Black played: Kb8.

### White move 4

FEN: `1k6/4Q3/K7/8/8/8/8/8 w - - 6 4`

Remembered state: enter phase 3. This is the same position as game 4's move 4.

Played: **Qd7** (`e7d7`), rule **3.4**. Continuation: continue at 4.1.

Exit check: the target cage is present after Black.

Black played: Ka8.

### White move 5

FEN: `k7/3Q4/K7/8/8/8/8/8 w - - 8 5`

Remembered state: continue at rule 4.1.

Played: **Kb6** (`a6b6`), rule **4.1**.

Black played: Kb8.

### White move 6

FEN: `1k6/3Q4/1K6/8/8/8/8/8 w - - 10 6`

Remembered state: continue at rule 4.1.

Played: **Qb7#** (`d7b7`), rule **4.2**. Checkmate, authorized.

## Side line — same start as game 5, central Black replies

Not one of the five games. Same FEN `k7/8/K7/Q7/8/8/8/8 w - - 0 1`, largest-UCI White, central Black. Checked with the same interpreter. It shows 1.2's no-cage branch, a two-move 1.1 tie, and a mate authorized by 2.1 after Black steps into the corner.

### White move 1

FEN: `k7/8/K7/Q7/8/8/8/8 w - - 0 1`

Remembered state: enter phase 1.

Played: **Qh5** (`a5h5`), rule **1.2**, chosen as the largest of Qh5, Qe1, and Qa1.

Black played: Kb8. No valid cage. Resume at 1.1.

### White move 2

FEN: `1k6/8/K7/7Q/8/8/8/8 w - - 2 2`

Remembered state: after 1.2, continue at 1.1.

Played: **Qh7** (`h5h7`), rule **1.1**, the larger of Qh7 and Qf7.

Exit check: after Black, a valid quarter cage is present.

Black played: Ka8.

### White move 3

FEN: `k7/7Q/K7/8/8/8/8/8 w - - 4 3`

Remembered state: enter phase 2.

Played: **Qb7#** (`h7b7`), rule **2.1**, one candidate. Checkmate. Rule 2.1 authorizes finishing. Final FEN: `k7/1Q6/K7/8/8/8/8/8 b - - 5 3`.

Black's move to a8 is what makes this shrink mate. In games 4 and 5 the stay policy plays Kc8 from b8 after the queen lands on the seventh rank, and the cage is reduced by a non-mating 2.1 move instead.
