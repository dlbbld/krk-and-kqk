# KRK half-board: first reading

**Main selector:** `selector.py` (main reading).
**Second reading:** `selector-approachgap.py`. It differs only at 2.R6/2.F6 when
the king approach square is undefined (see F2).
**Other alternative:** the module flag `STRICT_GUARANTEE` in `selector.py`
covers one more reading. No separate file exists for it (see F3).

**Disclosure.** I have no memory of this project, its rules or any earlier
implementation. This is a first reading of the three supplied files. I cannot
certify isolation beyond that statement (see `access.md`).

Coordinates: files a–h and ranks 1–8. "Line" means the rook's rank in rank play
and its file in file play. "Cross" means the other coordinate.

---

## 1. Rule account

### 1.0 General procedure (applies to all rules)

| Aspect | Reading | Supporting text |
|---|---|---|
| Start | Check phase zero first, then phase one, then phase two. | "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase." I read "first phase" as phase zero (see F1). |
| Entry checks | Checked only when proceeding to a phase. | "Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition." |
| Referral | "continue with X" resumes at rule X without rechecking the phase entry, then checks the following rules in order. | "When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. … From there, check the rules in order and use the first one that supplies a candidate." |
| Ties | Every candidate of the selected rule is returned. | "If it supplies several candidates, any may be chosen." |
| Manoeuvres | Steps are played in order, and the step number is kept in memory. | "A **manoeuvre** is a sequence of numbered White moves … Perform its steps in order before resuming the rule checks as instructed." "The numbered steps in 0.1, 0.2 and the trap-mate manoeuvres for 2.R5 and 2.F5 are the moves of a manoeuvre." |
| (*) | `one_move=True`. If more than one move comes back, it is reported in a note and not filtered. | "An instruction marked (*) allows exactly one move when it applies." |
| Headings | Ignored as instructions. | "The headings add no instruction." |

**Memory used by `selector.py`:**
- `('start',)`
- `('P0', rule, next_step)`
- `('P1',)`
- `('P2', None)`, then `('P2', 'R'|'F')`
- `('TRAP', 'R'|'F', next_step)`
- `('END', rule, step)`

### 1.1 Phase zero: rare corner start

- **Entry condition:** Black's king (BK) is in a corner, the kings are in
  opposition, and one of two things holds: the kings share a file and the rook
  is on the next file, or the kings share a rank and the rook is on the next
  rank.
  Quote: "Black's king is in a corner, the kings are in opposition, and either
  the kings share a file and the rook stands on the neighbouring file, or the
  kings share a rank and the rook stands on the neighbouring rank."
- **Exit state:** "checkmate."
- **Memory:** set to `('P0', '0.1'|'0.2', 2)` after step 1 and to
  `('P0', …, 3)` after step 2. After step 3 a game that is still going gets
  `('END', …)`; see F11.
- **The phase is entered only at the start.** Phases go forward only, so it can
  never be re-entered.

**0.1 Kings sharing a file** ("If the kings share a file, perform this three-move manoeuvre")
- **Step 1.** "Move the rook to file c if the kings are on file a, or to file f
  if the kings are on file h. \*"
  - Candidates: legal rook moves that arrive on file c or f. The rook is on file
    b or g, so the only such move is the sideways move along its rank.
  - Interface: `rule='0.1'`, `step=1`, `one_move=True` (the trailing \*),
    `expect='reply'`. Step 2 begins "After Black's reply".
- **Step 2.** "After Black's reply, move the rook one square along its file
  farther from Black's king's rank. If that would leave the board, move it one
  square the other way instead. \*"
  - Candidates: the one square on the rook's file one rank farther from BK's
    current rank, or the opposite square if that is off the board.
  - If the rook is on BK's rank, "farther" is undefined. The selector then
    returns a gap (F10).
  - Interface: `step=2`, `one_move=True`, `expect='reply'`. Step 3 begins "After
    Black's reply".
- **Step 3.** "After Black's reply, move the rook onto Black's king's rank: mate. \*"
  - Candidates: legal rook moves onto BK's rank.
  - Interface: `step=3`, `one_move=True`, `expect='mate'` (": mate.").

