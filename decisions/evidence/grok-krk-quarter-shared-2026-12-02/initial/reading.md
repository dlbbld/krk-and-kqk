# First reading: KRK quarter-board

The selector is `selector.py`. There is no second reading file. Square names below are the usual chess names. A memory value is the 6-tuple

`(mode, phase, rule, step, kind, locks)`.

`mode` is `enter`, `rules`, or `man`. `phase` is 1–5. `rule` is the rule to resume, or the manoeuvre's rule. `step` is the manoeuvre step about to be played. `kind` is `rareA`, `rareB`, `3.2`, `5.R2`, or `5.F2`. `locks` is `None`, or `(rook lock, king lock, 'R' or 'F')` once phase four has identified them. `start_memory` is `('enter', 1, None, None, None, None)`: checking starts at phase one, and nothing has been carried forward yet.

Command, from this folder:

```text
python selector.py '8/8/8/R7/8/K7/8/k7 w - - 0 1'
python selector.py '<FEN>' "('rules', 3, '3.1', None, None, None)"
```

The first prints the moves from the starting memory. The second resumes at a stored memory.

## Rule account

### How a move is chosen

"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."

"When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate."

"On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."

"An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."

The selector returns every move the wording describes. A star sets `one_move` to true and does not delete extras. "The headings add no instruction," so a heading such as "Shrink" does not add a test.

"Phases go forward only" is a note, and the referral rules have the same effect: a `continue with` pointer and a `proceed to phase N` pointer never name an earlier phase. Memory stores the phase, the resume rule, or the manoeuvre step so a later turn does not start again at phase one.

A manoeuvre is "a sequence of numbered White moves, with a Black reply between successive moves." Its `step` is that number. A rule that is one move has `step` `None`.

`expect` is `reply` when the text continues after a Black reply, and `mate` when the text says the move is mate. No sentence allows both, so `expect` is never `either`.

### Definitions the rules use

King distance is Chebyshev distance: "Compare the file and rank differences. Use the greater number; if they are equal, use that value."

Opposition: "The kings share a rank or file with one square between them." That is a file difference of 0 and a rank difference of 2, or the swap of those.

"Square guarded by our king. A square next to our king, including diagonally." Connected: "Our rook is on a square guarded by our king."

"Square attacked by Black's king. A square next to Black's king, including diagonally."

Quarter cage: the rectangle whose opposite corners are the rook and one board corner, Black's king inside that rectangle and off the rook's rank and off the rook's file, White's king outside the rectangle. "The block's board corner is the quarter cage's corner." A valid quarter cage "does not consist of two times two squares." Size is "the number of squares in the quarter cage."

Black's king off both of the rook's lines lies in one open quadrant, so at most one corner qualifies. A scan of every placement of the three pieces agreed with that quadrant test: zero double cages, and the same rectangle either way. That scan checks the definition. It is not a claim about mating lines.

One-rank: "a valid quarter cage whose squares are contained on exactly two ranks." One-file: exactly two files. One-line: either. A valid cage is at least 2 by 3, so it is one of those or neither, and not both.

King shrink targets, only while a valid quarter cage exists: "the two squares next to the rook towards the quarter cage's corner: one on the rook's file and one on the rook's rank."

For a one-line cage, the rook cage lock is "the square of the quarter cage a knight's move from the quarter cage's corner," and the king cage lock is "the square outside the quarter cage a knight's move from the quarter cage's corner." From a board corner exactly two knight moves stay on the board. One lies in a two-rank or two-file cage and the other lies just outside it. Checked on the one-line cages generated while testing the rectangle, that pair matched the lock squares the selector stores. Rank cages use the R rules and file cages the F rules:

| Corner | One-rank rook lock, king lock | One-file rook lock, king lock |
| --- | --- | --- |
| a1 | c2, b3 | b3, c2 |
| a8 | c7, b6 | b6, c7 |
| h1 | f2, g3 | g3, f2 |
| h8 | f7, g6 | g6, f7 |

A target cage is "a one-line quarter cage with our rook on the rook cage lock square and our king on the king cage lock square."

### Phase one — connect king and rook

Enter if "our king and rook are not connected." Exit state: "our king and rook connected, or checkmate."

