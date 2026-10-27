# reading.md: first reading and implementation of "KRK half-board"

Inputs: `prompt.md` and `instructions.md` only. I have no memory of this project and had no prior
context (see access.md). Code: `krk_method.py`. Local checks: `checks.py`, with its output in `checks_output.txt`.
Example games: `games.md`.

Scope: this stage covers reading, implementation, five example games and checks on individual
positions I chose, plus a small random smoke sample (40 starts × 2 Black policies, all mated, at most
18 White moves). The sample is a coding check, not a measurement. **I make no claim about all positions.**

Notation: files a–h, ranks 1–8. In "rank play" the cage is measured across ranks. The code keeps one
implementation for both directions by swapping the roles of rank and file (u = the cage coordinate,
v = the other coordinate).

---------------------------------------------------------------------------------------------------

## 1. Rule account

### General procedure (applies to all phases)

| Item | Reading | Supporting text |
|---|---|---|
| Phase order | Start at phase zero. Check each phase's entry condition in order and enter the first that holds. Never go back. | "Start with the first phase. Enter a phase if its entry condition holds; otherwise skip it." / "Phases go forward only. Once you leave or skip a phase, never return to it." |
| When entry is checked | Only at the start, and when an instruction says *proceed to* a phase. | "Check a phase's entry condition when starting the method or when told to proceed to that phase. When told to proceed to a phase, enter it only if its entry condition holds; otherwise continue to the next phase and apply the same check." |
| Continuing at a named rule | Go straight to that rule without rechecking entry, then check it and the following rules in order. The first rule that supplies a candidate is used. | "When an instruction names a rule, continue at that rule without rechecking a phase's entry condition. … From there, check the rules in order and use the first one that supplies a candidate." |
| Ties | Every candidate of the selected rule is returned. The player may choose any of them. | "If it supplies several candidates, any may be chosen." |
| (*) | A claim that the rule gives exactly one move in positions reached by the method. I treat it as a claim to test, not a filter. | "(*) When this instruction applies, it allows exactly one move. This describes positions reached by following the method and adds no check for the player." |
| Exit state | A claim about the position, not a check. The code tests it where it can (B1 exit; mate claims). | "**Exit state** describes the position when a phase is left … It adds no check for the player." |

Memory the method requires (`Memory` in the code): the current phase; the step reached in a phase-zero
sequence (Z1.k / Z2.k); the rule to continue at (B1, FR1 or FF1); the pending "proceed to phase two"
after B1; and the chosen direction (rank or file play).

### Phase zero: "check for an early finish"

- **Entry:** "Black's king is in a corner, the kings are in opposition along a bordering edge, and our
  rook stands on the neighbouring rank or file parallel to that edge." Code: the black king is on
  a1/h1/a8/h8. The kings share a rank or file with exactly one square between them. The rook is on the
  line next to and parallel to the shared edge (rank 2/7 or file b/g).
- **Exit state:** "mate."
- **Z1** ("If the kings share a rank"): a fixed three-move sequence, all starred (exactly one move each).
  "Keep our king where it is, and wait for Black's reply after each of the first two moves."
  1. "Move the rook along its file **one rank farther from the rank on which the two kings stand**."
  2. "Move the rook along its rank **one file farther from the black king's file**. If that would leave
     the board, move it one file the other way instead."
  3. "Move the rook along its rank onto the **black king's file**. That is mate."
  - Memory: the step number is read and set. Continuation: the next step, after Black's reply. Step 3
    explicitly ends the game ("That is mate"), so termination there is authorised.
- **Z2** ("If the kings share a file"): the same with rank and file swapped. All starred. Same memory and
  continuation.
- Each step's target is computed from the current position (for example the black king's file at step 2).
  If a step's move is illegal or undefined, the code raises an instruction gap. That never happened in
  testing.

### Phase one: "build a half cage"

