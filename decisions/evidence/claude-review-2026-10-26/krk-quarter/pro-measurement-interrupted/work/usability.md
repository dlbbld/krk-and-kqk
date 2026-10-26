# Usability for a human player (predictions)

**Every statement below is a prediction.** It comes from reading the text and from AI
play of five games. AI play does not establish human usability, and no human was observed.
Wording proposals appear only here, not in `reading.md`.

## Cross-cutting demands

- **Remembered state** (prediction: the main load). Across moves the player must carry:
  the current phase; whether the next move is "proceed to phase k" (entry check) or
  "continue with rule X" (no entry check); the B4 conditional; the R2 step-2 obligation and
  its corner; the fixed target corner and final rook/king targets; the one-rank/one-file
  family; the mating-task move budget. Prediction: people will rarely forget the targets,
  since they are visible squares. They will often forget the "continue with" vs "proceed to"
  distinction, which matters only in a few positions.
- **The cage test** is repeated on almost every move. Draw the rectangle from the rook to a
  corner, check that Black's king is inside and off the rook's lines, check that our king is
  outside. Prediction: easy once learned, because it reduces to "Black's king is in the
  rook's quadrant and our king is not". The definition's wording ("rectangular blocks ...
  opposite corners ... including both") is harder than the idea.
- **(*) and Exit state** are labelled as adding no check. Prediction: some readers will
  still try to verify "exactly one move" and get confused when C2/C4/R4 offer several.
- Simpler equivalent (proposal): "The rook quarter cage is the rectangle between the rook
  and the corner of the quarter where Black's king stands. It counts only if our king is
  outside that rectangle."

## Phase zero: early finish
- Checks: Black's king in/next to a corner; king distance; the two special squares.
- Calculation: **a forced mate in up to three moves** (5 plies), with the rook anywhere.
- Prediction: the entry test is easy. The mating task is the hardest calculation in the
  whole method for a novice, because the instructions give no recipe. Stalemate traps are
  real: in G3 the natural waiting moves Rg2/Rf2 stalemate.
- Plausible mistakes: playing a "quiet" rook move that stalemates; entering phase zero
  later in the game (it is start-only); failing to find the mate and not knowing what to do
  next (no instruction).
- Proposal: replace "find a forced mate" with explicit patterns (e.g. "if Black's king is in
  the corner and ours is two squares away along an edge, give check along the other edge
  from a safe square; otherwise make one rook waiting move that keeps Black's king's escape
  square ..."). Alternatively, drop phase zero and let the general phases handle these
  positions.

## Phase one: connect
- Checks: is the rook next to our king; can the rook reach a square next to our king; does
  that create a cage (C2); C4's "file/rank within one of our king, not next to Black's king".
- Remembered: return to C1 after C4.
- Prediction: easy. The commonest mistake will be moving the king (not allowed in C2–C4), or
  applying C3 when C2 was available (missing that the move also builds a cage). Low-cost
  mistakes, since C3 → phase two often skips straight to phase three.
- C1 (corner opposition) needs the mating task; same difficulty as phase zero.
- Proposal: merge C2 and C3 as "Move the rook next to our king; prefer a square that also
  builds a cage. Then go to phase two (it is skipped if a cage exists)." Under my reading
  this has the same effect, because phase two's entry fails when a cage exists.

## Phase two: build the cage
- Checks: B2 (rook moves next to our king that build a cage), B3 (king moves next to the
  rook that build a cage), B4 (perpendicular step).
- Remembered: B4's conditional after Black's reply.
- Prediction: B3 is the hardest check, because the player must imagine the king moving
  *out* of the rectangle. Mistake: playing B4 when B3 was available. B4's "the rank or file
  it shares" leaves the player stuck when king and rook stand diagonally (see reading.md F1).
- Proposal: say what to do when king and rook stand diagonally, or state explicitly that
  B2/B3 always apply then.

## Phase three: shrink to one line
- Checks per move: R1 (rook shrink guarded by the king, smallest new rectangle); R2 (can the
  king step onto one of the two shrink targets); R3 (target attacked by Black's king, king
  sidestep); R4 (orthogonal king step keeping the rook guarded).
- Calculations: comparing rectangle sizes (R1); identifying the two shrink targets.
- Remembered: R2 corner and step-2 obligation.
- Prediction: the R1 → R4 alternation (a rook step, then a king step) is easy to learn and
  will feel natural; G1 is almost entirely that ladder. "Smallest such cage" will rarely
  need actual counting, since the choice is between one or two squares along one line.
  R3's wording ("at king distance one from a rook shrink target but cannot step onto it
  because Black attacks it ... staying at king distance one from that same rook shrink
  target") is the densest sentence in the method. Prediction: misread often, but the move
  it gives is usually the only sensible sidestep.
- Plausible mistakes: moving the king diagonally in R4 (only orthogonal is allowed);
  forgetting step 2 of R2; making the rook shrink move while the king is not guarding the
  new square, which hangs the rook.
- Proposal: "Shrink: if the rook can step towards Black's king onto a square our king
  guards and the cage stays, do it. Otherwise step the king so that it guards the rook's next
  square."

## Phase four: target cage
- Checks: compute the target corner, FRT and FKT once (knight-move squares from the corner);
  then FR1–FR5 in order every move.
- Remembered: target corner, FRT, FKT, family.
- Prediction: computing the two knight-move squares is easy. Telling which belongs to the
  rook (the one on the rook's rank/file) is easy. FR4 ("If the kings share a file with one
  square between them, move our king onto the rook's file") is counter-intuitive: in G4
  move 1 the king steps *away* from the final king target (Kd3–e3). Players will likely
  skip it, and may then need extra moves or meet positions the rules do not cover.
  FR5's "nearest by king distance" is easy.
- Plausible mistakes: moving the rook along its rank when the king does not guard the new
  square; following FF rules for a one-rank cage (mixing up "rank" and "file" in the
  mirrored rule set).
- Proposal: give FR and FF as one rule set phrased relative to "the edge line" and "the
  rook's line". Explain FR4's purpose in one clause.

## Phase five: mate
- Checks: is Black's king in the target corner (MR1) or next to it (MR2).
- Prediction: trivial. One mistake: mating along the wrong line (moving the rook along its
  rank instead of its file).

## Overall predicted difficulty
1. Mating task (phase zero, C1, B1): hard, unscaffolded calculation.
2. Phase-three wording (R2 two-step, R3), and B4's diagonal case: moderate.
3. Remembering "continue with" vs "proceed to": moderate in principle, rarely matters in practice.
4. Cage test, phase one, phase five: easy.
