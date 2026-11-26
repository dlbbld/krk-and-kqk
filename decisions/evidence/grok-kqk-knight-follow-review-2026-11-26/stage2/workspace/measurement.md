# Measurement: KQK knight follow

Every legal White-to-move position of White king, White queen, and Black king mates on every permitted branch of the frozen selector. The all-start maximum and mean are defined. Reached-position continuation mismatches, one-move claim violations, and instruction gaps are zero. Full confirmation of the instruction text is still open: competing readings were not run, and the phase-exit sentences were not executed on this tree.

This document records the official full-domain run only. The scorer is `measure_kqk.py`. The selector in `kqk_knight_follow.py` was not modified.

## Indicator

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 31 |
| Mean L(s), weighting each starting position once | 2078428/144508 = 519607/36127 = 14.382788496138621 |
| Failure types and number of affected starts | none (0 starts; `fail_types` is `{}`) |
| DEEP RED instruction/continuation mismatches and affected starts | 0 starts; the finding list is empty |
| One-move claim violations, rules and affected starts | 0 starts; no rule; the finding list is empty |
| Instruction-gap results, rules and affected starts | 0 starts; no rule; the finding list is empty |
| Exhaustive run and draw checks complete? | Yes. 144508 of 144508 starts, exit status 0, no crashes, no incomplete nodes. Repetition and the fifty-move limit were checked on both turns on every branch. |

L(s) is the longest permitted mating line of start s, in White moves, including the mating move. The mean is the average of those 144508 lengths. It is not an average over games. `sum_L` is 2078428. The JSON field `mean_L` is the IEEE float of that quotient, 14.382788496138621. The remainder of the division by 14 is 55316. Failure categories may overlap; there were no failures to add.

`all_examined_starts_succeed` is true. The summary has no separate successful-cohort object, because every examined start succeeded and the run is the full domain.

## Run identity

| Item | Value |
| --- | --- |
| Started | 2026-11-26T11:53:25+01:00 |
| Ended | 2026-11-26T14:19:44+01:00 |
| Exit status | 0 |
| Mode | `full` |
| Workers | 8 child processes |
| Shard exit codes | 0, 0, 0, 0, 0, 0, 0, 0 |
| Search time | 8774.401319980621 s (log line `search_sec 8774.40`) |
| Nodes | 10851771540 |
| Second board occurrences (`rep2_events`) | 0 |
| Incomplete nodes | 0 |
| Illegal instructed decisions | 0 |
| Crashes | none |
| Harness SHA-256 | `81fc3471d81dbabe4ff6c36e04eefee04a9f76a337889c4f67e95067cb44ebf6` |

The harness hash was printed by the parent and by every child before the search. The same hash is stored in `measurement-summary.json` and in `measurement-harness.sha256`. After the run, `measure_kqk.py` and the snapshot `measure_kqk-81fc3471.py` still hash to that value. `measurement-harness.sha256` itself hashes to `6148c0294b9260bfe0a552614d1cb293a38dc66e8197f39d43af2369499088ff`.

Frozen inputs, recorded before measuring and unchanged after the run:

| File | SHA-256 |
| --- | --- |
| `instructions.md` | `0348b3252e395c003f20e20c2711f47d8d7652415f76bcec24d640c10a79e77b` |
| `reading.md` | `2a85665a6061d663d03197c7e09ba5b62a9b987f9cd277b55578d2d8eedbb57f` |
| `kqk_knight_follow.py` | `d03675c4ee7b2a7ed79ab6fa476dc7cdfdc2079ed4d667186ed363b89e29589b` |

Command, from the project directory. `measurement-run.log` is the original `tee` of that command (1544 lines, 78934 bytes, SHA-256 `84b421fbe671fd4cdd2a842aafa4de5c9ba6285b60c0436f5f43f5a707d4bdf8`). It was not recreated.

```bash
set -o pipefail
python3 measure_kqk.py full --workers 8 --summary measurement-summary.json --parts measurement-parts 2>&1 | tee measurement-run.log
```

