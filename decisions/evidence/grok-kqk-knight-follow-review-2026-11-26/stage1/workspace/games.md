# Games

Five lines from chosen starts. Each White move lists the FEN before it, the move, the selecting rule, and the remembered state. The program printed these traces. `python3 kqk_knight_follow.py selftest` played the same five lines and required checkmate with an empty finding list. That check passed.

These lines are not a claim about every Black defence or every tied choice. The halfmove clock starts at 0. There are no captures and no pawns, so the clock does not reset. All five mates occur before White’s 50th move. Game 1 has no Black move.

White’s tied choices in the traces use the lexicographically smallest UCI string among the method’s candidates. That order is a harness. The method says any candidate may be chosen, and every candidate is listed.

Black’s replies are also a harness. They are not method rules. From the position after White’s move, each policy scores every legal Black move:

- `flee` (Games 1 and 2): maximise distance from the queen, then distance from the White king, then centrality, then the UCI string. Game 1 mates before Black moves, so the policy is never called.
- `corner` (Games 3 and 5): minimise Chebyshev distance to the nearest corner, then prefer a larger distance from the queen, then the UCI string.
- `edge` (Game 4): minimise centrality, then prefer a larger distance from the queen, then the UCI string.

Centrality is the minimum of the distances to the four edges: 0 on an edge and 3 in the centre. Distances are Chebyshev. A `center` policy exists in the program and is unused in these five lines. It maximises centrality, then queen distance, then White-king distance, then distance from the nearest corner, then the UCI string.

## What the lines exercise

- Game 1. Phase zero. A valid quarter cage is already on the board, and phase zero still moves first. One candidate. Mate with no Black reply.
- Game 2. The queen shares an edge with the kings, so that edge is not king-free. Ties at 1.2 and at 2.2. Black’s reply creates knight distance. The queen is already on the lock square before phase four is entered. The note before the traces explains White move 4.
- Game 3. The queen starts on a king-free file, so phase one uses the corner rule. Long defence, 18 White moves. Ties at moves 1, 2, and 11. The follow move to e7 arrives on the target. Black reaches h8 before the mating move.
- Game 4. Five king-wait moves beside a tight cage. None of the five ends the game. Black then steps into the corner, 3.1 has one lock move, and the next king move lands on the support square.
- Game 5. The queen starts in a corner. Six-way tie on the first move. Rule 3.3 changes the cage corner. Rule 3.1 then has one lock move.

## Game 2, White move 4

The remembered state before Kb3 is “enter phase 3”, and the selecting rule is 4.1. That is the written entry cascade.

White’s third move, Qd2 by 2.2, lands on d2, a lock square of corner a1. The target cage exists before Black moves. Black’s Kb1 keeps the cage and puts the queen at knight distance, so 2.2’s continuation stores “enter phase 3”. Phase 3’s entry is “there is no target cage”. It fails. The how-to says to check the entry and, if it does not hold, proceed to the next phase. Phase 4’s entry holds, the king is not on c3, and 4.1 plays Kb3. Rule 2.2 does not name phase 4. Phase 3 is never entered. The queen later mates from d2 to b2 with the Black king on b1.

---

## Game 1 — phase zero corner mate

Start: `k7/8/2K5/8/8/8/1Q6/8 w - - 0 1`

Black's replies: flee

White's tied choices in this line: lexicographically smallest UCI among the method's candidates (harness only)

Stop: checkmate on White move 1 by 0.1

Final: `k7/1Q6/2K5/8/8/8/8/8 b - - 1 1`

### White move 1: Qb7# by 0.1

- FEN before: `k7/8/2K5/8/8/8/1Q6/8 w - - 0 1`
- Remembered state: enter phase 0
- Position facts (derived, not stored): valid quarter cage corner a8; target cage no; knight distance no
- Selecting rule: **0.1 Corner mate**
- Move: Qb7# (`b2b7`)
- Candidates allowed here: Qb7# (b2b7)
- Continuation recorded: terminal: this move is claimed to be mate
- Immediate result of this White move: checkmate


---

## Game 2 — queen on an edge that is not king-free

