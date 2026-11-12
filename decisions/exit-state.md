# Phase exit states

**Status, 2026-11-12:** the shared sentence was reworded, every exit state
says "checkmate" rather than "mate", and six KQK exit states gained
", or checkmate". See the
[decision record](krk-half-wording-and-switch-removal-2026-11-12.md). The
text below records the decision of 2026-10-24.

Decided by Daniel on 2026-10-24. Each phase's **Result** line becomes an
**Exit state** line, with one shared definition in "How to perform the
instructions" of all five methods:

> **Exit state** describes the position when a phase is left: after Black's
> reply to the phase's last White move, or at mate. It adds no check for the
> player.

The old word left open when a result is reached: after White's move or after
Black's reply. In the knight approach method, phase two's result "queen knight
distance or the final cage" held after White's move but often not after
Black's reply. Its exit state now reads:

> the final cage, or a cage in which our last move put the queen at knight
> distance. Black's reply may have left knight distance.

The other 25 exit states keep their wording. Play is unchanged.

## Verification

[`tools/checks/exit_state_check.py`](../tools/checks/exit_state_check.py)
writes each exit state as a predicate from the method documents, not from the
controllers. A phase is left when the next White move comes from another
phase's rule, or when the game ends. The check evaluates the exit state in the
position after Black's reply, or in the mated position, and confirms every
game end is checkmate. The KRK quarter-board mating task keeps the phase that
started it (Z1, C1 or B1) and must run to mate.

Graphs exported with `krk_daniel`/`kqk_daniel ... graph`, build
`9b4ca66b554ee70b` (`src/` as at `5085ff4`):

| Method | Graph SHA-256 |
| --- | --- |
| KRK half-board | `d2a6f20c17c94fb9fbeece6059ccecbddc3577b5db8325591b773b73bc726dc2` |
| KRK quarter-board | `8dd5fc78879ad4dfcf2ac45bd43c5faebc3b35857572cd1efdf49899c9acadfb` |
| KQK half-board | `31bef4d22b29f00379cd8b876bb5abe1697f9f4734b1ddb598755dbce5fbb56a` |
| KQK quarter-board | `cc7a10aedcd7e183ad66493fc0934ecb84a6ae0919e339b07c268104d064f79d` |
| KQK knight approach | `8ca85b58b5ea426d4c5bf749b6cc508bf11cd743b07058352d983678ad44c715` |

All 26 phases hold. Exits after Black's reply (A) and exits at mate (M):

| Method | Phase | Exit state | A | M |
| --- | --- | --- | ---: | ---: |
| KRK half | 0 | mate | 0 | 48 |
| KRK half | 1 | a cage | 408,424 | 0 |
| KRK half | 2 | mate | 0 | 328 |
| KRK quarter | 0 | mate (mating task from 1,824 start positions) | 0 | in task |
| KRK quarter | 1 | our king and rook connected, or checkmate | 639,872 | 136 |
| KRK quarter | 2 | a cage, or checkmate | 46,008 | 0 |
| KRK quarter | 3 | a one-line cage | 808 | 0 |
| KRK quarter | 4 | the final cage | 16 | 0 |
| KRK quarter | 5 | checkmate | 0 | 16 |
| KRK quarter | mating task | checkmate | 0 | 2,288 |
| KQK half | 0A, 0B | mate | 0 | 784, 16 |
| KQK half | 1 | a cage, or checkmate | 501,416 | 336 |
| KQK half | 2 | mate | 0 | 280 |
| KQK quarter | 0A, 0B | mate | 0 | 784, 16 |
| KQK quarter | 1 | a cage | 1,460,192 | 0 |
| KQK quarter | 2 | a smaller cage | 264,688 | 200 |
| KQK quarter | 3 | a one-line cage, possibly already the final cage | 12,504 | 0 |
| KQK quarter | 4 | the final cage | 3,608 | 0 |
| KQK quarter | 5 | checkmate | 0 | 48 |
| Knight approach | 0A, 0B | mate | 0 | 784, 16 |
| Knight approach | 1 | a cage that is not forbidden | 1,424,488 | 0 |
| Knight approach | 2 | the final cage, or a cage in which our last move put the queen at knight distance | 159,304 | 0 |
| Knight approach | 3 | the final cage | 2,472 | 0 |
| Knight approach | 4 | checkmate | 0 | 16 |

The KQK quarter-board phase two exit state also holds in its 200 mates.

Two observations support the chosen moment:

- With the old knight phase-two wording, 87,416 of the 159,304 exits fail
  after Black's reply, all of them K1 exits into phase three; none fails
  after White's move. In every failing exit a cage that is not forbidden
  remains.
- Some exit states hold only after Black's reply, from rules whose
  continuation waits for it, such as B2, B4 and C2: KRK quarter phase two
  320 exits, KQK half phase one 256, KQK quarter phase one 256, knight
  approach phase one 256. Checking right after White's move would wrongly
  fail these.

The per-method reports are in [`evidence/exit-state/`](evidence/exit-state/).
To reproduce, export a graph and run:

```text
python tools/checks/exit_state_check.py kqk-knight-approach graph.tsv
```