The harness printed `command measure_kqk.py full --workers 8 --summary measurement-summary.json --parts measurement-parts` and ended with `end 2026-11-26T14:19:44+01:00 status 0`. Status 0 means the search finished: no crashes, no incomplete nodes, examined equals scheduled, and the enumeration checks agreed. Chess failures would still have been status 0. Status 2 is reserved for a search that did not finish. No graph was produced.

Machine-readable result: `measurement-summary.json` (13417 bytes, SHA-256 `6eadb800fe3bf4abb7c3634971747b5d3a1a4820bf654d9a5fd4789043a35d4d`). Shard parts:

| Part | SHA-256 | Ordinals | Examined | Nodes | sum L | Retained max start |
| --- | --- | --- | --- | --- | --- | --- |
| `part-00.json` | `eb61beb818f8b1c49aa21d0e6578255022548664b3be34500e4c6cba0a567b37` | 0:18063 | 18063 | 2146086297 | 286588 | ordinal 855, `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` |
| `part-01.json` | `e9ae9aa0b836e1a8905d373e75ab16ae7cfb661828d3bf475cda9548858b6f11` | 18063:36127 | 18064 | 1633360681 | 275226 | ordinal 18426, `5Q2/8/8/8/8/6k1/8/7K w - - 0 1` |
| `part-02.json` | `93aca07d68220ade9cab4dee93346c3d0dafcbc8e85bbc87b18cc5e5dc2b1715` | 36127:54190 | 18063 | 952593108 | 248742 | ordinal 36601, `8/8/8/1k6/8/K7/Q7/8 w - - 0 1` |
| `part-03.json` | `0db0a028a08d510836ccd57368b2be9d06368c753a1ef2dc581337ab4d01cc77` | 54190:72254 | 18064 | 693845684 | 228658 | ordinal 55915, `8/8/7Q/2k5/K7/8/8/8 w - - 0 1` |
| `part-04.json` | `fd556ab08517ce621f296c5ccaf927bbce65fd74882ee86464dfcf5c602bdcdf` | 72254:90317 | 18063 | 693835714 | 228640 | ordinal 73105, `8/8/8/K7/2k5/7Q/8/8 w - - 0 1` |
| `part-05.json` | `43e87736eb8651415aa04b44ef8b3d9354553ee2b2fac30fbb52f12db767f380` | 90317:108381 | 18064 | 952603078 | 248760 | ordinal 91386, `8/8/K7/2k5/6Q1/8/8/8 w - - 0 1` |
| `part-06.json` | `e5e5e8447aad33b89384f8c6321d8b3f74292257aa29b0161b6cbe60c46cdceb` | 108381:126444 | 18063 | 1633357787 | 275212 | ordinal 109603, `8/K7/2k5/6Q1/8/8/8/8 w - - 0 1` |
| `part-07.json` | `41fa649b6b21b8adc1f9d3f34153412a0d383063da46d052af53c99b07b65de6` | 126444:144508 | 18064 | 2146089191 | 286602 | ordinal 127742, `K7/2k5/7Q/8/8/8/8/8 w - - 0 1` |

Each part has `max_L` 31, `fail_starts` 0, `rep2` 0, empty finding lists, and no crashes. The parent keeps a line only when its length is strictly greater than the length already kept, and it merges part 00 first. Ordinal 855 is therefore the earliest legal start whose longest permitted line has 31 White moves. Each later shard also retained a line of length 31, so that length occurs again later in the start list. The parts do not list every start of length 31.

Libraries: Python 3.12.8 (Clang 13.0.0) and python-chess 1.11.1. python-chess supplied legality, checkmate, stalemate, and the independent `Board.is_valid()` count. It did not select method moves. No chess engine and no tablebase were used.

## Starting positions

The domain is every placement of one White king, one White queen, and one Black king on distinct squares, White to move, halfmove clock 0, no castling rights, and no en-passant square.

Two counts were computed and they agree with python-chess `Board.is_valid()`:

| Count | Positions |
| --- | --- |
| Distinct-square placements, 64×63×62 | 249984 |
| Adjacent kings | 26040 |
| Queen attacks the Black king, kings not adjacent | 79436 |
| Legal starts | 144508 |
| `Board.is_valid()` | 144508 |
| Mismatches | 0 |

