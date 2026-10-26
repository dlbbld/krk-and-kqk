# First reading: KQK knight approach

Stage: first reading and independent implementation only. Inputs: `prompt.md` and
`instructions.md` (unchanged). No author code, tests, results, explanations or
earlier reviews were seen. I have no memory of this project, its rules or any
implementation of it; ordinary chess knowledge (KQK mating and stalemate
patterns) was used. No exhaustive enumeration or game search was run. Nothing
here claims anything about success over all positions.

Source: `src/` (see `src/README.md`). Games: `games.md`. Single-position checks:
`positions.md`. Rule labels (ZA1, C1, K1, …) are the instructions' own.

## Status in one paragraph

**Chess success:** all five presented games and all 128 small trial games
(8 hand-picked starts × 16 policy pairs, `src/trial_games.py`) ended in mate,
in at most 20 White moves, with no instruction finding raised during play.
**Instruction compliance:** not established. The findings below include one
DEEP RED continuation mismatch (F-01), one unsafe forced move (F-02), several
instruction gaps (F-03, F-04, F-07, F-09, F-10), and (*) "exactly one move"
claims that fail in stated positions (F-05, F-06, F-08, F-09). Almost all of
them come from single positions with a hand-set method memory. Whether play can
reach them is not settled. My hand reasoning suggests several cannot, but that
is a question for the measurement stage, not something settled here.

---

## 1. Rule account

### 1.1 How the rules are selected (applies to every phase)

- Start: "Start with the first phase. Enter a phase if its entry condition holds;
  otherwise skip it." Order used: zero A, zero B, one, two, three, four
  (document order; inference R-01).
- Forward only: "Phases go forward only. Once you leave or skip a phase, never
  return to it."
- Entry checks happen only "when starting the method or when told to proceed to
  that phase". "When told to proceed to a phase, enter it only if its entry
  condition holds; otherwise continue to the next phase and apply the same check."
- Named rule: "When an instruction names a rule, continue at that rule without
  rechecking a phase's entry condition. This applies both within a phase and
  when continuing in a later phase. From there, check the rules in order and use
  the first one that supplies a candidate."
- Ties: "On entering a phase, check its rules in order and use the first one
  that supplies a candidate. If it supplies several candidates, any may be
  chosen." (Applied to continuations too; R-16.)
- (*): "When this instruction applies, it allows exactly one move. This
  describes positions reached by following the method and adds no check for the
  player." Treated as a claim to test (prompt), not a filter.
- Exit state: "describes the position when a phase is left: after Black's reply
  to the phase's last White move, or at mate. It adds no check for the player."
  Tested, not enforced.

**Memory the method needs:** the current phase and the pending instruction for
the next White turn: either "proceed to phase X" (entry check) or "continue with
rule R" (no entry check). C2's pending instruction is conditional on the
position after Black's reply. Everything else, including the cage corner for
"same corner", can be read from the board before White's move. No direction or
other fact is remembered.

### 1.2 Phase zero A: corner opposition

- Entry: "Black's king is in a corner and our king stands on a bordering edge
  with one square between the kings." (Bordering edge: "An edge rank or file
  meeting at Black's corner.") For a1 this means our king on a3 or c1.
- Exit state: "mate."
- **ZA1 Corner opposition mate.** "Play any mate in one." Candidates: every
  White move (queen or king) that mates. **Choice** (not marked (*)). No memory;
  no continuation; the game ends. If no mate in one exists, the phase has no
  other rule → instruction gap (not observed).

### 1.3 Phase zero B: guarded corner mate

- Entry: "Black's king is in a corner, our queen is at knight distance from
  Black, and our king guards the square one step diagonally inward from that
  corner."
- Exit state: "mate."
- **ZB1 Guarded corner mate.** (*) "Move the queen to the square one step
  diagonally inward from Black's corner. This is mate." Candidates: the queen
  move to that square. **Marked exactly one.** No continuation. (By geometry
  the queen is adjacent to the mating square, so the move exists and mates;
  P11.)

### 1.4 Phase one: build a queen quarter cage

