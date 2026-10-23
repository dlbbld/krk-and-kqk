# Phase-zero form adoption review

Reviewed instruction/test commit: `ce2f8181fdd5393b4bfc96e5564f4cdcf29e77ae`.
Verification/checker commit: `0f3e6ad9748d0aaee040a38a8d6b35667ea0e38c`.
Runtime source identity: `834c26417cb870e3`. Date: 2026-10-23.

## PZ1 — Approved common form implemented

All five phase-zero sections state explicit entry conditions and actual
results before their ordered rules. No final-rule fallback duplicates the
common phase-entry scan. KRK quarter-board Q1 retains its full condition for
the existing C1/B1 named-rule calls. No later calls or automatic rescans were
added, and active sequences/tasks keep their step and remaining allowance.

## PZ2 — Corner reminder placed beside both manoeuvres

Queen half-board and quarter-board both place "Remember Black's corner for
Z4" in Z3 and identify the original corner in Z4's example. Their existing
blocked-square tests and continuations are preserved. Half-board's phase-zero
result is mate; quarter-board's is mate or a final cage followed by phase five.

## PZ3 — Shared guidance aligned

All five "How to perform the instructions" sections are identical. The
first-applicable-rule paragraph explicitly describes entry, and the note now
says that whenever a phase is entered, one pass through its rules provides a
move. Named-rule continuation behavior is unchanged.

## PZ4 — Verification and lasting record

The exhaustive entry test compares every legal starting placement in each
material domain against the written coordinate conditions: zero differences,
with phase-zero counts 56, 1824, 392, 832 and 832 in method order KRK half,
KRK quarter, knight approach, KQK half, KQK quarter. Runtime source blobs are
unchanged. The complete continuation check passes all five graphs and its
negative controls, covering 8721312 nonterminal continuation edges.

The continuation checker needed maintenance for available Windows binaries,
the removed fallback sentences and the previously approved R3 wording. No
production controller was changed. All 101 Rust tests passed natively on
Windows, along with 59 Python tests, formatting, document gates and all five
instruction-only exports. This is regression validation, not another
independent AI review or human-practice evidence.

The lasting adoption, exact identities, receipts and reproduction instructions
are in [the phase-zero form record](../../decisions/phase-zero-form.md).
The discussion draft is removed; only later phase-zero reference proposals
remain open in TASKS.md. No additional method correction was adopted.