Start: `8/8/8/8/Q7/K7/8/k7 w - - 0 1`

Black's replies: flee

White's tied choices in this line: lexicographically smallest UCI among the method's candidates (harness only)

Stop: checkmate on White move 6 by 4.2

Final: `8/8/8/8/8/2K5/1Q6/1k6 b - - 11 6`

### White move 1: Qa8 by 1.2

- FEN before: `8/8/8/8/Q7/K7/8/k7 w - - 0 1`
- Remembered state: enter phase 0
- Position facts (derived, not stored): no valid quarter cage; target cage no; knight distance no; queen on an edge that is not king-free
- Selecting rule: **1.2 Reach a king-free edge line**
- Move: Qa8 (`a4a8`)
- Candidates allowed here (3): Qa8 (a4a8); Qe8 (a4e8); Qh4 (a4h4)
- Continuation recorded: after Black, if a valid quarter cage exists then enter phase 2, else resume at 1.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb1

### White move 2: Qg2 by 1.1

- FEN before: `Q7/8/8/8/8/K7/8/1k6 w - - 2 2`
- Remembered state: resume at 1.1
- Position facts (derived, not stored): no valid quarter cage; target cage no; knight distance no; queen in corner a8
- Selecting rule: **1.1 Build a valid quarter cage**
- Move: Qg2 (`a8g2`)
- Candidates allowed here: Qg2 (a8g2)
- Continuation recorded: after Black, enter phase 2 (check its entry)
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka1

### White move 3: Qd2 by 2.2

- FEN before: `8/8/8/8/8/K7/6Q1/k7 w - - 4 3`
- Remembered state: enter phase 2
- Position facts (derived, not stored): valid quarter cage corner a1; target cage no; knight distance no
- Selecting rule: **2.2 Move to an adjacent rank or file**
- Move: Qd2 (`g2d2`)
- Candidates allowed here (4): Qd2 (g2d2); Qe2 (g2e2); Qf2 (g2f2); Qh2 (g2h2)
- Continuation recorded: after Black, if the queen is at knight distance then enter phase 3, else resume at 2.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb1

### White move 4: Kb3 by 4.1

- FEN before: `8/8/8/8/8/K7/3Q4/1k6 w - - 6 4`
- Remembered state: enter phase 3
- Position facts (derived, not stored): valid quarter cage corner a1; target cage yes; knight distance yes
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kb3 (`a3b3`)
- Candidates allowed here: Kb3 (a3b3)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka1

### White move 5: Kc3 by 4.1

- FEN before: `8/8/8/8/8/1K6/3Q4/k7 w - - 8 5`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a1; target cage yes; knight distance no
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kc3 (`b3c3`)
- Candidates allowed here: Kc3 (b3c3)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb1

### White move 6: Qb2# by 4.2

- FEN before: `8/8/8/8/8/2K5/3Q4/1k6 w - - 10 6`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a1; target cage yes; knight distance yes
- Selecting rule: **4.2 Mate**
- Move: Qb2# (`d2b2`)
- Candidates allowed here: Qb2# (d2b2)
- Continuation recorded: terminal: this move is claimed to be mate
- Immediate result of this White move: checkmate


---

## Game 3 — queen on a king-free file, black heads for a corner

Start: `8/8/8/7Q/2k5/K7/8/8 w - - 0 1`

Black's replies: corner

White's tied choices in this line: lexicographically smallest UCI among the method's candidates (harness only)

Stop: checkmate on White move 18 by 4.2

Final: `6k1/6Q1/5K2/8/8/8/8/8 b - - 35 18`

### White move 1: Qh1 by 1.3

- FEN before: `8/8/8/7Q/2k5/K7/8/8 w - - 0 1`
- Remembered state: enter phase 0
- Position facts (derived, not stored): no valid quarter cage; target cage no; knight distance no; queen on a king-free edge line
- Selecting rule: **1.3 Reach a corner**
- Move: Qh1 (`h5h1`)
- Candidates allowed here (2): Qh1 (h5h1); Qh8 (h5h8)
- Continuation recorded: after Black, resume at 1.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc3

