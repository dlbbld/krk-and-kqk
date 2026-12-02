# Reading: KQK knight follow

The selector is `selector.py`. It is the only implementation. Competing readings are recorded here and are not coded.

Command, from this folder:

```text
python3 selector.py "4k3/8/8/8/8/8/8/3QK3 w - - 0 1"
python3 selector.py "1k2K3/3Q4/8/8/8/8/8/8 w - - 0 1" "('rule', '4.1')"
```

The first prints the phase-zero candidates for Ke1, Qd1, ke8. The second resumes at rule 4.1. Memory defaults to `start`, which is `('phase', 0)`.

`decide` returns every permitted move. A game record that needs one move takes the first UCI in that list. The selector does not make that choice.

## Rule account

### How a phase and a rule are chosen

"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."

"When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate."

"On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."

"Note: Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."

Memory is `('phase', n)` or `('rule', 'X.Y')`. `start_memory` returns `('phase', 0)` because play starts at phase zero. A phase memory checks entry from that phase forward. A rule memory resumes at that rule and does not recheck the phase entry. The corner of a cage is recomputed from the board. Nothing else is stored. The halfmove clock is not stored: "We assume that the halfmove clock is zero in the starting position", and no rule reads it.

An existence-if ("if you can...", "if a queen move ... can...") that matches no legal move does not supply a candidate. The next rule is checked. A rule that names "the" cage or "the" support square, when that object cannot be identified, is a gap on that rule and does not fall through. See wording point 2.

Ties are all returned, sorted by UCI so the list is stable. Sorting is not a chess choice. `step` is `None` for every rule: no instruction packs several White moves into one turn. "After each king move and Black's reply, continue with 4.1" is a continuation after Black replies.

A `*` is a claim, not a filter. `one_move` is true for 0.1, 3.1, 3.2, 3.3, 4.1, 4.2, 4.3 and 4.4. If one of those supplies several moves, every move is returned and a note says the count is not one. If it supplies none, that fact is noted and later rules in the same phase are still checked, unless the failure is an undefined name, which is a gap.

`expect` is `mate` when the rule says "This is mate." It is `either` for 1.2 because that rule allows checkmate or a reply. Every other rule says what to do after a Black move, so `expect` is `reply`.

### Phase zero: corner mate

Enter if: "Black's king is in a corner, our king guards the square diagonally next to that corner, and the queen can move to that square."

Exit state: "checkmate."

Each corner has one diagonally adjacent square. The table's mating square is that square: b7, g7, b2, g2. "Guards" uses the definition "A square next to our king, including diagonally."

- **0.1** `*` "Move the queen to that guarded square diagonally next to Black's king. This is mate."

One queen move, to that mating square, when the entry holds. There is no tie inside the rule. The same position at a fresh start is 0.1, not 4.1, because phase zero is checked first. Resuming at 4.1 does not come back to 0.1.

Checked: `k7/3Q4/2K5/8/8/8/8/8 w - - 0 1` (black a8, White king c6, queen d7). Phase zero returns `d7b7`, rule 0.1, expect mate, and the move is checkmate. The same board with memory `('rule', '4.1')` returns `d7b7`, rule 4.1, expect mate.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 0.1 | The printed number. |
| step | None | One queen move. |
| one_move | True | The `*`. |
| expect | mate | "This is mate." |
| token | `('mate',)` | The game ends. `after_reply` leaves this token unchanged. |

### Phase one: build a valid quarter cage

Enter if: "there is no valid quarter cage."

Exit state: "a valid quarter cage, or checkmate by 1.2."

A valid quarter cage is a rectangular block with opposite corners on the queen and a board corner, Black off the queen's rank and file and inside the block, the White king outside the whole block, and the queen neither diagonally next to that corner nor a knight's move from it. Off the queen's rank and file, Black lies in one of the four quadrants, so at most one corner qualifies. That is the definition, not an extra filter.

- **1.1** "If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it - Then after any Black move, proceed to phase two."

Choice. Every legal queen move whose destination is guarded by the White king or not attacked by the Black king, and whose resulting position is a valid quarter cage. The "or" is inclusive. If none, the rule does not supply a candidate.

The continuation is always phase two, including when the move has already built a target cage. Phase two's entry then fails, phase three's entry fails because a target cage is present, and phase four is entered. The player does not add a separate "skip to phase four" test on 1.1.

