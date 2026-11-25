# Initial Literal Reading of `instructions.md` (KQK Knight Follow)

> **Scope note:** This document is a prose-only initial literal reading of `/work/instructions.md` (lines 1–214) under `/work/prompt.md`. No code has been written or executed, no positions have been enumerated, and no wording proposals are included here (wording proposals are reserved for `usability.md`).

---

## 1. Rule Account

### Global Scope, Control Flow, and Method Memory

- **Domain and assumptions** (lines 3–13):
  - "We play White's king and queen against Black's king, with White to move in any legal position." (lines 3–4)
  - "We assume that the halfmove clock is zero in the starting position." (lines 7–8)
  - "Following the instructions leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies." (lines 8–10)
  - "Text introduced by **Note** provides explanation outside the playing instructions." (lines 12–13)
  - "Each rule begins with a bold heading that describes its purpose. The heading adds no instruction." (lines 98–99)
- **Initial phase selection and forward phase progression** (lines 104–110):
  - "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check." (lines 104–107)
  - "**Note:** Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it." (lines 109–110)
- **Rule-referral continuation vs. phase-entry continuation** (lines 112–119):
  - "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate." (lines 112–116)
  - "On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen." (lines 118–119)
- **Guarantees and annotations** (lines 121–133):
  - "The instructions guarantee that a rule whose condition holds supplies at least one move. They also guarantee that, whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move." (lines 121–124)
  - "An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player." (lines 126–128)
  - "**Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it delivers the phase's prescribed checkmate. A phase that can end the game says so in its exit state. It adds no check for the player." (lines 130–133)
- **Method memory required across turns:**
  1. **Control pointer / continuation state:** Either `proceed to phase P` (check entry condition of phase `P`, falling forward to `P+1`, etc.) or `continue with rule R` (resume at rule `R` without rechecking phase entry condition, checking subsequent rules in order within that phase — see Finding F1 regarding what happens if the end of the phase were reached). Initially: `proceed to phase 1`.
  2. **Is a quarter cage corner / target cage identity remembered across turns, or recomputed from the board?** The text never explicitly instructs the player to store a corner or target cage in memory across turns, except possibly via Phase 4's preamble ("Use the support mating square and mating square of the target cage", line 202) and Phase 2/3's "with the same quarter cage corner". Whether a position can simultaneously have more than one valid quarter cage (or target cage) and thus whether any cage identity must be remembered is analyzed in Findings F3, F4, and F11.

---

### Phase One: Build a quarter cage (lines 137–153)

- **Entry condition:** "there is no quarter cage or there is an invalid quarter cage." (line 139)
- **Exit state:** "a valid quarter cage, or checkmate." (line 141)
- **Memory read on entry:** Control state (`proceed to phase 1`). Board state only for entry condition.

#### Rule 1.1 — *Build a quarter cage* (Choice allowed — NOT marked `*`)
- **Condition:** "If a queen move to a square guarded by our king or a square not attacked by Black's king can build a valid quarter cage" (lines 142–144).
- **Candidate set & ties:** Every legal queen move whose destination is either (a) a square guarded by White's king or (b) a square not attacked by Black's king, and after which a valid quarter cage exists ("can build a valid quarter cage"). Ties: "If it supplies several candidates, any may be chosen." (line 119).
  - *Uncertainty:* Does "build a valid quarter cage" require only that a valid quarter cage exists after the move, or exclude positions already having one? (On Phase 1 entry, no valid quarter cage exists unless a position somehow has both a valid and an invalid quarter cage — see Finding F3.)
- **Memory read/set:** Reads control state (`1.1` / Phase 1 entry). Sets continuation:
  - "Then if this move produces mate, we are finished." (line 144)
  - "Otherwise, after any Black move, proceed to phase two." (lines 144–145)
- **Result / continuation:** Terminal (checkmate) if the White move produces mate; otherwise, after any Black move, `proceed to phase 2`. (See Finding F15 on stalemate/Black having no legal moves, and Finding F12 on non-mate check or Black capturing the queen — wait: destination is guarded by White's king or not attacked by Black's king, so Black cannot capture the queen unless White's king was somehow unable to guard? No, guarded square is adjacent to White's king, so Black's king cannot legally capture there.)

#### Rule 1.2 — *Reach a king-free edge line* (Choice allowed — NOT marked `*`)
- **Condition:** "If the queen is neither in a corner nor on a king-free edge line" (lines 146–147).
- **Candidate set & ties:** "move it to any king-free edge line, to a square not attacked by Black's king, including a corner" (lines 147–148). Every legal queen move to any square on any king-free edge line (including its corners) that is not attacked by Black's king. Note: unlike 1.1, a square guarded by White's king that IS attacked by Black's king is NOT listed here! Ties: any candidate may be chosen.
- **Memory read/set:** Reads control state (`1.2`). Sets continuation:
  - "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1." (lines 148–150)
- **Result / continuation:** Expects a Black move; after Black's move, evaluates whether a valid quarter cage exists, branching to `proceed to phase 2` or `continue with 1.1`. (See Finding F15 / DEEP RED check: what if White's move in 1.2 delivers checkmate or stalemate?)

#### Rule 1.3 — *Reach a corner* (Choice allowed — NOT marked `*`)
- **Condition:** Unconditional fallback in Phase 1 (reached when 1.1 and 1.2 supply no candidate).
- **Candidate set & ties:** "Move the queen to any free corner not attacked by Black's king" (lines 151–152). Every legal queen move to an unoccupied board corner ("Free corner", line 22) not attacked by Black's king. Again, "guarded by our king" is absent. Ties: any candidate may be chosen.
- **Memory read/set:** Reads control state (`1.3`). Sets continuation:
  - "Then after any Black move, continue with 1.1." (lines 152–153)
- **Result / continuation:** Expects a Black move, then `continue with 1.1`. (See Finding F15 / DEEP RED check if White's move delivers checkmate or stalemate, or if Black's reply creates a valid quarter cage — note 1.3 does NOT check for a valid quarter cage after Black's reply, unlike 1.2, and jumps directly to `1.1`, skipping Phase 1's entry condition! See Finding F16.)

---

### Phase Two: Shrink the quarter cage as much as possible (lines 155–166)

- **Entry condition:** "there is a valid quarter cage and a queen move to a square guarded by our king or a square not attacked by Black's king can make a smaller valid quarter cage with the same quarter cage corner." (lines 157–159)
- **Exit state:** "a smaller valid quarter cage, or checkmate." (line 161)
- **Memory read on entry:** Control state (`proceed to phase 2`). Board state for entry condition (requires identifying the existing valid quarter cage, its size, and its quarter cage corner).

#### Rule 2.1 — *Shrink as much as possible* (Choice allowed — NOT marked `*`)
- **Condition:** Unconditional once Phase 2 is entered (only rule in Phase 2).
- **Candidate set & ties:** "Move the queen along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black's king to make the smallest valid quarter cage available with the same quarter cage corner" (lines 162–164).
  - Legal queen moves (moving along rank, file, or diagonal) to a square either guarded by White's king or not attacked by Black's king, producing a valid quarter cage with the same quarter cage corner as the pre-move valid quarter cage, minimizing the post-move quarter cage size among all such moves (and strictly smaller than the current valid quarter cage, implied by the entry condition — though see Term T4 / Finding F5 on whether "smallest ... available" without "smaller" could matter if Phase 2 were entered differently, which it cannot be).
  - Ties: Multiple moves can yield the exact same minimum square count (e.g., shrinking along rank vs. file, or a diagonal shrink tied with a rank/file shrink, producing cages of equal area); any tied minimum-area candidate may be chosen (line 119).
- **Memory read/set:** Reads control state (`2.1`). Sets continuation:
  - "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three." (lines 165–166)
