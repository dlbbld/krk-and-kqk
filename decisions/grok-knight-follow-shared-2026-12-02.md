# Grok's instruction-first review of KQK Knight Follow, 2 December 2026

Packet candidate `a79a3c6f4a09e0883f2a7cef611b4bff56defc60` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. The
instruction excerpt has SHA-256
`3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` and is
byte-identical to the one [Gemini reviewed](gemini-knight-follow-shared-2026-12-02.md)
at `f82b7022`. Coordinator: Claude Code.
[Preparation](grok-knight-follow-preparation-2026-12-02.md)

**Grok's verdict is complete equivalence of the compared play.** Its selector,
written from the isolated instructions, mates from all 144,508 legal starts
and agrees with the author's program on every paired state. Its reading
records one stalemating move that rule 3.1 would name under a resume point
play never produces. In the fourth stage Grok reports two contradictions in
the explanations; the coordinator's checks confirm neither as stated and
leave one wording question. The playing instructions, the method document
and the companion are unchanged. Daniel decided on 2 December to keep the
wording.

## Independent result

| Check | Observed | Gemini's review |
| --- | ---: | ---: |
| Legal starting positions | 144,508 | 144,508 |
| Starts mating under every permitted White choice and every legal Black reply | 144,508 | 144,508 |
| Longest line, White moves including mate | 31 | 31 |
| Sum of the longest lengths over starts | 2,078,284 | 2,078,284 |
| Mean of those lengths | 14.381792012 | 14.381792012 |
| Failures, instruction gaps, one-move or stated-continuation findings | 0 | 0 |
| Greatest number of occurrences of a board on one line, either side to move | 1 | 1 |
| Paired states whose White move sets were compared | 288,280 | 288,280 |
| Author graph nodes covered | 195,148 of 195,148 | 195,148 of 195,148 |
| Shared White moves checked for rule, step and Black replies | 670,784 | 670,784 |
| Paired successor transitions | 2,082,040 | 2,082,040 |
| Differences in the full state trace | 0 | 0 |

The board-level comparison agrees on each start's permitted moves and
longest length, and on the rule numbers of all 461,648 distinct reached
board/move pairs. The original selector passed on its first submission; Grok
saved no corrected selector and no second reading.
[Blind result](evidence/grok-knight-follow-shared-2026-12-02/blind-original/summary.json) ·
[Paired result](evidence/grok-knight-follow-shared-2026-12-02/paired-original/paired.json) ·
[Board-level result](evidence/grok-knight-follow-shared-2026-12-02/paired-original/by-board.json)

## Findings on the playing instructions

