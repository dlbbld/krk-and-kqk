# Grok's instruction-first review of KRK quarter-board, 2 December 2026

Packet candidate `d8e3ba2e9d6abc90857a919a37d76aac4c425124` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. The
instruction excerpt has SHA-256
`55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d` and is
byte-identical to the one [Gemini reviewed](gemini-krk-quarter-shared-2026-12-02.md)
at `65728fab`. Coordinator: Claude Code.
[Preparation](grok-krk-quarter-preparation-2026-12-02.md)

**Grok's verdict is complete equivalence of the compared play.** Its selector,
written from the isolated instructions, mates from all 175,168 legal starts
and agrees with the author's program on every paired state. Its reading
records ties and gaps that the wording would allow; none occurs in play. The
fourth stage found one companion comment that names the wrong phase. The
playing instructions are unchanged. Daniel had the comments on the companion
taken up on 2 December; the table below gives the status of each proposal.

## Independent result

| Check | Observed | Gemini's review |
| --- | ---: | ---: |
| Legal starting positions | 175,168 | 175,168 |
| Starts mating under every permitted White choice and every legal Black reply | 175,168 | 175,168 |
| Longest line, White moves including mate | 36 | 36 |
| Sum of the longest lengths over starts | 4,363,236 | 4,363,236 |
| Mean of those lengths | 24.908864633 | 24.908864633 |
| Failures, instruction gaps, one-move or stated-continuation findings | 0 | 0 |
| Greatest number of occurrences of a board on one line, either side to move | 2 | 2 |
| Paired states whose White move sets were compared | 288,928 | 288,928 |
| Author graph nodes covered | 176,672 of 176,672 | 176,672 of 176,672 |
| Shared White moves checked for rule, step and Black replies | 671,760 | 671,760 |
| Paired successor transitions | 3,407,248 | 3,407,248 |
| Differences in the full state trace | 0 | 0 |

The board-level comparison agrees on each start's permitted moves and
longest length, and on the rule numbers of all 508,056 distinct reached
board/move pairs. The original selector passed on its first submission; Grok
saved no corrected selector and no second reading.
[Blind result](evidence/grok-krk-quarter-shared-2026-12-02/blind-original/summary.json) ·
[Paired result](evidence/grok-krk-quarter-shared-2026-12-02/paired-original/paired.json) ·
[Board-level result](evidence/grok-krk-quarter-shared-2026-12-02/paired-original/by-board.json)

## Findings on the playing instructions