- Entry: "there is no queen quarter cage."
- Exit state: "a queen quarter cage."
- **C1 Build a queen quarter cage.** Condition and candidates: "If a queen move
  to a square guarded by our king or a square not attacked by the black king can
  build a queen quarter cage, play it". Candidates: all queen moves to a square
  that is (adjacent to our king) or (not adjacent to Black's king) and after
  which a queen quarter cage exists (any corner; R-07). **Choice.**
  Continuation: "Then after any Black move, proceed to phase two." (entry check)
- **C2 Reach an empty edge line.** Condition: "If the queen is neither in a
  corner nor on an empty edge line". Candidates: "move it to any empty edge
  line, to a square not attacked by the black king". **Choice.**
  Continuation, decided after Black's reply: "Then after Black's move, if there
  is a queen quarter cage, proceed to phase two. Otherwise, continue with C1."
- **C3 Reach a corner.** No condition. Candidates: "Move the queen to any free
  corner not attacked by the black king". **Choice.** Continuation: "Then after
  any Black move, continue with C1."

### 1.5 Phase two: bring the queen to knight distance

- Entry: "there is no final cage and our queen is not at knight distance."
- Exit state: "the final cage, or a queen quarter cage in which our last move put
  the queen at knight distance. Black's reply may have left knight distance."
- **K1 Bring the queen to knight distance.** "If the queen can reach knight
  distance while keeping a queen quarter cage with the same corner, play it".
  Candidates: queen moves ending at knight distance from Black's king after
  which a cage with the corner of the current cage exists. **Choice.** Reads the
  current cage's corner. Continuation: "Then after any Black move, proceed to
  phase three." (entry check)
- **K2 Reposition the queen.** Condition: "If Black's king is adjacent to neither
  the queen's rank nor the queen's file". Candidates: "move the queen to a square
  guarded by our king or a square not attacked by the black king, keeping a
  queen quarter cage with the same corner and with Black's king adjacent to the
  queen's rank or file". **Choice.** Continuation depends on the position after
  White's move: "Then if after White's move there is a final cage, after any
  Black move, continue with M1. Otherwise, after any Black move, continue with
  K1."
- **K3 Create the final cage.** (*) "There is a one-line cage: move the queen to
  its cage lock square". Candidates: the queen move to the one-line cage's lock
  square (second definition of lock square). **Marked exactly one.** Continuation:
  "Then after any Black move, continue with M1." (Into phase four without its
  entry check.)

### 1.6 Phase three: reach the final cage

- Entry: "there is no final cage."
- Exit state: "the final cage."
- **F1 Corner finish.** (*) "If Black is in a corner, move the queen to a cage
  lock square of that corner". Candidates: queen moves to either lock square of
  that corner (first definition, the table). **Marked exactly one**, with the
  note: "In positions reached here, the queen can reach exactly one of the two
  cage lock squares, and this move creates the final cage." Continuation: "Then
  after any Black move, continue with M1."
- **F2 Invert.** (*) Condition: "If the queen stands on a board edge and Black's
  king is at knight distance". Candidates: "move the queen orthogonally inward to
  knight distance from Black's king" (R-12). **Marked exactly one.**
  Continuation: "Then after any Black move, continue with F1."
- **F3 Follow.** "If you can move the queen to another square at knight
  distance, keeping a queen quarter cage with the same corner, play it".
  **Choice.** Reads the current cage corner. Continuation after White's move:
  "Then if after White's move there is a final cage, after any Black move,
  continue with M1. Otherwise, after any Black move, continue with F1."
- **F4 King march.** No condition. "Move our king to any square outside the queen
  quarter cage". **Choice** (any legal king move ending outside the cage block;
  no progress requirement). Continuation: "Then after any Black move, continue
  with F1."

### 1.7 Phase four: mate

- Entry: "the final cage is present." Exit state: "checkmate."
- "Use the support mating square and mating square of the final cage."
- **M1 Reach the support mating square.** Condition: "If our king is not on the
  support mating square". Candidates: "move it to an available square outside
  the queen quarter cage with the smallest king distance to the support mating
  square". Smallest is taken over the available outside squares; it may not be
  smaller than the current distance. **Choice** (ties). Continuation: "Then after
  any Black move, continue with M1."
- **M2 Mate.** (*) "Move the queen to the mating square. This is mate."
  **Marked exactly one.** No continuation; the game ends.

### 1.8 Which rules allow exactly one move

Marked (*): ZB1, K3, F1, F2, M2. All others allow a choice: ZA1, C1, C2, C3,
K1, K2, F3, F4, M1. In the games, the (*) rules always had exactly one
candidate. Counterexamples in stated positions are in F-05, F-06, F-08 and F-09.

