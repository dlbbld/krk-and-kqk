# KQK interior cage size

Development verification, 2026-10-10. Runtime source: `3edcd7af1b1d79d8`.

Cage size now counts the interior squares, including Black's occupied square.
The queen's rank and file form the walls and are not counted. Our king must
still stay outside the rectangle including those walls. A valid cage has size
greater than two. The queen-safety requirement remains in the cage definition.

K2 creates a smaller valid cage without crossing Black's rank or file and
chooses the smallest resulting cage size. All tied minima remain permitted.

## Validity

`kqk_cage_size_check.py` independently enumerates all 80,980 safe cage
placements with python-chess attacks. Interior size greater than two agrees
with the former requirement of at least two squares not attacked by White in
every placement. The invalid placements comprise 20 size-one cages and 504
size-two cages. This includes the guarded diagonal-corner cages omitted by
the former four-picture wording, resolving review09's definition discrepancy.
M1 still tests mate directly without imposing a cage condition on its result.

## K2 choices and measurements

For White Ka1/Qb1 against Black Kf7, K2 now permits Qb6 and Qe4. Their interior
sizes are both 12 (6 × 2 and 3 × 4). Including the walls gave sizes 21 and 20,
so the previous measure permitted only Qe4. This is covered by an instruction
regression test.

The full runtime audit retains 144,508 / 144,508 legal starts mating under
every permitted White choice and Black reply, with no failures. Maximum length
remains 32 White moves. Mean longest line improves from 15.154122955 to
15.147977967 White moves. The longest start remains
`8/8/8/8/8/7Q/2k5/K7 w - - 0 1`.

The independent geometric instruction checker agrees on all 171,108 reachable
states and 470,352 White choices, including every next phase. It finds 1,168
K2 instruction states whose choices differ from the wall-inclusive measure;
1,432 states have two tied K2 choices. Phase one takes at most three White
moves and phase two at most two. Both documented sequences and the edge,
corner and phase-zero mating examples pass.

At verification, the shortened operational wording omitted explicit
first-applicable-rule priority and K2's final-cage exit handling. The later
2026-10-10 wording correction now makes K2 and F3 check for the final cage
immediately after White's move, then continue after Black's reply. This matches
the runtime's recorded phase completion. The first-applicable-rule priority
gap remains open.

## Reproduce

```text
cargo test --lib kqk
cargo test --test kqk_instructions
cargo build --release --bin kqk_daniel
target/release/kqk_daniel audit
python ../tools/checks/kqk_cage_size_check.py
python ../tools/checks/review07_check.py
```

The interior-count unit test and all KQK instruction tests pass. Formatting,
clippy for the affected library, executable and instruction tests, and the
whitespace check pass.
