# Comparison

The frozen independent selector was compared with the author's KQK half-board controller after the independent files had been copied and hashed. Neither implementation was edited. The independent measurement was not replaced.

On every legal start, and on every later position reached by an allowed White move and a legal Black reply, the two programs return the same moves and the same base rules. The all-choice lengths match. What differs is memory layout, rule labels at phase two and at the zero-move Z5 redirect, and several controller shortcuts that do not change a move on this domain.

## Result of the move comparison

| Check | Result |
| --- | --- |
| Legal starts | 144508 on both sides |
| Author states visited | 202836 of 202836 |
| Independent states paired with an author state | 249544 |
| States whose `(move, base rule)` sets differ | 0 |
| States whose legal Black replies differ | 0 |
| Mate, stalemate, or queen-loss disagreements | 0 |
| Starts that can reach a differing move | 0 |

A base rule is the phase-three or phase-zero id after removing an `S1->`, `S2->`, `S3->`, or `Z5->` prefix. `FR1` and `S2->FF2` are the same base rule `FF2`. The author label `Z6 Corner mate` and the independent label `Z5->Z6` are the same base rule `Z6`.

The pairing used equivalent states. An author `Play` value was compared with the independent `Memory` produced by the preceding move, not with a freshly cleared memory and not by requiring the same field names. Every author edge was followed. Where one author state was reached with more than one independent memory, those memories selected the same moves.

## Lengths

The author's `kqk_daniel --half audit` and the frozen independent measurement agree:

| Indicator | Independent v2 | Author audit |
| --- | --- | --- |
| Starts that mate on every branch | 144508 / 144508 | 144508 / 144508 |
| Sum of L(s) | 2782956 | 2782956 |
| Maximum L(s) | 47 | 47 |
| Failing starts | 0 | 0 |
| A start of length 47 | `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` | the same FEN |

The author prints the mean as `19.258144878`. That is `2782956/144508` rounded to nine decimals. The independent record keeps the fraction.

The two displayed lines of 47 moves share the first eight White moves and then follow different Black replies. After `8. Qb1`, the independent witness continues `Kc6` and the author line continues `Kc8`. Both replies are legal, and both lines have length 47. The selectors offer the same White candidates; the printers break the tie differently.

Author build id printed by the binary: `cb118d80c3a47924`.

## Agreements

- The legal domain is the same 144508 White-to-move KQK positions.
- Phase-zero entry, phase-one cage building, and phase-two axis choice produce the same moves. With one cage, that axis is played. With both, both directions are returned. With none, B1 through B4 are scanned in that order.
- B1's guard exception, corner knight-distance exclusion, and per-axis smallest cage agree in the moves they produce.
- Z1's candidates are every immediate checkmate. The author's `mate_moves` and python-chess `is_checkmate` returned the same set wherever Z1 applied.
- Phase three is scanned in the order 1, 2, 4, 5, 6, 7. There is no rule 3 on either side.
- Queen loss, stalemate, and checkmate end a branch on both sides. No branch ended differently.

Fresh-start example, from the shared length-47 position. Both return the two unattacked corners:

`8/8/8/8/8/7Q/2k5/K7 w - - 0 1`

| Program | Candidates |
| --- | --- |
| Independent | `B3 h3h1`, `B3 h3h8`, next rule `B1` |
| Author | `h3h1` and `h3h8`, label `B3 Go to a corner` |

## Representation

The author has no S1, S2, or S3 action. `Play::new` stores a rank axis, a file axis, or neither, and the move is labeled with the phase-three rule. The independent selector records the zero-move phase-two choice in the label and then plays phase three on the same turn. The chess move matches.

Paired states whose independent label carries a prefix:

| Prefix | Paired states |
| --- | --- |
| `S1->` | 50960 |
| `S2->` | 50960 |
| `S3->` | 16304 |
| `Z5->` | 8 |

These 118232 states are the whole representation count. No other label disagreed once the prefix was removed.

The eight `Z5->` states are the zero-move redirect. The instructions say that a king already on the support square continues with Z6 without moving the king. The independent label is `Z5->Z6`. The author `Finish` phase emits `Z6` directly. The queen move matches.

Example, reached only with corner memory, not as a fresh start:

