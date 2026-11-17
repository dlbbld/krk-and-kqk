# Independent Reading Summary (`reading.md`)

## 1. Authoritative Specification vs. Explanatory Material
Per `/work/prompt.md`, the method is defined exclusively by the **Definitions**, **How to follow the instructions**, and **Playing instructions** sections of `/work/method.md` (excluding paragraphs introduced by **Note** and bold rule/step headings). The **Explanations** and **Details and examples** sections of `/work/method.md`, together with `/work/companion/companion.md`, `companion/images/*.svg`, and `companion/games/*.pgn`, add no playing rules. Any reliance on non-authoritative text to resolve an ambiguity, or any discrepancy between non-authoritative text and the authoritative rules, must be recorded in `text-gaps.md` and `companion-review.md`.

## 2. Geometry and Definitions
- **King distance**: Chebyshev distance $\max(|\Delta f|, |\Delta r|)$.
- **Opposition**: Kings share a rank or file with one square between them (orthogonal distance 2).
- **Square guarded by our king**: Any square at Chebyshev distance 1 from White's king.
- **Connected**: White's rook occupies a square guarded by White's king.
- **Quarter cage**: A rectangular block $B(R, C)$ with opposite corners at the rook's square $R$ and a board corner $C \in \{\text{a1, h1, a8, h8}\}$ (inclusive), such that:
  1. Black's king is inside $B(R, C)$ and not on $R$'s rank or file; and
  2. White's king is strictly outside $B(R, C)$.
  Because the four open quadrants around $R$ are disjoint, at most one quarter cage can exist on any board.
- **Valid / Invalid quarter cage**: Valid if its dimensions are not $2 \times 2$ (size $> 4$); invalid if $2 \times 2$ (size $= 4$).
- **One-rank / One-file / One-line quarter cage**: A valid quarter cage spanning exactly 2 ranks (height 2, width $\ge 3$) or 2 files (width 2, height $\ge 3$).
- **King shrink targets**: Exist only when there is a valid quarter cage; the two squares adjacent to $R$ towards the quarter cage's corner $C$, one on $R$'s file and one on $R$'s rank.
- **Rook / King cage lock squares**: For a one-line quarter cage, the two board squares a knight's move from $C$: the one inside the quarter cage is the **rook cage lock square**, and the one outside is the **king cage lock square**.
- **Target cage**: A one-line quarter cage with White's rook on the rook cage lock square and White's king on the king cage lock square.

## 3. Control Flow, Phases, and Remembered State
- **Starting a game**: Check Phase 1 through Phase 5 entry conditions in order; enter the first phase whose entry condition holds and evaluate its rules in order.
- **Proceeding to a phase**: Whenever a continuation says "proceed to phase $X$", check phase $X$'s entry condition. If it holds, enter phase $X$ at its first rule; otherwise advance to phase $X+1$ and check its entry condition.
- **Continuing with a rule**: Whenever a continuation says "continue with [rule]", resume checking at that rule (and subsequent rules of that phase/branch in order) without rechecking the phase's entry condition.
- **Manoeuvres**: Multi-step sequences in `3.2` (2 moves), `5.R2` (2 moves), `5.F2` (2 moves), and the **Corner mating task** invoked by `1.1` or `2.1` (3 moves in the near-line case, 1 move otherwise). Steps execute in order across Black replies before resuming rule checks.
- **Remembered state across Black's reply**:
  1. Active control state: pending phase entry (`proceed to phase P`), pending rule resumption (`continue with R`), or active manoeuvre step (`3.2` step 2, `5.R2` step 2, `5.F2` step 2, or `1.1`/`2.1` corner mating task branch A/B step 2 or step 3).
  2. In Phase 4: the **rook cage lock square** and **king cage lock square** determined upon entering Phase 4, which are kept fixed throughout Phase 4 without recalculating.
  3. In rule `3.1`: whether after White's rook move there was a one-rank or one-file quarter cage (determining whether after Black's reply play proceeds to Phase 4 or continues with `3.1`). Similarly in `3.2` step 2.

## 4. Key Points to Verify During Implementation and Testing
1. **Rule labels**: In `reached.tsv`, rule numbers must match the instructions (`1.1`, `1.2`, `1.3`, `1.4`, `2.1`, `2.2`, `2.3`, `3.1`, `3.2`, `3.3`, `3.4`, `4.R1`–`4.R4`, `4.F1`–`4.F4`, `5.R1`, `5.R2`, `5.F1`, `5.F2`), using the rule's number for every move of a multi-move rule.
2. **One-move (`*`) audit**: Check whether every rule/step marked `*` always yields heuristic/legal cardinality 1 on all reachable states, or whether any state yields 0 or $\ge 2$ moves.
3. **Continuation audit**: Check whether any rule whose text specifies "Then after [any] Black move / reply, ..." can immediately end the game (e.g., checkmate on move 1 of a non-terminal rule) without a Black reply.
4. **Instruction-gap preservation**: Do not add unwritten fallbacks or safety filters (such as unstated stalemate avoidance in rules that do not mention it); if any reachable state fails to select a move or encounters an undefined condition, record and surface an explicit instruction-gap or failure result.
