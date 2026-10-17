# Review of the KQK quarter-board method

Reviewed commit: **e3d6088** (method `939fe6b`), on `kqk-half-and-quarter`.
Extended and measured at **f0d2325**. Runtime source identity
**75e2d951dee7d353**, built natively on macOS.
Reviewer: Claude Code. Date: 2026-10-17.

At Daniel's request this review also extends the controller to every phase.
The lasting results are in `decisions/kqk-quarter-complete.md`, which this
file summarises. I have seen the code, so this is not the isolated
instruction-only review that the publication gate requires.

## Verdict

The method is correct as written. It works, although the document called
itself a non-working draft that had never been tested. From all 144,508 legal
starts, under every permitted White choice and every Black reply, it mates
within **36** White moves, with a mean of 15.104 for per-start longest lines.
It produces no stalemate, no lost queen, no repetition and no position where
the rules give no move.

Three independent checks agree:

- the extended Rust controller;
- a model written from the document alone, which agrees with the controller
  on rule, move set and continuation in every one of the 293,936 states;
- python-chess replay of the graph.

The method can be delivered as a development draft. What remains are
simplifications, which are your decision, a few wording points, and the
publication gate's human and independent-review evidence.

## Q1 — controller extended (done)

The controller covered phases two to five only. `kqk::quarter::Play` now
adds:

- Z1–Z4 and B1–B3;
- every written continuation, including Z3's pending Z4 and R1's final-cage
  exit after Black's reply;
- `kqk_daniel --quarter` with audit and graph export;
- the replay tooling for the method;
- the method as the fifth in the continuation checker;
- five new Rust tests.

Codex's scoped finish, merged and reduction checks still pass.

## Q2 — simplifications (measured; your decision)

| proposal | effect |
| --- | --- |
| Drop Z2: enter phase zero only for opposition or the blocked knight case | every start mates; max 36, mean unchanged; R1 finds the same move |
| Drop phase two (A1) | every start mates; max 36; mean +2.3 |
| Forbidden cages → "a cage with an interior of two squares" | identical in all 3,136 placements |

Phase zero, B2, B3, R1, R2, R4 and L2 are each necessary. Removing any one
of them loses starts.

## Q3 — explicit B2 exit (wording)

B2's "continue with B1" meets an existing cage after Black's reply in 256
states. This is the H1 pattern from the half-board methods. Write "proceed to
phase two if there is a cage; otherwise continue with B1". The measured cost
is zero.

## Q4 — reading points (wording)

- **R1** lacks A1's and R2's "without crossing Black's rank or file". The two
  readings differ in 680 states, and both mate.
- **L1** "without going past": say whether landing on Black's line is allowed.
  The controller allows it. Both readings mate.
- **Final cage:** the text means confinement by the queen and the edges. The
  controller uses Black's actual replies. The two never differ in play.
- **Naming:** "outside the cage, including its walls" (L3, R3, R4) and
  "outside the inclusive rectangle" (M2) name the same set. Use one phrase.

## Q5 — code

There are no defects in the existing phase functions. Two small notes:

- With no move, the phase functions return placeholder labels (`R2`, `L1`,
  `M1`) with an empty move list. `Play` treats an empty list as a gap, so this
  is harmless. A distinct "no rule" value would be clearer.
- `tools/checks/kqk_quarter_one_line_check.py` describes the superseded F-rule
  model. Its docstring says so, but it still sits among the current checks.

## Not covered

- Human playability.
- The two independent instruction-only AI reviews.
- Native Windows execution.
- The simplification figures come from the document model, not from patched
  Rust builds; the model matches the controller exactly on the written method.
