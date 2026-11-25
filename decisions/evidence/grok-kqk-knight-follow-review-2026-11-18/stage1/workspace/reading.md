# Reading: KQK knight follow

The method is implemented literally from `instructions.md`. `python-chess` 1.11.1 supplies legality and terminal detection only. It does not choose among tied moves, add a safety filter, or replace a written rule.

A missing move, where a rule's own condition holds, returns a labelled `instruction-gap` and stops. The code does not fall through to a later rule, the first legal move, or a nearest table row.

The five demonstration games in `games.md` all end in checkmate. That is a chess result for those starts under the stated tie-breaks and Black replies. It is not a claim about every legal position, and it is not full instruction compliance. Two findings remain open: the general guarantee fails for rule 3.2 on a concrete position, and the one-line lock-square definition disagrees with itself on a 2×2 cage. Scoped checks found no continuation mismatch of the kind marked deep red below. The sentence that mate arrives within 50 White moves, whichever permitted move is chosen, was not certified.

Run the interpreter with:

```text
python3 kqk_knight_follow.py check
python3 kqk_knight_follow.py candidates --fen FEN [--memory SPEC]
python3 kqk_knight_follow.py games
```

Memory specs are `phase:1` through `phase:4`, `rule:1.1` (or any other rule number), and `after:1.2`.

## Rule account

### How a position is followed

Quoted control text:

> Text introduced by **Note** provides explanation outside the playing instructions.

> Each rule begins with a bold heading that describes its purpose. The heading adds no instruction.

> Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check.

> When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate.

> On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen.

> An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player.

> **Exit state** describes the position in which a phase is left: the position after Black's reply to the phase's last White move. A phase that can end the game says so in its exit state. It adds no check for the player.

The note that phases go forward only is outside the playing instructions. The entry procedure already only proceeds to a later phase. The implementation never sends play back to an earlier phase.

The only method memory is the continuation pointer:

- `enter phase N` — check that phase's entry, then later phases, then take the first rule that supplies a candidate.
- `continue at rule X` — start at X inside its phase and do not recheck the phase entry.
- `after 1.2` — if a valid quarter cage is present, enter phase 2; otherwise continue at 1.1.
- `finished` — 1.1 or 2.1 produced checkmate.
- `no continuation stated` — 4.2's move was not checkmate. Selection stops.

Cages, lock squares, and king-free lines are recomputed from the position. They are not stored.

A fresh position starts at phase 1, as in "Start with the first phase."

Rules marked (*): 3.1, 3.2, 3.3, 3.5, 4.1, 4.2. The mark is recorded and tested. Every move the wording allows is returned. Rules 1.1, 1.2, 1.3, 2.1, 3.4, and 3.6 are choices: several candidates may be returned, and any may be played. Rule 2.1 is a choice only among moves that share the smallest cage size.

A rule returns one of three results:

- condition false: try the next rule in the current pass;
- one or more candidates: stop and return all of them;
- condition true, or the rule unconditional, but the required move is absent or undefined: `instruction-gap`, and do not try a later rule.

The playing text also says: "The instructions guarantee that a rule whose condition holds supplies at least one move" and that one pass supplies a move. Where that fails, the gap result is the implementation. See Findings.

### Definitions the rules use

**Square guarded by our king.** "A square next to our king, including diagonally." Implemented as Chebyshev distance 1. The queen's attacks are not included.

**Free corner.** "An unoccupied board corner." Corners are a1, a8, h1, and h8.

**Knight distance.** "A knight on our queen's square would attack Black's king." Implemented as file and rank differences (1, 2) or (2, 1). The same test is used for "a knight's move from its corner" in the valid-cage definition.

**Quarter cage.** The rectangle whose opposite corners are the queen's square and a board corner, including both, when Black's king occupies a square of that block off the queen's rank and file and the white king is outside the whole block. The block's board corner is the cage corner.

**Valid / invalid.** Valid when the queen is not a knight's move from that corner. Invalid when it is. The note that an invalid cage is 2×3 or 3×2 is explanation. Validity is the knight-move test, not a size test.

**Size.** The number of squares in the rectangle. Smaller means fewer squares.

**One-rank / one-file / one-line.** A valid cage on exactly two ranks, exactly two files, or either. A 2×2 cage meets both tests. See Terms.

**Queen cage lock squares.** The eight table rows. Each corner has two lock squares.

