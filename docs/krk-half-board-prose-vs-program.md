# Where the half-board program decides more than the document says

Written 2026-09-26, after Codex found that "the axis you hold" is not something
the program can know.  Daniel: *"I would have published it and said it's
machine checked, where it's in fact not machine checked."*  He is right, and
this document is the sweep he asked for: every place where
`krk_multi audit` decides something
[the written method](krk-half-board-method.md) does not state, each with its own
count over all 175,168 positions.

**What is machine-checked today:** the program's own policy converts every
position, 175,168/175,168, mean 21.695, worst 47, with every choice the program
leaves open played out adversarially.

**What is not:** that a person following the document plays inside that policy.
Where the document is silent and the program is not, the audit measures the
program, not the method.  The three findings below are exactly those places.

## Finding 1 — "the axis you hold" is not in the position

Rule 2 says: tighten **within the axis you hold**; the other axis only when
strictly smaller, and then optional.  Which axis a player holds is a fact about
the game so far, not about the position.  The program keeps no such memory: in
every position it recomputes the cage as the smaller of the two, ranks before
files when they are equally deep, and calls that the axis held.

- positions with a cage on **both** axes: **12,544**, of which **2,240** are
  equally deep;
- of those, rule 2 decides in **6,068**, and in **all 6,068** the answer depends
  on which axis is held.

At [FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"] both cages are six lines deep.
Holding the ranks, the rules allow the rook to c2 or our king to b1; holding the
files, only the rook to c2.

It also reaches further than rule 2: the fence layer, rules 4 to 9, is read in
the frame of the axis held, so the same ambiguity sits under every one of them.

**What would settle it:** either a written rule saying which axis you hold when
both cages exist, or an audit whose state is the position *plus* the axis held,
with each action carrying the axis it leaves you on.  The second is the one
that matches what the document says today.

## Finding 2 — "the other end of the fence" is two ends — CLOSED 2026-09-26

Rules 4 and 5 say the rook goes to **the other end of the fence**.  That names a
square only when the rook stands at one end of it.

- rules 4 and 5 decide **11,704** positions;
- the rook stands **in the middle** of the fence, so both ends are open, in
  **10,024** of them.

The program takes the end **farther from the black king**.  It is always an end
— measured, 0 of 11,704 go anywhere else — and the rook never already stands on
that end, so the rule has no edge case.  The document never said which end, and
in 10,024 positions a reader had two.

**Daniel ruled on 2026-09-26: the end farther from the black king.**  Rules 4
and 5 say so now, and this finding is closed.

Examples: [FEN "8/8/8/8/8/8/1R6/K1k5 w - - 0 1"] for rule 4 and
[FEN "8/8/8/8/8/8/1R6/K2k4 w - - 0 1"] for rule 5.

## Finding 3 — our king never steps onto the fence line — CLOSED 2026-09-26

The king rules are written in the frame, where our king is below the fence.  The
program enforces more than that: a king step onto the fence line, or beyond it,
is refused outright.

- king steps the king rules look at: **140,976**;
- refused because the step would put our king **on or past the fence line**:
  **6,612**;
- refused because the step would leave the rook **to be captured**: **0**.

The second number matters twice over: it was not in the document, and it is the
very move Daniel once wanted as a special case, our king stepping onto the cage
border.  A reader who tried it was outside the audited policy.

**Daniel ruled on 2026-09-26: it goes into the instructions.**  The frame
section now says our king stays on its own side of the fence — never onto the
fence line, never past it — and rules 7 and 8 carry it.  This finding is
closed.

## What the sweep found clean

Each of these was a candidate for the same kind of gap, and each is measured at
zero, so the document and the program agree:

| Check | Count |
|---|---|
| rule 1 firing when a cage already exists (the document's order would allow reading it so) | 0 |
| rule 3 firing with no entry square, so the program falls back to the shipped move | 0 |
| rule 5 firing on an advance square that is merely blocked rather than attacked | 0 |
| rule 6's "the check would hang" branch, which the document does not mention | 0 |
| rule 2: two different moves reaching the smallest depth on the axis held | 0 |
| rule 1: two different moves reaching the smallest cage on one axis | 0 |
| rule 8: two waiting squares equally far, so the choice would be undetermined | 0 |
| rule 8: a waiting square the black king could attack next move | 0 |
| rule 3: "not attacked" differing from "cannot be captured" | 0 |
| stalemate positions with Black to move that the method can produce | 0 of 68 |

## What this means for the claim

Until finding 1 is closed, the honest form of the claim is: *the
program's policy is exhaustively verified; the document describes that policy
except in the places listed here.*  It is not yet *a person following this
document cannot lose the win*.

Reproduce: `krk_multi prose-audit`, `krk_multi prose-audit2`,
`krk_multi axis-hold`, `krk_multi axis-memory`.