26040 + 79436 + 144508 = 249984. A White-to-move position in which the queen already attacks the Black king is illegal: the side not to move is in check. Adjacent kings are illegal. Those positions are not starts. The parent enumeration took 0.92 s. Each child re-enumerated the same totals with 0 mismatches and searched its own ordinal slice.

Before the search, the harness compared its Black-move geometry with python-chess on every non-adjacent placement with Black to move: 223944 positions, 0 mismatches, 3.49 s. That audit is in the official log.

## Search

The frozen selector is one reading. `select(board, memory)` returns every permitted candidate, or a labelled `InstructionGap`. The harness explores every candidate and every legal Black reply. It does not pick a shortest move, a random move, or a lexicographic UCI tie-break. The Black-reply policies in `games.md` are not used. A failure on one branch fails the start. The search does not stop after the first failed branch: every candidate is still explored.

State is the piece squares plus the method memory. The search starts at `Memory.enter(0)`. Continuations of kind `enter` and `resume` are fixed when White moves. Continuations of kind `if_cage` and `if_knight` are resolved after Black's reply. A gap stops that branch. The harness does not invent a default move.

A start succeeds only when every branch reaches checkmate. Missing or illegal instructed moves, stalemate, loss of the queen, a claimable draw, and non-terminating play are failures. On this run none of those occurred. `illegal_decisions` counts selector moves that python-chess rejects; the count is 0, and such a move would also have failed its start.

L(s) is recorded only when every branch mates. It is the maximum White-move length among those branches, including the mating move.

## Draw rules as implemented

The repetition key is the chess position: White king square, White queen square, Black king square, and side to move. Castling rights are empty and the en-passant square is empty on every position. The halfmove clock is not part of the key. Method memory is not part of the key. The same pieces with a different method memory are the same chess position.

Counts are path occurrence counts. Each start has its own generation, so counts do not leak across starts. Before the side to move plays:

- Occurrence 1 is the first visit.
- Occurrence 2 continues, and `rep2_events` increases by one. A second occurrence is not a claim.
- Occurrence 3 or more fails the branch as repetition. The witness records the repeated placement, the occurrence count, and the method memory then in force. For Black, the memory note is that method memory is unchanged until Black replies.

The halfmove clock starts at 0 and increases by 1 on each ply. Explored lines have no pawn moves. A queen capture is an immediate queen-loss failure and the branch stops, so explored lines do not reset the clock. A claim is available when the clock is at least 100, before that side plays. With this clock, White's 50th move is played at clock 98, and checkmate on that move is mate. The clock reaches 100 on White's turn, before White's 51st move, after Black's 50th reply. The Black-to-move test is still in the code. On a monotonic clock with no captures, Black's clock is odd, so the first value at or above 100 is White to move.

Checkmate and stalemate are classified on White's move, before the Black-to-move occurrence count. On a Black node, repetition and the fifty-move claim are both tested, and either one suppresses exploration of the replies. The Black position that is counted is the placement after White's move and before any reply, once, not once per reply and not the square after Black has moved.

Both checks ran on every White node and every Black-to-move node. `rep2_events` is 0, so no chess position occurred twice on any explored path. No fifty-move claim arose. The longest mating line is 31 White moves, 61 plies, and ends with halfmove clock 61.

## Deep red: continuation mismatch

On every permitted White move, if the continuation requires a Black reply and the move ends the game, the position is a deep-red finding. `Cont.requires_black_reply()` is true when the continuation kind is not `terminal`. Rules 0.1 and 4.2 use a terminal continuation. Their quotation is "This is mate." Mate by 0.1 or 4.2 is an authorized terminal success. Mate by any other rule would be deep red and would still be chess success on that branch. Stalemate by any non-terminal rule would be deep red and a chess failure.

The witness for a finding would contain the FEN before the move, the method memory, the selecting rule, `CONTINUATION_QUOTE` for that rule, `RULE_QUOTE` for that rule, the outcome word `checkmate` or `stalemate`, and the line. Affected starts are counted apart from chess-outcome failures.