**0.2 Kings sharing a rank** ("Perform this three-move manoeuvre". The rule
states no condition; it is reached only when 0.1 does not apply.)
- **Step 1.** "Move the rook to rank 3 if the kings are on rank 1, or to rank 6
  if the kings are on rank 8. \*" `rule='0.2'`, `step=1`, `one_move=True`,
  `expect='reply'`.
- **Step 2.** "…move the rook one square along its rank farther from Black's
  king's file. If that would leave the board, move it one square the other way
  instead. \*" `step=2`, `one_move=True`, `expect='reply'`.
- **Step 3.** "…move the rook onto Black's king's file: mate. \*" `step=3`,
  `one_move=True`, `expect='mate'`.

### 1.2 Phase one: build a half cage

- **Entry condition:** "there is no half cage."
- **Exit state:** "a half cage."
- **Memory:** `('P1',)` while in the phase. After a 1.1 move and Black's reply,
  memory becomes `('P2', None)`.
- **Marks:** none of rules 1.1–1.4 carries (\*). All give `one_move=False`,
  `step=None` and `expect='reply'`. Each rule ends "Then after any Black
  move, …".

**1.1 Half cage now**
- **Condition:** "If the rook can make a half cage by moving to a square that
  Black's king does not attack or that our king guards".
- **Candidates:** "make the smallest rank cage or the smallest file cage such a
  move can make. If both can be made, either may be chosen, even when their
  depths differ".
  - The rank-cage set is every qualifying move after which a rank cage exists,
    keeping only the moves with the minimum depth.
  - The file-cage set is built the same way.
  - The selector returns the union of the two sets.
  - Every square on the target line gives the same depth, so the union is often
    many moves.
- **Continuation:** "Then after any Black move, proceed to phase two."
  Phase two's entry is "Enter this phase whenever you reach it."

**1.2 Reach the edge**
- **Condition:** "If the rook is off the edge".
- **Candidates:** "move it to any edge square that Black's king does not
  attack". All of them are returned.
- **Continuation:** "Then after any Black move, continue with 1.1."

**1.3 Go to a corner**
- **Condition:** "If the rook is not in a corner".
- **Candidates:** "move it to a corner where Black's king does not attack it".
  Every reachable corner that qualifies is returned, so up to two moves.
- **Continuation:** "continue with 1.1."

**1.4 Go to another corner**
- **Condition:** none stated. It is the last rule of the phase.
- **Candidates:** "Move the rook to another corner where Black's king does not
  attack it". Every qualifying corner other than the rook's own square.
- **Continuation:** "continue with 1.1."

### 1.3 Phase two: shrink the half cage and mate

- **Entry:** "Enter this phase whenever you reach it."
- **Exit state:** "checkmate."
- **Direction.** "Before your first move in this phase, select the playing
  direction":
  - only a rank cage gives rank play;
  - "Otherwise, if only a file cage exists, it is file play";
  - "Otherwise, both half cages exist: choose either direction."
- **How the selector handles the direction:**
  - With memory `('P2', None)`, it works out the cages in the current position.
    If both exist, it returns the candidates for both directions, and each
    entry's token carries its direction.
  - "Keep the chosen playing direction for the rest of the game." After the
    reply, memory is `('P2', d)`.
  - "Continue immediately with the corresponding rank or file instructions
    below and make a move." Checking starts at 2.R1 or 2.F1.
- **Marks:** every 2.x rule carries (\*), so `one_move=True` and `step=None`.

The rank rules follow. Each file rule 2.Fn is the exact mirror: rank and file
swap, file a/h becomes rank 1/8, file c/f becomes rank 3/6, and files a–d /
e–h become ranks 1–4 / 5–8. `rule` is printed as `'2.Rn'` or `'2.Fn'`.

**2.R1 Tighten the rank cage**
- **Condition and candidates:** "If you can tighten the rank cage by moving the
  rook to a square Black's king does not attack, tighten as much as possible".
  The selector takes the rook moves to unattacked squares that leave a rank
  cage of smaller depth, then keeps those with the minimum depth.