- **Result / continuation:** Terminal if checkmate; otherwise after any Black move, `proceed to phase 3`. (See Finding F15 on stalemate and Finding F17 on whether Black's reply can break the "smaller valid quarter cage" exit state — e.g. if White gave check or Black escaped? Wait: Black's king cannot cross the queen's rank or file unless capturing the queen, which is blocked since destination is guarded or unattacked, and cannot enter White's king's adjacent squares; however if White's move creates a valid quarter cage, can Black's reply leave a valid quarter cage? Checked in Findings!)

---

### Phase Three: Reach the target cage (lines 168–194)

- **Entry condition:** "there is no target cage." (line 170)
- **Exit state:** "the target cage." (line 172) — **Note:** Does NOT list checkmate! (Compare with Phase 1 and Phase 2 exit states, and lines 132–133: "A phase that can end the game says so in its exit state.")
- **Memory read on entry:** Control state (`proceed to phase 3` or direct rule referral to `3.1`). Board state (and see Finding F3/F4 on whether a unique valid quarter cage corner exists).

#### Rule 3.1 — *Corner finish* (**Marked `*` — claims exactly one move when it applies**)
- **Condition:** "If Black's king is in a corner" (line 173).
- **Candidate set & ties:** "move the queen to a queen cage lock square of that corner" (line 173).
  - Every legal queen move whose destination is one of the two queen cage lock squares listed in the table (lines 73–82) for the corner occupied by Black's king.
  - Note that the rule itself does NOT explicitly state "keeping a valid quarter cage", "not attacked by Black's king", or "creating a target cage" — the **Note** on lines 175–176 ("In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage.") is explicitly non-instructional ("Text introduced by **Note** provides explanation outside the playing instructions", lines 12–13).
  - *Test claim (`*`):* Must return all legal queen moves to either queen cage lock square of that corner, and flag any position where 0 or 2 moves are available (see Finding F6, F7, and F15).
- **Memory read/set:** Reads control state (`3.1`). Sets continuation:
  - "Then after any Black move, continue with 4.1." (line 173)
  - Note: Does NOT recheck Phase 4's entry condition (`continue with 4.1`, per lines 112–115). Does NOT mention checkmate or stalemate.
- **Result / continuation:** After any Black move, `continue with 4.1`.

#### Rule 3.2 — *Invert from edge rank* (**Marked `*` — claims exactly one move when it applies**)
- **Condition:** "If the queen stands on an edge rank and the queen is at knight distance" (lines 177–178).
- **Candidate set & ties:** "move the queen along its file to knight distance from Black's king" (lines 178–179).
  - Every legal queen move along the queen's current file whose destination is at knight distance from Black's king.
  - *Undefined term:* "edge rank" is not formally defined in Definitions (see Term T1). Ordinary chess reading: rank 1 or rank 8.
  - *Missing explicit constraints:* Does not explicitly require keeping a valid quarter cage, keeping the same corner, or avoiding attack by Black's king (note a knight-distance square is never attacked by Black's king anyway). Does not exclude a move to a square on the other edge rank or crossing Black's king's rank (which is the point of "invert"). What if the queen is in a corner (on both an edge rank and an edge file)? Then 3.2 precedes 3.3! What if two squares along the file are at knight distance from Black's king? Wait: if Queen is on rank 1 (or 8) at knight distance from Black's king:
    - If `|df| = 2, |dr| = 1`: e.g. Q on a1, BK on c2 -> along a-file, squares at knight distance from c2 (`|df|=2`) have `|dr|=1`, so a1 (current) and a3 (1 destination!).
    - If `|df| = 1, |dr| = 2`: e.g. Q on a1, BK on b3 -> along a-file, squares at knight distance from b3 (`|df|=1`) have `|dr|=2`, so a1 (current) and a5 (1 destination!).
    - Provided White's king doesn't block the destination or path! (See Finding F8.)
- **Memory read/set:** Reads control state (`3.2`). Sets continuation:
  - "Then after any Black move, continue with 3.1." (line 179)
- **Result / continuation:** After any Black move, `continue with 3.1`. (See Finding F15 on whether 3.2 can deliver checkmate/stalemate or reach a target cage directly!)

#### Rule 3.3 — *Invert from edge file* (**Marked `*` — claims exactly one move when it applies**)
- **Condition:** "If the queen stands on an edge file and the queen is at knight distance" (lines 180–181).
- **Candidate set & ties:** "move the queen along its rank to knight distance from Black's king" (lines 181–182).
  - Every legal queen move along the queen's current rank whose destination is at knight distance from Black's king.
  - *Undefined term:* "edge file" is not formally defined in Definitions (see Term T1). Ordinary chess reading: a-file or h-file.
- **Memory read/set:** Reads control state (`3.3`). Sets continuation:
  - "Then after any Black move, continue with 3.1." (line 182)
- **Result / continuation:** After any Black move, `continue with 3.1`.

#### Rule 3.4 — *Restore knight distance* (Choice allowed — NOT marked `*`)
- **Condition:** "If the queen is not at knight distance and you can move it to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner" (lines 183–185).
- **Candidate set & ties:** Every legal queen move to a square at knight distance from Black's king such that after the move there is a valid quarter cage with the same quarter cage corner as before White's move. Ties: any candidate may be chosen.
- **Memory read/set:** Reads control state (`3.4`) and pre-move valid quarter cage corner. Sets continuation:
  - "Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1." (lines 185–187)
