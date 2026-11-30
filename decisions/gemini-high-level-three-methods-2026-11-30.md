# Gemini high-level review of the three article methods, 2026-11-30

Candidate commit `d3de1c1993860e82c3d9f09019481f18ebd8e2f2` on `codex/post-0.8.0`

Candidate runtime source identity `893b5879864c4c90`

All three independent implementations mated from every legal White-to-move start with the halfmove clock at zero. The coordinator found exact agreement with each author graph for the starting moves, longest mating length at each start, moves on reached boards and rule numbers. The reviews identified problems in examples and captions. The playing instructions and controllers retain their candidate text and behavior.

## Results

Longest lengths count White moves including mate. Each legal start has equal weight in the mean. The graph comparison unions the choices across remembered states of each reached White board. It does not establish state-by-state identity. Each companion already discloses a longest defence. The means, start counts, program and graph were withheld. This is the project's high-level development review. [Procedure](../docs/high-level-review.md)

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

The last row compares the set of rule numbers for each move. The pinned comparator attributes numbered manoeuvre steps to their parent rule. All three reviewers checked actual board history on both turns and reported zero possible third occurrences. Quarter-board can return to a board twice. Each reviewer reported zero losses, stalemates, instruction gaps, one-move guarantee violations and premature endings under rules requiring a reply. [Half-board comparison](evidence/gemini-high-level-2026-11-30/krk-half/author-comparison.json) · [Quarter-board comparison](evidence/gemini-high-level-2026-11-30/krk-quarter/author-comparison.json) · [Knight Follow comparison](evidence/gemini-high-level-2026-11-30/kqk-knight-follow/author-comparison.json)

## KRK half-board

Gemini used the playing instructions to choose moves. It used the review prompt and the companion to attribute the unnumbered trap-mate steps to the rule that triggered them. In the rank game after `5.Rh5+ Ka4`, White has Kc3 and Rh5 against Ka4. Both `6.Rg5 Ka3 7.Ra5#` White moves carry 2.R5. The file version uses 2.F5. All 15 packet PGNs replayed. [Interpretation report](evidence/gemini-high-level-2026-11-30/krk-half/text-gaps.md) · [Companion report](evidence/gemini-high-level-2026-11-30/krk-half/companion-review.md)

- **H1. The retreat and refusal PGNs point to numbered games from different positions.** With Kc3, Rh4 and black Ka5, `1.Rh5+` permits `...Ka4`, `...Ka6` and `...Kb6`. The cited retreat example starts with Kc5, Rh6 and black Ka7 and plays `1.Rh7+`. It shows the analogous idea. Its replies are different. The file examples likewise start with Kc3/Rd8 against Ke1 and Ke3/Rf8 against Kg1. Name the example and say it illustrates the other *type* of reply.
- **H2. The green ring can explain why the preceding rule was skipped.** Before `14.Rb7` in the complete rank game, White has Kf6 and Ra7 against **Kg8**. The ring on f6 explains why the king stays there under 2.R7. The frozen text-gaps report misplaces Black on g7, where the rook would already give check. The transposed game illustrates the same issue with `14.Rg2`. The final-rank shading observation is a display detail. The legend says what the pale squares represent and does not require every square on the mating line to be pale.
- **H3. Rule 1.4 already has a teaching game.** With Ke1 and Rh1 against Kc1, `1.Rh8` goes to another corner. The PGN is in the packet but is unlinked in the main companion. The full report supplies further examples for ties and edge cases.

## KRK quarter-board

Gemini reported that the definitions and playing instructions determined every move and continuation. It replayed all 12 packet PGNs. Its reading of “next to the rook” in 3.4 required no extra player test. The moves and their rule numbers agree even where the annotations give an incorrect reason. [Interpretation report](evidence/gemini-high-level-2026-11-30/krk-quarter/text-gaps.md) · [Companion report](evidence/gemini-high-level-2026-11-30/krk-quarter/companion-review.md)

