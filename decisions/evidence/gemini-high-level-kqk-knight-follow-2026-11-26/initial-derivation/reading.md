# Reading Notes: KQK Knight Follow Method

## 1. Authority and Scope
- **Authoritative rules:** "Definitions", "How to follow the instructions", and "Playing instructions" in `/work/method.md`.
- **Non-authoritative material:** Text introduced by **Note**, "Plan of play", "Explanations", "Details and examples" in `/work/method.md`, and `/work/companion/`.
- **Starting domain:** Every legal position with White king (`K`), White queen (`Q`), and Black king (`k`), White to move, half-move clock `0`.

## 2. Definitions
- **Square guarded by our king:** Chebyshev distance 1 from White's king (`max(|df|, |dr|) == 1`).
- **Square attacked by Black's king:** Chebyshev distance 1 from Black's king (`max(|df|, |dr|) == 1`).
- **Free corner:** An unoccupied board corner (`a1`, `h1`, `a8`, `h8`).
- **Knight distance:** Queen square and Black king square differ by `(1, 2)` or `(2, 1)` in `(|df|, |dr|)`.
- **Quarter cage:** For a board corner `C in {a1, h1, a8, h8}` and queen square `Q`:
  - Let `B(Q, C)` be the rectangular block of squares with opposite corners `Q` and `C` (inclusive of both `Q`'s rank/file and `C`'s rank/file).
  - `B(Q, C)` is a quarter cage with corner `C` iff:
    1. Black's king `k` is in `B(Q, C)` and not on `Q`'s rank or `Q`'s file (i.e. strictly between `Q`'s rank and `C`'s rank, and strictly between `Q`'s file and `C`'s file).
    2. White's king `K` is outside the whole block `B(Q, C)`.
  - Note: Because `k` is strictly between `Q` and `C` in both rank and file, at most one board corner `C` can form a quarter cage for a given `(Q, k)`.
- **Valid quarter cage:** A quarter cage in which `Q` is neither diagonally next to `C` (`(|df|, |dr|) == (1, 1)`) nor a knight's move from `C` (`(|df|, |dr|) in {(1, 2), (2, 1)}`).
- **Finishing squares and cages (Table):**
  - `a8`: lock squares `d7`, `b5`; support mating square `c6`; mating square `b7`.
  - `h8`: lock squares `e7`, `g5`; support mating square `f6`; mating square `g7`.
  - `a1`: lock squares `d2`, `b4`; support mating square `c3`; mating square `b2`.
  - `h1`: lock squares `e2`, `g4`; support mating square `f3`; mating square `g2`.
- **Target cage:** A valid quarter cage with `Q` on a queen cage lock square of its quarter cage corner `C`.
- **King-free edge line:** One of `rank 1`, `rank 8`, `a-file`, `h-file` with neither king (`K` nor `k`) standing on any of its 8 squares.

## 3. Control Flow and Remembered State
- **Initial phase entry:** Start at Phase 0. Check its entry condition:
  - **Phase 0:** `k` in a corner, `K` guards the square diagonally next to that corner, and `Q` can legally move to that square.
  - **Phase 1:** There is no valid quarter cage.
  - **Phase 2:** There is a valid quarter cage, no target cage, and `Q` is not at knight distance.
  - **Phase 3:** There is no target cage.
  - **Phase 4:** The target cage is present.