The exit sentence is the phase result. It is not read as cancelling a rule that still says what to do after Black's reply. See Findings.

**1.1 Rare corner start.** "If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate."

The condition is the corner plus opposition. The moves are the rare-corner manoeuvre, recorded under that heading below. Candidates are that manoeuvre's current step. There is no tie inside a legal prepare-step or waiting-step that the pattern produced; the mate step can in principle be every rook move onto the named line, and from another rank or file that is one square.

Memory read: the resume pointer, or the manoeuvre step (`rareA` or `rareB`, next step 2 or 3). Memory set: the next manoeuvre step, until the mate.

`rule` `1.1`. `step` 1, 2, or 3. `one_move` true, from the star on each numbered step. `expect` `reply` where the step says "After Black's reply", and `mate` where it says "This is mate."

**1.2 Connect with a valid quarter cage.** "If the rook can move to a square guarded by our king so that there is a valid quarter cage, do so - Then after any Black move, proceed to phase three."

The condition is the word "can": at least one legal rook move to a king-adjacent square after which a valid quarter cage exists. Every such move is returned. The general sentence "any may be chosen" is the tie rule. This rule is not starred.

Memory set: `('enter', 3, ...)`. Phase three's entry is tested on the next turn.

`rule` `1.2`, `step` `None`, `one_move` false, `expect` `reply` ("after any Black move").

**1.3 Connect.** "If the rook can move to a square guarded by our king, do so - Then after any Black move, proceed to phase two."

Same shape as 1.2, without the cage test. It is reached only when 1.1 and 1.2 supply nothing, so in practice its squares are the connecting moves that do not leave a valid quarter cage. The selector still describes 1.3 as every connecting rook move; the earlier rules are what keep those other moves from being chosen together with it.

Memory set: `('enter', 2, ...)`.

`rule` `1.3`, `step` `None`, `one_move` false, `expect` `reply`.

**1.4 Prepare the connection.** "Move the rook to our king's file or an adjacent file, or to our king's rank or an adjacent rank, to a square not attacked by Black's king - Then after any Black move, continue with 1.1."

No "if". Reaching 1.4 means the move is required. Every legal rook move whose destination shares the king's file, an adjacent file, the king's rank, or an adjacent rank, and is not next to Black's king, is a candidate. Several are normal; the rule is not starred. If none exist, the selector returns a gap for 1.4.

Memory set: `('rules', 1, '1.1', ...)`, so the next turn resumes at 1.1 and does not retest "not connected".

`rule` `1.4`, `step` `None`, `one_move` false, `expect` `reply`.

### Phase two — build a valid quarter cage

Enter if "there is no valid quarter cage." A 2×2 quarter cage is not valid, so this entry still holds. Exit state: "a valid quarter cage, or checkmate."

**2.1** uses the same sentence as 1.1, and the same manoeuvre. `rule` is `2.1`. The step, star, and `expect` values are the rare-corner steps'.

**2.2 Build a valid quarter cage.** "If the rook can move to a square guarded by our king which builds a valid quarter cage, do so - Then after any Black move, proceed to phase three."

Candidates: legal rook moves to a king-adjacent square after which a valid quarter cage exists. Same tie behaviour as 1.2. "Builds" is read as "the resulting position has a valid quarter cage." See Inferences.

Memory set: enter phase three. `rule` `2.2`, `step` `None`, `one_move` false, `expect` `reply`.

**2.3 Step the rook off the shared line.** "Move the rook to a square diagonally next to our king - Then after Black's move, if there is a valid quarter cage, proceed to phase three. Otherwise, continue with 2.1."

No "if". Candidates: legal rook moves to a diagonally adjacent square of White's king. The rook travels as a rook; the destination is the diagonal neighbour. Several can exist. The rule is not starred. None produces a gap for 2.3.

The cage test is after Black's reply, unlike 3.1. `after_reply` sees the new board: a valid quarter cage enters phase three; otherwise memory is `('rules', 2, '2.1', ...)`.

`rule` `2.3`, `step` `None`, `one_move` false, `expect` `reply`.

The note "2.3 is played at most once" is outside the playing instructions and is not enforced.

### Phase three — reduce the quarter cage to one line