### White move 2: Qb1 by 1.1

- FEN before: `8/8/8/8/8/K1k5/8/7Q w - - 2 2`
- Remembered state: resume at 1.1
- Position facts (derived, not stored): no valid quarter cage; target cage no; knight distance no; queen in corner h1
- Selecting rule: **1.1 Build a valid quarter cage**
- Move: Qb1 (`h1b1`)
- Candidates allowed here (2): Qb1 (h1b1); Qb7 (h1b7)
- Continuation recorded: after Black, enter phase 2 (check its entry)
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc4

### White move 3: Qb2 by 2.1

- FEN before: `8/8/8/8/2k5/K7/8/1Q6 w - - 4 3`
- Remembered state: enter phase 2
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no; queen on a king-free edge line
- Selecting rule: **2.1 Move to knight distance**
- Move: Qb2 (`b1b2`)
- Candidates allowed here: Qb2 (b1b2)
- Continuation recorded: after Black, enter phase 3 (check its entry)
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc5

### White move 4: Qb3 by 3.4

- FEN before: `8/8/8/2k5/8/K7/1Q6/8 w - - 6 4`
- Remembered state: enter phase 3
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qb3 (`b2b3`)
- Candidates allowed here: Qb3 (b2b3)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc6

### White move 5: Qb4 by 3.4

- FEN before: `8/8/2k5/8/8/KQ6/8/8 w - - 8 5`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qb4 (`b3b4`)
- Candidates allowed here: Qb4 (b3b4)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc7

### White move 6: Qb5 by 3.4

- FEN before: `8/2k5/8/8/1Q6/K7/8/8 w - - 10 6`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qb5 (`b4b5`)
- Candidates allowed here: Qb5 (b4b5)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc8

### White move 7: Qb6 by 3.4

- FEN before: `2k5/8/8/1Q6/8/K7/8/8 w - - 12 7`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qb6 (`b5b6`)
- Candidates allowed here: Qb6 (b5b6)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kd7

### White move 8: Qc5 by 3.4

- FEN before: `8/3k4/1Q6/8/8/K7/8/8 w - - 14 8`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance yes
- Selecting rule: **3.4 Follow**
- Move: Qc5 (`b6c5`)
- Candidates allowed here: Qc5 (b6c5)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kd8

### White move 9: Qc6 by 3.4

- FEN before: `3k4/8/8/2Q5/8/K7/8/8 w - - 16 9`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qc6 (`c5c6`)
- Candidates allowed here: Qc6 (c5c6)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ke7

### White move 10: Qd5 by 3.4

- FEN before: `8/4k3/2Q5/8/8/K7/8/8 w - - 18 10`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance yes
- Selecting rule: **3.4 Follow**
- Move: Qd5 (`c6d5`)
- Candidates allowed here: Qd5 (c6d5)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kf8

### White move 11: Qd7 by 3.4

- FEN before: `5k2/8/8/3Q4/8/K7/8/8 w - - 20 11`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qd7 (`d5d7`)
- Candidates allowed here (2): Qd7 (d5d7); Qe6 (d5e6)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kg8

### White move 12: Qe7 by 3.4

- FEN before: `6k1/3Q4/8/8/8/K7/8/8 w - - 22 12`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qe7 (`d7e7`)
- Candidates allowed here: Qe7 (d7e7)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kh8

### White move 13: Kb4 by 4.1

- FEN before: `7k/4Q3/8/8/8/K7/8/8 w - - 24 13`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage yes; knight distance no
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kb4 (`a3b4`)
- Candidates allowed here: Kb4 (a3b4)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kg8

### White move 14: Kc5 by 4.1

- FEN before: `6k1/4Q3/8/8/1K6/8/8/8 w - - 26 14`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage yes; knight distance yes
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kc5 (`b4c5`)
- Candidates allowed here: Kc5 (b4c5)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kh8

### White move 15: Kd6 by 4.1

- FEN before: `7k/4Q3/8/2K5/8/8/8/8 w - - 28 15`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage yes; knight distance no
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kd6 (`c5d6`)
- Candidates allowed here: Kd6 (c5d6)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kg8

