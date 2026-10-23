# KRK half-board measurement

Frozen before the search. Recomputed at the start of this run and again after it.

| File | SHA-256 |
| --- | --- |
| `instructions.md` | `F9C6BA6C45DB7F2714391435C0E3A3CFE0DD0D151122212B7DC861FACC134532` |
| `prompt.md` | `6B89B727FF758B9DB011A4408261538306A862335D9C3560631B426CBDC81227` |
| `reading.md` | `A846D9DFA24CD20E28B13D5D0B931ADC11446147ED3E9D10105782CF879D1F2D` |
| `krk_half.py` | `0F22265A231F98A4BF81BFA320D15E921F8D97FF9014BF7E98DE66C31874F0A7` |

End-of-run hashes match the freeze: True.

`prompt.md` is the stage-1 brief. The instruction input whose rules were implemented is `instructions.md`. The method source is `krk_half.py`. It was not edited for this run. The harness is `measure.py`, SHA-256 `712A326576AB26586B77910D6137C089891B3F395D5142E75ABD29521B52C8E5` at the time this file was written.

## How the starts were counted

White king, white rook and black king on three distinct squares, White to move, half-move clock zero, no castling rights, no en-passant square.

- Injective placements: 249984 = 64×63×62.
- Kings in contact (Chebyshev distance at most 1), rook on any other square: 26040. Counted here even if the rook also attacks the black king, so the next line does not include them.
- Kings apart, rook attacking the black king along a clear rank or file: 48776.
- Geometric legal starts: 249984 − 26040 − 48776 = 175168.

python-chess `Board.status()` on those geometric placements, with clock 0 and empty castling and en-passant fields, accepted 175168. White and black legal-move sets were compared with python-chess on every geometric start. Black replies in rook-check positions were compared on 48776 placements. Disagreements: 0.

## Search

Every geometric start was expanded. At each White turn the frozen `krk_half.drive` selector supplied every candidate and the remembered state stored with that candidate. Every legal Black king reply was applied, including a capture of the rook. Phase, rule, play and sequence step are part of the graph node.

A gap returned beside other candidates is a missing move on that branch. The branches that do have moves are still explored.

Graph size: 314640 nodes, 1408728 edges, 14 method states. Combined-state cycles: False. Topological order covers the acyclic nodes: True (314640/314640).

Repetition is the FIDE position: piece placement, side to move, no castling rights and no en-passant square. It is checked for the position White faces and the position Black faces. A draw by repetition is three occurrences of one of those positions on a single line. A combined-state cycle repeats forever, so those starts are also counted under repetition and the fifty-move limit.

A start is a repetition failure when one line reaches the same placement three times. The black-to-move projection is acyclic, so no line repeats a position Black faces. Sixteen white-to-move placements lie on a projection cycle. Eight of those occur under three method states; on the real graph none of those states can reach another, so the shared projection edges come from separate lines. The other eight occur under two method states, and the combined graph is acyclic, so a line visits them at most twice. Groups tested for a threefold chain: white 8, black 0. The repetition check is complete.

The fifty-move limit uses the clock from the start. A mating line has no pawn move, and a rook capture is itself a failure, so the clock equals the ply count. Mate on White's 50th move is a mate. A line of 51 white moves can be claimed drawn before that move. The limit is applied to every branch, and a shorter branch does not cancel it.

Fallback legal-move computations for placements outside the start table: 0. Selector exceptions: 0. Canonical Q1 start `5K1k/R7/8/8/8/8/8/8 w - - 0 1` has failure bits 0 and recorded length 3.

During the search, python-chess legal moves for each unchanging position were cached, and SAN generation inside the selector returned UCI. Move choice still comes from the frozen rules and from python-chess legality. PGN SAN below uses the original SAN routine.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) across all starts | 47 |
| Mean L(s), weighting each starting position once | 21.982189 (3850576/175168) |
| Failure types and number of affected starts | missing instructed move: 0; illegal instructed move: 0; stalemate: 0; loss of the rook: 0; fifty-move draw: 0; repetition draw: 0; non-terminating play: 0; white is checkmated: 0 |
| Exhaustive run and draw checks complete? | yes |

Failure counts overlap. A start may be in more than one type. The type counts are not a partition of the failing starts.

Longest line starts at `8/8/8/8/8/R7/2k5/K7 w - - 0 1` and takes 47 white moves. Ties between starts use the smallest packed placement.

```
[Event "KRK half-board measurement"]
[Site "C:/temp/grok"]
[Date "2026.10.18"]
[White "Frozen method"]
[Black "Every legal reply"]
[Result "1-0"]
[SetUp "1"]
[FEN "8/8/8/8/8/R7/2k5/K7 w - - 0 1"]

1. Ra8 {B2} Kb3 2. Ra2 {B1} Kb4 3. Rh2 {FR2 via S1} Kc3 4. Kb1 {FR5} Kd3 5. Kc1 {FR5} Ke3 6. Kd1 {FR5} Kf3 7. Ke1 {FR5} Kg3 8. Ra2 {FR3} Kf3 9. Rb2 {FR6} Kg3 10. Kf1 {FR5} Kh3 11. Kg1 {FR5} Kg3 12. Rb3+ {FR4} Kf4 13. Kf2 {FR5} Ke4 14. Ke2 {FR5} Kd4 15. Rh3 {FR6} Kc4 16. Kd2 {FR5} Kb4 17. Kc2 {FR5} Ka4 18. Kb2 {FR5} Kb4 19. Rh4+ {FR4} Kc5 20. Kc3 {FR5} Kd5 21. Kd3 {FR5} Ke5 22. Ra4 {FR6} Kf5 23. Ke3 {FR5} Kg5 24. Kf3 {FR5} Kh5 25. Kg3 {FR5} Kg5 26. Ra5+ {FR4} Kf6 27. Kf4 {FR5} Ke6 28. Ke4 {FR5} Kd6 29. Rh5 {FR6} Kc6 30. Kd4 {FR5} Kb6 31. Kc4 {FR5} Ka6 32. Kb4 {FR5} Kb6 33. Rh6+ {FR4} Kc7 34. Kc5 {FR5} Kd7 35. Kd5 {FR5} Ke7 36. Ra6 {FR6} Kf7 37. Ke5 {FR5} Kg7 38. Kf5 {FR5} Kh7 39. Kg5 {FR5} Kg7 40. Ra7+ {FR4} Kf8 41. Kf6 {FR5} Ke8 42. Ke6 {FR5} Kd8 43. Rh7 {FR6} Kc8 44. Kd6 {FR5} Kb8 45. Kc6 {FR5} Ka8 46. Kb6 {FR5} Kb8 47. Rh8# {FR4} 1-0
```


## Untested interpretations

Only the frozen reading in `reading.md` was executed. These recorded alternatives were not separate runs:

- B1 keeping only the globally smaller of the two cage types.
- Running B1 even after Black's reply has already made a cage.
- Restarting at Q1 on every White turn.
- A king target defined without the knight-move condition.
- "Farther" measured by king distance, with both ends kept when that distance ties.
- Holding the king outside both cages when both exist.
- Fixing the three corner-mate squares before Black replies.
- A waiting move that aims at the king target. FR6 and FF6 were executed as written, and the target sentence was not turned into a second rule.

No author result or author implementation was consulted.

## Command

```
python measure.py
```

The selector file hashed above is the one this command imports. Elapsed seconds: 69.3.