**Support mating square and mating square.** The table cells in the row of the cage's lock square. The mating-square sentence, "The square diagonally next to the quarter cage corner," matches every row (b7, g7, b2, g2). The note that the support square is a knight's move from the corner also matches every row. The table is what the code reads. The note is not a filter.

**Target cage.** "A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner." Implemented as a valid cage whose `(corner, queen square)` pair is a table row. Each such cage has size 8.

**King-free edge line.** Rank 1, rank 8, the a-file, or the h-file, with neither king on it. Corners belong to the line. The note says a king on the other edge through a corner does not affect the chosen line. A corner square is therefore a legal destination when at least one of its two lines is king-free. Games 4 and 5 use this: from queen a5, white king a6, black king a8, `Qa1` is legal because rank 1 is king-free, although the a-file contains the white king.

**Queen cage lock square of a one-line quarter cage.** Defined, and not used to choose a move. Rule 3.1 names both lock squares of the corner the black king occupies. A target cage's queen is already on a table lock, so the row is `(corner, queen square)`.

### Mating clauses

Two different delegations occur.

Rules 1.1 and 2.1 say: "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two" (phase three for 2.1). "Produces mate" is ordinary checkmate, detected by `python-chess`. Checkmate ends the method. Any other game end under these rules is a continuation mismatch: neither "we are finished" nor "after any Black move" can be followed. The rules do not give a separate mating procedure. The mate, when it happens, is the cage-building or cage-shrinking move itself.

Rule 4.2 says: "Move the queen to the mating square. This is mate." The square is the table's mating square for the target cage. The claim is tested the same way. If the move is checkmate, the phase exit "checkmate" is fulfilled and there is no Black reply. If the move is legal and is not checkmate, the rule states no continuation, and the code returns an unspecified-continuation gap. It does not invent a next rule. On the finite set of legal target cages described under Findings, that queen move was checkmate in every enumerated case.

No other rule authorizes the game to end.

### Phase one — build a quarter cage

**Enter if:** "there is no quarter cage or there is an invalid quarter cage."

**Exit state:** "a valid quarter cage, or checkmate." The exit describes the position after Black's reply to the phase's last White move. It adds no extra check that changes the move. The game log compares the position after Black with this sentence and does not alter the stored continuation.

**1.1 Build a quarter cage.** Choice, not (*).

> If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage, play it.

The condition is existential. Zero such moves means the rule does not apply. Every legal queen move to a guarded square, or to a square not next to the black king, after which a valid quarter cage exists, is returned. Different cage sizes are all returned. The rule does not say to take the smallest. On `8/8/8/4k3/8/8/8/4K2Q w - - 0 1` the five candidates build cages of sizes 40, 48, 36, 56, and 49.

"Build" is read as: the position after the move contains a valid quarter cage. That reading also covers a resume at 1.1 when a valid cage is already present.

Memory set: if the move is checkmate, finished; otherwise enter phase 2 after any Black move.

**1.2 Reach a king-free edge line.** Choice, not (*).

> If the queen is neither in a corner nor on a king-free edge line, move it to any king-free edge line, to a square not attacked by Black's king, including a corner.

The condition is the queen's location only. Guarded-but-attacked squares are excluded. The "or guarded by our king" permission from 1.1 is not in this sentence. Every legal queen move onto a square of any current king-free edge line, not next to the black king, is returned.

If the condition holds and no such legal move exists, the result is `instruction-gap [1.2]`. There is no fall-through to 1.3.

Memory set: after Black's move, if there is a valid quarter cage, enter phase 2; otherwise continue at 1.1. That branch is stored and resolved on the next White turn. The rule does not authorize termination.

**1.3 Reach a corner.** Choice, not (*). Unconditional once reached.

> Move the queen to any free corner not attacked by Black's king.

Every legal queen move to an empty corner not next to the black king is returned. Zero such moves is `instruction-gap [1.3]`.

Memory set: after any Black move, continue at 1.1. No termination authorization.

### Phase two — shrink the quarter cage

**Enter if:** "there is a valid quarter cage and a queen move to a square guarded by our king or a square not attacked by Black's king can make a smaller valid quarter cage with the same quarter cage corner."

More than one valid cage makes "the same quarter cage corner" undefined, so phase entry returns `instruction-gap [phase 2]`. Geometry of one black king off the queen's lines yields at most one such block. The gap is the behaviour if that ever fails.

**Exit state:** "a smaller valid quarter cage, or checkmate."

**2.1 Shrink as much as possible.** Choice among ties at the smallest size. Not (*).