### White move 16: Ke6 by 4.1

- FEN before: `6k1/4Q3/3K4/8/8/8/8/8 w - - 30 16`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage yes; knight distance yes
- Selecting rule: **4.1 Reach the support mating square**
- Move: Ke6 (`d6e6`)
- Candidates allowed here: Ke6 (d6e6)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kh8

### White move 17: Kf6 by 4.1

- FEN before: `7k/4Q3/4K3/8/8/8/8/8 w - - 32 17`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage yes; knight distance no
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kf6 (`e6f6`)
- Candidates allowed here: Kf6 (e6f6)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kg8

### White move 18: Qg7# by 4.2

- FEN before: `6k1/4Q3/5K2/8/8/8/8/8 w - - 34 18`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage yes; knight distance yes
- Selecting rule: **4.2 Mate**
- Move: Qg7# (`e7g7`)
- Candidates allowed here: Qg7# (e7g7)
- Continuation recorded: terminal: this move is claimed to be mate
- Immediate result of this White move: checkmate


---

## Game 4 — king waiting move beside a tight cage

Start: `8/1k6/3K4/2Q5/8/8/8/8 w - - 0 1`

Black's replies: edge

White's tied choices in this line: lexicographically smallest UCI among the method's candidates (harness only)

Stop: checkmate on White move 4 by 4.2

Final: `k7/1Q6/2K5/8/8/8/8/8 b - - 7 4`

### White move 1: Kd5 by 3.5

- FEN before: `8/1k6/3K4/2Q5/8/8/8/8 w - - 0 1`
- Remembered state: enter phase 0
- Position facts (derived, not stored): valid quarter cage corner a8; target cage no; knight distance yes
- Selecting rule: **3.5 King waiting move**
- Move: Kd5 (`d6d5`)
- Candidates allowed here (5): Kd5 (d6d5); Kd7 (d6d7); Ke5 (d6e5); Ke6 (d6e6); Ke7 (d6e7)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka8

### White move 2: Qb5 by 3.1

- FEN before: `k7/8/8/2QK4/8/8/8/8 w - - 2 2`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage no; knight distance no
- Selecting rule: **3.1 Corner finish**
- Move: Qb5 (`c5b5`)
- Candidates allowed here: Qb5 (c5b5)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka7

### White move 3: Kc6 by 4.1

- FEN before: `8/k7/8/1Q1K4/8/8/8/8 w - - 4 3`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance yes
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kc6 (`d5c6`)
- Candidates allowed here: Kc6 (d5c6)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka8

### White move 4: Qb7# by 4.2

- FEN before: `k7/8/2K5/1Q6/8/8/8/8 w - - 6 4`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance no
- Selecting rule: **4.2 Mate**
- Move: Qb7# (`b5b7`)
- Candidates allowed here: Qb7# (b5b7)
- Continuation recorded: terminal: this move is claimed to be mate
- Immediate result of this White move: checkmate


---

## Game 5 — queen starts in a corner and black heads for a corner

Start: `8/8/8/2k5/8/8/6K1/Q7 w - - 0 1`

Black's replies: corner

White's tied choices in this line: lexicographically smallest UCI among the method's candidates (harness only)

Stop: checkmate on White move 12 by 4.2

Final: `1k6/1Q6/2K5/8/8/8/8/8 b - - 23 12`

### White move 1: Qa3+ by 1.1

- FEN before: `8/8/8/2k5/8/8/6K1/Q7 w - - 0 1`
- Remembered state: enter phase 0
- Position facts (derived, not stored): no valid quarter cage; target cage no; knight distance no; queen in corner a1
- Selecting rule: **1.1 Build a valid quarter cage**
- Move: Qa3+ (`a1a3`)
- Candidates allowed here (6): Qa3+ (a1a3); Qa4 (a1a4); Qd1 (a1d1); Qe1 (a1e1); Qf1 (a1f1); Qf6 (a1f6)
- Continuation recorded: after Black, enter phase 2 (check its entry)
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb6

