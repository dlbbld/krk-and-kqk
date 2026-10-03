# The quarter-board method — short instructions and open questions

> Historical draft, superseded by the current
> [quarter-board playing instructions](krk-quarter-board-method.md).
> Its old filters, phase order and open questions do not describe the code
> aligned and checked on 3 October 2026. See the
> [current verification report](../review/quarter-corner-check-verification.md).

Working draft from the current default quarter-board program. The numbered
questions below mark what still needs clarification or a decision; the wording
here does not settle those questions. This is not yet a verified, complete
human method. No program rule is changed by this document.

## The method in short

### The words

**Cage.** The rook's rank and file bound a rectangle containing the black king,
with two board edges forming the other sides. Neither the rook's rank nor its
file belongs to the rectangle. Our king must be outside it and must not block
either rook boundary. If the black king shares the rook's rank or file, there
is no cage. **Size** means the number of squares in the cage, not its depth.
The code does not use this definition consistently: see **D1**.

**Protected** means on a square next to our king, including diagonally.
**Safe** means the black king cannot capture the rook; an attacked but
protected rook is safe.

**Manhattan distance** is the file difference plus the rank difference.
**King distance** is the larger of those two differences.

### How to perform the instructions

On every White turn, start with M1. If M1 does not apply, use P when the rook
is not protected by our king; otherwise use C. Take the first rule that applies
and can be executed, following any explicit instruction to continue. After
Black replies, start again with M1. Do not remember an file-then-rank-route target from a
previous turn.

Only legal moves qualify. Reject moves that let the black king capture the
rook or that stalemate the black king. These are explicit filters in the
current program, not yet consequences established from simpler instructions
(**D2**).

After a rule's own preferences, prefer a move along the moving piece's
current rank over a move that changes its rank. There is no general
nearer-the-centre tie-break in the current default program. Further choices
are not declared free by this draft (**D7**).

### M — mate

- **M1 Mate in one.** If mate in one is available, play it.

### P — the rook is not protected

- **P1 Connect directly.** If the rook can reach a protected square in one
  move, move it there. Prefer a square making a cage, and among those the
  smallest cage. Among equal cages, or if no candidate makes a cage, prefer
  the square nearest the centre: use Manhattan distance to the nearest of
  d4, d5, e4 and e5. If still tied, prefer the shortest rook move, then use
  the rank preference above (**D3**).

- **P2 Start an file-then-rank route.** If P1 cannot be played, consider protected targets
  in this order:
  1. the square on our king's file one rank towards the centre: towards
     rank 8 when our king is on ranks 1–4, towards rank 1 on ranks 5–8;
  2. the square immediately to each side of our king on its rank, considering
     the one with the smaller Manhattan distance from the rook first.

  Ignore targets outside the board. For each target, consider reaching it
  with two rook moves, first along a file and then along a rank; if that
  route is unavailable, consider first along a rank and then along a file.
  Both legs must be legal and safe against the present piece placement,
  and the first must not stalemate. Play only the first leg of the first
  available route. After Black replies, reassess from M1 (**D3**).

### C — the rook is protected

These rules also cover positions where no cage exists yet. They do not
require choosing a rank-play or file-play axis.

- **C1 All three pieces share a rank or file.**
  - If all three share a rank, move the rook one rank towards rank 8 when
    that rank is 1–4, or towards rank 1 when it is 5–8.
  - If all three share a file, move the rook one file towards h when that
    file is a–d, or towards a when it is e–h.

- **C2 Make a cage.** If no cage exists and a protected rook move can make
  one, play such a move, making the smallest available cage.

- **C3 Tighten.** If a protected rook move can make the cage smaller, play
  the move making it smallest. Equal results use the rank preference.
  The code actually compares a geometric rectangle measure here, without
  explicitly requiring a real cage before and after: see **D4**.

For the king moves in C4 and C5, keep our king next to the rook. If the rook
is one rank inside an edge and the black king is beyond it, do not move our
king onto that edge rank. If the rook is one file inside an edge and the black
king is beyond it, do not move our king onto that edge file. The program
applies this edge restriction even when no cage has been recognised (**D1**).

