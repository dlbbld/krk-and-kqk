# KQK quarter-board: complete written-method test

2026-10-17. Exhaustive development verification of the unconnected method,
including startup and every explicit phase handover. No playing instruction
was changed to obtain this result. This is an implementation/model check,
not an isolated publication review or a test of human usability.

## Retained inputs

Exact tested instructions, checker, dependencies and example exporters:
`b850624eb4a15d70ed8062af0714824fb3be9ca2`.
Runtime source identity: `723b420ac2528b59`.

The [results](evidence/kqk-quarter-full-method-results.json) record the full
commit, LF-normalized input hashes, runtime identity, environment versions,
move-count distribution, rule counts and a longest line. At recording time,
every measured input hash was verified against its retained Git snapshot,
and the runtime identity was reconstructed from the committed source bytes.
The tested instruction snapshot precedes the subsequent test-status wording
update; the playing instructions are unchanged.

## Scope and result

All 144,508 legal White-to-move KQK positions were included, with initial
half-move clock zero. Every permitted White candidate, including every tie,
and every legal Black reply was retained. Selection uses the first rule that
supplies a candidate. Startup is checked only at the beginning. B2/B3 return
to B1 even when Black has created a cage; other continuations follow the
written rule, without an automatic phase-result check or extra safety filter.

| Check | Result |
| --- | ---: |
| Legal starts / starts mating under every choice and reply | 144,508 / 144,508 |
| Reachable position-and-method states | 183,316 |
| Permitted White choices / Black replies | 482,544 / 1,736,648 |
| Move gaps, stalemates, queen captures and non-mating endings | 0 |
| Non-terminating continuations | 0 |
| Paths permitting threefold repetition, on either player's turn | 0 |
| Maximum White moves to mate | 36 |
| Maximum half-move clock at mate, starting at zero | 71 |
| Starts exceeding 50 White moves | 0 |

The [checker](../tools/checks/kqk_quarter_full_check.py) derives Z1–Z4 and
B1–B3 in Python. For A1, R1–R4, L1–L3 and M1–M2, it also compares each
reached move set and every reply with the Rust example exports. Python-chess
checks legality and terminal outcomes throughout. The complete production
Rust controller, including startup, has not been implemented; this result
establishes the full written-method model and the implemented components.

Termination is universal, with a worst-case bound: a successful choice cannot
hide a failing choice. Negative controls include a cycle, a gap beside a
successful branch and different permitted route lengths. An additional
threefold check tests paths between repeated physical boards, including Black
to move, rather than equating different phase contexts or treating a finite
game as automatically free of repetition. Synthetic controls detect threefold
on both turns and reject three occurrences that cannot lie on one path.

A [longest example](evidence/kqk-quarter-full-method-longest.pgn) starts
Kh8/Qb8 against Kd5 and ends with 36.Qg2#. Its complete replay ends at
half-move clock 71.

## Reproduction

Use an isolated checkout of the exact tested commit and install python-chess.
On Windows with the approved Ubuntu/WSL Rust toolchain:

```powershell
wsl -d Ubuntu -- sh -lc 'CARGO_TARGET_DIR=target/wsl-tests cargo build --release --examples && target/wsl-tests/release/examples/kqk_quarter_reduction > target/kqk-quarter-reduction-moves.tsv && target/wsl-tests/release/examples/kqk_quarter_finish > target/kqk-quarter-finish-moves.tsv'
python -X utf8 tools/checks/kqk_quarter_full_check.py
```

The checker requires the exports to match the current runtime source identity.
Its provisional outputs are under `target/`; these retained results belong to
the exact commit named above. Rust exports were built under Ubuntu/WSL and
replayed with Python on Windows; this is not native Windows Rust execution.