Checked line, not one of the recorded games. Start `8/k7/2K5/8/8/8/8/5Q2 w - - 0 1` (Kc6, Qf1, ka7). Phase zero permits `f1b1` and `f1b5`, both 1.1. After `f1b5` the position is already a target cage (corner a8, queen on b5). Black `a7a8` is legal. The next memory is `('phase', 2)`. The queen is not at knight distance, the target remains, and the next decision is `b5b7`, rule 4.1.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 1.1 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. "Play it" allows every such move. |
| expect | reply | "Then after any Black move, proceed to phase two." |
| token | `('phase', 2)` | That sentence. |

- **1.2** "If the queen is off the edge, move it to any edge square that Black's king does not attack, including a corner. If this move gives checkmate, the game is over. After any Black reply, proceed to phase two if there is a valid quarter cage. Otherwise, continue with 1.1."

Choice, only when the queen is off the edge. Every legal queen move to an edge square Black does not attack. A square guarded by the White king is not saved if Black attacks it. This rule does not use 1.1's "or". Corners are edge squares; "including a corner" does not add a fifth region. See Terms for "edge".

If the queen is off the edge and no such move exists, the rule's condition holds and it supplies nothing. Under the reading in wording point 2 the next rule is checked. 1.3 and 1.4 ask for free corners, which are edge squares, so they add no move in that case. The gap is then the last empty rule in the phase.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 1.2 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. "Any edge square". |
| expect | either | "If this move gives checkmate, the game is over. After any Black reply, ..." The field is the rule's, not a mate test of each candidate. |
| token | `('after', '1.2')` | After the reply: phase two if a valid cage exists, otherwise rule 1.1. |

- **1.3** "If the queen is not in a corner, move it to any free corner not attacked by Black's king - Then after any Black move, continue with 1.1."

Choice. Every legal queen move to an unoccupied corner Black does not attack. "Free corner" is "an unoccupied board corner." Guarding does not save an attacked corner.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 1.3 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. "Any free corner". |
| expect | reply | "Then after any Black move, continue with 1.1." |
| token | `('rule', '1.1')` | That sentence. |

- **1.4** "Move the queen to any other free corner not attacked by Black's king - Then after any Black move, continue with 1.1."

Choice. No existence-if. "Other" excludes the queen's own square. Same safety test as 1.3. If the queen is not in a corner, the corners are the same ones 1.3 would use, so 1.4 is reached only when 1.3 did not supply a move. If no other free safe corner is a legal queen move, the rule supplies nothing.

Checked: `8/8/8/8/8/5K2/3k4/7Q w - - 0 1` (Kf3, Qh1, kd2) returns `h1a1` and `h1h8`, rule 1.4. `h1a8` is not legal because the king on f3 blocks the diagonal. `7K/5k2/Q7/8/8/8/8/8 w - - 0 1` returns `a6a1` and `a6a8`, rule 1.3.

The note "Rules 1.3 and 1.4 are played at most once in total. After either rule, 1.1 builds a valid quarter cage on our next move." is outside the playing instructions. There is no use-counter in memory.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 1.4 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. "Any other free corner". |
| expect | reply | "Then after any Black move, continue with 1.1." |
| token | `('rule', '1.1')` | That sentence. |

### Phase two: establish knight distance

Enter if: "there is no target cage and the queen is not at knight distance."

Knight distance: "a knight on our queen's square would attack Black's king." That is a (1,2) or (2,1) leap, not the length of a knight tour.

Exit state: "a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance. Either 2.1 or 2.2 can already have built the target cage. In that case, skip phase three and proceed to phase four."

"It adds no check for the player." The player follows 2.1 or 2.2. The skip, when it happens, is phase three's entry failing because a target cage is already there. See wording point 3.

- **2.1** "If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it - Then after any Black move, proceed to phase three."

Choice. Every legal queen move to a knight-leap from the Black king that keeps the current cage corner. No extra "guarded or not attacked" test is written, and none is added. A knight leap is not an adjacent square, so the destination is not a king-capture of the queen. If there is no cage, the move cannot be made, the "if you can" is false, and the rule does not supply a candidate.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 2.1 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. |
| expect | reply | "Then after any Black move, proceed to phase three." |
| token | `('phase', 3)` | That sentence. Phase three's entry is checked afterwards. |

- **2.2** "Move the queen to a square on a rank next to Black's king's rank or on a file next to Black's king's file. The queen may move along such a rank or file if she is already on it. Choose a square guarded by our king or not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner. After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."

