# Round three: where the instructions should improve

Source: the seven round-three reviews of `8778492`. Codex reviewed all five
methods and Grok reviewed KQK half-board and KQK quarter-board. Each review
derived exactly the controller's play, so none of these points changes a
move. They are places where a careful reader had to stop, interpret or add
memory. Only major points are listed. Nothing here is adopted.

## Major points per review

**KRK half-board — Codex**

1. *King approach square.* Codex had to decide whether the square is
   recomputed after each Black reply or fixed when the approach starts. The
   two readings give different moves: after 1. Kb6 Ka8, recomputing gives
   FR6 Rg7, a fixed target gives FR5 Kc6. The text does not say.
2. *FR2/FF2 "that square is attacked"* does not name the attacker. Black's
   king is meant, as FR1 and FR3 say explicitly.

**KRK quarter-board — Codex**

1. *2×2 cage.* It is both one-rank and one-file, so FR/FF and the final
   targets are ambiguous. Phase zero hides it at startup; the text never
   says so.
2. *Exit state "or at mate" against "Then after any Black move".* Codex had
   to decide that the exit-state sentence is not a general licence to end
   play where a rule demands a Black reply.
3. *Mating task.* It reads as "any forced mate within the budget, counted
   for the whole task". That is right, but it took interpretation.

**KQK knight approach — Codex**

1. *"Interior."* One interior rank counts the board edge and excludes only
   the queen's line, the opposite of the word's usual meaning. The
   exclusion sentence and the lock table resolve it.

**KQK half-board — Codex**

1. *ZB4's "or" under the one-move star.* The sentence names two king steps;
   only the legality of the position leaves one.
2. *Exit state "or at mate" against the continuations*, as in KRK
   quarter-board.
3. *2×2 cage.* The support mating square of a one-line cage is
   undetermined when the cage is both one-rank and one-file.

**KQK half-board — Grok**

1. *ZB4 can name two legal king steps* (Kd4 and Ke5 at Ka8/Qc5/Ke4 with
   ZB4 remembered). Under a forced continuation, ZB1/ZB3 can name two lock
   moves, and ZB2's square can be occupied by our king. The star covers
   positions the method reaches, but the sentences themselves allow more.
2. *"Inward" in FR6/FF6.* It means one step along the queen's rank or file,
   not diagonally. The definition of "inward" alone allows diagonal steps.
3. *Mate section wording.* ZB5/ZB6 still say "from the table row matching the
   cage lock square our queen stands on", where the quarter-type methods now
   say "of the final cage".

**KQK quarter-board — Codex**

1. *ZB3 "the other cage lock square of Black's starting corner".* "Other"
   refers to the lock square blocked at ZB2, but the text tells the player to
   remember only the corner. Codex added the blocked lock square to its
   memory.
2. *Ties between nearest queen shrink targets* (R3 "a nearest", R4 "the
   same"). Read as any tied target; R4's "same" applies within one king
   move.
3. *Exit state "or at mate" against the continuations*, as above.

**KQK quarter-board — Grok**

1. *ZB3 "the other cage lock square".* The same point as Codex: with only
   the corner remembered, the destination is undetermined unless our king
   still marks the blocked lock square.
2. *Tied shrink targets.* At Ke5/Qd4 against Ka3, R3 allows Kd5 and Ke4,
   each improving only one target. "Improve every tied target" would leave
   no move.
3. *"Smallest king distance"* (M1, ZB4, L3) means the minimum among the
   outside moves, even if it is not closer than now. A strict-reduction
   reading skips M1, and M2 Qb7+ then loses the queen.

## Merged list of improvements

Ordered by how many reviews raised the point.

| # | Point | Methods | Reviews | Suggested direction |
| --- | --- | --- | --- | --- |
| 1 | Exit state "or at mate" versus a rule's "Then after any Black move" | KRK quarter, KQK half, KQK quarter | 3 | Say in the shared paragraph that only a rule that says the move mates may end play; otherwise Black's reply is required |
| 2 | 2×2 cage is both one-rank and one-file | KRK quarter, KQK half, KQK quarter | 3 | One explanation sentence per method: it occurs only at startup, where phase zero handles it (rook), or never with White to move (queen) |
| 3 | "Interior" counts the board edge | knight, KQK half, KQK quarter | 3 | Avoid "interior", for example "exactly one rank or file besides the queen's" |
| 4 | ZB3 "the other cage lock square" needs the blocked lock square | KQK quarter | 2 | ZB2 remembers the blocked lock square; ZB3 moves to the other one |
| 5 | ZB4 "or" under the one-move star | KQK half | 2 | Name the single step, or explain that in positions reached here only one is legal |
| 6 | Ties between nearest queen shrink targets | KQK quarter | 2 | State that any nearest target may be used, and that R4's "same" means the one the king guards now |
| 7 | "Smallest king distance" is not a strict reduction | KQK quarter (M1, ZB4, L3), KQK half (ZB5) | 2 | Add "even if it is not closer than now" |
| 8 | King approach square: recomputed or fixed | KRK half | 1 | State that it is determined afresh at each White turn |
| 9 | FR2/FF2 "attacked" names no attacker | KRK half (and KQK half) | 1 | "attacked by the black king" |
| 10 | "Inward" in FR6/FF6 | KQK half | 1 | "one square inward along its rank" / "along its file" |
| 11 | ZB5/ZB6 table-row wording | KQK half | 1 | Use "the support mating square and mating square of the final cage", as in the quarter-type methods |

Points 1–3 apply across methods and fit the shared reading paragraph and the
glossary. Points 4–7 are local rule wordings. Points 8–11 are single-reader
clarifications.
