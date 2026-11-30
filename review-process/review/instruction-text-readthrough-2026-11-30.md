# Read-through of the three article instruction texts

Reviewed commit `428b727ed6e8a6fec4ea941ae4e207b5ae3b3cac` on 30 November 2026. Runtime source identity `db1eaa23ea7883df`. The local Knight Follow copy also has a two-sentence explanatory addition after rule 1.1's discussion. Its playing instructions match the commit.

I found three points in the explanations or evidence attribution. They can be addressed without changing a player's move, the priority of a rule or its continuation.

## QF-1. A loose queen in the excluded six-square block

The [Knight Follow explanation](../../docs/methods/kqk-knight-follow-method.md#phase-one-build-a-valid-quarter-cage) says that Black, in check on the neighbouring edge square, can only move into the corner. The queen can also be captured if she is unguarded. For example, with White Kh8 and Qc2 against Black Kb1, Black has exactly two legal replies, **Ka1** and **Kxc2**. This is an illustration of the excluded geometry. The playing rules correctly exclude this block.

Suggested edit: omit the sentence about the neighbouring edge square. The preceding sentence already explains the stalemate with Black in the corner. Alternatively, qualify the claim with “if our king guards the queen”.

## QR-1. A legal rook check that does not build the required cage

In the [quarter-board phase-four explanation](../../docs/methods/krk-quarter-board-method.md#phase-four-build-the-target-cage), White has Kc3 and Rd2 against Black Kc1. The rook **can** reach c2: **Rc2+** is legal, and White's king guards c2. The obstacle is rule 4.R1's requirement to create a smaller valid quarter cage. Black would be on the rook's file. Rule 4.R2 is also unavailable because the rook is still on d2. The stated **Kd3** under 4.R3 is correct.

Suggested wording: “Rc2+ is legal, but it puts Black's king on the rook's file, so it does not create the smaller valid quarter cage required by 4.R1. The rook is still on d2, so 4.R2 does not apply.”

## HR-1. Date of the half-board measurement

Two passages in [the half-board text](../../docs/methods/krk-half-board-method.md#measurements-and-source-status) describe the core measured on 16 November as current. That version predates the adopted 1.2 “Reach the edge”. Cite the [28 November adoption and comparison](../../decisions/krk-half-reach-edge-2026-11-28.md) when giving the figures for the adopted rule. The maximum of 37 and mean of 18.143610705 agree in the two measurements, although some individual starting positions changed.

## Checks made

- Read the definitions, phase entries, rule priorities, moves and continuations of all three texts. Replayed the two chess examples above with python-chess.
- Checked legality of the 34 half-board FENs and 40 individually marked White moves immediately following those diagrams.
- Reran the quarter-board comparison for rules 3.3 and 3.4 against the graph with the stated runtime identity. All 1,600 approach positions supplied both expected moves. All 480 waiting positions supplied precisely the expected move.
- Checked the Knight Follow phase-four finish directly from its table and instructions. Across all 896 legal White-to-move target-cage placements, following 4.1–4.4 against every legal Black reply ended in mate. This check covered the straight detour around the queen as well as the ordinary approaches.

This was an editorial review with targeted chess checks. It makes no fresh whole-method verification claim.
