# Review of the branch at 7c707ae — does the code state what the instructions state?

> **HISTORICAL, AND SUPERSEDED IN PART.**  This review was performed on **7c707ae**.
> The branch has since moved to **47ab880** — six commits that rewrite
> `docs/krk-quarter-board-method.md`, change `src/quarter.rs`, add
> `src/quarter/instructions.rs`, split quarter Quick into Q1/Q2/Q3 and add the corner
> mating check before cage building.  Several findings below are addressed by name in
> those commit subjects; **none of them has been re-checked here**, and the figures in
> this report — 174,183 of 175,168, 99.4377% — are 7c707ae's, not the branch's.  For
> the current state read `review/quarter-q123-alignment.md` and
> `review/quarter-verification.md`.  Published unchanged, as the record of what was
> read at 7c707ae.

Reviewed 3 October 2026, at Daniel's request, on commit **7c707ae** of branch
`kqk-method`.  The question put to this review was exactly one: the quarter-board
instructions are now assumed to be the working statement of the method, and the code
is assumed to align with them — check whether it does.

**Scope.**  `docs/krk-quarter-board-method.md` read against `src/quarter.rs` and the
driver that audits it, rule by rule, plus the half-board Q1 rewording made in the
same commit.  KQK was not reviewed.

**Method of review: static only.**  Daniel's instruction was to check this *without
running harnesses*, so nothing here comes from the evidence harness, either
validator, or an audit run.  Every finding below is a reading of the source, and the
three places where only a measurement can decide are listed separately at the end
rather than guessed at.

## Verdict

**The skeleton matches; the details do not.**  The order of play is the document's
order exactly, the five global constraints really are gone and are gone in the way
the document claims — each rule now carries its own condition — and two rules, 2p
and 3o, are implemented precisely as written, free choice included.

Against that: **the document's first instruction is not in the code at all**, two
rules measure or narrow something different from what they say, one code branch has
no rule in the document, and the rule counts do not sum to what the document says
they sum to.  Nine findings, one of them structural.

## Findings

### R5-1 — [P1] the check before the first move is never executed

The document opens with it: "Run this ONCE, before the first move, and then forget
it."  The audited path does not run it.  `act()` in `src/bin/krk_daniel.rs:484`
dispatches the quarter method to `quarter(wk, wr, bk)` and to nothing else;
`quarter()` (`src/quarter.rs:1015`) never calls `corner_mate`; and the only callers
of `corner_mate` anywhere are measurement modes in `krk_multi` — `corner-claim`,
`startup-check`.  `full_solve`, which produces the published figure, goes through
`act()` with no root special case.

The instrumentation says the same thing on its own: `QNAMES` reserves slot 8 for
"C  corner mate: the startup check" (`src/quarter.rs:86`), and no `qbest(8, …)` call
exists in the file.  The census can never report it, because it can never fire.

So **174,183 of 175,168 — 99.4377% — is the method without the instruction the
document states first.**

This bears directly on the document's own open question 1.  Of the stalemating lines
reported by `krk_multi stalemates`, most of the printed examples sit on entry-set
shapes — the black king on a1 with our king on c1 recurs, and a1 → c1 is one of the
five posts for which the check claims mate in at most three.  Whether wiring the
check into `act()` converts those roots is a measurement (see M-3), but the overlap
is not in doubt.

### R5-2 — [P1] rule 4 measures the box, not the cage

The rule says the rook moves "to a square our own king stands next to, making the
**cage** strictly smaller".  The code compares `box_area_k` before and after
(`src/quarter.rs:1102` and `src/quarter.rs:1138`), and with `QBOX` unset that
function returns the blind `box_area` (`src/quarter.rs:237`) — which

* counts the rectangle when our own king is standing inside it,
* counts it when our own king punctures a wall, and
* returns a product based on 8 when the black king stands on one of the rook's lines.

All three are cases the document's own cage definition — lines 37-40, and
`cage_size` at `src/quarter.rs:446` implements it faithfully — excludes outright.
So rule 4 can fire where the document says there is no cage to shrink, and can call
a move a shrink when the stated cage size did not decrease.

