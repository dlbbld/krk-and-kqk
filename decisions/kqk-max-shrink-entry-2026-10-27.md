# Knight Approach: one maximum shrink after phase one

Research requested by Daniel on 2026-10-27. **Not adopted:** neither Knight
Approach nor its production controller is changed by this experiment.

## Question and result

Would one application of KQK quarter-board A1, immediately after Knight
Approach's phase one, make its existing knight-distance preparation simpler?

Yes, the measured entry property is strong. After every permitted maximum
shrink and every legal Black reply, or after skipping an unavailable shrink,
there are 29,848 distinct nonterminal White-to-move positions. Classifying each
once, in the following priority order, gives:

| Result | Distinct positions | Share |
| --- | ---: | ---: |
| Final cage already present | 896 | 3.002% |
| One-line cage, not final | 4,952 | 16.591% |
| Queen already at knight distance, excluding the above | 9,416 | 31.547% |
| Queen can reach knight distance in one legal move, preserving the cage corner, excluding the above | 13,880 | 46.502% |
| None of the above | 704 | 2.359% |

The first four cases cover 97.641% of these distinct positions. **Every one of
the remaining 704 has Black in a corner and permits a direct legal queen move
to the final cage, preserving the same cage corner.** All 704 boards and all
their available direct-final-cage moves were separately checked with
python-chess and the retained document model, with zero mismatches.

These shares weight distinct resulting boards equally. They are not measured
frequencies in human games, nor percentages of starting positions. Overlapping
properties are recorded separately in the evidence's bit masks.

## Why the corner case matters

Start with Ka1/Qb1 against Kg7. The maximum shrink permits Qf5; Black can
reply Kh8. The queen on f5 is not at knight distance, and cannot reach it while
keeping a valid cage at h8. Qf7 and Qg6 would put the queen at knight distance
from the corner, which the queen-quarter-cage definition excludes.

The resulting cage is neither one-line nor final. However, **Qg5 creates the
final cage directly**. The original controller selects K2 here, and Qg5 is
one of its permitted choices. Thus the measurement does not show that maximum
shrink alone guarantees knight distance or a one-line/final cage. It shows
that its residual K2 cases all have a direct finishing move available.

## Exact experimental scope

The experiment preserves Knight Approach phase one's C1–C3 moves and
continuations. After that phase is skipped or left, attempt A1 once, with
KQK quarter-board's existing conditions: a strictly smaller inclusive-area
queen quarter cage, the same corner, and a destination guarded by our king or
not attacked by Black. Keep every tied minimum-area move. End at mate; after
any nonmating move follow every legal Black reply. If no shrink is available,
skip it without making a move. There is no repeated-shrink loop, extra
restriction on tied moves, or special preference for knight distance.

All 144,508 legal starts are covered. The union of possible caged entry boards
is exactly all 69,984 legal caged boards, since every such board is itself a
legal start. The checker also examines all 1,430,968 phase-one reply edges and
requires every caged exit to belong to this set. Its reverse reachability
calculation includes starts that initially have no cage.

Of the 69,984 caged entries, A1 is available in 62,680 and skipped in 7,304.
The checker follows 66,328 tied A1 choices and 132,912 nonterminal Black-reply
edges, with 120 mating White choices, zero stalemating choices and zero
queen-capture replies. Counts of choices and edges are not counts of unique
boards or starting positions.

Immediately after the shrink, before Black replies, the checker records
15,292 distinct boards: 9,848 have knight distance and 4,900 have a one-line
cage, including 912 final cages. These properties overlap, and the boards
include terminal mating choices. The main table instead measures the next
White turn, when a following instruction can actually be played.

Without the additional direct-final-cage option, 4,104 caged entries have at
least one outcome outside the first four table rows. Through phase-one
choices, 30,776 of the 144,508 legal starts can reach such an outcome;
113,732 cannot. These counts illustrate why the 97.641% board share is not a
universal guarantee or a starting-position success percentage. Including the
verified direct-final-cage possibility leaves no uncovered resulting board.

## What has not been established

This is an exhaustive local entry measurement. It does not adopt replacement
playing instructions, remove K1–K3, or check a complete replacement controller's
mate bound, repetition behavior or human usability. Any proposed new routing
and complete instructions need a separate decision and their own verification.
No fallback or continuation has been added to either method.

## Reproduction and identities

- Runtime source base: `9025d3aa6f2ebf121839a389f8505607e60aca2b`.
- Runtime source identity: `53d6f795a4f03cf9`.
- Exact checker commit: `56f320bf5988240983dee0144014e80d068a2f6a`.
- [Runner](../tools/checks/kqk_max_shrink_entry.py) and
  [Rust probe](../tools/checks/kqk_max_shrink_entry.rs).
- [Recorded results and all 704 exceptional boards](evidence/kqk-max-shrink-entry-2026-10-27.json).
- Result-file SHA-256, raw UTF-8/LF bytes:
  `7c922b63d270e3bdb84e25815a828244dfa16d37dd5a3731316ea6e0024cb8cf`.

The result records both checker SHA-256 values using LF-normalized UTF-8
source, the retained document-model hash, and the measured binary's SHA-256.
The runner reconstructs the runtime identity from all 22 source blobs at the
base commit, requires the current runtime files to match those blobs, and
requires both checker files to match their exact committed versions. It checks
these identities again at recording time and requires the compiled probe's
runtime identity to agree. The document model is likewise matched to the base
commit. No unretained source patch is involved; the experiment is the retained
probe calling the unchanged baseline library.

Run from a checkout containing the base runtime files and the exact checker:

```text
python3 tools/checks/kqk_max_shrink_entry.py --output target/max-shrink-entry-reproduced.json
```

Execution used Ubuntu through WSL, Rust 1.96.0 (`ac68faa20`), Python 3 and
python-chess/chess 1.11.2. Builds used the separate ignored `target/wsl-tests`
directory. Native Windows execution is not claimed; security settings and
native build artifacts were preserved. The Python comparison is another
implementation check, not a blinded independent AI review.
