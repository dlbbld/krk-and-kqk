# Review of the branch at f259dd8 — do the three methods state what their code states?

Reviewed 5 October 2026, at Daniel's request, on commit **f259dd8** of branch
`kqk-method`.  The question is the one put to `review05.md`: the instruction
documents are the method, the code is assumed to align with them, check whether
it does.

**Scope: all three methods.**  The twenty commits since `5c33fa6` restructured the
repository — 31,518 deletions, the quarter method rewritten again around five named
phases, `src/quarter/instructions.rs` folded back into a 626-line `src/quarter.rs`,
KQK extracted to `src/kqk.rs`, the binaries reduced to twelve-line entry points.
All three documents changed, so all three were read against their code:

| document | implementation |
| --- | --- |
| `docs/krk-quarter-board-method.md` | `src/quarter.rs` |
| `docs/krk-half-board-method.md` | `src/half.rs` |
| `docs/kqk-cage-knight-method.md` | `src/kqk.rs` |

**What was run.**  Not the harness: no `tests/evidence_harness.py`, no Python
validator, no `cargo test`, no doc gates.  The methods' own report modes — `audit`,
`moves`, `build-id` — and five read-only programs linked against the library and
kept outside the repository.  Each measured figure below says which of those
produced it.

## Verdict

**The code reflects the instructions.**  One substantive divergence, one
undocumented choice, one unreachable dead end, one dangling link.  Everything else
tested matched, including the documents' own numerical claims, which were
reproduced rather than taken on trust.

This is a different answer from `review05.md`, and the difference is real rather
than a change of standard.  The all-choice design now carries the free choices the
documents grant; there is exactly one cage definition; and every disposition in
[review05-response.md](review05-response.md) holds at this head — though that
response was written against an intermediate revision whose names
(`src/quarter/instructions.rs`, `QuarterPlay`, `quarter-free`) no longer exist.

## Findings

### R6-1 — [P1] KQK: C1 permits queen moves the instructions forbid

`docs/kqk-cage-knight-method.md:119` states the crossing rule without condition:
"the queen may not cross the black king's current file or rank — it must stay on
the same side of both — **unless** the queen already stands on an edge of the board
and already holds an L cage."

`src/kqk.rs:239` applies it only where a cage already exists:

    if has_cage && !can_cross && !same_side(queen, next_queen, black) {
        return None;
    }

So while C1 is *building* a cage, crossing is unrestricted.  **35,760 of the 72,108
positions C1 decides permit at least one crossing move** — at Ka1 Qc1 kb5 the queen
holds no cage, is not at L-distance, and Qa3 crosses the black king's file.

**Here the code is right and the document is wrong.**  Under the literal reading the
method stops being playable: **27,224 C1 decisions would have no permitted move at
all** — at Ka1 Qe1 kc2 the single permitted move crosses — and 8,536 more would be
narrowed.  The instruction needs a clause confining the crossing restriction to
positions that already have a cage.  The two sentences that follow it already single
out C2 and C4, which is what made the omission easy to miss.

### R6-2 — [P2] Quarter: B3's "smallest available cage" is never unique

`docs/krk-quarter-board-method.md:115` says "If B2 cannot be played and a king move
can make a cage, make the smallest available cage", and says nothing about equals.
**All 720 of the 720 positions B3 decides offer two or more equally small cages.**

`smallest_cages` retains them all, which is what the all-choice measurement needs,
so nothing is wrong on the board.  What is missing is the sentence a player needs.
The sibling wording in C2 was repaired by `07131d0`, and that repair is correct —
see the table below.  B3 was not covered by it.

### R6-3 — [P3] Quarter: a named rule can return no move, in four positions, none reachable

`push_moves` returns `(FR2, [])` when our king already stands on the final king
target and FR1 cannot shrink (`src/quarter.rs:463`).  That is the one-square cage:
our king on the final king target, the rook diagonally adjacent to the target
corner — **Kb3 Rb2 ka1** and its three rotations, four positions of the 175,168.

All four are Quick shapes, so Quick owns them at startup.  A forward search over
every legal start, every permitted White choice and every legal Black reply —
178,044 states — reaches **none** of them, so the gap never bites.  FR1 is what
prevents it: `(file_of(final_rook_target) - file_of(next_rook)) * direction >= 0`
forbids the rook to pass its final target, and so forbids it to build the
one-square cage.  R1 cannot build one either, needing two coordinate changes in one
rook move.

