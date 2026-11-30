# Grok high-level review of the three article methods, 2026-11-30

Reviewed commits on `codex/post-0.8.0`: KRK half-board and KRK quarter-board at `4f65f0f41b960b83550ff379c89f27d232e39109`; KQK Knight Follow at `c976816b8bce702b234332226852a700ba48b98d`, which rewords rules 3.1 and 4.3 and changes no program, companion, game or picture.

Runtime source identity `893b5879864c4c90` for all three.

All three independent implementations mated from every legal White-to-move start. The coordinator found exact agreement with each author graph for the starting moves, the longest mating length at each start, the moves on reached boards and the rule numbers. Grok reported that the definitions and playing instructions alone decided every move in all three methods. It found four sentences in the instructions that leave a case unstated; none of these cases occurs in play. Its other findings concern explanations, captions and coverage in the companions. The playing instructions and the program keep their reviewed text and behaviour.

This is the project's high-level development review. It is not one of the two qualifying reviews of the publication gate. [Procedure](../docs/high-level-review.md)

## Results

Longest lengths count White moves including mate. Each legal start has equal weight in the mean. The comparison is by board: it unites the choices across the remembered states of each reached White board and does not establish state-by-state identity. Each companion discloses a longest defence. The means, start counts, program and graph were withheld from the reviewer.

| Method | Starts mating / examined | Reached boards | Distinct board–move pairs | Maximum | Mean longest length |
| --- | ---: | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 175,168 | 216,344 | 37 | 18.143610705 |
| KRK quarter-board | 175,168 / 175,168 | 175,168 | 508,056 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 / 144,508 | 144,508 | 461,648 | 31 | 14.381792012 |

| Differences against the author | Half-board | Quarter-board | Knight Follow |
| --- | ---: | ---: | ---: |
| Missing or additional starting positions | 0 | 0 | 0 |
| Starts with different permitted moves | 0 | 0 | 0 |
| Starts with different longest lengths | 0 | 0 | 0 |
| Missing or additional reached boards | 0 | 0 | 0 |
| Reached boards with different permitted moves | 0 | 0 | 0 |
| Shared board–move pairs with different rule numbers | 0 | 0 | 0 |

The last row compares the set of rule numbers for each move; the per-rule counts are equal for every rule of every method. Each reviewer reported zero failing starts, instruction gaps, one-move-rule violations and premature endings, and no possible third occurrence of a board. Grok's own state counts (313,984, 176,672 and 399,564) use its own definition of a state and are not part of the comparison. [Half-board comparison](evidence/grok-high-level-2026-11-30/krk-half/comparison.json) · [Quarter-board comparison](evidence/grok-high-level-2026-11-30/krk-quarter/comparison.json) · [Knight Follow comparison](evidence/grok-high-level-2026-11-30/kqk-knight-follow/comparison.json)

## KRK half-board

Grok needed no explanation, example or companion passage to decide a move and found no contradiction between a playing instruction and a worked example. All 15 packet PGNs replayed with the printed rules and ended in mate. The companion's longest defence of 37 moves from Ka1, Rc1 against Kb3 is the measured maximum; 60 starts share it. [Interpretation report](evidence/grok-high-level-2026-11-30/krk-half/workspace/text-gaps.md) · [Companion report](evidence/grok-high-level-2026-11-30/krk-half/workspace/companion-review.md)

- **GH1. “Select rank or file” does not state the case of no half cage.** The three sentences cover a rank cage only, a file cage only and both. No reached state asks for a direction without a cage, so there is no position to show.
- **GH2. A starred rule whose named move cannot be played.** The note on (*) says such a rule allows exactly one move when it applies; “use the first one that supplies a candidate” points at the next rule. If the condition of 2.R3 held with the far-edge square blocked, the text would not say which reading applies. No reached position has that shape.
- **GH3. The second overview picture shows the retreat, under a caption that begins with the refusal.** The picture is Kc3, Rh5 against Kc6 after `5...Kc6`, a depth-four cage. Its cell is titled “The early mate trap” and begins “Refusal leads to mate on move 7.” Both sentences are true of the game.
- **GH4. Two captions say “choose” where the direction is forced.** In the corner game (Ke1, Rh1 against Kc1) after `1.Rh8 Kb1 2.Rc8`, every reply leaves only a file cage; the comment says “choose an available playing direction and keep it”. The longest-defence caption says “choose and keep file play” after `2.Rb1`, where again only a file cage exists.
- **GH5. “Continue with 2.R1 after the reply” can be read as naming the next move.** With Kc5, Ra6 against Kc7, `1.Ra7+ Kc8` is followed by `2.Kd6` under 2.R6. The comment uses the instruction's own referral; the next comment says “No earlier rule applies.”
- **GH6. The titles “0.1/0.2 stalemate prevention” describe a motive the instructions do not state.** With Kc1, Rb2 against Ka1 Black has no move and phase zero applies because its entry condition holds. Grok proposes a caption that says so.
- **Coverage.** Grok asks for the second branch of the tied 1.1 choice (Kc4, Rd1 against Ka6: `Rb1` or `Rd5`), the rank and file continuations from Ke3, Rc5 against Ka7, the reversed phase-zero waiting step (Ka3, Rb8 against Ka1: `Rc8`, `Rc7`, `Rc1#`), a picture of the stalemate that phase zero avoids, and the guarded 1.1 square (Kb1, Rh1 against Kd2: `Rc1`). The coordinator replayed all nine lines Grok supplies on the author graph; each is permitted with the stated rules and ends in mate. [Lines](evidence/grok-high-level-2026-11-30/krk-half/coordinator-check/grok-lines.txt) · [Result](evidence/grok-high-level-2026-11-30/krk-half/coordinator-check/replay_lines.txt)
- **Corrected reviewer statements.** Grok reports that no diagram highlights Black's king in orange. The seven mating diagrams fill the king's square in pale orange (`#efc6ae`), for example f8 in the move-15 mate of the complete rank game; Grok searched for the arrow colour only. Its report counts 43 diagrams; the packet has 45.

