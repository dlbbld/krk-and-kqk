# Gemini’s independent AI review of KRK quarter-board, 1–2 December 2026

Reviewed commit `65728fab9799f967abd78a235492b34855d73691` on `codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. Reviewer Gemini 4 Carbon High (`gemini-4-carbon-high`, effort high) in Antigravity CLI 1.5.18. Coordinator: Codex. The candidate adds two sentences to the neutral selector form after Claude Code’s audit at `258309d9`.

**Gemini’s verdict was complete equivalence on the stated domain.** Its independent selector agreed with the author at every reachable state. The original selector passed on its first submission to the audited checker.

## Findings

1. **Rook protection in 3.4.** The second branch tells the player to enter opposition. It leaves rook protection implicit. With `8/8/2k5/3R4/3K4/8/8/8 w - - 0 1`, both implementations select only `d4c4`, entering opposition while guarding d5. Gemini found no reached position where the wording produces a different move.
2. **Moving “towards” a target.** Gemini asked what 3.2 step 2 and 4.R4/4.F4 mean if the piece already occupies the target line or square. The exhaustive traversal reached no such instruction gap. When reading the final report, distinguish its hypothetical phase or memory settings from a legal start on the same board. Its hypothetical 4.R4 example with the king on c6 contains contradictory descriptions of the Rust result. It supplies no counterexample from a legal start.
3. **Step label on an immediate mate.** The “Otherwise” branch of the rare corner start mate can read as an unnumbered action. Gemini recorded the immediate mate as step 1. At `k7/2R5/K7/8/8/8/8/8 w - - 0 1`, both implementations play `c7c8#` and report `1.1(1)`. The analogous single-move ending under 2.1 was never reached.

The revised 2.3 sentence reproduced all 2,392 reached board/move pairs for that rule. Gemini also documented the mental work of checking a candidate cage, remembering rule referrals and retaining the lock squares. These are predictions from reading the instructions. [First reading](evidence/gemini-krk-quarter-shared-2026-12-01/initial/reading.md) · [Replayed wording examples](evidence/gemini-krk-quarter-shared-2026-12-01/coordinator/wording-witnesses.txt) · [Player-burden review](evidence/gemini-krk-quarter-shared-2026-12-01/initial/usability.md)

The original stage-three report contains a tentative archive hash immediately before a correction. The verified SHA-256 of the supplied source archive is `184b9bf84f6495747848a2059f5dabdcba467738574098b22e3025222ba5e27f`. The reviewer’s files are preserved verbatim. [Source archive](evidence/gemini-krk-quarter-shared-2026-12-01/prompts/03-author-source.zip)

## Possible improvements

Daniel considered Gemini’s three wording observations on 2 December 2026. He accepted them as optional reading notes. The current instructions stand. None calls for a correction or delays the next review.

- **3.4, moving into opposition.** A note could reassure the player that the king still guards the rook. In all 240 reached board/move pairs where the king enters opposition under 3.4, it ends next to the rook. Adding a separate guard check to the instruction would give the player unnecessary work.
- **4.R4 and 4.F4, moving towards the king cage lock square.** A note could explain that whenever play reaches either rule, the king still has ground to cover. If 4.R2 or 4.F2 moves the king onto its lock square, play continues in phase five after Black’s reply. Across all 260 reached board/move pairs for each of 4.R4 and 4.F4, the king started off its lock square.
- **Rare corner start mate, step 1.** In both A (kings sharing a file) and B (kings sharing a rank), the conditional branch determines whether step 1 prepares a waiting move or delivers mate immediately. If a reader needs a clearer reference, “the three-move line” and “the immediate mate” identify the branches without changing their step numbers.

The counts above come from the frozen [reached positions and move labels](evidence/gemini-krk-quarter-shared-2026-12-01/blind-original/reached.tsv.gz). They count distinct board/move pairs.

## Independent result