> Move the queen along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black's king to make the smallest valid quarter cage available with the same quarter cage corner.

"Along its rank, file or diagonal" is ordinary queen geometry. Legal queen moves are exactly those slides. Every safe move that produces the minimum size among smaller valid same-corner cages is returned. A smaller cage that is not of that minimum size is not a candidate.

If phase entry holds, a shrink exists, so an empty 2.1 result would be a gap rather than a skip. The rule is the only rule of the phase.

Memory set: if the move is checkmate, finished; otherwise enter phase 3 after any Black move.

A target cage can still be shrinkable. Phase 2 is tested before phase 4. On `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1` the queen is on d7, the black king is on a8, and the white king on b6 guards b7. The fresh scan selects 2.1 `Qb7`, which is checkmate. Rule 2.1 authorizes finishing. Phase 4 is not entered. The only smaller valid same-corner cage than a size-8 target is the 2×2 with the queen one diagonal step toward the corner. A 2×3 or 3×2 rectangle is invalid.

On `k7/3Q4/8/8/8/8/8/6K1 w - - 0 1` the same 2×2 square b7 is next to the black king and is not guarded by the king on g1, so the shrink is not a legal safe move. Phase 2's entry fails and phase 4 plays. That is game 2.

After `Qf3` and `Kd4` in game 1, the cage has size 36 and the only smaller safe size is 35, by `Qe2`.

### Phase three — reach the target cage

**Enter if:** "there is no target cage."

A fresh scan reaches phase 3 when a valid cage exists, no safe shrink of that same corner exists, and the queen is not on a lock square of that corner. A continuation can also resume at 3.1, 3.2, or another rule of this phase without rechecking the entry. Resume is how 3.1 is reached in the intended corner finish: the fresh corner scan's printed terminals were mates by 1.1 and 2.1, and this reading does not claim that a fresh scan never selects 3.1.

**Exit state:** "the target cage." The exit is the position after Black's reply to the move that leaves the phase. Rules 3.1, 3.4, and 3.5 leave toward phase 4 only when their own continuation says the target cage exists after White's move (3.1 always continues at 4.1; 3.4 and 3.5 do so only when the move has just created a target). The log checks that the target is still present after Black. It does not change the continuation.

**3.1 Corner finish.** (*).

> If Black's king is in a corner, move the queen to a queen cage lock square of that corner.

Both table squares of that corner are eligible. There is no safety filter and no "not attacked" clause. Every legal queen move to either lock square is returned. The note that exactly one lock is reachable and that the move creates the target cage is outside the instructions. It is not a filter. Zero legal moves while the black king is in a corner is `instruction-gap [3.1]`. The (*) claim is then false for that position. No such position was returned by the checks listed under Findings. This reading does not treat the note as proved for every method-reached position, because the five games never selected 3.1.

Memory set: after any Black move, continue at 4.1. No termination authorization.

**3.2 Invert from edge rank.** (*).

> If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king.

**3.3 Invert from edge file.** (*). The same sentence, with rank and file swapped.

"Edge rank" and "edge file" are undefined. The implemented reading is board rank 1 or 8, and file a or h. See the third wording point.

"At knight distance" uses the definition above, between queen and black king. The destination is another square on that file (3.2) or rank (3.3) that is at knight distance from the black king. A queen already on an edge rank and an edge file, including a corner, is handled by 3.2, because 3.2 is checked first.

There is no safety filter. Every legal queen move to such a square is returned. On one file, at most one other square is at knight distance from a given king, so the wording yields at most one destination. If the condition holds and that move is illegal or off the board, the result is `instruction-gap [3.2]` or `[3.3]`. There is no fall-through from 3.2 to 3.3.

Memory set: after any Black move, continue at 3.1. No termination authorization. The rule does not say to keep the cage or its corner.

**3.4 Restore knight distance.** Choice, not (*).

> If the queen is not at knight distance and you can move it to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it.

"You can" is part of the condition. No cage, several cages, or no such move: the rule does not apply, except that several cages are `instruction-gap [3.4]` because "the same quarter cage corner" is undefined. There is no size limit. The cage may grow. There is no safety filter. Every legal queen move to a knight-distance square that leaves a valid cage of the same corner is returned.

Memory set, per candidate: if the position after White's move contains a target cage, continue at 4.1 after any Black move; otherwise continue at 3.1. No termination authorization.

**3.5 Follow.** (*).

> If the queen is at knight distance and you can move it to another square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it.

