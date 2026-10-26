# First reading: KRK quarter-board

Inputs: `prompt.md`, `instructions.md` only. **Disclosure:** I have no memory of this
project, its author, earlier versions, reviews or implementations; nothing project-specific
was loaded into this context apart from the two files. I can't certify isolation beyond
that statement (see `access.md`).

Implementation: `/work/src/krk_method.py` (method), `krk_play.py` (games),
`krk_probe.py` (candidates in one position), `make_games.py` (regenerates `games.md`).
Commands are in `/work/src/README.md`. Scope was kept to the five games and individual
positions I chose. **I make no claim about success over all positions.**

Throughout, "(*)" means the instructions mark the rule as "When this instruction
applies, it allows exactly one move". I treat that as a claim to test, not as a selection
rule. The code returns every move the wording allows.

---

## 1. Rule account

### General procedure (applies to every phase)

| Item | Reading | Supporting text |
|---|---|---|
| Start | Begin at phase zero (first in document order). | "Start with the first phase. Enter a phase if its entry condition holds; otherwise skip it." |
| Direction | Phases are never re-entered. | "Phases go forward only. Once you leave or skip a phase, never return to it." |
| "proceed to phase k" | Check phase k's entry; if false, try k+1, and so on. Memory: none beyond the phase pointer. | "When told to proceed to a phase, enter it only if its entry condition holds; otherwise continue to the next phase and apply the same check." |
| "continue with X" | Go to rule X without any entry check; try X, then the later rules of that phase in order; use the first that supplies a candidate. | "When an instruction names a rule, continue at that rule without rechecking a phase's entry condition. ... From there, check the rules in order and use the first one that supplies a candidate." |
| Ties | Any candidate of the selected rule may be played. The code returns all of them. | "If it supplies several candidates, any may be chosen." |
| No rule supplies | No instruction. The code raises an instruction gap. | "The instructions are designed so that, whenever you enter a phase, one pass through its rules provides a move." (a design claim, not a rule) |
| (*) | Claim to test; no extra check. | "(*) When this instruction applies, it allows exactly one move. This describes positions reached by following the method and adds no check for the player." |
| Exit state | Descriptive only; not used to choose moves. | "**Exit state** describes the position when a phase is left ... It adds no check for the player." |

Every rule ever named in a continuation (C1, B1, R1, FR1/FF1, MR1/MF1) is the first rule of
its phase. So "from the named rule onward" and "from the top of the phase" give the same
result. "play MR1" (in MR2) is implemented as "only MR1"; see Inferences I7.

### Phase zero: check for an early finish
- **Entry** (checked only at the start, since phases never return): "Black's king is in a
  corner and our king is at king distance two from it; or Black's king is one square from
  a corner along an edge, and our king is either in opposition two squares inward from that
  edge or two diagonal steps inward from that corner." Example for the a1 corner: bk a1 with
  wk on any square at distance 2 (a3, b3, c3, c2, c1); bk b1 with wk b3 or c3; bk a2 with wk
  c2 or c3. The rook's position is not part of the condition.
- **Z1** "Perform the mating task." Candidates: see *Mating task*. Choice: yes, often many
  moves (17 in G5). Memory: mating-task budget. Result: "Exit state: mate."