Enter if "there is no one-line quarter cage." Exit state: "a one-line quarter cage." Checkmate is not named.

"Before checking rules 3.2 and 3.3, determine the king shrink targets from the rook's current square." They are recomputed from the current cage whenever those rules are reached. They are not stored.

**3.1 Shrink.** The star is on the rule. "If the rook can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage. Immediately after moving the rook, check whether there is a one-line quarter cage. If so, proceed to phase four after Black's reply. Otherwise, continue with 3.1 after Black's reply."

The condition is "can". Among legal rook moves to a king-adjacent square that leave a smaller valid quarter cage of the same corner, the candidates are those whose new size is the minimum. Two squares of that same size are both "the move creating the smallest". Both are returned, and a note records that the star met several moves. The note "When 3.1 applies, the rook moves at most two squares" is outside the instructions. A longer move is still returned, with a note.

The one-line test is the position immediately after the rook move, before Black replies. The token remembers which branch was chosen. After the reply, memory is enter phase four, or resume at 3.1.

`rule` `3.1`, `step` `None`, `one_move` true, `expect` `reply`.

**3.2 Shrink with king and rook.** "If our king can move to a king shrink target, perform this two-move manoeuvre."

Step 1: "Move our king to that king shrink target." Every legal king move onto either target is a candidate. While a quarter cage exists, the only squares adjacent to both targets are the rook's square and a square inside the rectangle, and the White king is outside the rectangle, so at most one target is a legal king move. The star is on the step. If both were ever legal, both would be returned.

Memory set: manoeuvre `3.2`, step 2.

Step 2, after the reply: "if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file." One described square. The same rank, or the same file, in the branch that needs a direction, is a gap for 3.2: the word "towards" has no direction. A described square off the board or not a legal rook move is the same gap. The one-line test is again immediate, and the continuation matches 3.1's.

`rule` `3.2`, `step` 1 then 2, `one_move` true on each star, `expect` `reply`.

**3.3 Approach.** "If our king is at king distance two from both king shrink targets, move our king along its rank onto the rook's file, or along its file onto the rook's rank. Either move may be chosen. Then after any Black move, continue with 3.1."

The condition is distance two from both targets. The two destinations are named, and "either move may be chosen" is an explicit tie. The rule is not starred. Each destination is a one-square king move that arrives on the named line. A described move that is not legal is omitted. If the condition holds and neither move is legal, the result is a gap for 3.3, and 3.4 is not used.

The usual square at distance two from both targets is the king's diagonal step away from the corner, next to the rook. Both arrivals are then one-square moves, and both stay next to the rook.

Memory set: resume at 3.1. `rule` `3.3`, `step` `None`, `one_move` false, `expect` `reply`.

**3.4 King waiting move.** The star is on the rule. "If the kings are in opposition, make the only king move that breaks opposition and keeps the rook guarded. Otherwise, move our king into opposition. Then after any Black move, continue with 3.1."

The two branches cover every position, so reaching 3.4 always selects one branch. Opposition branch: every legal king move to a square next to the rook after which the kings are not in opposition. Otherwise: every legal king move that lands in opposition. "The only" and the star are claims about that set. A set of several is returned whole, with a note. An empty set is a gap for 3.4. The other branch is not tried when the `if` was true.

Memory set: resume at 3.1. `rule` `3.4`, `step` `None`, `one_move` true, `expect` `reply`.

### Phase four — build the target cage

"Before deciding whether to enter phase four, identify the rook cage lock square and the king cage lock square for the current one-line quarter cage. These two squares define the target cage. If you enter phase four, use the same two lock squares and the target cage they define throughout the phase."

Entry is decided on the current board. The locks of that one-line cage are stored in memory and reused. Later moves do not recompute them.

Enter if "there is no target cage." If the rook is already on the rook lock and the king on the king lock, entry fails and phase five is entered. Games 2 and 3 do this: the memory says enter phase four, and the move that comes out is a phase-five move. Exit state: "the target cage." Checkmate is not named.

If phase four is entered and the position has no one-line quarter cage, the locks cannot be identified. The entry sentence is still true, because a target cage is a kind of one-line cage. The selector returns a gap named `4` and does not continue into phase five.