Choice. The destination must lie on one of the two ranks beside the Black king or one of the two files beside the Black king. Any queen direction is allowed, including a diagonal. The safety "or" matches 1.1. The cage corner must be the same. There is no existence-if. If there is no valid quarter cage, "the same quarter cage corner" does not name a corner and the result is a gap on 2.2. If the cage exists and no square qualifies, the rule supplies nothing; it is the last rule of the phase, so that is a gap on 2.2.

The token is resolved after Black's reply, not before. A target created by the move is not written into the token. If the reply leaves the queen at knight distance, the next memory is phase three, and a surviving target cage makes that entry fail, so phase four is entered.

Checked in game 1: from `8/5k2/8/8/Q7/8/8/4K3`, rule 2.2 returns `a4a6`, `a4c6` and `a4e4`. `a4c6` is a diagonal onto the rank beside the Black king. After `a4a6` and `f7g7` the queen is not at knight distance, so the next memory is rule 2.1.

Checked pattern, not a full-game search: queen moves onto one of the eight lock squares from every other queen square and White-king square, with Black already inside that lock's rectangle, off the queen's rank and file, not on a queen-line from the lock, and not a knight leap from it. Where the phase-zero scan selected that move under 2.2, there were 4240 such moves. Each left one legal Black reply. Every reply kept the target cage and left the queen at knight distance, so the next memory was phase three. The "continue with 2.1" branch did not occur in this pattern. Lines were not played past that reply.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 2.2 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. |
| expect | reply | "After any Black move, if the queen is at knight distance, ..." |
| token | `('after', '2.2')` | Knight distance after the reply selects phase three; otherwise rule 2.1. |

### Phase three: follow at knight distance until the target cage is reached

Enter if: "there is no target cage."

Exit state: "the target cage."

A target cage is "a valid quarter cage with our queen on a queen cage lock square of its quarter cage corner." The eight lock squares are the table: a8 has d7 and b5; h8 has e7 and g5; a1 has d2 and b4; h1 has e2 and g4. The support square is two diagonal steps from the corner (c6, f6, c3, f3). The mating square is one diagonal step (b7, g7, b2, g2).

- **3.1** `*` "If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1."

The note says: "In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage." The note is not a filter. "Reachable" is not defined; see Inferences. Both lock squares are tested. Every legal queen move to either lock is returned. Zero moves produces a note and the later phase-three rules are checked. Two moves produce a note and both moves.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 3.1 | The printed number. |
| step | None | One queen move. |
| one_move | True | The `*`. The claim is tested, not enforced. |
| expect | reply | "Then after any Black move, continue with 4.1." |
| token | `('rule', '4.1')` | That sentence. |

- **3.2** `*` "If the queen stands on either edge rank (1 or 8) and is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1."

One geometric square: the other rank on the queen's file at a knight leap from the Black king. With the queen already at knight distance, the file offset is 1 or 2, so exactly one other rank has the required distance, and for a queen on rank 1 or 8 that rank is on the board. It is returned when the queen move is legal. Otherwise the starred rule supplied none; later rules are checked and a note is kept.

The token is rule 3.1 even if the landing square is a lock. The target test that jumps to 4.1 is written only in 3.4.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 3.2 | The printed number. |
| step | None | One queen move. |
| one_move | True | The `*`. |
| expect | reply | "Then after any Black move, continue with 3.1." |
| token | `('rule', '3.1')` | That sentence. |

- **3.3** `*` "If the queen stands on either edge file (the a-file or the h-file) and is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1."

Same as 3.2, along the rank instead of the file. A queen on the a-file or h-file has exactly one other on-board file at knight distance.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 3.3 | The printed number. |
| step | None | One queen move. |
| one_move | True | The `*`. |
| expect | reply | "Then after any Black move, continue with 3.1." |
| token | `('rule', '3.1')` | That sentence. |

- **3.4** "If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance). Immediately after moving the queen, check whether there is a target cage. If so, continue with 4.1 after Black's reply. Otherwise, continue with 3.1 after Black's reply."

Choice. Same destination test as 2.1, including when the queen is already at knight distance. No extra safety test is written. If there is no cage, "if you can" is false and the rule does not supply a candidate.

The target test is the position immediately after the queen move, before Black replies. Each candidate carries its own token. `after_reply` does not repeat the test. If Black's reply later removes the target, the stored token still resumes at 4.1, and 4.1 then finds no target cage.