`1k6/3Q4/1K6/8/8/8/8/8 w - - 0 1`

Black king a8, queen d7, White king b6.

| Equivalent state | Move |
| --- | --- |
| Author `Finish { corner: a8, rank: true }` | `d7b7`, `Z6 Corner mate` |
| Independent `next_rule=Z5`, `corner=a8` | `d7b7`, `Z5->Z6` |

The same squares with empty memory are a different state. Both programs then play `d7d8` under FR5 (`S1->FR5` on the independent side). The author CLI `moves` command shows that fresh-start FR5. It does not show the finish-phase Z6, because a fresh `Play::new` is not in `Finish`.

State counts differ for the same reason. The author graph has 202836 `(squares, Play)` nodes. The independent graph has 249544 `(squares, next_rule, direction, corner)` nodes. The extra independent nodes are finer continuation names sitting on author states that already agreed move for move.

## Code that differs from the written rules, without a different move

These are differences between `src/kqk/half.rs` and the instruction text. The independent selector follows that text, including the three wording choices already recorded in `reading.md`. None of them changed a candidate on a legal start or on a reached continuation.

**King approach square.** The instructions place that square on the neighboring line and require a knight's move from Black. `reading.md` keeps the square only when such a knight move exists. `half.rs` always steps one file or one rank toward the far edge and does not test knight distance. Across 79744 legal cage scans, those formulas name different squares 51520 times. The rule actually played on every one of those scans is earlier than rule 6.

Example: `8/8/8/8/8/8/3k4/KQ6 w - - 0 1`. White king a1, queen b1, Black king d2. The independent approach square on the file cage does not exist. The author formula names a3. Both play `b1b8` by FF2, because the one-step tightening square is attacked. The author graph labels it `FF2 Tighten cage square attacked`. The independent label is `S2->FF2`.

**Continuations after the check rules.** The instructions continue at FR6 or FF6 after FR4, FR5, FF4, and FF5. The independent memory stores that next rule. The author sets `Phase::Ordinary` and the held axis, so the next turn starts again at rule 1. On every reached position those two scans selected the same move. Whenever the independent continuation was rule 6, rules 1 through 5 supplied nothing.

**Z1 with no mate.** The instructions take the first rule that supplies a candidate. If the kings are in opposition and no move mates, the independent scan continues at Z2. The author returns the empty mate list and stops. No legal start was in opposition, had no mating move, and still had a later corner candidate.

**Z2 and Z3 geometry.** The instructions move the queen one square from the named origin (`Qc7` to `d7`, `Qb6` to `b5`, and the reflections) and use Z3 only when the White king occupies that destination. The author treats Z2 as any legal queen move onto the lock, choosing the lock by whether the queen is one rank from the corner, and treats Z3 as a queen move to the corner-relative square `(2, 2)` when that Z2 move is illegal. Phase-zero entry by knight distance puts the queen on the named origins, and the moves played from there matched.

**FR5 and FF5 wording.** The instructions say one square onto Black's line, to check, and they call an edge check mate. The author plays the queen onto Black's line from the opposition without a separate distance test or check test. The independent rule requires distance one and a check. The moves still matched. Mate and non-mate endings also matched, because both sides use the actual reply list: no replies plus check is mate, no replies without check is stalemate.

**A held axis with no cage.** If the stored axis no longer has a cage, the author returns no move. The independent wait rule can still move along that axis. No reached state did this, and there was no missing-move failure.

## Measurement procedures

The totals are the same. The checkers are not the same procedure.

The author solver marks a node failed on an empty instruction, an illegal instructed move, a stalemate, or a queen capture. A cycle stays unresolved and therefore fails. It does not apply the fifty-move rule or threefold repetition. The independent harness does both, on both turns, with method memory excluded from the repetition identity. That harness found 0 cycles, 0 threefold chains, and a maximum of 47, so the author's omitted draw tests do not change this domain's totals. The independent result stays the one in `measurement.md`. The author audit is a separate confirmation of the same lengths, not a replacement.

## What was not claimed

This comparison does not certify that the first reading was isolated. It does not say a person can play the method from the prose. It does not treat the latent controller shortcuts as tested on positions outside the legal KQK domain. The other author controllers in the archive, including the quarter-board and cage-knight methods, were not compared.