- **Why this is one move:** only moves along the rook's file change the depth,
  so the result is unique.
- **Continuation:** "Then after any Black move, continue with 2.R1."
- **Interface:** `expect='reply'`.

**2.R2 Tightening square attacked**
- **Condition:** "If Black's king is a knight's move from the rook and there is
  one rank between them". That means a rank difference of 2 and a file
  difference of 1.
- **Candidates:** "move the rook to the edge file farthest from Black's king's
  file". That is file h if BK is on files a–d and file a if BK is on e–h; it
  can never be a tie.
- **Continuation:** "continue with 2.R1."
- **Interface:** `expect='reply'`.

**2.R3 Evade rook**
- **Condition:** "If Black's king attacks the rook (it does not matter whether
  our own king guards it or not)".
- **Candidates:** the same edge-file move as 2.R2.
- **Continuation:** "continue with 2.R1."
- **Interface:** `expect='reply'`.

**2.R4 Check in king opposition**
- **Condition:** "If the kings stand in opposition".
- **Candidates:** "move the rook onto Black's king's rank to check". The
  selector returns only moves that give check; see F13.
- **Result:**
  - "A check on rank 1 or rank 8 is mate." For such moves the selector gives
    `expect='mate'` and memory `('END', …)` if Black somehow replies.
  - "If the check is on another rank, then after any Black move, continue with
    2.R1." For these moves the selector gives `expect='reply'`.

**2.R5 Check with mate trap**
- **Condition:** "If our king, the rook and Black's king stand on three
  consecutive ranks with the rook on the middle one, Black's king is not on
  rank 1 or rank 8, and either our king is on file c with Black's king on
  file a or b, or our king is on file f with Black's king on file g or h".
- **Candidates:** "move the rook onto Black's king's rank to check".
- **Continuation:** "Then after Black's reply, if we still have a rank cage,
  continue with 2.R1. Otherwise perform the trap mate in rank play."
  - The selector evaluates this after the reply.
  - Memory becomes `('P2','R')` or `('TRAP','R',1)`.
- **Interface:** `step=None`, `expect='reply'`.

**2.R6 King approach**
- **Instruction:** "Determine the king approach square anew from Black's king's
  current position. If our king is elsewhere, move it towards that square".
- **Approach square (from the definition):**
  - It exists only if BK is on a rank next to the rook's rank.
  - It is the square on BK's file, one rank on the other side of the rook from
    BK, shifted one file towards h if BK is on a–d or towards a if BK is on e–h.
- **Our king's step:** "Moving our king towards a square". Step along a shared
  rank or file; otherwise step diagonally, reducing both differences. This
  gives exactly one square.
- **Our king already there:** the rule supplies nothing, and 2.R7 follows.
- **Approach square undefined:** see F2.
- **Continuation:** "continue with 2.R1."
- **Interface:** `expect='reply'`.

**2.R7 Rook waiting move**
- **Condition:** none stated.
- **Candidates:** "Move the rook to the edge file farthest from Black's king's
  file. If it is already on that file, move it one square inward instead".
  "Inward" means one file away from that edge file along the rook's rank.
- **Continuation:** "continue with 2.R1."
- **Interface:** `expect='reply'`.

**Trap mate in rank play (2.R5)**
- "Perform this two-move manoeuvre".
- **Step 1:** "Move the rook to the edge file farthest from Black's king's file.
  If it is already on that file, move it one square inward instead. \*"
  Interface: `rule='2.R5'`, `step=1`, `one_move=True`, `expect='reply'`.
  Step 2 begins "After Black's reply".
- **Step 2:** "After Black's reply, move the rook onto Black's king's file:
  mate. \*" Interface: `step=2`, `one_move=True`, `expect='mate'`.
- **File play:** the trap mate mirrors this with "edge rank" and "Rank mate".

### 1.4 Interface summary