### Phase one: connect king and rook
- **Entry:** "our king and rook are not connected" ("Connected. Our king and rook stand next
  to each other, including diagonally.")
- **C1** Condition: "Black's king is in a corner and our king is in opposition along either
  bordering edge, with one square between the kings". Action: "perform the mating task".
  Choice (task candidates). No (*).
- **C2** Candidates: every legal rook move to a square next to our king after which a rook
  quarter cage exists ("If the rook can move to a square guarded by our king, building a
  rook quarter cage, do so"). Choice allowed. Continuation: "Then after any Black move,
  proceed to phase three."
- **C3** Candidates: every legal rook move to a square next to our king. Choice. Continuation:
  "proceed to phase two."
- **C4** Candidates: every legal rook move to a square whose file is within one of our king's
  file, or whose rank is within one of our king's rank, and which is not adjacent to Black's
  king ("Move the rook to our king's file or an adjacent file, or to our king's rank or an
  adjacent rank, to a square not attacked by the black king"). Choice (five in G3). Checks
  are allowed. Continuation: "Then after any Black move, continue with C1."
- Note: our king never moves in C2–C4.

### Phase two: build the rook quarter cage
- **Entry:** "there is no rook quarter cage."
- **B1** As C1.
- **B2** As C2 ("which builds a rook quarter cage"). Choice. → phase three.
- **B3** Candidates: every legal king move to a square next to the rook after which a rook
  quarter cage exists ("If our king can move to a square where it guards the rook and creates
  a rook quarter cage, play it"). Choice. → phase three.
- **B4** Candidates: the rook moves one square perpendicular to the line it shares with our
  king ("Move the rook one square perpendicular to the rank or file it shares with our
  king"). Up to two moves (two in G2). Continuation, evaluated after Black's reply: "if there
  is a rook quarter cage, proceed to phase three. Otherwise, continue with B1." Memory: this
  pending conditional. **Undefined when rook and king share no line** (Finding F1).

### Phase three: reduce the rook quarter cage to one line
- **Entry:** "there is no one-line cage" (true also when there is no cage at all; see F12).
- **R1 (*)** Candidates: among legal rook moves to squares next to our king that create "a
  smaller rook quarter cage with the same corner", those giving the smallest cage ("play the
  move creating the smallest such rook quarter cage"). Ties are possible in the wording;
  I found none, and argue in F9 that the geometry rules them out. Continuation depends on
  the position after White's move: "Then if after White's move there is a one-rank cage or a
  one-file cage, after any Black move, proceed to phase four. Otherwise, after any Black move,
  continue with R1."
- **R2** (no (*) on the header; (*) on each step). Condition: "If our king can move to a rook
  shrink target". Step 1 candidates: king moves onto a shrink target. Memory set: the cage
  corner, because after step 1 our king stands inside the old block, so no cage exists to
  read it from. Also the pending step 2. Step 2 (next White turn, unconditionally): "move the
  rook to a square guarded by our king that re-establishes the rook quarter cage with the
  same corner". Continuation after step 2: one-line → phase four after Black's reply,
  otherwise R1.
- **R3 (*)** Condition: our king is at distance one from a shrink target that it cannot step
  onto "because Black attacks it". Candidates: king moves "keeping the rook guarded and
  staying at king distance one from that same rook shrink target". → R1.
- **R4** Candidates: orthogonal king moves to squares next to the rook. Choice (two in G1 at
  many moves). → R1.

### Phase four: build the target cage
- **Entry:** "there is no target cage". Finishing squares are fixed here: "Once king and rook
  are connected and the rook quarter cage is one line, determine the target corner and the
  final rook and king targets. These stay fixed while building the target cage." Memory:
  family (one-rank/one-file), target corner, final rook target (FRT), final king target (FKT).
- Family: "For a one-rank cage, follow FR1–FR5." / "For a one-file cage, follow FF1–FF5." FF
  is FR with ranks and files exchanged. Below, FR is described.
- **FR1 (*)** The rook moves along its rank onto the FRT, which must be guarded by our king,
  keeping a one-line cage with the same corner. → FR1. If the rook already stands on the FRT,
  FR1 cannot apply ("move ... onto"), and play falls through to FR3.
- **FR2 (*)** If the rook is not on the FRT: rook moves along its rank towards Black's king,
  to guarded squares "before the final rook target", keeping the cage; take the one nearest
  the FRT. → FR1.
- **FR3 (*)** Rook on the FRT and king can move onto the FKT → king to FKT; "continue with MR1".
- **FR4 (*)** "If the kings share a file with one square between them, move our king onto the
  rook's file, guarding the rook" → FR1. (Shown in G4 move 1: Kd3–e3.)
- **FR5 (*)** Among king moves to squares guarding the rook and outside the cage, the one(s)
  nearest the FKT by king distance. → FR1.

### Phase five: mate
- **Entry:** "there is the target cage" ("Our rook and king are on their final targets.
  Black's king is confined to two neighbouring edge squares, one of them the target corner.")
- **MR1 (*)** "The black king is in the target corner: move the rook along its file onto the
  black king's edge rank. That is mate." Verified as mate wherever it was played.
- **MR2 (*)** "The black king is on the other square of the target cage: move the rook one
  square along its file away from the edge - Then after any Black move, play MR1."
- MF1/MF2: the same with ranks and files exchanged.

### Mating task (delegated by Z1, C1, B1)
"Find a forced mate in at most three White moves and play it through to checkmate. The limit
applies to the whole task. Once started, complete it instead of continuing with another
rule or phase." Implemented with my own search
(`forced_mate_within`/`mating_task_moves`). Candidates are **every** legal move after which
White can still force mate within the remaining budget. Memory: the remaining budget (3,
then 2, then 1). If no such move exists, an instruction gap is raised.

### Which rules allow exactly one move
- Marked (*): R1, R2 step 1, R2 step 2, R3, FR1–FR5, FF1–FF5, MR1, MR2, MF1, MF2.
- Unmarked, and in fact allow a choice: Z1/C1/B1 via the mating task, C2, C3, C4, B2, B3, B4,
  R4.
- In every position I reached or probed, each (*) rule gave exactly one move whenever it
  applied. I found no position where a (*) rule gave several moves, or where its condition
  held but it gave none. This is not exhaustive; see F9 for the geometric argument and its
  limits.

---

## 2. Terms

| Term | Status |
|---|---|
| **Available square** | Defined but **never used** in any rule. |
| **Empty edge line** | Defined but **never used**. |
| **Bordering edge** | Used only in C1/B1. Clear. |
| **Opposition** | Defined geometrically ("share a rank or file with one square between them") with no side-to-move element. This differs from the chess term. I used the definition. |
| **interior** (rank/file of a cage) | "One-line cage" counts the block's ranks/files other than the rook's ("The rook's rank and file are not counted"). The same word appears in **Inward** with a different meaning ("towards the board's interior"). Two senses of one word; no practical clash found. |
| **Square guarded by our king** | Defined only as adjacency. It does not depend on legality or on Black's king, so a "guarded" square may also be attacked by Black's king. |
| **attacked by the black king** (C4), "**Black attacks it**" (R3) | Not defined. Read as "adjacent to Black's king" (ordinary chess). |
| **building / creates / re-establishes** a rook quarter cage (C2, B2, B3, R2) | Not defined. Read as "a rook quarter cage exists after the move" (I3). |
| **retaining the one-line cage** (FR1/FR2) | Not defined. Read as: after the move a one-line cage exists with the same corner. |
| **towards Black / Black's side / towards Black's rank/file** | "Black" means Black's king. Clear. |
| **confined rank or file** (target corner) | Not defined. Read as the cage's single interior line, i.e. Black's edge line. |
| **confined to two neighbouring edge squares** (target cage) | Not defined. Read as "standing on one of the two squares" (I6). |
| **before the final rook target** (FR2/FF2) | Not defined. Read as strictly between the rook and the FRT, on the side towards Black's king. |
| **the rank or file it shares with our king** (B4) | Undefined when no line is shared, which is always the case after a B4 move (F1). |
| **the mating task / forced mate** | A search task, not a rule. Scope of "find" not defined (F2). |
| **"first phase"** | Phase zero is first in document order, but phase *one* is named "one". Read as phase zero (I1). |
| **target cage** vs "**target cage**" in phase names | Used consistently. |
| **Plan of play** | Lists three stages; the method has six phases (zero to five). Informal summary only. |

---

## 3. Inferences my implementation relies on

| # | Inference | Kind |
|---|---|---|
| I1 | "Start with the first phase" = phase zero. Phase zero can only be entered at the start. | method reading (mildly uncertain; see main wording points) |
| I2 | "Can move" / "move" = a legal move (python-chess). | ordinary chess mechanics |
| I3 | "building/creates/re-establishes a cage" = a cage exists in the position after the move. It need not be new, and there need not have been no cage before. | method reading |
| I4 | The rook quarter cage is unique when it exists: Black's king, being off the rook's lines, lies in exactly one quadrant. The code asserts this. | geometry, follows from definition |
| I5 | R2's corner is remembered between step 1 and step 2, since the old cage disappears while our king stands inside the old block. Step 2 is played unconditionally: no re-check of R1, and no fallback. | method reading; memory the text implies but does not name |
| I6 | Target cage = rook on FRT, king on FKT, Black's king on the target corner or on its edge neighbour along the confined line. I do not compute Black's mobility. | method reading; in every observed target cage the two readings coincided |
| I7 | "play MR1" (MR2) = only MR1 is consulted. If MR1 supplies nothing, the code raises a gap instead of trying MR2. | method reading; no case arose |
| I8 | Finishing squares are computed when phase four or five entry is first evaluated (or on "proceed to phase four" after R1/R2). They then stay fixed through phase five. | method reading ("These stay fixed while building the target cage") |
| I9 | A rule whose condition holds but which has no legal move "supplies no candidate", and the next rule is tried (relevant to FR4/FF4). | method reading backed by "use the first one that supplies a candidate" |
| I10 | Mating task: every move that keeps a forced mate within the remaining budget is a candidate, not only the fastest. Moves that stalemate or lose the rook are excluded by "forced mate". | method reading (F2) |
| I11 | "Black attacks it" in R3 = adjacent to Black's king; the condition is checked per shrink target. Candidates for the two targets are pooled. | method reading |
| I12 | The direction "towards the black king" in FR2/FF2 uses the coordinate along the rook's line. | method reading |
| I13 | Phase three entry is true when there is no cage at all. R1–R4 then raise a gap ("the rook quarter cage" undefined). | literal reading |

The code has **no** stalemate filter, safety filter, default move or fallback. Every
"no candidate" outcome either moves on to the next rule, as the text requires, or raises
`InstructionGap` naming the rule.

---

## 4. Findings

Format: FEN, required memory, selecting rule, quotation, line/outcome. "Constructed" means
the position was set up by hand with the given memory. I did **not** establish whether
following the method can reach it.

**RED (instruction/continuation mismatch): none observed.** In the five games and all
probes, no rule with a continuation "after any Black move" ended the game with its White
move. MR1's "That is mate" held each time. No rule excludes stalemate, though, and F5 shows a
constructed position where a C2 candidate stalemates. If that state is reachable, it would
be a red finding. **I can't declare full instruction compliance**: F1–F5 and F12 remain
unresolved.

**F1 — B4 lookup undefined after its own move (instruction gap risk).**
"Move the rook one square perpendicular to the rank or file it shares with our king".
In phase two our king and rook are connected. If they share a line, they are orthogonally
adjacent, and the B4 move leaves them **diagonally** adjacent, sharing no line. The
continuation "Otherwise, continue with B1" then relies on B2 or B3 supplying a move. If
neither does, B4 has no referent. The code raises `InstructionGap('B4', ...)`.
Example of B4 being played: `8/8/8/8/1k2KR2/8/8/8 w - - 0 1` (no memory, start) → B4
candidates Rf3, Rf5. After Rf5 and any Black reply, the code found that B2 (Rd5) supplies a
move, so no gap occurred. I hand-checked central diagonal configurations (K e4, R f5) and an
edge one (K e1, R f2), and B2 always applied. I found no actual gap position; the lookup is
still undefined by the wording.

**F2 — The mating task is an unbounded search delegated to the player.**
"Find a forced mate in at most three White moves and play it through to checkmate."
(a) The wording does not say whether every move inside some forced mate of ≤3 is allowed,
or only a move of the shortest mate. I implemented the former (I10). In G5 that is 17 first
moves, including Rh8 which is not mate-in-1, while a mate-in-2 or mate-in-3 line exists.
(b) There is no instruction for when no mate in ≤3 exists. The code raises a gap; in every
Z1/C1 position I probed, a mate existed.
(c) Phase zero's entry ignores the rook (it may be attacked, or far away). Its stated result
"Exit state: mate" therefore depends on the search succeeding. Not refuted in my checks.
(d) Stalemate avoidance comes only from "forced mate". In G3 position
`8/8/8/8/8/8/7R/k1K5 w - - 2 2` (memory: continue with C1), the natural tempo moves Rg2 and
Rf2 are **stalemate**; they are correctly not candidates.

**F3 — A cage that is both one-rank and one-file (instruction gap).**
"For a one-rank cage, follow FR1–FR5." / "For a one-file cage, follow FF1–FF5." A cage with
the rook diagonally next to the corner (e.g. R b2, bk a1) is both. The two final rook
targets differ (c2 vs b3). Constructed: `8/8/8/8/8/2K5/1R6/k7 w - - 0 1` with phase-four
memory → `InstructionGap`: both families apply. As a start position this FEN is phase zero.
In every such cage with a guarded rook, Black to move is stalemated. So this shape arises
mainly as F5's stalemate, and the gap itself is probably unreachable. Not established.

**F4 — R2 step 2 has no fallback.**
"2. After Black's reply, move the rook to a square guarded by our king that re-establishes
the rook quarter cage with the same corner. *" The manoeuvre is committed after step 1,
and the text gives no instruction if Black's reply makes step 2 impossible. Required memory:
the corner (I5). The code raises `InstructionGap('R2 step 2')`. I tried by hand to make
Black's king step onto the needed line after step 1 (e.g. K e4→d3 with R d4, corner a1). In
every case I tried, R1 would have applied earlier or the escape square was covered. Not
observed. R2 step 2 occurred twice in the games (G2 moves 5 and 8), each time with exactly
one candidate. (In a trial game not kept in `games.md`, start `8/8/8/8/4k3/8/8/K6R w`,
it also occurred once with one candidate.)

**F5 — No rule guards against stalemate (exposure; reachability unknown).**
Constructed: `k7/7R/1K6/8/8/8/8/8 w - - 0 1`, memory "continue with C1" (phase one; as a
start position it is phase zero). Rule **C2**: "If the rook can move to a square guarded by
our king, building a rook quarter cage, do so - Then after any Black move, proceed to phase
three." Candidates: **Rb7 (stalemate)** and Rc7. After Rb7 Black has no move, so "after any
Black move, proceed to phase three" cannot happen, and the game is drawn. I argued, but did
not verify by search, that phase one cannot bring Black's king to a8 with White's king on
b6 and the rook able to reach b7. Our king does not move in phase one, Black can enter a8
only from b8, and with Black's king on b8, C2/C3 rather than C4 apply. This needs
measurement.

**F6 — (*) claims.** No position found where a (*) rule gave several moves. FR4/FF4 can
hold as a condition ("If the kings share a file...") while giving no move, when our king is
not on a file next to the rook's file. With our king next to the rook and outside the cage,
I argue this cannot happen; not proven. The code treats it as "supplies no candidate" (I9).

**F7 — Already occupying a target.** FR1/FF1 ("move ... onto the final rook target") and
FR3/FF3 ("our king can move onto the final king target") do not apply when the piece is
already there. Rook already on the FRT: falls through to FR3; correct play (G4 move 6).
King already on the FKT with the rook not on the FRT: the target cage would then be reached
by an FR1 move, whose continuation "continue with FR1" does not check for the target cage.
FR4 could then move our king **off** the FKT (e.g. K b3, bk b1 share a file). I argue this
is unreachable: our king is next to the rook in phase four, and the only rank-2 square next
to b3 outside the cage is c2 itself. Not observed.

**F8 — Goal reached by Black's reply.** Handled where the text provides for it: B4's
conditional, and phase-entry checks after "proceed to". After C4 ("continue with C1") a
cage may arise from Black's reply. This is not consulted directly, but C2 then usually
applies. No inconsistency observed. The target cage and the one-line property cannot be
created by Black's reply alone (they depend on White's pieces).

**F9 — Why R1, R2, R3, FR5 gave one move (argument, not proof).** R1: two different
shrinking rook moves would need our king next to a square on the rook's file and one on its
rank, both inside the block, which is impossible from outside the block. R2 step 1: from
outside the block our king is at distance 1 from at most one shrink target. R3: the two
common neighbours of the rook and a shrink target outside the block give one move. FR5:
along the rook's line, king distances to the FKT strictly order the reachable squares.
Board-edge cases not fully checked.

**F10 — Phase-one C4 may give check and may leave the rook where Black's reply attacks it**
(e.g. G3: Rh2+). The text does not forbid this. Next turn C2/C3 move the rook. Not a defect
found, just noted.

**F11 — Defined-but-unused terms** ("Available square", "Empty edge line"). The plan of play
(3 steps) does not match the six phases.

**F12 — Entry conditions don't guarantee preconditions.** Phase three's entry "there is no
one-line cage" also holds without any cage. Phase four's entry "there is no target cage"
holds even if the finishing squares cannot be determined (not connected / no one-line
cage). The code raises a gap in either case. By my reasoning, neither is reachable via the
phase order, because phase one and phase two must be skipped or completed first. Not
observed.

**F13 — "50 White moves" note** (claim). Not measured at this stage. Observed game lengths:
24, 16, 4, 8, 3 White moves with my Black heuristic. These show nothing about worst cases.

---

## 5. Main wording points (at most three)

1. **"Find a forced mate in at most three White moves and play it through to checkmate."**
   — *Uncertainty I actually had to resolve.* Chosen reading: any move that keeps a forced
   mate within the remaining budget is allowed; budget 3 → 2 → 1 is remembered. Other
   reading: only moves of a shortest mate, or a single specific line. Practical consequence:
   the candidate set at a Z1/C1/B1 position changes from many moves (17 in G5, 8 in G3) to a
   few, and the "50 White moves" bound changes by up to two moves. Either way, the player
   must solve a 5-ply search the instructions do not teach, and nothing covers the case of
   no mate in three.

2. **"Move the rook one square perpendicular to the rank or file it shares with our king"
   (B4)** — *Real uncertainty, unresolved.* Chosen reading: literal. When no line is shared,
   the code reports an instruction gap. Other readings ("the line through king and rook",
   "either line") would invent a move. Practical consequence: after any B4 move the rook is
   diagonal to the king. A second B4 in a row is therefore always undefined, so the method
   depends on B2/B3 applying on the next pass. In my local checks they did.

3. **"perform this two-move manoeuvre ... 2. After Black's reply, move the rook ... that
   re-establishes the rook quarter cage with the same corner"** — *Resolved, with
   moderate confidence.* Chosen reading: step 2 is committed after step 1 (no re-check of
   R1, no fallback). The "same corner" is remembered because the cage does not exist while
   our king stands inside the old block. Other reading: after Black's reply, restart at R1.
   R1 cannot apply there anyway, since no cage exists, so that reading leads to the same
   move or to an undefined reference. Practical consequence: the player must carry the
   corner in memory across one move. A failing step 2 is an instruction gap, not a fallback.

Clear points, not counted above: "Start with the first phase" is read as phase zero (the
only reading under which phase zero can ever be used); "(*)" and "Exit state" are explicitly
non-operative; "continue with" vs "proceed to" are defined precisely.