Checked in game 3: `g5g4` is 3.4 and the position after the move is a target (h1, lock g4), so the token is rule 4.1 before Black plays `h2h1`.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 3.4 | The printed number. |
| step | None | One queen move. |
| one_move | False | No `*`. |
| expect | reply | "after Black's reply" in both branches. |
| token | `('rule', '4.1')` or `('rule', '3.1')` | "If so, continue with 4.1 after Black's reply. Otherwise, continue with 3.1 after Black's reply." |

- **3.5** "Move our king to any square outside the valid quarter cage - Then after any Black move, continue with 3.1."

Choice. Every legal king move whose destination is outside the current rectangle. A king moves one square; see Inferences. If there is no valid quarter cage, "outside the valid quarter cage" does not name a set of squares and the result is a gap on 3.5. It does not invent a king move.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 3.5 | The printed number. |
| step | None | One king move. |
| one_move | False | No `*`. "Any square". |
| expect | reply | "Then after any Black move, continue with 3.1." |
| token | `('rule', '3.1')` | That sentence. |

### Phase four: mate

"Enter this phase whenever you reach it."

Exit state: "checkmate."

"Use the support mating square and mating square of the target cage." If there is no target cage, those squares are not identified. Rules 4.1 through 4.4 return a gap on the rule being checked. They do not fall through to a king move chosen by some other criterion.

From a forward phase scan this phase is reached only when phase three's entry fails, which means a target cage exists. A continuation "continue with 4.1" can also resume here after 3.1, or after a 3.4 move that has just made a target.

- **4.1** `*` "If our king is on the support mating square, move the queen to the mating square. This is mate."

The one queen move to the mating square, when it is legal. If the king is on the support square and the queen move is illegal, the starred rule supplied none.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 4.1 | The printed number. |
| step | None | One queen move. |
| one_move | True | The `*`. |
| expect | mate | "This is mate." |
| token | `('mate',)` | The game ends. |

- **4.2** `*` "If our king shares the support mating square's rank or file, move our king one square along that line towards the support mating square."

The one step toward the support square along the shared rank, or along the shared file. If the king is already on the support square, there is no square "towards" it. That is reported as a gap on 4.2, because 4.1 did not supply the mating move. The king cannot share both a rank and a file with the support square without standing on it.

"After each king move and Black's reply, continue with 4.1." This sentence follows 4.2, 4.3 and 4.4.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 4.2 | The printed number. |
| step | None | One king step. The continuation is after the reply. |
| one_move | True | The `*`. |
| expect | reply | "After each king move and Black's reply, continue with 4.1." |
| token | `('rule', '4.1')` | That sentence. |

- **4.3** `*` "If our king is on the edge of the board and diagonally next to our queen, move our king one square orthogonally off that edge."

A king on one edge has one such step. A king on a corner is on two edges, so the wording allows one step off each edge. Both legal steps would be returned. No queen-cage lock square is diagonally adjacent to a board corner (the eight locks were compared with a1, a8, h1 and h8). While the queen stands on a lock, the king cannot be in a corner and diagonally next to the queen, so the two-step case does not arise inside a target cage.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 4.3 | The printed number. |
| step | None | One king step. |
| one_move | True | The `*`. |
| expect | reply | The shared sentence after the king rules. |
| token | `('rule', '4.1')` | That sentence. |

- **4.4** `*` "Move our king one square diagonally, closer to both the support mating square's rank and its file."

No existence-if. There is one diagonal step that reduces both the file distance and the rank distance. It is returned when it is a legal king move. If the king already shares the support rank or file, no step is closer to both, and the rule supplies nothing.

| Field | Value | Sentence |
| --- | --- | --- |
| rule | 4.4 | The printed number. |
| step | None | One king step. |
| one_move | True | The `*`. |
| expect | reply | The shared sentence after the king rules. |
| token | `('rule', '4.1')` | That sentence. |

### Arrival, occupation, ties, and a goal reached by the reply

Arrival on a target. 3.4 tests the position immediately after the queen move. In game 3, `g5g4` creates the h1 target and the token is rule 4.1 before Black replies. 1.1 does not test it. In the `f1b5` line above, the target exists immediately, the token is still phase two, and Black's reply `a7a8` is answered by phase four's `b5b7`.