Same candidate set and same per-candidate continuation as 3.4, except the queen must already be at knight distance, and the destination must be another knight-distance square. "You can" fails: the rule does not apply. Several moves: all are returned, and the (*) claim fails for that position. The five games' 3.5 turns each had one candidate (`Qd1`, `Qc4`, `Qb5` in game 1, and `Qd7` in game 3).

**3.6 King waiting move.** Choice, not (*). Unconditional once reached.

> Move our king to any square outside the valid quarter cage.

"Any square" is every legal one-step king move whose destination lies outside the unique valid cage. No cage is `instruction-gap [3.6]` ("outside the valid quarter cage" is undefined). Several cages is a gap. Zero legal outside moves is a gap.

Memory set: after any Black move, continue at 3.1. No termination authorization.

Game 1 reaches 3.6 with three king moves, `Kf2`, `Ke2`, and `Kf1`. Game 3 reaches it with five, `Kc5`, `Ka5`, `Kc4`, `Kb4`, and `Ka4`.

### Phase four — mate

**Enter if:** "the target cage is present."

Several target cages would make the support and mating squares undefined (`instruction-gap [phase 4]`). Each lock square appears in one table row, and the queen has one square, so a position has at most one target cage.

On a fresh scan, a shrinkable target is taken by phase 2 before this entry is tested. A continuation at 4.1 does not recheck phase entry, so a shrink that becomes available later is not redirected to phase 2. In game 2 the white king walks from g1 to b6 under repeated "continue at 4.1". The queen move `Qb7` is then played by 4.2. Phase 2 would have played that same queen move had the position been rescanned once the king guarded b7. The stored continuation forbids that rescan.

**Exit state:** "checkmate."

> Use the support mating square and mating square of the target cage.

**4.1 Reach the support mating square.** (*).

> If our king is not on the support mating square, move it one square, staying outside the valid quarter cage.

If the king is already on the support square, the condition is false and 4.2 is checked. The continuation "continue with 4.1" is what makes 4.2 reachable: 4.1 does not apply, and the next rule in the same pass does.

If there is no target cage, the support square is undefined and the result is `instruction-gap [4.1]`. There is no fall-through to 4.2 in that case.

The two branches:

> If our king shares the support mating square's rank or file, step along that line towards it.

One step toward the support square. If that square lies inside the cage, the branch states no alternative: `instruction-gap [4.1]`.

> Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or a file, staying outside the valid quarter cage.

The orthogonal alternative is read only when the diagonal step would enter the cage. If the diagonal square is outside the cage and is not a legal chess move, the result is a gap. The code does not substitute an orthogonal step. If the diagonal would enter, every straight step toward the support square that stays outside the cage is returned. The sentence is singular and the rule is marked (*). Returning every square the wording describes is the task's tie rule. See the second wording point.

A white king inside the cage cannot "stay outside" it. That position is `instruction-gap [4.1]`. A quarter cage's definition already places the white king outside the block, and a 4.1 move is required to stay outside, so this gap is a guard for a position the preceding method move does not produce.

On `k3K3/3Q4/8/8/8/8/8 w - - 0 1` the queen is on d7, the black king on a8, and the white king on e8. The diagonal step toward b6 is d7, inside the cage. The horizontal step d8 is inside the cage. The only straight step that stays outside is `Ke7`. The fresh scan returns that single 4.1 candidate.

Memory set: after any Black move, continue at 4.1. No termination authorization. When the king stands on the support square, this condition fails and 4.2 supplies the move.

**4.2 Mate.** (*).

> Move the queen to the mating square. This is mate.

The unique table square is the destination. Zero legal queen moves to it is `instruction-gap [4.2]`. One legal move is returned. If it is checkmate, the method is finished because the rule says so. If it is not checkmate, selection stops with an unspecified continuation. The five games and the target-cage enumeration hit the checkmate case only.

### Arrival, occupation, ties, and a goal after Black's reply

**Already a target.** Game 2 starts with queen d7, black king a8, white king g1. The size-8 target cannot be shrunk by a safe move. The fresh scan selects 4.1. The scripted position `1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1` starts with the white king already on the support square b6 and the black king on b8. The fresh scan selects 4.2 `Qb7`, and the move is checkmate. The neighbouring position with the black king on a8 is the 2.1 mate described above, because phase 2 can shrink.

