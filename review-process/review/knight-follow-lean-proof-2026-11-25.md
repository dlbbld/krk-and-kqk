# Technical review of the Knight Follow Lean proof and the KRK reruns

Reviewed commit `9c0945cde9aed3669a752bd7415d86b1d32abd33` on `codex/post-0.7.0`. Rust runtime source identity `c2ae5cb5aed561e8`. Review date 2026-11-25.

## Knight Follow

I read the KQK chess definitions and Lean rules 0.1 through 4.2 against the written method. This included when the once-only opening applies, the diagonal and knight-distance exclusions in a valid cage, the guarded queen move in 2.2, resumption after Black's reply, the target test in 3.4 and the corner support square in 4.1. I found no discrepancy in the moves available to a player on the covered games. This was a technical review with project source available. The repository establishes the submitted definitions and results. The author's account of which files were seen before the first run cannot be reconstructed from Git.

A clean build of the reviewed source took 87.8 seconds on native Windows with Lean 4.36.0. Both universal theorems use compiled certificates. The witness theorem uses kernel reduction to replay one permitted 61-ply game from Kb1/Qa1 against Kd2 ending in 31.Qb7#. The universal theorem gives the upper bound of 31 and this one game establishes attainment.

Fresh Rust exports and Lean dumps reproduced the following results. Paired edges count a Rust edge again when it must also be checked against another Lean continuation.

| Method | Legal starts | Rust nodes | Rust edges | Reachable pairs | Paired edges | Maximum | Sum over starts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Knight Follow | 144,508 | 195,172 | 1,775,312 | 288,744 | 2,086,912 | 31 | 2,078,428 |
| KRK half-board | 175,168 | 242,840 | 1,100,296 | 313,336 | 1,401,624 | 37 | 3,178,180 |

Both comparisons returned zero differences and caught all four count/edge alterations. The independent python-chess replay of the Knight Follow Rust export also returned 144,508 starts, 144,508 conversions and a maximum of 31.

## Findings

**K1. The second stage can start without rule 2.1.** The Lean condition marks a continuation of `.toThree`, `.three` or `.four`. With Ka1/Qe2 against Kg1, for example, White can start in the target cage, play 1.Kb2 under 4.1 and receive 1...Kh1. No earlier 2.1 move is required. The finite certificate checks stage persistence and decreasing height throughout. The theorem stands. The history comment and proof README now describe the actual split.

**K2. A missing start flag or a repeated action can escape the original graph comparison.** The walk seeded only the roots present in the Rust input. A node reached from another start could therefore still count towards full node coverage after losing its own root flag. Both input parsers also used move/reply tuples as dictionary keys, allowing a later row to overwrite an earlier conflicting successor. I checked the raw inputs separately with [the supplemental checker](lean-reachable-inputs.py). The Rust roots matched the numbered Lean start boards in full. There were no duplicate move/reply keys in the Rust exports or the complete Lean dumps. The Knight Follow dump had 5,493,096 raw rows and the half-board dump had 2,408,128. The comparison script now checks equality of the root sets and rejects duplicate actions in either input at `aaf7492f`. A missing start and duplicate actions with conflicting successors were each rejected. These findings affect the original comparison's ability to diagnose malformed data. The actual comparison results and Lean theorems stand.

## Quarter-board

At the reviewed commit the quarter-board theorem covered 16 legal phase-five target cages. Independent chess replay reproduced the immediate mates and waiting lines, including Kb3/Rc2 against Kb1, 1.Rc3 Ka1 2.Rc1#. In disposable Lean controls the original had zero failing targets, changing the waiting square failed eight targets, and changing the mating line failed all sixteen.

The full-method quarter-board proof requested after the review is at `b2720ccf`. It adds both-turn history and mate within 36 from every legal start. A clean build passed all 83 jobs. The separate [quarter-board record](../../decisions/krk-quarter-lean-full-2026-11-25.md) gives the Rust comparison, certificate rejection test and reproduction commands. The manuscript at the reviewed commit reports the half-board Lean proof.