---

## 2. Terms

Undefined, defined twice, or used differently from the definition.

1. **"Black"** is used for Black's king ("at knight distance from Black", "If
   Black is in a corner"). Undefined but unambiguous.
2. **"Black's corner"** (Bordering edge; ZB1). This is defined only when Black's
   king stands in a corner. Both uses occur only then.
3. **"attacked by the black king"** is undefined. I read it as ordinary chess:
   squares adjacent to Black's king, whether or not they are protected (R-05).
4. **"guards" / "Square guarded by our king"** is defined. ZB uses the verb form
   consistently.
5. **"adjacent to the queen's rank or file"** (K2) is undefined. I read it as
   Black's king standing on the next rank or file (R-06).
6. **"interior rank / interior file"** (One-line cage) is only half defined by
   "The queen's rank and file are not counted." Whether a board-edge line counts
   as interior is not said. The table settles it: the d2 lock square only works
   if the edge rank counts (R-03).
7. **"Cage lock square"** has two definitions. One is "Cage lock squares. Each
   corner has two, listed in the table." The other is "Cage lock square of a
   one-line cage … the cage lock square of its corner on the queen's rank / on
   the queen's file." F1 and "Final cage" use the first, K3 uses the second.
   Consistent, but two definitions.
8. **"Support mating square"** is defined through "the one-line cage's cage lock
   square", but M1 uses it "of the final cage". This works only because every
   final cage is a one-line cage whose queen square is its lock square (checked
   by hand for corner a1, and by symmetry for the other corners; the table rows
   are mirror images). That is an inference, not stated.
9. **"Quarter cage size" / "smaller queen quarter cage"** are defined but never
   used by any rule.
10. **"Opposition"** is defined but never used by a rule. Phase zero A spells the
    condition out instead ("one square between the kings"), and that wording
    does not by itself say "same rank or file". On a bordering edge it can only
    mean that (R-18).
11. **"the queen quarter cage"** (F4, M1) uses the definite article. It is
    well-defined because at most one cage can exist: Black's king, being off the
    queen's rank and file, lies in exactly one of the four blocks (R-02). It is
    undefined when no cage exists (F-10).
12. **"same corner"** (K1, K2, F3) is undefined when there is no cage before the
    move (F-10).
13. **"build"** (C1) is not defined. I read it as "after the move a queen quarter
    cage exists" (R-07).
14. **"reach knight distance"** (K1) is not defined for a queen already at
    knight distance (R-13, F-04).
15. **"orthogonally inward"** (F2) is defined via "Inward … Away from the
    specified board edge or edges". It is two-valued for a queen in a corner
    (F-08).
16. **"Available square"** is defined. M1 uses it; F4 says "any square". I read
    both as legal moves (ordinary mechanics).
17. **"the first phase"** could mean the first in document order (zero A) or the
    phase named "one" (R-01).
18. **"Free corner"** is defined. **"in a corner"** (C2, F1, ZA, ZB) is
    unqualified and means the queen or king stands on a1/a8/h1/h8.
19. **"Mating square … from the corner"** — "the corner" is Black's corner in
    ZB1 and the final cage's corner in M2. This is clear from context.

---

## 3. Inferences

Each point where the code relies on something the text does not state. "Mech." =
ordinary chess mechanics; "Method" = a reading of the method.

