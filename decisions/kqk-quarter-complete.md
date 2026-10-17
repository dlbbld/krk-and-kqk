# KQK quarter-board: complete controller and verification

2026-10-17. Daniel asked for a full review of the unconnected KQK quarter-board
draft (written by Daniel with Codex), for the controller to be extended to
every phase, and for any other missing code. This is development work. It
does not pass the publication gate, which needs independent instruction-only
reviews and human practice.

## What was missing

The [instructions](../docs/methods/kqk-quarter-board-method.md) called
themselves a non-working draft whose complete method "has not yet been
tested". The controller implemented phases two to five as separate functions,
and Codex's scoped checks covered those phases. Nothing implemented phase zero
(Z1–Z4), phase one (B1–B3), or the continuations that join the phases, so the
method had never been run from a legal start to mate.

## Controller

`kqk::quarter::Play` now implements the whole text:

- **Phase zero:** Z1 plays any mate in one from corner opposition. Z2 shifts
  the queen from its knight square to the cage lock square. When our king
  occupies that square or its edge neighbour, Z3 plays the perpendicular step
  and Z4 the diagonal step to the other lock square.
- **Phase one:** B1 takes any queen move making a cage, excluding the forbidden
  ones; B2 enters an empty edge line; B3 goes to a corner.
- **Continuations:** each rule's written continuation is remembered.
  - "Proceed to phase n" enters the first phase from n whose entry condition
    holds.
  - "Continue with B1", "R1", "L1" and "M2" restart within their phase.
  - Z3's continuation leaves Z4 pending.
  - R1's continuation goes to phase five if there is a final cage after
    Black's reply, otherwise to phase four.
- **Gaps:** where the text supplies no move, the controller supplies none, and
  the measurement shows the gap.

The existing phase functions are unchanged. `kqk_daniel --quarter` provides
`audit`, `graph`, `game`, `moves` and `labels`. `tools/method_tools.py`
accepts the method again for python-chess replay. `tests/kqk_quarter_phases.rs`
covers Z1, Z2, Z3/Z4, B2/B3, and a move from every legal start.

## Result

| Check | Result |
| --- | ---: |
| Legal starts | 144,508 |
| Starts mating under every permitted choice and Black reply | 144,508 |
| Reachable position-and-continuation states | 293,936 |
| Longest line, White moves | 36 |
| Mean of per-start longest lines | 15.104077283 |
| States without a move, stalemates, queen captures | 0, 0, 0 |
| Phase-zero starts: Z1 opposition / knight distance | 376 / 456 |

So both stated design goals hold. One pass through a phase's rules always
supplies a move, and mate comes within 50 White moves from a half-move clock of
zero; the longest line is 36. Every rule supplies moves somewhere. Examples
from TASKS: Ka3/Qb2 against Kd1 mates within 11 White moves, and Ka1/Qb1
against Ka3 within 15, against Black's longest defence.

## Independent checks

- **Document model.** [`kqk_quarter_document_model.py`](../tools/checks/kqk_quarter_document_model.py)
  implements the method from the document alone, including its finishing
  table. Its chess mechanics were checked against python-chess on every legal
  start, White move and Black reply. Explored on its own, it gives the same
  293,936 states, the same per-start values, maximum 36 and mean. Compared with
  the controller's graph, rule, complete move set and continuation agree in
  **every** state.
- **python-chess replay.** `tools/method_graph.py` replays the exported graph
  independently: 144,508 of 144,508 roots mate, maximum 36.
- **Continuation checker.** [`explicit_continuations_check.py`](../tools/checks/explicit_continuations_check.py)
  now covers the quarter-board as a fifth method. All 17 rules' continuation
  texts match, and none of 2,087,424 edges leaves its written continuation.
  R1's final-cage branch is checked by its condition: 5,144 exits and 23,752
  restarts, and inverting the condition flags all 28,896.
