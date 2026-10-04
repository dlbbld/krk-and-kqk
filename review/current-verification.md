# Current implementation verification — 2026-10-04

This records source `e2700c10f560eedf` before the provisional KQK corrections.
The [subsequent complete verification](provisional-verification.md) reports
the current corrected source. The results below retain their original meaning.

Both KRK methods guarantee mate from every legal starting position when every
instructed White choice and every legal Black reply count. KQK currently does
not: 14,576 starts can reach repetitions permitted by the written rules.
The full harness correctly fails its KQK guarantee check.

The checked runtime source identity is **`e2700c10f560eedf`**, covering all twelve
runtime files. These results include the confirmed F1 correction below. The
previous publication was commit `6cdd3b99c1b48b24c93bbc52dc2b3535fc033dc9`.
Historical measurements and PGNs have not been restamped.

## Complete measurements

Lengths count White moves and take the maximum over every allowed continuation.
The population is all legal White-to-move placements of the three pieces;
method memory is initialised separately for each start and retained in the graph.
Move-clock draw rules are ignored when measuring theoretical method length.

| Current method | Guaranteed mating starts / legal starts | Failing starts | Mean longest line over mating starts | Maximum over mating starts | Position-and-method states |
| --- | ---: | ---: | ---: | ---: | ---: |
| Half-board | 175,168 / 175,168 | 0 | 21.982188528 | 47 | 242,784 |
| Quarter-board | 175,168 / 175,168 | 0 | 23.828027950 | 33 | 176,652 |
| KQK | 129,932 / 144,508 | 14,576 | 12.184712003 | 28 | 144,508 |

KQK's 28-move maximum and mean apply **only to its guaranteed mating starts**.
There is no finite longest-line guarantee over the whole current KQK method.
The half-board mean averages legal initial placements, not all reachable
position-and-method states.

The independent graph checker replays every exported edge through python-chess,
checks the legal root population, distinct choices and complete Black replies,
and recomputes the all-successor maximum values. It verifies the moves exported
by the implementation. Rule fixtures and source inspection separately support
alignment of those move sets with the instructions.

## Checks performed

- All 30 Rust tests pass, including move-set, memory and board-geometry checks.
- Nine Python producer/replay/graph rejection controls pass.
- Both half-board illustration checks pass.
- Quarter-board Quick tests independently verify its exact 1,824-start union:
  952 mate in one White move, 684 in two, and 188 in three. Every retained
  shortest White choice and every legal Black reply satisfies the bound.
- Full independent graph checks pass for both KRK methods; 400 sampled longest
  games per method replay legally to mate.
- KQK's complete exported graph is independently verified, including its
  unresolved states. Its conversion check then fails, as it should. Separately,
  400 samples drawn **only from guaranteed mating starts** replay legally to
  mate and have lengths equal to their graph values.
- The recorded maximum line for each method independently replays to mate.
- All 848 KQK starts selecting F1 reach mate under every allowed choice, with
  a maximum of seven White moves.

The executed harness and independent replay checks use the WSL build. Native
Windows release executables also compile successfully. All three native
exhaustive audits match the checked WSL measurements exactly, and both builds
report the same runtime source identity. Windows Application Control initially
blocked startup (WinError 4551); the subsequent launch succeeded without any
policy or system change.

F1 still uses the previously flagged interpretation: every nearest legal king
step outside the cage by Chebyshev distance, including non-reducing detours
when blocked. Measurement establishes termination of that implementation; it
does not substitute for confirmation of the wording.

## Confirmed fixes applied

**F1 requires a valid cage.** It previously recognised a two-square finish even
when our king stood inside the geometric cage. For White Kc8/Qd6, Black Ka7,
this selected F1 but supplied no king move. The written cage definition already
excludes this geometry. F1 now first requires `valid_cage`; the position selects
C1 and offers both Qb4 and Qb8. A regression test fixes that contract. This
removes all 120 direct rule gaps found in the initial KQK graph.

**Quarter-board fixture compares the moves without depending on order.** Its
two lists contained exactly the same moves but were ordered differently.
The assertion now sorts both lists without deduplicating them, preserving
multiplicity. The method's moves are unchanged.

**Complete graph export is buffered.** Exporting millions of rows through a
redirected output was unnecessarily slow. Buffered output preserves the graph
and reports write failures through the command interface.