"For a one-rank quarter cage, follow 4.R1–4.R4." "Otherwise, follow 4.F1–4.F4." The F rules are the R rules with rank and file swapped. The sentences below quote the R text; the F `rule`, `step`, `one_move`, and `expect` values match, with `4.F1` in place of `4.R1` and `5.F1` in place of `5.R1`.

**4.R1** Star on the rule. "If the rook is not on the rook cage lock square and can move to a square guarded by our king which creates a smaller valid quarter cage with the same quarter cage corner, play the move creating the smallest such valid quarter cage - Then after any Black move, continue with 4.R1."

Same smallest-cage set as 3.1, plus the requirement that the rook is not already on the stored rook lock. "The same quarter cage corner" is the corner of the cage on the board now. A tie at the minimum size returns every such move. Continuation memory keeps the locks and resumes at 4.R1.

`rule` `4.R1`, `step` `None`, `one_move` true, `expect` `reply`.

**4.R2** Star on the rule. "If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so - Then after any Black move, continue with 5.R1."

One destination square. Already standing on it is not a move, so the condition fails and a later rule can apply. Memory set: `('rules', 5, '5.R1', ..., locks)`. The R track is the named rule, not a fresh look at the cage's shape.

`rule` `4.R2`, `step` `None`, `one_move` true, `expect` `reply`.

**4.R3** Star on the rule. "If the kings share a file with one square between them, move our king onto the rook's file, guarding the rook - Then after any Black move, continue with 4.R1."

The condition is file opposition only (4.F3 uses the rank). Candidates: legal king moves to a square on the rook's file and next to the rook. The squares next to the rook on its file are the two neighbours on that file. Both are returned if both are legal. None, while the condition holds, is a gap for 4.R3.

Memory resumes at 4.R1 with the same locks. `rule` `4.R3`, `step` `None`, `one_move` true, `expect` `reply`.

**4.R4** Star on the rule. The three bullets are exclusive:

- "If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square."
- "Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage."
- "Otherwise, move our king one square along its file onto the rook's rank."

"Then after any Black move, continue with 4.R1."

First bullet: one step along the lock's rank, toward the lock's file. The step is one square even when the king is several files away. Game 4 walks d3–c3–b3 this way, and game 5 walks the file track c5–c4–c3 the same way. Already standing on the lock square leaves "towards" with no square: a gap for 4.R4, with no fall-through into the next bullet. An illegal step is the same gap.

Second bullet: every legal diagonal king move to a square next to the rook and outside the current valid quarter cage. The wording's "the square" was a real choice; see Main wording points. No valid cage makes "outside" undefined: a gap. No such move: a gap. Several: all of them, with a note.

Third bullet: one square along the king's file that lands on the rook's rank, so the king is already exactly one rank away. Farther away is a gap. See Main wording points.

`rule` `4.R4`, `step` `None`, `one_move` true, `expect` `reply`.

### Phase five — mate

"Enter this phase whenever you reach it." Exit state: "checkmate."

"For a one-rank quarter cage, follow 5.R1–5.R2. Otherwise, for a one-file quarter cage, follow 5.F1–5.F2." A direct "continue with 5.R1" or "5.F1" resumes on that track and does not redecide it. A fresh entry uses the current cage. Neither shape is a gap named `5`.

**5.R1** Star on the rule. "If Black's king is in the quarter cage's corner, move the rook onto Black's king's rank. That is mate."

The condition is Black's king on the cage's board corner. Candidates: legal rook moves to that rank. From another rank that is the one square on the rook's file. `rule` `5.R1`, `step` `None`, `one_move` true, `expect` `mate` ("That is mate.").

**5.R2** "Perform this two-move manoeuvre."

1. "Move the rook one square along its file to the square guarded by our king." Every legal one-square file step whose destination is next to White's king. Star on the step. Memory: manoeuvre `5.R2`, step 2. `expect` `reply`.
2. "After Black's reply, move the rook onto Black's king's rank. That is mate." Same destination test as 5.R1, unconditional. `step` 2, `one_move` true, `expect` `mate`.

5.F1 and 5.F2 swap rank and file: the rook moves onto Black's file, and the waiting step is one square along the rank.

On every target-cage placement (four corners, rank cage and file cage, both squares Black can occupy inside that cage) the corner square was mate in one by 5.R1 or 5.F1, and the neighbouring square was the waiting step plus mate.

