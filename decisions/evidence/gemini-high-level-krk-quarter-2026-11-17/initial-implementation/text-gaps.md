# Text Gaps and Specification Review (`text-gaps.md`)

> **Checkpoint Status (Pre-Freeze Incremental Report):**
> This report records findings established during the independent reading of `/work/method.md` and `/work/companion/`, the implementation of `/work/krk_method.py`, the verification of all 16 worked examples in `method.md` and all 10 annotated PGN games in `companion/games/`, and the bounded 25-start smoke check (8,675 cached states). Exhaustive enumeration over all 175,168 legal starting positions is pending coordinator source freeze per the operational checkpoint instructions; Section 3 notes what is verified so far versus what awaits the exhaustive run.

---

## 1. Needed Help

**Verified finding (from independent implementation):**
The authoritative sections of `/work/method.md` (**Definitions**, **How to follow the instructions**, and **Playing instructions**) were sufficient on their own to settle every rule condition, candidate move set, remembered state, and phase/rule continuation in `/work/krk_method.py`. At no point was it necessary to consult **Explanations**, **Details and examples**, or `/work/companion/` to decide what a rule means or which moves it permits.

*Note on close-reading verification:*
- In **3.2 Shrink with king and rook** (`/work/method.md`, lines 180–181 and 189–195), the phase preamble states *"Before checking rules 3.2-3.4, determine the king shrink targets from the rook's current square"*, and step 2 states:
  > *"2. **Shrink with rook.** After Black's reply, if our king is on the rook's rank, move the rook one square along its file towards Black's king's rank. Otherwise move the rook one square along its rank towards Black's king's file. \*"*
  Because step 2's instruction defines the rook's move directly from the piece coordinates after Black's reply (`our king is on the rook's rank` vs. `otherwise`, and `towards Black's king's rank/file`), the playing instructions alone determine that the player only needs to remember that step 2 of `3.2` is pending (confirmed by `Explanations`, lines 451–453).

---

## 2. Contradictions

The following contradictions and discrepancies between the authoritative instructions (`/work/method.md`) and the explanatory/companion material (`/work/method.md` Explanations and `/work/companion/`) have been **verified**:

### 2.1 Quarter Cage Definition (Guarded vs. Unguarded Rook) and Pre-Connection Shading
- **Authoritative instruction (`/work/method.md`, Definitions, lines 49–53):**
  > "**Quarter cage.** Consider the rectangular blocks of board squares whose opposite corners are the rook's square and a board corner, including both. We call such a block a quarter cage when Black's king occupies a square of the block that is not on the rook's rank or file and our king is outside the whole block. The block's board corner is the quarter cage's corner."
- **Method explanation (`/work/method.md`, Explanations, lines 355–358):**
  > "The quarter cage definition describes geometry. Guarding is required by the individual building, shrinking and restoration instructions. A quarter cage can exist with an unguarded rook; phase one still connects the pieces before ordinary valid quarter cage play."
- **Contradictory companion text (`/work/companion/companion.md`, line 18, caption to `overview-1.svg`):**
  > "The guarded rook and the board edges define a rectangular cage."
- **Position and manifestation (`/work/companion/companion.md`, Game 1, move 2, lines 46–52; `/work/companion/images/krk-quarter-illustrated-rank-02.svg`):**
  - **FEN:** `8/8/8/1R6/8/K7/2k5/8 w - - 2 2` (White king `a3`, White rook `b5`, Black king `c2`, before `2. Rb4`).
  - Under `method.md`'s geometric definition, the 35-square block `b1–h5` (opposite corners `b5` and `h1`) is *already* a valid quarter cage before `2. Rb4`, even though the rook on `b5` is unguarded (`a3` and `b5` are at king distance 2).
  - Under `companion.md` line 18's statement that the *guarded* rook and board edges define the cage, no cage exists before `2. Rb4` (and rule `1.2` is titled *"Build the quarter cage"*). Yet `krk-quarter-illustrated-rank-02.svg` shades all 35 squares of `b1–h5` before `2. Rb4` is played.

### 2.2 Companion Target-Square Ring Rule vs. Diagrams for Rules `3.2`, `4.R2`, and `4.F2`
- **Companion rule statement (`/work/companion/companion.md`, line 20):**
  > "A green ring marks the target square of the illustrated rule only when that rule names one."
- **Authoritative instructions naming target squares (`/work/method.md`, lines 189–192, 234, 254):**
  - Rule `3.2`: *"If our king can move to a king shrink target, perform this two-move manoeuvre: 1. **King to shrink target.** Move our king to the king shrink target. \*"*
  - Rule `4.R2`: *"If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so"*
  - Rule `4.F2`: *"If the rook is on the rook cage lock square and our king can move onto the king cage lock square, do so"*
- **Contradiction in SVG diagrams (`/work/companion/images/`):**
  - Rules `3.2`, `4.R2`, and `4.F2` explicitly name their target squares (*"the king shrink target"* and *"the king cage lock square"*) both in `method.md` and in the companion's own captions.
  - However, the SVG diagrams for `3.2` (`krk-quarter-illustrated-rank-03.svg` at `8/8/8/8/1R6/K2k4/8/8 w - - 2 3`, `-05.svg`, `-10.svg`; `krk-quarter-illustrated-file-03.svg` at `8/8/8/2k5/8/3R4/2K5/8 w - - 2 3`, `-08.svg`), `4.R2` (`krk-quarter-illustrated-rank-17.svg` at `8/8/8/8/8/5K2/5R2/7k w - - 30 17`), and `4.F2` (`krk-quarter-illustrated-file-15.svg` at `k7/8/1RK5/8/8/8/8/8 w - - 26 15`) omit the green ring (`<circle>`), whereas `krk-quarter-illustrated-rank-16.svg` (`4.R1` at `8/8/8/8/8/5K2/4R3/6k1 w - - 28 16`, moving `Re2-f2`) and `krk-quarter-illustrated-file-14.svg` (`4.F1` at `8/k7/2K5/1R6/8/8/8/8 w - - 24 14`, moving `Rb5-b6`) *do* draw a green ring on the destination square of the move arrow.

### 2.3 Companion Shading of an Invalid $2 \times 2$ Quarter Cage
- **Authoritative instruction (`/work/method.md`, Definitions, lines 55–57 & Phase two, line 160):**
  > "**Valid quarter cage.** A quarter cage that does not consist of two times two squares.
  > **Invalid quarter cage.** A quarter cage consisting of two times two squares."
  > "### Phase two: build the quarter cage — **Enter if:** there is no quarter cage or there is an invalid quarter cage."
- **Companion statements (`/work/companion/companion.md`, lines 18, 20, 438 & `krk-quarter-illustrated-b1-01.svg`):**
  > Line 18: "The guarded rook and the board edges define a rectangular cage."
  > Line 20: "Pale shading marks the current cage."
  > Line 438: "The quarter cage of two times two squares is invalid."
- **Position:** `8/8/8/8/8/K7/1R6/k7 w - - 0 1` (White king `a3`, White rook `b2`, Black king `a1`).
  - `krk-quarter-illustrated-b1-01.svg` shades the four squares `a1, b1, a2, b2` with the identical pale shading (`#e3eeeb` / `#c0d7d2`) used for active valid quarter cages in Phases 3–5, even though Phase 2 treats an invalid quarter cage as equivalent to having no valid cage and abandons the rectangle to run the `2.1` corner mating task (`1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1#`).