The corrected current KQK graph has no direct failed nodes: no missing move,
stalemate or queen capture. Its remaining failures all lead to cycles.

## KQK counterexamples under the current instructions

There are 136 cyclic strongly connected components: 128 involving C2 moves and
eight involving K2 moves. Each component contains two White-to-move positions.
All 14,576 failing starts can reach one of these components.

**C2 — White Ka1/Qh5, Black Kf6:**

```text
1. Qe8 Kg7 2. Qh5 Kf6
```

The full position repeats. Both queen moves retain an L cage and use the stated
edge-crossing exception. Both cages have size 21. The current instruction
allows these choices even though other choices make progress.

**K2 — White Kc2/Qh3, Black Ka2:**

```text
1. Kc3 Ka3 2. Kc2+ Ka2
```

The full position repeats again. At each White turn the corner exception bars
the available L-cage queen destinations, K1 has no reducing step, and K2 permits
the king move shown. Qb3+ from the initial position would be protected and build
a valid cage, but the current barred-square rule forbids it because Black is
one square from a1.

These are legal, instruction-permitted repetitions, not stalemates. Their
[checked PGNs](current-verification/queen-cycles.pgn) have the current source
identity. Keeping a preferred move or ignoring these branches would conceal
the failure and contradict the all-choice measurement requirement.

## Concrete instruction proposal — not adopted

Two changes have been independently verified in a separate copy of the source:

1. **C2 crossing:** “When using the edge-crossing exception to hold an L cage,
   the resulting cage must be strictly smaller.” All non-crossing L choices
   remain free. C4 retains its existing priority.
2. **Barred corner squares:** “The two knight-post squares are forbidden to the
   queen only while Black stands on the corner itself.” C4's final-cage
   preference still applies both on the corner and one square along either
   edge. The normal queen-safety and valid-cage conditions still apply.

The first change alone eliminates the C2 cycles; 16 starts still fail through
K2 cycles. Together the two changes give:

| Unadopted proposal | Guaranteed mating starts | Failing starts | Mean longest line | Maximum |
| --- | ---: | ---: | ---: | ---: |
| KQK with both instruction changes | 144,508 / 144,508 | 0 | 13.425969496 | 33 |

The proposal's runtime source identity is **`a740567747288c73`**. Its complete
graph independently passes the same legality, reply-completeness and maximum
checks. All 12 existing KQK rule/position tests pass. Another 400 longest lines,
including its 33-move maximum, replay legally to mate with the expected lengths.
Every newly available queen move still satisfies the ordinary cage/safety
conditions. No general stalemate filter, arbitrary tie-break or alternate
controller is added.

The [exact proposed code difference](current-verification/unadopted-kqk-proposal.patch)
is evidence for these two wording changes. It is **not applied to `src/kqk.rs`**.
Adopting it requires a decision about the playing instructions, because the
current code is required to retain all choices those instructions permit.

## Evidence and reproduction

- [Structured measurements, source identities and observed binary/graph hashes](current-verification/results.json)
- [Full current harness log, ending at the KQK guarantee failure](current-verification/current-harness-final.log)
- [Separate proposal graph and sample replay log](current-verification/queen-proposal-verification.log)
- [Proposal rule and position test log](current-verification/queen-proposal-fixtures.log)
- [Native Windows build/runtime status](current-verification/native-windows-check.log)
- Checked maximum lines: [half-board, 47](current-verification/half-longest.pgn),
  [quarter-board, 33](current-verification/quarter-longest.pgn),
  [current KQK, 28 among mating starts](current-verification/queen-longest.pgn),
  [unadopted KQK proposal, 33](current-verification/proposal-longest.pgn).

Rebuild the release executables and run `python tests/evidence_harness.py` with
python-chess installed. On the current implementation it must fail the KQK
conversion check after verifying its graph. Each executable's `audit` prints
the counts and lengths above; `audit` itself is a reporting command and its
process exit status does not certify full conversion.

To reproduce the proposal, use a separate checkout of this publication, apply
the saved patch there, rebuild, and run `python tools/kqk_validate.py --graph`.
The normal source-identity check then uses that checkout's changed source.
The large graph exports are regenerable; their observed hashes and byte counts
are recorded instead of committing them.
