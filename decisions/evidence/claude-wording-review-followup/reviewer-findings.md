# Review of the revised wording in all five methods

Reviewed commit: **6d88883** on `kqk-half-and-quarter`, covering the 249
commits since `09f70ae`. Runtime source identity **834c26417cb870e3**,
built natively on macOS. Reviewer: Claude Code. Date: 2026-10-23.

I have seen project code in earlier sessions, so this is not the isolated
instruction-only review that the publication gate requires. In this session
each model below was written from its method document alone, without
reading `src/`. The controllers were used only as exported graphs for the
comparison afterwards.

## How the review was done

Method by method for the substance, with one shared pass at each end:

1. For each method, a document-only model follows every written rule,
   continuation and remembered fact. It never repairs a gap: it counts it.
2. The model explores every legal start, every permitted White choice and
   every Black reply. It is then compared with the controller's complete
   graph, two ways: every model state must have a controller node at the
   same position with the identical set of (move, rule), and every
   controller node must be matched. KRK half-board and KQK half-board also
   compare the axis carried by phase-two moves.
3. The explanation claims and worked examples are checked against the
   model, not the controller.
4. Shared pass: the common reading guidance, the uniqueness markers,
   early-mate continuations (Daniel's deep-red rule), actual-line
   repetition and terminology across methods.

## Results

| Method | Starts | Mate under every choice | Max | Mean L(s) | Controller nodes matched | Examples |
| --- | --- | --- | --- | --- | --- | --- |
| KRK half-board | 175,168 | all | 47 | 21.982188528 | 241,840 / 241,840 | 34 / 34 |
| KRK quarter-board | 175,168 | all | 36 | 24.956932773 | 178,232 / 180,048 | 34 / 35 |
| KQK half-board | 144,508 | all | 47 | 19.258144878 | 202,836 / 202,836 | 15 / 17 |
| KQK quarter-board | 144,508 | all | 37 | 15.537492734 | 293,144 / 293,144 | 3 / 3 |
| KQK knight approach | 144,508 | all | 33 | 15.516566557 | 193,772 / 193,772 | 28 / 28 |

Each figure matches the one already recorded for that method.

- **No failures in the text itself:** no stalemate, no lost piece, no
  position without a move, no state cycle, and no gap where the rules
  supply nothing. No board occurs three times on any actual line.
- **The KRK quarter-board gap is not label naming:** its unmatched nodes are
  1,808 phase-zero roots labelled C1/B1/"Quick" instead of Q1–Q3, which
  have identical move sets, plus the 8 states of **D1**.
- **The failed examples are wording only.** Their moves are correct.
- **Markers:** every starred instruction gives exactly one move wherever it
  is reached, in all five methods. Every rule that always gives one move
  carries a star.
- **Shared guidance:** the reading paragraph is byte-identical in all five
  documents.
- **Regression checks:** `cargo test --release --all-targets` and
  `tools/doc_gates.py` pass.

## D1 — DEEP RED — INSTRUCTION/CONTINUATION MISMATCH (KRK quarter-board controller)

The controller ends the game in 8 reachable states where the written
continuation prescribes another move.

- **Witness:** start `8/5K2/7k/8/8/8/8/R7 w - - 0 1` (Kf7, Ra1 against Kh6).
- **Written method:** 1. Rf1 (C4) Kh7 2. Rf6 (C3) Kh8 3. Rg6 (B2) Kh7
  4. Rf6 (MF2) Kh8 5. Rh6# (MF1).
- **Controller:** after 2...Kh8 it plays 3. Rh6#, labelled MF1.

After move 2 the position is `7k/5K2/5R2/8/8/8/8/8 w`, with "proceed to
phase two" remembered from C3. C3 reads: "Move the rook to a guarded square
- Then after any Black move, proceed to phase two." Phase two applies
because there is no cage: our king on f7 stands inside the f6–h8 block. B2
reads: "If the rook can move to a guarded square which builds a cage, do so."
Only Rg6 qualifies. The text never reaches phase five here, so MF1 is not
authorized.

The controller reaches the same board after MF2 (Rg6–f6), where MF1 is
correct. Its memory does not distinguish the two cases. All 8 states are
this pattern, reflected at the four corners and on both axes.

This is a controller defect against approved text, not a method question.
The fix is ordinary implementation work: the controller needs to remember
the C3 continuation, or equivalently not treat this board as phase five.
Both lines mate. The written line is two White moves longer from this
position.

## D2 — DEEP RED — INSTRUCTION/CONTINUATION MISMATCH (KQK half-board B1)

B1 can deliver checkmate, but its continuation is "Then after any Black
move, proceed to phase two", and phase one's result is "a cage". The text
does not authorize ending the game there.

- **Witness:** start `8/8/8/8/8/2Q5/k7/2K5 w - - 0 1` (Kc1, Qc3 against Ka2).
  Black is not in a corner, so phase zero does not apply, and there is no
  cage. B1 permits 1. Qb2#. Qb2 is guarded, makes the smallest file cage
  (depth one), and is not at knight distance from a1, so the corner
  exclusion does not remove it.
- **Scope:** 376 mating B1 choices in the model; 336 B1 terminal edges in
  the controller graph, which merges some states the model keeps apart.
  No other rule in any method delivers an unauthorized mate.
- **Prior records:** `decisions/kqk-early-mate-assessment.md` covers knight
  approach and quarter-board only; this case is not recorded there.

### Method correction proposed!!!!!!

**Give B1 the ending Daniel adopted for quarter-board A1 on 2026-10-23:**
"Then if this move produces mate, we are finished. Otherwise, after any
Black move, proceed to phase two." This leaves every permitted move
unchanged. The alternative, excluding mating B1 moves, would change play.

**Daniel, do you agree to adopt this B1 ending?** Nothing has been changed.

## D3 — Method correction proposed!!!!!! — continuing at a named rule

The common paragraph adopted for all five methods says: "When an instruction
names a rule, continue at that rule … On entering a phase, check its rules
in order and use the first one that supplies a candidate." The order-of-rules
sentence now covers only entering a phase. Read literally, nothing says what
to do when the named rule does not apply. The older wording ("Use the first
rule in the phase that supplies a candidate") covered both cases.

This is not rare. In most continuations the named rule does not apply, and
the player must go on to the following rules:

| Method | Continuations where the named rule does not apply |
| --- | --- |
| KRK half-board | FR1/FF1 19,744 of 33,280 each; FR3/FF3 1,020 of 1,140 each; B1 1,060 of 18,416 |
| KRK quarter-board | C1 81,144 of 81,344; R1 3,160 of 6,968; FR1/FF1 184 of 264 each |
| KQK half-board | FR1/FF1 13,168 of 24,544 each; Z5 8 of 768 |
| KQK quarter-board | R1 32,392 of 38,376; L1 1,104 of 1,576; M1 16 of 656 |
| Knight approach | F1 22,112 of 22,528; K1 2,624 of 22,760; M1 16 of 656 |

Concrete case (KRK half-board, file play): from White Ka3, Rb1 against
Kc3, FF4 plays Rc1+ and says "continue with FF3"; after Kd2, Black attacks
the rook, so FF3 applies. Had Black instead played Kd4, FF3 would not apply.
The text then names no next step. Every controller goes on to the
following rules: FF4 does not apply, and FF5 plays Kb4.

**Proposed wording:** "When an instruction names a rule, continue at that
rule, in the same or another phase, without rechecking the phase's entry
condition. From there, check the rules in order and use the first one that
supplies a candidate." This adds no player check and changes no move: it
states the order every controller already uses.

**Daniel, do you agree to adopt this sentence in all five methods?** Nothing
has been changed.

## Wording findings (editorial; no move changes)

### KRK half-board

- **W1:** FR2/FF2 still say "again move the rook…". Nothing has been done
  before that "again" could refer to.
- **W2:** B2 says "play it", but every square on an empty edge line that
  Black does not attack is permitted. B2 never gives exactly one move.
  "move it to any such square" would match B3/B4.

### KRK quarter-board

- **W3:** The R4 example says "The shrink target is e4". By the definition,
  this position has two shrink targets, d3 and e4. Suggest "The nearer
  shrink target, e4, lies between the kings".

### KQK half-board

- **W4:** "Ka1/Qc7 against Ke8 … FR6 plays Kb2" does not name the axis.
  Both cages exist there, and in file play FF1 gives Qd6. The neighbouring
  examples say "During rank play" or "in file play".
- **W5:** "B2 permits Qh3" gives check (Qh3+); elsewhere checks carry "+".
- **W6:** The explanations use "the forbidden corner pattern", which this
  document never defines. Its rules say "knight distance from that corner".
- **W7:** FR2/FF2 say "farther" and FR7/FF7 "furthest". KRK half-board now
  uses "farthest" throughout.
- **Already tracked in TASKS:** the glossary still says "Remain on our
  king's side of the chosen queen boundary". The model confirms the step
  never leaves that side: the clause is redundant.

### KQK quarter-board

- **W8:** "guarded square" is used in B1, A1, R1, R2 and the phase-two entry
  but not defined; only KRK quarter-board defines it. "Rank cage" and "File
  cage" head the table without a definition. I read them as one interior
  rank or one interior file.
- **W9:** R3 "the nearest queen shrink target": in 952 reached states both
  targets are equally near. The controller accepts either, so "a nearest
  queen shrink target" would say what is played.
- **W10:** "Interior size" is defined but never used.
- **W11:** L3's line "  - Then after any Black move, continue with L1."
  renders as a nested bullet in Markdown. It is the only such line in the
  five documents.

### KQK knight approach

- **W12:** Z1 "play the mate in one": in 240 reached states several mates in
  one exist. Quarter-board says "play any mate in one", half-board "play any
  move that checkmates". One shared wording would help.
- **W13:** "Empty edge line" still has the older wording ("A board-edge rank
  or file occupied by neither king. The line includes its two corner
  squares."). The other three documents that use the term share the newer
  definition.
- **W14:** "guarded square" (C1, K2) and "Rank cage"/"File cage" are
  undefined here too, as in W8.
- **W15:** "C2 permits Qh3" gives check (Qh3+), as in W5.

## Information: twofold repetition in KRK quarter-board

KRK quarter-board allows 736 boards to occur twice on one actual line, never
three times; the other four methods allow none. Most of these repeats lie
inside the phase-zero mating task. Example: from Kf8/Rd6 against Kh7, 1. Rf6
(C4) Kh8 2. Kf7 (C1, mating task) Kh7 3. Kf8, and the position after 1. Rf6
recurs. The D1 line above also repeats its position after 2...Kh8. No draw
claim is possible, so this is not a failure. It is worth knowing because
the measurement protocol checks board history.

## Scope

- This does not satisfy the publication gate's two-independent-AI
  requirement, and it says nothing about human usability.
- The optional KRK half-board extension was checked only for its uniqueness
  markers: FR0/FF0 give one move in every reached state.
- Codex's notes in this folder were left in place; only `review.md` and my
  checkers are mine.

## Reproduce

```text
cargo build --release --bins
python3 -X utf8 review-process/review/krk_half_document_model.py
python3 -X utf8 review-process/review/krk_half_document_examples.py
python3 -X utf8 review-process/review/krk_quarter_document_model.py
python3 -X utf8 review-process/review/krk_quarter_document_examples.py
python3 -X utf8 review-process/review/kqk_half_document_model.py
python3 -X utf8 review-process/review/kqk_half_document_examples.py
python3 -X utf8 review-process/review/kqk_quarter_document_model.py
python3 -X utf8 review-process/review/kqk_knight_document_model.py
python3 -X utf8 review-process/review/kqk_knight_document_examples.py
python3 -X utf8 review-process/review/repetition_witness.py
```

The models run the controller graph export themselves. `kqk_common.py`
holds the queen mechanics, exploration, comparison and repetition search;
`kqk_common.check_mechanics()` compares the queen mechanics with python-chess.