---

## 3. Open Gaps

- **Verified status on text, examples, companion games, and 25-start smoke check:**
  No open instruction gaps have been found in the text, the 16 `method.md` worked examples, the 10 companion PGN games, or the 25-start smoke check (8,675 cached states).
- **Pending exhaustive verification:**
  Whether any of the 175,168 legal starting positions can reach a state where a rule condition or continuation is undetermined (`gap_rule`) or fails to supply a legal move (`missing_move` / `illegal_move`) will be determined conclusively by the exhaustive run (`python3 /work/verify_krk.py --full-run`) after the source is frozen.

---

## 4. Undefined or Inconsistent Terms

1. **"attacked by Black's king" vs. "guarded by Black's king" / "Square guarded by our king"**
   - `Definitions` (`/work/method.md`, lines 42–43) defines **"Square guarded by our king"** (*"A square next to our king, including diagonally"*), but does not define **"attacked by Black's king"**, which is used in Playing instructions `1.4` (line 155: *"to a square not attacked by Black's king"*) and `3.3` (line 201: *"because Black's king attacks it"*).
   - Meanwhile, `Explanations` (lines 526 and 529) describes the `3.3` condition using **"guards"** (*"3.3 when Black guards the king shrink target"*, *"Black guards it"*).

2. **"kings' edge file" and "kings' edge rank"**
   - Used in the **Corner mating task** (`/work/method.md`, lines 305 and 323: *"Move the rook along its rank to the file two files away from the kings' edge file"*, *"Move the rook along its file to the rank two ranks away from the kings' edge rank"*) without a formal entry in `Definitions`. Because `1.1` and `2.1` require Black's king to be in a corner (`a1, h1, a8, h8`) and the kings to be in opposition (`Follow A if the kings share a file; follow B if the kings share a rank`), the shared file is necessarily an edge file (`a` or `h`) and the shared rank is necessarily an edge rank (`1` or `8`).