## KRK quarter-board

Grok needed no explanation, example or companion passage to decide a move. All 14 packet PGNs replayed with the printed rules and ended in mate. The longest defence of 36 moves from Kb1, Rh8 against Ke3 is the measured maximum. Grok also confirmed the method's length notes on the whole permitted graph: ordinary connection at most two White moves, phase two at most four, phase three at most 30, phase four at most 12. [Interpretation report](evidence/grok-high-level-2026-11-30/krk-quarter/workspace/text-gaps.md) · [Companion report](evidence/grok-high-level-2026-11-30/krk-quarter/workspace/companion-review.md)

- **GQ1. Nine comments explain a king approach with the condition of another branch.** The sentence “Our king approaches the king cage lock square, g3, while staying outside the valid quarter cage and next to the rook” stands on ten moves of the supporting games `rank`, `file`, `b3` and `b4`. Rules 4.R4 and 4.F4 use “outside the valid quarter cage” only in their diagonal branch. With Kd3, Re2 against Kg1, `14.Ke3` is the first branch: the king shares rank 3 with g3 and steps along it. With Kd1, Rc2 against Kb1, `3.Kd2` is the third branch, a step onto the rook's rank. Only `4.Kc3` in the `b4` game is the diagonal branch. Each move does land outside the cage and next to the rook, so the games follow the instruction; the reason given is not the selecting one. Game 1's prose already states the first branch directly. [All ten moves with their branch](evidence/grok-high-level-2026-11-30/krk-quarter/coordinator-check/caption_branches.txt)
- **GQ2. Step 2 of 3.2 names a direction that needs Black's king off the rook's line.** “Towards Black's king's rank” has no direction when Black's king is on the rook's rank, as with Kd4, Ra4 against Kf4. Step 2 is never the rule consulted in such a position.
- **GQ3. The diagonal branch of 4.R4 and 4.F4 presupposes a valid cage.** Every use of that branch in play has one.
- **GQ4. “Black attacks d4, so 3.2 supplies no move” is true for its position and could be over-read.** With Kd5, Rc4 against Kd3 the targets are c3 and d4; d4 is attacked and c3 is two king steps away. The instruction skips 3.2 when the king can move to neither target.
- **Coverage.** The largest tied sets are not shown: six 1.4 moves from Kb2, Rd4 against Kf1, four 2.2 moves from Kc3, Rb2 against Ka1 and three 1.2 moves from Kb1, Rd2 against Ke3. The immediate rank mate under 1.1 is not shown either: Kc1, Re4 against Ka1, `1.Ra4#`. The coordinator replayed Grok's lines on the author graph; the sets and rules are as stated and each complete line ends in mate. [Lines](evidence/grok-high-level-2026-11-30/krk-quarter/coordinator-check/grok-lines.txt) · [Result](evidence/grok-high-level-2026-11-30/krk-quarter/coordinator-check/replay_lines.txt)

## KQK Knight Follow

Grok needed no explanation, example or companion passage to decide a move. All 21 packet PGNs replayed with the printed rules and ended in mate, and all 28 diagrams matched their positions. The longest defence of 31 moves from Ka1, Qh3 against Kc2 is the measured maximum; 56 starts share it. [Interpretation report](evidence/grok-high-level-2026-11-30/kqk-knight-follow/workspace/text-gaps.md) · [Companion report](evidence/grok-high-level-2026-11-30/kqk-knight-follow/workspace/companion-review.md)