| Id | Inference | Kind | Status |
| --- | --- | --- | --- |
| R-01 | "the first phase" = Phase zero A; phase order = document order. | Method | Chosen; low doubt. Other reading would make phases zero unreachable (they could never be returned to). |
| R-02 | At most one queen quarter cage exists (geometry). Code raises a gap if ever more than one. | Mech./geometry | Proven by the definition; never raised. |
| R-03 | One-line cage: count the block's ranks (files) other than the queen's; the board-edge line counts. | Method | Chosen; supported by the table (d2/b4 for a1). |
| R-04 | "outside the queen quarter cage" = not inside the rectangle block. | Method | Chosen; size definition ("number of squares") supports it. |
| R-05 | "attacked by the black king" = adjacent to Black's king. | Mech. | Chosen. |
| R-06 | "Black's king adjacent to the queen's rank" = its rank differs by exactly 1 (same for file). | Method | Chosen; in a cage Black's king is never on the queen's lines, so "next to" and "on or next to" agree. |
| R-07 | C1 "can build a queen quarter cage" = after the move some cage exists (any corner). | Method | Chosen. C1 is never reached with a cage already present (phase entry; C2/C3 continuations), so "build" vs "keep" does not arise. |
| R-08 | "same corner" = corner of the (unique) cage before White's move; after the move a cage with that corner must exist. | Method | Chosen. |
| R-09 | A rule whose condition holds but that has no legal candidate "supplies no candidate", so the next rule is checked, also for (*) rules; each such (*) case is logged as a finding. `--strict-star` raises a gap instead. | Method | **Unresolved**: both behaviours are implemented; default follows "use the first one that supplies a candidate". |
| R-10 | K3's "There is a one-line cage:" is read as a condition. If false, K3 supplies nothing and phase two has no further rule → gap. | Method | Either reading gives the same gap. |
| R-11 | When "the queen quarter cage" / "same corner" / "the final cage" does not exist, K1, K2, F3, F4, M1, M2 raise a labelled instruction gap. They do not fall through to the next rule. | Method | Chosen. Alternative (treat as "no candidate") is recorded in F-10; it also ends in a gap at F4/M2. |
| R-12 | F2: candidates are the squares on the ray from the queen perpendicular to (each) edge it stands on, moving away from that edge, that the queen can legally reach and that are at knight distance. | Method | Chosen. Unique except for a corner queen (F-08). |
| R-13 | K1 needs a queen move that ends at knight distance; with the queen already at knight distance, only other squares count. | Method | **Unresolved** (F-04). The other reading has no stated action. |
| R-14 | "Black" = Black's king; "Black's corner" = corner it stands on. | Mech. | Chosen. |
| R-15 | "move to a square" means a legal move: the queen cannot pass through or land on a king; our king may not go next to Black's king. | Mech. | Chosen. |
| R-16 | The tie sentence ("any may be chosen") also applies when continuing at a named rule. | Method | Chosen; low doubt. |
| R-17 | ZA1 candidates include king moves (a discovered mate is a mate in one). | Mech. | Chosen; no king move mated in tested cases. |
| R-18 | Zero A: "one square between the kings" with our king on the bordering edge = the two squares at distance 2 along that edge (a3 or c1 for a1). | Method | Chosen; no other square fits. |
| R-19 | Exit states and (*) counts are tested and logged, never used to filter candidates. | Prompt | As instructed. |
| R-20 | After a mating rule (ZA1, ZB1, M2), the game ends. Any other rule whose move ends the game is flagged DEEP RED; no continuation is invented. A mating rule whose move does not mate leaves no instruction (gap). | Prompt/Method | As instructed. |
| R-21 | If Black captures the queen, the game ends as a draw; the method has no instruction for it. | Mech. | Logged when it happens (P13). |
| R-22 | Code-only guards, not method rules: a 75-White-move cap and a repetition stop (deterministic policies only), plus my White tie policies and Black reply policies. They never add or remove candidates. | Harness | Disclosed. |

No filter, safety condition, fallback or automatic phase change was added. The
queen-safety conditions the code applies are the text's own (C1, C2, C3, K2).
K1, F2 and F3 need none because a knight-distance square is never adjacent to
Black's king. K3 and F1 have none, which matters in F-02.

---

## 4. Findings

Format: FEN (White to move) · method memory · selecting rule · quotation ·
concrete line · why the stated result or continuation fails. "Reachability"
says whether a method game is known to reach the position with that memory.
Full traces are in `positions.md` (case ids P1–P13).

### F-01 — DEEP RED — INSTRUCTION/CONTINUATION MISMATCH: C1 can mate, but C1's continuation requires a Black move

- FEN `1Q6/8/8/8/8/K7/8/k7 w - - 0 1` · memory: phase one, "continue with C1"
  (as set by C2 or C3) · rule C1 (case P9).
- Quote: "**C1 Build a queen quarter cage.** If a queen move to a square guarded
  by our king or a square not attacked by the black king can build a queen
  quarter cage, play it - Then after any Black move, proceed to phase two."
- Candidates by the wording: **Qb2#** and Qh2. Qb2 is guarded by our king a3,
  and after it the block a1–b2 is a queen quarter cage (Black's king a1 is off
  the queen's lines, our king a3 is outside, b2 is not a knight's move from a1).
