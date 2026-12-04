# Grok's instruction-first review of KRK half-board, 2 December 2026

Packet candidate `02e32c5af0cc1eb298b31e47ee018de22f553905` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. The
instruction excerpt has SHA-256
`2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` and is
byte-identical to the one [Gemini reviewed](gemini-krk-half-instruction-first-2026-12-01.md)
at `3323d740`. Coordinator: Claude Code.
[Preparation](grok-krk-half-preparation-2026-12-02.md) ·
[Codex's launch approval](grok-krk-half-preparation-reaudit-2026-12-02.md)

**Grok's verdict is complete equivalence of the compared play.** Its selector,
written from the isolated instructions, mates from all 175,168 legal starts
and agrees with the author's program on every paired state. Grok does not
call the instructions fully confirmed: it keeps wording findings on positions
and memories that play never reaches. The coordinator checked each of them.
None is reached. The playing instructions are unchanged. Daniel had the
comments on the companion taken up on 2 December; the table below gives the
status of each proposal.

## Independent result

| Check | Observed |
| --- | ---: |
| Legal starting positions | 175,168 |
| Starts mating under every permitted White choice and every legal Black reply | 175,168 |
| Longest line, White moves including mate | 37 |
| Sum of the longest lengths over starts | 3,178,180 |
| Mean of those lengths | 18.143610705 |
| Failures, instruction gaps, one-move or stated-continuation findings | 0 |
| Greatest number of occurrences of a board on one line, White to move / Black to move | 2 / 1 |
| Selector states (board with memory) | 313,312 |
| Paired states whose White move sets were compared | 313,984 |
| Author graph nodes covered | 242,840 of 242,840 |
| Shared White moves checked for rule, step and Black replies | 359,936 |
| Paired successor transitions | 1,404,656 |
| Differences in the full state trace | 0 |

The board-level comparison agrees on each start's permitted moves and
longest length, and on the rule numbers of all 216,344 distinct reached
board/move pairs. Maximum and mean equal the figures in the method document.
The original selector passed on its first submission; Grok saved no corrected
selector and no second reading.
[Blind result](evidence/grok-krk-half-shared-2026-12-02/blind-original/summary.json) ·
[Paired result](evidence/grok-krk-half-shared-2026-12-02/paired-original/paired.json) ·
[Board-level result](evidence/grok-krk-half-shared-2026-12-02/paired-original/by-board.json)

## Findings on the playing instructions

Grok's reading lists four groups of findings and a fifth of readings it did
not implement. Every example pairs a board with a memory that Grok set by
hand, for example "rank play" on a board without a rank cage. Grok says so,
and adds for each board what a fresh start plays there.

**Coordinator's check.** The paired comparison records every state reached
from the 175,168 starts, with the selector's memory. None of the 18 cited
pairs of board and memory is among them. Each cited board is reached, with
another memory, and there both programs play the same move.
[Check of the 18 cited pairs](evidence/grok-krk-half-shared-2026-12-02/receipts/cited-states.txt) ·
[Grok's reading](evidence/grok-krk-half-shared-2026-12-02/initial/reading.md)

| Finding | What Grok states | In play |
| --- | --- | --- |
| A1 | 1.1 with a resume at 1.1: Kc1, Rc2 against Ka1, `c2b2` is stalemate. | Reached only from a fresh start: `c2c3` under 0.2. |
| A2 | 1.2 with a resume at 1.1: Kc1, Rb3 against Ka1, `b3a3` is mate where a reply is expected; with the rook on b2, `b2h2` is stalemate. | Reached only from a fresh start: `b3a3#` under 2.F4, and `b2b3` under 0.2. |
| A3 | 2.R3 or 2.F3 with a remembered direction and no such cage: eight corner boards where the far-edge move is stalemate. | All eight are reached only from a fresh start, as phase zero. |
| B1, B2 | "A check on rank 1 or rank 8 is mate" and its file counterpart, with a remembered direction and no such cage: Kc1, Rb4 against Ka1, `b4b1+` leaves a2. | Reached with the other direction only: `b4a4#` under 2.F4, and `d2d1#` under 2.R4. |
| C1 | 0.1 step 2 with the rook on Black's rank: both neighbouring squares are equally far, two moves under a starred rule. | Not reached as a step 2. In stage four Grok checked all 56 legal phase-zero entries: step 2 always has one move. |
| C2, C3 | 2.R4 with the rook already on Black's rank, and 2.R7 with the inward square occupied by our king: the starred rule supplies no move. | Reached only in phase one: `d1h1` under 1.3 and `h1h8` under 1.4. |
| D1 | "Select rank or file" does not say what to do when neither half cage exists. | No reply to a 1.1 move leaves the board without a half cage. |
| D2 | A 2.R4 move that does not give check has no continuation. | Reached only in phase one: `a8d8` under 1.1. |

D1 and the question behind C2 and C3 were raised before, as GH1 and GH2 of
[Grok's high-level review](grok-high-level-three-methods-2026-11-30.md).
Daniel retained the playing instructions then and did not adopt the two
additions. Findings A, B, C1 and D2 are new in their examples and of the same
kind: a sentence applied where the method never applies it.

In D2 Grok's sentence names White's king on d4 and Black's on f4; its FEN and
its line have them on c4 and e4. The check above uses the FEN.

**Three wording points decided Grok's reading**, each quoted in its report:

- **"Make a half cage" in 1.1.** Grok counts a rook move as making a rank
  cage only when the rook changes rank, and a file cage only when it changes
  file. The author's program also keeps a move that leaves the smallest
  existing cage in place. No reached state separates the two.
- **A rule whose condition holds and whose move cannot be played.** Grok
  follows the review request and does not fall through to the next rule. No
  reached state has such a rule.
- **"Farther" at equal distance** in step 2 of phase zero: Grok returns both
  squares. This is finding C1.

## Comparison with the author's source

Grok read `src/krk/half.rs` against its reading and names seven places where
the program holds a test the text does not state, and four where its reading
decides something the program does not. None changed a move, rule number,
step, reply or ending on a paired state. The coordinator found each quoted
passage in the source at the packet commit.
[Grok's comparison](evidence/grok-krk-half-shared-2026-12-02/comparison-assessment/comparison.md)

| In the program, not in the text | Coordinator's note |
| --- | --- |
| Rank and file rules run only while that cage exists. | Grok found the cage present at every such decision of the paired states, the 2.R5 and 2.F5 trap apart, which both sides handle. |
| 2.R2 also fires with Black two ranks straight ahead of the rook. | On such a board the rook already checks Black with White to move; it is not a legal position. |
| The king approach square is used without the condition that Black is next to the rook's rank. | Grok's selector requires the condition, and all approach moves and rule numbers agree: the condition holds wherever 2.R6 or 2.F6 is reached. |
| The trap manoeuvre re-checks a stricter picture than the 2.R5 condition. | All trap moves and steps agree. |
| Phase zero accepts a step only in the corner picture. | Same as finding C1. |
| 1.2 falls through to the corner rules when no edge square is safe. | Grok's selector returns no move there, and the checker recorded none: no reached state has a rook off the edge without a safe edge square. |
| 1.1 keeps a move that preserves the smallest existing cage. | Same as the first wording point. |

Grok also notes the switch experiments `FR0` and `FF0` in the same file and
confirms from the source that the compared command does not use them.

## Explanations and companion

Daniel requested the optional fourth stage for this run. Grok received the
whole method document and the illustrated companion after its comparison was
frozen.
[Explanations review](evidence/grok-krk-half-shared-2026-12-02/explanations-and-companion/explanations-review.md) ·
[Companion review](evidence/grok-krk-half-shared-2026-12-02/explanations-and-companion/companion-review.md)

**No explanation, example or companion move disagrees with the selector.**
Grok replayed all 15 games with every variation: 134 White moves, each
permitted under the reached memory and carrying the printed rule and step.
It read all 45 diagrams as markup and checked pieces, arrows, approach rings
and cage shading against the positions. The longest game of the companion
has 37 White moves, the measured maximum.

The explanations settle none of the findings above, as expected: they add no
playing rule. Grok's points on the texts, each confirmed by the coordinator
in the supplied material:

| Point | Text | Coordinator's check |
| --- | --- | --- |
| E1 | Explanation of phase one: "One permitted preparation is **1.Rc8 Kc1 2.Rh8 Kd2 3.Rh3**. After each preparation, play resumes at 1.1." The third move is the 1.1 move itself, after which play proceeds to phase two. | Quote confirmed. From Kc4, Rc5 against Kb2 the author's program permits `c5a5`, `c5c8` and `c5h5` under 1.2. The companion game of the same start labels 3.Rh3 as 1.1 and continues in phase two. |
| E2 | Two examples, "1.1: choose the smallest rank cage" and "1.1: choose the smallest file cage", show the same position and the same sentence: "White may play **Rb1** or **Rd5**." | Confirmed. The program permits exactly these two moves under 1.1. |
| E3 | "Plan of play" has two steps, build and shrink, and does not mention phase zero. | Confirmed. The section calls itself an informal overview. |
| C4 | Four mating diagrams mark only Black's king; three others also shade the mating line. The legend says "Pale squares show the mating line where marked." | Confirmed in the files: `trap-03`, `phase-zero-file-03` and the two `variation-5-1-07` diagrams have one marked square; `complete-rank-15`, `complete-file-15` and `overview-3` have eight. |
| C5 | The second overview picture shows the retreat; its caption begins with the refusal. | Raised before as GH3 on 30 November and left unchanged then. |
| C6 | "Black's king is highlighted in orange" holds for mating diagrams only. | Confirmed: the walkthrough diagrams have no such square. The sentence follows the two on mating diagrams. |
| C7 | "Build a fence. Keep it." can be read as leaving the fence where it is. "Both checking techniques can shrink the cage" is completed only by the next sentence. | Wording of the companion's opening. Grok marks both as predictions. |

**Coverage requests.** Grok asks for the two continuations from Ke3, Rc5
against Ka7, where both half cages exist; for 1.4 with two safe corners; and
for a picture of the stalemates that phase zero avoids. The first and third
were requested on 30 November as well. The author's program permits
`c5c6` under 2.R1 and `c5b5` under 2.F1 from the first position, and `a1a8`
and `a1h1` under 1.4 from Grok's corner example Kc2, Ra1 against Kb4.

## Proposals and Daniel's decision

**Decision of 2 December 2026:** Daniel asked for all of Grok's comments on
the companion to be taken up. The playing instructions are unchanged. The
points on the method document's explanations, E1 to E3, were not part of this
decision and stayed open that day.

**Decision of 5 December 2026:** Daniel had all three points on the
explanations fixed. The instruction excerpt is unchanged, with the same
SHA-256 as above.

| Proposal | Status |
| --- | --- |
| Playing instructions: findings A to D ask that the sentences of phase two be limited to boards that still have the cage of the chosen direction, and that GH1 and GH2 be stated. | Not adopted. Daniel declined GH1 and GH2 on 30 November; none of the cited states is reached. |
| E1: end the preparation line at Rh3; Rc8 and Rh8 resume at 1.1, Rh3 is the 1.1 move and proceeds to phase two. | Done on 5 December: the preparation ends with 2.Rh8 Kd2, and the text says that 3.Rh3 is then the 1.1 move. |
| E2: one shared heading for the tied 1.1 example. | Done on 5 December: one example, “1.1: choose the smallest rank cage or the smallest file cage”. Both example games stay. |
| E3: name phase zero in the informal plan. | Done on 5 December: a note under the plan names the rare corner start. |
| C4, C6: mating line and orange king. | Done. All seven mating diagrams shade the mating line. The legend now reads: "Pale squares show the mating line, and the square of Black's king is light orange." |
| C5: caption of the second overview. | Done, with Grok's sentence: "After 5...Kc6 the rank cage has depth four. The refusal 5...Ka4 mates on move 7." |
| C7: "Build a fence. Keep it." | Done: "Build a fence, then move it closer. Drive Black to the edge." |
| C7: "Both checking techniques can shrink the cage." | Done. The sentence is removed; each check is now described by Black's answers to it. |
| Phase zero missing from the opening. | Done. The plan begins: "Check first for the rare corner start, where three rook moves mate." |
| "Stalemate prevention" in three game titles. | Done. The titles name the rare corner start; the third reads "0.2 comes first, although a file cage exists". |
| Stalemating moves of the phase-zero corner not shown. | Done in words, without a new picture: with Kc1, Rb2 against Ka1, "Kc2 and every rook move along rank 2 would stalemate Black, and no move mates at once." |
| Coverage: both directions from Ke3, Rc5 against Ka7. | Done: two short games, 7 and 5 White moves. |
| Coverage: 1.4 with two safe corners. | Done: one short game from Kc2, Ra1 against Kb4, 4 White moves. |
| Coverage: the tied 1.1 choice played on. | Done: two short games from Kc4, Rd1 against Ka6, 3 and 6 White moves. |
| "At the edge, it is mate": Grok offers "In these games …". | Kept. The sentence is true wherever the method gives such a check; Grok's counterexample is finding B1, a state play never reaches. |
| Coverage: the equal-distance waiting step and the instruction failures of findings A to D. | Not possible: these states are not reached from any start, so no game can show them. |

The five new games are lines of the author's graph. The companion check
replays all 55 illustrated games of the three methods against the production
program: every move is permitted and every rule label matches. While
rebuilding, the coordinator also moved the first row of "Short entry cases"
in the printable copy below its introduction, whose third line it overlapped
before.
[Companion](https://github.com/dlbbld/krk-and-kqk/blob/e54744832962f9fae8e297b599a1bd1a591e4b58/docs/methods/illustrated/krk-half-board.md) ·
[New games](../docs/methods/examples) ·
[Builder](https://github.com/dlbbld/krk-and-kqk/blob/e54744832962f9fae8e297b599a1bd1a591e4b58/tools/build_illustrated_guides.py)

## Player burden

Grok's predictions, from reading only:
[usability notes](evidence/grok-krk-half-shared-2026-12-02/initial/usability.md)

- **Phase zero** is one picture and three rook moves; the player remembers
  only the step.
- **Phase one** needs the test whether a half cage exists and a look at every
  rook square for the guarded exception of 1.1. After 1.2 to 1.4 the player
  must remember to look for the cage again.
- **Phase two** is the demanding part: a direction kept to the end and seven
  similar tests in order on every move. Grok expects errors in the order of
  the tests and with the trap picture. The king approach square is worked out
  anew each time, not stored.

## Time and tokens

| Stage | Time to the reviewer's end | Input tokens | Output tokens | of which reasoning |
| --- | ---: | ---: | ---: | ---: |
| 1. Reading, selector and five games | 69 min 54 s | 378,020 | 230,963 | 176,539 |
| 2. Blind result and assessment | 4 min 8 s | 20,881 | 15,279 | 9,411 |
| 3. Comparison and source assessment | 8 min 42 s | 48,476 | 29,636 | 24,176 |
| 4. Explanations and companion | 30 min 15 s | 209,679 | 92,808 | 59,993 |
| **Review** | **112 min 59 s** | **657,056** | **368,686** | **270,119** |

From the first request to the stage-four freeze the run took 114 min 25 s,
without a stop. The shared checker took 37 seconds and the comparison 45
seconds, copying included. The provider also reports 15,433,856 cache-read tokens and a cost of
11.60 US dollars. The probe before the review used a further 109,955 tokens.
[Ledger](evidence/grok-krk-half-shared-2026-12-02/receipts/usage.json)

Grok's [review of 18 November](grok-krk-half-review-2026-11-18.md) under the
earlier procedure took 93, 43 and 46 minutes for its three stages, 182
minutes. The first three stages now took 83 minutes. Stages two and three
fell from 89 minutes to 13.

## Isolation and evidence order

Grok CLI 1.0.67, model `grok-4.7`, effort high, under the separate macOS
account `reviewer`, with its own sandbox off inside a system sandbox applied
from outside and behind the coordinator's proxy. The setup, its probe and
its rehearsals are in the [preparation record](grok-krk-half-preparation-2026-12-02.md).
Before the first request the local packet manifest had the audited SHA-256
`7805fd53c2e9a0f870ff194813a4e21c9aef5796a4c178f04056cb6b71cd01d5`, all 13
sandbox checks passed and the account check found no session, memory, temp
entry or method text.
[Sandbox checks](evidence/grok-krk-half-shared-2026-12-02/receipts/sandbox-selftest.txt) ·
[Account check](evidence/grok-krk-half-shared-2026-12-02/receipts/account-check.txt) ·
[Driver log](evidence/grok-krk-half-shared-2026-12-02/receipts/driver-log.txt)

| Frozen | UTC | Content |
| --- | --- | --- |
| Stage one | 11:41:23 | Reading, selector `41b0e93b…e226`, five games, usability notes, access statement |
| Blind result | 11:42:00 | Checker `f379ab58…561c` on the frozen selector |
| Stage two | 11:46:10 | Grok's assessment of the blind result, before any author material |
| Comparison | 11:46:55 | Paired comparison `e922cffd…7ba7` and board comparison `674763c5…679e` against the author's graph `d1360df9…8ed2` |
| Stage three | 11:55:39 | Grok's comparison with the author's source |
| Stage four | 12:25:54 | Explanations review, companion review and Grok's replay program |

Each freeze has its file hashes and its access audit in the stage folder of
the [evidence](evidence/grok-krk-half-shared-2026-12-02). One session served
all four stages; it was resumed three times under the outer sandbox, which
the preparation had not yet exercised.

**Access.** The audits of stages one to three show no concern: no web
address in the run stream, no path outside the workspace, Grok's own folders
and the shared temp folder, and at the proxy only the provider's hosts
allowed and the CLI's usage statistics refused. The stage-four audit stopped
the driver on two web addresses. Both are the XML namespace attributes of
the companion's diagrams, which Grok read as markup from the supplied
archive; the coordinator read the audit and recorded this.
[Stage-four audit](evidence/grok-krk-half-shared-2026-12-02/explanations-and-companion/access-audit.txt) ·
[Coordinator's reading](evidence/grok-krk-half-shared-2026-12-02/explanations-and-companion/stage4-access-reviewed.txt)

Grok's access statements disclose two things about its own environment. Its
CLI compacted the session once during stage one, so the reading was written
from a summary of the earlier work plus the files; Grok ran every cited line
again while writing. And the CLI's session reminder lists bundled skill
documents, which Grok did not open.
[Access statement](evidence/grok-krk-half-shared-2026-12-02/initial/access.md)

**Close.** The coordinator closed the run by hand, as Codex's re-audit
required for the shared temp folders. The live workspace equalled the
stage-four freeze file for file. Grok had removed its own scratch files. The
session state and the two temp entries of the CLI were archived, read back
and removed, the proxy was stopped, and the account again holds no session
or memory.
[Close record](evidence/grok-krk-half-shared-2026-12-02/receipts/close.json)

## Limits

- The coordinator did not replay Grok's five sample games on their own. They
  are lines of the frozen selector, which the checker followed from every
  start.
- Of the fourth stage the coordinator checked the quoted sentences, the
  diagram markings and the five positions named above. The replay of all 134
  companion moves is Grok's.
- The four raw run streams and the archives of the CLI state stay with the
  coordinator and are not published. The stage folders hold the audits made
  from them.
- The driver does not pin the packet manifest. For this run the coordinator
  compared it by hand with the audited digest.