- **Entry:** "there is no half cage." **Exit state:** "a half cage."
- **B1 Half cage now** (choice, not starred).
  - Condition: "If the rook can make a half cage by moving to a square that the black king does not attack
    or that our king guards".
  - Candidates: take every legal rook move whose destination is (not next to the black king) OR (next to
    our king), and after which a rank cage and/or a file cage exists. Then: "If only rank cages can be
    made, make the smallest rank cage. If only file cages can be made, make the smallest file cage. If both
    rank and file cages can be made, make either the smallest rank cage or the smallest file cage."
  - Ties: every move reaching the minimum depth for its kind is returned. When both kinds can be made,
    the candidates are the union of the minimum-depth rank-cage moves and the minimum-depth file-cage
    moves (see F8 and F9).
  - Memory set: "proceed to phase two" is pending.
  - Continuation: "Then after any Black move, proceed to phase two." (The entry of phase two is checked
    then. If it fails there is no later phase, and the code raises a gap.)
- **B2 Enter an empty edge line** (choice).
  - Condition: "If the rook is not on an empty edge line and can move to an empty edge line where the
    black king does not attack it".
  - Candidates: "move it to any such square". This is every legal rook move to a square on an edge line
    that has no king on it and that is not next to the black king. Emptiness is judged from the kings' squares.
  - Continuation: "Then after any Black move, continue with B1" (no entry recheck).
- **B3 Go to a corner** (choice).
  - Condition, read from the statement "The rook is not in a corner:" (see F4).
  - Candidates: "move it to a corner where the black king does not attack it". This is every legal rook
    move to a1/h1/a8/h8 that is not next to the black king.
  - Continuation: continue with B1.
- **B4 Go to another corner** (choice).
  - Candidates: "Move the rook to another corner where the black king does not attack it". Read as a
    corner other than the one the rook is in. If the rook is not in a corner, the code raises a gap (F3).
  - Continuation: continue with B1.
- If B1–B4 all supply nothing, the code raises a labelled instruction gap (B4). There is no fallback.

### Phase two: "shrink the half cage and mate"

- **Entry:** "there is a half cage." **Exit state:** "mate."
- **Direction** (chosen once and remembered): "If only a rank cage exists, choose rank play. If only a
  file cage exists, choose file play. If both half cages exist, choose either direction. Keep the chosen
  rank or file play. On the same turn, follow the rank or file instructions below and make a move."
  When both cages exist, the code returns the rank-play candidate and the file-play candidate together,
  each tagged with the direction it would store (F11).
- Every rank rule continues with "Then after any Black move, continue with FR1", apart from an edge mate
  under FR4. All rank rules are starred. The file rules FF1–FF6 are the same with rank and file swapped.
  - **FR1 Tighten** (starred). "If you can tighten the rank cage by moving the rook to a square the black
    king does not attack, do so as far as possible".
    - Candidates: legal rook moves after which a rank cage still exists with a smaller depth, to a square
      not next to the black king. Keep those with the minimum depth. In practice this is the rook's file
      square closest to Black that is not attacked.
    - Unlike B1, there is no exception for squares our king guards.
  - **FR2 Tightening square attacked** (starred).
    - Condition: "If moving the rook one square along its file towards Black would tighten the half cage,
      but that square is attacked". Code: that square is on the board, empty, would leave a smaller rank
      cage, and is next to the black king.
    - Move: "move the rook along its rank to the edge file farthest from the black king's file". That is
      the h-file if the black king is on files a–d, otherwise the a-file.
  - **FR3 Evade rook** (starred).
    - Condition: "The black king attacks the rook (it does not matter whether our own king guards it or
      not)".
    - Move: "the rook goes along its rank to the edge file farthest from the black king's file".
  - **FR4 Check** (starred).
    - Condition: "If the kings stand in opposition". In rank play this means the kings share a file with
      one square between ("In rank play the kings share a file").
    - Move: "move the rook along its file onto the black king's rank to check."
    - "A check on rank 1 or rank 8 is mate." There the code marks termination as authorised and checks
      that the position really is mate.
    - "If the check is on another rank, then after any Black move, continue with FR1."
  - **FR5 King approach** (starred).
    - Condition: "If our king is not on the king approach square". The square is defined only when Black
      is on the rank next to the rook's rank. It is on the next rank on our side, a knight's move from the
      black king: one file towards h if Black is on a–d, one file towards a if Black is on e–h.
    - Move: "move it towards that square", meaning one step along a shared rank or file, otherwise one
      diagonal step "reducing both coordinate differences".
    - The square is recomputed every turn and is not remembered. If it is undefined, or the step is
      illegal, the code raises a gap (F12, F13).
  - **FR6 Wait** (starred). "Move the rook along its rank to the edge file farthest from the black king's
    file. If it is already on that file, move it one square inward instead". "Inward" is read as one
    square along the rank, away from that edge file (F7).

