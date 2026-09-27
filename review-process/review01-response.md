# Response to review01 — the half-board review of b22be3c

Written 28 September 2026, acting on [../review/review01.md](../review/review01.md).

**Follow-up:** [review02](../review/review02.md) found that the closure of finding 5
below was premature: some summaries still presented superseded rules as current.
Those remaining corrections and Daniel's subsequent Q1 rewrite are now recorded
in [review02-response.md](review02-response.md). The original response below is
retained as the record of what was claimed at that stage.

**Every one of the five findings reproduced here before anything was changed**, and
all five are now acted on.  The method itself did not change: 190,520 / 190,520
states (100.0000%), mean 21.817 White moves, worst 47, plus Q1's 48 roots each
mated in three.  `src/bin/krk_daniel.rs` was not touched, so the shipped binaries,
their digests and the 54 published games stand as they were.

The rule of this folder: a finding is not acted on until it has been **re-derived
independently of the report**.  Reading a reviewer's number and editing a document
to match it is how a wrong number survives a review.

## Finding 1 — the two-line hint was measured on the wrong policy

**Re-derived by reading the code**, not by trusting the report.  Two faults, both
confirmed:

- the `narrow` branch lived in the **stateless** `allowed_axis`, and the audit that
  published its figures called the stateless solver, which keeps no axis memory
  while the method does;
- inside that branch the depth-two switch was returned **before** `cross_is_smaller`
  was consulted, so it fired where the method offers no switch at all;
- and `moves_holding`, the stateful path, had **no** `narrow` case, so
  `AXIS=narrow krk_multi audit-stateful` silently measured the base method.  That
  one is visible from the outside: before the fix, `AXIS=narrow` and no override
  printed the same line.

**Action.**  The hint is now stateful, in `moves_holding`, and restricted to a
switch the base rules have already offered, from a cage deeper than two lines.  The
broad stateless branch and the `axis-narrow` mode are deleted rather than left to be
quoted again.  An implementation written here from the review's description
reproduces the reviewer's diagnostic executable to the digit:

    AXIS=narrow krk_multi audit-stateful
    189,968 / 189,968 states (100.0000%), mean 19.249 white moves, worst 39

**Withdrawn:** the published 19.804 and 41.  They are now named in the method
document as measured on a solver with no axis memory and a switch the method does
not offer.

**The lesson worth more than the numbers.**  This survived while the rules were
being checked three separate ways, because a *hint* is not a rule and nothing was
auditing it.  Both hints are now measured on the stateful policy, which is the only
footing the method's own figures use.

## Finding 2 — Q1's last step was ambiguous

A cornered black king stands on **two** edge lines, and "move the rook onto the
black king's line, at the edge" named neither.

**Re-derived** with [q1_edge_line_check.py](q1_edge_line_check.py), which builds the
48 roots from the geometry of the shape and the eight symmetries — not from
`krk_multi` — and uses python-chess for legality and mate:

    roots of the shape                          48
    forced Black replies (two per root)         96
    the intended third move mates               48
    the other edge line is legal but NOT mate   40
    the other edge line is illegal               8

**Action.**  Q1 now names the line the kings do **not** share, per the review's
recommended wording, and its first two moves say which line the rook travels along —
the rook has both a rank and a file, so "its own line" was doing no work.  The
worked example says which line is which and that the other one mates in none of the
40 positions where it is legal.

## Finding 3 — the 13,728 was mislabelled

**Re-derived by measurement:**

| Comparison | Differing states |
| --- | ---: |
| current program vs current transcription | 0 |
| `SWITCH=loose` program vs current transcription | 9,144 |
| `SWITCH=loose` program vs `PROSE=create` transcription | 13,728 |

So 13,728 describes the loose program against a **stricter reading Daniel did not
rule**, and 9,144 is the behavioural change the switch ruling actually made.

**Action.**  Corrected in the method document, in the prose-versus-program record
and in the `switch_bar` comment, each stating which pair of policies its figure
compares.

## Finding 4 — the stateful total moved by more than Q1's 48

**Re-derived cell for cell:**

| Switch policy | Q1 | states | mating |
| --- | --- | ---: | ---: |
| `SWITCH=loose` | `Q1=0` | 190,636 | 190,596 |
| `SWITCH=loose` | on | 190,588 | 190,588 |
| current | `Q1=0` | 190,568 | 190,528 |
| current | on | 190,520 | 190,520 |

190,636 → 190,520 is Q1's **48** roots **plus 68** axis-history states the switch
ruling makes unreachable.  The stateless 175,168 → 175,120 is exactly the 48.  Of
the 48, the ordinary policy failed in 40 and already solved 8 — the reason for
excluding the whole shape is Q1 owning it, not a claim that all 48 failed.

**Action.**  Recorded in the prose-versus-program record as Finding 9, with the
table.

## Finding 5 — stale present-tense statements

All five fixed:

- the method document's closing discussion still argued the **withdrawn** Finding 8,
  that the prose permits extra switch squares and every extra move mates;
- the check rule was called the method's only mate — **Q1** also ends in one;
- the preparation scope read 4,956 where it is now **4,908**, Q1 having taken 48;
- `choice-census` was still counting ties in P1's **withdrawn** proviso, where every
  square ties once no square is picked out, and reported a meaningless 200 of 240;
- the prose-versus-program record's summaries needed marking as historical where
  they described earlier configurations.

## What was checked after the changes

    krk_multi audit-stateful          190,520 / 190,520 (100.0000%), 21.817, worst 47
    krk_multi prose-cmp               0 differences over 275,472 states
    krk_multi corner-series           48 / 48 mate in exactly three, Black forced
    AXIS=narrow  audit-stateful       189,968, mean 19.249, worst 39
    AXIS=fast    audit-stateful       188,776, mean 16.648, worst 31
    krk_daniel selftest               passes; the file is untouched
    tests/evidence_harness.py         98 / 98

And the check that matters most, because it shares none of this repository's
helpers — **the reviewer's own script, run against this build**:

    .venv/bin/python review/review_b22be3c.py
    275,472 compared states, 0 differences; 48 Q1 mates;
    40 legal non-mating alternatives under the ambiguous final step

So the program, the transcription kept in this repository, and a coordinate reading
written independently of both now allow the same moves in every state.

## Still open, and it is Daniel's

Nothing in the review is unaddressed.  One thing in my response is a judgement he
should check rather than inherit: **Q1's wording change is mine**, taken from the
review's recommendation.  He dictated Q1's substance on 2026-09-27; this only pins
down which of the two edge lines the third move uses, and the human guarantee rests
on that step being unambiguous.