- Line: 1.Qb2# — checkmate. No Black move exists, so "after any Black move,
  proceed to phase two" cannot happen. Phase one's exit state ("a queen quarter
  cage") and phase two are never reached. No text authorises ending the game
  at C1.
- Chess success: a win. Instruction compliance: violated (continuation cannot
  occur). The literal candidate is kept; the code flags the result as DEEP RED.
- Reachability: memory set by hand. From a start position this square set is
  phase zero A (our king a3 is in corner opposition), so C1 is not used. My hand
  reasoning found no C2/C3 route that leaves the queen on the b-file with our
  king a3 and Black's king a1, but this is unverified. The same pattern exists
  at each corner by symmetry. The code flags any such case automatically for
  every rule with a continuation (C1–C3, K1–K3, F1–F4, M1). None occurred in
  the games.

### F-02 — RED — K3's only move can hang the queen (no safety condition)

- FEN `8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1` · memory: phase two, "continue with K1"
  (as set by K2) · rule K3 (case P13).
- K1: no candidate. Black's king e1 has knight squares c2, d3, f3 and g2; f3
  holds our king, and the others give no a1-corner cage or are the queen's own
  square. K2: not applicable (Black's king is next to the queen's rank). K3:
  "(*) There is a one-line cage: move the queen to its cage lock square - Then
  after any Black move, continue with M1." The one-rank cage a1–g2 has lock
  square d2.
- Line: 1.Qd2+ Kxd2 — the queen is adjacent to Black's king and unprotected
  (our king f3 does not touch d2). Draw. "Continue with M1" then has no queen,
  so the continuation cannot be followed. K3 states no safety condition, and the
  text gives no way to avoid this move.
- Reachability: hand-set memory. Our king does not move in phase two, and with
  it on f3 I could not construct the K2 move that would set this memory. Not
  settled.

### F-03 — INSTRUCTION GAP — K3 move does not create the final cage; M1 has no support mating square

- FEN `8/8/8/8/8/6K1/7Q/5k2 w - - 0 1` · memory: phase two, "continue with K1" ·
  rule K3 (case P8).
- K1: none (g3, the only cage-keeping knight square, holds our king). K2: not
  applicable. K3: one-rank cage a1–h2 → "move the queen to its cage lock square"
  = Qd2.
- Line: 1.Qd2 Kg1 (forced). Black's king is now in the h1 block (cage corner h1),
  so d2 is not a lock square of the cage's corner and there is **no final cage**.
  K3's continuation "continue with M1" reaches M1 ("Use the support mating
  square and mating square of the final cage"), which is undefined →
  **INSTRUCTION-GAP [M1]**. The code stops here and does not choose a move.
- Contrast: from the start of the method the same squares are phase three. F2
  plays the same Qd2, and the game mates in 3 (Game 5). Only the memory differs.
- Reachability: hand-set memory; not settled.

### F-04 — INSTRUCTION GAP — after K2, Black's reply can complete K1's goal; K1 then has no move and phase two runs dry

- FEN `8/8/8/4Q3/5K2/3k4/8/8 w - - 0 1` · memory: phase two, "continue with K1"
  · rules K1–K3 (case P7).
- Quotes: K2 "… Otherwise, after any Black move, continue with K1." K1 "If the
  queen can reach knight distance while keeping a queen quarter cage with the
  same corner, play it". K3 "(*) There is a one-line cage: …"
- The queen (e5) is already at knight distance from Black's king (d3). Read
  literally, K1 needs a queen move to a knight-distance square keeping corner a1:
  none exists (f4 holds our king). K2 is not applicable (Black's king is next to
  the e-file). K3: block a1–e5 is not a one-line cage. **INSTRUCTION-GAP
  [K1..K3]**: one pass through phase two gives no move, against the Note's
  "whenever you enter a phase, one pass through its rules provides a move".
- Competing reading: K1's goal is already met, so phase two is finished and
  play should proceed to phase three. The text gives no such step (K1's
  continuation only applies after K1 plays a move), so it is not implemented.
  Under that reading this position would continue with F4 (F1–F3 give nothing).
- Reachability: hand-set memory. In 128 trial games, K1 was never reached with
  the queen already at knight distance (the code logs this). Not settled.

### F-05 — (*) F1 supplies two moves

