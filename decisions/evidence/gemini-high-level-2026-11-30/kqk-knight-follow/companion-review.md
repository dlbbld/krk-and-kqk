# Companion Review: KQK Knight Follow

This report reviews `companion/companion.md`, the 19 annotated PGN games in `companion/games/`, and the 28 SVG diagrams in `companion/images/` against our independent implementation of `method.md`.

---

## 1. Correctness

### Scope of Verification

- **Checked completely**:
  - **All 19 PGN games in `companion/games/`** (the 13 games linked in `companion/companion.md` plus the 6 additional PGN files in `companion/games/`): starting FENs, every White move against the method's permitted choices under the exact remembered state reached at that turn, every `[%rule ...]` and `[%phase ...]` comment tag, `WhiteMoveCount` and `RulesCovered` PGN headers, legality of every Black reply, and checkmate termination.
  - **The 31-move longest-defence game** (`companion/games/kqk-knight-follow-illustrated-longest.pgn` and the embedded PGN in `companion/companion.md`): verified against our exhaustive table of $L(s, \text{state})$ values that the starting position has $L(s) = 31$ (the global maximum over all $144{,}508$ starts) and that every single White move and Black reply in the 31-move game preserves the maximum remaining length $31 - k$.
  - **Every factual claim in `companion/companion.md` and PGN comments** about squares, attacked/guarded squares, quarter cages, valid quarter cages, cage corners, cage square counts, target cages, queen cage lock squares, support mating squares, mating squares, uniqueness claims (*"the only move"* / *"Black's only reply"*), and lists of alternative permitted White moves and legal Black replies.
  - **All 28 SVG diagram files in `companion/images/*.svg`** via XML and coordinate parsing: piece placements (`<use>` coordinates and `<desc><pre>` ASCII board representations), White move arrows (`<line>` and `<polygon class="arrow">`), Black reply arrows (`<g class="black-reply" data-uci="...">`), shaded quarter-cage squares (`#c0d7d2` / `#e3eeeb` overlays), mated king square highlighting (`#efc6ae` on `b1` in `kqk-knight-follow-illustrated-complete-12.svg`), and target rings (`<circle>` on the queen cage lock square and support mating square).
- **Checked in part / could not check**:
  - Visual browser rendering of the SVGs was checked geometrically from the SVG XML definitions rather than via a raster screen view.
  - External references mentioned in the text (`Printable PDF` on line 5 of `companion.md`, `island book` on line 224 of `method.md`, and `reproduction and artwork credits` on line 334 of `companion.md`) refer to files outside the workspace packet and could not be checked.

### Replay Result Across All 19 PGN Games

Every White move in all 19 PGN files is permitted by the method under the remembered state reached at that point, every printed rule number and phase number matches the rule that selects the move, every Black reply is legal, every game ends in checkmate on the stated move, and all 28 SVG diagrams match their corresponding board positions, cage shadings, target circles, and move arrows.

### Wrong, Incomplete, or Misleading Items