### White move 2: Qa4 by 2.1

- FEN before: `8/8/1k6/8/8/Q7/6K1/8 w - - 2 2`
- Remembered state: enter phase 2
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no; queen on a king-free edge line
- Selecting rule: **2.1 Move to knight distance**
- Move: Qa4 (`a3a4`)
- Candidates allowed here: Qa4 (a3a4)
- Continuation recorded: after Black, enter phase 3 (check its entry)
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb7

### White move 3: Qa5 by 3.4

- FEN before: `8/1k6/8/8/Q7/8/6K1/8 w - - 4 3`
- Remembered state: enter phase 3
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no; queen on a king-free edge line
- Selecting rule: **3.4 Follow**
- Move: Qa5 (`a4a5`)
- Candidates allowed here: Qa5 (a4a5)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb8

### White move 4: Qa6 by 3.4

- FEN before: `1k6/8/8/Q7/8/8/6K1/8 w - - 6 4`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance no; queen on a king-free edge line
- Selecting rule: **3.4 Follow**
- Move: Qa6 (`a5a6`)
- Candidates allowed here: Qa6 (a5a6)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kc7

### White move 5: Qe6 by 3.3

- FEN before: `8/2k5/Q7/8/8/8/6K1/8 w - - 8 5`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner h8; target cage no; knight distance yes; queen on a king-free edge line
- Selecting rule: **3.3 Invert from edge file**
- Move: Qe6 (`a6e6`)
- Candidates allowed here: Qe6 (a6e6)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb7

### White move 6: Qd6 by 3.4

- FEN before: `8/1k6/4Q3/8/8/8/6K1/8 w - - 10 6`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage no; knight distance no
- Selecting rule: **3.4 Follow**
- Move: Qd6 (`e6d6`)
- Candidates allowed here: Qd6 (e6d6)
- Continuation recorded: after Black, resume at 3.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka8

### White move 7: Qd7 by 3.1

- FEN before: `k7/8/3Q4/8/8/8/6K1/8 w - - 12 7`
- Remembered state: resume at 3.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage no; knight distance no
- Selecting rule: **3.1 Corner finish**
- Move: Qd7 (`d6d7`)
- Candidates allowed here: Qd7 (d6d7)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb8

### White move 8: Kf3 by 4.1

- FEN before: `1k6/3Q4/8/8/8/8/6K1/8 w - - 14 8`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance yes
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kf3 (`g2f3`)
- Candidates allowed here: Kf3 (g2f3)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka8

### White move 9: Ke4 by 4.1

- FEN before: `k7/3Q4/8/8/8/5K2/8/8 w - - 16 9`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance no
- Selecting rule: **4.1 Reach the support mating square**
- Move: Ke4 (`f3e4`)
- Candidates allowed here: Ke4 (f3e4)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb8

### White move 10: Kd5 by 4.1

- FEN before: `1k6/3Q4/8/8/4K3/8/8/8 w - - 18 10`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance yes
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kd5 (`e4d5`)
- Candidates allowed here: Kd5 (e4d5)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Ka8

### White move 11: Kc6 by 4.1

- FEN before: `k7/3Q4/8/3K4/8/8/8/8 w - - 20 11`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance no
- Selecting rule: **4.1 Reach the support mating square**
- Move: Kc6 (`d5c6`)
- Candidates allowed here: Kc6 (d5c6)
- Continuation recorded: after Black, resume at 4.1
- Immediate result of this White move: ongoing
- Black reply chosen by the harness: Kb8

### White move 12: Qb7# by 4.2

- FEN before: `1k6/3Q4/2K5/8/8/8/8/8 w - - 22 12`
- Remembered state: resume at 4.1
- Position facts (derived, not stored): valid quarter cage corner a8; target cage yes; knight distance yes
- Selecting rule: **4.2 Mate**
- Move: Qb7# (`d7b7`)
- Candidates allowed here: Qb7# (d7b7)
- Continuation recorded: terminal: this move is claimed to be mate
- Immediate result of this White move: checkmate


---

