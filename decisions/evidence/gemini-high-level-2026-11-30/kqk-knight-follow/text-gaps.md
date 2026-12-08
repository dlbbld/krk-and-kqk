# Text Gaps and Consistency Report: KQK Knight Follow

## 1. Needed Help

**The definitions and playing instructions alone were enough everywhere to settle the implementation.**

Every geometric concept (`Square guarded by our king`, `Square attacked by Black's king`, `Free corner`, `Knight distance`, `Quarter cage`, `Valid quarter cage`, `Queen cage lock squares`, `Support mating square`, `Mating square`, `Target cage`) is explicitly defined in `Definitions` ([method.md](file:///work/method.md#L29-L84)), and every phase entry condition, rule priority order, candidate move requirement, and turn-to-turn transition (`proceed to phase X` vs. `continue with X.Y`) is completely specified in `How to follow the instructions` ([method.md](file:///work/method.md#L85-L126)) and `Playing instructions` ([method.md](file:///work/method.md#L127-L220)). At no point were the explanations, worked examples, or illustrated companion needed to decide what a rule means or which moves it permits.

---

## 2. Contradictions

### 2.1 Number of Permitted Moves Under Rule `2.2` in `7k/8/8/8/8/8/8/K5Q1 w - - 0 1`

- **Position**: `7k/8/8/8/8/8/8/K5Q1 w - - 0 1` (White king `a1`, queen `g1`; Black king `h8`; White to move at the start of the game, entering Phase 2).
- **Playing instructions** ([method.md](file:///work/method.md#L170-L174)):
  > *"- **2.2 Move to an adjacent rank or file.** Move the queen to a square on a rank next to Black's king's rank or on a file next to Black's king's file. The queen may move along such a rank or file if she is already on it. Choose a square guarded by our king or not attacked by Black's king, keeping a valid quarter cage with the same quarter cage corner."*
- **Explanations** ([method.md](file:///work/method.md#L253-L256)):
  > *"With our king on a1 and queen on g1 against Black's king on h8, **Qg6** would stalemate. The queen is already on a file next to Black's file. Rule 2.2 permits **Qg2, Qg3, Qg4, Qg5** on that file and **Qa7** on the adjacent rank. Of those five choices, **Qg5** builds the target cage."*
- **Companion text and PGN comment** ([companion.md](file:///work/companion/companion.md#L238) and [kqk-knight-follow-illustrated-along-neighbouring-file.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-along-neighbouring-file.pgn#L15)):
  > *"Rule 2.1 supplies no move. Rule 2.2 can use an eligible square anywhere on the neighbouring rank or file. From g1, Qg5 and Qg2 both stay on the g-file next to Black's h-file. Qa7 uses the neighbouring seventh rank. All three keep a valid quarter cage with corner h8 and land outside the black king's attack."*
- **Finding**: Under the playing instructions (and as explicitly confirmed in `method.md` Explanations), Rule `2.2` permits **five** moves (`Qg2`, `Qg3`, `Qg4`, `Qg5`, and `Qa7`). The companion caption and PGN annotation list only `Qg5`, `Qg2`, and `Qa7` and refer to them as *"All three"*, omitting `Qg3` and `Qg4`.

### 2.2 General Claim That Phase 0 Positions Are Played by `4.1` When Reached Later in a Game

- **Position**: `k7/8/K7/3Q4/8/8/8/8 w - - 0 1` (White king `a6`, queen `d5`; Black king `a8`), reached at move 1 vs. reached at move 2 from `8/1k6/K7/8/3Q4/8/8/8 w - - 0 1` after `1. Qd5+ {1.1} Ka8` (one of 96 such legal boards).
- **Playing instructions** ([method.md](file:///work/method.md#L93-L96), [method.md](file:///work/method.md#L131-L136), [method.md](file:///work/method.md#L143-L145), [method.md](file:///work/method.md#L161-L176)):
  > *"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."*
  > *"**Enter if [Phase zero]:** Black's king is in a corner, our king guards the square diagonally next to that corner, and the queen can move to that square."*
  > *"- **1.1 Build a valid quarter cage.** ... Then after any Black move, proceed to phase two."*
  > *"**Enter if [Phase two]:** there is no target cage and the queen is not at knight distance."*
- **Companion text and PGN comment** ([companion.md](file:///work/companion/companion.md#L166) and [kqk-knight-follow-illustrated-corner-mate.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-corner-mate.pgn#L15)):
  > *"Phase zero is checked at the start only; when the same position arises later in a game, phase four's 4.1 plays the same move."*
- **Finding**: While true for the 24 boards where a target cage is already present and White's king stands on the support mating square (such as `k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`), the companion's claim contradicts the playing instructions on 96 other legal boards that satisfy Phase 0's entry condition. On `k7/8/K7/3Q4/8/8/8/8 w - - 0 1`, starting at move 1 enters Phase 0 and plays `1. Qb7#` under `0.1`; when that exact board arises on move 2 after `1. Qd5+ {1.1} Ka8`, the playing instructions proceed to **Phase 2** (since `d5` is not a lock square and is not at knight distance from `a8`) and Rule `2.2` plays `2. Qb5` or `2. Qd7`, not `2. Qb7#` under `4.1`.

---

## 3. Open Gaps

**There are no open gaps in any reachable position.** Across all $144{,}508$ legal starting positions and all reachable `(board, remembered_state)` states, the playing instructions determine a non-empty set of legal White moves at every turn (`0` instruction-gap results), and every permitted continuation terminates in checkmate within 31 White moves.

One theoretical point in the text is worth recording (even though geometric invariants prevent it from ever causing a divergence on a reachable board):
- In Phase 2, the descriptive **Exit state** ([method.md](file:///work/method.md#L165-L166)) remarks: *"Either 2.1 or 2.2 can already have built the target cage. In that case, skip phase three and proceed to phase four."* Meanwhile, the operative text of Rule **`2.2`** ([method.md](file:///work/method.md#L175-L176)) states: *"After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."* Because `How to follow the instructions` ([method.md](file:///work/method.md#L125)) specifies that the exit state *"adds no check for the player"*, the operative rule is `2.2`. Fortunately, whenever `2.2` places the queen on a queen cage lock square (creating a target cage), the target cage confines Black's king to two adjacent edge squares — the corner square (which is not at knight distance from the lock square) and its edge neighbour (which *is* at knight distance from the lock square). Because `2.2` is only reached when `2.1` could not move to knight distance, Black's king must be in the corner when `2.2` moves to the lock square, forcing Black's king to step to the edge neighbour on its reply. Thus the queen is *always* at knight distance after Black's reply whenever `2.2` builds a target cage, so `2.2` always proceeds to Phase 3, whose entry condition (*"there is no target cage"*) fails and advances play to Phase 4.

---

## 4. Undefined or Inconsistent Terms

1. **"wall"** ([method.md](file:///work/method.md#L270): *"would stand elsewhere in the resulting quarter cage, including on a wall"*; [kqk-knight-follow-illustrated-interior.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-interior.pgn#L16): *"A wall that keeps our king outside must run along the third rank"*) and **"queen boundaries"** ([companion.md](file:///work/companion/companion.md#L52): *"files a-h and ranks 2-8, including the queen boundaries"*):
   - Used in `Explanations` and the companion to refer to the segments of the queen's rank and file that bound the quarter cage rectangle, but neither term is defined in `Definitions`.
2. **"invert" / "inversion"** ([method.md](file:///work/method.md#L187), [method.md](file:///work/method.md#L190), [method.md](file:///work/method.md#L262); [companion.md](file:///work/companion/companion.md#L18), [companion.md](file:///work/companion/companion.md#L82), [companion.md](file:///work/companion/companion.md#L262)):
   - Used in the bold headings of Rules `3.2` and `3.3`, in `Explanations`, and in the companion to describe moving the queen along an edge file or rank from one side of Black's king to knight distance on the other side, without an entry in `Definitions`. (Because rule headings add no instruction and `3.2`/`3.3` state the required move explicitly, this causes no ambiguity in play.)
3. **"straight off that edge"** ([method.md](file:///work/method.md#L214-L215), Rule `4.3`: *"If our king is on the edge of the board and diagonally next to our queen, move our king one square straight off that edge"*; also *"two straight steps"* in [companion.md](file:///work/companion/companion.md#L24)):
   - "Straight" is used to mean an orthogonal step along a rank or file (perpendicular to the board edge in `4.3`), contrasting with "diagonally", but is not defined in `Definitions`. (Because no square diagonally next to a queen cage lock square is a board corner, our king can never stand on two edges simultaneously when `4.3` applies, so "that edge" and "one square straight off that edge" are always unique.)
4. **Abbreviated cage and square terms in the companion**:
   - `Definitions` defines **Quarter cage**, **Valid quarter cage**, and **Queen cage lock squares**. The companion frequently shortens these to **"cage"** / **"the current cage"** ([companion.md](file:///work/companion/companion.md#L20)), **"valid cage"** ([companion.md](file:///work/companion/companion.md#L62), [companion.md](file:///work/companion/companion.md#L72), [companion.md](file:///work/companion/companion.md#L82), [companion.md](file:///work/companion/companion.md#L92)), and **"its cage lock square"** ([companion.md](file:///work/companion/companion.md#L18), [companion.md](file:///work/companion/companion.md#L20), [companion.md](file:///work/companion/companion.md#L112)).
5. **"halfmove clock"** ([method.md](file:///work/method.md#L7)) vs. **"half-move clock"** ([companion.md](file:///work/companion/companion.md#L332)):
   - Minor spelling/hyphenation variation between the method document and the companion.

---

## 5. Short Wording Proposals (Separate from Findings)

- **For `method.md` Rule `4.3` (clarifying "straight off that edge")**:
  > *"- **4.3 Walk around the queen.** \* If our king is on an edge rank or file and diagonally next to our queen, move our king one square orthogonally off that edge."*
- **For `method.md` Rule `3.1` (making the target-cage invariant explicit in the rule text rather than only in the Note)**:
  > *"- **3.1 Corner finish.** \* If Black's king is in a corner, move the queen to the reachable queen cage lock square of that corner - Then after any Black move, continue with 4.1."*
- **For `companion/companion.md` (`2.2: along the neighbouring file`)**:
  > *"From g1, Qg2, Qg3, Qg4 and Qg5 all stay on the g-file next to Black's h-file, and Qa7 uses the neighbouring seventh rank. All five keep a valid quarter cage with corner h8 and land outside the black king's attack."*
- **For `companion/companion.md` (`0.1: the corner mate comes first`)**:
  > *"Phase zero is checked at the start only; when this position (where the target cage is already present and our king stands on the support mating square) arises later in a game, phase four's 4.1 plays the same move."*