- **C4 Approach the edge opposition.** If an existing cage is only one rank
  high, the target is on the black king's file, on the rank immediately
  beside the rook's rank on the side away from the cage. Move our king to
  the qualifying square with the smallest Manhattan distance to this
  target, but only if that distance decreases.

  If the cage is only one file wide, the target is on the black king's rank,
  on the file immediately beside the rook's file on the side away from
  the cage. Apply the same distance rule. If both cases apply, use the
  rank case. If no qualifying step decreases the distance, continue to C5.

- **C5 King approach.** Among the qualifying king moves, excluding moves
  into the cage (**D1**), select the destination with the smallest Manhattan
  distance to the black king. On a tie, prefer moving along our king's rank.

  If that selected move reduces **king distance**, play it. Otherwise,
  if a safe rook move would leave White a mate in one after **every** legal
  Black reply, continue to C6. If no such rook move exists, play the selected
  king move, even if it does not bring our king closer. If there is no
  qualifying king move, continue to C6 (**D5**).

- **C6 Wait.** Consider safe, non-stalemating rook moves; the rook need not
  remain protected. Prefer moves after which every Black reply allows mate
  in one. Among those, or among all candidates if none has that property,
  prefer the move leaving Black the fewest legal replies. Next prefer the
  smallest geometric rectangle measure, then a move along the rook's rank.
  The rectangle measure and the fallback without a forced mate still need
  a human formulation or a replacement (**D6**).

## Questions to settle

The list is a working agenda, not a list of approved changes. In each case,
first settle what the player should do; then make the code and the short
instructions agree, and check all choices the instructions leave open.

### D1 — Use one cage definition throughout

The intended definition above requires both rook boundaries to hold. The
current implementation has different tests:

- `cage_size` and `cage_exists` reject our king inside the rectangle and
  certain blocked boundaries. Their helper `blocks_rook` tests whether our
  king lies strictly between the rook and the black king's corresponding
  coordinate; it is not a test of the whole boundary.
- `cage_after` rejects our king anywhere on either boundary facing the
  rectangle. This is stricter, but is not the ordinary default cage test.
- `in_rook_cage`, used by C5, checks the proposed destination against the
  rectangle, except when `blocks_rook` says the current boundary is blocked.
  It is not simply “preserve an existing cage.” C4 does not call this helper.
- The prohibition on king moves onto the outer rank/file is a separate
  geometric test; unlike C4's entry condition, it does not require a cage.

**Question:** Should every rule use the full-boundary cage definition? What
exactly may our king do when a boundary is already blocked, or when no cage
exists? Apply the answer consistently to recognition, creation, tightening,
C4 and C5. This is the first question to settle.

### D2 — Safety, stalemate and staying next to the rook

The current code explicitly rejects rook captures and stalemate. P1, C2 and
C3 finish with a protected rook; C4 and C5 keep our king next to it. P2's first
leg, C6 and mating moves need not leave the rook protected. Also, P is selected
whenever the rook is unprotected, not merely at the start of a game.

**Questions:** Keep these safety tests as player instructions, or replace them
with local rules that make them automatic? Keep returning to preparation
whenever the rook is unprotected, even if it already makes a safe cage?
The present draft keeps the program's restrictions; it does not import the
half-board method's guarantees.

### D3 — Preparation choices and file-then-rank routes

P1 currently ranks candidates by: real cage and smallest size, centre
distance, shortest rook move, then movement along the rank. Centre distance
is used among equal-size cages too, not only when no cage can be made.

P2 uses the centre-file target before the side targets, nearer side target
first, and file-first before rank-first for each target. Its second leg is
tested against the current black king position, not against every possible
Black reply. It stores no target to complete on the next turn.

**Questions:** Which of these preferences should remain required, and which
can be free? Is the nearest-rook preference needed in P1? How should we choose
between the two side targets in P2? Is “play the first leg, then reassess”
the intended human instruction?