Already occupying a target. Phase four's entry has no further test. At a fresh start, phase zero takes the corner mate when its entry holds, so `k7/3Q4/2K5/8/8/8/8/8` is 0.1, not 4.1. Game 5 reaches that same board with memory rule 4.1 and plays 4.1. The move is the same. The rule is not.

Ties. Every qualifying move is returned. Game 1's first move has eleven 1.1 destinations. Game 1's second move has three 2.2 destinations, one of them diagonal. Game 2's first move has eight 1.2 destinations. Game 4's first move ties `a7a6` and `a7a8` under 3.5. Game 2 and game 4 also tie pairs of 3.4 moves. The recorded games keep the first UCI only as a narrative choice.

A goal reached by Black's reply. 1.2 and 2.2 store a conditional token and read the board after the reply. 3.4 does not: its branch is fixed when the queen moves. Game 1, move 2, is the 2.2 branch that is not knight distance and returns to 2.1. From `8/4Q3/8/8/8/8/8/K6k w - - 0 1`, phase zero's 2.2 candidates are `e7e2`, `e7g5` and `e7g7`. After `e7e2` and `h1g1` the queen is at knight distance and the target remains, so the next memory is phase three and the next decision is `a1b2`, rule 4.4.

## Terms

The bold definitions of guarded square, attacked square, free corner, knight distance, quarter cage, valid quarter cage, queen cage lock square, support mating square, mating square and target cage are usable and match the table. "Our" is White, from "We play White's king and queen". The phase-zero "square diagonally next to that corner" is the mating square in the table. Each corner has one such square.

**Edge.** Not a bold definition. 1.2 says "off the edge" and "any edge square ... including a corner." 3.2 says "either edge rank (1 or 8)". 3.3 says "either edge file (the a-file or the h-file)". I treat an edge square as a square on the a-file, the h-file, rank 1 or rank 8. That is those sentences plus ordinary board language, not a second definition.

**Reachable.** Used in 3.1 ("the reachable queen cage lock square") and not defined. See Inferences.

**Supplies a candidate.** Used as the selection test and not defined. The operational reading is wording point 2.

**The same quarter cage corner.** The corner of the valid quarter cage in the position before the move. Uniqueness follows from the four quadrants. I do not have a position with two valid quarter cages, and the quadrant split says there is not one.

**Exit state.** Defined as a description of the position in which a phase is left, after the reply, or immediately after the White move if that move is checkmate. "It adds no check for the player." I follow the rules, not the exit paragraph, when choosing the move and the next memory.

## Inferences

Ordinary chess, not an added safety rule:

- A candidate must be a legal move of the side to move. python-chess supplies legality, checkmate and stalemate. It does not rank moves.
- "Move our king one square" and every other king instruction is one king step, not a journey across several squares.
- Path clearance, pinned pieces and not moving into check are part of legality.
- The safety "or" in 1.1 and 2.2 is evaluated on the destination square. 1.2, 1.3 and 1.4 require that Black's king does not attack the destination. A guard does not replace that test, because those rules do not mention one.

Method choices:

- An existence-if with no matching legal move does not supply a candidate. The next rule is checked. A missing named cage or named square is a gap and does not fall through. Wording point 2. This is the reading in `selector.py`.
- 2.2 allows every queen direction onto the two neighbouring ranks and the two neighbouring files. Wording point 1.
- The phase-two exit is not an extra test the player performs. Wording point 3.
- `expect` for 1.2 is `either` on every candidate. The program does not ask python-chess whether that particular move is mate before labelling it.
- No rule consults the halfmove clock or a repetition count. "These guarantees add no check for the player."
- The note under 1.3 and 1.4 is not a use-counter. The note under 3.1 is not a requirement that exactly one lock be legal.
- "Reachable" in 3.1 means the queen can legally move there. Both legal locks are returned.
- 3.2 and 3.3 move to the other knight-distance square on the same file or the same rank. Geometry leaves at most one such square.
- 3.4 writes the 4.1 or 3.1 token from the position after the queen move, before the reply.
- `start_memory` is `('phase', 0)`. `None` is not used.
- The cage corner is recomputed. Memory holds only the resume point.
- Returned lists are sorted by UCI. The checker is described as following every entry, so the order does not choose a line. The games use the first UCI only as the recorded White move.
- Only the first rule that supplies a candidate is used. A later rule that would also have allowed the same move is not a second entry. The selection sentences say to use the first.
- `after_reply` on a mate token returns that token unchanged. It does not start phase zero. Calling `decide` with `('mate',)` is a gap (`Memory is not a phase or a rule`). The instructions end the game on 0.1 and 4.1, so this call is not part of play.

