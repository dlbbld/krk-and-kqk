# KRK half-board: king-only longest-start experiment — 2026-10-31

**Experimental diagnostic only. No playing instruction or production controller
has changed.** Daniel authorized starting with the longest half-board games,
optimizing only the king approach while retaining the rook rules.

## Result

All 60 selected starts have a current baseline value of **47 White moves**.
All 60 still have value **47** when a solver chooses the best king move at
every application of 2.R5/2.F5, against every Black reply and with every other
permitted White choice counted at its worst. The saving is zero in each case.

| Check | Adopted baseline | Experimental king oracle |
| --- | ---: | ---: |
| Selected starts | 60 | 60 |
| Starts with finite forced-mate value | 60 | 60 |
| Maximum over selected starts | 47 | 47 |
| Mean over selected starts | 47 | 47 |
| Reachable position-and-method states | 33,552 | 61,392 |
| White choices | 33,696 | 180,880 |
| Black-reply/terminal edges | 134,664 | 669,992 |
| States at the approach rule | 12,840 | 24,776 |

These are results for the selected worst-case starts, **not a new full-domain
average or a new full-domain measurement**. The roots were discovered in the
retained B0-adoption graph; every baseline value was then recomputed from the
current pinned implementation rather than trusting that graph's old values.

## Exact experimental boundary

Use the core half-board method, without optional direction switching.

- Keep phase entry, preparation, chosen direction, continuations, rule
  priorities and every rook action exactly as implemented.
- Only when production reaches 2.R5/2.F5, replace its prescribed king step
  with every legal king step that leaves the same held rank/file cage in
  place and leaves the rook unattacked or guarded by our king.
- Do not require approaching the existing target, reducing distance to it,
  or moving in any prescribed direction. The original step is included and
  its inclusion is checked at every such state.
- When the original rule would reach the waiting instruction instead, keep
  the waiting move. King alternatives are not introduced at that instruction
  or ahead of any higher-priority rook instruction.
- Minimize over the experimental king alternatives. Maximize over all other
  permitted White choices, including preparation and direction selection,
  and over every Black reply.

The resulting solver is a diagnostic oracle, not a proposed human playing
instruction. Simply allowing any of its king alternatives would not adopt
the solver's selection strategy and would not inherit its bound.

## What this establishes

Changing only the approach move within this action family cannot lower the
overall guaranteed maximum below 47 while preserving every other instruction
and permitted choice: the selected starts already force 47 even with optimal
king selection. Together with the existing baseline's 47-move upper bound,
this settles that specific worst-case question without a new domain-wide run.

This does **not** establish that the current approach is fastest in every
position, that its domain-wide average cannot improve, or that the rook rules
are optimal. It does not test changing the waiting rule, king moves ahead of
rook moves, different preparation choices, or axis switching. Those would be
separate experiments, not corrections adopted here.

The six retained example games pair baseline and oracle play from three starts.
All are legal 47-move mates; their rule counts agree in these samples. They are
witnesses, not the basis of the minimax result. Each sample was also checked
against a third occurrence of a board on either turn and a fifty-move claim.
No fresh exhaustive board-history audit of an adopted variant is claimed.

## Identity and verification

- Production base commit: `9033172` (full identifier in the receipt).
- Production runtime source identity: `111d899f16384bef`.
- Exact checker and retained-input commit:
  `9d6d73b7dfe7c34731f6008bf85f075b46b398b6`.
- The experiment links the production library without applying a source patch.
  Every runtime source file is checked against the base commit before recording.
- Checker and input SHA-256 values in the receipt normalize CRLF to LF. They
  are distinct from the runtime FNV identity and Git commit identifiers.
- Graph SHA-256 values identify the raw LF output generated in Ubuntu/WSL.
  These working graphs live under ignored `target/` and are reproducible from
  the retained source, checker and root inputs; their snapshots are not retained.

The Rust program builds the complete reachable graph from these roots and
solves the mixed AND/OR finite-mate attractor. A separate Python solver
recomputes every reported state value. Python-chess independently checks every
White move, every Black reply, captures, mates, stalemates and successor boards;
it also checks completeness of the experimental king alternatives. Negative
controls cover an escapable cycle, an adversarial cyclic White choice, a bad
terminal action and a cyclic Black reply hidden beside a terminal reply.

Validation used Linux/WSL, with Rust artifacts in `target/wsl-tests`. Native
Windows execution is not claimed. No full-domain search was run for this task.

## Retained material and reproduction

- [Root input](evidence/krk-half-king-oracle-2026-10-31/roots.json)
- [Results and identities](evidence/krk-half-king-oracle-2026-10-31/results.json)
- [Three paired example games](evidence/krk-half-king-oracle-2026-10-31/results.pgn)
- [Rust graph producer](../tools/checks/krk_half_king_oracle.rs)
- [Independent replay and solver](../tools/checks/krk_half_king_oracle.py)

From the repository root in Ubuntu/WSL, using the recorded base runtime files
and exact checker/input version:

```sh
cargo build --release --lib --target-dir target/wsl-tests
mkdir -p target/krk-half-king-oracle
rustc --edition=2024 -O tools/checks/krk_half_king_oracle.rs --extern krk_and_kqk=target/wsl-tests/release/libkrk_and_kqk.rlib -L dependency=target/wsl-tests/release/deps -o target/krk-half-king-oracle/solve
python3 tools/checks/krk_half_king_oracle.py --binary target/krk-half-king-oracle/solve --output target/krk-half-king-oracle/reproduced.json
```

The driver requires the checker and input bytes to be committed in the current
checkout. Later commits may contain the same bytes; the receipt records the
actual checker commit used. It refuses different runtime source. `--reuse`
skips graph production only; it still independently replays and solves both
graphs. No historical checker pin has been relaxed.