**Arrival on a target.** Rules 3.4 and 3.5 set the continuation to 4.1 only for the candidate that leaves a target cage after White's move. Game 1's `Qb4`, game 3's `Qd7`, and games 4 and 5's `Qd7` are those arrivals. Game 3's first move has `Qd7` available under 1.1, which would also put the queen on the lock square, and the smallest-UCI tie-break plays `Qc6+` instead. Rule 1.1 does not prefer the target.

**Ties.** Game 1's 1.1 returns five builds of unequal size. Games 4 and 5 share a three-way 1.2 tie and play different members of it. Game 5's following 1.1 returns two moves, `Qh7` and `Qf7`. Game 1's 3.6 returns three king moves. Game 3's 3.6 returns five. Starred rules in these games each returned one move on the turns where they applied. The finite 4.1 enumeration below found no target cage with two legal straight steps.

**A goal reached by Black's reply.** Rule 1.2 stores a branch that depends on the position after Black. In games 4 and 5, `Kb8` leaves no valid quarter cage, so the next White turn resumes at 1.1. The other branch, "if there is a valid quarter cage, proceed to phase two," is not the branch those two replies take. A checked side line of the same start, with central Black replies, is recorded in `games.md`: after 1.1 `Qh7`, Black plays `Ka8`, phase 1's exit holds, and 2.1 then plays `Qb7` mate. Black's reply is what places the king in the corner. The mate itself is White's 2.1 move, and 2.1 authorizes it.

## Terms

**Edge rank and edge file.** Used in 3.2 and 3.3. Not defined. "King-free edge line" is defined, and it names rank 1, rank 8, the a-file, and the h-file, but it also requires neither king on the line. Rules 3.2 and 3.3 do not repeat that king-free test. The implemented reading uses the four outer lines and ignores whether a king stands on them. A cage-boundary reading is the competing reading in wording point 3.

**Queen cage lock square of a one-line quarter cage.** Two sentences:

> For a one-rank quarter cage, the queen cage lock square of its quarter cage corner on the queen's rank. For a one-file quarter cage, the queen cage lock square of its quarter cage corner on the queen's file.

A 2×2 cage is both one-rank and one-file, so both sentences apply and they name different squares. For corner a8 and queen b7, the rank-7 lock of a8 is d7, and the b-file lock of a8 is b5. Move selection does not use this term. See Findings for why a legal White-to-move 2×2 cage does not occur.

**Build.** Not given a separate definition. Read as "the position after the queen move contains a valid quarter cage."

**Attacked by Black's king.** Not defined as a phrase. Read, from ordinary chess, as a square next to the black king, including diagonally. The same neighbourhood as "guarded by our king," applied to the other king.

**Along its rank, file or diagonal.** Not an extra method filter. It restates how a queen moves.

**This is mate / produces mate.** Ordinary checkmate.

**Any Black move.** The continuation waits for a legal Black reply and then applies the stored pointer. It does not rank Black's moves.

**Free corner, knight distance, quarter cage, valid, invalid, size, one-rank, one-file, one-line, target cage, king-free edge line, support mating square, mating square.** Defined as quoted in the rule account, and used in that sense. "Smaller" is defined as fewer squares and is used that way.

**Square guarded by our king.** Defined as neighbourhood. It is not used to mean "attacked by White," which would pull in the queen.

## Inferences

Each item is something the text does not spell out as a procedure, or a choice about what the code does at a hole. Ordinary chess mechanics are marked as such. Unresolved items stay unresolved.