- **Q1. Nine annotations in the longest-defence PGN give the wrong destination. Five also reverse the direction of the opposition change.** The repeated comment says White steps into opposition on e7. Only `31.Ke7` does that. At move 4, White has Kb1 and Ra2 against Kb3. The kings already share the b-file with b2 between them. `4.Ka1` steps **out** of opposition. Moves 10, 16, 22 and 28 also step out. Moves 7, 13, 19 and 25 step into opposition on a3, b4, c5 and d6. Gemini spotted the repeated square but also described `4.Ka1` as entering opposition. The coordinator replayed all ten occurrences. [Checked positions](evidence/gemini-high-level-2026-11-30/companion-positions.json)
- **Q2. The shrink-target legend and pictures differ.** With Kd5 and Rd4 against Ke1, `7.Ke4` uses the target e4 under 3.2, but the diagram has no ring there. With Kd5 and Rc4 against Kd3, the ring on d4 explains why 3.2 was skipped before `4.Kc5` under 3.4. In the rank finish with Kd3 and Re2 against Kg1, `13.Ke3` is selected because the king shares the lock square g3's rank. Landing on the rook's file is also true. The caption can make the selecting condition clearer. The printed move and rule label are correct.
- **Q3. The 1.2 example already has a cage.** With Ka3 and Rb5 against Kc2 after `1.Rb5+ Kc2`, the h1 rectangle contains 35 squares and the rook is unguarded. `2.Rb4` connects the pieces while preserving a valid cage. The heading “build a guarded cage directly” can obscure the distinction.
- **Q4. One position shows two underillustrated continuations of 2.3.** With Kc1 and Rd1 against Ka2, `1.Rd2+ Ka1` leads to the corner manoeuvre under 2.1, while `1...Kb3` produces a valid cage and `2.Rc2` under 3.1. The longest defence also illustrates ties. With Ka1 and Rb2 against Kd4 at move 6, `Ka2` and `Kb1` preserve the same longest length.

## KQK Knight Follow

Gemini reported that it needed no explanatory example to determine a move. All 19 packet PGNs replayed. The packet contains 27 distinct SVGs. Gemini's audit enumerated the image files, but its prose counts 28. [Interpretation report](evidence/gemini-high-level-2026-11-30/kqk-knight-follow/text-gaps.md) · [Companion report](evidence/gemini-high-level-2026-11-30/kqk-knight-follow/companion-review.md)

- **K1. The neighbouring-file caption names three of five choices.** With Ka1 and Qg1 against Kh8, 2.2 permits `Qg2`, `Qg3`, `Qg4`, `Qg5` and `Qa7`. The method explanation lists all five. The companion and PGN say “all three” after listing three examples. The diagrammed `Qg5` is permitted.
- **K2. “The same position” in the corner-mate caption refers to the illustrated board.** With Kc6 and Qd7 against Ka8, `Qb7#` is selected by 0.1 at the start and 4.1 when the same board occurs later. The caption is correct for its example. Gemini rightly cautioned against generalizing it to every phase-zero board, but its proposed counterexample with Ka6/Qd5 against Ka8 has Black already in check on White's turn. Its proposed predecessor is illegal too. Its count of 24 boards later playing 4.1 is incorrect. Of the 192 phase-zero starts, 96 also occur with 2.2, eight with 4.1, sixteen with 4.2, and 72 have only 0.1 in the board table.
- **Checked example for K2.** Start with Kc3 and Qg3 against Ka2. After `1.Qb8 Ka1`, 2.2 permits `Qb4`, `Qb5`, `Qb6`, `Qb7` and `Qh2`. Set up that same board as a fresh start and 0.1 gives `Qb2#`. The coordinator checked the arrival edge, both remembered states and their moves in the author graph. [Witness checker](../tools/checks/companion_review_witnesses.py) · [Results](evidence/gemini-high-level-2026-11-30/companion-positions.json)
- **K3. Rule 1.2 can itself mate.** With Kc2 and Qd2 against Ka3, `1.Qa5#` is a permitted edge move. Gemini identified it as a short addition to the companion's coverage. Its other suggestions cover how 2.2 can enter phase three and how tied 3.4 moves can enter different continuations.