Rules allowing exactly one move (starred): Z1.1–3, Z2.1–3, FR1–FR6 and FF1–FF6.

Rules allowing a choice: B1, B2, B3, B4, and the direction selection when both cages exist.

**(*) test results.** In every position I examined (the five games, `checks.py` and the smoke sample),
each starred rule supplied exactly one move. I found no position where a starred rule supplied zero or
several moves. The only multi-candidate turns in phase two are at entry with both cages present, where
there is one FR candidate and one FF candidate (F11). This is not evidence about all positions.

---------------------------------------------------------------------------------------------------

## 2. Terms

| Term | Status |
|---|---|
| **attack / attacked** (by the black king) | **Undefined.** Used in B1, B2, B3, B4, FR1/FF1, FR2/FF2 and FR3/FF3. Read as geometric adjacency, whatever the protection (F5). FR2 does not name the attacker (F6). |
| **King distance (Chebyshev)** | Defined but never used by any rule (F16). |
| **Available square** | Defined but never used (F16). |
| **Opposition** | Defined twice: generally ("share a rank or file with one square between them") and then "In rank play the kings share a file; in file play they share a rank." I read the second sentence as narrowing the first inside rank or file play. In a cage the kings are on opposite sides of the rook's line, so they cannot share the other kind of line. The readings coincide (F20). Phase zero uses the general sense. |
| **Inward** | Defined as "Away from the specified board edge or edges", but FR6/FF6 never name the edge explicitly (F7). |
| **Bordering edge** | "An edge rank or file meeting at Black's corner". It depends on "Black's corner", which exists only when the black king is in a corner. It is used only in phase zero, where that holds. |
| **Half cage / rank cage / file cage, "one side"** | The definition has no safety condition (the rook may be attacked and unprotected). "On one side" is read as strictly on one side: a king standing on the rook's line is on neither side (F21). |
| **Depth / smallest / tightening** | Depth counts every line on Black's side up to the board edge, not the distance to the black king. "Smallest" is applied within each kind in B1 (F8). |
| **Make a half cage** (B1) | Not defined when a half cage already exists (F1). |
| **Empty edge line** | Defined from kings only. The rook's presence does not matter. |
| **Corner** | Undefined, ordinary meaning: a1, h1, a8, h8. |
| **King approach square** | Defined only conditionally ("defined only when …"). FR5 needs it unconditionally (F12). |
| **Moving our king towards a square** | Defined, but silent on legality (F13). |
| **"towards Black"** (FR2) | Read as towards the black king's side of the rook's line. |

---------------------------------------------------------------------------------------------------

## 3. Inferences relied on by the implementation