1. **Guarded and attacked squares are Chebyshev distance 1.** Ordinary reading of "next to" and of a king's move. The queen is excluded on purpose, because the definition names the king.
2. **Knight distance is (1, 2) or (2, 1).** Ordinary chess.
3. **Legal moves are chess-legal queen or king moves.** The domain is "any legal position" of king and queen versus king, White to move. `python-chess` drops moves that leave the white king in check or that are otherwise illegal. This is ordinary chess, not an added safety preference.
4. **A queen on a board corner forms no quarter cage.** The opposite-corner rectangle is the whole board, so the white king is inside it. This follows from the definition. Checked on `k7/8/8/8/8/8/8/Q3K3 w - - 0 1`, which yields no quarter cage.
5. **At most one quarter cage.** One black king has one open quadrant relative to the queen. The code still gaps if more than one valid cage, or more than one target, appears. That gap did not arise in the checks below.
6. **A 2×2 cage is illegal with White to move.** The only square of a 2×2 block off the queen's rank and file is the opposite corner, diagonally next to the queen, so the black king would be in check. This is ordinary chess plus the cage definition. It is why the 2×2 lock-square clash does not arise on White's turn. It is not used to delete candidates.
7. **The only smaller valid cage than a size-8 target of the same corner is that 2×2.** A 2×3 or 3×2 block is a knight's move from the corner, hence invalid. Combined with item 6, a legal target cage has no safe shrink while the black king attacks the 2×2 square and the white king does not guard it. Phase 4 is then reached on a fresh scan. This is geometry used to understand phase entry, not an extra filter in 2.1. Rule 2.1 still searches moves and compares sizes.
8. **"Build" includes any move that leaves a valid cage.** Including when 1.1 is resumed and a valid cage already exists. Method reading of an undefined verb. If "build" meant only "create a cage where none exists," a resumed 1.1 in a position that already had a cage would not apply. The five games resume 1.1 only from 1.2's no-cage branch, where the verb is unambiguous.
9. **Edge rank and edge file mean the board rim.** Method choice. Wording point 3.
10. **3.2 and 3.3 destinations are other squares.** The queen is already at knight distance. "Move ... to knight distance" is read as a different square on the stated line. Ordinary reading of "move." At most one other square lies on that line. That bound is geometry, not a cap written in the rule. The code returns every legal match.
11. **"You can" in 3.4 and 3.5 is the condition, not a guarantee.** Zero moves means the rule does not apply. This follows the existential wording. It is different from 3.2, whose "if" is the edge and the knight-distance test, after which the move is imperative.
12. **No safety filter is added to 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 4.1, or 4.2.** The text is silent, so the code is silent. Ordinary "do not hang the queen" is not applied. On White's turn in this material, a legal position does not have the black king next to the queen: that would be check against the side not to move. Knight-distance destinations are not next to the black king. Rule 3.1's lock is a (2, 1) step from the corner the black king occupies. These are reasons the played moves were legal. They are not extra filters.
13. **4.1 returns every orthogonal square that stays outside when the diagonal would enter.** Method choice under the tie rule. Wording point 2. The finite enumeration found no legal target cage where two such squares were both legal.
14. **4.1 does not replace an illegal diagonal, or a same-line step into the cage, with a different step.** The text states no alternative. Stopping is the gap rule from the task, applied to those sentences. The target-cage enumeration found no legal position where the prescribed step failed.
15. **Checkmate is the only authorized White termination, and only in 1.1, 2.1, and 4.2.** Other endings fail the continuation sentence. This is the task's continuation audit applied to the written clauses. It is not a chess rule added to move choice.
16. **A Black reply that ends the game fails "after any Black move, continue,"** because the continuation cannot be played. Capture of the queen leaves king versus king, which is a draw by insufficient material. The code records that separately from a White move that itself ends the game. No such reply occurred in the five games or the side line. Unresolved outside those lines.
17. **Halfmove clock starts at 0,** as the instructions assume. Fifty-move detection is `python-chess`: a claim is available at halfmove clock 100, and checkmate is reported ahead of that clock. White's 50th move, with no capture, is halfmove 99, so a mate on that move still precedes a fifty-move claim. This arithmetic is ordinary chess used only to notice a draw. It is not a certificate that mate arrives by move 50. The demonstration driver stops after 50 White moves and records that the cap was hit. That cap is not a method rule. None of the five games approached it.
18. **Demonstration choices are not method rules.** Smallest UCI and largest UCI pick among returned candidates. Black's "stay" policy, defined in `games.md`, picks Black's reply. Neither is read from the instructions.
19. **Phase-exit comparison does not change the move.** If a 1.1 move is not mate and Black's reply leaves no valid cage, the log says the exit sentence failed and the stored order is still "enter phase 2." That mismatch did not occur in the five games.
20. **A black king inside a valid cage cannot step outside in one move except by capturing the queen.** The inner edges are the queen's rank and file. Those lines are empty and attacked by the queen, because the white king is outside the rectangle and does not block them. The other two edges are the board edge. A king step from inside lands on the queen's rank or file, or captures the queen, or stays inside. Combined with item 12, a method move that leaves a valid cage does not offer an unprotected adjacent queen, so the cage is still present after a legal Black reply that does not capture. This is an argument from the definitions and ordinary chess. It explains why the phase-1, phase-2, and phase-3 exit sentences held in the five games. It is not a filter in the selector, and it is not a proof over positions this session did not inspect. Whether some 3.2 or 3.3 move can destroy the cage is unresolved. Those rules do not say to keep it. If one did destroy it, and the black king were not in a corner, continuation at 3.1 would fail its condition and 3.6 could later gap for lack of a cage. Game 1's 3.2 `Qd3` left a valid cage. No destroying case is recorded here.
21. **Whether rule 1.2 can have a true condition and zero destinations is unresolved.** Opposite-corner kings are the obvious way to remove every king-free edge. No such instruction-gap was hit in the five games. The code gaps if it occurs.
22. **Whether 3.1, on a position the method actually reaches, can return zero moves or two moves, or can fail to leave a target, is unresolved.** The note claims exactly one reachable lock and a created target. The note is not implemented as a check. The five games never selected 3.1. The corner one-ply printout does not list non-terminal rule choices, so it does not settle this.
23. **Whether 3.6 can be repeated, under permitted choices and Black replies, until a fifty-move draw is unresolved.** No such loop is in the five games. The fifty-move sentence is neither proved nor refuted.
24. **A legal stalemate by a selected method move is unresolved outside the checked lines.** None appears in the five games, the side line, the scripted positions, or the corner one-ply printout.

