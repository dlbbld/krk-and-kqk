# Gemini's independent AI review of KRK half-board, 6 December 2026

Packet candidate `ab28d64bb15e685ca68fbb1d95ebd2e226e1cd67` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. The
instruction excerpt has SHA-256
`2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c`, the
excerpt Grok, Claude Code and Codex reviewed. Reviewer Gemini 4 Carbon High
(`gemini-4-carbon-high`, effort high) in the Antigravity CLI 1.4.6 on the
project's iMac. Coordinator Claude Code.

**Why this run.** Gemini's [earlier review of this
excerpt](gemini-krk-half-instruction-first-2026-12-01.md) measured and
compared with programs Gemini wrote itself. In this run Gemini wrote only the
selector, and the coordinator measured and compared it with the project's
audited shared checker and comparison program, as the
[current procedure](../docs/instruction-litmus-test.md) requires.

**Gemini's verdict is complete equivalence.** Its selector, written from the
isolated instructions, mates from all 175,168 legal starts and agrees with the
author's program on every paired state: the same permitted moves, rule
numbers, manoeuvre steps, continuations, Black replies and game endings.
The checker found no failure, no instruction gap, no one-move violation and
no instruction/continuation mismatch. **No method correction is proposed.**
No permitted move, priority or continuation changed. Gemini's wording
points and proposals are listed below with Daniel's decisions; he adopted
one, so the instructions now say “Start with phase zero.”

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
equal those of the reviews by Grok, Claude Code and Codex and of the method
document. Gemini saved no corrected selector and no second reading.
[Blind result](evidence/gemini-krk-half-shared-2026-12-06/blind-original/summary.json) ·
[Paired result](evidence/gemini-krk-half-shared-2026-12-06/paired-original/paired.json) ·
[Board-level result](evidence/gemini-krk-half-shared-2026-12-06/paired-original/by-board.json)

## Findings on the playing instructions