| # | Inference | Kind | Resolved? |
|---|---|---|---|
| I1 | "The black king attacks X" = X is next to the black king (king distance 1), whether or not X is protected. | Method choice, supported by B1's contrast "does not attack **or** that our king guards" (the second clause would be pointless if guarded squares could not be "attacked"). | Chosen. The alternative is recorded in F5. |
| I2 | FR2/FF2 "that square is attacked" = attacked by the black king. | Ordinary chess: the black king is Black's only piece. | Yes. |
| I3 | Legality, check, mate and stalemate come from python-chess. That includes squares behind a checked king staying attacked along the rook's line. | Ordinary chess mechanics. | Yes. |
| I4 | "One side of the rook's rank" means strictly; a king on the line is on no side. | Ordinary geometry. | Yes. |
| I5 | A B1 candidate is any legal rook move after which a cage exists, even if a cage existed before. | Method choice (F1). | Unresolved; implemented this reading. |
| I6 | B1 "smallest" is the minimum within each kind; with both kinds, the union of both minimum sets. A move making both cages counts in both pools. | Literal wording (F8, F9). | Implemented. |
| I7 | B3's "The rook is not in a corner:" is a condition. If the rook is in a corner, go on to B4. | Method choice; same candidate set either way (F4). | Implemented. |
| I8 | B4 "another corner" = a corner other than the rook's present corner. If the rook is not in a corner: labelled gap, no move. | Method choice (F3). | Gap raised. |
| I9 | FR6 "one square inward" = one square along its rank, away from the edge file just named. | Contextual reading (F7). | Implemented. |
| I10 | FR1 "as far as possible" = the minimum resulting depth among the qualifying squares. | Literal. | Yes. |
| I11 | "Edge file farthest from the black king's file" is unique: h for files a–d, a for files e–h. | Arithmetic; it matches the split used in the approach-square definition. | Yes. |
| I12 | FR5's step must be a legal king move. If it is not, gap (no substitute step). | Ordinary chess plus "no fallback". | Gap raised if reached (never reached). |
| I13 | The phase-zero sequence steps are computed in the position at that step (the black king's current file or rank). | Literal. | Yes. |
| I14 | When both cages exist at phase-two entry, the code returns candidates for both directions. A gap in either direction stops the game runner (strict). | Method choice about reporting, not about moves. | Yes. |
| I15 | The half-move clock is ignored, as the text assumes it is zero at the start. | Taken from the text. | Yes. |

The code contains **no** filter, fallback or default move. The tie choices in games.md (first in UCI
order, or prefer one direction) are choices among permitted candidates made for the demonstration
games. They are not part of the method. Black's replies come from stated heuristics.

---------------------------------------------------------------------------------------------------

## 4. Findings

**F1. B1 when a half cage already exists (materially different readings; unresolved).**
- Rule: B1, reached through "continue with B1" from B2/B3/B4. The general text says "continue at that rule
  without rechecking a phase's entry condition". So if Black's reply has left a half cage in place (for
  example the black king stepping off a checking rook's line onto the far side from our king), phase one
  continues at B1.
- B1 says "If the rook can make a half cage by moving to a square …". It is undefined whether keeping or
  replacing an existing cage counts as "making" one.
- Reading A (implemented): any rook move after which a cage exists. Demonstration (constructed position,
  memory `phase=one continue_at=B1`): FEN `8/8/8/4k3/R7/8/4K3/8 w - - 0 1`. B1 then offers Rb4, Rc4, Rg4
  and Rh4, four tied moves that keep depth 4 (a5 is not a cage; d4–f4 are attacked). Phase two would
  instead play Kd3 (FR5) here.
- Reading B: B1 does not apply, because a cage already exists. Play drops to B2–B4, which may move the
  rook off its cage line.
- Reading C: the method should silently go to phase two. That is not allowed: "proceed" appears only in
  B1's continuation.
- Reachability: I did not see this situation in any game or in a quick look through ~300 random starts.
  It may be unreachable. Unverified.

**F2. RED (potential): B1 can stalemate, so "Then after any Black move, proceed to phase two" cannot occur.**
- B1 checks only that the rook is safe. Nothing guards against stalemate.
- Example 1: memory `phase=one continue_at=B1`, FEN `k1K5/7R/8/8/8/8/8/8 w - - 0 1`. The only B1
  candidate is Rh7–b7 ("smallest file cage, depth 1"; b7 is attacked but guarded). Line: 1.Rb7 and Black
  has no legal move: **stalemate**.
- Example 2: memory `continue_at=B1`, FEN `k7/8/K7/8/8/8/8/1R6 w - - 0 1`. The only B1 candidate is Rb7
  ("smallest rank cage, depth 1"), and 1.Rb7 is **stalemate**.
- The instruction quoted is "Then after any Black move, proceed to phase two". Neither the continuation
  nor phase one's "Exit state: a half cage" (after Black's reply) can be fulfilled. Chess result: a draw,
  not a win.
- At the method's start both positions meet the phase-zero entry condition, and phase zero mates in 3
  (games.md G1; `checks.py`). So the risk exists only if phase one reaches such a position under
  "continue with B1".
- My local reasoning suggests it cannot happen: our king never moves in phase one, and the rook would
  have to reach rank 7 or the b-file with check by moves that B2–B4 do not offer. That reasoning is
  **not verified**. Status: unresolved potential red finding, to be settled by measurement.

**F3. B4 "another corner" has no referent when the rook is not in a corner; phase one may give no move.**
- B4 is reached when B3 supplies nothing. That happens either because the rook is in a corner (B3's
  condition fails) or because no safe corner is reachable.
- In the second case "another corner" has no referent. Read as "any corner", it gives the same empty set
  as B3. Either way no candidate, and no rule follows B4.
- The Note claims "whenever you enter a phase, one pass through its rules provides a move", but there is
  no instruction for this case. The code raises `InstructionGap("B4", …)`.
- The same applies if the rook is in a corner and neither other corner is safely reachable.
- Not encountered in testing. My informal reasoning is that an interior rook with no cage always has a
  B2 move, but that is unverified.

**F4. B3 condition phrased as an assertion.**
- "**B3 Go to a corner.** The rook is not in a corner: move it …". This can be read as a condition (my
  reading) or as an assertion about positions reached.
- Under the assertion reading, a rook in a corner reaching B3 would "move it to a corner", which is the
  same set as B4's. The candidates are identical; only the rule label differs. Listed for completeness.

**F5. "Attack" is undefined.** Reading I1 (adjacency, whatever the protection) is implemented.
- Alternative: a chess sense in which the black king does not "attack" a square our king protects
  (because it cannot capture there).
- Under that alternative, FR1/FF1 would allow tightening onto squares next to the black king that our
  king protects. FR2's condition would change, and B2–B4 would allow guarded squares. The candidates
  differ materially.
- B1's explicit "or that our king guards" supports the adjacency reading. I treat it as resolved but
  record it because the term is used in eight rules without definition.

**F6. FR2/FF2 "that square is attacked" names no attacker.** Only the black king can attack, so this has
no practical effect.

**F7. "Inward" in FR6/FF6.**
- The definition needs "the specified board edge or edges"; the rule names none explicitly.
- Read as away from the edge file just named, moving along the rank (consistent with "Move the rook along
  its rank"). Moving along the file towards the centre would change the cage's depth and could put the
  rook on the black king's side. That reading seems not intended, and is listed for completeness.
- In phase two the rook is never on an edge rank in rank play, so a corner ("edges") does not arise.

**F8. B1 compares cages only within each kind.**
- "make either the smallest rank cage or the smallest file cage". With both kinds available, a smaller
  file cage does not exclude a larger smallest-rank cage.
- games.md G5 move 1, FEN `R7/8/8/8/3k4/8/8/7K w - - 0 1`: the candidates are Ra3 (rank cage, depth 5)
  and Re8 (file cage, depth 4). Both are permitted; the demonstration game played Ra3.
- The definition "A smaller half cage has a smaller depth" might suggest one overall minimum (Re8 only).
  I implemented the literal per-kind wording.

**F9. Moves that make both cages at once.** B1's three-way split ("only rank", "only file", "both") does
not say how to classify a destination that produces a rank cage and a file cage at the same time. I count
it in both pools. It can then be chosen if it is minimal in either.

**F10. B1's kind of cage is not carried forward.** After B1, phase two picks its direction afresh. If both
cages exist, it may choose the direction other than the cage B1 just made. This is literal, and is
recorded because a reader might expect the B1 choice to fix the direction.

**F11. Direction tie at phase-two entry, and (*).**
- When both cages exist the first phase-two turn has two candidates from different starred rules, for
  example FEN `8/8/5k2/8/3R4/8/1K6/8 w - - 0 1`: Rd5 (FR1, rank play) and Re4 (FF1, file play).
- Each starred rule still allows one move, so the (*) claim per rule is not contradicted. But the turn is
  not single-move, and the chosen direction must be remembered.

**F12. FR5/FF5 can refer to an undefined square.**
- The king approach square is "defined only when Black is on the rank immediately next to the rook's
  rank". FR5 has no such guard.
- By my reasoning FR1 or FR2 always applies first when the black king is two or more ranks from the rook's
  line, so FR5 should never meet an undefined square. Unverified. The code raises `InstructionGap("FR5")`
  if it happens; it never did.

**F13. "Moving our king towards a square" does not address illegal steps.** No substitute step is given.
In phase two the step stays on our side, at least two lines from the black king, so it should be legal.
The code raises a gap if not; it was never triggered.

**F14. Untested claims in the Note.**
- The text claims "whenever you enter a phase, one pass through its rules provides a move" and "Following
  the rules leads to mate within 50 White moves, whichever permitted candidates and Black replies are
  chosen". Neither is tested in this stage.
- Under the 50-move rule a mate on White's 50th move comes before a draw claim if the clock starts at 0.
  The text assumes that ("We assume that the half-move clock is zero"). Positions with a nonzero clock are
  outside the stated method.
- In the games and smoke sample the longest game was 19 White moves (G5), with Black using weak heuristics.

**F15. Phase zero details.**
- (a) "in opposition along a bordering edge" is redundant: with the black king in a corner, any opposition
  is along an edge meeting at that corner. Clear.
- (b) Z1.2 / Z2.2 "one file farther from the black king's file" is undefined if the rook is on that file.
  I could not construct this; the code raises a gap.
- (c) The sequence assumes Black's replies are as expected ("wait for Black's reply"). In every case I
  tried (rook on b1/b7/c-file/g2, both corners) Black's replies were forced, and none of steps 1–2 ended
  the game. There is no instruction if Black's reply differs. That appears impossible, but is unverified.
- (d) "Keep our king where it is" is consistent with the rules: no step moves the king.

**F16. Unused definitions.** "King distance" and "Available square" are defined but not used by any rule.
They add reading load without effect.

**F17. Different safety standards across rules (literal).**
- B1 accepts a square that is "not attacked or guarded". B2, B3, B4 and FR1 accept only "not attacked".
  FR2, FR3 and FR6 have no safety test (their destinations are far from the king anyway).
- The cage definition itself allows an attacked, unprotected rook. Such starts go straight to phase two,
  where FR3 moves the rook.
- I implemented each rule as written and did not harmonise them.

**F18. Approach square moves with Black and is not remembered.**
- The text demands no memory, so this is not a gap.
- games.md G4 moves 6–11: Black shuttles a8/b8, and the target alternates b6/c6 while our king walks from
  e1. Following the "towards" rule against a moving target still reached the square there. In general
  this is untested.

**F19. RED audit of continuations ("then after any Black move …").**
- Over the five games, `checks.py` and the smoke sample, no White move ended the game under a rule whose
  continuation requires a Black move.
- All mates came from Z1.3/Z2.3 ("That is mate") or FR4/FF4 on an edge line ("A check on rank 1 or
  rank 8 is mate"). Both explicitly authorise termination, and both were verified as mate.
- FR4/FF4 checks on non-edge lines always left Black a reply.
- The one red risk found is F2 (B1 stalemate), whose reachability is unresolved.
- **Full instruction compliance is not declared while F1–F3 and F12 remain unresolved.**

**F20. Opposition: two sentences.** See Terms. Within a cage they cannot conflict. Clear.

**F21. King standing on the rook's line.** "When the black king is on one side of the rook's rank and our
king is on the other" is read strictly. A king on the rook's line makes no cage of that kind (needed, for
example, in G2, where our king blocks the a-file). Ordinary geometry; clear.

**F22. Phase-two entry from B1 is never undefined in the games.** After B1 and any Black reply a half cage
existed every time (the code checks phase one's exit state). The "proceed to phase two but no half cage"
gap was never raised.

---------------------------------------------------------------------------------------------------

## 5. Main wording points (at most three)

1. **"continue at that rule without rechecking a phase's entry condition" together with B1's "If the rook
   can make a half cage"** (F1).
   - This is an uncertainty I actually had to resolve in code. I chose "any move after which a cage exists".
   - With the other reading (B1 inapplicable when a cage exists), play would fall to B2–B4. These could
     move the rook off a working cage and delay or prevent phase two.
   - I did not observe the situation in play, so its practical weight is unknown until measurement.

2. **"a square that the black king does not attack"** (FR1/FF1, B2–B4; F5).
   - I had to choose a meaning for "attack". I chose geometric adjacency, because B1's "does not attack or
     that our king guards" separates the two ideas.
   - Under a protection-aware reading, FR1 would tighten onto squares next to the black king that our king
     covers, and B2–B4 would accept more squares. Move sequences would change, though probably not
     soundness.
   - I consider this point resolved by the B1 contrast, with moderate confidence.

3. **"make either the smallest rank cage or the smallest file cage"** (B1; F8).
   - I had to decide whether "smallest" is per kind or overall. I chose per kind (literal).
   - Under the overall reading, G5's Ra3 (depth 5) would be excluded in favour of Re8 (depth 4), and the
     candidate sets shrink.
   - This is a real ambiguity, because "A smaller half cage has a smaller depth" compares across kinds.

Points that were **clear**: the order of FR1→FR6; FR4's mate claim; the king-approach square formula;
"edge file farthest from the black king's file" (always unique); and "inward" in FR6 (contextually
clear; listed only for completeness as F7).