1. **Incomplete list of permitted White moves under Rule 2.2 ("All three" instead of five)**
   - **Game / location**: [companion.md](file:///work/companion/companion.md#L232-L242) (`### 2.2: along the neighbouring file`) and [kqk-knight-follow-illustrated-along-neighbouring-file.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-along-neighbouring-file.pgn#L14-L15), **Move 1 (`1. Qg5`)**, FEN `7k/8/8/8/8/8/8/K5Q1 w - - 0 1` (White king `a1`, queen `g1`; Black king `h8`).
   - **Quotation**:
     > *"Rule 2.1 supplies no move. Rule 2.2 can use an eligible square anywhere on the neighbouring rank or file. From g1, Qg5 and Qg2 both stay on the g-file next to Black's h-file. Qa7 uses the neighbouring seventh rank. All three keep a valid quarter cage with corner h8 and land outside the black king's attack."*
   - **Correction**: Rule `2.2` permits **five** moves in this position, not three: **`Qg2`, `Qg3`, `Qg4`, `Qg5`** on the g-file and **`Qa7`** on the seventh rank. All five keep a valid quarter cage with corner `h8` and are not attacked by Black's king on `h8`. (In fact, [method.md](file:///work/method.md#L255-L256) states: *"Rule 2.2 permits **Qg2, Qg3, Qg4, Qg5** on that file and **Qa7** on the adjacent rank. Of those five choices, **Qg5** builds the target cage."*) The caption in `companion.md` and the PGN comment omit `Qg3` and `Qg4` and say *"All three"*, misleadingly implying that only three moves are eligible.

2. **Wrong general claim about what happens when a Phase 0 position arises later in a game**
   - **Game / location**: [companion.md](file:///work/companion/companion.md#L166) (`### 0.1: the corner mate comes first`) and [kqk-knight-follow-illustrated-corner-mate.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-corner-mate.pgn#L15), **Move 1 (`1. Qb7#`)**, FEN `k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`.
   - **Quotation**:
     > *"Phase zero is checked at the start only; when the same position arises later in a game, phase four's 4.1 plays the same move."*
   - **Correction**: While for this specific board (`k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`) and the 23 other boards where the queen is already on a lock square and White's king is on the support mating square, a later occurrence in a game is indeed in Phase 4 and plays the same mating move under `4.1`, there are **96 other legal boards** where Phase 0's entry condition holds at the start (`0.1` plays immediate corner mate), **yet when those same 96 boards arise later in a game, play is in Phase 2 (rule `2.2`), not Phase 4 (`4.1`), and does not play the corner mate on that turn!**
     - *Concrete counterexample board*: `k7/8/K7/3Q4/8/8/8/8 w - - 0 1` (White king `a6`, queen `d5`; Black king `a8`).
       - At the start of a game (`start`), Black's king is in corner `a8`, our king `a6` guards `b7`, and the queen `d5` can move to `b7`, so Phase 0 (`0.1`) plays **`1. Qb7#`**.
       - When the exact same board `k7/8/K7/3Q4/8/8/8/8 w - - 0 1` is reached on move 2 from starting position `8/1k6/K7/8/3Q4/8/8/8 w - - 0 1` via `1. Qd5+ {1.1} Ka8`, White's remembered state is `proceed to phase two`. There is no target cage (`d5` is not a lock square) and `d5` is not at knight distance from `a8`, so White enters **Phase 2** and rule **`2.2`** plays **`2. Qb5`** or **`2. Qd7`** (not `2. Qb7#` under `4.1`).

3. **Unmentioned tied permitted alternatives in `kqk-knight-follow-illustrated-diagonal-straight.pgn` move 1**
   - **Game / location**: [kqk-knight-follow-illustrated-diagonal-straight.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-diagonal-straight.pgn#L16-L17), **Move 1 (`1. Qe4`)**, FEN `1k6/8/8/8/8/3K1Q2/8/8 w - - 0 1`.
   - **Quotation**:
     > *"Our king d3 is inside the block between queen f3 and corner a8, so there is no quarter cage yet. Qe4 builds a valid quarter cage with corner a8 and leaves our king outside it. After Black's reply, proceed to phase two."*
   - **Correction**: Unlike the other PGN comments in the companion packet (which systematically list all other permitted White moves at each turn), this comment does not mention the **eight** other White moves that Rule `1.1` permits in this position: **`Qc6`, `Qd5`, `Qf4+`, `Qf5`, `Qf6`, `Qf7`, `Qg4`, `Qh5`**.

4. **Six annotated PGN games in `companion/games/` are omitted from `companion/companion.md`**
   - **Location**: `companion/games/` contains 19 PGN files, but `companion/companion.md` only embeds or links 13 of them. The remaining 6 files — [kqk-knight-follow-illustrated-diagonal-straight.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-diagonal-straight.pgn), [kqk-knight-follow-illustrated-edge-file-follow.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-edge-file-follow.pgn), [kqk-knight-follow-illustrated-edge-rank.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-edge-rank.pgn), [kqk-knight-follow-illustrated-follow.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-follow.pgn), [kqk-knight-follow-illustrated-interior.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-interior.pgn), and [kqk-knight-follow-illustrated-two-squares.pgn](file:///work/companion/games/kqk-knight-follow-illustrated-two-squares.pgn) — are never linked in `companion/companion.md`.

---

## 2. Coverage

### What the Companion Shows

- **Phases**: All five phases (`Phase 0`, `Phase 1`, `Phase 2`, `Phase 3`, `Phase 4`) are demonstrated, including starting directly in each phase at move 1 (`Phase 0` in `corner-mate`, `Phase 1` in `complete`, `Phase 2` in `adjacent-line`, `Phase 3` in `edge-file`, `Phase 4` in `king-detour`).
- **Rules**: All 16 rules (`0.1`, `1.1`, `1.2`, `1.3`, `1.4`, `2.1`, `2.2`, `3.1`, `3.2`, `3.3`, `3.4`, `3.5`, `4.1`, `4.2`, `4.3`, `4.4`) are exercised across the 13 games in `companion.md` (and across the 19 PGN files).
- **Remembered facts and continuations shown**:
  - `1.1` $\to$ `proceed to phase two`: entering Phase 2 (`complete`), skipping Phase 2 to enter Phase 3 (`another-corner`, `longest`), and skipping both Phases 2 and 3 to enter Phase 4 when `1.1` directly builds a target cage (`guarded-build`).
  - `1.2` $\to$ both outcomes after Black's reply: `proceed to phase two` when Black's reply completes a valid quarter cage (`edge-line-cage`) and `continue with 1.1` when Black's reply leaves no valid quarter cage (`edge-line-no-cage`, `interior`).
  - `1.3` $\to$ `continue with 1.1` (`complete`, `interior`, `longest`) and `1.4` $\to$ `continue with 1.1` (`another-corner`).
  - `2.1` $\to$ `proceed to phase three`: entering Phase 3 (`complete`, `edge-line-cage`, `edge-line-no-cage`) and skipping Phase 3 to Phase 4 when `2.1` builds the target cage (`adjacent-line` move 3).
  - `2.2` $\to$ `continue with 2.1` when Black's reply leaves the queen not at knight distance (`adjacent-line` moves 1–2) and `proceed to phase three` (skipping Phase 3 to Phase 4 because the target cage is already built) when Black's reply puts the queen at knight distance (`along-neighbouring-file`).
  - `3.1` $\to$ `continue with 4.1` (`corner-finish`, `interior`, `two-squares`).
  - `3.2` $\to$ `continue with 3.1` (`complete`, `edge-rank`) and `3.3` $\to$ `continue with 3.1` (`another-corner`, `edge-file`, `edge-file-follow`).
  - `3.4` $\to$ `continue with 3.1` when no target cage is created, and `continue with 4.1` when the target cage is created.
  - `3.5` $\to$ `continue with 3.1` (`complete`, `interior`, `longest`).
  - `4.2`, `4.3`, `4.4` $\to$ `continue with 4.1`, and `4.1` $\to$ checkmate.
- **Special situations shown**:
  - Stalemate avoidance when Black's king is in a corner (`3.1` in `corner-finish`).
  - Building a valid quarter cage on a square attacked by Black's king and guarded by White's king (`1.1` in `guarded-build`).
  - A `3.4` following move from knight distance to knight distance that enlarges the quarter cage from 15 to 16 squares (`follow-enlarges`).
  - King walk around the queen off the board edge (`4.3` in `king-detour`).
  - The 31-move longest defence (`longest`).

### Assessment and Main Coverage Gaps (Most Important First)

While the companion covers all 16 rules and most transitions well, several important branches and edge cases of the method are missing from `companion.md` (ordered most important first):

#### Gap 1 (Most Important): Rule `1.2` delivering immediate checkmate
Rule `1.2` contains a dedicated termination clause (*"If this move gives checkmate, the game is over"*, and Phase 1's exit state explicitly lists *"or checkmate by 1.2"*). Neither `companion.md` nor any of the 19 PGNs illustrates a game ending by checkmate under Rule `1.2`.
- **Proposed example game from our implementation**:
  - **Starting FEN**: `8/8/8/8/8/k7/2KQ4/8 w - - 0 1` (White king `c2`, queen `d2`; Black king `a3`).
  - **Explanation**: There is no quarter cage (`c2` lies inside the block between `d2` and `a8`/`a1`), and no legal queen move from `d2` can build a valid quarter cage (our king on `c2` blocks rank 2 to the left; `Qb4+` is attacked by Black's king `a3` and not guarded by `c2`; `Qc3+` and `Qa5#` share rank 3 or file a with `a3`). The queen `d2` is off the edge, so Rule `1.2` moves it to an edge square not attacked by Black's king: **`1. Qa5# {1.2}`**, delivering immediate checkmate.
  - **Complete line with rules**:
    `1. Qa5# {1.2} 1-0` (Tied `1.2` alternatives at move 1: `Qc1+`, `Qd1`, `Qd8`, `Qe1`, `Qh2`, `Qh6`).

#### Gap 2: Rule `2.2` proceeding into Phase 3 (rather than looping to `2.1` or jumping directly to Phase 4)
Rule `2.2` states: *"After any Black move, if the queen is at knight distance, proceed to phase three. Otherwise, continue with 2.1."* In `companion.md`, the two `2.2` examples either loop back to `2.1` (`adjacent-line`) or skip Phase 3 directly into Phase 4 because `1. Qg5` already placed the queen on a lock square (`along-neighbouring-file`). No example shows `2.2` followed by a Black reply that puts the queen at knight distance without a target cage so that play actually enters **Phase 3**.
- **Proposed example game from our implementation**:
  - **Starting FEN**: `8/8/8/8/6k1/8/8/KQ6 w - - 0 1` (White king `a1`, queen `b1`; Black king `g4`).
  - **Explanation**: There is a valid quarter cage with corner `h8`, and `2.1` supplies no move because no square at knight distance from `g4` is reachable from `b1` while keeping corner `h8`. Rule `2.2` plays `1. Qd3 {2.2}` (reaching the third rank, adjacent to Black's fourth rank). When Black replies `1... Kf4`, the queen on `d3` is now at knight distance from `f4` and there is no target cage, so play proceeds into **Phase 3** and Rule `3.4` follows with `2. Qe2 {3.4}`.
  - **Complete line with rules**:
    `1. Qd3 {2.2} Kf4 2. Qe2 {3.4} Kg5 3. Qe4 {3.4} Kh6 4. Qf5 {3.4} Kg7 5. Qe6 {3.4} Kh8 6. Qe7 {3.1} Kg8 7. Kb2 {4.4} Kh8 8. Kc3 {4.4} Kg8 9. Kd4 {4.4} Kh8 10. Ke5 {4.4} Kg8 11. Kf6 {4.4} Kh8 12. Qg7# {4.1} 1-0`

#### Gap 3: Three-move Phase 1 sequence `1.2` $\to$ `1.3` $\to$ `1.1` omitted from `companion.md`
`method.md` notes that Phase 1 takes at most three White moves. When an interior queen moves to the edge under `1.2`, Black's reply may leave no valid quarter cage AND still leave no building move under `1.1`, forcing `1.3` (edge to corner) on move 2 and `1.1` (build from corner) on move 3. This 3-move Phase 1 trajectory is present in the unlinked file `companion/games/kqk-knight-follow-illustrated-interior.pgn`, but is completely absent from `companion/companion.md`.
- **Proposed example game from our implementation** (linking or embedding `kqk-knight-follow-illustrated-interior.pgn`):
  - **Starting FEN**: `8/8/1Q6/8/3K4/8/2k5/8 w - - 0 1` (White king `d4`, queen `b6`; Black king `c2`).
  - **Complete line with rules**:
    `1. Qd8 {1.2} Kc1 2. Qa8 {1.3} Kc2 3. Qa3 {1.1} Kd1 4. Qc3 {2.1} Ke2 5. Ke4 {3.5} Kf1 6. Qe3 {3.4} Kg2 7. Qf4 {3.4} Kh1 8. Qg4 {3.1} Kh2 9. Kf3 {4.4} Kh1 10. Qg2# {4.1} 1-0`

#### Gap 4: Side-by-side playout of tied `3.4` choices that diverge between Phase 4 (`continue with 4.1`) and Phase 3 (`continue with 3.1`)
`method.md` (line 264) highlights that when `3.4` offers two moves (`Qb5` and `Qc6`), their continuations differ: `Qb5` builds the target cage (`continue with 4.1`), whereas `Qc6` keeps play in Phase 3 (`continue with 3.1`). `companion.md` shows the `Qb5` branch in `3.3: invert from an edge file`, while the `Qc6` branch (`companion/games/kqk-knight-follow-illustrated-edge-file-follow.pgn`) is left unlinked in `companion/games/`.
- **Proposed example game from our implementation**:
  - **Starting FEN**: `8/8/1k6/8/Q7/3K4/8/8 w - - 0 1` (White king `d3`, queen `a4`; Black king `b6`).
  - **Complete line with rules (showing the `2. Qc6` branch)**:
    `1. Qc4 {3.3} Ka7 2. Qc6 {3.4} Kb8 3. Qd7 {3.4} Ka8 4. Kc4 {4.4} Kb8 5. Kc5 {4.2} Ka8 6. Kc6 {4.2} Kb8 7. Qb7# {4.1} 1-0`

#### Gap 5: Starting position with Black's king in a corner where Phase 0 is skipped (and contrasted with a board where `0.1` applies at the start vs `2.2` later)
`companion.md` only shows a cornered Black king at move 1 when `0.1` succeeds (`k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`) or when `2.2` applies with our king far away (`7k/8/8/8/8/8/8/K5Q1 w - - 0 1`) or `4.3` (`k3K3/3Q4/8/8/8/8/8/8 w - - 0 1`). It never shows a position where Black's king is in a corner and our king guards the mating square (`b7`), yet Phase 0 is skipped because the queen cannot legally reach `b7` in one move, nor does it show one of the 96 boards that play `0.1` at the start of a game but play `2.2` when reached on move 2.
- **Proposed example game from our implementation**:
  - **Starting FEN**: `8/1k6/K7/8/3Q4/8/8/8 w - - 0 1` (White king `a6`, queen `d4`; Black king `b7`).
  - **Complete line with rules**:
    `1. Qd5+ {1.1} Ka8 2. Qd7 {2.2} Kb8 3. Kb6 {4.2} Ka8 4. Kc6 {4.2} Kb8 5. Qb7# {4.1} 1-0`
    *(Note: After `1. Qd5+ {1.1} Ka8`, the board is `k7/8/K7/3Q4/8/8/8/8 w - - 0 1`. Had the game started from that board on move 1, Phase 0's `0.1` would have played `1. Qb7#` immediately; because it is reached on move 2 after `1.1`, Phase 0 is not checked and Phase 2's `2.2` plays `2. Qd7` or `2. Qb5`.)*

---

## 3. Explanation

### Captions That Could Lead to a Wrong General Conclusion & Differences Between Companion and Method Document

1. **Eligible squares along an adjacent file in Rule `2.2`**
   - **Where they differ**:
     - [method.md](file:///work/method.md#L253-L256) (Explanations, Phase two): *"With our king on a1 and queen on g1 against Black's king on h8, **Qg6** would stalemate. The queen is already on a file next to Black's file. Rule 2.2 permits **Qg2, Qg3, Qg4, Qg5** on that file and **Qa7** on the adjacent rank. Of those five choices, **Qg5** builds the target cage."*
     - [companion.md](file:///work/companion/companion.md#L238) (`2.2: along the neighbouring file`): *"From g1, Qg5 and Qg2 both stay on the g-file next to Black's h-file. Qa7 uses the neighbouring seventh rank. All three keep a valid quarter cage with corner h8 and land outside the black king's attack."*
   - **Risk to reader (prediction)**: A human reader reading *"From g1, Qg5 and Qg2 both stay on the g-file... Qa7 uses the neighbouring seventh rank. All three keep a valid quarter cage..."* is likely to conclude that `Qg3` and `Qg4` are somehow disallowed by Rule `2.2`.
   - **Proposed wording for `companion.md`**:
     > *"Rule 2.1 supplies no move. Rule 2.2 can use any eligible square on the neighbouring rank or file. From g1, Qg2, Qg3, Qg4 and Qg5 all stay on the g-file next to Black's h-file, and Qa7 uses the neighbouring seventh rank. All five keep a valid quarter cage with corner h8 and land outside the black king's attack; of these, Qg5 already builds the target cage."*

2. **Phase 0 (`0.1`) vs. later occurrences of the same board position**
   - **Location**: [companion.md](file:///work/companion/companion.md#L166) (`0.1: the corner mate comes first`).
   - **Caption**: *"Phase zero is checked at the start only; when the same position arises later in a game, phase four's 4.1 plays the same move."*
   - **Difference / risk to reader (prediction)**: [method.md](file:///work/method.md#L98-L99) states the general rule accurately (*"Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it"*). The companion's statement that *"when the same position arises later in a game, phase four's 4.1 plays the same move"* is true only when the position also happens to be a Phase 4 position (with a target cage and White's king on the support mating square, which holds for 24 boards). A human reader (**prediction**) would naturally generalize this caption to think that *any* position satisfying Phase 0's entry condition will be mated in one move by `4.1` if reached later in a game — whereas on 96 other boards satisfying Phase 0's entry condition, a later occurrence in a game is in Phase 2 (`2.2`) and plays a cage-shrinking move instead of immediate checkmate.
   - **Proposed wording for `companion.md`**:
     > *"Phase zero is checked at the start only; when this position (which already has the target cage on d7 and our king on the support mating square c6) arises later in a game, phase four's 4.1 plays the same mating move."*

3. **Whether an inversion (`3.2` / `3.3`) always changes and shrinks the quarter cage**
   - **Where captions differ**:
     - [companion.md](file:///work/companion/companion.md#L82) (Game 1, move 5, `3.2`): *"The valid cage changes corner from a8 to a1. An inversion may change the corner; a following move of 3.4 keeps it."*
     - [companion.md](file:///work/companion/companion.md#L262) (`3.3: invert from an edge file`): *"Qc4 moves along the queen's rank to knight distance and shrinks the cage by changing its corner to a8."*
     - [method.md](file:///work/method.md#L187-L192): Rules `3.2` and `3.3` simply instruct to move the queen along its file/rank to knight distance from Black's king, without mentioning the cage corner.
   - **Risk to reader (prediction)**: In fact, every inversion under `3.2` or `3.3` steps across Black's king's rank or file from an edge rank/file, which *always* changes the quarter cage's corner to the neighbouring corner and reduces that dimension of the cage from 8 squares to 6 squares. Saying *"An inversion may change the corner"* in Game 1 move 5 is intended to contrast `3.2`/`3.3` (which are permitted to change the corner) with `3.4` (which is required to keep the same corner), but a human reader (**prediction**) could read *"may"* as implying that some `3.2`/`3.3` inversions keep the same corner.
   - **Proposed wording for `companion.md` (Game 1, move 5)**:
     > *"The valid cage changes corner from a8 to a1. Unlike a following move of 3.4, which must keep the same corner, an inversion changes the corner."*

4. **Why `3.1` is needed when Black's king is in a corner**
   - **Location**: [companion.md](file:///work/companion/companion.md#L250) (`3.1: the corner finish where knight distance would stalemate`).
   - **Caption**: *"Black's king is in the corner h1. The two squares at knight distance from it, f2 and g3, are a knight's move from the corner. A queen there would leave Black without a legal move: stalemate. Such a block is not a valid quarter cage, so no following move goes there. 3.1 is checked first and gives the move: the queen goes to a queen cage lock square of h1."*
   - **Risk to reader (prediction)**: The sentence *"3.1 is checked first and gives the move"* right after explaining that `f2` and `g3` would stalemate could lead a human reader (**prediction**) to think `3.1`'s priority before `3.4` is what prevents `3.4` from playing the stalemating move, or conversely to wonder why `3.1` is placed before `3.4` if `3.4` already excludes `f2` and `g3`. In reality, when Black's king is in a corner, `3.2`, `3.3`, and `3.4` all supply **zero** moves (the queen cannot be at knight distance in a valid quarter cage, and no move to knight distance forms a valid quarter cage); without `3.1`, play would fall through to `3.5` (a king move) instead of locking the target cage.
   - **Proposed wording for `companion.md`**:
     > *"...Such a block is not a valid quarter cage, so 3.4 supplies no move when Black's king is in a corner. Instead, 3.1 moves the queen to a queen cage lock square of h1."*
