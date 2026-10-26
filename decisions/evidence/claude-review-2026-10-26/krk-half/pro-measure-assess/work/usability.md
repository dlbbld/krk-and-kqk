# usability.md: human usability of "KRK half-board" (predictions)

Every statement below is a **prediction (P)** about human players, made from reading the text and watching
my own implementation play. My AI play does not show that people can use the method. Wording proposals
belong here, not in reading.md. None of them has been tested.

## General procedure

- P: Players must remember four things between moves: the phase, the rule to continue at, any pending
  "proceed to phase two", and (in phase two) the direction. The phase and direction are easy to keep.
  The rest is harder.
- P: The difference between "proceed to a phase" (recheck entry) and "continue with a rule" (no recheck)
  is subtle. Many players will recheck entry conditions on every move. In phase one this could differ
  from the method if a half cage arises from Black's move (reading.md F1).
- P: The "(*)" and "Exit state" paragraphs are meta-statements. Some players will read them as extra
  checks, despite "adds no check for the player".
- P: The unused definitions ("King distance", "Available square") will make readers look for where they
  apply.
- Proposal: open with one line: "Each turn: if you were told to continue at a rule, start there;
  otherwise check the phase entries in order."

## Phase zero (early finish)

- Checks (P): Is Black's king in a corner? Are the kings in opposition along an edge? Is the rook on the
  next line in? All are visual and quick.
- Memory (P): the step number 1–3 and which sequence (shared rank or shared file). Light.
- Likely mistakes (P):
  - moving the rook the wrong way in step 1 ("farther from the rank on which the two kings stand");
  - in step 2, measuring "farther" from the kings' line instead of the black king's file;
  - forgetting the off-board alternative;
  - applying phase zero again later. It is checked only at the start, and later corner positions are
    handled by phases one and two.
- Simpler wording (P): "Step 1: rook one square away from the kings' edge. Step 2: rook one square
  sideways away from Black's king (the other way at the board edge). Step 3: rook to Black's king's line:
  mate." The text's version uses longer formal phrases but means the same in the cases I tried.

## Phase one (build a half cage)

- Checks for B1 (P), the hardest step of the method:
  - list every rook destination;
  - for each, decide whether the black king attacks it and, if so, whether our king guards it;
  - decide whether it makes a rank cage, a file cage or both, and its depth;
  - take the smallest of each kind;
  - when both kinds exist, offer both minima.
  This is many squares to scan, and humans will prune intuitively. They may skip moves that tie or that
  create a cage of the other kind.
- Depth (P): "the number of ranks on the black king's side" counts to the board edge, not to the black
  king. Players are likely to count to the black king, which gives the same order of candidates within a
  kind but different comparisons between kinds.
- Safety tests (P): B1 accepts guarded squares, but B2–B4 and FR1 do not. Players will apply one
  standard throughout. Most likely they will accept guarded squares everywhere, which changes FR1 moves.
- B2–B4 (P): "empty edge line" (no king on it) is easy to check. "Another corner" when the rook is not in
  a corner may confuse (reading.md F3).
- Memory (P): after B2–B4 continue at B1; after B1 go to phase two. Light.
- Likely mistakes (P):
  - choosing the overall smallest cage instead of per kind (reading.md F8);
  - treating a cage that appears after Black's reply as a reason to move straight to phase two;
  - overlooking that B1's rook move can be next to Black's king when our king guards it.
- Simpler rule (P): "Put the rook on a line between the kings, as close to Black's side of the board as
  possible, where Black's king cannot take it." This is close to B1 but **not equivalent**: it differs on
  per-kind ties and on the overall-minimum question, so it would change the method.

## Phase two (shrink and mate)

- Checks each turn, in order FR1→FR6 (P):
  - Can the rook move closer to Black along its file without landing next to Black's king (and how far)?
  - Is the one-step square attacked?
  - Does Black's king touch the rook?
  - Are the kings in opposition?
  - Where is the approach square, and is our king on it?
  - Otherwise, wait.
  There are six ordered checks, but each one is simple.
- Calculations (P):
  - the approach square: next line on our side, a knight's move from Black's king, towards h if Black is
    on a–d, towards a if on e–h;
  - "edge file farthest from the black king's file".
  The knight's-move formulation needs a moment's thought each time. The square shifts whenever Black
  moves sideways (games.md G4), which may make players doubt they are making progress.
- Memory (P): the direction (rank or file) for the whole phase. Easy. Nothing else is needed, because
  the approach square is recomputed.
- Likely mistakes (P):
  - putting the approach square on the wrong side (towards the near edge);
  - checking FR4 or FR5 before FR3 and leaving the rook en prise;
  - tightening onto a guarded but attacked square (forbidden by FR1);
  - in FR6, moving "inward" along the file instead of the rank;
  - stepping the king "towards" the square in a way that is not the specified step (any shortest path
    feels equivalent to a human);
  - in file play, mixing up rank and file words, since FF rules are the FR rules with the words swapped.
- Simpler equivalent wording (P, derived by me and not checked against all positions):
  - FR2 applies only when Black's king is exactly two lines beyond the rook's line and within one file of
    the rook.
  - FR2, FR3 and FR6 share the action "rook to the far edge file". They could be written as one "rook to
    the far edge file" instruction with three triggers, plus the inward exception.
  - "Opposition" in rank play could simply say "our king directly below Black's king, two ranks away".

## Overall prediction

- P: Phase two is learnable after a few demonstrations. Phase one's B1 is the main burden.
- P: The dense formal wording ("rank cage", "depth", "king approach square") will slow first-time readers
  more than the chess content does.
- P: A diagram for the approach square and one for B1's choice would help more than further text.