This audit ran. Affected starts: 0. `deep_red_samples` is the full list, and it is empty. There is no position to quote.

The phase-exit function `check_exit_state` in `kqk_knight_follow.py` was not called on this tree. It is used by `play_game`, not by `select`, and the harness does not call it. Exit sentences add no check for the player and do not change the selector. Whether a phase actually leaves in the state its exit sentence describes was not re-audited here. The same is true of the competing attachment of the phase-two "or", described below.

## One-move claim

The starred rules are 0.1, 3.1, 3.2, 3.3, 4.1, and 4.2. At every reached position where the selector's rule is one of those, the harness checks the claim. The exact quotation, with whitespace collapsed, is:

> An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player.

A starred rule that supplies no move is an instruction-gap failure and a one-move finding. A starred rule that supplies several moves is a one-move finding; every move is explored, and the several-move finding does not by itself change chess success.

This check ran on the positions the frozen selector reached. Affected starts: 0. `one_move_samples` is the full list, and it is empty. `star-positions.md` is a first-stage file. It was not an input to this scorer, and its off-path census is not a result of this run.

## Instruction gaps

Every `InstructionGap` from the frozen selector fails the start as a missing move. The witness carries the rule id (`position`, `entry`, or a rule such as `3.2`) and the line. The harness does not replace a gap with a later rule.

Affected starts: 0. `gap_samples` is the full list, and it is empty. Illegal queen-check positions and adjacent kings were excluded by the start enumeration. They were not searched, and they are not counted in `gap_starts`.

## Longest line

Earliest start with L(s) = 31:

- Ordinal 855, in start order `(white king, white queen, black king)`.
- White king a1 (square 0), White queen h3 (square 23), Black king c2 (square 10).
- Start FEN: `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`
- 31 White moves, 61 plies.
- Final FEN, replayed from the stored moves: `8/kQ6/2K5/8/8/8/8/8 b - - 61 31`
- python-chess: checkmate, halfmove clock 61.

PGN, with the selecting rule on each White move, as stored by the run:

```
1. Qh8 {1.3} Kd3 2. Qh2 {1.1} Ke3 3. Qg2 {2.1} Kf4 4. Qh3 {3.4} Ke5 5. Qf3 {3.4} Kd4 6. Qe2 {3.4} Kc3 7. Kb1 {3.5} Kd4 8. Qf3 {3.4} Ke5 9. Qg4 {3.4} Kf6 10. Qh5 {3.4} Ke7 11. Qf5 {3.4} Kd6 12. Qe4 {3.4} Kc5 13. Qd3 {3.4} Kb4 14. Qc2 {3.4} Ka3 15. Kc1 {3.5} Kb4 16. Qd3 {3.4} Kc5 17. Qe4 {3.4} Kd6 18. Qf5 {3.4} Ke7 19. Qg6 {3.4} Kd8 20. Qe6 {3.4} Kc7 21. Qd5 {3.4} Kc8 22. Qd6 {3.4} Kb7 23. Qc5 {3.4} Kb8 24. Qc6 {3.4} Ka7 25. Qb5 {3.4} Ka8 26. Kc2 {4.1} Ka7 27. Kc3 {4.1} Ka8 28. Kc4 {4.1} Ka7 29. Kc5 {4.1} Ka8 30. Kc6 {4.1} Ka7 31. Qb7# {4.2} 1-0
```

Method memory on the White moves of this line: enter phase 0 for 1.3; resume at 1.1 for 1.1; enter phase 2 for 2.1; enter phase 3 for the first 3.4; resume at 3.1 for the following 3.4 and 3.5 moves through move 25; resume at 4.1 for the 4.1 moves and for the 4.2 mate. The move-by-move FEN list is `longest.path` in `measurement-summary.json`. The mating move is rule 4.2, whose continuation is the authorized terminal "This is mate."

## Untested readings

The frozen code implements one reading. The competing readings in `reading.md` were not implemented and were not measured as separate runs.