- **GK1. A phase-three explanation names a board that, set up as a new game, is played under 2.1.** The method's explanation says that with Ka1, Qc4 against Ka7 rule 3.4 offers `Qb5` and `Qc6`. The queen on c4 is not at knight distance from a7, so from the start phase two applies and 2.1 permits the same two moves. The author graph has this board as a fresh start under 2.1 and, reached later, under 3.4. The companion gives the predecessor: Kd3, Qa4 against Kb6, `1.Qc4 Ka7`. The moves are the same under either rule; the explanation gives no earlier move.
- **GK2. Rule 4.3 does not say which edge a corner king leaves.** “One square orthogonally off that edge” fits two squares for a king on a corner: with Ka1, Qb2 against Kh8 they are b1 and a2. That position has no target cage and is not a phase-four position. The 16 boards on which 4.3 is played have the king on d1, e1, d8, e8, a4, a5, h4 or h5. The coordinator adds that no queen cage lock square is diagonally next to a corner, so with the queen on a lock square the case cannot arise.
- **GK3. One comment says “the” queen cage lock square.** With Kd3, Qc6 against Kb8, `3.Qd7` carries “d7 is the queen cage lock square, so the target cage is now present.” The corner a8 has two, d7 and b5.
- **Coverage.** Grok asks for a tie in which one move shortens the defence: from Kb8, Qd2 against Kc6 all eight first moves are 1.2; `Qh2` keeps 31 and the others keep 21 to 28. It asks for both replies to one 2.2 move: from Ka1, Qb6 against Ke1, `1.Qb2 Kd1 2.Qc3` under 3.4 and `1...Kf1 2.Qd2` under 2.1. It asks for the sentence that `Qg6` would stalemate in the neighbouring-file example (Ka1, Qg1 against Kh8), which the method explanation has and the companion omits. [Coordinator check of GK1, GK2 and the two positions](evidence/grok-high-level-2026-11-30/kqk-knight-follow/coordinator-check/graph_checks.txt) · [Replayed lines](evidence/grok-high-level-2026-11-30/kqk-knight-follow/coordinator-check/replay_lines.txt)

## Wording for Daniel's decision

No position required an added playing instruction. Grok's wording proposals are recorded for the author's decision. None has been adopted by this review. The caption and coverage points above are companion feedback.

| Method | Text | Grok's proposal |
| --- | --- | --- |
| KRK half-board | Playing instructions, “Select rank or file” (GH1) | Add: “When this selection is made, at least one half cage exists. If neither exists, the direction is not determined by these rules.” |
| KRK half-board | Playing instructions, note on (*) (GH2) | Add: “If the move described by a starred rule cannot be played, that rule gives no move. Do not continue with a later rule.” |
| KRK quarter-board | Playing instructions, 3.2 step 2 (GQ2) | Say that Black's king is on a different rank from the rook in the file clause, and on a different file in the rank clause. |
| KRK quarter-board | Playing instructions, 4.R4 and 4.F4 (GQ3) | Say that the diagonal branch is applied when a valid quarter cage is present. |
| KQK Knight Follow | Playing instructions, 4.3 (GK2) | Add: “If the king is on a corner, this rule does not apply.” |
| KQK Knight Follow | Explanation of phase three (GK1) | “When play has already resumed at 3.1, with the king on a1, the queen on c4 and Black's king on a7, 3.4 offers Qb5 and Qc6.” |

## Author's decision, 2026-11-30

Daniel retained the playing instructions of all three methods. The five proposed additions to the playing instructions (GH1, GH2, GQ2, GQ3 and GK2) are not adopted. Grok's sentence for GK1 is not adopted either; the example in the explanation was rewritten instead.

Daniel approved four editorial changes, made in commit `a5b62ebe`. The method files of the two rook methods are identical to the reviewed commit. The Knight Follow file differs only in that example in its “Explanations” part.

| Finding | Change | Coordinator check on the author graph |
| --- | --- | --- |
| GQ1 | Nine comments in the supporting games `rank`, `file`, `b3` and `b4` explain the straight king step. | Eight moves are the first branch of 4.R4 or 4.F4, for example Kd3, Re2 against Kg1, `14.Ke3` towards g3. `3.Kd2` with Kd1, Rc2 and lock square b3 is the third branch. `4.Kc3` in `b4` keeps the diagonal wording and is the second branch. |
| GK1 | The example starts with Ka1, Qa4 against Kb6. | The graph permits only `1.Qc4`, under 3.3. After `1...Ka7` it permits `2.Qb5` and `2.Qc6` under 3.4. After `2.Qb5 Ka8` play continues under 4.4; after `2.Qc6 Kb8` it continues under 3.4. |
| GH4 | The corner game and the longest game say that only a file cage exists. | Corner game, Ke1, Rc8 against Kb1 after `2.Rc8`: after `Ka1`, `Ka2` and `Kb2` only a file cage exists and the next move is a file-play rule. Longest game, Ka1, Rb1 against Kc2 after `2.Rb1`: the same after `Kc3`, `Kd2` and `Kd3`. |
| GH5 | The interior-check game says to check the rank-play rules again from 2.R1. | Kc5, Ra7 against Kc8 after `1.Ra7+ Kc8`: the graph permits only `2.Kd6`, under 2.R6. |

