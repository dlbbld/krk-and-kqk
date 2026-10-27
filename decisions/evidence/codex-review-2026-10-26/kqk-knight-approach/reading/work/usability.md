# Human usability predictions

AI play does not establish human usability. Every assessment and wording suggestion below is a prediction, not a measured human result.

## Shared control and geometry

- **Prediction:** a human must remember the current phase and whether the next action is a phase-entry check or a named-rule resume. This is likely harder than remembering a single sequential plan, because the same visible position can require different checks depending on the continuation. A plausible mistake is to restart all phases each turn or to skip directly to mating when a final-looking shape appears.
- **Prediction:** a compact notation such as “next: F1” or “next: check phase three entry,” written after each White move, would reduce control mistakes without changing any candidate set. The equivalent reminder “Named rule: start there; named phase: check entry, then skip forward if needed” may be easier to retain than the longer shared paragraph.
- **Prediction:** recognizing a quarter cage is the largest recurring visual burden: the player must identify the Black-side corner rectangle, exclude both queen lines for Black, exclude the entire inclusive rectangle for White's king, and check that the queen is not a knight displacement from the corner. A plausible error is to exclude only the queen-attacked lines when judging the White king's location, or to compare the queen with Black instead of with the corner for the exclusion.
- **Prediction:** “Use the closed rectangle from queen to corner; Black is inside off the queen lines, White's king is outside, and queen-to-corner is not a knight displacement” is a shorter equivalent reminder for the cage definition. Drawing its queen boundaries mentally should be easier than counting its area; area is not needed for move selection.
- **Prediction:** king distance is easy to calculate for a single square but checking all tied legal destinations under a restriction is moderately demanding. A plausible error is to prefer diagonal movement or Euclidean closeness and miss an equally good horizontal/vertical move.
- **Prediction:** the eight-row finishing table is a substantial recall burden until symmetry and the two orientations are learned. A reference card showing lock → support → mating square should reduce accidental mixing of rows. Inferring a nearest row is not equivalent to using the table and would be a human error.

## Phase zero A — corner opposition

- **Prediction:** entry recognition requires checking a corner, a shared bordering edge, and exactly one intervening square. The geometry is likely easy once recognized; remembering to check it before other phases is an additional burden.
- **Prediction:** “any mate in one” demands a local legal-move and escape-square check, including whether the queen is protected. A plausible mistake is to play a familiar queen check that permits capture or one escape, or to consider only queen moves even though the instruction does not restrict the piece.
- **Prediction:** the equivalent reminder “If the corner king is in edge opposition with ours, find any legal move that checkmates now” would make the delegated task and terminal result easier to distinguish from a preparation move.

## Phase zero B — guarded corner mate

- **Prediction:** the player must recognize queen-to-Black knight displacement and that White's king guards the inward diagonal square. This is a small pattern with low memory load after the inward square is identified.
- **Prediction:** a plausible mistake is to confuse guarding the mating square with occupying it, or confuse the support square with the inward diagonal square. Another is to move the king unnecessarily rather than execute the immediate queen mate.
- **Prediction:** the equivalent reminder “Corner king + queen a knight displacement away + our king guards the inward diagonal: put the queen on that diagonal square, mate” would reduce target confusion. No ongoing phase memory is needed after successful mate.

## Phase one — build a cage

- **Prediction:** C1 is demanding because “can build” requires considering queen destinations, not merely recognizing a current shape. For each potential destination the player must combine legality, the guarded-or-unattacked condition, and the full cage predicate. Remembering all permitted moves is unnecessary for playing one legal candidate but necessary for claiming a unique choice.
- **Prediction:** C2 adds checks of whether the queen is in a corner, whether its current line is empty of both kings, and whether a destination belongs to any such line. A plausible mistake is to interpret “empty” as containing no pieces, exclude the queen's own line, or accidentally permit a Black-attacked square merely because it is guarded by White's king.
- **Prediction:** C3 is visually simpler: identify reachable unoccupied corners not attacked by Black. Its continuation is easier to forget than its move: after Black, return to C1 rather than start over or automatically enter phase two.
- **Prediction:** the memory burden is moderate: retain the C1 loop, or retain C2's deferred after-Black cage test. A human may advance on the after-White position instead of waiting for the reply.
- **Prediction:** equivalent reminders would be “C1: any legal cage-building queen move, protected by our king or outside Black king attack”; “C2: if not at a corner or empty king-edge, go to an empty king-edge outside Black king attack; after Black, check cage”; and “C3: a reachable unoccupied corner outside Black king attack; after Black, C1.” These shorten wording while retaining the different safety tests.

## Phase two — approach knight distance