## Findings

### The guarantee fails for rule 3.2

The playing text says:

> The instructions guarantee that a rule whose condition holds supplies at least one move.

Rule 3.2 says:

> If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king.

Position: `Q7/8/1k6/8/K7/8/8/8 w - - 0 1`. Queen a8, black king b6, white king a4. The position is legal. The queen stands on rank 8 and is a knight's move from b6. The only other knight-distance square on the a-file is a4, occupied by the white king.

Required memory for this failure: continue at rule 3.2. Calling rule 3.2 on that position returns:

`instruction-gap [3.2]: the queen is at knight distance on the stated edge, but no legal queen move along its file ends at knight distance from Black's king`

No candidate is produced, so there is no continuation to 3.1. The code does not fall through.

A fresh scan from phase 1 does not ask 3.2. The queen is in a corner, so it forms no quarter cage, phase 1 applies, and 1.1 returns two moves, `Qd5` (`a8d5`) and `Qa5+` (`a8a5`). The gap is a counterexample to the guarantee that a true condition supplies a move. It is not a gap the fresh selector hits on this position. This session did not find a line, played by the method, that resumes at 3.2 and then gaps. Rule 3.3 uses the same sentence shape and the same gap behaviour. A separate 3.3 position was not required once 3.2 had failed the shared guarantee.

### The one-line lock definition names two squares on a 2×2 cage

Quoted above under Terms. For corner a8 and queen b7, "on the queen's rank" names d7 and "on the queen's file" names b5. Both sentences apply because a 2×2 cage is one-rank and one-file.

That term is not consulted when choosing a move. Rule 3.1 uses both lock squares of the occupied corner. A target row is selected by the queen's actual square.

The clash does not arise with White to move. In the 2×2 block the only off-line square is the opposite corner, diagonally next to the queen, so the black king is in check. A diagram with queen b7 and black king a8 is illegal for White to move and is not used as an example. The finding is a definition that disagrees with itself on a cage the legal domain excludes. It is unresolved as wording. It does not change the candidate sets in legal White-to-move positions.

### Continuation and exit checks: no concrete mismatch found

Scope of what was actually checked. This is not a census of KQK, and it is not a success rate.

- The five games in `games.md`, and the three-move side line with central Black replies. Every White move that ended the game was checkmate under 4.2 or, in the side line and the scripted position, under 2.1. Those rules authorize finishing. The games contain no `Finding:` line. Phase-exit notes report the exit sentence holding after 1.1, after 2.1, and after the phase-3 move that continues at 4.1. Rules 1.2 and 1.3 do not authorize mate. Their played continuations in games 4 and 5 had a Black reply.
- `python3 kqk_knight_follow.py check`, re-run while writing this document. Scripted mates: 2.1 `Qb7` on `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1` and 1.1's unequal sizes; 4.2 `Qb7` on `1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1`; 4.1 `Kf2` from g1; 4.1 `Ke7` from e8; the 3.2 gap above. The finite target-cage enumeration (every table row, every legal black-king square inside that cage, the white king on the support square and on every other legal outside square) printed: `Target-pattern 4.2 non-mates: 0. 4.1 gaps with king off the support square: 0. 4.1 multiple candidates: 0. En prise queen while the support square does not defend it: 0.` The corner one-ply scan, black king fixed on each corner and the queen and white king on every other legal pair, printed two terminal examples and nothing else: `k7/8/K7/8/8/8/8/1Q6 w - - 0 1` mates by 1.1 `Qb7`, and `k7/8/2K5/8/8/8/8/1Q6 w - - 0 1` mates by 2.1 `Qb7`. Both authorizations are `if_mate_finished`. The scan would have printed a stalemate, a selector gap, or a starred rule with several moves. It printed none. It does not list non-terminal selections.

