# Reading

White is to move in a legal king-and-queen versus king position. The method builds a half-board cage, then shrinks it. A rule supplies a candidate only when the written conditions hold and the move is legal. The first such rule in the current phase is the one that plays. Every candidate it supplies is allowed, including ties. List order is not a preference.

python-chess is used for legality, attack, check, and checkmate. It does not choose among candidates and it does not add a safety filter. There is no engine and no tablebase.

## Priorities

On a fresh start (`next_rule` null), enter phase zero when Black stands in a corner and the kings are in opposition or the queen is a knight's move from Black. Otherwise enter phase one when neither cage exists, or phase two when a cage exists. A phase entry is tested only at that fresh start, or when a continuation says to proceed to a phase.

A named rule is continued without testing the phase entry again. The scan order is Z1–Z6, B1–B4, and, in phase three, 1, 2, 4, 5, 6, 7. There is no FR3 or FF3. Phase two chooses the direction and plays phase three on the same turn, so the label looks like `S1->FR2`. S3 returns the moves of both directions.

Z1's mating task is every legal move the library calls checkmate, and no other move. Z6's mating task is the mating square in the corner table: one step diagonally inward from the remembered corner. FR5 and FF5 state that a check on the edge rank, or the a-file or h-file, is mate. That sentence is stored as the rule's claim. The library's checkmate result is stored separately.

## Remembered state

```json
{"next_rule": null, "direction": null, "corner": null}
```

- `next_rule`: the rule to resume, `PHASE2` (enter phase two when a cage exists), or `AFTER_B2` (phase two when a cage exists, otherwise B1). Null starts over at phase zero.
- `direction`: `rank` or `file` once phase three has chosen. S3 candidates carry the direction of the branch that produced them. The state to keep is the state of the candidate that is played.
- `corner`: the corner Black occupied when phase zero was entered (`a8`, `h8`, `a1`, `h1`). Later rules in that phase keep it, including after Black leaves the corner.

The blocked cage lock in Z4 is not stored. It is the lock the white king still occupies. The support square in Z5 is the support paired with the lock the queen currently occupies.

## What a player checks

King distance is the larger of the file difference and the rank difference. Queen knight distance is two-and-one. Opposition is one square between the kings: they share a rank or a file. In rank play they share a file. In file play they share a rank. Phase zero has no direction yet, so either orientation counts.

A rank cage exists when the kings stand on opposite sides of the queen's rank. Its depth is the number of ranks on Black's side, not counting the queen's rank, out to the edge. Queen on rank 7 and Black on rank 8 is depth 1. A file cage is the same with files. A king standing on the queen's line means there is no cage on that axis. Depth does not shrink because Black is closer to the queen than the edge is. Smaller means a smaller depth. Both cages may exist.

An empty edge line is rank 1, rank 8, the a-file, or the h-file with neither king on it. The queen may stand on it.

The corner rectangle runs from the queen's rank and file through the two edges that meet at the remembered corner, including the queen's lines. The king is outside it when it is beyond either of those lines, on the side away from the corner. The support squares sit one step beyond exactly one line, so they are outside.

The king-approach step, used by FR6 and FF6, is one step along a shared rank or file, or one diagonal step that reduces both differences, and it stays strictly on White's side of the queen's cage line. Z5 does not use that step. Z5 takes every legal king move to a square outside the rectangle and keeps those at the smallest king distance to the support.

Attack filters exist only where they are written: B1 (not attacked, or guarded by the white king), B2–B4 (not attacked), and FR1/FF1 (not attacked, with no guard exception). Other rules may move onto an attacked square when the move is legal. Stalemate is not filtered. The 50-move note in the instructions is not turned into a filter.

### Arrival, a square already occupied, ties, and Black's reply

Arrival on the support square sets the next rule to Z6. Arrival on the king approach square does not. FR6 still continues at FR1 after Black's reply. The next turn tries FR1 first, and FR6 moves again only while the king is still off the approach square.

A square already occupied is written into several rules. Z3 applies when the white king already stands on Z2's destination. Z5, when the king is already on the support, makes no king move and continues at Z6 on the same turn; the queen move is labeled `Z5->Z6`. FR6, when the king is already on the approach square, supplies nothing, and FR7 may play. FR7, when the queen is already on the farther edge, steps one square inward. B2 does not apply when the queen is already on an empty edge or in a corner. B3 does not apply when the queen is already in a corner. B4 then moves to another corner.

Ties are all returned. That covers every mating move under Z1, every smallest cage under B1 and under FR1/FF1, every outside square at the same king distance under Z5, both directions under S3, every unattacked empty-edge or corner destination under B2–B4, and both diagonal steps under FR4 when both increase the distance from Black. The player may play any one of them.