### Rare corner start mate

"Follow A if the kings share a file; follow B if the kings share a rank." Opposition plus a corner puts the kings on exactly one of those.

**A, three-move, when the rook is on the kings' file or an adjacent file.**

1. "Move the rook to file c if the kings are on file a, or to file f if the kings are on file h." The destination is that file on the rook's current rank: the rook move that reaches the file. Star. `expect` `reply`. Next memory: `rareA` step 2.
2. "Move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead." The farther on-board step. If the farther step would leave the board, the other on-board step. If both steps increase the distance and both stay on the board, both are returned. Star. `expect` `reply`.
3. "Move the rook onto Black's king's rank. This is mate." Star. `expect` `mate`.

**A, otherwise.** "Move the rook onto Black's king's rank. This is mate." One step, `expect` `mate`.

**B** swaps rank and file: rook to rank 3 or rank 6, then one square along the rank farther from Black's file, then onto Black's file.

In every legal position of this pattern (rook not already checking Black), the immediate mate was mate, and each three-move line mated on step 3. After each of the first two White moves Black had one legal reply. That matches the note under the manoeuvre. The note is outside the playing instructions; the play is what the steps themselves produced.

### Arrival, occupation, ties, and Black's reply

Already a target cage when phase four is considered: entry fails, phase five starts. Games 2 and 3 reach the one-line cage on the 3.2 rook move with the king already on the king lock. After Black's reply the target cage is still there, phase four is skipped, and 5.F2 mates. The goal was present before the reply and still present after it. The reply in that pair of games moves Black between the two squares of the cage; it does not create the cage from nothing.

Already on a king shrink target: 3.2 asks for a move onto the target, so staying there supplies no 3.2 candidate.

Already on the king cage lock during 4.R4's first bullet, with the rook not yet on the rook lock: "towards" the square the king already occupies has no step. That is a gap if 4.R1–4.R3 have also supplied nothing. The played phase-four lines walk onto the lock from beside it and use 4.R2 or 4.F2 instead.

Ties that the games actually offered are under 1.3, 1.4, and 3.3. The starred rules in those games each offered one move. A starred tie, if a position has one, is returned whole.

## Terms

**One-rank quarter cage and one-file quarter cage.** Defined as cages on exactly two ranks, or exactly two files. The labels are easy to hear as a single rank or file. In the playing text they are used for the defined two-rank and two-file rectangles, including "for a one-rank quarter cage, follow 4.R1–4.R4."

**Valid quarter cage and quarter cage.** The 2×2 block is a quarter cage and is not valid. Phase two's entry is the absence of a valid one, so a 2×2 still enters phase two. The stalemate note is about that 2×2 block. The two terms are distinguished in the definitions and the rules follow the distinction.

**Target cage.** Defined as a position: one-line cage, rook on the rook lock, king on the king lock. Phase four also says the two lock squares "define the target cage" and are kept all phase. During the phase the stored objects are the two squares and the R or F track. The position called a target cage may appear only at the end. The entry test uses the position. The later rules use the stored squares.

**Builds.** In 2.2, not given a separate definition. 1.2 says "so that there is a valid quarter cage." See Inferences.

**Keeps the rook guarded.** In 3.4, not defined beyond the guarding definition. See Inferences.

**The square** in the second bullet of 4.R4 and 4.F4. Singular in the text. The properties named in that bullet can match more than one square. See Main wording points.

No other term in the playing instructions is undefined, defined twice, or used against its definition. Opposition, king distance, connected, guarded, and attacked are defined once and used in that sense. 4.R3's "share a file with one square between them" is the file half of opposition, not a second definition.

## Inferences