| Check | Observed |
| --- | ---: |
| Legal starting positions | 175,168 |
| Starts mating under every allowed White choice and every legal Black reply | 175,168 |
| Longest line, White moves including mate | 36 |
| Sum of the longest lengths over starts | 4,363,236 |
| Mean of those lengths | 24.908864633 |
| Failures, instruction gaps, one-move or stated-continuation findings | 0 |
| Greatest number of occurrences of a board on one line, for either side to move | 2 |
| Paired states whose White move sets were compared | 288,928 |
| Author graph nodes covered | 176,672 of 176,672 |
| Shared White moves checked for rule, step and Black replies | 671,760 |
| Paired successor transitions | 3,407,248 |
| Differences in the full state trace | 0 |

The board-level comparator agreed on each starting position’s permitted moves and longest length, and on the rules for all 508,056 distinct reached board/move pairs. Gemini used more memory states than the author. The paired checker followed the actual play from each start. [Blind result](evidence/gemini-krk-quarter-shared-2026-12-01/blind-original/summary.json) · [Paired result](evidence/gemini-krk-quarter-shared-2026-12-01/paired-original/paired.json) · [Board-level result](evidence/gemini-krk-quarter-shared-2026-12-01/paired-original/by-board.json)

The coordinator reproduced Gemini’s five sample games byte for byte (26, 12, 8, 5 and 3 White moves). A separate replay checked all 36 White moves and their labels, all 35 Black replies and the final mate from `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`. [Sample games](evidence/gemini-krk-quarter-shared-2026-12-01/initial/games.md) · [Replay receipts](evidence/gemini-krk-quarter-shared-2026-12-01/receipts/sample-replay.txt) · [Blind assessment](evidence/gemini-krk-quarter-shared-2026-12-01/blind-assessment/measurement.md)

## Isolation and evidence order

Gemini received exactly `instructions.md`, `prompt.md` and `selector-interface.md` in a fresh Antigravity CLI 1.5.18 profile. The method excerpt has SHA-256 `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d`. The separate user and mount namespace excluded the checkout, Windows drives, prior workspaces and prior conversations. Only authentication was provisioned in the new profile. The read-only tool policy contains no chess information. The reviewer used Python 3.14.4 and python-chess 1.11.2. [Packet manifest](evidence/gemini-krk-quarter-shared-2026-12-01/preflight/packet-manifest.json) · [Reviewer’s access disclosure](evidence/gemini-krk-quarter-shared-2026-12-01/initial/access.md)

In a separate neutral profile, the terminal saw only loopback and a connection test returned `ENETUNREACH`. A direct web search initially succeeded despite the CLI permission settings. The coordinator installed a read-only pre-tool hook permitting local review tools and repeated the same test. The search was explicitly denied before the review began. During startup the hook also denied the local file-reader alias. The coordinator enabled local reads and explicit local-tool approval, rechecked the search denial, and Gemini read the verified files. The CLI retained its provider connection. The access records retain tool names, outcomes, paths and command summaries. Raw streams containing private reasoning stay outside the published evidence. [Terminal probe](evidence/gemini-krk-quarter-shared-2026-12-01/preflight/terminal-probe.md) · [Search denial](evidence/gemini-krk-quarter-shared-2026-12-01/preflight/web-denied.json) · [Tool policy](evidence/gemini-krk-quarter-shared-2026-12-01/preflight/local-tool-policy.py) · [Access records](evidence/gemini-krk-quarter-shared-2026-12-01/access)

| Frozen milestone | Commit |
| --- | --- |
| Independent reading, selector, five games and player-burden predictions | `84403ba2` |
| Exhaustive blind output | `ed2633ea` |
| Gemini’s blind assessment, before author access | `1960e504` |
| State trace, board comparison and source supplied at stage three | `13e042b4` |
| Final code-aware assessment | `f65715cd13883135f14eff8f778f8544025c8351` |

