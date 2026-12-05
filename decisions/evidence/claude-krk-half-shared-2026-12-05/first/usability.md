# Usability for a human player

**Every statement below is a prediction.** These predictions come from reading
the text and from AI play only, and AI play does not establish human
usability. No human was tested.

---

## General procedure

**Demands:**
- Know which phase you are in.
- Know the playing direction once phase two starts.
- Know whether you are inside a manoeuvre, and at which step.
- Check the rules in order and take the first that applies.

**How hard (prediction):** easy to state, but there is a lot of state to hold.
Phase plus direction plus step is three facts to carry, which is manageable
over the board for a club player.

**Plausible mistakes (prediction):**
- Re-checking a phase's entry condition after "continue with 1.1", which the
  text forbids.
- Falling back to an earlier phase.
- Forgetting the direction after a few moves of king walking.

**Simpler wording (proposal):**
- A one-line state reminder, for example "You are always in exactly one of:
  corner manoeuvre (step n), building, rank play, file play, trap mate
  (step n)."

---

## Phase zero (rare corner start)

**Checks demanded:**
- Black's king is in a corner.
- The kings are in opposition.
- The rook is on the line next to the shared king line.

**Remembered facts:**
- which variant (0.1 or 0.2);
- the step number (1–3).

**Calculations:**
- Step 2's "farther from Black's king's rank, or the other way if that would
  leave the board".

**How hard (prediction):**
- Easy to recognise and short.
- Step 2's direction rule is the only calculation.
- Players will rarely meet this phase, so they may not remember it exists.

**Plausible mistakes (prediction):**
- Moving the rook to file c in the rank-sharing case: mixing up 0.1 and 0.2.
- Skipping the waiting move and checking at once, which may not mate.
- In step 2 of the h8/f8 type, moving towards Black's king instead of away.
- Not recognising the phase at all, and starting phase one or two, which
  changes the line.

**Simpler wording (proposal):**
- "Put the rook two lines away from the kings' edge line (file c/f or rank
  3/6). Next move, slide it one square away from Black's king (the other way
  at the board edge). Then give check on Black's king's line: it is mate."

---

## Phase one (build a half cage)

**Checks demanded:**
- Whether any half cage exists: are the kings on opposite sides of the rook's
  rank or file?
- For 1.1, every rook destination must be judged three ways:
  - Does it put the kings on opposite sides?
  - What is the depth?
  - Is the square attacked by Black's king and unguarded?
- Then 1.2–1.4 with their edge and corner conditions.

**Remembered facts:** only that you are in phase one, and that "continue with
1.1" does not re-check entry.

**How hard (prediction):**
- 1.1 is the heaviest single calculation in the method: comparing depths of
  rank and file cages across many rook squares.
- In practice the answer is usually "the rank or file just beside Black's
  king, between the two kings". A player who sees that will be fast, but it is
  not what the text says.

**Plausible mistakes (prediction):**
- Forgetting the "or that our king guards" exception, and rejecting a guarded
  square.
- Applying that exception to 1.2–1.4, where it does not exist.
- Picking a cage that is not the smallest.
- Treating a king standing on the rook's line as being "on one side".
- After Black's reply already makes a cage (see reading.md F4): going straight
  to phase two instead of making the 1.1 move.

**Simpler wording (proposal):**
- "Put the rook on a rank or file that lies between the two kings, as close
  to Black's king as possible, on a square Black's king cannot take."
- Mention explicitly what to do when a cage already exists on re-entry.

---

## Phase two (shrink and mate)

**Checks demanded:** seven rules in fixed order.
1. Can the rook move closer to Black's king along its file without being
   attacked?
2. Is Black's king a knight's move from the rook with one rank between?
3. Does Black's king attack the rook?
4. Are the kings in opposition?
5. The 2.R5 pattern: three consecutive ranks, our king on file c/f, Black's
   king on a/b or g/h, not on rank 1/8.
6. The king approach square: a two-step construction with an a–d / e–h split.
7. Otherwise, the waiting move, with its inward exception.

**Remembered facts:**
- the direction (rank or file) for the rest of the game;
- for 2.x5, whether the cage still exists after the reply;
- the trap-mate step number.

**How hard (prediction):**
- 2.x1, 2.x3 and 2.x4 are natural and quick.
- 2.x2 needs a knight's-move check that many players will not think of as
  "the tightening square is attacked".
- 2.x5 is the hardest to recognise. It has four sub-conditions and two mirror
  cases.
- 2.x6 requires recomputing a target square after every Black move. The
  literal "towards" rule can make the king zig-zag, as in game 4 (c2, c3, b4,
  c5, b6), which a player may "correct" by instinct.
- The file-play mirror means remembering the swaps: c/f becomes 3/6,
  a–d becomes 1–4, and so on.

**Plausible mistakes (prediction):**
- Checking 2.x6 before 2.x4. The opposition check is then missed and the
  king steps instead.
- Getting the approach square's side wrong: towards h for a–d, but towards a
  for e–h.
- Stepping our king straight up instead of diagonally "reducing both
  differences".
- Forgetting the inward waiting move and leaving the rook in place, which is
  not a legal "move".
- Forgetting to check whether the cage survived after a 2.x5 check, or
  forgetting the trap-mate steps.
- Using file-play conditions in rank play after a long game.
- Being unsure what to do when Black's king is two squares straight in front
  of the rook (reading.md F2). Players will probably just make a waiting move,
  which matches the main reading.

**Simpler equivalent wording (proposals):**
- **Merge 2.x2 and 2.x3:** "If Black's king attacks the rook, or attacks the
  square where the rook would tighten next to it, move the rook to the far
  edge file." This needs checking for exact equivalence before adoption.
- **Approach square:** "the square on our side of the rook's rank, next to
  that rank, one file from Black's king towards the middle of the board (for
  a d-file king: towards e; for an e-file king: towards d)". It equals "a
  knight's move from Black's king, on our side, next to the rook's rank".
- **2.x6 undefined case:** say explicitly: "If Black's king is not next to the
  rook's rank, skip this rule."
- **Trap mate:** present it as a named pattern with a diagram rather than the
  4-part condition.

---

## Trap-mate manoeuvres

**Demands:** remember that you are in the manoeuvre, then make the waiting
move (edge file or inward), then mate on Black's king's file (rank).

**How hard (prediction):**
- Easy once entered.
- The difficulty is noticing that the cage was lost and that the manoeuvre
  applies.

**Plausible mistakes (prediction):** mating on the rank instead of the file in
rank play, because the "rank" and "file" vocabulary flips here.
