# KRK half-board instruction-model pairing, 2026-12-05

Measured commit: **`2f87a2b439ebcc5c32b008a9d37f8cd763d45de8`** on
`codex/post-0.8.0`. Runtime source identity: **`443117dacc17f82e`**.
Git commits, runtime digests and raw file hashes are distinct identities;
the [receipt](evidence/krk-half-instruction-model-pairing-2026-12-05/receipt.json)
holds the commit and the SHA-256 of every file the check depends on.

## Why

KRK quarter-board and KQK Knight Follow each had a model written from their
instruction document and paired with the program on every state. KRK
half-board had none, and the paper's coverage table said "no" in that row.
On 2026-12-05 Daniel decided that a general check which one method has, the
other methods have too, and asked for the half-board pairing.

The same gap showed in the rule-priority check: for half-board it does not
evaluate rule 2.R5/2.F5 or phase zero. A complete pairing covers the order of
every rule, so it closes that gap as well.

## What was built

- [The model](../tools/checks/krk_half_instruction_model.py) is written from
  the instruction part of the
  [method document](../docs/methods/krk-half-board-method.md) alone:
  definitions, "How to follow the instructions" and the playing instructions.
  It keeps the memory the text asks a player to keep: the rule or phase to
  resume, the playing direction, and the step of a manoeuvre.
- [The pairing check](../tools/checks/krk_half_pairing_check.py) walks the
  model beside the program's exported graph from every legal start. Each side
  keeps its own memory. At every paired state it compares the rule numbers,
  every permitted White move and every Black reply, requires that a mate comes
  from a move whose text announces mate, and compares the longest line
  computed from the model's own play with the graph's value.
- The live-check runner runs it as `krk-half-pairing`.

Claude Code wrote this development-model comparison. Codex audited its
coverage on 5 December and found that it accepted a duplicate starting
board. Claude fixed the issue and added a regression test in `1c5fc313`.
See the [audit and candidate recheck](codex-verification-checker-audit-2026-12-06.md).

## Result

| Quantity | Value |
| --- | ---: |
| Legal starts | 175,168 |
| Program states | 242,840 |
| Paired states | 313,984 |
| Transitions compared | 1,405,240 |
| Differences | 0 |
| Longest line | 37 |
| Sum of longest lines over the starts | 3,178,180 |

The model agreed with the program on its first complete run; no rule of the
model was adjusted afterwards. The paired-state count equals that of both
independent AI reviews and of the Lean comparison for this method.

Five rejection controls, each reported as a difference:

- the model waits where 2.R5 or 2.F5 applies;
- the model checks under 2.R4 before it evades under 2.R3;
- the model drops "or that our king guards" from 1.1;
- one rule number is changed in the graph;
- one move is removed from the graph.

With the new check all 21 live checks pass on a clean checkout of the
measured commit.

## Reproduce

```text
cargo build --release --bins
python tools/checks/krk_half_pairing_check.py --output receipt.json
python tools/live_checks.py --only krk-half-pairing
```

The first command needs a clean, committed checkout, because the check
compares its dependencies with Git. It takes about two minutes.

## What follows

The paper's coverage table reads "yes" for the instruction-model pairing of
all three methods, and Section 6 gives the three paired-state counts. The
[verification methodology](../docs/verification-methodology.md) names the new
check.