| Instruction | `rule` | `step` | `one_move` | `expect` | memory after Black's reply |
|---|---|---|---|---|---|
| 0.1/0.2 step 1 | `0.1`/`0.2` | 1 | True | reply | `('P0', r, 2)` |
| 0.1/0.2 step 2 | same | 2 | True | reply | `('P0', r, 3)` |
| 0.1/0.2 step 3 | same | 3 | True | mate | `('END', r, 3)` (no continuation) |
| 1.1 | `1.1` | None | False | reply | `('P2', None)` |
| 1.2, 1.3, 1.4 | `1.2`… | None | False | reply | `('P1',)` |
| 2.x1, 2.x2, 2.x3, 2.x6, 2.x7 | `2.R1`… | None | True | reply | `('P2', d)` |
| 2.x4 on edge line | `2.R4`/`2.F4` | None | True | mate | `('END', rule, None)` |
| 2.x4 elsewhere | same | None | True | reply | `('P2', d)` |
| 2.x5 check | `2.R5`/`2.F5` | None | True | reply | `('P2', d)` if cage remains, else `('TRAP', d, 1)` |
| trap step 1 | `2.R5`/`2.F5` | 1 | True | reply | `('TRAP', d, 2)` |
| trap step 2 | same | 2 | True | mate | `('END', rule, 2)` |

`'either'` is never used. Each rule's text either says the move is mate or
says it continues after a reply. 2.x4 says which applies according to the
destination line.

---

## 2. Terms

| Term | Issue |
|---|---|
| **first phase** | Could mean phase zero (listed first, rules "0.1 and 0.2") or phase one (named "Phase one"; "**1.1** is the first rule of phase one"). Not defined (F1). |
| **king approach square** | Defined only on a partial domain ("defined only when Black's king is on a rank immediately next to the rook's rank"). 2.R6 uses it without saying what to do outside that domain (F2). |
| **make a half cage** (1.1) | Does not say whether it means creating a cage that does not yet exist or simply having a cage after the move. This matters when 1.1 is re-entered after Black's reply has already produced a cage (F4). |
| **neighbouring file/rank** (phase zero) | Not defined. Read as the file (rank) next to the kings' shared file (rank). Clear in context because the kings are on an edge. |
| **the rank cage / the file cage** (2.R1, 2.F1) | Assumes the selected cage still exists. Undefined if it is lost (F14). |
| **attack / guard** | Defined as adjacency only, so a square attacked by Black's king stays "attacked" even when guarded. Used consistently, including in 2.R3's explicit remark. |
| **Inward** | Defined against "the specified board edge or edges". In 2.R7 and trap step 1 the specified edge is the edge file (edge rank). Read as one square along the rook's rank (file), away from that edge. |
| **farther from Black's king's rank** (0.1 step 2) | Undefined when the rook is on Black's king's rank (F10). Probably unreachable. |
| **"to check"** (2.x4, 2.x5) | Not clear whether it is a condition on the move or a description of the result (F13). |
| **(\*) placement** | Sometimes at the start of a rule (2.x), sometimes after each step (0.x, trap), and absent in phase one. Read as marking the rule or step it is attached to. |
| **"Then after any Black move" vs "Then after Black's reply"** | Read as synonyms. |
| **"we still have a rank cage"** (2.R5) | Read as "a rank cage exists". |
| **depth across types** | "A smaller half cage has a smaller depth." Comparing rank and file depths is made irrelevant by 1.1's "even when their depths differ". |

---

## 3. Inferences in the implementation