- **Prediction:** K1 requires finding queen-reachable knight-offset targets and rejecting any that lose the existing corner cage. Keeping both the corner and Black's current square in mind is moderately hard. A plausible error is to keep only the knight pattern, admitting a target that violates the corner-knight exclusion or contains White's king in the rectangle.
- **Prediction:** K2 has the largest condition stack in this phase: test rank/file adjacency, test destination safety, preserve corner and cage, then establish line adjacency. A player may confuse “adjacent to the queen's line” with “adjacent to the queen,” or assume moving closer is enough.
- **Prediction:** K3 is easy if the cage is clearly one-rank or one-file and the correct table row is remembered; a plausible error is to select the other orientation's lock. The two-type overlap needs explicit author resolution if a lookup ever depends on it; human intuition cannot establish an equivalent repair.
- **Prediction:** memory load is high around continuations: K1 leaves the phase after Black even if knight distance is lost; K2 fixes its M1/K1 branch immediately after White; K3 goes directly to M1 after Black. A player may recheck the phase entry after a named K1 continuation and skip a required rule pass.
- **Prediction:** equivalent reminders would be “K1: reach a knight offset in the same corner cage; after Black, check phase three entry” and “K2: make Black adjacent to a queen line in the same cage; mark M1 if final now, otherwise K1; execute that mark after Black.” A written continuation mark may reduce the timing burden.

## Phase three — reach the final cage

- **Prediction:** F1 recognition is easy when Black reaches a corner, but the player still must verify queen reachability of both table locks before trusting the exactly-one claim. A plausible mistake is to treat the star as a move-selection instruction rather than a claim about the available choices.
- **Prediction:** F2 requires identifying the queen's edge and tracing perpendicular inward queen moves to a knight-offset target. This is probably manageable on a single edge. A player may incorrectly move only one square or move diagonally because “inward” sounds like the mating-square instruction.
- **Prediction:** F3 is moderately demanding: inspect queen-reachable knight targets, keep the full same-corner cage, and fix the final/nonfinal continuation before Black moves. A plausible error is to require knight distance already, reject an allowed area-increasing cage move, or prefer a king move before exhausting F3.
- **Prediction:** F4 demands little calculation once reached: every legal king destination outside the cage is permitted. A plausible mistake is to invent a closest-support restriction before a final lock has selected a support row, or to step onto the queen boundary because it looks safe.
- **Prediction:** the most important remembered fact is “resume F1 after Black,” except when F1 or a final-producing F3 has already marked M1. This loop is likely easier than remembering all intermediate geometric reasons, but still vulnerable to automatic phase switching.
- **Prediction:** equivalent reminders would be “F2: travel perpendicular away from the occupied edge to a knight offset”; “F3: any other reachable knight offset keeping this corner's cage; final now → M1, otherwise F1, after Black”; and “F4: any legal king move outside the whole cage; after Black, F1.” The F2 reminder has the same corner-edge uncertainty as the original and does not repair it.

## Phase four — support and mate

- **Prediction:** the player must retain or consult the exact corner/lock table row, locate the support square, and check whether the king already occupies it. This is a moderate recall burden; using only the corner is insufficient because its two locks have different support squares.
- **Prediction:** M1's calculation is modest per move but requires the correct order: restrict to legal king moves outside the whole cage, then minimize king distance, allowing ties. A plausible mistake is to minimize first and discover the nearest move is inside, or to assume every permitted move must strictly decrease distance.
- **Prediction:** a player may celebrate reaching support and play the queen mate without allowing Black's reply, or make an unnecessary king move when starting already on support. Remembering the named M1 loop should reduce both mistakes.
- **Prediction:** M2 is easy once the support and mating target are correct. A plausible mistake is to move to the support square with the queen, or use the support from the other lock orientation.
- **Prediction:** equivalent wording would be “If already on the support square, use M2. Otherwise choose among legal king moves outside the cage those closest in king distance to support; after Black, check M1 again.” This makes occupancy and arrival distinct while preserving ordered selection. “Then put the queen on the table's mating square: mate” is an equivalent M2 reminder.

## Predictions about possible clarification

- **Prediction:** an explicit statement of the intended domain or precedence for a cage that is both one-rank and one-file would remove the definitional lookup uncertainty. No particular precedence is proposed as an equivalent rule; choosing one would add information absent from the inputs.
- **Prediction:** an explicit edge specification for a corner queen in F2, or an explicit statement that this case cannot be reached, would make the standalone rule easier to implement and teach. Treating either as already written would change the supplied text.
- **Prediction:** short continuation annotations alongside a board diagram would reduce memory errors more reliably than adding generic chess safety advice, because the observed implementation burden is primarily condition and timing tracking. This prediction requires testing with human players before any usability claim.