Unresolved: whether every 1.2 candidate that can arise in play is either mate or a position with a Black reply. The label `either` follows the sentence, not a survey of positions.

## Findings

These checks are individual positions, five games, one unmove walk and one lock-square pattern. They are not a measurement of every legal start. Chess results below are separate from instruction compliance. Full instruction compliance is not claimed.

### Conditional continuation failure on 3.1

This is the continuation mismatch. It is reported because the quoted sentence cannot be carried out on the move the rule names. The phase-zero scan does not select that move on this board. A backward search did not show a line from phase zero into the required memory. That search was not a proof over every start.

**Position.** `8/8/8/8/1Q6/8/8/k1K5 w - - 0 1`. Black king a1, White king c1, White queen b4. This is a target cage: corner a1, queen on the lock b4, White king outside the rectangle a1–b4.

**Memory required for the bad move.** `('rule', '3.1')`.

**Rule.** 3.1.

**Quotation.** "If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1."

**Line.** With that memory the selector returns `b4d2`, rule 3.1, expect `reply`, token `('rule', '4.1')`. `b4d2` is stalemate. Black has no move. The sentence "after any Black move, continue with 4.1" does not occur. The note's "this move creates the target cage" also fails: the White king on c1 lies inside the rectangle d2–a1, so the result is not a quarter cage.

**Same board at phase zero.** Memory `('phase', 0)` returns `b4b2`, rule 0.1, and that move is checkmate. Phase zero never asks 3.1 here. Memory `('rule', '4.1')` returns `c1c2`, rule 4.2, toward the support square c3. It does not play `b4d2`.

**How the bad memory can be reached.** One White move earlier, `8/8/8/8/1Q6/8/k1K5/8` (queen b4, king c2, black a2) with memory already `('rule', '3.1')` permits `c2c1`, rule 3.5. Black `a2a1` produces the stalemate position and memory `('rule', '3.1')`. Further one-ply predecessors under the memories the selector actually stores are again 3.5 king moves from memory `('rule', '3.1')`. No predecessor in that walk had a phase memory. Memories `('rule', '3.4')` and `('rule', '3.5')` also appeared in the walk; no playing rule stores those tokens, so they are not method memories. I did not close the whole king-shuffle region, so I do not claim the stalemate is unreachable from phase zero.

The rule is implemented as written. The stalemating move is returned when 3.1 is the rule being checked. It is not deleted in order to save the continuation sentence.

Two further positions fail the same quotation only if memory is already `('rule', '3.1')`. The unmove search found no predecessor that produces that memory on either board, under phase memories 0–4 or rule memories 1.1, 2.1, 3.1 and 4.1.

- `8/8/8/8/8/8/8/k1KQ4 w - - 0 1` (ka1, Kc1, Qd1). Forced 3.1 returns `d1d2`, stalemate, expect reply. Phase zero returns `d1h1`, rule 1.3, which does not end the game.
- `8/8/8/8/8/8/8/k1K1Q3 w - - 0 1` (ka1, Kc1, Qe1). Forced 3.1 returns two moves, so the `*` claim fails: `e1b4` (a target cage, Black still to move) and `e1d2` (stalemate). The note's "exactly one" fails here. Phase zero returns only `e1b4`, rule 1.1, token phase two.

A related gap, again only under forced memory `('rule', '3.1')`: `8/8/8/8/8/8/8/k1K2Q2 w - - 0 1` (ka1, Kc1, Qf1). 3.1 supplies no legal lock move. Later rules do not name a cage. The result is a gap on 3.5: there is no valid quarter cage, so "outside the valid quarter cage" does not name a set of squares. Phase zero returns `f1b5`, rule 1.1. I did not repeat the predecessor search for this board.

On `k7/3Q4/2K5/8/8/8/8/8`, memory `('rule', '3.1')` makes 3.1 supply none (the queen is already on d7, and the king on c6 blocks the road to b5). The result is a note plus the 3.5 king moves. Phase zero and memory `('rule', '4.1')` both play `d7b7` and mate. Resuming at 3.1 does not recheck the phase-three entry, so an existing target cage is not sent to 4.1.

### Readings that were not coded