3. **"shared line"**
   - Used in the bold heading of Rule `2.3` (`/work/method.md`, line 168: *"Step the rook off the shared line"*) and throughout `/work/companion/companion.md` (lines 444, 456, 461, 517), whereas `Definitions` only uses *"line"* inside **"One-line quarter cage"**. (In `method.md`, line 101 specifies that bold headings add no instruction, and `2.3`'s normative text explicitly states *"If the rook is on our king's rank... Otherwise the rook is on our king's file..."*.)

4. **Rule numbering of multi-move manoeuvres between `method.md` and `companion.md`**
   - In `/work/method.md` (`How to follow the instructions`, lines 103–106), rules are numbered `1.1`, `2.1`, `3.2`, `5.R2`, `5.F2`, with numbered manoeuvre steps `1.`, `2.`, `3.` inside them.
   - In `/work/companion/companion.md` and `/work/companion/games/*.pgn`, step numbers are appended in parentheses inconsistently:
     - For `3.2`, `5.R2`, and `5.F2`, step 1 is written without a suffix (`3.2`, `5.R2`, `5.F2`) and step 2 is written with `(2)` (`3.2(2)`, `5.R2(2)`, `5.F2(2)`).
     - For `1.1` and `2.1`, step 1 is written `1.1(1)` / `2.1(1)`, and in the Rule map table (`companion.md`, lines 510–511), both the 3-move manoeuvre's first step (*"Prepare rook waiting move"*) and the 1-move "Otherwise" branch (*"Rank mate"*) are given the identical label `1.1(1)`.

---

## Short Wording Proposals (Separate from Findings)

- **For `Definitions` (`Square guarded / attacked by a king`):** Add: *"A king attacks (and guards) the squares next to it, including diagonally (king distance one)."*
- **For `Corner mating task` (lines 304–305, 322–323):** Replace *"the kings' edge file"* / *"the kings' edge rank"* with *"the kings' shared file"* / *"the kings' shared rank"*.
- **For `companion.md` (line 18 & line 20):**
  - Line 18: Change *"The guarded rook and the board edges define a rectangular cage."* to *"The rook and two board edges define a rectangular quarter cage; with the rook guarded, Black cannot cross its walls."*
  - Line 20: Change *"A green ring marks the target square of the illustrated rule only when that rule names one."* to *"A green ring marks a target square that the pieces are approaching or avoiding (`3.3`, `4.R1`, `4.R4`, `4.F1`, `4.F4`) when it is not already the destination of White's move arrow (except on the final rook lock step of `4.R1`/`4.F1`)."*