- FEN `8/8/8/8/5Q2/7K/8/k7 w - - 0 1` (P1) and `8/8/3Q4/8/8/8/8/k5K1 w - - 0 1`
  (P2) · memory: phase three, "continue with F1" · rule F1.
- Quote: "(*) If Black is in a corner, move the queen to a cage lock square of
  that corner … Note: In positions reached here, the queen can reach exactly one
  of the two cage lock squares".
- The wording allows **Qb4 and Qd2** in both positions. Both create a final cage,
  and P1 continues to mate (1.Qb4 Ka2 … 7.Qb2#).
- Reachability: hand-set. Before the reply, the queen must have been at knight
  distance from Black's king. By hand I could not get Black's king to a1 with the
  queen on d6/f4, even with an F4 move in between. Not settled.

### F-06 — (*) F1 condition holds but no move exists

- FEN `8/8/6Q1/8/8/7K/8/k7 w - - 0 1` · memory: phase three, "continue with F1"
  · rule F1 (P3).
- Black's king is in a1; the queen g6 reaches neither d2 nor b4. F1 "applies"
  but allows zero moves, against "(*) … allows exactly one move".
- Implemented reading (R-09): F1 supplies no candidate, so F2 (not applicable),
  F3 (none) and then F4 are checked. Line: 1.Kh2 Kb2 2.Qd3 Ka1 3.Qd2 … 11.Qb2#.
  The strict reading would instead report an instruction gap at F1. Both are
  recorded; the default is the fall-through.
- Reachability: hand-set; not settled.

### F-07 — F1's single move does not create the final cage; M1 gap; phase three exit state not met

- FEN `8/8/8/3Q4/8/8/8/k2K4 w - - 0 1` · memory: phase three, "continue with F1"
  · rule F1 (P4).
- F1 gives one move, Qd2 (b4 is unreachable). Our king d1 lies inside block
  a1–d2, so there is no cage and no final cage. This contradicts the Note's
  "this move creates the final cage" and phase three's exit state "the final
  cage". Line: 1.Qd2 Kb1 (forced) → M1 → **INSTRUCTION-GAP [M1]** (no final cage).
- Reachability: hand-set. F4 keeps our king outside the current cage, and by
  hand this setup looks unreachable; not settled.

### F-08 — (*) F2 supplies two moves for a queen in a corner

- FEN `7K/8/8/8/8/1k6/8/Q7 w - - 0 1` · memory: phase three, "continue with F1"
  · rule F2 (P5).
- Quote: "(*) If the queen stands on a board edge and Black's king is at knight
  distance, move the queen orthogonally inward to knight distance from Black's
  king". With "Inward … Away from the specified board edge or edges", the queen
  on a1 has two inward directions. **Qa5 and Qc1** are both allowed.
- Reachability: a queen in a corner never forms a cage, and no phase two or
  three rule puts the queen in a corner, so I expect this is not reachable. Not
  measured. Listed because the wording allows two moves.

### F-09 — (*) F2 supplies no move, then F3 meets an undefined "same corner"

- FEN `8/6k1/8/6KQ/8/8/8/8 w - - 0 1` · memory: phase three, "continue with F1"
  · rules F2, F3 (P6).
- F2 applies (queen on the h-file edge, Black's king g7 at knight distance), but
  its only inward target f5 is behind our king on g5: zero moves. Under R-09 play
  passes to F3. No cage exists (our king is inside the only block containing
  Black's king), so F3's "keeping a queen quarter cage with the same corner" is
  undefined → **INSTRUCTION-GAP [F3]**.
- Reachability: hand-set; with a cage present, F4 keeps our king out of the cage
  block, so likely unreachable. Not settled.

### F-10 — Undefined lookups when no (final) cage exists

- K1, K2, F3 ("same corner"), F4 ("the queen quarter cage"), M1 and M2 ("the
  final cage") all assume a cage that the memory does not guarantee. Phase three
  is entered only with "no final cage" (it does not require a cage). F2 and F1
  continue into F1–F4 without checking for a cage. K3 and F1 continue into M1
  without checking for a final cage. When the cage is missing, no instruction
  says what to do.
- Implemented: labelled gap (R-11), seen in F-03, F-07 and F-09. Alternative
  reading: "cannot keep a cage that does not exist → no candidate → next rule".
  That still ends at F4/M2, whose own lookups are undefined, so it is also a gap.

### F-11 — Unsupported playing assumption: termination and length (Note)

- Quote: "Following the rules leads to mate within 50 White moves, whichever
  permitted candidates and Black replies are chosen." And: "whenever you enter a
  phase, one pass through its rules provides a move."
- Not tested beyond small local checks (longest game 20 White moves). Points the
  text does not cover:
  - F4 allows "any square outside the queen quarter cage", including moves away
    from Black's king.
  - M1's smallest distance can equal the current distance (seen in P3, move 7).
  - Phase one can in principle cycle C3 → C1 → C3.
  - ZA1 assumes a mate in one exists.
  - F-04 contradicts "one pass … provides a move" for a hand-set memory.
- These are measurement questions; no claim either way.

### F-12 — Stated results not checked by the player can fail

- "(*) … adds no check for the player" and "Exit state … adds no check for the
  player": F-05 to F-09 break the (*) claims and F-07 breaks phase three's exit
  state, all in hand-set positions. In the games every (*) rule had exactly one
  candidate and every exit state held.

### F-13 — Defined but unused or doubly defined terms

- Quarter cage size and "smaller" are never used. Opposition is never used by a
  rule. Cage lock square has two definitions (Terms 7). The support mating
  square is defined through "the one-line cage" but used via "the final cage"
  (Terms 8). None of these changed a candidate set here.

### Considered and not a finding

- **Arrival / already occupying:**
  - M1 handles "already on the support mating square" explicitly.
  - F1 with the queen already on a lock square of Black's corner would mean the
    final cage already exists, unless our king is inside the block (F-07 type).
- **Goal reached by Black's reply:**
  - Phase two entry is skipped when Black's reply puts the queen at knight
    distance (Games 3 and 4); that is consistent with the text.
  - The K2 → K1 case is F-04.
  - When Black's king is not in check, its reply cannot create or destroy a
    cage: it cannot cross the queen's lines, and our king and queen do not
    move. The only exception is capturing an unprotected queen.
  - After a checking White move, the reply can create a cage. C1, C2, C3 and
    K3 can give check (Game 3, move 1). C2's continuation tests for this
    explicitly.
- **Ties:** C1, K1, K2, F3, F4 and M1 had real ties in the games; all are
  returned.
- **Stalemate:**
  - Inside a queen quarter cage our king (outside the block) can only cover
    squares the queen already covers.
  - The only queen-alone stalemates are a cornered king against the queen a
    knight's move from the corner, which the cage definition excludes.
  - So cage-keeping rules (C1, K1, K2, F3, F4, M1) should not stalemate. This
    is my geometric inference, not a measurement.
  - C2, C3, F1, F2 and K3 do not require a cage. The code flags any stalemate
    they cause; none occurred.

---

## 5. Main wording points (at most three)

1. **"If the queen can reach knight distance … play it" (K1), reached by K2's
   "continue with K1".** I had to resolve this. Chosen reading: K1 needs a queen
   *move* ending at knight distance, so when Black's reply has already put the
   queen at knight distance, only other squares count. Consequence of the other
   reading ("already reached → phase two done"): the method would go on to phase
   three. In F-04 that gives a legal F4 move instead of an instruction gap. The
   text has no step for "already at knight distance", so I implemented the
   literal reading and report the gap.

2. **"(*) When this instruction applies, it allows exactly one move" vs "use the
   first one that supplies a candidate".** I had to resolve this for F1 and F2
   when their condition holds but no move exists (F-06, F-09). Chosen reading:
   the rule supplies no candidate, so the next rule is checked (the selection
   sentence is the only operative text; (*) "adds no check"). Other reading:
   once a (*) rule applies, it is compulsory, so zero moves is an instruction gap
   at that rule. Consequence: in F-06 the fall-through plays F4 and mates;
   the strict reading stops. Both are implemented (`--strict-star`).

3. **"keeping a queen quarter cage with the same corner" / "the queen quarter
   cage" when no cage exists.** I had to resolve this as a gap rather than "no
   candidate" (F-10). Practical consequence of the other reading: F3 would pass
   to F4, which then needs "the queen quarter cage" and is also undefined. Both
   readings stop, but at different rules (F3 vs F4).

Clear for me, listed only for completeness:
- "interior rank": the table decides it.
- "orthogonally inward": unique except for a corner queen.
- "the first phase": document order.
- K3's "There is a one-line cage:": either reading gives the same gap.