These include the setup and side-order issues raised by earlier reviews.
Changing one deterministic tie-break to another does not establish that
either choice may be made freely on every turn.

### D4 — Tighten a real cage, and by how much?

C2 explicitly requires a cage. C3 instead uses `box_area_k`, which defaults to
`box_area`: the ranks and files beyond the rook are counted without testing
whether our king blocks a boundary or occupies the rectangle. If the black
king shares the rook's rank, the height is counted as eight; if it shares
the rook's file, the width is counted as eight.

The code selects the smallest resulting measure, not just any improvement.
Earlier reports said stricter cage tests made no difference on their tested
versions; that is not a fresh proof for the draft here.

**Questions:** Require a real cage before and after every tightening? Is
maximum tightening mandatory, or may the player choose any smaller cage?
Once D1 is settled, verify both the entry condition and all allowed
destinations rather than relying on the historical claim.

### D5 — Define the king approach and its priority over waiting

The default C5 selector uses **Manhattan distance, then a rank move**. It does
not use the old Chebyshev-then-Manhattan ordering, opposition as a tie-break,
or a general centre preference.

However, after selecting that destination, the program uses **king distance**
to decide whether to play the king move immediately or consider a mating
rook wait. It tests the selected move, not whether some other admissible
king move reduces king distance. The selected move need not reduce Manhattan
distance either. That distinction must not disappear under “approach.”

**Questions:** Keep this two-distance decision, or replace it with a simpler
human rule? When should a mating rook wait take priority? Should a king move
that creates a cage be preferred when none exists? The latter preference
exists only behind `QCAGEMAKE=1`; it is not on by default.

For C4, also confirm whether the rank case should take priority when both
dimensions are one, and whether its king moves need the same cage-boundary
restriction as C5.

### D6 — What exactly is the waiting move?

The current selector first prefers a forced mate on White's next turn,
then fewer immediate Black replies, then the geometric rectangle measure,
then a rank move. “Fewest squares” means **fewest legal Black replies** in the
first comparison, not smallest cage area.

If no king move qualifies, C6 can be reached even when no rook move forces
mate next turn. In that case it selects a safe, non-stalemating rook move
using the remaining preferences. It does not simply stop without a move.

**Questions:** Can the mate-next-turn test be replaced by a recognisable
position and a simple rook move? Keep the non-mating fallback, or give those
positions a separate instruction? Must we compare reply counts and rectangle
areas, or can ties be free? Do not describe this whole rule as “one step back,
then mate” without handling the fallback.

### D7 — Which choices are free, and what must be verified?

The current program returns one move. Once all its selectors are included,
the current full run reports no remaining best-key ties. That establishes
neither that the selectors are natural for a person nor that removing them
leaves all choices safe. If equal keys did remain, `qbest` would take the first
candidate in enumeration order; that is not a human instruction.
These counters also do not expose preferences already built into the order
of targets or candidates, such as ordering P2's two side targets.

**Questions:** For each rule, which preferences are essential instructions,
which are optional improvements, and which may be dropped? After each
decision, enumerate every move the prose permits and compare it with the
code. Then check every permitted White choice against every Black reply.
The existing fixed-choice result must not be presented as that guarantee.

**Basis for this draft.** The default paths in
[`quarter` and its helpers](../src/bin/krk_daniel.rs), especially
`quarter_setup_improved`, `quarter_setup`, `qtb`, `qbest`, the cage helpers,
`guarded` and `advance_ok`; the
[earlier quarter-board audit](krk-quarter-method-audit.md); and the
[earlier decision list](for-daniel-open-decisions.md). The latter two contain
historical descriptions contradicted by later changes. In particular, the
confinement widening and the general centre tie-break are off in the current
default code. Their old treatment as still-live unresolved additions has not
been copied into this draft. Authorship labels are not used to decide which
rules should remain.

The current program was rebuilt and its default `--quarter full` check rerun
while preparing this draft. That checks the existing program, not the
completeness or correctness of these provisional human instructions.