No checked White move ended the game without authorization. No checked line is offered as a deep-red specimen, because none was found. Full instruction compliance is not claimed: the 3.2 guarantee finding and the 2×2 definition clash remain, and the 50-move sentence was not tested over all starts or all permitted choices.

Rules whose continuations require a Black reply, and which do not authorize mate, are 1.2, 1.3, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, and 4.1. In the games, 1.3, 3.1, and 3.3 were not selected. Their continuation sentences were not exercised by those games. The corner scan and the target enumeration cover 4.1 and 4.2 on the mating pattern, and they cover fresh scans with the black king in a corner. They do not cover every earlier phase.

### What these checks do not settle

- The 50-move claim, for every legal start and every permitted White choice.
- A method-reached position where 3.1 returns no move or two moves.
- A 1.2 position whose condition holds and whose destination set is empty.
- A 3.2 or 3.3 move that destroys the cage and later gaps at 3.6.
- A stalemate, a queen capture, or a fifty-move draw under the method.
- A 4.1 position with two legal orthogonal steps. The enumeration found none, which means the "return all" reading and a "pick one" reading had the same candidates on that finite set. The code still returns all, because the wording allows each square that stays outside.

## Main wording points

Three points affected implementation. Each was a real choice. The 2×2 clash is a finding, and it did not affect candidate generation, so it is not repeated here.

### 1. A true condition with no legal move

Phrase:

> The instructions guarantee that a rule whose condition holds supplies at least one move. They also guarantee that, whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move.

And:

> use the first one that supplies a candidate.

Chosen reading: if the rule's condition holds and the move it demands does not exist, return `instruction-gap` for that rule and stop. Do not treat the empty set as "does not supply a candidate" and continue.

Other reading: "supplies a candidate" means the pass skips a rule that has no legal move, and the guarantee is an author's claim rather than an instruction to stop. On `Q7/8/1k6/8/K7/8/8/8 w - - 0 1`, that reading would matter only when checking starts at 3.2. Fall-through would leave 3.2 and try 3.3 onward. The implemented code stops. A fresh scan never asks 3.2 there, so the two readings play the same 1.1 moves from a cold start.

This had to be resolved. The task statement says a missing instruction is not ordinary inapplicability, and it forbids falling through. The playing text's "first rule that supplies a candidate," read alone, points the other way.

### 2. One straight step, or each straight step

Phrase:

> If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or a file, staying outside the valid quarter cage.

The rule is also marked (*): "allows exactly one move when it applies."

Chosen reading: when the diagonal would enter, return every rank step or file step toward the support square that stays outside the cage. The (*) mark is a claim to test, not a licence to drop a square the sentence describes. The same-line branch remains a single step, and a step that would enter the cage is a gap because that branch states no alternative.

Other reading: the singular "a straight step," together with (*), means the author asserts uniqueness, so an implementation may pick one orthogonal square when two stay outside. On the finite set of legal target cages, the enumeration found 0 positions with two legal 4.1 candidates and 0 positions where the prescribed step was illegal. On that set the other reading has no practical difference. The code still returns every matching square. The uncertainty was real because the tie rule and the star sentence pull in opposite directions if two squares ever both qualify.

### 3. What "edge rank" and "edge file" refer to

Phrases:

> If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file

> If the queen stands on an edge file and the queen is at knight distance, move the queen along its rank

The terms are not defined. The nearby definition is "king-free edge line," which names rank 1, rank 8, the a-file, and the h-file.

Chosen reading: an edge rank is rank 1 or rank 8, and an edge file is the a-file or the h-file. The king-free requirement is not imported. A queen in a corner is on both an edge rank and an edge file, and 3.2 is checked first.

Other reading: "edge" means the boundary rank or file of the current quarter cage. The queen is always on both of those boundaries, so "stands on an edge rank" would be true whenever a cage exists. Rule 3.2 would then fire whenever the queen was also at knight distance, and 3.3 would not be reached. The two-rule split is coherent for the board rim, where a non-corner queen lies on one of the two tests. That structure is why the rim reading was implemented. The terms are still undefined, so the choice stays recorded.
