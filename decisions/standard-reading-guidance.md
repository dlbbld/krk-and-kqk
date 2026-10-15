# Standard reading guidance for every method

Daniel requested this alignment and approved its qualifications on 2026-10-15.

## Adopted wording and placement

Above "How to perform the instructions", state that we play White's king and
rook or queen against Black's king, with White to move. Keep that setup outside
the reading section.

All five documents use the same two reading paragraphs:

> Start with phase zero. Enter a phase if its entry condition holds;
> otherwise skip it.
>
> Use the first rule in the phase that supplies a candidate. If it supplies
> several candidates, any may be chosen.

The four complete methods have identical notes: one pass supplies a move in
phases that play moves, and every permitted continuation mates within 50 White
moves assuming the half-move clock is zero in the starting position. The half-board axis-selection phase
plays no move. The unfinished queen quarter-board draft instead explicitly
states these as design goals not yet met: its known gaps and stalemate choices
remain unresolved.

Remove phase-specific startup and restart guidance from this section. The
individual rules carry their own actions and continuations.

Daniel clarified the clock terminology on 2026-10-15: this is an assumption
about the starting position's half-move clock, not a move counter or an
instruction to reset a clock. This wording clarification does not change the
measured moves or bounds. The retained documentation hashes below identify
the earlier wording at the cited commit.

## FR4's explicit continuation

The rook half-board FR4 had relied on the general instruction to restart at
FR1. Daniel specified the more precise local continuation:

> A check on rank 1 or rank 8 is mate. If the check is on another rank, then
> after any Black move, continue with FR2.

Daniel clarified this wording later on the same date: state the mating case
first and make the continuation conditional on a check on another rank.
The retained checker and documentation hashes identify the earlier wording;
the permitted nonmating continuation is unchanged.

This preserves all permitted play. After a nonmating FR4 check, Black must
leave the checked rank. It cannot move towards our king, which stands two
ranks behind it in opposition. It therefore stands on the rank next to the
rook, leaving no intervening rank on which FR1 could tighten the cage.

All 2,280 nonterminal FR4 reply edges confirm that FR1 supplies no move. The
continuation checker now permits FR2 through FR6 after FR4 and finds no gap.
The file-play rule FF4 is unchanged.

## Verification

Exact documentation and checker commit:
`c3935ad1bf9874ba927452d2061e418947785203`.
Runtime source identity remains `e36959685059f44d`; production code is unchanged.

Run:

```text
python tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release
python tools/doc_gates.py
```

[Recorded continuation checks](evidence/standard-reading-continuations.json)
identify the committed checker, LF-normalized documentation hashes, runtime
source and graph payloads. All four complete graphs and audits equal the
[retained baseline](evidence/kqk-quarter-fixed-finish-continuations.json).
Current universal maxima, assuming the starting half-move clock is zero, are:

| Complete method | Maximum White moves |
| --- | ---: |
| KRK half-board | 47 |
| KRK quarter-board | 36 |
| KQK cage-knight | 33 |
| KQK half-board | 47 |

The reading sections of those four documents compare identically, and all five
piece-and-turn statements appear above their reading sections. Document gates
pass. Validation used the existing Ubuntu/WSL binaries; no Rust rebuild was
needed because production sources did not change. This alignment adds no
publication-readiness or human-practice evidence.
