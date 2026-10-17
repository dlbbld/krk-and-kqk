# KQK quarter-board: B2 exit and one-square R1 experiment

2026-10-17. Daniel kept Z2 and phase two A1, adopted the conditional B2 exit,
and asked to test R1 with only one-square queen moves. Forbidden cages,
the cage definition and L1 remain unchanged. The R1 restriction is tested
in isolation; it has not been adopted in the instructions or controller.

## Retained source

Base source and checkers: `ecf3da1bcd75988e4cafbf13213baa0e24703586`.
Base runtime identity: `335f467e92ac658b`.

The [results](evidence/kqk-quarter-b2-and-one-step-r1.json) identify the base,
[experimental patch](evidence/kqk-quarter-one-step-r1.patch) and LF-normalized
checker hashes. At recording time, committed source/checker snapshots were
checked against the measured inputs. Applying the LF-normalized patch to the
retained base reconstructed runtime identity `1c5cf604a50dbbf1`, matching the
isolated Rust build. Every reconstructed runtime file matched that build's
source, with CRLF normalized to LF.

## Adopted B2 continuation

After any Black move, proceed to phase two if there is a cage; otherwise
continue with B1. The controller remembers `AfterB2` and evaluates that
condition only in B2's continuation. B3 still continues with B1.

The complete Rust audit passes all 144,508 starts, maximum 36 White moves,
mean per-start longest line 15.104077283. All 3,888 B2 reply edges match
the written condition: 256 exits and 3,632 restarts. Negating the condition
flags all 3,888 edges. The continuation checker finds no gaps anywhere in
the current quarter-board graph. The focused Rust tests and Clippy pass
under Ubuntu/WSL. No native Windows Rust execution is claimed.

## Experimental R1

Keep the first applicable rule order and all existing instructions, but allow
R1's queen move only if its king distance is one: an orthogonal or diagonal
step. Minimum cage size and the forbidden-cage exclusion remain.

The [model probe](../tools/checks/kqk_quarter_one_step_probe.py) runs this variant
without changing production R1. It falls through to the existing R2–R4 only
when no one-square R1 candidate exists. It adds no move, filter or fallback.
The Rust experiment changes only the one distance condition in the patch.

Both checks give 144,508/144,508 mating starts, 293,128 states, maximum
**37 White moves**, and mean per-start longest line **15.531347745**.
The model finds no gaps, stalemates or queen captures, and every permitted
continuation terminates. The experiment did not repeat the separate full
threefold-history audit from the earlier written-method check.

Every adjacent geometric move making a one-line cage from a non-one-line
cage stays on the same side of Black's rank and file: 540 such moves, zero
crossings. This also follows from the geometry: one square cannot cross
Black's line without landing on it, and landing there would not be a cage.
A separate no-crossing restriction is therefore redundant for this variant.

## L1's perpendicular line

With Kc6/Qf7 against Kd8, phase four applies at startup and L1 plays Qd7 mate.
The queen stays on rank seven and lands on Black's d-file. This is the line
referred to in the review; it does not mean moving onto Black's edge rank.
No L1 rule change was made.

## Reproduction

From an isolated checkout of the retained base, build the release binaries
with the approved Ubuntu/WSL toolchain. Run `kqk_daniel --quarter audit` and
`tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release`.
Run `python -X utf8 tools/checks/kqk_quarter_one_step_probe.py` from the repository
root for the isolated document-model variant. For the Rust variant, apply the
LF-normalized retained patch in a separate checkout, build there and run the
quarter-board audit. Keep the experiment separate from the adopted method.
