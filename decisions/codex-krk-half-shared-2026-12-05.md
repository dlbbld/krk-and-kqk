# Codex's independent AI review of KRK half-board, 5 December 2026

Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. The
instruction excerpt has SHA-256
`2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`, the
excerpt Gemini, Grok and Claude Code reviewed. Reviewer Codex CLI
0.174.0-alpha.17, model `gpt-6.2-sol`, effort high. Coordinator Claude Code,
launched from commit `3b34d274`.
[Preparation](codex-krk-half-preparation-2026-12-05.md) ·
[Codex's clearance of the coordinator](codex-krk-half-preparation-clearance-2026-12-06.md)

**This review is a further cross-check.** Codex co-authored the methods, so
the review is not one of the two other AI reviewers of the
[publication gate](../publication-readiness.md). It has the three stages of
an independent AI review: reading, blind result, comparison. There was no
fourth stage.

**Codex's verdict is complete equivalence of the compared play.** Its
selector, written from the isolated instructions, mates from all 175,168
legal starts and agrees with the author's program on every paired state.
Codex reports no instruction failure. Its boundary findings concern
memories it set by hand; the coordinator checked that none of them is
reached in play. **No method correction is proposed.** The playing
instructions are unchanged.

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

The board-level comparison agrees on each start's longest length and on the
rule numbers of all 216,344 distinct reached board/move pairs. The figures
equal those of Grok's and Claude Code's reviews and of the method document.
Codex saved no corrected selector and no second reading.
[Blind result](evidence/codex-krk-half-shared-2026-12-05/blind-original/summary.json) ·
[Paired result](evidence/codex-krk-half-shared-2026-12-05/paired-original/paired.json) ·
[Board-level result](evidence/codex-krk-half-shared-2026-12-05/paired-original/by-board.json)

## Findings on the playing instructions

Codex found no instruction/continuation mismatch and no starred rule with
several moves. Its reading lists three cases that the text does not cover,
each tested with a memory Codex set by hand:
[Codex's reading](evidence/codex-krk-half-shared-2026-12-05/workspace/reading.md)

| Finding | What Codex states | In play |
| --- | --- | --- |
| No cage on phase-two entry | "Otherwise, both half cages exist: choose either direction" has no case for neither cage. Kc4, Rh6 against Ka5 with the memory "phase two" is a direction gap. | Reached only after the trap check 1.Rh6+ Ka5, where both programs play 2.Rg6 under 2.R5, and from a fresh start, where both play 1.3. |
| No cage at a tightening referral | The same board with the memory "continue with 2.R1": 2.R1 has no depth to reduce. Codex reports a gap and does not fall through. | Same as above. |
| Undefined approach square | 2.R6 and 2.F6 use the king approach square, defined only with Black's king next to the rook's line. Codex returns a gap if it is undefined. | Never reached: the selector recorded no gap, and Codex shows that the earlier rules cover the other distances. |

The first two are the question Grok raised as D1, C2 and C3, and as GH1 and
GH2 in its [high-level review](grok-high-level-three-methods-2026-11-30.md).
Daniel declined those additions on 30 November. The third is the point of
the second proposal of [Claude Code's review](claude-krk-half-shared-2026-12-05.md#proposals-for-daniels-decision).
[Check of the cited boards](evidence/codex-krk-half-shared-2026-12-05/receipts/cited-states.txt)

**Three wording points decided Codex's reading**, each quoted in its report:

- **"Determine the king approach square anew … If our king is elsewhere,
  move it towards that square."** How to treat the target where its
  definition does not apply. Codex returns a gap; reading it as an
  inapplicable rule would allow a waiting move. Not reached.
- **"If both can be made, either may be chosen, even when their depths
  differ."** Clear to Codex: it minimizes within each direction and keeps
  both. From Kb2, Ra1 against Ke7 both programs permit Ra6 and Rd1 under 1.1.
- **"Move the rook onto Black's king's file: mate."** Codex reads it as a
  move that claims mate, not as a search for a mating move, so that a false
  claim would be visible to the checker. None was found.

Codex proposes no change to the playing instructions. Its usability notes
offer equivalent wordings as predictions about players.

## Comparison with the author's source

Codex read `src/krk/half.rs` against its reading. It names the places where
the program decides more or less than the text. None changed a move, rule
number, step, reply or ending on a paired state. The coordinator found each
quoted passage in the source at the packet commit and checked the three
boards Codex cites in the paired states.
[Codex's comparison](evidence/codex-krk-half-shared-2026-12-05/workspace/comparison.md)

| In the program | Codex's reading | Coordinator's note |
| --- | --- | --- |
| A start that is not a legal position returns no move. | Starts within the stated domain only. | No difference on legal starts. |
| Phase zero starts only if the trap's first move exists, and later steps recheck the corner picture. | Enters on the stated condition and remembers the step. | With Ka6, Rc4 against Kb1 and the memory "0.1 step 2" Codex's selector plays c4c5, the program nothing. The board is reached only under 2.R1, where both play c4c3. |
| 1.1 searches both directions even when a cage exists. | No cage exists when 1.1 is reached. | With Kb2, Ra4 against Ke7 and the memory "1.1" the program also offers a4a6. The board is reached only under 2.R1, where both play a4a6. Codex argues that 1.1 is never reached with a cage. Grok named the same point as "make a half cage". |
| Cage depth counts one line less. | Counts the rook line. | Every comparison of depths is the same. |
| 2.R2 and 2.F2 test a prospective square. | Tests the knight's-move picture. | Codex shows that the tests coincide in a retained cage. |
| The trap check of 2.R5 and 2.F5 is made only when the base rules would approach or wait. | Tests the trap before approach and waiting. | The same while a later rule supplies a move; all trap moves agree. |
| The approach square is computed without the condition that Black is next to the rook's line. | Gap if undefined. | Same as the finding above; Claude Code's review named it too. |
| A true condition without a legal move returns no move. | Continues with the next rule. | No reached state has such a rule. |

Codex also notes the switch experiments `FR0` and `FF0` in the same file and
confirms that the compared command does not use them.

## Player burden

Codex's predictions, from reading only:
[usability notes](evidence/codex-krk-half-shared-2026-12-05/workspace/usability.md)

- **Phase zero:** recognizing the rare corner start before the cage rules is
  harder than its three moves; the board-edge reversal of the waiting move
  is a likely error.
- **Phase one:** comparing reachable ranks and files is the main work. A
  player may compare depths across the two directions or misapply the
  guard exception of 1.1.
- **Phase two:** seven tests in order on every move. Codex expects errors
  in keeping an old approach square after Black moves and in starting the
  trap after every check.

## Time and tokens

| Stage | Time to the reviewer's end | Input tokens | of which cached | Output tokens | of which reasoning |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. Reading, selector and five games | 12 min 40 s | 564,754 | 528,384 | 36,938 | 15,012 |
| 2. Blind result and assessment | 3 min 5 s | 640,759 | 626,304 | 8,644 | 2,373 |
| 3. Comparison and source assessment | 4 min 26 s | 974,672 | 946,688 | 12,600 | 4,588 |
| **Review** | **20 min 11 s** | **2,180,185** | **2,101,376** | **58,182** | **21,973** |

From the launch to the stage-three freeze the run took 22 min 30 s,
including one stop for the stage-one access audit. The shared checker took
33 seconds and the comparison 42 seconds. After the last response the
session file showed 54.0% of the account's weekly Codex allowance used.
[Ledger](evidence/codex-krk-half-shared-2026-12-05/receipts/usage.json)

## Isolation and evidence order

Codex CLI under the separate macOS account `reviewer`, with its own sandbox
off inside a system sandbox applied from outside and behind the
coordinator's proxy. Connected apps, plugins, browser and computer use,
memories, sub-agents and web search were switched off on every request. The
setup, its probe, its rehearsals and Codex's three audits of the scripts are
in the [preparation record](codex-krk-half-preparation-2026-12-05.md).
Before the first request the packet manifest had the recorded SHA-256
`aa9f02e0…7a78`, all 16 sandbox checks passed and the account check found
no session, memory, log, temp entry or method text.
[Sandbox checks](evidence/codex-krk-half-shared-2026-12-05/receipts/sandbox-selftest.txt) ·
[Account check](evidence/codex-krk-half-shared-2026-12-05/receipts/account-check.txt) ·
[Driver log](evidence/codex-krk-half-shared-2026-12-05/receipts/driver-log.txt)

| Frozen | UTC | Content |
| --- | --- | --- |
| Stage one | 23:21:39 | Reading, selector `c451dba0…5f72`, five games, usability notes, access statement |
| Blind result | 23:23:13 | Checker `f379ab58…561c` on the frozen selector |
| Stage two | 23:26:19 | Codex's assessment of the blind result, before any author material |
| Comparison | 23:27:01 | Paired comparison `e922cffd…7ba7` and board comparison `c6761558…f504` against the author's graph `d1360df9…8ed2` |
| Stage three | 23:31:27 | Codex's comparison with the author's source |

One session served the three stages. Each freeze holds its file hashes, its
access audit and the CLI's own record. Every record names the launched
session and only `gpt-6.2-sol` at effort high, for each turn and each of its
responses, and only the local tools.
[Record of stage three](evidence/codex-krk-half-shared-2026-12-05/comparison-assessment/stage3-recorded.txt)

**Access.** The audits of stages two and three show no concern. The
stage-one audit stopped the driver on two points. Both come from the output
of `pip show python-chess` in Codex's terminal: the package's home-page
address on GitHub, and pip's warning that its cache folder is not writable.
No request left for either. The proxy allowed only `chatgpt.com` and
`ab.chatgpt.com` and refused only the driver's own test host. The
coordinator read the audit and recorded this.
[Stage-one audit](evidence/codex-krk-half-shared-2026-12-05/initial/access-audit.txt) ·
[Coordinator's reading](evidence/codex-krk-half-shared-2026-12-05/initial/stage1-access-reviewed.txt)

Codex's access statement says that it checked for `AGENTS.md` files in its
folder and the folders above, found none, and could not list the parent
folder. It names its model only as "based on GPT-6"; the CLI's record names
`gpt-6.2-sol`.
[Access statement](evidence/codex-krk-half-shared-2026-12-05/workspace/access.md)

**Close.** The live workspace equalled the stage-three freeze file for file.
Codex left no temp entry. The CLI's sessions, databases and logs were
archived, read back and removed, the proxy was stopped, and the account
again holds no Codex session or memory.
[Close record](evidence/codex-krk-half-shared-2026-12-05/receipts/close.json)

## Limits

- The coordinator did not replay Codex's five sample games on their own.
  They are lines of the frozen selector, which the checker followed from
  every start.
- The folder `workspace` of the evidence is Codex's workspace as frozen after
  stage three, without the 7.5 MB `blind-result/reached.tsv`, which is in
  `blind-original` compressed. Every file in it has the hash the stage-three
  freeze lists; the deliverables of the earlier stages are unchanged in it.
  The folders `initial`, `blind-assessment` and `comparison-assessment` hold
  each freeze's hash list, access audit, inputs record and the CLI's record.
- The raw run streams and the archive of the CLI's state stay with the
  coordinator and are not published: the session files hold account
  identifiers. The stage folders hold the audits and records made from them.
- Codex audited the coordinator scripts it ran under and, as auditor on
  another machine, regenerated the packet. The reviewer was a fresh Codex
  session in the isolated account, without memory, connectors or access to
  the repository. Like any Codex session it may carry knowledge of the
  public project from its training; that is one reason this review is a
  cross-check outside the gate.
