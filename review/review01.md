# KRK half-board review — b22be3c

Reviewed 27 September 2026. Scope: the half-board instructions and their correspondence with the program, including Q1, axis memory, switching, and the advertised optional hints. Quarter-board and KQK are excluded.

## Conclusion

The ordinary P/CR/CF rules now have strong exhaustive evidence of correspondence with the implementation. The stateful guarantee of mate within 47 White moves reproduces. The intended Q1 sequence also works in all 48 of its starting positions, and those positions cannot subsequently be entered through the ordinary method.

However, I would not yet approve every claim in the document: the two-line-cage hint is measured using the wrong policy, Q1's final destination needs clearer wording, and some current numerical statements and summaries are stale. None of these findings disproves the main ordinary-method 47-move result.

No production source or method document was changed during this review.

## Findings

### 1. The published two-line-cage hint figures do not measure the stated hint within the method

The method document publishes an average of 19.804 and maximum of 41 for taking an offered switch to a two-line cage (lines 250 and 371–375).

There are two problems in its measurement:

- `krk_multi axis-narrow` calls the stateless `method_acts` solver (source lines 2468–2472), whereas the human method remembers the chosen axis.
- In `allowed_axis`, the special `narrow` branch returns a switch to depth two before checking `cross_is_smaller` (source lines 612–618). Thus it can switch even when the held axis can itself be tightened to depth two or better. That is not an offered optional switch under the main method.

A full comparison found **3,600 stateless positions** where the narrow variant offers a move excluded by the base method. An example is FEN `8/6k1/8/8/8/8/8/KR6 w - - 0 1`: the existing file cage can itself be tightened to depth two, so a depth-two rank cage is not strictly better than the available same-axis result.

Merely running `AXIS=narrow audit-stateful` is not a repair: the stateful `moves_holding` code implements special handling for `fast`, but none for `narrow`.

For diagnosis, I built a separate reviewer-only executable. It preserves the stateful base policy, and requires the depth-two switch only when that switch is actually offered by the base method and the held cage is deeper than two. Its result was **189,968/189,968 states mating, average 19.249095, maximum 39**. These are diagnostic results from a proposed corrected measurement, not figures from the shipped command.

Recommended action: implement and test that restricted hint in the stateful policy, then replace the published figures. Keep the main optional-switch method unchanged.

### 2. Q1 works, but its last instruction has a live ambiguity

Q1 ends: “Now move the rook onto the black king's line, at the edge: that is mate” (method document line 44).

The black king in a corner lies on two edge lines. The intended line is perpendicular to the line shared by the kings, but the sentence does not specify this. The example clarifies one orientation; the general instruction should make the distinction itself.

An independent python-chess check verified the intended sequence in **all 48 roots**, with one legal Black reply after each of the first two White moves and mate on the third White move. It also checked the other interpretation of the final destination: in **40 of the 48 roots**, moving the rook to the edge line shared by the kings is legal but is **not mate**.

Recommended wording for the last step:

> If the kings share a file, move the rook onto the black king's rank. If the kings share a rank, move the rook onto the black king's file. That is mate.

The first two rook moves are understandable with the example, but explicit rank/file cases there would also help avoid the phrase “staying on its own line,” since the rook has both a rank and a file.

This is a wording problem, not a counterexample to the intended three-move sequence. It matters because the human guarantee relies on the player executing that sequence.

### 3. The final switch change affects 9,144 states, not 13,728

In the 275,472-state comparison domain:

| Comparison | Differing states |
| --- | ---: |
| Current program versus current prose transcription | 0 |
| `SWITCH=loose` program versus current prose transcription | 9,144 |
| `SWITCH=loose` program versus `PROSE=create` transcription | 13,728 |

The 13,728 figure belongs to the earlier interpretation that disallowed creating a switch whenever a cage already existed on the other axis. The final interpretation permits improving that existing other-axis cage. Consequently, 13,728 should not describe the behavioral difference between the final current policy and `SWITCH=loose`.

The historical result may remain where appropriately labeled, but the current method document at line 362 and source comment at line 562 need that distinction.

### 4. Q1 accounts for 48 removed roots, but not the whole stateful-total change

Fresh measurements separate the effects:

| Switch policy | Q1 | Ordinary stateful total | Mating states |
| --- | --- | ---: | ---: |
| Loose | Disabled | 190,636 | 190,596 |
| Loose | Enabled | 190,588 | 190,588 |
| Current | Disabled | 190,568 | 190,528 |
| Current | Enabled | 190,520 | 190,520 |

Thus **190,636 → 190,520 is 48 Q1 roots plus 68 fewer reachable axis-history states caused by the switch-policy change**. Q1 alone removes 48 in either policy. The stateless change **175,168 → 175,120** is exactly the 48 Q1 roots.

The excluded Q1 roots include 40 failures of the ordinary policy; the other eight were already solvable by it. The reason for excluding the entire 48-position shape is the new explicit Q1 startup rule, not an assertion that all 48 previously failed.