Grok's reading reports no continuation mismatch in what it tried before the
blind result: its games, every corner position and 8,000 random positions.
It lists what the wording would allow without having seen it happen.
[Grok's reading](evidence/grok-krk-quarter-shared-2026-12-02/initial/reading.md) ·
[Blind assessment](evidence/grok-krk-quarter-shared-2026-12-02/blind-assessment/measurement.md)

| Point | What Grok states | In play |
| --- | --- | --- |
| Ties under starred rules | 3.1, 3.4, 4.R1, 4.R3, 4.R4, step 1 of 3.2 and the mate steps could name two moves; the selector would return both. | The checker counts every starred rule with several moves: 0 over all 288,928 states. |
| Latent gaps | Phase four without a one-line cage, phase five without a one-rank or one-file cage, step 2 of 3.2 without a direction, 3.3, 3.4 or 4.R4 without a legal arrival, 1.4 or 2.3 without a destination. The selector stops there with a gap. | Instruction gaps: 0. |
| "Builds" in 2.2 | On a resume at 2.1 with a valid cage present, "builds" and "there is one afterwards" could differ. | Phase two is entered only without a valid cage; no difference on any paired state. |
| Second bullet of 4.R4 and 4.F4 | "The square" could be several squares. | Every 4.R4 and 4.F4 decision has one move: 260 board/move pairs each, all equal to the author's. |

The second point overlaps Gemini's second observation, moving "towards" a
target already reached. Daniel accepted Gemini's three observations on
2 December as optional reading notes and kept the instructions.

## Comparison with the author's source

Grok read `src/krk/quarter.rs` against its reading. The program stores no
phase on ordinary turns: it classifies the position again on every move and
remembers only the steps of a running manoeuvre. Grok's selector stores the
phase, the resume and the two lock squares, as the text says. Both chose the
same moves, rule numbers and steps on every paired state. The coordinator
found each quoted passage in the source at the packet commit.
[Grok's comparison](evidence/grok-krk-quarter-shared-2026-12-02/comparison-assessment/comparison.md)

| Rule | Text | Program | Reached pairs, all equal |
| --- | --- | --- | ---: |
| 2.3 | A square diagonally next to our king | One rook step off the line shared with the king | 2,392 |
| 3.2 step 2 | One square towards Black's king's rank or file | Any guarded rook move that keeps a valid cage of the same corner | 2,832, both steps of 3.2 |
| 3.1, one-line test | Decided immediately after the rook move | Read from the position after Black's reply | 6,720 |
| 4.R1, 4.F1 | The smallest cage over all guarded rook moves | Only along the cage line towards the lock square | 160 each |
| 4.R3, 4.F3 | Reading: no arrival square is a gap | Falls through to 4.R4 or 4.F4 | 20 each; the case does not occur |
| 4.R4, 4.F4 | Three bullets | The square next to the rook, outside the cage, nearest the king lock square | 260 each |
| Lock squares | Fixed when phase four is entered | Computed again on every move | all of phase four |

Grok adds that the program checks the finishing pattern before the building
and shrinking rules, and that the historical classifier `quick_shape` is not
called from the playing path.

## Explanations and companion

Daniel requested the optional fourth stage for this run.
[Explanations review](evidence/grok-krk-quarter-shared-2026-12-02/explanations-and-companion/explanations-review.md) ·
[Companion review](evidence/grok-krk-quarter-shared-2026-12-02/explanations-and-companion/companion-review.md)

Grok replayed all 14 games with their variations: every White move is
permitted under the reached memory and carries the printed rule and step.
Every "also permitted" list in the captions is the whole option set, and
every "Black has only one reply" is true. It read all 48 diagrams as markup:
pieces, arrows, cage shading, shrink-target rings and lock-square rings
match the positions. The longest game has 36 White moves, the measured
maximum.

Grok's points, each confirmed by the coordinator in the supplied material:

| Point | Text | Coordinator's check |
| --- | --- | --- |
| Q1 | Game `b4`, move 2: "After Black replies, proceed to phase three." After `1.Re2 Ka1 2.Rc2 Kb1` the cage is already a one-rank cage, and the next move is `Kd2` under 4.R4. Game `b3` says of the same situation: "after Black replies phase three is skipped." | Both quotes confirmed. With Kd1, Rc2 against Kb1 the author's program permits only `d1d2` under 4.R4. The comment repeats the referral of rule 2.2; the entry check of phase three then fails. |
| Q2 | Method document, phases three and four: "Either piece may move." On a single turn only one piece has a permitted move; in the document's own 3.4 example only `Kd5`. | Quote confirmed in both phase explanations. |
| Q3 | Both main games, move 11: "Black must move away and allow further shrinking." The king move is not a check; Black has one legal reply. | Quote confirmed in both games. |
| Q4 | Game `b4`, move 4: "Our king approaches the king cage lock square, b3, while staying outside the valid quarter cage and next to the rook." True of `Kc3`, but it reads like the first bullet of 4.R4, not the diagonal one. | Quote confirmed. |
| Q5 | Game `b4`, move 3: "shares neither rank" is not a defined phrase. | Quote confirmed. |
| Q6 | The explanations state phase lengths (at most two, four, 30 and 12 White moves) and that connected pieces stay connected. These are results, not selection rules; no shown move is chosen by them. | Quotes confirmed. Grok's [earlier review](grok-high-level-three-methods-2026-11-30.md) checked the lengths on the whole graph. |
| Q7 | "One square" in captions of 2.3: the rule says a square diagonally next to our king. At every 2.3 decision in the games the two descriptions give the same moves. | Agrees with the comparison table above. |

**Coverage requests.** The coordinator replayed the first three lines on the
author's graph: every move is the only permitted one and carries the rule
Grok names. In the fourth, the program permits both `Kc4` and `Kd5` under
3.3; in the fifth, the position after `Rb2` is stalemate.

| Request | Line |
| --- | --- |
| The diagonal bullet of 4.R4 has no picture. | Kf2, Re2 against Kc1: `1.Ke3 Kb1 2.Rd2 Ka1 3.Kd3 Kb1 4.Rc2 Ka1 5.Kc3 Kb1 6.Kb3 Ka1 7.Rc1#` |
| The three-move manoeuvre of 1.1 with kings sharing a file is absent. | Ka3, Ra5 against Ka1: `1.Rc5 Kb1 2.Rc6 Ka1 3.Rc1#` |
| The immediate mate of 1.1 with kings sharing a rank is absent. | Kc1, Re4 against Ka1: `1.Ra4#` |
| The other 3.3 move is named and not played on. | Rank game, move 6: `Kc4` instead of `Kd5` |
| The stalemate after connecting too early is a sentence, not a diagram. | After `Re2 Ka1`, `Rb2` stalemates |

## Proposals and Daniel's decision

**Decision of 2 December 2026:** Daniel asked for all of Grok's comments on
the companion to be taken up. The playing instructions are unchanged. Q2
concerns the method document's explanations and stayed open that day.

**Decision of 4 December 2026:** Daniel had the sentence of Q2 removed from
both phase explanations. The instruction excerpt is unchanged, with the same
SHA-256 as above.

| Proposal | Status |
| --- | --- |
| Playing instructions: state the empty and tied cases of the starred rules. | Not adopted; no such case occurs in play. |
| Q1: game `b4`, move 2. | Done, in the words of game `b3`: "It is a one-rank quarter cage, so after Black replies phase three is skipped." |
| Q2: "Either piece may move" in the method document. | Done on 4 December: the sentence is removed from the explanations of phases three and four. |
| Q3: "Black must move away" at move 11 of both main games. | Done: "Black's only legal reply leaves the shared file, which allows further shrinking. The king move is not a check." The file game says "shared rank". |
| Q4: game `b4`, move 4. | Done: "Our king is now on the rook's rank. Move it diagonally to c3, the square that guards the rook and is outside the valid quarter cage." |
| Q5: game `b4`, move 3, "shares neither rank". | Done: "Our king on d1 is on neither the lock square's rank nor the rook's rank, so it steps one square along the d-file to d2, onto the rook's rank." |
| Coverage: the diagonal bullet of 4.R4. | Done: a short entry case with a diagram, Kf2, Re2 against Kc1, 7 White moves. |
| Coverage: the three-move manoeuvre of 1.1, kings sharing a file. | Done: Ka3, Ra5 against Ka1, 3 White moves. |
| Coverage: the immediate mate of 1.1, kings sharing a rank. | Done: Kc1, Re4 against Ka1, `Ra4#`. |
| Coverage: the other 3.3 move played on. | Done: from the position before move 6 of the rank game, `Kc4` and on to mate in 11 White moves. |
| Coverage: a diagram of the stalemate after connecting too early. | Not done. The companion states it in words; the builder draws only moves of the method. |

The four new games are lines of the author's graph. The companion check
replays all 59 illustrated games of the three methods against the production
program: every move is permitted and every rule label matches.
[Companion](https://github.com/dlbbld/krk-and-kqk/blob/e54744832962f9fae8e297b599a1bd1a591e4b58/docs/methods/illustrated/krk-quarter-board.md) ·
[New games](../docs/methods/examples) ·
[Builder](https://github.com/dlbbld/krk-and-kqk/blob/e54744832962f9fae8e297b599a1bd1a591e4b58/tools/build_illustrated_guides.py)

## Player burden

Grok's predictions, from reading only:
[usability notes](evidence/grok-krk-quarter-shared-2026-12-02/initial/usability.md)

- **What to hold:** the phase or the rule to resume, an unfinished
  manoeuvre, and from phase four the two lock squares with the track. Grok
  expects the lock squares to be the hard part, because nothing on the board
  shows them after the rook has moved.
- **Phase one:** local checks; 1.4 is the widest search, since it permits
  many rook moves.
- **Phase two:** 2.3 can be misread as "move the rook diagonally"; the note
  that 2.3 is played once may tempt a player to keep a flag the rule does
  not ask for.

## Time and tokens

| Stage | Time to the reviewer's end | Input tokens | Output tokens | of which reasoning |
| --- | ---: | ---: | ---: | ---: |
| 1. Reading, selector and five games | 50 min 14 s | 301,007 | 193,495 | 151,411 |
| 2. Blind result and assessment | 7 min 16 s | 39,404 | 30,078 | 19,173 |
| 3. Comparison and source assessment | 9 min 21 s | 50,998 | 31,565 | 25,556 |
| 4. Explanations and companion | 36 min 26 s | 248,318 | 129,630 | 93,069 |
| **Review** | **103 min 17 s** | **639,727** | **384,768** | **289,209** |

From the first request to the stage-four freeze the run took 105 min 44 s,
without a stop. The shared checker took 65 seconds and the comparison 78
seconds, copying included. The provider also reports 11,393,920 cache-read
tokens and a cost of 9.62 US dollars.
[Ledger](evidence/grok-krk-quarter-shared-2026-12-02/receipts/usage.json)

The first three stages took 67 minutes. Gemini's three stages on the same
instructions took 79 minutes, and Grok's review of
[18 November](grok-krk-quarter-review-2026-11-18.md) under the earlier
procedure 142 minutes.

## Isolation and evidence order

Grok CLI 1.0.67, model `grok-4.7`, effort high, under the separate macOS
account `reviewer`, inside the system sandbox and behind the coordinator's
proxy, with the coordinator programs
[Codex audited](grok-krk-half-preparation-reaudit-2026-12-02.md) for the
half-board run. Before the first request the local packet manifest had the
recorded SHA-256
`fc9a4e496c463f46b62c9d2338476368afa37ce9f7714c2f898aed2313f39e8f`, all 13
sandbox checks passed and the account check was clean. Codex did not rebuild
this packet; Daniel decided on 2 December to start without that check.
[Sandbox checks](evidence/grok-krk-quarter-shared-2026-12-02/receipts/sandbox-selftest.txt) ·
[Account check](evidence/grok-krk-quarter-shared-2026-12-02/receipts/account-check.txt) ·
[Driver log](evidence/grok-krk-quarter-shared-2026-12-02/receipts/driver-log.txt)

| Frozen | UTC | Content |
| --- | --- | --- |
| Stage one | 14:14:22 | Reading, selector `9909c060…8433`, five games, usability notes, access statement |
| Blind result | 14:15:27 | Checker `f379ab58…561c` on the frozen selector |
| Stage two | 14:22:45 | Grok's assessment of the blind result, before any author material |
| Comparison | 14:24:03 | Paired comparison `e922cffd…7ba7` and board comparison `674763c5…679e` against the author's graph `822dac9f…1912` |
| Stage three | 14:33:26 | Grok's comparison with the author's source |
| Stage four | 15:09:52 | Explanations review, companion review and Grok's replay program |

Each freeze has its file hashes and its access audit in the stage folder of
the [evidence](evidence/grok-krk-quarter-shared-2026-12-02).

**Access.** The audits of stages one to three show no concern. The
stage-four audit stopped the driver on two web addresses; as in the
half-board run, both are the XML namespace attributes of the companion's
diagrams, read as markup from the supplied archive, and the coordinator
recorded this.
[Stage-four audit](evidence/grok-krk-quarter-shared-2026-12-02/explanations-and-companion/access-audit.txt) ·
[Coordinator's reading](evidence/grok-krk-quarter-shared-2026-12-02/explanations-and-companion/stage4-access-reviewed.txt)

**A coordinator's process that should not have been there.** At the close of
the half-board run the coordinator started a search of the reviewer's home
folder for leftover method text. It did not finish and was still running
under the reviewer account during this whole run. Its command line held the
terms "half cage", "rank cage" and "krk". Grok's four run streams contain no
process listing, no "half cage" and no trace of that command, and the three
terms carry nothing of the quarter-board method. The coordinator stopped the
process at the close.

**Close.** By hand, as in the half-board run. The live workspace equalled
the stage-four freeze file for file. The session state and three temp
entries were archived, read back and removed: the CLI's session folder, its
usage lock, and the stage-four archive as unpacked by Grok's replay program.
The proxy was stopped, and the account again holds no session or memory.
[Close record](evidence/grok-krk-quarter-shared-2026-12-02/receipts/close.json)

## Limits

- The coordinator did not replay Grok's five sample games on their own. They
  are lines of the frozen selector, which the checker followed from every
  start.
- Of the fourth stage the coordinator checked the quoted sentences, the
  position of point Q1 and the three lines of the coverage requests. The
  replay of all companion moves and the reading of the diagrams are Grok's.
- The four raw run streams and the archives of the CLI state stay with the
  coordinator and are not published.
- The driver does not pin the packet manifest; the coordinator compared it
  by hand with the recorded digest.