The comment above the measure claims `QSHRINK=cage` changes 0 moves.  That was
measured before this rebuild put F, P, 3k and 3o in front of it, and it is not
evidence about the present configuration.

### R5-3 — [P1] three rules say "any" and then apply keys the document does not contain

| rule | the document | the code |
|---|---|---|
| 2 | "making the smallest cage.  Among squares that cage equally, **any**." | cage size, then distance from the centre, then nearest to the rook's old square, then prefer the move along the rank (`src/quarter.rs:477`) |
| 3 | "Do it." — no ordering stated at all | smallest cage, then along the rank (`src/quarter.rs:1081`) |
| 4 | "**Any** such move." | smallest resulting box, then along the rank |

The rank preference is `qtb` (`src/quarter.rs:98`) and is live on every rule; its
centre half is correctly switched off, as ruled on 2026-08-29.  None of these keys
appears anywhere in the instructions.

Every move so chosen is *inside* the set the document allows, so nothing is wrong on
the board.  What is wrong is the audit's reach: the document's free choices in rules
2, 3 and 4 are never exercised, because `qbest` records the tied set only after the
unstated keys have already separated the candidates.  The repository's own standard —
"where a method deliberately leaves a choice free, every allowed choice is included"
— is not being met for those three rules.  Rule 2p and rule 3o, which pass a unit
key, do meet it.

### R5-4 — [P2] two cage definitions in the code, one in the document

3k scores its candidates with `cage_after` (`src/quarter.rs:405`), which adds a
fourth exclusion the document does not have: our king anywhere on a wall, not merely
between the rook and the black king.  Rule 3, immediately above it, uses `cage_size`,
which does not.  The two cage-creation rules therefore disagree about what a cage is,
and the document states only the weaker of the two definitions.

The README's prose does mention the wall case — "including the case where our own
king stands on a wall and so opens it" — so the document may be what needs
correcting here rather than the code.  Either way the two cannot both be right.

Noted in passing: `docs/krk-quarter-board-instructions.md` filed this exact point as
its open question **D1**, "Use one cage definition throughout".  That whole document
is now stale in a stronger sense — it describes rules M1, P and C, which the rebuild
removed — and it is still sitting in `docs/` as a second, contradictory statement of
the method.

### R5-5 — [P2] a branch with no rule behind it

Rule 7 says: "It is played if it strictly reduces the Chebyshev distance."  At
`src/quarter.rs:1465`, when the best king move does **not** reduce it and no forcing
rook move exists, the code plays it anyway.  A person following the document finds
that no rule applies to the position.

These moves are counted in rule 7's slot, so part of the published 3,056 did not
satisfy rule 7's stated condition.

### R5-6 — [P2] F's shape is stated too narrowly, in three ways

`rook_target_reached` (`src/quarter.rs:643`):

1. It returns `None` unless `adjacent(wk, wr)`.  That precondition — the rook's
   target square is only the goal once king and rook are connected — is a real rule
   condition, correctly placed in the rule rather than in front of all of them, and
   the F section does not state it.
2. It admits the rook on **c3** as well as c2.  The document's shape line says c2
   only, so after its own step 3 plays Rc3 the shape it told the reader to look for
   is no longer on the board.
3. It iterates all **eight** orientations, and is right to: rook c2 with the black
   king shut into a1 and b1 is not diagonally symmetric, so the mirrored family is
   rook b3 with the black king shut into a1 and a2.  "All four corners by symmetry"
   misses half the shapes.

The same count is correct for the startup check, where the document does say four:
that entry set *is* closed under the diagonal reflection, as a1 → a1, b1 → a2 and
{b3, c3} → {c2, c3} map the rows onto each other.

### R5-7 — [P2] P leaves two things unsaid

`push_along_line` (`src/quarter.rs:935`):

* Among several available protected shrinks it takes the **furthest**
  (`src/quarter.rs:976`).  The document says only "at most to the file two from the
  far edge", which permits any of them.
* When our king has already arrived at the diagonal square and no shrink is
  available, P returns `None` and the position falls through to rules 2-9.  The
  document presents P as a phase entered once the cage is one line, and never says
  it can decline.

### R5-8 — [P2] rule 9 ships the loose selector