With Q1 enabled, `SWITCH=loose audit-stateful` gives 190,588 states, average 21.814, maximum 47; the current policy gives 190,520, average 21.817, maximum 47. `SWITCH=loose` restores the preceding switch policy, not every historical configuration of the other rules.

### 5. Some present-tense statements still contradict the updated results

These are documentation maintenance issues rather than newly discovered rule failures:

- The method document's closing discussion (around lines 519–523) still says the prose permits extra switch squares and every extra move mates. The current comparison finds zero differences; this paragraph repeats the withdrawn interpretation behind Finding 8.
- The detailed check discussion (around line 421) calls that check the method's only mate. Q1 now also ends in mate.
- The detailed P1/P2 discussion gives a preparation scope of 4,956 positions (line 297). With the 48 Q1 roots removed, the ordinary preparation scope is 4,908.
- The prose-versus-program review retains present-tense opening summaries and interpretation tables from earlier configurations. Keep the historical findings and retractions, but distinguish them from the current summary and current reproduction settings.

## What was independently checked

The repository's `prose-cmp` is useful, but both sides share board helpers, cage recognition, move generation, and other infrastructure. Agreement there alone is not fully independent evidence.

I therefore wrote a separate direct-coordinate Python interpretation of the current P/CR/CF rules. It does not call the Rust rule helpers or transform the board into the implementation's standard frame. In particular, it does not add a stalemate avoidance condition to the prose. It enumerates legal White-to-move placements and compares complete allowed action sets, including the resulting held axis, with the program.

Results:

- **175,120** ordinary positions with no previously chosen axis.
- **50,176** positions with a held rank axis.
- **50,176** positions with a held file axis.
- **275,472 comparisons, zero differences**.
- Target-existence, king-step legality, confinement, and move-availability assertions passed.

This comparison domain is deliberately broader than the 190,520 states reachable under the policy. The different totals are not contradictory.

Q1 was additionally checked using python-chess's legal moves and checkmate detection, not the project's chess implementation. The separate `corner-series` proof and the ordinary audit must indeed be read together: removing roots would not be sound if ordinary play could later enter one. The transition audit reports zero such incoming transitions.

I found no additional behavior-changing hidden tie-break or rescue exception needed by the ordinary instructions in this audited domain. Some defensive filters still exist in lower-level code; the independent comparison establishes that the written ordinary rules do not rely on their silently removing extra choices.

## Reproduced measurements

| Check | Result |
| --- | --- |
| Stateful ordinary method | 190,520/190,520 mating; mean 21.817; maximum 47 White moves |
| Stateful prose policy | Same total, mean, maximum; zero failures |
| Stateless ordinary method | 175,120/175,120 mating; mean 21.409; maximum 47 |
| Q1 `corner-series` | 48/48 mate in exactly three White moves; forced Black replies |
| Ordinary moves entering Q1 shape | 0 |
| Ordinary moves producing stalemate | 0 |
| Preparation `cage-time-free` | Maximum four White moves; zero failures |
| Preparation histogram | 0: 87,808; 1: 82,404; 2: 2,964; 3: 1,520; 4: 424 |
| Cage already present or made within one move | 170,212/175,120, about 97.20% |
| Cage lost after an allowed White move and Black reply | 0 |
| Always take an offered switch, stateful | 188,776/188,776 mating; mean 16.648; maximum 31 |

The preparation histogram concerns ordinary non-Q1 roots. Q1 instead mates directly in three moves.

## The two retractions

Finding 6's retraction is supported: `tighten-cmp` checks 56,000 axis states in which at least one interpretation tightens, and finds zero differing depths and zero attacked-but-defended same-axis tightening destinations. The earlier claim was not a live discrepancy.

Finding 8's retraction is also supported for the current clarified rule: the independent action-set comparison finds no extra “free square” alternatives. The remaining issue is the stale active summary described above, not the decision to retain the retraction historically.

## Human clarity

The explicit rank and file instruction lists, ordered first-applicable execution, and explicit target-directed king movement make the ordinary method substantially clearer. On a reasonable reading, I can derive the current ordinary algorithm from them without inventing corrective exceptions. Q1's last line is the material wording gap found in this review. The optional hint's problem is in its measurement, not a need to make the ordinary instructions more complicated.

This is exhaustive computational evidence for the finite modeled game, not a claim that natural-language interpretation is mathematically unique. It is also specifically an all-permitted-choices guarantee, not merely evidence that one favorable selection of moves wins.

## Review artifacts and working-tree handling

- [review_b22be3c.py](review_b22be3c.py): independent coordinate-based rule comparison and python-chess Q1 checks.
- [review_b22be3c_hint.rs](review_b22be3c_hint.rs): reviewer-only diagnostic copy of the audit executable, testing a stateful two-line hint restricted to switches offered by the base method.

Both artifacts are included beside this report. See [README.md](README.md) for execution instructions and the reviewed-version requirement. At the end of the review, the repository was clean at b22be3c. Before updating, an existing local C6 consequence-note edit conflicted with the newly rewritten remote paragraphs; it was preserved in the named stash `Preserve C6 consequence notes before review of b22be3c` and has not been reapplied. It remains recoverable.
