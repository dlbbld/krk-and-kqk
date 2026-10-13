# Review of e5dbc0c — the rewritten half-board method

Reviewed 14 October 2026 at Daniel's request, on commit **e5dbc0c** of branch
`further-grinding`, "Refine KRK instructions and separate half-board
optimization". Runtime source identity **`3e945755b421909b`**. Scope: the **KRK
half-board method**, re-derived from the ground up rather than diffed against
[review14.md](review14.md) — the document was rewritten by 751 lines and
`src/half.rs` by 270, with every rule renamed, so a diff would have been the
wrong instrument.

[review15_check.py](review15_check.py) implements the whole method from the new
document alone — both cages, B1–B3, S1–S3, FR1–FR6/FF1–FF6 and the optional
FR0/FF0 — and compares it with the implementation over the whole reachable
domain, separately for the base method and the optimization. Four figures come
from patched builds and say so.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (60 tests), `krk_daniel --half
audit`, `--half-optimized audit`, both `graph` exports, `review15_check.py`, and
three patched builds.

## Verdict

**One defect, and it is serious.** FR0 and FF0 — the newly adopted optional
optimization — no longer state that the rook must not be capturable on its new
square. The previous wording said so in the rule. Following the rule text as it
now stands, **124,152 of 175,168 starting positions stop mating**: the rook is
simply taken. The implementation is right and the document is wrong (R15-1).

**Everything else checks out, and the restructure is good work.** Both the base
method and the optimization agree with an implementation written from the
document's words — **zero differences** across 241,680 and 240,880 states. Both
headline figures are exact: **47** White moves without the optimization and
**31** with it. The two corner sequences are exact over all 56 starts. The
simplified waiting rule and the promotion of the switch to an opt-in extension
are both faithfully implemented.

## Reproduced

| claim | result |
| --- | --- |
| base method: 175,168 / 175,168 mate, maximum 47, mean 21.982188528 | reproduced exactly |
| "the longest mate falls from **47 to 31** White moves" | `--half-optimized` gives maximum **31**, mean 16.770574534 |
| 241,840 states base, 241,040 optimized | reproduced |
| source identity `3e945755b421909b` | `build-id` matches |
| "one pass through the rules always provides a move" | **0** states without an instructed move, both variants |
| Q1 and Q2 each play a three-move sequence with one forced reply between | **56** starts, 28 per rule, all mate in 3, exactly one reply at each of the two intermediate turns |
| the document's rules against the implementation | **0** differences, base and optimized |
| 60 Rust tests, formatting, Clippy | pass |

## R15-1 FR0 and FF0 have lost the rook-safety requirement

The rules now read:

> **FR0 Switch to file play.** If you can make the smallest available file cage,
> tightening it if one already exists, and it is strictly smaller than the rank
> cage you could reach with FR1, or the existing rank cage if FR1 is
> unavailable, play it

Three conditions: smallest available, tightening an existing one, strictly
smaller than the same-axis alternative. The fourth is missing. The previous
wording carried it in the rule:

> This switch is optional; **the rook must not be capturable on its new square.**

`src/half.rs` still enforces it — `rook_safe(next_rook, black, king)` inside the
switch filter — so the implementation is sound, and **0** of the FR0/FF0 moves it
permits leave the rook loose. But the rule text is what a player follows, and in
**6,408** reachable positions the rule text as worded names a move the
implementation rejects.

Measured on a patched build that drops the safety test, i.e. plays FR0/FF0
exactly as written:

| | mating starts | longest |
| --- | ---: | ---: |
| FR0/FF0 as implemented | 175,168 / 175,168 | 31 |
| FR0/FF0 as worded | **51,016 / 175,168** | — |

**124,152 starting positions — 71% — stop mating.** The smallest example:

```text
White Ka1, Ra2, Black Kd3, rank play
```

Here FR1 can tighten, and FR0 as worded names **Rc2**: it makes a file cage,
that cage is the smallest available and strictly smaller than the rank cage FR1
could reach. It is also next to the black king on d3, and our king on a1 does not
guard c2. Black replies **Kxc2**. The implementation does not offer the move at
all; it plays FR5, `Kb1`.

The condition did not vanish — it moved into the explanations and changed from a
requirement into a permission:

> - B1 and the optional axis switch **may use an attacked square when our king
>   protects it**.

That sentence tells a reader what is allowed, not what is required, and it sits
390 lines after the rule. The fix is to put the old clause back into FR0 and FF0:
*the rook must not be capturable on its new square.*

Worth noting how this slipped through: the restructure split one rule into two
(CR1 became FR1 plus FR0), and the safety clause belonged to the half that became
FR0. The tests did not catch it because they test the implementation, and the
implementation never lost the condition.

## R15-2 FR4 and FF4 rely on a term defined only in an example

The rules now read "**If the kings stand in opposition**". "Opposition" is not in
the Words. Its only definitions are inside the examples, 390 and 560 lines later,
and they differ by axis — "Here opposition means the kings share a file with one
square between them" for rank play, and share a *rank* for file play. A reader
working from the instructions alone has no definition at the point of use, and
the natural chess reading of "opposition" does not say which axis.

The previous wording stated the geometry in the rule: "The kings stand on the
same file, two ranks apart, with the rook's rank between them."

The dropped second half — the rook's line between the kings — is required by the
implementation but turns out to be **harmless to omit**: on a patched build
without it the audit is unchanged, same state count and the same mean to nine
decimal places, so it does no work in reachable play. Only the definition of
"opposition" needs to move into the Words.

## R15-3 What landed well

Verified rather than assumed:

- **The switch as an opt-in extension.** Presenting the base method without any
  switch, and FR0/FF0 as an addition that takes 47 to 31, is a better answer than
  anything I proposed in review14 — the simple method stays simple and the
  efficiency is available to whoever wants it. Both numbers are exact, and the
  base method's 47 and the optimization's 31 reproduce my review14 measurements
  of "switch removed" and "switch compulsory" to nine decimal places.
- **FR6/FF6 simplified.** The old waiting rule had two cases turning on whether
  our king's file lay between the rook's and Black's. It now reads "to the edge
  file furthest from the black king, or one square inward if already there", and
  the implementation matches exactly. One fewer conditional in the hardest part
  of the method.
- **Q1 split into Q1 and Q2.** One rule with two cases became two rules, each
  with its own three-move sequence. Exact over all 56 starts.
- **"King target square" and "Moving our king towards a square" promoted to the
  Words**, which answers review14's R14-3.2: the target is now defined once,
  rather than described inside FR5.
- **Phase one reordered** so the productive rule, B1, comes first, and **phase
  two made an explicit no-move selection** (S1–S3) instead of a paragraph of
  prose about settling the axis.

## What was not checked

The quarter-board and KQK methods. The one-strip experiment module, which this
commit also touched. No human play was observed, so nothing here measures how a
reader fares with the new wording — which is the one thing that would have caught
R15-1, since a reader following FR0 literally loses a rook in the first game
where it applies.