**2.2 direction.** Implemented: any queen move onto the neighbouring rank or file, diagonals included. The other reading is rook-like slides only. Game 1 would then lose `a4c6` from the second-move set `a4a6`, `a4c6`, `a4e4`. Not coded as a second file.

**Empty set versus immediate gap.** Implemented: an existence-if or a fully named set that matches nothing does not supply a candidate; the next rule is checked; a `*` count failure is a note; a name that cannot be resolved is a gap. The other reading stops as soon as a condition holds and no legal square matches, and does not use a later rule. On `k7/3Q4/2K5/8/8/8/8/8` with memory `('rule', '3.1')` the implemented selector returns 3.5 moves with a note, and the strict reading would gap at 3.1. The five games did not separate the two readings: every starred rule they actually checked supplied one legal move. Not coded as a second file.

**Phase-two exit as a player check.** Implemented: after 2.2, knight distance selects phase three and the absence of knight distance selects 2.1. A target cage skips phase three only because phase three's entry fails. The other reading would treat "skip phase three and proceed to phase four" as an action after any 2.1 or 2.2 move that built a target, including a 2.2 reply that left the queen off knight distance. The 4240 lock-landing moves did not contain such a reply. Not coded as a second file.

### What the five games showed

Under the Black policy in `games.md`, each of the five recorded lines ends in checkmate. None of those White moves loses the queen, returns a gap, or ends the game on a rule whose `expect` is `reply`. Game 2's first move is 1.2 with `expect` `either`, and Black had a reply. That is chess success on five chosen lines, not compliance on every branch, and not a claim about other replies to the tied moves.

### Notes that are not filters

The 1.3/1.4 "at most once" note and the 3.1 "exactly one lock, and this move creates the target" note are explanation. The second note is false of the forced 3.1 positions above. The instructions say a guarantee applies only when play leads you to check the rule, and they say to show both the board and the rule being checked. I do not turn either note into a move filter.

## Main wording points

Three points affected the implementation. Each is a choice I had to make.

**1. What squares 2.2 allows.**

Quotation: "Move the queen to a square on a rank next to Black's king's rank or on a file next to Black's king's file. The queen may move along such a rank or file if she is already on it."

Chosen reading: the destination lies on one of those two ranks or two files, in any queen direction, and it must be safe in the stated sense and must keep the cage corner. The second sentence includes rook-like moves along those lines. It does not cancel diagonals.

Other reading: only a rook-like slide along a neighbouring rank or file. Game 1's second move would drop `a4c6` and keep `a4a6` and `a4e4`. That changes later play whenever the diagonal is the move a caller uses. I did not implement it.

**2. What happens when a condition holds and no legal square matches.**

Quotations: "use the first one that supplies a candidate." "When you reach a rule whose condition holds, it supplies at least one move." "These guarantees add no check for the player."

Chosen reading: "supplies" means at least one legal move the wording names. An empty legal set does not supply, so the next rule is checked. The guarantee is a claim about the method, not an extra test and not permission to invent a move. If the wording names a cage or a square and that object does not exist, the candidate is undetermined and the result is a gap on that rule. I do not repair it with a later rule.

Other reading: the moment the "if" is true and the move is illegal, stop with a gap, even when a later rule has legal moves. Those two procedures differ on `k7/3Q4/2K5/8/8/8/8/8` under memory `('rule', '3.1')`, as described above. They did not differ on the starred rules the five games checked. The games therefore do not show which reading the author relies on once a starred rule misses.

**3. Phase two's exit against 2.2's own continuation.**

Quotations: "Either 2.1 or 2.2 can already have built the target cage. In that case, skip phase three and proceed to phase four." "It adds no check for the player." And 2.2: "After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."

Chosen reading: the player obeys 2.2. "Proceed to phase three" rechecks entry. If a target cage is present, phase three fails and phase four is entered. "Continue with 2.1" does not recheck the phase entry. The exit describes that outcome. It is not a second procedure.

Other reading: after a target-creating 2.1 or 2.2 move, go to phase four even when the reply left the queen off knight distance. That reading would ignore the "otherwise, continue with 2.1" sentence. On the 4240 selected 2.2 moves onto a lock that was not a knight leap from Black, every legal reply was knight distance and kept the target, so both readings go to phase three and then, by the entry check, to phase four. I did not find a line in that pattern where the readings split. The point still changed the code: the token for 2.2 is the knight-distance test, not a target test.
