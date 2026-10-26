# Usability for a human player

Every statement below is a **prediction**. Nothing here was tested with human
players. AI play does not establish human usability: my implementation follows
the rules mechanically, which says nothing about how hard they are to keep in
mind. Wording proposals are suggestions only; none of them is used in the
implementation or in reading.md.

## What the player must carry across the whole method

- **Memory.** The phase, and whether the next turn is "proceed to phase X" (check
  its entry condition) or "continue with rule R" (do not). *Prediction:* a club
  player will remember the phase but not the entry-check distinction. Game 5 and
  finding F-03 in reading.md show the same position giving different moves
  depending on this memory.
- **The cage test.** It is used in phases one to three. For a candidate queen
  square, the player must:
  1. find the rectangle from the queen to the corner on Black's side;
  2. confirm Black's king is inside it and off the queen's rank and file;
  3. confirm our king is outside it;
  4. confirm the queen is not a knight's move from that corner.

  *Prediction:* steps 1–3 are quick by eye. Step 4 will be forgotten most often,
  because it looks like an arbitrary exception unless the player knows it is
  there to avoid stalemate.
- **The table** (8 rows, 3 squares each). *Prediction:* hard to memorise as a
  table, easy as a pattern. For corner a1:
  - the lock squares are d2 and b4: second rank, fourth file, and the mirror;
  - each support square is the knight square from the corner that is not on the
    queen's line (lock d2 → support b3; lock b4 → support c2);
  - the mating square is the diagonal neighbour of the corner.

  A player who sees the pattern needs no table.

## Phase zero A — corner opposition

- Checks: is Black's king in a corner, and is our king two squares away along an
  edge through that corner? Then find a mate in one.
- Difficulty: low for checking the condition. Finding "any mate in one" is easy
  for experienced players; beginners may play an unprotected check instead
  (e.g. Qa2+ with our king on c1 and Black's king on a1).
- Likely mistakes: missing the condition when our king is on the other edge (a3
  vs c1); playing a check that is not mate.
- Simpler wording (proposal): "Give mate along the free edge line or on the
  square diagonally next to the corner."

## Phase zero B — guarded corner mate

- Checks: Black's king in a corner, queen a knight's move from it, our king next
  to the corner's diagonal neighbour.
- Difficulty: low. A single move follows.
- Likely mistakes: confusing it with the stalemate pattern (queen a knight's move
  from a cornered king, our king not guarding). With Black to move that
  placement is stalemate. Here White is to move and mates at once, so the risk
  is low.

## Phase one — build a cage

- Checks: for each queen move, the safety condition ("guarded by our king or not
  next to Black's king") and the cage test.
- Calculation load: up to 27 queen moves × the four-step cage test. *Prediction:*
  players will not scan all moves; they will find one that obviously boxes the
  king in, which is enough because any candidate may be chosen.
- C2/C3 (edge line, then corner) are rare. They never fired in my 128 trial
  games, and a player may never meet them in practice. Rare rules tend to be
  forgotten or misapplied when they are finally needed.
- Likely mistakes: treating a queen move next to Black's king as safe without our
  king's protection; forgetting that our king must be outside the box.
- Simpler wording (proposal): "Move the queen (safely) so that its rank and file
  shut Black's king into one corner region that our king is not in. Do not put
  the queen a knight's move from that corner."

## Phase two — knight distance

- Checks: list the (up to 8) knight squares around Black's king; keep those the
  queen reaches and that keep the same corner box. K2 adds an adjacency
  condition and a safety condition. K3 needs the one-line-cage idea plus the
  table.
- Difficulty: K1 is moderate (knight squares are familiar). K2 is the hardest
  rule in the method to apply correctly: three conditions on the destination
  plus a condition on the current position. K3 is easy once the pattern above
  is known.
- Likely mistakes:
  - choosing a knight square that changes the cage corner;
  - re-entering phase two after K2 by checking its entry condition (K2 says
    "continue with K1" without that check);
  - in K3, not noticing that the lock square may be next to Black's king and
    unprotected (reading.md F-02).
- Simpler wording (proposals):
  - for K2: "If the king is not next to the queen's lines, move the queen
    (safely) so that one of its lines runs next to the king, keeping the same
    corner."
  - for K3: say what happens when the lock square is attacked.

## Phase three — reach the final cage

- Checks, every turn and in order:
  1. F1: is Black in a corner?
  2. F2: is the queen on an edge with Black at knight distance?
  3. F3: can the queen hop to another knight square keeping the corner?
  4. F4: otherwise move our king outside the box.
- Difficulty: moderate. F3 is the workhorse (the most-used queen rule in my trial games). The
  player must re-run the order every turn. F2's "orthogonally inward" is a
  geometric idea players may get backwards (along the edge instead of away from
  it).
- Likely mistakes:
  - skipping F1 because F3 is habitual;
  - moving the queen along the edge in F2;
  - moving our king into the box in F4;
  - in F4, moving the king aimlessly, since the text allows any square outside
    the box.
- Simpler wording (proposals):
  - F2: "move the queen straight off the edge to the next square a knight's move
    from the king".
  - F4: "move our king one step towards Black's corner, staying outside the box"
    (this would change the method; it is a proposal only).

## Phase four — mate

- Checks: walk our king outside the box to the support square (smallest king
  distance, with ties), then queen to the mating square.
- Difficulty: low. This is the familiar "bring the king, then mate" pattern;
  Black can only shuffle between two squares.
- Likely mistakes: playing the queen move before the king arrives (the queen is
  then unprotected); walking through the box; choosing a step that does not
  shorten the distance when the box is in the way (allowed by the text, and
  harmless but confusing).

## Overall prediction

The plan of play (box → knight distance → king → mate) is easy to remember. The
precise rule order, the entry-check vs continue distinction, and the K2 and F2
conditions are not. Expect players to follow the spirit and get mates, while
departing from the letter of the instructions in the less common situations.