Gemini's reading lists five findings. None is reached in play: the checker
followed every permitted move from every start and the selector reported no
gap.
[Gemini's reading](evidence/gemini-krk-half-shared-2026-12-06/workspace/reading.md) ·
[Blind assessment](evidence/gemini-krk-half-shared-2026-12-06/workspace/measurement.md)

| Finding | What Gemini states | In play | Daniel's decision |
| --- | --- | --- | --- |
| 1. Approach square undefined | 2.R6 and 2.F6 use the king approach square, which is defined only with Black's king next to the rook's line. Gemini returns a gap if it is undefined. Its example is a memory set by hand without a cage. | Never reached. Gemini argues that 2.R1, 2.R2 and the cage leave only that case. Claude Code and Codex named the same point on 5 December. | **Declined.** The definition states when the square exists. The check below confirms that it exists whenever it is used. |
| 2. No cage on phase-two entry | "Otherwise, both half cages exist: choose either direction" has no case for neither cage. | Never reached. Grok, Codex and Claude Code raised the same point. | **Declined on 30 November and confirmed on 6 December.** Rule 1.1 establishes a cage before proceeding to phase two. A starting position that skips phase one already has a cage. The direction choice belongs at the common phase-two entry. Explicit references to 2.R1 and 2.F1 are a [potential improvement](../TASKS.md#potential-method-instruction-improvements). |
| 3. Scope of "as much as possible" in 2.R1 and 2.F1 | 1.1 says "such a move". 2.R1 and 2.F1 do not repeat the restriction on attacked squares. From Ka1, Rh2 against Kg5, h2h4 would tighten more but loses the rook. | Both programs interpret the restriction as applying to the tightening and play h2h3. The full comparison found no difference. | **Declined.** The second use of “tighten” refers to the kind of move just described, which avoids a square Black's king attacks. |
| 4. Unused general provisions | "How to follow the instructions" describes resuming after a manoeuvre and referrals to a numbered rule in a later phase. | All four Half-board manoeuvres end in mate. Its numbered rule referrals stay within the same phase. | **Declined.** Daniel kept the shared wording for readers who use more than one method. |
| 5. "Start with the first phase" | It could be read as "Phase one". Read so, Phase zero is skipped for ever, and from `k7/8/K7/1R6/8/8/8/8 w - - 0 1` 1.1 plays b5b7, stalemate. Gemini reads it as Phase zero, the first phase listed. | Both programs start with Phase zero. Claude Code proposed "Start with phase zero" on 5 December. | **Adopted on 6 December.** The instructions now say “Start with phase zero.” The [candidate record](readiness-1.0.0-2026-12-06.md#reviewed-playing-instructions) verifies that the frozen selectors already start there. |

**Finding 1, check on 6 December.** Codex checked the retained graph for runtime identity
`443117dacc17f82e`. The square was defined and on the board in all 25,152
decisions under 2.R6 and all 25,152 under 2.F6. It was also defined at
all 808 decisions under 2.R7 and all 808 under 2.F7, where the king was
already on the square. The
[priority report](evidence/checks-for-all-three-methods-2026-12-05/priority-tightened-2026-12-06/skipped-condition-krk-half.json)
also reports zero undefined conditions.

**Three wording points decided Gemini's reading**, each quoted in its report:

- **"tighten as much as possible" (2.R1, 2.F1).** Finding 3. Clear in
  context, checked because 1.1 is worded differently.
- **"move it one square inward" (2.R7, 2.F7 and step 1 of the trap
  mates).** Read with the definition of *inward*: off the edge file or rank,
  not along it. Gemini calls this a real uncertainty that the definition
  settled.
- **"to check", ": mate." and "A check on rank 1 or rank 8 is mate".** Read
  as statements of the move's effect that set the stated ending, not as a
  filter by checkmate. A false claim of mate would have been visible to the
  checker; none was found.

## Comparison with the author's source

Gemini read `src/krk/half.rs` against its reading and lists, in both
directions, the conditions and safeguards one side has and the other lacks.
None changed a move, rule number, step, reply or ending on a paired state.
[Gemini's comparison](evidence/gemini-krk-half-shared-2026-12-06/workspace/comparison.md)

- **Two differences of representation.** The program starts with the same
  memory it uses in the middle of the game, and it decides after the 2.R5
  check, on the next move, whether the cage survived; Gemini's selector
  decides after Black's reply. Gemini attributes to them that the author's
  graph has 242,840 nodes and the paired walk 313,984 pairs, with no move
  different.
- **In the program, not in the text.** The switch experiments `FR0` and
  `FF0` (unused by `krk_daniel --half`); Phase zero's later steps check the
  exact corner picture; the trap mate checks the exact refusal picture;
  2.R2 and 2.F2 test the attacked tightening square rather than the
  knight's-move picture; one cage test guards all of Phase two, and an
  assertion guards the trap check. Gemini shows for each why the moves
  coincide in reached play.
- **In Gemini's reading, not in the program.** The domain check of the
  approach square; the split of 2.R4 and 2.F4 into a mating and a
  non-mating check; the one-move marks; a gap when no cage exists at the
  direction choice; explicit tests for "onto" and "another corner".

Codex made the same observations on 5 December.

## Player burden

Gemini's predictions, from reading only, all marked as predictions:
[usability notes](evidence/gemini-krk-half-shared-2026-12-06/workspace/usability.md)

- **Phase zero:** easy to execute but easy to forget at move one; a player
  who skips it can stalemate the cornered king with 1.1.
- **Phase one:** short; the likely errors are treating a king on the rook's
  line as a cage, and misapplying the guard exception of 1.1 elsewhere.
- **Phase two:** seven ordered tests on every move. Gemini expects errors in
  skipping 2.R3 when our king guards the rook, tightening onto an attacked
  square under 2.R1, reversing the side step of the approach square,
  overlooking the trap check, and stepping "inward" along the edge.

## Gemini's proposals for Daniel's decision

Gemini offers these as wordings it predicts to be equivalent. The table
records Daniel's decisions as they are made. A change to the text a player
follows would need a check that the same moves remain available.

| Proposal | Note |
| --- | --- |
| Renumber the phases 1 to 3, or name Phase zero where the procedure says "the first phase". | **Adopted the second option.** See finding 5. |
| 2.R1 and 2.F1: "tighten as much as possible by such a move". | **Declined.** The existing wording carries the restriction through to the second use of “tighten”. See finding 3. |
| 2.R7, 2.F7 and step 1 of the trap mates: "move it one square off that edge file (to file b or g)". | **Declined on 6 December.** The rule names the edge and the definition of *inward* points towards the board's interior. This gives one destination. On the retained Half-board graph for runtime identity `443117dacc17f82e`, Codex checked all 344 choices that use this branch. Each moves the rook one square off the specified edge along its existing rank or file. |
| Approach square: "step one square along that rank towards the centre (files d–e)". | **Deferred with alternative wording.** Daniel preferred “towards the farther edge of the board”, which selects a direction even from the central files or ranks. Both versions of that alternative are in [potential method instruction improvements](../TASKS.md#potential-method-instruction-improvements). |
| 0.1 and 0.2 step 1: "move the rook one square away from the kings' file". | **Declined.** The entry condition establishes that the rook is on the neighbouring file or rank. Step 1 gives the destination directly. Daniel decided to keep that wording and omit an extra note about the rook's starting square. |
| 1.1: "move the rook as close to Black's king's line as possible" in place of the smallest depth. | **Declined.** Daniel kept the smallest-cage wording. Cage depth already identifies the closest safe separating line in each direction. The rule expressly allows either direction if both cages can be made. |
| A symmetric statement of the 2.R5 and 2.F5 condition as one picture. | **Declined.** Gemini proposed a verbal mnemonic with bracketed rank and file alternatives. Daniel kept each playing rule self-contained in text, with the actual ranks and files named for that direction. |

## Time and tokens

| Stage | Request | Input tokens | Output tokens | of which thinking | Cache-read tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. Reading, selector, five games | 38 min 40 s | 299,637 | 203,822 | 127,265 | 7,490,253 |
| 2. Blind result and assessment | 3 min 28 s | 41,483 | 17,156 | 7,239 | 2,720,670 |
| 3. Comparison and source assessment | 5 min 9 s | 71,755 | 25,024 | 12,770 | 4,461,614 |
| **Review** | **47 min 17 s** | **412,875** | **246,002** | **147,274** | **14,672,537** |

From the first request to the stage-three freeze the run took 50 min 9 s.
The shared checker took 33 seconds and the comparison 41 seconds. Gemini
saved its last stage-three edit at 01:25 UTC; its next turn was refused with
"Individual quota reached", resetting in about four hours. Both stage-three
files were complete; no request was repeated.
[Ledger](evidence/gemini-krk-half-shared-2026-12-06/receipts/usage.json)

## Isolation and evidence order

**Model.** The CLI's inventory listed neither Argon nor Flash, the two
approved models. Daniel chose Gemini 4 Carbon High in chat on 6 December,
the model of Gemini's reviews of 1 and 2 December. The CLI's stream named
`gemini-4-carbon-high` at the start of each request, its log named "Gemini 4
Carbon (High)" for every model setting, and the tool-policy hook saw that
model on every tool call. One conversation served the three stages.
[CLI and model record](evidence/gemini-krk-half-shared-2026-12-06/preflight/cli.txt)

**Machine.** The request named the Windows notebook, which the iMac cannot
reach, and the [coordinator scripts](../tools/review_coordinator/README.md)
support only Grok and Codex. Daniel chose to have the run coordinated by
hand on the iMac. The measuring and comparing ran unchanged through
`coordinator_run.py` of the cleared commit `ffb24851`; Gemini's side ran
through small wrappers written for this run.
[Wrappers](evidence/gemini-krk-half-shared-2026-12-06/coordinator)

- **Account and workspace.** The separate macOS account `reviewer`, a fresh
  empty workspace holding only the three packet files, whose hashes match the
  manifest. Before the review the CLI's conversations, summaries, logs and
  five old project records from October were archived and removed.
- **Sandbox.** The CLI and every command it started ran in a
  [system sandbox](evidence/gemini-krk-half-shared-2026-12-06/coordinator/agy_sandbox.sb)
  applied from outside: reading only the workspace and the CLI's own folder,
  no home folder, no shared temp folder; writing only the workspace, the
  CLI's state and the account's own temp folder; the CLI's settings and the
  tool policy read-only. A self-test without Gemini confirmed each
  restriction.
  [Sandbox self-test](evidence/gemini-krk-half-shared-2026-12-06/preflight/sandbox-selftest.txt)
- **Network.** No connection except the coordinator's allow-list proxy,
  which let through `googleapis.com` and `google.com` only and recorded every
  request. It refused the CLI's feature-flag host and an image host. The CLI
  needs a loopback port for its own language server, so loopback
  connections had to be allowed. A refusal of single ports after that allow
  has no effect in the macOS sandbox (tested), so other local servers on the
  loopback interface stayed reachable: the listening ports were recorded at
  every request. They were local servers of other Claude Code sessions, which
  answered a plain request with "not found", an unrelated two-player chess
  board, and three other local services. No command of Gemini's names a
  socket, an address, a URL or a path outside the workspace.
  [Proxy log](evidence/gemini-krk-half-shared-2026-12-06/receipts/proxy.jsonl)
- **Tools.** A pre-tool hook allowed only local file and terminal tools and
  refused every other tool, as in Gemini's reviews of 1 December. It also
  refused commands calling the CLI's `agentapi` helper, which can open
  further conversations with other models. Three content-free probes showed
  web search refused, commands running, the repository and home folder
  unreadable, and `agentapi` refused. During the review the hook allowed
  every call and refused none.
  [Probes](evidence/gemini-krk-half-shared-2026-12-06/preflight/probe) ·
  [Tool policy](evidence/gemini-krk-half-shared-2026-12-06/coordinator/local-tool-policy.py)
- **Clarifications.** Each request carried the recorded sentence that no
  clarification is available. Gemini asked none.

| Frozen | UTC | Content |
| --- | --- | --- |
| Stage one | 01:14:54 | Reading, selector `39572975…d378`, five games, usability notes, access statement |
| Blind result | 01:15:31 | Checker `f379ab58…561c` on the frozen selector |
| Stage two | 01:19:24 | Gemini's assessment of the blind result, before any author material |
| Comparison | 01:20:10 | Paired comparison `e922cffd…7ba7` and board comparison `c6761558…f504` against the author's graph `d1360df9…8ed2` |
| Stage three | 01:25:55 | Gemini's comparison with the author's source |

The first stage-one snapshot also held macOS metadata files beside each
file. It was replaced, before anything used it, by a snapshot without them;
every file of Gemini's has the same hash in both. Each freeze lists its file
hashes, and its folder holds the request, the hashes of what was given, the
tool policy's log, a trace of every tool call and the sandbox profile.
[Stage one](evidence/gemini-krk-half-shared-2026-12-06/initial) ·
[Stage two](evidence/gemini-krk-half-shared-2026-12-06/blind-assessment) ·
[Stage three](evidence/gemini-krk-half-shared-2026-12-06/comparison-assessment)

**Access.** In all three stages Gemini read and wrote only files in its
workspace. At stage three it twice read the saved output of its own earlier
command, which the CLI keeps in its conversation folder. Its stage-three
access statement lists `edit_file` among the tools not used; the CLI's
record shows three edits to `comparison.md`. Gemini says it had no prior
memory of the project. Like any model it may carry knowledge of the public
project from training.
[Access statement](evidence/gemini-krk-half-shared-2026-12-06/workspace/access.md) ·
[Stage-three trace](evidence/gemini-krk-half-shared-2026-12-06/comparison-assessment/tool-trace.tsv)

**Close.** The live workspace equalled the stage-three freeze file for file.
Gemini left nothing in the shared temp folders. The CLI's conversation,
logs and summaries, the hook and the workspace were archived and removed,
the reviewer's earlier CLI settings were restored and the proxy was stopped.
[Close record](evidence/gemini-krk-half-shared-2026-12-06/receipts/close.json)

## Limits

- The isolation wrappers were written for this run and not audited by Codex
  before it. The measuring and comparing programs and `coordinator_run.py`
  are the audited, cleared versions. A rehearsal on Codex's frozen selector
  reproduced Codex's recorded figures exactly before Gemini's selector was
  run. [Graph and rehearsal](evidence/gemini-krk-half-shared-2026-12-06/preflight/graph-and-rehearsal.txt)
- Loopback ports stayed reachable, as described above.
- The coordinator did not replay Gemini's five sample games on their own.
  They are lines of the frozen selector, which the checker followed from
  every start.
- The folder `workspace` of the evidence is Gemini's workspace as frozen
  after stage three, without the compiled-cache folder and the 7.5 MB
  `blind-result/reached.tsv`, which is in `blind-original` compressed.
- The raw request streams, the CLI's logs and its conversation transcript
  stay with the coordinator: they hold the model's reasoning and the
  signed-in account's address. The tool traces and ledger are made from
  them.
- On 6 December Daniel had this review replace Gemini's review of
  1 December in the [coverage table](../publication-readiness.md).

## Reproduce

With the reviewed checkout, Python 3.12 and python-chess 1.11.1, using a
fresh output directory:

```sh
e=decisions/evidence/gemini-krk-half-shared-2026-12-06
out=$(mktemp -d)
python tools/review_checker.py --piece R --selector "$e/workspace/selector.py" --output "$out/blind"
cargo run --quiet --release --bin krk_daniel -- --half graph > "$out/graph.tsv"
python tools/review_paired_compare.py --piece R --selector "$e/workspace/selector.py" \
  --graph "$out/graph.tsv" --blind-summary "$out/blind/summary.json" \
  --output "$out/paired.json" --states "$out/states.jsonl" --differences "$out/differences.jsonl"
python tools/review_board_compare.py --graph "$out/graph.tsv" \
  --per-start "$out/blind/per-start.tsv" --reached "$out/blind/reached.tsv" --output "$out/by-board.json"
```