- **Result / continuation:** Evaluates target cage *immediately after White's move* (before Black's reply!). If true, expects any Black move then `continue with 4.1`; otherwise expects any Black move then `continue with 3.1`. (See Findings F14, F15 on Black's reply changing/destroying the target cage or White delivering checkmate/stalemate, or Black's reply creating a target cage when White's move did not!)

#### Rule 3.5 — *Follow* (**Marked `*` — claims exactly one move when it applies**)
- **Condition:** "If the queen is at knight distance and you can move it to another square at knight distance, keeping a valid quarter cage with the same quarter cage corner" (lines 188–190).
- **Candidate set & ties:** Every legal queen move (to a different square: "another square") at knight distance from Black's king such that after the move there is a valid quarter cage with the same quarter cage corner as before White's move.
  - *Test claim (`*`):* Must return all such legal moves and flag if 0 (when condition held — impossible by definition of "and you can move it") or >1 moves qualify! (See Finding F9: can two knight-distance squares keep a valid quarter cage with the same corner?)
- **Memory read/set:** Reads control state (`3.5`) and pre-move valid quarter cage corner. Sets continuation:
  - "Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1." (lines 190–192)
- **Result / continuation:** Same branching structure as 3.4 (evaluated after White's move, before Black's reply).

#### Rule 3.6 — *King waiting move* (Choice allowed — NOT marked `*`)
- **Condition:** Unconditional fallback in Phase 3 (when 3.1–3.5 supply no candidate).
- **Candidate set & ties:** "Move our king to any square outside the valid quarter cage" (line 193).
  - Every legal White king move whose destination square is outside the valid quarter cage.
  - *Ambiguity / check:* Does "outside the valid quarter cage" refer to the pre-move valid quarter cage (so the king stays outside that block, which is equivalent to keeping the same valid quarter cage after the king moves)? Yes, since the queen does not move and Black's king does not move, moving White's king to a square outside that block keeps that exact same valid quarter cage! Wait: what if there is NO valid quarter cage when 3.6 is reached (e.g., if a previous rule broke it or a starting position entered Phase 3 without one — wait, Phase 1 catches no quarter cage or invalid quarter cage, so on entry to Phase 3 there is a valid quarter cage; what if 3.2/3.3 broke the valid quarter cage? See Finding F8!).
  - Ties: any candidate may be chosen.
- **Memory read/set:** Reads control state (`3.6`). Sets continuation:
  - "Then after any Black move, continue with 3.1." (lines 193–194)
- **Result / continuation:** After any Black move, `continue with 3.1`. (See Finding F15 on accidental checkmate/stalemate by king move — can a king move deliver mate or stalemate? A king move cannot give check, unless... no, White has only K+Q, moving K can deliver a discovered check from Q! Can a discovered check from Q on a king waiting move be checkmate?! Or can a king move cause stalemate?! YES — see Finding F15!)

---

### Phase Four: Mate (lines 196–214)

- **Entry condition:** "the target cage is present." (line 198)
- **Exit state:** "checkmate." (line 200)
- **Phase preamble instruction:** "Use the support mating square and mating square of the target cage." (line 202)
  - *Crucial lookup dependency:* Look up "Support mating square" (lines 66–67): "The square in the table row of the one-line quarter cage's queen cage lock square." Look up "Target cage" (lines 84–85): "A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner." Notice: Is every target cage automatically a one-line quarter cage? Check the table! E.g. corner `a8`, queen on `d7`: block `a8..d7` has ranks 7 and 8 (2 ranks -> one-rank quarter cage -> one-line quarter cage!). Corner `a8`, queen on `b5`: block `a8..b5` has files a and b (2 files -> one-file quarter cage -> one-line quarter cage!). So every target cage is geometrically a 2×4 or 4×2 block, hence a one-line quarter cage! (Though see Finding F11 on whether a position could simultaneously have TWO target cages, or whether Black's king could be outside the target cage when 4.1 is reached via rule referral!)
- **Memory read on entry:** Control state (`proceed to phase 4` or direct referral `continue with 4.1`), plus board state to identify the target cage, its support mating square, and its mating square. (Does Phase 4 remember the target cage across 4.1→4.1 moves, or re-derive it? In Phase 4 White's queen never moves in 4.1, White's king stays outside the valid quarter cage, and Black's king is trapped inside the 1×3 (or 3×1) interior squares of the 2×4 (or 4×2) target cage, so the target cage persists—unless White's king blocks nothing and Black's king moves? Wait: Black's king can never leave the 3 interior squares of a target cage because the queen guards the whole rank/file boundary! Unless Black started outside or something broke in Phase 3; see Finding F11 & F14.)

#### Rule 4.1 — *Reach the support mating square* (**Marked `*` — claims exactly one move when it applies**)
- **Condition:** "If our king is not on the support mating square" (lines 203–204).
- **Candidate set & ties:**
  - "move it one square, staying outside the valid quarter cage." (line 204)
  - Sub-case A: "If our king shares the support mating square's rank or file, step along that line towards it." (lines 206–207)
  - Sub-case B: "Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage." (lines 208–211)
  - *Test claim (`*`) & potential multi-candidate / zero-candidate cases:*
    - In Sub-case A, could stepping along that rank or file towards the support mating square enter the valid quarter cage, be blocked by White's own queen, or be adjacent to Black's king (illegal)? See Finding F10!
    - In Sub-case B, there is a unique diagonal step strictly reducing both `|Δfile|` and `|Δrank|` toward the support mating square. Could THAT diagonal step be occupied by White's queen or attacked by Black's king (illegal) WITHOUT entering the valid quarter cage? And if the diagonal step *would* enter the valid quarter cage, there are TWO straight steps towards the support mating square (one along rank, one along file); could BOTH stay outside the valid quarter cage (giving 2 candidates, violating `*`), or could NEITHER be legal (0 candidates)? See Finding F10!
- **Memory read/set:** Reads control state (`4.1`) and target cage's support mating square. Sets continuation:
  - "Then after any Black move, continue with 4.1." (line 213)
- **Result / continuation:** After any Black move, `continue with 4.1`. (See Finding F15 on whether 4.1 can cause discovered checkmate or stalemate!)

#### Rule 4.2 — *Mate* (**Marked `*` — claims exactly one move when it applies**)
- **Condition:** Unconditional fallback in Phase 4 (reached when 4.1 does not apply, i.e., White's king IS on the support mating square — wait: what if 4.1's condition held because WK is NOT on the support mating square, yet 4.1 supplied no legal candidate? Under "use the first one that supplies a candidate", control would fall through to 4.2! That's a major instruction-gap/control-flow issue if 4.1 ever fails — see Findings F1 and F10!).
- **Candidate set & ties:** "Move the queen to the mating square. This is mate." (line 214)
  - Legal queen move to the target cage's mating square (the square diagonally next to the quarter cage corner).
  - *Check legality & actual mate:* Is the mating square always reachable by the queen (e.g., could White's king somehow block? No, support mating square is e.g. `b6`, queen on `d7`, mating square `b7`: path `d7-c7-b7` is unblocked by WK on `b6` and BK is on `a8/b8/c8` — wait: what if BK is on `c8`? Queen `d7` to `b7` is check? No, `b7` does NOT even check `c8`!! WAIT A SECOND! HOLD EVERYTHING! Let's check `a8`, lock `d7`, support `b6`, mating `b7`! If BK is on `c8`, `Qb7` is NOT mate, it's NOT EVEN CHECK, wait: `d7` attacks `c8` already, so BK CANNOT be on `c8` with White to move unless Black was left in check, which is illegal! What about `a8` and `b8`? From `b7`, Q attacks both `a8` and `b8` AND `c8`, `a7`, `c7`, while WK on `b6` guards `b7`! So if BK is on `a8` or `b8`, `Qb7#` IS mate! Unless BK is somehow on `c8`? Impossible because `d7` attacks `c8`! Let's still verify every single case in Findings — never assume!).
- **Memory read/set:** Reads control state (`4.2`) and target cage's mating square. Sets continuation: terminal ("This is mate.").
- **Result / continuation:** Terminal checkmate.

---

### Summary Table: Rules Allowing Choice vs. Rules Marked `(*)`

| Rule | Heading | Marked `(*)`? | Claimed multiplicity | Literal wording multiplicity to test |
| --- | --- | --- | --- | --- |
| 1.1 | Build a quarter cage | No | Choice allowed | 0 or ≥1 (multiple squares/corners possible) |
| 1.2 | Reach a king-free edge line | No | Choice allowed | 0 or ≥1 (up to multiple edge lines & squares) |
| 1.3 | Reach a corner | No | Choice allowed | 0–4 free unattacked corners |
| 2.1 | Shrink as much as possible | No | Choice allowed | ≥1 (tied minimum-area cages possible) |
| 3.1 | Corner finish | **Yes (`*`)** | Exactly 1 when it applies | Up to 2 lock squares of that corner; must test 0 or 2 |
| 3.2 | Invert from edge rank | **Yes (`*`)** | Exactly 1 when it applies | File squares at knight distance; must test 0 or >1 |
| 3.3 | Invert from edge file | **Yes (`*`)** | Exactly 1 when it applies | Rank squares at knight distance; must test 0 or >1 |
| 3.4 | Restore knight distance | No | Choice allowed | 0 or ≥1 |
| 3.5 | Follow | **Yes (`*`)** | Exactly 1 when it applies | Knight-distance squares keeping valid cage + same corner; must test >1 |
| 3.6 | King waiting move | No | Choice allowed | 0 or ≥1 legal king moves outside valid quarter cage |
| 4.1 | Reach the support mating square | **Yes (`*`)** | Exactly 1 when it applies | 1 step per branch, except fallback straight step may offer 2 or 0 |
| 4.2 | Mate | **Yes (`*`)** | Exactly 1 when it applies | 1 destination square (mating square); must test reachability/mate |

---

## 2. Terms

### A. Undefined Terms

| Term | Where used | Status / Ordinary meaning & notes |
| --- | --- | --- |
| **edge rank** | Rule 3.2 (line 177) | Not defined in Definitions. "Outer lines - rank 1, rank 8, the a-file or the h-file" appears only inside **King-free edge line** (lines 89–90). Ordinary chess meaning: rank 1 or rank 8. |
| **edge file** | Rule 3.3 (line 180) | Not defined in Definitions. Ordinary chess meaning: the a-file or the h-file. |
| **board corner / corner** | Lines 22, 30, 33, 59, 71, 91, 93, 146, 148, 152, 173 | Not formally enumerated as `{a1, a8, h1, h8}`, though those four squares appear in the table (lines 73–82) and follow ordinary chess geometry. |
| **attacked by Black's king** | Lines 143, 148, 152, 158, 163 | Not defined in Definitions, unlike the symmetric White term **Square guarded by our king** (lines 19–20). Ordinary chess meaning: any square adjacent (orthogonally or diagonally) to Black's king. |
| **a knight's move from** | Lines 35–36, 38–39, 69 | Used in **Valid quarter cage**, **Invalid quarter cage**, and Note (line 69), without formally defining it or linking it to **Knight distance** (lines 24–25, defined only for the queen and Black's king). Ordinary chess meaning: `(|Δfile|, |Δrank|) ∈ {(1,2), (2,1)}`. |
| **next to / diagonally next to** | Lines 19–20, 71 | Relies on ordinary chessboard adjacency (`max(|Δfile|, |Δrank|) = 1` for "next to ... including diagonally"; `|Δfile| = |Δrank| = 1` for "diagonally next to"). |
| **legal position / legal move** | Lines 4, 43 (Note) | Ordinary chess legality. Individual playing rules omit the word "legal" (e.g., "Move the queen...", "Move our king..."), relying on ordinary chess mechanics. |
| **mate / checkmate / produces mate** | Lines 9, 132, 141, 144, 161, 165, 200, 214 | Ordinary chess checkmate (Black's king in check with no legal replies). |
| **halfmove clock / 50 White moves** | Lines 7–9 | Ordinary chess / FEN 50-move draw counter. Note that checkmate on or before White's 50th move corresponds to halfmove ≤ 99 (before Black's 50th move reaches halfmove 100). |
| **towards** (in **step along that line towards it**, **step diagonally towards**, **straight step towards ... along a rank or file**) | Rule 4.1 (lines 206–210) | Not formally defined. Ordinary geometry: a 1-square king move along the shared rank/file reducing distance by 1; a 1-square diagonal move strictly reducing both `|Δfile|` and `|Δrank|` by 1; a 1-square orthogonal move strictly reducing either `|Δfile|` or `|Δrank|` by 1 (keeping the other unchanged). |
| **can build / can make / keeping** | Lines 143, 158, 164, 184, 189 | Not formally defined as post-move predicates (immediately after White's move, before Black's reply) vs. state transitions requiring a pre-move condition. |
| **rank, file, diagonal** | Lines 32, 49–53, 62–64, 162, 178, 181, 206, 210 | Ordinary chess lines; not defined in text. |

### B. Terms Defined in More Than One Way or With Structural Tension

1. **Support mating square** (lines 66–69):
   - Formal definition (lines 66–67): "The square in the table row of the one-line quarter cage's queen cage lock square."
   - Explanatory note (line 69): "**Note:** It is a knight's move from the quarter cage corner."
   - Although the Note is outside the playing instructions (lines 12–13), note that each corner has *two* squares a knight's move away, so only the table row uniquely selects the support mating square.
2. **Queen cage lock square of a one-line quarter cage** (lines 61–64) vs. **2×2 valid quarter cages**:
   - **One-rank quarter cage** (lines 49–50): "A valid quarter cage whose squares are contained on exactly two ranks."
   - **One-file quarter cage** (lines 52–53): "A valid quarter cage whose squares are contained on exactly two files."
   - **One-line quarter cage** (line 55): "A one-rank quarter cage or a one-file quarter cage."
   - A 2×2 valid quarter cage (e.g., corner `a8`, queen on `b7`, block `{a8, b8, a7, b7}` — which is NOT a knight's move from `a8`, hence valid!) satisfies *both* "one-rank quarter cage" and "one-file quarter cage". Under lines 61–64, it has two distinct "queen cage lock squares" (`d7` on rank 7 and `b5` on file b), making "the queen cage lock square of a one-line quarter cage" ill-defined for a 2×2 cage. (With White to move, a 2×2 quarter cage cannot legally occur because the only block square off the queen's rank and file is the corner itself, which is attacked diagonally by the queen; however, immediately *after* White plays a mating/checking move to the mating square, a 2×2 valid quarter cage does exist with Black to move.)

### C. Terms Used Differently From Their Definition (or With Unproved Uniqueness)

1. **"Support mating square ... of the target cage"** (Phase 4 preamble, line 202):
   - **Support mating square** (lines 66–67) is defined only for a **one-line quarter cage**, whereas **Target cage** (lines 84–85) is defined as "A valid quarter cage with our queen on a queen cage lock square of its quarter cage corner."
   - The instructions apply "support mating square ... of the target cage" without stating that every target cage is a one-line quarter cage (true by inspection of all 8 table entries, since every lock square sits on rank 2/7 or file b/g, yielding a 2×4 or 4×2 block — never 2×2).
   - Also note that **one-rank quarter cage**, **one-file quarter cage**, and **one-line quarter cage** never appear in the Playing Instructions (lines 135–214); they exist solely inside Definitions to mediate the table lookup for **Support mating square**.
2. **Definite-article assumption: "the valid quarter cage", "the quarter cage corner", "the target cage"**:
   - **Quarter cage** (lines 29–33) considers *all* rectangular blocks between the queen's square and each board corner (up to 4 blocks), and does not include uniqueness in its definition.
   - Yet Phase 2 entry (line 159), Rule 2.1 (line 164), Phase 3 exit state (line 172), Rules 3.4, 3.5, 3.6 (lines 185, 190, 193), and Phase 4 (lines 198, 202, 204, 209, 211) refer to *the* valid quarter cage / *the* quarter cage corner / *the* target cage as if unique. (See Findings F3, F4, F11: a legal position *can* simultaneously have two valid quarter cages — and even two target cages? Let's check in Findings!)
3. **Asymmetry between "guarded by our king or not attacked by Black's king" and "not attacked by Black's king"**:
   - Rules 1.1, Phase 2 entry, and 2.1 allow "a square guarded by our king or a square not attacked by Black's king".
   - Rules 1.2 and 1.3 allow only "not attacked by Black's king", omitting "guarded by our king" (even though a queen on a king-free edge line or free corner guarded by White's king cannot be captured by Black's king).
   - Rules 3.1, 3.2, 3.3, 3.4, 3.5 mention neither safety clause (knight-distance squares in 3.2–3.5 are geometrically never attacked by Black's king; lock squares in 3.1 are also a knight's/3-square distance from the corner, specifically `(|Δf|,|Δr|) = (3,1)` or `(1,3)`, so never attacked by a Black king in that corner — wait: check 3.1 carefully!).
4. **"Exit state" timing vs. Phase 3 rule triggers**:
   - **Exit state** (lines 130–132) is defined as the position *after Black's reply* (unless White delivered the phase's prescribed checkmate).
   - Rules 3.4 and 3.5 decide whether to exit Phase 3 (`continue with 4.1`) by testing "if **after White's move** there is a target cage" (lines 185, 190), before Black's reply, then stating "after any Black move, continue with 4.1."

---

## 3. Inferences

Every point below is something an implementation must assume or interpret beyond what `instructions.md` explicitly states. Each is classified as either **ordinary chess mechanics**, a **geometric consequence / unstated invariant**, or a **method choice / unresolved inference**.

| ID | Point not explicitly stated in `instructions.md` | Classification | Planned handling / resolution status |
| --- | --- | --- | --- |
| **I1** | **Move legality:** Individual playing rules do not repeat "legal" (e.g., "Move the queen to any free corner not attacked by Black's king", "Move our king to any square outside the valid quarter cage"). | Ordinary chess mechanics | Restrict every rule's candidate set to legal chess moves (no jumping over pieces, no moving onto own piece, no moving king adjacent to Black's king, no null/stay-in-place move, standard K/Q movement). |
| **I2** | **Board coordinates and undefined standard chess terms:** Corners are `{a1, a8, h1, h8}`; "edge rank" means rank 1 or rank 8; "edge file" means a-file or h-file; "next to ... including diagonally" is Chebyshev distance 1; "diagonally next to" is `(|Δf|, |Δr|) = (1, 1)`; "attacked by Black's king" means Chebyshev distance 1 from Black's king; "a knight's move from" means `(|Δf|, |Δr|) ∈ {(1, 2), (2, 1)}`. | Ordinary chess mechanics | Adopt standard 8×8 chessboard geometry. |
| **I3** | **Meaning of "towards" in Rule 4.1:** "step along that line towards it" reduces the non-zero axis difference by 1; "step diagonally towards" strictly reduces both `|Δfile|` and `|Δrank|` by 1; "straight step towards ... along a rank or file" strictly reduces either `|Δfile|` or `|Δrank|` by 1 while keeping the other unchanged. | Ordinary chess mechanics (board geometry) | Adopt standard sign-based 1-square step toward the support mating square. |
| **I4** | **Evaluation timing of post-move predicates:** In 1.1 ("can build a valid quarter cage"), Phase 2 entry ("can make a smaller valid quarter cage"), 2.1 ("to make the smallest valid quarter cage available"), and 3.4/3.5 ("keeping a valid quarter cage with the same quarter cage corner"), the resulting cage is evaluated **immediately after White's candidate move** (before Black's reply). | Method choice (strongly implied by 3.4/3.5's explicit "if after White's move there is a target cage" and by White choosing a move without knowing Black's reply) | Evaluate post-move quarter cage immediately after White's move; separately verify after Black's reply whether the expected exit state still holds. |
| **I5** | **Uniqueness of the quarter cage in a position:** The text uses definite articles ("the valid quarter cage", "the quarter cage corner", "the target cage") without stating or proving uniqueness. | Geometric consequence of the definition | Mathematically, if Black's king `(fb, rb)` is not on the queen's file `fq` or rank `rq`, the signs of `(fb - fq)` and `(rb - rq)` uniquely determine the board corner `(fc, rc)`, so any position has **at most one** quarter cage (hence at most one valid quarter cage and at most one target cage). Still assert `len(quarter_cages) <= 1` in code rather than silently picking one. |
| **I6** | **Every target cage is a one-line quarter cage:** Phase 4 (line 202) asks for "the support mating square and mating square of the target cage", while **Support mating square** (lines 66–67) is defined only via a **one-line quarter cage**. | Geometric consequence of the table | By inspection of all 8 rows in lines 73–82, every queen cage lock square produces a 2×4 or 4×2 block (never 2×2), so every target cage is uniquely a one-rank or one-file quarter cage. Assert this in code; if a lookup ever failed or matched multiple rows, raise an instruction-gap error. |
| **I7** | **"Smaller" in Rule 2.1:** Phase 2 entry requires "a smaller valid quarter cage", while Rule 2.1 says "the smallest valid quarter cage available with the same quarter cage corner" without repeating "smaller". | Method choice / control-flow consequence | Because no rule refers directly to `2.1` (Phase 2 is entered only through its entry condition), the minimum available size is automatically strictly smaller than the current cage size. In code, verify `min_size < current_size` and flag an instruction-gap error if not. |
| **I8** | **Meaning of "can build a valid quarter cage" in Rule 1.1:** Does "build" mean simply "after White's move, a valid quarter cage exists", or does it also require no valid quarter cage existed before? | Method choice (minimal impact on normal flow) | Under literal Phase 1 entry, no valid quarter cage exists initially; however, Rule 1.3 refers directly to `1.1` ("continue with 1.1") without rechecking Phase 1's entry condition. Implement literally as "after White's move, a valid quarter cage exists", and separately log if `1.1` is ever entered when a valid quarter cage already exists. |
| **I9** | **What happens if a rule's condition holds yet yields 0 legal candidates, or if a phase/referral pass yields 0 candidates:** Lines 118–124 combine "use the first one that supplies a candidate" with "The instructions guarantee that a rule whose condition holds supplies at least one move." | **Unresolved inference (kept unresolved)** | Per `prompt.md` lines 36–44, do **not** silently fall through past a rule whose explicit condition holds when it produces 0 legal moves, and do **not** invent a fallback if the end of a phase is reached. Raise/return a labelled instruction-gap result naming the rule. |
| **I10** | **What happens if a White move ends the game (checkmate or stalemate) on a rule whose continuation requires a Black move (1.2, 1.3, 3.1–3.6, 4.1), or produces stalemate on 1.1/2.1:** The text provides no terminal-position exception outside 1.1 ("if this move produces mate"), 2.1 ("if this move produces mate"), and 4.2 ("This is mate"). | **Unresolved inference (kept unresolved — DEEP RED check)** | Do **not** assume an implicit terminal-position exception or filter out mating/stalemating moves. Preserve all literal candidates, check game termination after every move, and flag any **DEEP RED instruction/continuation mismatch** if White's move ends the game where the rule requires a Black reply. |
| **I11** | **What happens if a rule marked `(*)` supplies more than one candidate (or zero):** Lines 126–128 state `(*)` "adds no check for the player." | Method requirement (per `prompt.md` lines 27–30) | Treat `(*)` purely as a testable claim, never as a filter or tie-breaker. Return every candidate allowed by the rule's wording and flag any position where a `(*)` rule returns `0` or `>1` candidates. |
| **I12** | **Scope of "staying outside the valid quarter cage" in Rule 4.1 (and 3.6):** Evaluated against the current valid quarter cage (unchanged by a king move outside it). What if Phase 4 (`4.1`) or `3.6` is reached when no valid quarter cage (or no target cage for `4.1`) exists? | **Unresolved inference (kept unresolved)** | Because `3.1`, `3.4`, and `3.5` enter `4.1` without rechecking Phase 4's entry condition, and `3.2`/`3.3` do not explicitly require preserving a valid quarter cage, check explicitly whether the required target cage / valid quarter cage exists; if absent, return a labelled instruction-gap error rather than falling through. |
| **I13** | **Whether `3.1` requires creating a target cage:** Rule 3.1's playing text says only "If Black's king is in a corner, move the queen to a queen cage lock square of that corner", while its **Note** (lines 175–176) explains "In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage." | Method choice (literal reading) | Follow line 12–13 ("Text introduced by **Note** provides explanation outside the playing instructions"): do **not** add "creates a target cage" as a filter on 3.1. Return all legal queen moves to either lock square of Black's king's corner, and separately report if any such move fails to create a target cage or yields 0 or 2 candidates. |
| **I14** | **Fifty-move counter & repetition draws:** Text assumes halfmove clock 0 at start and claims checkmate within 50 White moves (lines 7–10), without mentioning threefold repetition or insufficient material. | Ordinary chess mechanics | Track halfmove clock and standard terminal/draw detection via `python-chess` without adding anti-repetition or anti-50-move heuristics to move selection. |

---

## 4. Findings

> **Note:** Findings below are derived strictly from literal prose analysis prior to implementation or position enumeration. Every unstated geometric invariant or reachability question is flagged for empirical verification in code rather than assumed away.

### F1. Undefined Failure Semantics When a Condition-Holding Rule (or Phase Pass) Supplies Zero Moves
- **Locations:** Lines 116, 118–124.
- **Quotes:**
  - "From there, check the rules in order and use the first one that supplies a candidate." (lines 115–116)
  - "On entering a phase, check its rules in order and use the first one that supplies a candidate." (lines 118–119)
  - "The instructions guarantee that a rule whose condition holds supplies at least one move. They also guarantee that, whenever you enter a phase or resume checking at the rule you are referred to, one pass through the applicable rules supplies a move." (lines 121–124)
- **Finding:** There is an unresolved tension between two readings if a rule's explicit `If ...` condition holds yet no legal move satisfies its action (e.g., if `3.1`, `3.2`, `3.3`, or `4.1` had zero legal moves):
  - *Reading A:* Fall through to the next rule because this rule supplied no candidate ("use the first one that supplies a candidate").
  - *Reading B:* Halt with a broken-invariant / instruction-gap error because the guarantee ("a rule whose condition holds supplies at least one move") has been violated; falling through could jump to an unintended rule (e.g., from `4.1` straight to `4.2 Mate` when White's king is *not* on the support mating square!).
- Additionally, there is no instruction at all if the last rule of a phase (`1.3`, `2.1`, `3.6`, `4.2`) supplies zero candidates (e.g., if `3.6` or `4.2` were ever reached with no legal move).
- **Planned handling:** Per `prompt.md` lines 36–44, do not silently fall through past a condition-holding rule with 0 legal candidates or invent a fallback; emit a labelled instruction-gap failure naming the rule.

### F2. Potential DEEP RED Mismatches — Missing Termination / Stalemate Clauses Across Almost All Rules
- **Locations:** Exit states (lines 130–133, 141, 161, 172, 200) and Rules 1.1–4.1 (lines 142–213).
- **Quotes:**
  - "A phase that can end the game says so in its exit state." (lines 132–133)
  - Phase 1 Exit state: "a valid quarter cage, or checkmate." (line 141). Rule 1.1: "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two." (lines 144–145).
  - Rule 1.2: "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1." (lines 148–150) — **no mate or stalemate clause**.
  - Rule 1.3: "Then after any Black move, continue with 1.1." (lines 152–153) — **no mate or stalemate clause**.
  - Phase 2 Exit state: "a smaller valid quarter cage, or checkmate." (line 161). Rule 2.1: "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase three." (lines 165–166) — **no stalemate clause**.
  - Phase 3 Exit state: "the target cage." (line 172) — **does not authorize checkmate or stalemate**. Rules 3.1, 3.2, 3.3, 3.4, 3.5, 3.6 ALL unconditionally specify "after any Black move, continue with ...".
  - Phase 4 Rule 4.1: "Then after any Black move, continue with 4.1." (line 213) — **no mate or stalemate clause** (only 4.2 says "This is mate.").
- **Finding:**
  1. **Stalemate is completely unmentioned in every rule's continuation** (including 1.1 and 2.1).
  2. **Checkmate is authorized ONLY in Rules 1.1, 2.1, and 4.2.** Notice specifically that Phase 1's Exit state lists "checkmate", yet Rules 1.2 and 1.3 have no checkmate clause! And Phase 3's Exit state does not list checkmate at all.
  3. If *any* literal candidate move in 1.2, 1.3, 3.1–3.6, or 4.1 delivers checkmate (e.g., an accidental queen checkmate in 1.2/1.3 or a discovered checkmate by a king move in 3.6/4.1), OR if *any* literal candidate move in 1.1–4.1 delivers stalemate, the rule's continuation ("after [any] Black['s] move, ...") cannot occur.
- **Status:** Structural prose finding; must be checked on every candidate move during implementation and flagged as **DEEP RED** whenever triggered, without assuming a terminal-position exception.

### F3. Unstated Uniqueness Invariant Behind Definite Articles ("the valid quarter cage", "the quarter cage corner")
- **Locations:** Lines 29–33, 159, 164, 172, 185, 190, 193, 198, 202, 204, 209, 211.
- **Finding:** **Quarter cage** (lines 29–33) ranges over all four board corners ("the rectangular blocks ... whose opposite corners are the queen's square and a board corner") without defining what happens if multiple blocks qualify. The playing instructions then use the definite singular ("the valid quarter cage", "the same quarter cage corner", "the target cage").
- **Geometric check:** Because a quarter cage requires Black's king `(fb, rb)` to be inside the block and *not* on the queen's file `fq` or rank `rq`, the signs of `(fb - fq)` and `(rb - rq)` uniquely fix the corner `(fc, rc)`. Thus at most one quarter cage (and at most one valid/invalid/target cage) can exist in any single position. Still, this is an unstated consequence of the definition rather than an explicit rule, and will be asserted in code.

### F4. Ambiguity of "Queen Cage Lock Square of a One-Line Quarter Cage" on 2×2 Cages, and Unstated Target-Cage-to-One-Line Bridge
- **Locations:** Lines 49–67, 73–85, 202.
- **Quotes:**
  - "**One-rank quarter cage.** A valid quarter cage whose squares are contained on exactly two ranks." (lines 49–50)
  - "**One-file quarter cage.** A valid quarter cage whose squares are contained on exactly two files." (lines 52–53)
  - "**Queen cage lock square of a one-line quarter cage.** For a one-rank quarter cage, the queen cage lock square of its quarter cage corner on the queen's rank. For a one-file quarter cage, the queen cage lock square of its quarter cage corner on the queen's file." (lines 61–64)
  - "**Support mating square.** The square in the table row of the one-line quarter cage's queen cage lock square." (lines 66–67)
  - Phase 4: "Use the support mating square and mating square of the target cage." (line 202)
- **Finding:**
  1. A 2×2 valid quarter cage (e.g., corner `a8`, queen on `b7` — not a knight's move from `a8`! — which occurs immediately after `Qb7#`) satisfies *both* one-rank and one-file definitions simultaneously, yielding *two* queen cage lock squares (`d7` and `b5`) and hence two different support mating squares (`b6` and `c7`). (Such a cage cannot legally exist with White to move because the only off-rank/off-file square is the corner itself, which is diagonally attacked by the queen.)
  2. Phase 4 invokes "the support mating square ... of the target cage" without stating that every target cage is a non-2×2 one-line quarter cage (true only by inspecting all 8 rows of the table).

### F5. Rule 3.1 (`*`) Uniqueness Claim and Reliance on Non-Instructional Note
- **Locations:** Lines 12–13, 126–128, 173–176.
- **Quotes:**
  - "**3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1." (line 173)
  - "**Note:** In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage." (lines 175–176)
- **Finding:**
  - The playing instruction of 3.1 does **not** filter by "keeping a valid quarter cage", "creating a target cage", or "not attacked by Black's king" — all of those properties are deferred to the non-instructional **Note** (lines 12–13).
  - Taken literally on an arbitrary position with Black's king in corner `a8`, the queen can reach **two** lock squares (`Qd7` and `Qb5` from e.g. `d5`, `f5`, `d3`, `c6`) or **zero** lock squares (e.g., from `h4`, `e3`, `c3`).
  - Whether *every* position reachable at Rule 3.1 by following the method from any legal starting position really gives exactly 1 legal move and always creates a target cage (with White's king outside it) is an unstated claim that must be tested empirically without adding filters to 3.1.

### F6. Bypass of Phase 4 Entry Condition and Timing Mismatch on Target-Cage Exit in Phase 3
- **Locations:** Lines 112–115, 130–132, 172–173, 185–186, 190–191, 198, 202.
- **Quotes:**
  - "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition." (lines 112–113)
  - Phase 3 Exit state: "the target cage." (line 172; evaluated *after Black's reply* per lines 130–131).
  - Rule 3.4 / 3.5: "Then if after White's move there is a target cage, after any Black move, continue with 4.1." (lines 185–186, 190–191).
  - Rule 3.1: "Then after any Black move, continue with 4.1." (line 173).
- **Finding:**
  - All three exits from Phase 3 (`3.1`, `3.4`, `3.5`) refer directly to `4.1`, bypassing Phase 4's entry check ("the target cage is present", line 198).
  - Rules 3.4 and 3.5 check for a target cage **immediately after White's move** (before Black's reply), while Phase 3's Exit state and Phase 4's preamble ("Use the support mating square and mating square of the target cage") require the target cage to exist **after Black's reply**.
  - Rule 3.1 does not test for a target cage at all before sending control to `4.1`.
  - If any move in 3.1/3.4/3.5 failed to leave a target cage after Black's reply, Phase 4's table lookup at `4.1` would be undefined (instruction-gap failure). (Geometrically, if a target cage exists after White's move with Q at a lock square — e.g. `d7` for `a8` — Black's king is confined to `{a8, b8}` and cannot escape or capture Q, so the target cage persists; this is an unstated invariant to verify in code.)

### F7. Rules 3.2 and 3.3 (`*`) — Undefined Terms, Missing Cage/Target-Cage Checks, and Unstated Invariants
- **Locations:** Lines 177–182.
- **Quotes:**
  - "**3.2 Invert from edge rank.** * If the queen stands on an edge rank and the queen is at knight distance, move the queen along its file to knight distance from Black's king - Then after any Black move, continue with 3.1." (lines 177–179)
  - "**3.3 Invert from edge file.** * If the queen stands on an edge file and the queen is at knight distance, move the queen along its rank to knight distance from Black's king - Then after any Black move, continue with 3.1." (lines 180–182)
- **Finding:**
  1. "edge rank" and "edge file" are undefined (see Section 2).
  2. Unlike 3.4 and 3.5, neither 3.2 nor 3.3 requires the post-move position to have a valid quarter cage, nor checks whether the move creates a target cage (both unconditionally `continue with 3.1`, even if a target cage were created — though geometrically a 2- or 4-square jump from an edge line to knight distance does not appear to land on a lock square of the inverted corner, this is unstated and must be checked in code!).
  3. If the queen stood in a corner at knight distance from Black's king, both 3.2 and 3.3 conditions would hold and 3.2 would take precedence (relies on the unstated invariant that no quarter cage exists when Q is in a corner).
  4. Relies on the unstated invariant that White's king never occupies or obstructs the knight-distance inversion square along the file/rank (true if the pre-move edge-line valid quarter cage spans all 8 ranks/files along that line, keeping WK off that line — to verify in code).

### F8. Rule 4.1 (`*`) — Literal Ambiguity of Fallback Straight Step and Missing Legality Fallback
- **Locations:** Lines 203–213.
- **Quotes:**
  - "**4.1 Reach the support mating square.** * If our king is not on the support mating square, move it one square, staying outside the valid quarter cage."
  - "- If our king shares the support mating square's rank or file, step along that line towards it."
  - "- Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage."
- **Finding:**
  1. In the diagonal fallback ("take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage"), two straight directions move towards the target; no tie-breaker between rank and file is written. It relies on an unstated geometric property of target cages (specifically, that for a 2×4 or 4×2 target cage like `a8..d7` with support square `b6`, only a single exterior square — `e8` — has its diagonal step `d7` enter the cage, and of its two straight steps `d8` and `e7`, only `e7` stays outside the cage).
  2. The fallback is conditioned strictly on "If that step would enter the valid quarter cage" — NOT on general chess legality (e.g., if the diagonal or shared-line step were adjacent to Black's king or occupied by White's queen). This relies on the unstated geometric invariant that, in a target cage, White's queen is inside the cage and Black's king is at distance ≥ 2 from every square outside the cage.
  3. Both properties must be verified empirically while implementing 4.1 literally and returning every qualifying legal move to test `(*)`.

### F9. Rules 1.2 and 1.3 Omit "Guarded by Our King" and Assume Reachable Unattacked Targets Exist
- **Locations:** Lines 142–153, 157–164.
- **Quotes:**
  - 1.1 / Phase 2 entry / 2.1: "to a square guarded by our king or a square not attacked by Black's king" (lines 142–143, 157–158, 163).
  - 1.2: "If the queen is neither in a corner nor on a king-free edge line, move it to any king-free edge line, to a square not attacked by Black's king, including a corner" (lines 146–148).
  - 1.3: "Move the queen to any free corner not attacked by Black's king" (lines 151–152).
- **Finding:**
  1. Rules 1.2 and 1.3 omit "guarded by our king", so a queen move to a king-free edge line square or free corner adjacent to *both* kings (safe under chess rules because White's king guards it) is **excluded** by the literal wording of 1.2 and 1.3. We must preserve this literal exclusion and not add "guarded by our king".
  2. Rule 1.2's condition does not check whether any king-free edge line exists at all (when the two kings occupy opposite corners, e.g., `a8` and `h1`, **zero** king-free edge lines exist!) or whether any square on a king-free edge line is legally reachable and unattacked by Black's king. (Geometrically, when kings sit on opposite corners like `a8` and `h1`, every legal non-corner queen position appears either to already have a valid quarter cage or to have a 1.1 move, preventing 1.2 from being reached — an unstated invariant to verify in code.)
  3. Similarly, Rule 1.3 assumes that whenever 1.1 and 1.2 supply no candidate, at least one free corner not attacked by Black's king is legally reachable in one queen move.

### F10. Rule 1.3 Bypasses Phase 1 Entry and Omits Post-Reply Valid-Cage Check (Unlike 1.2)
- **Locations:** Lines 148–153.
- **Quotes:**
  - 1.2: "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1." (lines 148–150).
  - 1.3: "Then after any Black move, continue with 1.1." (lines 152–153).
- **Finding:** Rule 1.3 unconditionally resumes at `1.1` (bypassing Phase 1's entry condition) without checking whether Black's reply created a valid quarter cage. This relies on the unstated geometric invariant that when the queen occupies a board corner, no quarter cage can exist (the three degenerate corner blocks have all squares on the queen's rank or file, and the opposite-corner block is the entire 8×8 board, which cannot exclude White's king).

### F11. Phase Priority When Starting in a Target Cage That Can Still Shrink in Phase 2
- **Locations:** Lines 104–107, 157–166, 170, 198.
- **Finding:** Phase entry is checked sequentially (`1 → 2 → 3 → 4`). Consider a legal starting position that **already has a target cage** AND **already has White's king on the support mating square**, such as `BK = a8, Q = d7, WK = b6` (FEN `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`):
  - Phase 1 entry is FALSE (valid quarter cage `a8..d7` exists).
  - Phase 2 entry is **TRUE**: `Qb7#` (guarded by `b6`) produces a smaller valid quarter cage `b7..a8` (size 4 < 8) with the same corner `a8`!
  - Thus the literal instructions enter **Phase 2** (`2.1`, checkmate -> finished), NOT Phase 4 (`4.2`)!
  - By contrast, for `BK = b8, Q = d7, WK = b6`, `b7..a8` is not a quarter cage (`BK` lies on file `b`), so Phase 2 skips, Phase 3 skips, and Phase 4 enters (`4.2` plays `Qb7#`).
- **Implementation consequence:** Never short-circuit to Phase 4 whenever a target cage is detected; always evaluate Phases 1 → 2 → 3 → 4 in literal order.

### F12. Rule 2.1 Wording ("smallest" vs. "smaller") and Single-Step Phase 2 Exit
- **Locations:** Lines 157–166.
- **Finding:**
  1. Phase 2's entry condition checks for a **smaller** valid quarter cage, whereas Rule 2.1 asks for "the **smallest** valid quarter cage available with the same quarter cage corner" (omitting "smaller"). Because no rule refers directly to `2.1`, Phase 2's entry condition ensures the smallest available size is strictly smaller than the current cage size; still, code should assert `min_size < current_size`.
  2. Rule 2.1 says "along its rank, file or diagonal", which adds no constraint beyond legal queen movement (other queen rules omit this phrase).
  3. After one Phase 2 move and Black's reply, Rule 2.1 unconditionally proceeds to Phase 3 (never re-checking Phase 2 even if Black's reply allows further shrinking).

### F13. Implicit Precondition of an Existing Valid Quarter Cage in Rules 3.4, 3.5, and 3.6
- **Locations:** Lines 170, 183–194.
- **Finding:** Phase 3's entry condition is only "there is no target cage" (line 170), yet Rules 3.4 and 3.5 require "keeping a valid quarter cage with the same quarter cage corner" and Rule 3.6 requires moving White's king "outside the valid quarter cage". If Phase 3 (or `3.1` on loop-back from `3.2`/`3.3`/`3.6`) were ever reached without a valid quarter cage, "the same quarter cage corner" and "the valid quarter cage" would be undefined. Code must explicitly verify that a valid quarter cage exists before evaluating 3.4–3.6 and emit a labelled instruction-gap error if absent.

### F14. Rule 4.2 (`*`) Asserts "This is mate." Without Checking Reachability or Checkmate
- **Locations:** Line 214.
- **Quote:** "**4.2 Mate.** * Move the queen to the mating square. This is mate."
- **Finding:** Rule 4.2 does not check that a target cage exists, that White's king stands on the support mating square, that the queen's move to the mating square is legal/unobstructed, or that the resulting position is actually checkmate. It relies on `4.1` having moved White's king to the support mating square and on Black's king being confined to the two non-attacked squares of the target cage (e.g., `a8`/`b8` for `(a8, d7)`). Code must check legality and actual checkmate and flag any violation (DEEP RED if legal yet not checkmate; instruction-gap if illegal or target cage absent).

### F15. Universal 50-Move & Repetition-Free Claim Across Arbitrary Tied Choices
- **Locations:** Lines 7–10, 119.
- **Quotes:**
  - "We assume that the halfmove clock is zero in the starting position. Following the instructions leads to checkmate within 50 White moves, whichever permitted moves White chooses and however Black replies." (lines 7–10)
  - "If it supplies several candidates, any may be chosen." (line 119)
- **Finding:** Neither repetition avoidance nor 50-move-clock awareness appears in any playing rule. Rules `1.1`, `1.2`, `1.3`, `2.1`, `3.4`, and especially `3.6` (*King waiting move*: "Move our king to any square outside the valid quarter cage") allow broad choice. Any sequence of permitted choices that triggers a threefold repetition or exceeds 50 White moves (halfmove clock 100) would contradict lines 8–10. Implementations must NOT add anti-repetition or progress heuristics; they must preserve every literal candidate.

### F16. Explicit Audit of Prompt Checklist Cases (`prompt.md` lines 97–98)
1. **Arrival on a target:**
   - *Valid quarter cage:* `1.1` → `proceed to phase 2` (or mate); `1.2` checks after Black's reply → `proceed to phase 2`.
   - *Target cage:* `1.1` / `2.1` → `proceed to phase 2/3` (which skips Phase 3 via its entry condition "there is no target cage" and enters Phase 4); `3.1` → unconditionally `continue with 4.1`; `3.4`/`3.5` check *after White's move* → `continue with 4.1`; `3.2`/`3.3` do **not** check for target cage (unconditionally `continue with 3.1`).
   - *Support mating square:* `4.1` → after Black's move `continue with 4.1`; on the next turn `4.1`'s condition is false, falling through to `4.2`.
2. **Already occupying a target:**
   - Starting in a valid quarter cage skips Phase 1 (`139`).
   - Starting in a target cage skips Phase 1, **still checks Phase 2 first** (see F11!), and skips Phase 3 (`170`).
   - Starting with White's king on the support mating square in Phase 4 skips `4.1` (`203–204`) and executes `4.2`.
   - `1.2` explicitly excludes already occupying a corner or king-free edge line (`146–147`).
   - `1.3` excludes the queen's current corner via "free corner" (`22`, `152`).
   - `3.5` excludes the queen's current square via "another square" (`189`).
3. **Tied choices:**
   - Explicitly permitted ("any may be chosen", line 119) on all non-`(*)` rules: `1.1`, `1.2`, `1.3`, `2.1` (equal minimum area, e.g., `BK = c6, Q = e3, WK = h1` ties `Qe5` and `Qd4` at size 20), `3.4` (e.g., `BK = b7, Q = d4, WK = h1` ties `Qd6` and `Qc5`), and `3.6` (all legal king moves outside the valid quarter cage).
   - Must also test all `(*)` rules (`3.1`, `3.2`, `3.3`, `3.5`, `4.1`, `4.2`) for unexpected ties (especially `3.1` and `4.1`'s fallback).
4. **Goal reached by Black's reply:**
   - **Valid quarter cage created by Black's reply:** Explicitly checked in `1.2` ("after Black's move, if there is a valid quarter cage, proceed to phase two", lines 148–149); omitted in `1.3` (F10).
   - **Target cage reached/preserved after Black's reply:** `3.4` and `3.5` test *before* Black's reply ("if after White's move there is a target cage", lines 185, 190), relying on Black's reply neither creating nor destroying a target cage (since Q does not move and BK stays inside the cage — verify in code!).
   - **Black moving into a corner:** Handled on the next White turn by `3.1` (*Corner finish*) when resuming at `3.1`.
   - **Black having no legal reply (checkmate or stalemate):** Handled only for checkmate on `1.1`, `2.1`, and `4.2`; unhandled for checkmate on all other rules and unhandled for stalemate everywhere (F2).

---

## 5. Main Wording Points

Overall, the core definitions (quarter cages, lock-square table, phase-entry vs. rule-referral control flow, and "any may be chosen" on ties) are clear and concrete. The three wording points below are the ones that most affected implementation confidence, distinguishing genuine uncertainties that require an explicit implementation decision (Points 1–2) from a point whose wording is clear once the global rule on **Note** text is applied (Point 3).

### 1. Condition-Holding Rule With Zero Legal Moves: Fall Through vs. Broken Guarantee *(Genuine uncertainty to resolve)*
- **Quoted phrases:**
  - "check the rules in order and use the first one that supplies a candidate." (lines 115–116, 118–119)
  - "The instructions guarantee that a rule whose condition holds supplies at least one move." (lines 121–122)
- **What is clear vs. uncertain:** For Rules `1.1`, `3.4`, and `3.5`, the existence of a move ("If a queen move ... can build...", "and you can move it to...") is built directly into the `If` condition, so zero moves cleanly means the condition is false and checking moves on. For Rules `1.2`, `3.1`, `3.2`, `3.3`, and `4.1`, however, the `If` condition tests only board geometry (e.g., "If Black's king is in a corner", "If our king is not on the support mating square"), while the action specifies moves that could hypothetically have zero legal candidates.
- **Chosen reading:** Treat a rule whose explicit `If` condition holds yet yields zero legal candidates as a labelled **instruction-gap / guarantee-failure** error naming that rule (rather than silently falling through to the next rule).
- **Practical consequence of the other reading:** Treating "use the first one that supplies a candidate" as authorizing fallthrough past a condition-holding rule would allow control to drop into an unintended later rule (for example, falling from `4.1` directly into `4.2 Mate` even when White's king is not on the support mating square), masking a failure of the method's guarantee.

### 2. Unhandled Game Termination on Rules Requiring a Black Reply *(Genuine uncertainty to resolve)*
- **Quoted phrases:**
  - "A phase that can end the game says so in its exit state. It adds no check for the player." (lines 132–133)
  - Phase 1 Exit state: "a valid quarter cage, or checkmate." (line 141), while Rule 1.2 states: "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1." (lines 148–150) and Rule 1.3 states: "Then after any Black move, continue with 1.1." (lines 152–153).
  - Phase 3 Exit state: "the target cage." (line 172), while Rules `3.1`–`3.6` all state "Then after any Black move, continue with ..." (lines 173–194), and Rule `4.1` states "Then after any Black move, continue with 4.1." (line 213).
- **Chosen reading:** Authorize game termination only where the selecting rule explicitly states it (`1.1` mate, `2.1` mate, `4.2` mate). Do **not** infer an implicit chess-termination override from Phase 1's Exit state or ordinary chess rules, and do **not** filter out checkmating or stalemating moves. If any literal candidate on `1.2`, `1.3`, `3.1`–`3.6`, or `4.1` delivers checkmate, or if any literal candidate on `1.1`–`4.1` delivers stalemate, preserve the candidate and report a **DEEP RED instruction/continuation mismatch**.
- **Practical consequence of the other reading:** Assuming an implicit terminal-position exception (or letting Phase 1's Exit state silently authorize checkmate in `1.2`/`1.3`) would conceal instruction/continuation mismatches where the rule's stated continuation ("after [any] Black['s] move, ...") cannot occur.

### 3. Rule 3.1's Playing Wording vs. Its Explanatory Note *(Clear under line 12–13; alternative listed for completeness)*
- **Quoted phrases:**
  - "Text introduced by **Note** provides explanation outside the playing instructions." (lines 12–13)
  - "**3.1 Corner finish.** * If Black's king is in a corner, move the queen to a queen cage lock square of that corner - Then after any Black move, continue with 4.1." (line 173)
  - "**Note:** In positions reached here, the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage." (lines 175–176)
- **What is clear vs. alternative:** Line 12–13 makes it clear that **Note** text adds no playing constraint.
- **Chosen reading:** Implement Rule `3.1` literally from line 173 alone — returning every legal queen move to either queen cage lock square of Black's king's corner, without adding a "creates a target cage" or "keeps White's king outside" filter — and separately check whether the Note's claims (uniqueness and target-cage creation) actually hold on reached positions.
- **Practical consequence of the other reading:** Treating the Note as an extra playing filter ("move the queen to a queen cage lock square that creates a target cage") could discard an illegal/bad lock-square move or break a 2-way tie silently, hiding a mismatch between the literal instruction and the method's assumptions.