1. Only legal moves are candidates. Ordinary chess mechanics. If the rule's condition holds and every square it names is illegal, the selector returns a gap for that rule. It does not treat the empty set as "condition false" and continue. That fall-through ban is the reading required by the task statement, applied to this text's guarantee that a satisfied condition supplies a move.
2. At most one quarter cage. Follows from the rectangle definition, and the placement scan agreed. Not an extra filter.
3. "Move the rook to file c" (and to file f, rank 3, or rank 6) keeps the rook's other coordinate. Ordinary rook movement: one move reaches that file on the current rank only.
4. "Onto Black's king's rank" (or file) is every legal rook move to a square on that line. From the other line, one destination. Ordinary rook movement.
5. 2.2 "builds a valid quarter cage" is tested by the resulting position having one, the same test as 1.2. Method choice. On a fresh entry to phase two there is no valid cage yet, so creating one and "there is one afterwards" describe the same moves. They can differ if play resumes at 2.1 while a valid cage is already on the board.
6. Shrink targets are computed when 3.2 and 3.3 are checked, from the current rook and the current valid cage. The text says to determine them from the rook's current square before those rules. They are not memory.
7. "Keeps the rook guarded" means the king moves to a square next to the rook. Method choice. The implementation does not add a separate test that the rook was guarded before the move. A move that newly stands next to the rook still qualifies. "Breaks opposition" means the position after the move is not opposition.
8. 3.3's "onto" is arrival in one king move. Method reading. A king farther than one square from the line produces a gap. See Main wording points.
9. 4.R4 and 4.F4's diagonal bullet returns every legal move with the stated properties. Method reading. See Main wording points.
10. 3.1 and 3.2 test the one-line cage on the board after the rook move and store the branch. That is the sentence "Immediately after moving the rook". 2.3 tests the cage on the board after the reply. That is "after Black's move, if".
11. Phase-four locks are taken when entry is decided and then stored. That is the phase-four preamble. A referral to 5.R1 or 5.F1 keeps that track. That is the referral paragraph.
12. 5.R1's condition is false when no quarter cage exists, and 5.R2 is then the next rule. Method choice: the missing corner is treated as the `if` failing. The other reading is a gap at 5.R1 because "the quarter cage's corner" has nothing to point at. The played mates all had a cage.
13. Headings are ignored, as the text says. The halfmove clock is not a selection rule. "Within 50 White moves" is a claim about the method, not a candidate filter. Castling and promotion do not arise with these three pieces.
14. Square names inside memory are a representation. Equality follows the squares, the mode, and the resume point.

## Findings

**No observed continuation mismatch.** The task asks for a prominent report when a rule says to continue after Black's reply and the White move ends the game. In the games in `games.md`, in every legal rare-corner position, in all 16 target cages, in a sample of 8000 random legal positions (first decision only), and in every legal position with Black's king in a corner, no selected move with `expect` `reply` was checkmate or stalemate, and every selected move with `expect` `mate` was checkmate. No selected move in that material left the rook where Black could take it.

That is not a claim about every defence. The selector does not delete these moves. A mating or stalemating move whose text still asks for a reply is returned with `expect` `reply` and a note that begins `DEEP RED`. A stated mate that does not mate is returned and noted. Phase one's and phase two's exit lines say "or checkmate", and phase five's exit line is checkmate. Those sentences are not used as a silent exception for a rule that still says "after any Black move". The moves that themselves say "This is mate" or "That is mate" are the ones with `expect` `mate`. Phases three and four do not name checkmate in the exit state. None of their moves in the games ended the game.

One illegal diagram looks like an early mate and was rejected: White king c1, rook a2, Black king a1. The rook already attacks a1, so it is not a position with White to move. It is not counted as a line of the method.

**Starred rules in the same checks each returned one move.** That includes 3.4 (28 positions in the random sample) and the phase-four and phase-five moves in the games. The code still returns a whole tied set. Places a tie would be a real second move, if a position has one:

- 3.1, 4.R1, or 4.F1, two king-adjacent rook moves with the same smallest cage size.
- 3.4, two king moves that both meet the branch.
- 4.R3 or 4.F3, both neighbours of the rook on its line.
- 4.R4 or 4.F4, two diagonal squares outside the cage.
- 3.2 step 1, both shrink targets. With the king outside the cage the geometry allows at most one; the code still returns both if a position has both.
- A mate step with several rook moves onto the named line.

A starred rule that supplies no move returns a gap, not an empty list and not the next rule.

**Latent gaps, not seen on the played lines.** The selector stops with a named gap in these cases. It does not invent a nearer king step, a recomputed lock, or a jump to a later phase.