All seven edited games replay on the author graph with every rule label and end in mate. [Checker](evidence/grok-high-level-2026-11-30/after-decision-check/check_fixes.py) · [half-board](evidence/grok-high-level-2026-11-30/after-decision-check/krk-half.txt) · [quarter-board](evidence/grok-high-level-2026-11-30/after-decision-check/krk-quarter.txt) · [Knight Follow](evidence/grok-high-level-2026-11-30/after-decision-check/kqk-knight-follow.txt)

GH3, GH6, GQ4, GK3 and the coverage requests were not part of this decision; those texts are unchanged.

## Isolation, freeze and reproduction

The coordinator directories named in the request were not on the review host. The coordinator checked out `4f65f0f4` in a separate worktree, built the two release binaries, exported the three graphs and rebuilt each packet with the committed builder. The graph checksums equal those recorded for the Gemini review of the same source identity. The Knight Follow packet was rebuilt at `c976816b`; only `method.md` differs from the packet at `4f65f0f4`. No comparison with the packets prepared elsewhere was possible. [Graph, packet and session provenance](evidence/grok-high-level-2026-11-30/author-provenance.json)

Each review ran as a separate session of Grok 4.7 (Grok CLI 1.0.67, effort high, web search disabled, sandbox profile `review`) under a separate macOS account that cannot read the coordinator's home folder. The workspace received only the inner packet folder: 63, 65 and 52 files, with 15, 14 and 21 PGNs and 45, 48 and 28 diagrams. The only prompt was “Read prompt.md in this folder and follow it.” No resume message and no clarification was sent. Before each launch the account held no Grok session, no memory file and no reviewer file with method content; after each run the workspace, sessions and temporary files were archived and removed. The runs took 60, 89 and 63 minutes.

The run streams contain no project path and no web address other than SVG namespaces and examples inside Grok's own tool instructions. Each session read Grok's bundled skill note on long-running tasks. Grok compacted its own context once in the half-board session, twice in the quarter-board session and once in the Knight Follow session, continuing from its own summary each time; the Knight Follow access record does not mention this. [Stream audits](evidence/grok-high-level-2026-11-30/krk-half/coordinator-check/stream_audit.txt) · [quarter-board](evidence/grok-high-level-2026-11-30/krk-quarter/coordinator-check/stream_audit.txt) · [Knight Follow](evidence/grok-high-level-2026-11-30/kqk-knight-follow/coordinator-check/stream_audit.txt)

Two coordinator deviations are recorded in the run checks.

- Before the first launch, 22 temporary files of another coordinator session under `/private/tmp` were world-readable and contained project terms. Their permissions were restricted and a rescan from the reviewer account was clean. [Pre-run check](evidence/grok-high-level-2026-11-30/krk-half/pre-run-check.txt)
- After the half-board freeze, the cleanup removed Grok's temporary measurement log, an empty session folder and a lock file without archiving them. The results are in the frozen workspace and every command is in the frozen run stream. The script was corrected before the next run. [After-run check](evidence/grok-high-level-2026-11-30/krk-half/after-run-check.txt)

Each reviewer folder was frozen with a SHA-256 list (136, 138 and 108 files) before any comparison, and the lists verified afterwards. In the repository, under `decisions/evidence/grok-high-level-2026-11-30/`: for each method the packet with its manifest, `FREEZE.txt`, `SHA256SUMS`, the launch file, the pre-run and after-run checks, the comparison, the coordinator's checks and every file Grok wrote. The two result tables are stored compressed; `SHA256SUMS` lists the uncompressed files. Outside the repository, in `/Users/claudecode/review-high-level/` on the iMac: the complete frozen folders with Grok's sessions and run streams, the author graphs and the archives of the reviewer account after each run.

To reproduce, build the two Rust release binaries at the reviewed commit and export the graph with the command in `author-provenance.json`. Unpack the tables and compare with `python tools/high_level_review_compare.py --graph <graph> --per-start per-start.tsv --reached reached.tsv --output comparison.json`. Grok's measurement commands are in each `measurement.md`. The coordinator's checks run with `replay_lines.py <graph> <lines file>`, `caption_branches.py <games folder>` and `graph_checks.py <graph>` from the evidence folder's `coordinator` directory.
