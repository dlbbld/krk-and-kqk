# Predicted human usability

These are predictions from reading and local selector play. They have not been tested with human players.

## Phase zero

- **Prediction — Checks and calculation.** The player will look for a corner, the defined two-square king separation and the rook on the adjacent parallel line. Once recognized, there is one line to prepare on and one distance comparison after Black's first reply.
- **Prediction — Memory and effort.** Remembering the next of three moves should be manageable. Recognizing the unusual start before the more general cage check will be harder because either rank or file alignment can trigger it.
- **Prediction — Likely mistakes.** A player may start with the general cage rules, move the rook to the second line from the edge instead of the third, or forget the board-boundary reversal on the waiting move.
- **Prediction — Equivalent wording.** “Move the rook to the third parallel line from the kings' edge. After Black moves, slide the rook one square along that line away from Black, reversing only if the board ends. After Black moves again, slide straight to Black's line for mate.” This should make the rank/file symmetry easier to remember if the entry diagram defines which line is parallel.

## Phase one

- **Prediction — Checks and calculation.** The player will test whether the rook already separates the kings by rank or file, then scan both rook travel axes for the tightest reachable safe line. The safety test admits a king-guarded landing square. If no cage move qualifies, the player checks the edge/corner sequence.
- **Prediction — Memory and effort.** Between moves the player needs to remember whether to restart at 1.1 or proceed to phase two. Comparing reachable ranks and files is the larger working-memory cost. Visualizing the rook's path and marking the lines between the kings should help.
- **Prediction — Likely mistakes.** A player may compare depths across the two directions, forget the guard exception in 1.1, apply that exception to an edge or corner rule, or jump to phase two after an edge move.
- **Prediction — Equivalent wording.** “For each direction separately, find the closest line to Black strictly between the kings that the rook can legally reach on a square either safe from Black's king or guarded by yours. If either direction works, pick any best move in either direction. Otherwise use the edge and corner rules in order.” This should make the two separate depth comparisons easier to apply.

## Phase two

- **Prediction — Checks and calculation.** The player must choose a direction once, then test tightening, the specific knight offset, rook attack, opposition, the trap geometry, the current approach square and waiting in that order. The approach calculation requires identifying the rank or file beyond the rook, choosing the offset from Black's current board half, and taking a diagonal step when both coordinates differ.
- **Prediction — Memory and effort.** Keeping a single direction is easy in static positions and more demanding after check or during a trap. The rule to restart from the top after each reply should limit bookkeeping. The trap additionally requires testing whether the cage survived and, if it did not, remembering the waiting step and perpendicular mate.
- **Prediction — Likely mistakes.** A player may keep yesterday's approach square after Black moves, skip higher-priority tests when already on the approach square, switch directions when both cages become available, confuse the two knight offsets, or assume the first trap check always starts the two-step manoeuvre. Applying the guarded-rook exception from 1.1 to a tightening move would also change play.
- **Prediction — Equivalent wording.** “On each turn, restart at rule 1 in your chosen direction. At rule 6 place the target two squares from Black across the rook line, then offset it one square along the line toward the other half of the board. If your king already occupies it, check rule 7.” This should help players compute the target without saving it between turns. The prerequisite that Black is adjacent to the rook line is needed when locating the target this way.
- **Prediction — Equivalent wording.** “After the trap check, restart in the same direction if Black is still separated from your king by the rook's line. Otherwise wait once as prescribed and give mate along the perpendicular line through Black's new square.” This should help keep the trap separate from an ordinary waiting move.