| # | Inference | Kind | Status |
|---|---|---|---|
| I1 | Candidates are the rule's described moves that are also legal (python-chess). | Ordinary chess mechanics | — |
| I2 | "Next to … including diagonally" = Chebyshev distance 1. | Ordinary geometry (stated) | — |
| I3 | A rule whose condition holds but whose described moves are all illegal "supplies no candidate". Checking continues with the next rule and a note reports the broken guarantee. With `STRICT_GUARANTEE=True` the selector stops instead. | Method choice | **Unresolved** (F3) |
| I4 | 2.R6/2.F6 with an undefined approach square supplies no candidate, so checking continues at 2.R7/2.F7 and a note is added. `selector-approachgap.py` returns a gap instead. | Method choice | **Unresolved** (F2) |
| I5 | "First phase" = phase zero. | Method choice | Not fully resolved (F1) |
| I6 | 2.x4/2.x5 return only moves onto the line that give check. A note reports any moves onto the line that were excluded. | Method choice (wording) | Has had no effect so far; argued unreachable in cage play |
| I7 | If the text called the last move mate but Black can reply, the selector returns a labelled gap, because no continuation exists. | Following the prompt's gap rule | — |
| I8 | No cage in the selected direction, or no cage at the direction selection, returns a gap. | Following the prompt's gap rule | Argued unreachable (F14) |
| I9 | 1.4 "another corner" = any corner other than the rook's square, also when 1.4 is reached with the rook not in a corner. | Method choice | Not observed |
| I10 | "Move the rook to the edge file" requires the rook not already to be on that file. Sliding along the file does not count. | Wording / geometry | Argued unreachable for 2.x2/2.x3; 2.x7 and trap step 1 handle it explicitly |
| I11 | "One square inward" = along the rook's line, away from the edge file (rank). | Geometry from the definition | — |
| I12 | Trap-mate steps carry `rule='2.R5'`/`'2.F5'` with step 1/2. The checking move of 2.x5 has `step=None`. | Interface labelling | — |
| I13 | 1.1 on re-entry: any qualifying move after which a half cage exists counts, including one that keeps an existing cage. No shortcut to phase two. | Literal reading | **Unresolved** (F4) |
| I14 | Phase-zero step 2 with the rook on Black's king's rank returns a gap. | Following the prompt's gap rule | Argued unreachable (F10) |
| I15 | The selector does not track repetition or the 50-move count; the instructions do not ask for it. | — | — |
| I16 | A (\*) rule that returns several moves gives all of them plus a note. No filter is applied. | Prompt requirement | None observed |

The code contains no other filter, fallback or default. The selector never
returns "the first legal move" or a nearest choice.

---

## 4. Findings

**F1 — "Start with the first phase"**
- Phase zero is listed first and numbered 0. The text also says "1.1 is the
  first rule of phase one", and the phase is titled "Phase one".
- If "first phase" meant phase one, phase zero could never be entered, because
  phases only go forward.
- Implemented: phase zero. Confidence is high but the text does not settle it.

**F2 — 2.R6/2.F6 when the king approach square is undefined (missing instruction)**
- The definition says "this square is defined only when Black's king is on a
  rank immediately next to the rook's rank". 2.R6 says "Determine the king
  approach square anew … If our king is elsewhere, move it towards that
  square". Nothing covers the undefined case.
- Readings:
  - (A) "elsewhere" cannot be judged and the rule supplies no candidate, so
    "use the first one that supplies a candidate" passes to 2.R7.
  - (B) An instruction gap.
- Main `selector.py` follows A and attaches a note. `selector-approachgap.py`
  follows B.
- Reachability in rank play:
  - With a rank cage and Black's king two or more ranks from the rook, 2.R1
    tightens in nearly every case. 2.R2 covers the knight's-move case.
  - The undefined case reaches 2.R6 when Black's king is exactly two squares
    straight ahead of the rook on the rook's file.
- Example (worked out by hand, not run): FEN `8/8/4k3/8/4R3/8/2K5/8 w - - 0 1`,
  memory `('P2','R')` or `('start',)`.
  - 2.R1: e5 is attacked, so no tightening.
  - 2.R2: no knight's move.
  - 2.R3: the rook is not attacked.
  - 2.R4: no opposition.
  - 2.R5: the ranks are not consecutive.
  - 2.R6: undefined.
  - Main reading returns 2.R7 Ra4 with a note. Reading B returns `{'gap':'2.R6'}`.
- Suggested check: `python selector.py "8/8/4k3/8/4R3/8/2K5/8 w - - 0 1"`.
- This case did not occur in the five sample games; no 2.R6 note appeared.

**F3 — The guarantee versus the selection procedure**
- The text says both "a rule whose condition holds supplies at least one move"
  and "use the first one that supplies a candidate".
- If a condition holds but every described move is illegal, the text does not
  say whether to stop or to try the next rule.
