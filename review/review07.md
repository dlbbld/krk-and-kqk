# Review of the branch at 2d53abb — the reworked KQK method against its instructions

Reviewed 6 October 2026, at Daniel's request, on commit **2d53abb** of branch
`kqk-method`, "Align KQK cage phases and add initial two-move corner mate".  The
question is the one put to `review05.md` and `review06.md`: the instruction document is
the method, the code is assumed to align with it, check whether it does.

**Scope: KQK only**, the method Daniel named as reworked.  `docs/kqk-cage-knight-method.md`
read against `src/kqk.rs`.  The KRK methods were not re-reviewed; the commit does not
touch them.

The rework is substantial.  The document is rebuilt around five phases, `src/kqk.rs` goes
from 390 to 619 lines, and the method now carries remembered state — a `Phase` — as the
two KRK methods already did.  The previous rule set (M1, F1, C1–C4, K1–K2, with a
deadly-embrace preference and a barred-squares table) is gone.

**What was run.**  Not the harness: no `tests/evidence_harness.py`, no Python validator,
no `cargo test`, no doc gates.  The method's own `audit` and `build-id` report modes, and
three read-only programs linked against the library and kept outside the repository.
Each measured figure below says which produced it.

## Verdict

**The code follows the instructions.**  Rule by rule — Q1, C1–C3, L1–L4, H1–H4, F1–F3,
M1 — the implementation says what the document says, and the three claims the document
makes about its own behaviour hold when measured.  Four findings, none of them a wrong
move on the board.

**`review06.md`'s R6-1 is fixed, and fixed the better way.**  The blanket crossing rule
that made the old document unplayable in 27,224 positions is gone.  Crossing is now
stated per rule: L1 and L2 forbid it, H1 is explicitly the only move that may cross, and
C1–C3 are silent and therefore unrestricted — which is exactly what
`cage_moves(…, allow_crossing, …)` implements.  The barred-squares table and the claim
"there is no stalemate test anywhere in the method" are both gone as well, replaced by
the `valid cage` definition.  The word "stalemate" now appears nowhere in the document or
the code, and there is still no stalemate test.

## Findings

### R7-1 — [P2] L3 and L4 decide nothing

Phase two's two king rules never fire: **0 of the 173,916** reachable
position-and-phase states.  L1 or L2 always supplies a move first.

`docs/kqk-cage-knight-method.md:102` presents them as live rules with nothing to say
otherwise, and line 189 sends a reader back to L4 as though it operated.  The
quarter-board document used to mark exactly this case — "Decides nothing now" — and the
same note is wanted here, or the two rules can go.

### R7-2 — [P2] Q1's explanation and Q1's rule disagree, and the code follows the looser one

The rule says "play the mate in at most two moves".  The explanation at line 157 says
"play a mate in one if available.  Otherwise move the queen onto the c3–h8 diagonal…
Then Qb2 is mate."

Measured: **all 376 Q1 starts have a mate in one.**  So the "otherwise" branch is never
needed, and in **all 376** the code also permits a non-mating first move — **2,912** such
moves in total.  At Kc1 Qd1 ka1 the permitted set is `Qa4#`, `Qd4`, `Qg4`, `Qd7`.  The
code satisfies the rule and contradicts the explanation.

[kqk-q1-verification.md](kqk-q1-verification.md) discloses this plainly — "including
two-move choices when a one-move mate exists" — so it is a known choice and not an
accident.  But the document defines the method, and as written it tells a player to
prefer the mate in one.  Compounding it, the KQK document has no equivalent of the
half-board document's sentence at `docs/krk-half-board-method.md:310` — "The examples
illustrate the short instructions; they do not introduce extra…" — so its Understanding
section reads as normative.

This is also what moved the figures: the mean rose from 13.425969496 to **14.955158192**
White moves while the maximum fell from 33 to **32**.

### R7-3 — [P2] four of the five new verification reports are stale, and none of the five is indexed

`review/README.md` still carries exactly one KQK entry, `kqk-module-extraction.md`.  The
five reports added in this commit carry five different source identities, and only one
matches the build:

| report | source identity | status |
| --- | --- | --- |
| [kqk-q1-verification.md](kqk-q1-verification.md) | `58c9b6dc80cdd96a` | **current**, and the one `README.md` cites |
| [kqk-five-phase-verification.md](kqk-five-phase-verification.md) | `065fcd1b73b1a5a0` | superseded |
| [kqk-phase-verification.md](kqk-phase-verification.md) | `c6bca63ecd91d6b0` | superseded |
| [kqk-cage-size-verification.md](kqk-cage-size-verification.md) | `f72804aa13240bfd` | superseded |
| [kqk-no-shortcut-verification.md](kqk-no-shortcut-verification.md) | `9c6dea06582f61fa` | superseded |

Nothing in the four says so.  `kqk-five-phase-verification.md` still names a rule **H5**
that no longer exists and reports **234,564** reachable states against the current
173,916.  The repository has a convention for this — `review05.md`'s historical banner,
and the "This is a historical report" labels in this index — and it was not applied.

### R7-4 — [P3] "opposition" is used but never defined

Q1 says "our king is in opposition" and the Words section does not define it.
`corner_opposition` means precisely two squares away along a bordering edge, which the
quarter-board document spells out as "with one square between the kings".

## What was verified rather than assumed

| claim | stated in | result |
| --- | --- | --- |
| 144,508 / 144,508 mate, 0 failing, mean 14.955158192, max 32 | [kqk-q1-verification.md](kqk-q1-verification.md) | `kqk_daniel audit` reproduces it exactly |
| 173,916 reachable position-and-phase states | the same report | an independent search over all starts, every permitted choice and every legal reply: 173,916 |
| runtime source identity `58c9b6dc80cdd96a` | the same report | `build-id` matches, so the report is pinned to this code |
| no rule gap | implied by the phase discipline | **0** reachable states with no permitted move |
| "This phase takes at most three White moves" | phase one, line 75 | worst case **3**, and tight: attained at Kc2 Qg4 ka3 |
| "H1 always shrinks the cage" | line 182 | **9,224** permitted H1 moves, **0** not strictly smaller — and 9,224 matches the report's own count |
| "exactly 376 legal Q1 starting positions" | [kqk-q1-verification.md](kqk-q1-verification.md) | 376 |
| the a1 corner table — invalid-cage queen squares b3 and c2, bands a3/b3/c3 and c1/c2/c3 | line 209 | matches `target_band` and `valid_cage` square for square |

## Rule-by-rule notes

* **The cage.**  `Cage::size` counts `(right−left+2)(top−bottom+2)`, the rectangle
  including the queen's rank, file and square, as the Words require; the module's own
  unit test asserts that this equals the number of squares `contains` accepts.
* **Valid cage.**  `valid_cage` implements each clause of the definition separately: at
  least two squares of the cage unoccupied by White, not adjacent to our king, not
  attacked by the queen — and Black's own square counts, because White to move means it
  is not attacked.  This is what replaced the barred-squares table, and it is a cleaner
  statement of the same thing.
* **Phases.**  `starting_phase` reproduces the document's four entry conditions in the
  document's order.  The instruction "after reaching an L cage, remain in phase three
  even if Black steps out of knight distance" is carried by `advance` rather than
  re-derived from the board, which is what makes it true.
* **H3 and H4 use different measures** — Manhattan for the march, king distance for the
  hold — and the document says exactly that, in both the rule text and the explanation.
* **F1–F3 keep the queen fixed** and keep our king outside the cage, as phase four
  states; `king_steps` enforces both.
* **M1** has no preference among mating moves, and neither does the document any longer.

## What would be worth settling next

1. **R7-2 is a decision**: either the explanation drops "if available" and the two-move
   licence stands, or Q1 is narrowed to the shortest mate — which would return the Q1
   starts to one move and lower the mean.
2. **R7-1** wants one phrase, or the removal of two rules.
3. **R7-3** wants the index updated and the four superseded reports marked, which is
   housekeeping rather than a decision.