The document says the rook passes "**only** when some safe rook move leaves the black
king no reply that escapes mate next move".  The code sorts qualifying moves first
but does not remove the non-qualifying ones — that is `QWAITSEL=strict`.  Where the
block is reached with a forcing move available the two agree, because the qualifying
move sorts first; where it is reached because no king move survived at all, the
stated gate is not enforced.  Reported as deciding 0, so inert today.

### R5-9 — [P2] the rule counts do not close

The document says "The counts are what DECIDED a position and sum to 175,168."  They
sum to **172,168**:

    80,568 + 73,012 + 5,980 + 720 + 600 + 8,232 + 0 + 3,056 + 0 = 172,168

F and P have sections but no count rows, and the 3,000 gap is theirs.

### R5-10 — [P3] stale comments inside the code

* Three unrelated doc comments are stacked on one item.  Everything from
  `src/quarter.rs:562` to `src/quarter.rs:642` is `///`, so it all attaches to
  `rook_target_reached` at line 643: first the description of **rule 1, which the
  rebuild removed**, ending "QMATE1=1 puts the old search back in its place"; then the
  method header, which still advertises "Eight rules, two universal constraints — the
  rook may never be capturable, and never stalemate — and one conditional one"
  (`src/quarter.rs:583`) with its full control list; and only then F's own statement.
  The rebuild deleted the rule and all three constraints.
* `corner_mate`'s doc comment describes the old corner-only shape at 1,008 positions,
  672 / 228 / 108, while its body states 1,824 and 952 / 684 / 188.  A third figure,
  2,208, appears in a sentence that is **cut off mid-word** at `src/quarter.rs:772`.
* Where the two disagree about F's symmetry, the code comment is the correct one:
  line 632 says "read in all eight by symmetry", and it is the published document that
  says four (R5-6).

## What checks out

* **The order of play.**  `quarter()` runs F, P, setup (2 then 2p), 3, 3k, 3o, 4, 6,
  7, 9 — the document's order, with F and P ahead of the rule list exactly as the
  prose puts them.
* **"No constraints applying to every move of every rule"**, and it is checkable
  rather than asserted: `q_stalemates` returns `false` (`src/quarter.rs:550`),
  `q_rook_safe` returns `true` (`src/quarter.rs:558`), `guarded` returns `true`
  (`src/quarter.rs:354`) and `off_his_line` returns `true` (`src/quarter.rs:1055`).
  The call sites remain throughout the rule bodies but decide nothing.  The per-rule
  conditions that replaced them are real: F and P filter on `rook_safe` and on the
  line the black king is shut onto, Close in carries its own `!rook_safe(wr, bk, nk)`
  guard, and `advance_ok` reduces to "lands beside our king" with `QADVANCE` unset,
  which is each rule's own stated wording.
* **Rule 2p** is the cleanest in the file: both L routes, the first destination not
  adjacent to the black king, every square our king stands next to as a target, and a
  unit sort key — so the freedom the prose grants survives into `allowed_set`.
* **Rule 3o** matches, including the deliberately unstated direction.
* **The cage definition** at document lines 37-40 matches `cage_size` condition for
  condition.
* **The startup check's entry set** is transcribed correctly — a1 → a3, b3, c3, c2,
  c1; b1 → b3, c3; a2 → c2, c3 — and the narrowing for b1 and a2 that the three-move
  bound rests on is in the code.
* **The half-board Q1 rewording** of the same commit is sound.  `corner_shape`
  excludes `fy(r) == 0`, which is exactly the square from which the rook would give
  check, so "any square of it" and "seven of its eight squares" describe the same 56
  roots the code has always owned.  No code change was required and none was made.

## What a measurement would settle, and was not run

* **M-1.**  Whether rule 6 can still fire through P's decline path (R5-7), given it
  is published as deciding 0.
* **M-2.**  Whether `QSHRINK=cage` still changes 0 moves after the reorder, which is
  what the comment in R5-2 claims on pre-rebuild evidence.
* **M-3.**  How many of the 985 failures the startup check converts if it is applied
  at the root, as the document says it is.

M-3 and M-1 are the two worth running first: M-3 is the shortest path to the
document's own open question 1.