- Main reading: try the next rule and attach a note, so it is not silent.
  `STRICT_GUARANTEE=True` stops with an empty option list instead.
- Never triggered in the samples.

**F4 — 1.1 re-entered when Black's reply has already produced a half cage**
- This is the "goal reached by Black's reply" case.
- After 1.2, 1.3 or 1.4 the text says "continue with 1.1", without rechecking
  phase one's entry ("without rechecking the phase's entry condition").
- If Black's reply put the kings on opposite sides of the rook's line, a cage
  already exists. 1.1 still requires a rook move that "make[s]" a cage.
- Literal implementation: any qualifying move after which a cage exists, with
  the smallest depth. The cage that already exists earns nothing for not
  moving.
- The text does not authorise "the exit state is reached, go to phase two" at
  this point. I did not add it.
- Not observed in the samples: game 2 went 1.3, then 1.1 with no cage present.

**F5 — Phase one exit state versus 1.2–1.4**
- "Exit state: a half cage" is reached only through 1.1, whose continuation is
  "proceed to phase two".
- After 1.2–1.4 the stated continuation stays in phase one, even if a cage
  exists (see F4). This is consistent, but a reader might expect the exit
  state to trigger the change of phase.

**F6 — Ties in 1.1**
- Every reachable square on the smallest-depth line ties, as long as it is
  unattacked or guarded. This can include squares where the rook gives check,
  or where Black's king attacks the rook but our king guards it.
- 1.1 is unmarked, so several moves are permitted. All are returned.
- I looked for a 1.1 candidate that stalemates or mates. The positions I built
  (for example Black king h8 with White king f7, or Black king a1 with White
  king b3) had the stalemating square unreachable for the rook in phase one.
- Unresolved; this is for the checker.

**F7 — 1.4 has no condition**
- The heading implies the rook is already in a corner.
- If 1.4 is reached by fall-through (I3) with the rook not in a corner,
  "another corner" is read as any other corner (I9).

**F8 — 0.2 has no "If the kings share a rank" condition**
- 0.1 has its condition; 0.2 relies on order and the phase entry.
- Harmless, but asymmetric.

**F9 — Phase zero relies on Black's replies being as expected**
- The steps do not re-check the position after Black's reply.
- In the cases I traced by hand (a8/a6 with the rook on b7 or b2; a1/a3 with
  Rb2; h8/f8 with Ra7 or Rg7; a1/c1 with Rb2), Black's replies were forced or
  harmless and step 3 was mate.
- Unverified in general. Game 1 played 0.2 from h8/f8 with Ra7 and ended in
  mate. 0.1 was not played in a sample game; the smoke check covered only its
  step 1.

**F10 — 0.x step 2 when the rook is on Black's king's rank (file)**
- "Farther" is undefined in that case; the selector returns a gap.
- I believe this is unreachable without the rook being captured.

**F11 — A stated mate that is not mate**
- 0.x step 3, trap step 2 and 2.x4 on an edge line say ": mate" or "is mate".
  If such a move were not mate, no continuation exists.
- The selector returns a labelled gap on the next call (memory `END`).
- My analysis says 2.x4 on an edge line is always mate in cage play. In the
  samples all stated mates were mates.

**F12 — Trap mate not exercised**
- No sample game reached 2.R5/2.F5.
- I traced by hand: White king c3, rook on the h-file on rank 4, Black king a5
  or b5. Rh5+ and Ka4 lose the rank cage. Trap step 1 is then Rg5 (inward,
  because the rook is already on the h-file). Ka3 is forced, and step 2 Ra5 is
  mate.
- Unverified by running.

**F13 — "move the rook onto Black's king's rank to check"**
- Read as requiring check (I6).
- In cage play I believe the single move onto the line always checks:
  - Rook moves that land next to Black's king and leave the rook unguarded
    would have triggered 2.x3 first.
  - Our king is never on Black's king's line in cage play.
- If that belief is wrong, the selector reports a note.