[Grok's reading](evidence/grok-knight-follow-shared-2026-12-02/initial/reading.md) ·
[Blind assessment](evidence/grok-knight-follow-shared-2026-12-02/blind-assessment/measurement.md) ·
[Coordinator's checks](evidence/grok-knight-follow-shared-2026-12-02/receipts/coordinator-checks.txt)

**Rule 3.1 with a target cage already on the board.** With our king on c1
and queen on b4 against Black's king on a1, a player told to resume at 3.1
would play `Qd2`, the other queen cage lock square. That is stalemate, and
the rule's "after any Black move" cannot follow. Grok says it could not show
a line that reaches this board with that resume point, and its backward
search was not a proof. From a fresh start the same board is mate by `Qb2`
under 0.1; resumed at 4.1 it is `Kc2` under 4.2. Grok names three more boards
with our king on c1 and Black's on a1 (queen on d1, e1, f1) and Kc6, Qd7
against Ka8, each only under a supplied resume at 3.1.

The coordinator's check on all 288,280 paired states:

| Question | Result |
| --- | ---: |
| States that resume at 3.1 | 22,528 |
| Of those, with a target cage on the board | 0 |
| Of those, with Black's king in a corner | 416 |
| Grok's five boards occurring with a resume at 3.1 | 0 |
| Permitted moves, in any state, that stalemate | 0 |

The boards with the queen on b4 and on d7 occur, resumed at 4.1 or entered
through a phase, and play 4.2 or the mate. The finding stands as Grok states
it: a property of the sentence under a memory the method does not produce.

**Three reading choices.** Each matches the author's program, since no
paired state differs.

| Point | Grok's reading | Other reading |
| --- | --- | --- |
| Squares of 2.2 | Any queen move onto a rank or file next to Black's king, diagonal moves included | Only moves along such a rank or file |
| A rule whose condition holds without a legal move | The next rule is checked; a missing cage or square is a gap | Stop with a gap at once |
| Exit description of phase two | No extra check; after 2.2 only knight distance decides, and the entry check of phase three skips to phase four | Go to phase four after any 2.1 or 2.2 move that built the target cage |

Grok counted 4,240 moves under 2.2 from a start that land on a queen cage
lock square without knight distance; each leaves Black one reply, after
which the queen is at knight distance and the target cage stands. The
coordinator reproduced the count and all three properties from the paired
states. The third point is Gemini's first observation, which Daniel closed
on 2 December with no action required.

**Notes.** Grok does not turn the notes under 1.3, 1.4 and 3.1 into move
filters. The note under 3.1 ("exactly one of the two queen cage lock
squares") fails on the supplied-memory boards above and on no reached state.

## Comparison with the author's source

Grok read `src/kqk/knight_follow.rs` and its helpers against its reading.
The coordinator found each quoted passage in the source at the packet
commit.
[Grok's comparison](evidence/grok-knight-follow-shared-2026-12-02/comparison-assessment/comparison.md)

| Point | Text | Program | Coordinator's check |
| --- | --- | --- | --- |
| Entry to phase four | A target cage: a valid quarter cage with the queen on a queen cage lock square | Black confined to a corner and the square next to it, in a valid cage (`final_squares`) | The two tests agree on all 144,508 legal positions with White to move, 896 of them positive. They also agree on every position with Black to move in which the queen is at knight distance or Black is in a corner. |
| A selected rule without a move | Reading: check the next rule | Returns the selected rule's empty list | No reached state has an empty list. |
| 4.3 with our king in a corner | Two steps off the two edges | None, since the rule is starred | With the queen on a lock square our king cannot be in a corner and diagonally next to her. |
| After 1.3 and 1.4 | Continue with 1.1 | Checks the phase entries again | A cage standing after Black's reply would give different moves; no paired state differs. |
| After 2.1 and 3.1 | Proceed to phase three, or continue with 4.1, after Black's reply | Commits to phase four before the reply when Black is confined | Covered by the first row. |

Gemini's fourth observation named the same difference in representation.

## Explanations and companion

The coordinator included the optional fourth stage, as in the two rook
reviews of the same day.
[Explanations review](evidence/grok-knight-follow-shared-2026-12-02/explanations-and-companion/explanations-review.md) ·
[Companion review](evidence/grok-knight-follow-shared-2026-12-02/explanations-and-companion/companion-review.md)

Grok replayed all 21 games: every White move is permitted under the reached
memory and carries the printed rule and phase, every Black reply is legal,
and every game ends in mate. Every list of permitted moves in the captions
is the selector's whole set. It read all 28 diagrams as markup: pieces,
arrows, cage shading and the rings on the lock and support squares match the
positions. It found no wrong move, rule label, reply, result, list or
diagram.

| Point | What Grok states | Coordinator's check |
| --- | --- | --- |
| K1 | The plan of play says to follow "until Black is confined to two neighbouring edge squares"; the instructions follow until the target cage. Grok calls this an added rule and a contradiction and gives two positions as confined without a target: Ka1, Qg1 against Kh8, and Kb1, Qb4 against Ka6 with Black to move. | **Not confirmed for these positions.** In the first Black's king can walk to six squares, h3 to h8; in the second to three, a6 to a8. In each Black has one legal move at that moment, which is not confinement to two squares. See the general result below. |
| K2 | The explanation of 3.5 says our king "either occupies the intended diagonal follow square or would stand elsewhere in the resulting quarter cage, including on a wall". Grok calls it false at move 3 of the longest game, Ka1, Qg2 against Ke3: `Qd5` and `Qc2` reach knight distance and leave valid cages. | **Not confirmed.** Those two moves change the quarter cage corner. The square that keeps corner a8 is f1; with the queen there our king on a1 stands in the block from f1 to a8, on the queen's rank. That is the explanation's second case. See the general result below. |
| K3 | "This phase takes at most three White moves" for phase one, and "at most three White moves, of which at most two use 2.2" for phase two, are not in the playing instructions; Grok did not check them beyond the 21 games. | Confirmed on the author's graph over every start and line: at most three moves of phase one, at most one of 1.3 and 1.4, at most three of phase two, at most two of 2.2. |
| K4 | "Wall" and "intended diagonal follow square" are not defined terms. "Target cage" is glossed twice as confinement to two neighbouring edge squares. | Quotes confirmed in the method document and the companion's opening paragraph. |
| K5 | The longest game says that where two choices keep the length it plays one. At move 21 Grok replayed `Kc8` instead of `Kb6` to mate on move 31 and did not play `Kb8`. | On the author's graph `Kb6` and `Kc8` both leave 10 White moves, `Kb8` leaves 8. The caption is true. |

**K1 in general.** The coordinator took every legal position with White to
move and asked where Black's king, with White's pieces standing still, can
walk between exactly two edge squares.

| Black's two squares | Cage | Positions | Play there |
| --- | --- | ---: | --- |
| Share a side | Target cage | 896 | Phase four; these are all the target cages |
| Share a side | No valid quarter cage | 480 | Phase one |
| Touch at a corner only, for example a7 and b8 with the queen on c6 | Valid quarter cage, no target | 440 | 3.4 in 424, 3.5 in 16 |

Within a valid quarter cage, "confined to two edge squares that share a
side" and "target cage" are therefore the same positions. The sentence fires
early only if "neighbouring" is read to include the diagonal pair. That
reading question is what remains of K1.

**K2 in general.** 3.5 is played on 920 reached boards. On each the queen is
at knight distance, and exactly one square at knight distance lies on a
queen line with the same quarter cage corner; the line is always a diagonal.
Our king stands on that square on 224 boards and inside the resulting block
on the other 696. The explanation holds on all of them.

**Coverage.** Grok finds every rule and both outcomes of 1.2, 2.2 and 3.4 in
the games. It names three things not shown and proposes a position for none
of them: the `Kc8` reply at move 21 of the longest game, a reply to 2.2 that
keeps the target cage and leaves the queen off knight distance, and a
starred rule with two moves or none. The second and third do not occur in
play.

## Proposals and Daniel's decision

**Decision of 2 December 2026:** asked whether Grok's two wording proposals
for the explanations should be taken up, Daniel answered "No, keep wording".
None is adopted, and no wording is changed.

| Proposal | Where | Status |
| --- | --- | --- |
| Say that the follow continues until the queen stands on a queen cage lock square of the cage; Black is then confined to two neighbouring edge squares. | Plan of play in the method document; opening paragraph of the companion | Not adopted; Daniel keeps the wording. Grok's two counterexamples do not hold; within a valid quarter cage the sentence describes exactly the target cages when the two squares share a side. |
| Replace the cause given for 3.5 by the companion's sentence: no other knight-distance square the queen can reach keeps a valid quarter cage with the same corner. | Explanation of phase three in the method document | Not adopted; Daniel keeps the wording. The present sentence is true on all 920 boards. |
| State the empty and tied cases of the starred rules, and the resume at 3.1 with a target cage present. | Playing instructions | Not proposed by Grok as wording; recorded as a finding. No such case occurs in play. |

## Player burden

Grok's predictions, from reading only:
[usability notes](evidence/grok-knight-follow-shared-2026-12-02/initial/usability.md)

- **What to hold:** only the point of resumption. The corner, the lock
  squares, the support mating square and the mating square can be read from
  the board and the table.
- **Heaviest:** phases one and two, a search through queen moves with the
  cage test after each candidate. Grok expects dropped diagonal moves under
  2.2 and a changed corner.
- **Rule 3.4:** the branch is fixed when the queen lands. Grok expects
  players to look again after Black's reply.
- **Lightest:** phases zero and four, playable from a card with the eight
  lines of the table. The usual mistake would be walking towards the mating
  square instead of the support mating square.

## Time and tokens

| Stage | Time to the reviewer's end | Input tokens | Output tokens | of which reasoning |
| --- | ---: | ---: | ---: | ---: |
| 1. Reading, selector and five games | 66 min 0 s | 324,203 | 245,407 | 186,066 |
| 2. Blind result and assessment | 2 min 46 s | 15,114 | 11,285 | 6,376 |
| 3. Comparison and source assessment | 6 min 33 s | 38,777 | 26,399 | 20,978 |
| 4. Explanations and companion | 49 min 9 s | 391,311 | 167,127 | 117,621 |
| **Review** | **124 min 28 s** | **769,405** | **450,218** | **331,041** |

From the first request to the stage-four freeze the run took 126 min 21 s,
without a stop. The shared checker took 50 seconds and the comparison 62
seconds, copying included. The provider also reports 12,796,160 cache-read
tokens and a cost of 11.20 US dollars. The CLI compacted its context once in
stage one and twice in stage four; Grok's access statements say so.
[Ledger](evidence/grok-knight-follow-shared-2026-12-02/receipts/usage.json)

The first three stages took 77 minutes to the stage-three freeze. Gemini's
three stages on the same instructions took 90 minutes.

## Isolation and evidence order

Grok CLI 1.0.67, model `grok-4.7`, effort high, under the separate macOS
account `reviewer`, inside the system sandbox and behind the coordinator's
proxy, with the coordinator programs
[Codex audited](grok-krk-half-preparation-reaudit-2026-12-02.md) for the
half-board run. Before the first request the local packet manifest had the
recorded SHA-256
`49be00f02e82acb5c6516b5d9cf6506e46503c14578e3c611919bfd0d9d077a1`, all 13
sandbox checks passed, the account check was clean and no process of the
coordinator ran under the reviewer account. Codex did not rebuild this
packet.
[Sandbox checks](evidence/grok-knight-follow-shared-2026-12-02/receipts/sandbox-selftest.txt) ·
[Account check](evidence/grok-knight-follow-shared-2026-12-02/receipts/account-check.txt) ·
[Driver log](evidence/grok-knight-follow-shared-2026-12-02/receipts/driver-log.txt)

| Frozen | UTC | Content |
| --- | --- | --- |
| Stage one | 16:37:03 | Reading, selector `be415946…c8c7`, five games, usability notes, access statement |
| Blind result | 16:37:53 | Checker `f379ab58…561c` on the frozen selector |
| Stage two | 16:40:40 | Grok's assessment of the blind result, before any author material |
| Comparison | 16:41:42 | Paired comparison `e922cffd…7ba7` and board comparison `674763c5…679e` against the author's graph `b3e333c2…0ca4` |
| Stage three | 16:48:15 | Grok's comparison with the author's source |
| Stage four | 17:37:24 | Explanations review, companion review and Grok's replay program |

Each freeze has its file hashes and its access audit in the stage folder of
the [evidence](evidence/grok-knight-follow-shared-2026-12-02).

**Access.** The audits of stages one to three show no concern. In stage
three Grok copied five author source files to the shared temp folder to read
them and removed them itself. The stage-four audit stopped the driver on two
web addresses; as in both rook runs, they are the XML namespace attributes
of the companion's diagrams, read as markup from the supplied archive, and
the coordinator recorded this.
[Stage-four audit](evidence/grok-knight-follow-shared-2026-12-02/explanations-and-companion/access-audit.txt) ·
[Coordinator's reading](evidence/grok-knight-follow-shared-2026-12-02/explanations-and-companion/stage4-access-reviewed.txt)

**Close.** By hand, as in both rook runs. The live workspace equalled the
stage-four freeze file for file. The session state and three temp entries
were archived, read back and removed: the CLI's session folder, its usage
lock, and the stage-four archive as Grok unpacked it for its replay program.
The proxy was stopped, and the account again holds no session or memory.
[Close record](evidence/grok-knight-follow-shared-2026-12-02/receipts/close.json)

## Limits

- The coordinator did not replay Grok's five sample games on their own. They
  are lines of the frozen selector, which the checker followed from every
  start.
- Of the fourth stage the coordinator checked points K1 to K5 and the quoted
  sentences. The replay of all companion moves and the reading of the
  diagrams are Grok's.
- The coordinator's checks of K1 and K2 use its own reading of "confined"
  and of "intended diagonal follow square"; the receipt states both.
- The four raw run streams and the archives of the CLI state stay with the
  coordinator and are not published.
- The driver does not pin the packet manifest; the coordinator compared it
  by hand with the recorded digest.