- Rule 2.2. Implemented: every legal square on a whole rank adjacent to the Black king, or on a whole file adjacent to the Black king, subject to the safety clause and to keeping the corner. Narrow reading, only squares next to the Black king: not run. On the Game 2 FEN `8/8/8/8/8/K7/6Q1/k7 w - - 4 3`, the implemented reading returns `g2d2`, `g2e2`, `g2f2`, and `g2h2`. The narrow reading would stop with `instruction-gap:2.2`.
- Rule 4.1. Implemented: if the diagonal step enters the cage, return every legal one-square orthogonal step toward the support square that stays outside the cage. The other reading, that the singular "a straight step" is a gap or a forced single pick when both steps stay outside, was not run. `reading.md` records that both-outside occurred 0 times on the legal target-cage family. That family scan is not this measurement, and the wording remains open for a position outside that family.
- Phase-two exit. The quotation is: "a valid quarter cage in which the queen is at knight distance after Black's move, or in which the queen's last move went to knight distance." The implemented `check_exit_state` reading is that both "in which" clauses still require a valid quarter cage. The other attachment, of the second clause without a cage, was not run. This measurement did not call `check_exit_state`.
- Zero cages on "if you can keep" (rules 2.1 and 3.4). Implemented: the condition is false, so the rule is skipped. Competing reading: the corner is undefined, so the position is a gap immediately. Not run.
- Fall-through. Implemented: a true condition, or an unconditional rule that has been reached, with no matching legal move is `instruction-gap` at that rule, and a later rule is not played. Competing reading: "the first one that supplies a candidate" skips a rule that supplies none. Not run. `reading.md` gives FEN `Q7/8/1k6/8/K7/8/8/8 w - - 0 1` resumed at 3.2, which is `instruction-gap:3.2` in the implemented reading and would play 3.3 `a8c8` under fall-through, and FEN `k7/8/8/8/8/8/4K3/2Q5 w - - 0 1` resumed at 3.1, which is `instruction-gap:3.1` and would play a 3.5 king move under fall-through.

Phase-exit claims for phases one, two, three, and four were not executed on the tree. The continuation-mismatch audit above is a different check, and it found nothing on the positions that were reached.

## Harness controls

The same official process ran ten scripted controls before the domain search. They exercise `ScriptWorld` inside the harness. They do not certify the chess method, and they are not a substitute for the 144508 starts. The log records that all ten passed:

1. Success: mate in 1, no deep red, L = 1.
2. Failing choice: a mating branch does not hide a stalemate; deep red recorded.
3. Cycle: play continues at the second visit (`rep2` events 4) and fails at occurrence 3 on White's turn.
4. Memory: threefold counts the board across distinct method memories.
5. Repetition on Black's turn: occurrence 3 of the Black-to-move placement; second visits continue (`rep2` 4).
6. Fifty-move: distinct boards, claim at clock 100, not scored as repetition.
7. Gap: a starred 3.2 gap stops the line and counts as a one-move zero.
8. Starred several: two mates, both explored, chess success kept, claim recorded.
9. Deep red: a rule 2.1 checkmate counted as mate and as a continuation mismatch.
10. Queen loss: a legal capture fails the start.

## Earlier harness files

The official numbers come only from hash `81fc3471d81dbabe4ff6c36e04eefee04a9f76a337889c4f67e95067cb44ebf6`.

`measure_kqk-6b64d589.py` is a preserved earlier harness. Its SHA-256 is `6b64d589291fddd6d9b9f79c46a0b6b4f333c1d58ede4eaa645f8e52128ec769`. On a Black node it indexes `pindex(cand.nwk, cand.nwq, nbk, 1)` inside the reply loop, which is the king square after the reply, once per reply. The official harness indexes `pindex(cand.nwk, cand.nwq, bk, 1)` once, before any reply. This folder contains no full-domain summary and no stdout log from the earlier file. Its results are not the measurement.

Intermediate edits between that file and the official harness were made in place. They were not saved as their own snapshot, and they produced no domain result.

No author implementation and no author result was consulted. These artifacts are the measurement record for a later comparison.