A goal that depends on Black's reply is handled only by the sentence that names it. B1 says to proceed to phase two after any reply, and phase-two entry is checked then. B2 says to enter phase two if a cage exists after the reply, and otherwise to continue at B1. B3 and B4 continue at B1 whether or not the reply created a cage. Z2, Z3, and Z4 name Z5 or Z4 after any reply and keep the original corner. A check that FR5 or FF5 calls mate has no next rule.

## Three wording points

These three were genuine uncertainties. Each one changes which moves the method plays. The chosen reading is the one in `kqk_half_board.py`.

1. King approach square. The text says: "on the rank next to the queen on our king's side, a knight's move from Black, towards file h if Black is on files a--d, or towards file a if Black is on files e--h." The file-play sentence is the mirror. Chosen reading: the square exists only when a knight's move from Black lands on that neighboring line in the stated direction. Otherwise FR6 or FF6 supplies nothing and the scan continues at FR7 or FF7. Another reading would always name the lateral offset on that line, even when the offset is not a knight's move. That reading would send the king toward a square in many deeper cages, where this program waits with the queen instead. At depth 1 the two readings name the same square, because the gap is 2 and the knight offset is one file or one rank.

2. How FR1 tightens. The text says: "Move the queen to an unattacked square to tighten the rank cage as far as possible" and "before choosing the smallest cage." Chosen reading: among legal unattacked queen moves to a strictly smaller depth, after dropping knight-distance squares when Black is in a corner, keep every move of the minimum depth. The queen may change file. Another reading would allow only a slide along the queen's file. That reading would replace almost every shrinking move, and it would reach FR2 in positions where a diagonal unattacked square already tightens the cage. FR2 remains the later rule for the case the text describes: the one-step square along the file toward Black would tighten, and that square is attacked. FF1 is the same on the other axis. FR1 does not keep a guarded attacked square. B1 does, because B1 says so and FR1 says "unattacked".

3. When Z6 may move. Z2 through Z5 each begin with a situation. Z6 says only: "Z6 Corner mate. Move the queen to the mating square." The method also says: "Use the first rule in the phase that supplies a candidate." Z5 adds: "If our king is already on the support mating square when entering this rule, continue with Z6 without making a move." Chosen reading: while scanning the phase, Z6 supplies the queen move only when the queen already stands on a cage lock. An explicit Z6 continuation tries the mating-square move even if the queen has left the lock. The already-on-support case is the zero-move redirect labeled `Z5->Z6`. Another reading would treat any legal queen move to the mating square as a Z6 candidate as soon as Z1–Z5 supply nothing. That reading would take the mate from queen squares that are not locks and would skip the shift the earlier rules describe. On a fresh start of every legal position, phase zero selected Z1, Z2, or Z3, so this difference did not appear there. It appears when a continuation has reached Z5 or Z6.

The equal-distance case of FR4 ("away from Black's file") was read as every one-step diagonal onto Black's rank that strictly increases the file distance, with both moves returned when both do. The same applies to FF4. That reading did not have a serious competitor. In the legal-position scan under an FR1 or FF1 continuation it occurred 8 times and never returned two moves.

## Points that were clear

Depth is the whole side out to the edge. Oriented opposition is as written, and phase zero accepts either orientation. The two table rows are the two cage locks for that corner. The a8 knight-distance examples rotate and reflect. "Outside" the corner rectangle is beyond either queen line. Continuations skip the phase entry. S1, S2, and S3 play phase three immediately. There is no third rank or file rule between 2 and 4. The instructions' remark that mate follows within 50 White moves, with the half-move clock starting at zero, is a claim about the method. The program does not count moves.

## Instructions that do not name a next step

These are missing sentences, separate from the three wording choices above. No fallback was added.

B1 says to proceed to phase two after Black's reply. It does not say what to do if the reply leaves no cage. `PHASE2` with no cage returns no move.

The rules do not say how to answer a check to the white king. In a legal king-and-queen versus king position with White to move, the black king is not giving check: the kings would be adjacent, and the position would be illegal.

Phase zero can be entered by opposition without the queen standing on a knight-distance square. If Z1 then has no mating move, no later phase-zero rule is written for that position. No fallback was added.

## What was run

`python -m unittest test_kqk_half_board` — 26 tests, OK. Those tests check this reading against the written definitions and examples. They are not an author suite.

A fresh-start pass over the legal placements of the three pieces (144,508 of 249,984 placements) selected a move in every position: B1 73,276, B2 168, B3 272, B4 16, S1 30,444, S2 30,444, S3 9,056, Z1 376, Z2 448, Z3 8.

Every legal reply to every B1 candidate in those 73,276 positions still left a cage: 0 replies removed it. That is a run of this program. It does not turn the missing B1 sentence into a written rule, and it does not show that a person can follow the method.

960 of those fresh starts selected FR2 or FF2. The same style of continuation scan found 8 special checks and 0 positions in which FR4 or FF4 returned two moves.

No games were played, so nothing here measures moves to mate. Nothing here shows that a person can carry out the checks above over the board.