**F14 — Direction selection with no cage, or the selected cage lost**
- "Otherwise, both half cages exist" assumes at least one cage.
- I believe this is unreachable:
  - Phase two is reached either at the start with a cage, or after 1.1.
  - A 1.1 rook move goes to a square that Black's king cannot capture (not
    attacked, or guarded).
  - Black's king cannot cross the rook's line.
- The selector returns gaps anyway rather than guessing.

**F15 — Rank 1/8 mate claim and the other checking moves (red check)**
- I compared every continuation with the actual play in the samples:
  - every move with `expect='reply'` was followed by a legal Black reply;
  - every mate came on a move with `expect='mate'` (0.2 step 3, 2.R4 on rank 8,
    2.F4 on the h-file);
  - **no DEEP RED instance was observed.**
- By hand:
  - 2.x4 checks off the edge, and 2.x5 checks, leave Black's king a flight
    square on the far side of the rook's old line. So "after any Black move"
    can occur.
  - In rank play the rook keeps Black's king out of the cage edge rank, and
    our king never crosses. I found no stalemate from 2.x1–2.x3, 2.x6 or 2.x7.
  - Phase one and the phase-zero steps 1–2 were not proven free of stalemate or
    mate; this is for the checker.
- **I do not declare full instruction compliance.** F2, F3 and F4 remain
  unresolved, and the checker has not run.

**F16 — The "within 50 White moves" claim**
- Not tested. The samples took 3–17 White moves. No claim is made.

**F17 — `one_move` across directions**
- When both cages exist, 2.R1 and 2.F1 can each supply one move. The selector
  then returns two (\*)-marked entries from different rules.
- This is not a breach of the (\*) claim, but a checker counting moves per
  position may see two.

**F18 — No clarification was available**
- Every point above is recorded as uncertain, not resolved by asking.
- The sample games' Black replies come from fixed heuristics, not proven best
  defence. Each game follows only one of White's tied choices.

---

## 5. Main wording points (at most three)

1. **"Determine the king approach square anew … If our king is elsewhere, move
   it towards that square"** (2.R6/2.F6) together with **"this square is
   defined only when …"**
   - I genuinely had to resolve this.
   - Chosen reading: if the square is undefined, the rule supplies no
     candidate and 2.R7/2.F7 follows.
   - Consequence of the other reading: every such position becomes an
     instruction-gap failure, as in `selector-approachgap.py`. That would cover
     every line in which Black's king stands two squares straight in front of
     the rook.
2. **"If the rook can make a half cage by moving to a square …"** (1.1) when
   re-entered through "continue with 1.1" after Black's reply has already
   produced a cage.
   - A real uncertainty, but it did not arise in the samples.
   - Chosen reading: a rook move is still required, and any move after which
     a cage exists qualifies.
   - Consequence of other readings: "make" as "newly create" could leave 1.1
     with no candidate and drop to 1.2–1.4. Treating the exit state as already
     reached would skip a move and enter phase two early, which the text does
     not authorise.
3. **"Start with the first phase."**
   - Nearly clear: phase zero.
   - The other reading (phase one) would make phase zero unreachable.
   - Listed because the numbering "Phase one … 1.1 is the first rule of phase
     one" invites it, not because it changed my implementation.

These three are separate from coding choices such as I3, I6 and the
interface labels, and from measurement limits.

---

## 6. Chess success and instruction compliance (samples only)

- **Chess success:** all five sample games ended in checkmate, in 3, 10, 11, 8
  and 17 White moves. There was no stalemate, no lost rook, no repetition, no
  gap and no note.
- **Instruction compliance:**
  - I checked every White move in the samples by hand against the rule text;
    see `games.md`. No mismatch was found.
  - That does not establish compliance in general: F2, F3 and F4 are open, and
    several rules were never exercised. Those are 0.1 beyond step 1, 1.2, 1.4,
    2.x2, 2.x5 and the trap mates, and file-play 2.F3 and 2.F7.

## 7. Open checks

- Run `python selector.py "8/8/4k3/8/4R3/8/2K5/8 w - - 0 1"` and the same with
  `selector-approachgap.py` (F2).
- A position that reaches 2.R5 (F12) and a phase-zero 0.1 game (F9).
- The checker's full run on both selector files.