- **Proceeding to a phase (`proceed to phase X`):** Check phase `X`'s entry condition; if it holds, enter phase `X` and check its rules in order from the first rule (`X.1`). If not, check phase `X+1`, and so on.
- **Continuing with a rule (`continue with X.Y`):** Resume checking directly at rule `X.Y` *without* rechecking phase `X`'s entry condition, and check rules in order (`X.Y`, `X.Y+1`, ...) within phase `X`, using the first rule that supplies at least one legal candidate move.
- **Remembered state between turns:**
  - Across White turns (after Black's reply), the player remembers the continuation pointer dictated by the rule that selected White's previous move:
    - Either `PROCEED_PHASE(p)` (evaluated after Black's move) or `CONTINUE_RULE(r)` (evaluated after Black's move).
    - Specifically:
      - After **1.1**: `PROCEED_PHASE(2)`.
      - After **1.2**: after Black's move, if there is a valid quarter cage, `PROCEED_PHASE(2)`; otherwise `CONTINUE_RULE(1.1)`.
      - After **1.3**: `CONTINUE_RULE(1.1)`.
      - After **2.1**: `PROCEED_PHASE(3)`.
      - After **2.2**: after Black's move, if `Q` is at knight distance, `PROCEED_PHASE(3)`; otherwise `CONTINUE_RULE(2.1)`.
      - After **3.1**: `CONTINUE_RULE(4.1)`.
      - After **3.2**: `CONTINUE_RULE(3.1)`.
      - After **3.3**: `CONTINUE_RULE(3.1)`.
      - After **3.4**: if *after White's move* there is a target cage, then after any Black move `CONTINUE_RULE(4.1)`; otherwise after any Black move `CONTINUE_RULE(3.1)`.
      - After **3.5**: `CONTINUE_RULE(3.1)`.
      - After **4.1**: `CONTINUE_RULE(4.1)`.
      - **0.1** and **4.2**: terminal ("This is mate.").
  - Notice that after Black's move, the continuation pointer resolves deterministically to a concrete starting rule to scan on White's turn (`0.1` at game start if Phase 0 entered, or `1.1`, `2.1`, `3.1`, `4.1`). Thus, on White's turn, the effective remembered state is the entry mode / starting rule pointer (`START`, `RULE_1_1`, `RULE_2_1`, `RULE_3_1`, `RULE_4_1`).
  - Within a single White move selection (e.g., `2.1`, `2.2`, `3.4`), "keeping a valid quarter cage with the same quarter cage corner" compares the quarter cage corner before White's move with the quarter cage corner after White's move.
  - In Phase 4 ("Use the support mating square and mating square of the target cage"), the target cage is present on the board while `Q` remains on the lock square and `K` stays outside the valid quarter cage.

## 4. Boundary and Audit Points to Check
1. **Checkmate under a rule requiring Black's reply:** Does any move selected by `1.1`, `1.2`, `1.3`, `2.1`, `2.2`, `3.1`, `3.2`, `3.3`, `3.4`, `3.5`, or `4.1` deliver immediate checkmate even though the rule specifies "Then after any Black move..."?
2. **One-move rules (`*`):** Rules `0.1`, `3.1`, `3.2`, `3.3`, `4.1`, `4.2` are marked with `*`. Audit whether any of them ever supplies 0 moves or >1 moves in any reachable position.
3. **Phase 4 entry / Rule 4.1 straight step tie or ambiguity:**
   - Rule 4.1 second bullet: "Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage."
   - Audit whether `*` on 4.1 ever permits two straight steps (one along rank, one along file) that both move towards the support mating square and stay outside the valid quarter cage!
4. **Target cage reached vs. Phase 3 entry:**
   - If `1.1` or `1.2` + Black's reply produces a **target cage** directly, `proceed to phase two` checks Phase 2 entry ("there is no target cage" -> false), checks Phase 3 entry ("there is no target cage" -> false), checks Phase 4 entry ("the target cage is present" -> true), entering Phase 4 (`4.1`).
   - What if `1.1` or `1.2` + Black's reply has `Q` at knight distance (and valid quarter cage, no target cage)? Phase 2 entry is false ("the queen is not at knight distance"), so `proceed to phase two` skips Phase 2 and enters Phase 3 (`3.1`).
   - Wait: What is Phase 1's stated **Exit state**? "a valid quarter cage."
   - What is Phase 2's stated **Exit state**? "a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance."
   - What if `2.1` moves `Q` to knight distance, and Black's reply moves out of knight distance? The exit state explicitly says "or in which the queen's last move went to knight distance."
   - What if `2.1` creates a target cage? Continuation of `2.1` says "Then after any Black move, proceed to phase three." Proceeding to Phase 3 checks Phase 3's entry condition ("Enter if: there is no target cage"). Since the target cage IS present after Black's reply, Phase 3 is skipped and play enters Phase 4!
   - What if `3.4` creates a target cage? `3.4` says: "Then if after White's move there is a target cage, after any Black move, continue with 4.1."
   - What if in `1.2`, White moves to a king-free edge line, and after Black's move there is no valid quarter cage, so `continue with 1.1`? That stays in Phase 1.
5. **Strict legal move check:** Every candidate move must be a legal chess move (e.g., cannot leave or put White's king adjacent to Black's king, queen path cannot be blocked by `K` or `k`).