- **Codex's scoped checks.** The finish, merged and reduction checks still
  pass with the extended module. The historical F-rule one-line checker does
  not apply to the current rules, as its own docstring says.

## Reading choices

The text leaves three points open. All readings mate everywhere.

- **R1** lacks "without crossing Black's rank or file", which A1 and R2 have.
  Read literally, R1 may create a one-line cage on the other side of Black's
  line. Adding the restriction changes the permitted moves in 680 states, with
  the same maximum and mean. The controller follows the literal text.
- **L1** "without going past Black's rank or file": the controller allows
  landing on Black's line. Read strictly, landing is excluded; the maximum is
  the same and the mean 15.110.
- **Final cage.** The text says the queen and board edges confine Black. The
  controller's `final_squares` uses Black's actual replies, which our king
  also affects. The two never disagree in reachable play: the R1 branch check
  above uses the queen-and-king form, and the document model the queen-only
  form.

## Simplifications measured

These were measured with the document model, which matches the controller
exactly on the written method. They are model results for Daniel's decision,
not patched Rust builds. The mean is over mating starts.

| Change | Starts mating | Max | Mean | Note |
| --- | ---: | ---: | ---: | --- |
| Written method | 144,508 | 36 | 15.104 | |
| Drop Z2 | 144,508 | 36 | 15.104 | phase zero only for opposition or the blocked case |
| Drop phase two (A1) | 144,508 | 36 | 17.434 | about 2.3 moves more |
| Drop Z2 and A1, explicit B2 exit | 144,508 | 36 | 17.434 | |
| Explicit B2 exit | 144,508 | 36 | 15.104 | 256 states continue with B1 while a cage exists |
| R1 without crossing | 144,508 | 36 | 15.104 | |
| Drop phase zero | 144,492 | — | — | 8 L3 stalemates, 8 gaps |
| Drop B2 | 144,396 | — | — | 112 states without a move |
| Drop B3 | 144,380 | — | — | 16 B2 stalemates |
| Drop R4 | 60,892 | — | — | 1,720 states without a move |
| Drop R2 / R1 / L2 | 43,768 / 29,940 / 34,128 | — | — | repetition |

For the variants that lose starts, maximum and mean are omitted: they cover
only the starts that still mate.

- **Dropping Z2** means phase zero is entered only for corner opposition, or
  with the queen at knight distance and our king on that knight square's cage
  lock square or its edge neighbour. For a plain knight-distance start, R1
  already plays the same finishing move.
- **The forbidden-cage list** names exactly the cages whose interior has two
  squares. That holds for all 3,136 placements of queen and Black that form a
  block, so "a cage with an interior of two squares" would be equivalent.

## Reproduction

- Controller and checkers: commit `f0d2325`. Runtime source identity
  `75e2d951dee7d353`. `kqk_daniel` SHA-256 `e432f26b…606caa0a`, built natively
  on macOS from that commit.
- Graph payload SHA-256: `683ef89001088ef7cf0043cfd7dd05209dfa3008ede3ffb8337c91749ff2fd6c`.

```
cargo build --release --bins
python3 tools/checks/kqk_quarter_document_model.py --output decisions/evidence/kqk-quarter-complete-model.json
python3 tools/checks/kqk_quarter_document_model.py --variant zero-without-Z2 --output OUT.json
python3 tools/checks/explicit_continuations_check.py --output decisions/evidence/kqk-quarter-continuations.json
```

The variant results are in [kqk-quarter-simplification/](evidence/kqk-quarter-simplification/),
one JSON file per variant, plus `combined.json`.

Checker SHA-256 values, UTF-8 with LF line endings:

- `kqk_quarter_document_model.py`: `ce106ce64a3e849a7882357b6972147ab56bc4ee59c1d1c01be4ceda6e2ce60f`
- `explicit_continuations_check.py`: `1ce84abae0a91b2188570e2267bba141ea29d93495eefba221f799f0943f8af6`

All 85 Rust tests and 47 Python tests pass, and formatting and Clippy with
warnings denied are clean.