- Phase four is considered and there is no one-line quarter cage, so the lock squares cannot be identified. Gap `4`. A direct "proceed to phase four" can arrive here if Black's reply has removed the one-line cage that was present immediately after the rook move. On a genuine one-line cage the White king stands outside the rectangle, so the king does not block the rook's inner line, and Black cannot step onto that line or capture a rook guarded by the king. The played "proceed to phase four" positions still had their one-line cage after the reply. The gap remains for a position that does not.
- Phase five is entered and the cage is neither one-rank nor one-file. Gap `5`.
- 3.2 step 2 has no direction because Black shares the coordinate the rook is told to approach, or the one-square step is off the board or illegal.
- 3.3's distance condition holds and neither arrival is a legal king move.
- 3.4's chosen branch has no legal king move.
- 4.R4 or 4.F4's first bullet: the king is already on the lock square, or the one-square step is illegal.
- 4.R4 or 4.F4's second bullet: no valid cage, or no diagonal outside guarding square.
- 4.R4 or 4.F4's third bullet: the king is more than one square off the rook's line, or the arrival square is illegal.
- 1.4 or 2.3 has no legal destination of the kind the sentence names.
- A rare-corner prepare square cannot be reached in one rook move.

**2.2's verb.** "Builds" and 1.2's "so that there is" are different words. The implemented test is the resulting position. A resume at 2.1 with a cage already present would accept a move that leaves some valid cage, including one that was already there in another sense of "builds".

**Notes outside the instructions.** "2.3 is played at most once" and "the rook moves at most two squares" under 3.1 are not selection rules. The games do not play 2.3. Their 3.1 rook moves travel one square, except `d5f5` in game 2, which travels two. The rare-corner note about Black's single reply held on the legal positions of that pattern, as reported above.

## Main wording points

**1. The second bullet of 4.R4 and of 4.F4.** "Move our king diagonally to the square that guards the rook and is outside the valid quarter cage."

I had to decide what "the square" picks out. The reading in the selector is: every legal diagonal king move to a square next to the rook and outside the current valid quarter cage. Another reading picks one square from the rook alone, for example the square just outside the cage next to the rook and nearer the king lock, and plays that even when the king cannot reach it diagonally in one move. Where several squares match, the first reading returns all of them and the star's "exactly one" claim fails; the second returns one and may name a square the king cannot move to. In game 4 the bullet produced the single move `f2e3`. The sample positions I inspected also produced one move. The two readings did not diverge on those positions. The choice still matters for a king on the rook's rank and farther from the rook: this reading gaps, and a "step toward a canonical square" reading would move.

**2. "Towards" in the first bullet of 4.R4 and 4.F4, and "onto" in the third.** First bullet: "move our king one square along that rank towards the king cage lock square." Third: "move our king one square along its file onto the rook's rank." The file track swaps the words the same way.

I had to decide whether "onto" means the same one-step approach as "towards". The reading in the selector is that they differ. "Towards" is one square in that direction, from any distance, which is what games 4 and 5 play (`e3d3`, then `d3c3`, and `c5c4`, then `c4c3`). "Onto" means that one square lands on the line, so the king is already one square away. A sample position, White king d1, rook c2, Black king a1, plays `d1d2` under 4.R4, and both readings agree because the king is already one rank away. Another reading treats the third bullet as one square toward the line from any distance. The games never put the king more than one square off the line in that bullet, so they do not separate the readings. Under the other reading a distant king would step closer; under this one the selector gaps.

**3. 3.4's "only" move.** "If the kings are in opposition, make the only king move that breaks opposition and keeps the rook guarded. Otherwise, move our king into opposition."

I had to decide what to return when the description fits more than one legal move. The selector returns every legal king move that meets the branch, with `one_move` true. Another reading would call several moves an instruction gap, because "the only" had failed, or would add a tie-break the sentence does not give. In the 3.4 positions in the 8000-position sample the set had one move, often because the other square next to the rook was next to Black's king and illegal. The readings did not diverge there. They diverge on the first position where two legal squares both qualify: this selector plays both, and the gap reading plays neither.

The timing of 3.1's one-line test was clear: "Immediately after moving the rook", and only then "after Black's reply". The ban on returning to an earlier phase was clear from the referral sentences and the note that phases go forward only.