Two smaller notes on the same shape: a one-square cage satisfies both the rank-cage
and file-cage definitions, and the code reads it as a rank cage without the document
saying which; and `Play::rule_moves` infers R2's two-move manoeuvre from the
geometry — "every offered move reaches a shrink target on the rook's wall" — rather
than from which branch of R2 fired.  Both are sound here; neither is stated.

### R6-4 — [P3] One dangling documentation link

`docs/krk-half-board-prose-vs-program.md` cites `review/half-board-q1-extension-spec.md`,
which does not exist.  Every other `review/…` link in the README and in `docs/`
resolves.

## What was verified rather than assumed

Each row was checked at this source, not read from a record.

| claim | stated in | result |
| --- | --- | --- |
| quarter 175,168/175,168, mean 23.828210632, max 33, 178,044 states | [quarter-r2-verification.md](quarter-r2-verification.md) | reproduced exactly (`--quarter audit`) |
| half 175,168/175,168, mean 21.982188528, max 47, 242,784 states | `docs/krk-half-board-method.md:296` | reproduced exactly (`--half audit`) |
| KQK 144,508/144,508, mean 13.425969496, max 33 | `docs/kqk-cage-knight-method.md:10` | reproduced exactly (`kqk_daniel audit`) |
| runtime source identity `0b5038975c5b6243` | [quarter-r2-verification.md](quarter-r2-verification.md) | `build-id` matches, so the report's claims are pinned to this code |
| the three state counts | the reports and documents | an independent search reproduced 178,044 / 242,784 / 144,508 |
| Quick mates in at most three from every shape | `docs/krk-quarter-board-method.md:79` | 1,824 positions — Q1 432, Q2 576, Q3 816 — 0 exceptions |
| Q1, Q2 and Q3 entry shapes | the three pictures in the document | match the code's frames square for square |
| C2's smallest cage is unique | the intent of `07131d0` | 60,456 cage-branch decisions, 0 ties — correct |
| FR2 and FF2 king steps never tie | the intent of `e41a477` | 596 decisions, 0 ties — correct |
| the final targets "stay fixed while building the final cage" | `docs/krk-quarter-board-method.md:32` | 1,264 phase-four edges, 0 changes |
| CR5's target is "at knight distance from the black king" | `docs/krk-half-board-method.md:556` | 26,208 decisions, 0 exceptions |
| no rule gaps | implied by the phase discipline | 0 reachable states with no move, in all three methods |

The CR5 row is worth singling out.  The document gives two characterisations of the
target — the rank beside the rook's rank, and knight distance from the black king —
and they coincide only when the black king is exactly one line beyond the rook.  The
code implements the first.  The second looked like a documentation error until it was
measured: by the time CR5 is reached, CR1's "as far as possible" has already made the
two agree, in all 26,208 decisions.  It is not a defect.

## Rule-by-rule notes

Where the match is exact it is worth saying so, because `review05.md` could not.

* **Quarter.**  One cage definition: `cage_size` counts the inclusive rectangle, as
  the document's "including its bordering rook rank and file and the rook's square"
  now requires, and the king-exclusion test uses the same rectangle.  R2's three king
  cases are implemented as written, with the rook follow-up completed inside phase
  three.  The four mate rules compute the one prescribed move in all eight
  orientations and recognise the post-wait continuation, which the document
  authorises.  C2, C3, B2, B3, B4, R1 and R2 all return the complete permitted set.
* **Half-board.**  CR1 preserves the two different safety words the document uses —
  "a square the black king does not attack" for the tightening, "must not be
  capturable" for the optional switch — and keeps the switch optional by returning it
  alongside the continuation.  P1, P2 and P3 are selected by their own stated
  conditions, so the code's order is equivalent to the document's.  Q1 now places no
  restriction on the rook's square and relies on legality, exactly as the reworded
  text says.
* **KQK.**  M1's deadly-embrace preference, F1's target band — reproduced against
  both worked examples in the document, a6/b6/c6 and c8/c7/c6 — C2's crossing-must-shrink
  clause, C3's any-size L move, C4's priority over C2, the corner-only barred
  squares taken from the corner rather than from the black king, and K1/K2's
  unconditional refusal to enter the cage or its walls: all as stated.  R6-1 is the
  single exception.

## What would be worth settling next

1. **R6-1 is a decision for Daniel**, not a repair to make silently: either the
   crossing sentence gains "while you already have a cage", or C1 is restricted and
   something else must cover the 27,224 positions that would lose their only move.
2. **R6-2 needs one sentence** in B3, of the kind C2 already has.
3. The four FR2 positions in **R6-3** are harmless today because Quick owns them.  If
   Quick's entry set is ever narrowed, they stop being covered, so they are worth a
   note in the document rather than silence.