## Wording for Daniel's decision

The reviewers found no position requiring an added playing instruction. Their optional wording proposals are recorded below for the author's decision. The example and caption corrections above are companion feedback.

| Method | Gemini's proposals |
| --- | --- |
| KRK half-board | Identify the two trap-mate steps as belonging to 2.R5 or 2.F5, or nest them under phase two. Define edge and corner and standardize the words used for adjacency. |
| KRK quarter-board | In 3.4, use “the square guarding the rook” or give a symmetric definition of guarding. In 3.2 step 1, use “that king shrink target” for the target selected by the condition. |
| KQK Knight Follow | In 4.3, use “one square orthogonally off that edge”. In 3.1, call the destination “the reachable queen cage lock square of that corner”. |

Of these, the half-board trap-mate attribution addresses a place where Gemini actually consulted the companion. The other proposals concern terms it successfully interpreted. None has been adopted by this review.

## Isolation, freeze and reproduction

The requested notebook directory was unavailable on the review host. The coordinator rebuilt each packet from the exact candidate with its committed builder and a freshly exported graph carrying source identity `893b5879864c4c90`. All 62 half-board, 62 quarter-board and 49 Knight Follow files were checked against their respective rebuilt manifests before use. No comparison to the inaccessible notebook copies was possible. [Graph and packet provenance](evidence/gemini-high-level-2026-11-30/author-provenance.json)

Three fresh Google Antigravity CLI 1.5.18 homes and three separate Gemini 4 Argon High conversations received only their own inner packet. Each started with an empty work directory and a profile populated only for authentication. The repository, manifests, graphs, previous reviews and sibling packets were outside the mounted filesystem. URL and MCP tools were denied, and a disposable terminal probe confirmed a separate network namespace. The half-board, quarter-board and Knight Follow packets contained 15, 12 and 19 PGNs and 44, 47 and 27 SVGs respectively. [Settings, prompts and conversation identities](evidence/gemini-high-level-2026-11-30/session-provenance.json)

The first quarter-board repetition computation exceeded host memory, interrupting the CLI connections. The partial outputs and logs were retained locally. Two reconnect attempts ended during WSL recovery. After restarting the review VM, all three original conversations completed under a 1.5 GiB limit per service, with the same model and the same method workspaces. Gemini replaced the quarter-board computation with a bounded one. No graph result or clarification of a playing rule entered a review conversation.

Each evidence directory includes the original input packet and manifest, a frozen archive of Gemini's complete final work directory, a per-file SHA-256 manifest and the separately identified coordinator outputs. The input overlay is in `packet.zip`, the reviewer outputs are in `review.zip`. The individual Markdown reports are convenience copies of the frozen originals. Paths beginning with `/work` in those originals refer to the isolated workspace. The companion reports also document optional coverage and presentation points beyond the substantive findings summarized here.

The coordinator checked every archived file hash, independently enumerated the starting domain with python-chess, checked legality of the reported moves and compared the frozen TSVs with the pinned comparator. It also rebuilt each frozen C++ source and reran it in an offline workspace. All six TSVs were byte-identical to the frozen outputs. These comparisons leave the independent reports intact, including the corrected reviewer statements identified above.

To reproduce, build the two Rust release binaries at the candidate commit and export the graph with the method command recorded in `author-provenance.json`. Extract the matching packet and review archives together into an isolated directory mounted as `/work`. The frozen measurement report gives its Gemini compilation and run commands. Compare using `python tools/high_level_review_compare.py --graph <graph> --per-start <frozen>/per-start.tsv --reached <frozen>/reached.tsv --output comparison.json`. The supplementary positional check runs with `python tools/checks/companion_review_witnesses.py --queen-graph <queen-graph>`.