The checker and comparison program match the [independent audit](selector-return-repair-audit-2026-12-01.md) of `784165da`. Their LF source hashes are `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` and `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`. All 54 checker controls passed before launch. The frozen Gemini selector is `b2f75381ee483cb3241e68fe947cd89f230d2136c3e579a0c76f695e1d4f84ad`. Both coordinator programs ran without network, credentials or repository access. Only the paired run received the exported graph. [Initial freeze](evidence/gemini-krk-quarter-shared-2026-12-01/initial/freeze.json) · [Runtime and checker receipts](evidence/gemini-krk-quarter-shared-2026-12-01/receipts)

## Time and tokens

Gemini saved both final files **77 min 16 s** after the first review dispatch. The coordinator froze those files at **79 min 11 s**. Including setup and isolation checks, elapsed time to that freeze was **83 min 43 s**.

| Stage | Wall time through freeze | Input tokens | Output tokens | Total tokens |
| --- | ---: | ---: | ---: | ---: |
| Independent reading, selector and five games | 64 min 23 s | 571,891 | 256,667 | 828,558 |
| Blind measurement and Gemini’s assessment | 5 min 21 s | 22,141 | 14,549 | 36,690 |
| Paired comparison and Gemini’s source assessment | 9 min 27 s | 41,442 | 23,978 | 65,420 |
| **Review** | **79 min 11 s** | **635,474** | **295,194** | **930,668** |
| Separate isolation probes | | 28,018 | 9,550 | 37,568 |

Combined review and probes used 968,236 reported tokens. The review’s output includes 218,176 thinking tokens. The provider separately reports 7,564,628 cache-read tokens for the review. Counts are successive differences of cumulative provider receipts within each conversation. The blind checker took 47.14 s, paired comparison 58.44 s and board comparator 4.87 s.

Carbon High saved both final files at 00:06:13 UTC on 2 December. The CLI reported a quota error just over a second later. Neon High and Hydrogen High returned the same quota status with zero added tokens. All three snapshots matched the final files byte for byte. The coordinator canceled the scheduled retry before it sent a prompt. [Completion receipt](evidence/gemini-krk-quarter-shared-2026-12-01/receipts/completion.json) · [Token accounting](evidence/gemini-krk-quarter-shared-2026-12-01/receipts/usage.json)

The earlier Grok quarter-board run took about 142 minutes across its three stages. Here, time to the final freeze was about 44% shorter. The last two stages consumed 13.1% of output tokens, compared with 56% in the earlier run. Absolute token savings cannot be established from those historical percentages. The reviewer and run conditions also differed. The first stage exceeded the forecast of 200,000–240,000 output tokens. [Pilot estimates and historical comparison](shared-review-checker-2026-12-01.md)

## Reproduce

With the reviewed checkout, Python and python-chess available, these commands rerun the two audited programs and the independent board comparison. Use a fresh output directory.

```sh
e=decisions/evidence/gemini-krk-quarter-shared-2026-12-01
out=$(mktemp -d)
python tools/review_checker.py --piece R --selector "$e/initial/selector.py" --output "$out/blind"
cargo run --quiet --release --bin krk_daniel -- --quarter graph > "$out/graph.tsv"
python tools/review_paired_compare.py --piece R --selector "$e/initial/selector.py" \
  --graph "$out/graph.tsv" --blind-summary "$out/blind/summary.json" \
  --output "$out/paired.json" --states "$out/states.jsonl" --differences "$out/differences.jsonl"
python tools/high_level_review_compare.py --graph "$out/graph.tsv" \
  --per-start "$out/blind/per-start.tsv" --reached "$out/blind/reached.tsv" --output "$out/by-board.json"
```

The review covers the three instruction-first stages for the pinned quarter-board candidate. The optional fourth stage on the explanations and companion was outside this run. [Grok reviewed the same excerpt](grok-krk-quarter-shared-2026-12-02.md) on 2 December. [Player-burden predictions](evidence/gemini-krk-quarter-shared-2026-12-01/initial/usability.md) · [Gemini’s code-aware assessment](evidence/gemini-krk-quarter-shared-2026-12-01/comparison-assessment/comparison.md)
