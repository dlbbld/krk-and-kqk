# Gemini’s independent AI review of KQK Knight Follow, 2 December 2026

Reviewed commit `f82b7022c5583bb9c8e868dda339579bd47d9467` on `codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`. Reviewer Gemini 4 Carbon High in Antigravity CLI 1.5.18. Coordinator Codex.

**Gemini’s verdict was complete equivalence on every reachable paired state and every legal start.** The original independently derived selector passed both exhaustive checks. All three stages are complete. Gemini saved its final comparison before its quota expired and wrote the [stage-three access addendum](evidence/gemini-knight-follow-shared-2026-12-02/comparison-assessment/access-stage3.md) in the same isolated conversation after reset.

## What the reviewer found

1. **Rule 2.2 and the phase-two exit description.** The rule sends the player on to phase three after Black’s reply if the queen is at knight distance. The exit description also explains that a target cage skips phase three. At `k7/8/8/8/8/3Q4/5K2/8 w - - 0 1`, Gemini and the author both permit **1.Qd7** under 2.2. Black’s only reply is **1...Kb8**, putting the queen at knight distance. The phase-three entry condition then sends White to phase four. Both select **2.Ke3** under 4.4. The text prompted a question about whether a player needs an additional target-cage check. The literal continuation worked throughout the domain. [Replayed position](evidence/gemini-knight-follow-shared-2026-12-02/coordinator/wording-positions.txt)
2. **What the player can rely on.** Gemini noted where the cage corner, confinement direction and named finishing squares depend on reaching the appropriate phase. It also examined why 3.1 has one reachable queen lock square and 4.3 has one orthogonal step off the edge. The blind checker found zero instruction gaps and zero violations of the one-move markings. Gemini’s player-burden report discusses locating the lock squares, judging knight distance and keeping track of where play resumes. [First reading](evidence/gemini-knight-follow-shared-2026-12-02/initial/reading.md) · [Player-burden assessment](evidence/gemini-knight-follow-shared-2026-12-02/initial/usability.md)
3. **Rule 1.2’s safety wording.** Gemini kept the distinct safety conditions as written. Rule 1.2 requires an edge square outside the black king’s attack. Rules 1.1 and 2.2 can also allow a guarded destination. Gemini found no reachable disagreement.
4. **Implementation differences.** Gemini uses the lock-square table and remembers rule referrals. The Rust controller also recognizes finishing positions by checking confinement and queen safety, and rechecks some conditions on resumption. The paired traversal covered every author node and found the same play after every shared move and Black reply. The final report distinguishes hypothetical memories from positions reached by legal play. [Gemini’s rule-by-rule comparison](evidence/gemini-knight-follow-shared-2026-12-02/comparison-report/comparison.md)

## Daniel’s decision on the four observations

On 2 December 2026 Daniel closed all four observations with **no action required**. Rule 2.2 already directs play to the phase-three entry condition, which skips to phase four when a target cage exists. A second target-cage check inside rule 2.2 would duplicate that check. Daniel accepted the named squares, knight-distance judgment and rule referrals as ordinary parts of playing the method. He accepted the rule 1.2 wording and the different internal representations. The independent review and its frozen findings remain as Gemini wrote them.

At Daniel’s request, Codex also tested allowing an edge destination guarded by our king in rule 1.2 of both KQK Knight Follow and KRK half-board. An isolated variant at base `f82b7022` changed only those two filters. From all 144,508 queen starts and 175,168 rook starts, the complete before-and-after graph bodies matched byte for byte. Rule 1.2 was reached on 136 queen boards and 2,504 rook boards. The proposed clause added zero moves in either method. Reconstructing the variant from the retained patch reproduced its experimental source identity `d479fc9a91262827` and both graph bodies. The adopted identity is `443117dacc17f82e`. [Experimental patch](evidence/gemini-knight-follow-shared-2026-12-02/coordinator/rule-1.2-guarded-edge.patch) · [Comparison receipt](evidence/gemini-knight-follow-shared-2026-12-02/coordinator/rule-1.2-guarded-edge.json)

## Exhaustive checks

| Check | Result |
| --- | ---: |
| Legal starts at halfmove clock zero | 144,508 |
| Starts mating under every permitted White choice and legal Black reply | 144,508 |
| Longest line in White moves | 31 |
| Sum and mean of the per-start longest lines | 2,078,284 and 14.381792012 |
| Failed starts, reported gaps, audit findings | 0 |
| Greatest number of occurrences of one board on a line, for either side to move | 1 |
| Paired White states compared | 288,280 |
| Author nodes reached by the comparison | 195,148 of 195,148 |
| Shared moves checked for rule, step and Black replies | 670,784 |
| Successor transitions compared | 2,082,040 |
| Distinct board/move pairs in the separate board-level comparison | 461,648 |
| Differences in the full state comparison or per-start longest lengths | 0 |

Gemini preserved the initial selector. Its SHA-256 is `dd872831c7227dd0929faccdb8a76fd39a75cc4555705783867a860dc4fdd9db`. The coordinator independently replayed all five sample games (7, 7, 5, 5 and 18 White moves) and reproduced their Markdown byte for byte. A separate replay followed the longest witness from `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`, checking all 31 White moves and their rules, all 30 Black replies and the final mate. [Blind summary](evidence/gemini-knight-follow-shared-2026-12-02/blind-original/summary.json) · [Paired comparison](evidence/gemini-knight-follow-shared-2026-12-02/paired-original/paired.json) · [Board comparison](evidence/gemini-knight-follow-shared-2026-12-02/paired-original/by-board.json) · [Replay receipts](evidence/gemini-knight-follow-shared-2026-12-02/receipts)

## Isolation and evidence order

The method conversation was new. The coordinator checked the review profile before dispatch, the mounted workspace paths and the SHA-256 of each of the three read-only inputs. The fresh profile held only the authentication file and hook mount. The terminal probe in a separate neutral session saw only loopback and failed to route an outbound TCP connection. The pre-tool hook denied a native web search. The CLI exposed no direct URL retrieval tool. The author’s source, earlier reviews, project history and results were outside the review workspace. Gemini’s input was the playing instructions, the request and the neutral selector form. The instruction excerpt has SHA-256 `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0`. [Packet manifest](evidence/gemini-knight-follow-shared-2026-12-02/preflight/packet-manifest.json) · [Workspace inspection](evidence/gemini-knight-follow-shared-2026-12-02/preflight/visible-files.json) · [Terminal probe](evidence/gemini-knight-follow-shared-2026-12-02/preflight/terminal-probe.md) · [Web denial](evidence/gemini-knight-follow-shared-2026-12-02/preflight/web-denials.json) · [Stage-one access](evidence/gemini-knight-follow-shared-2026-12-02/initial/access.md)

Claude Code had audited both shared programs at `784165da`. The LF source hashes matched that audit: `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` for the blind checker and `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7` for the paired comparator. All 54 checker controls passed. The full Python suite initially lacked release binaries in the fresh checkout. After building the release binaries, all 154 tests passed. Both documentation gates passed. [Checker audit](selector-return-repair-audit-2026-12-01.md) · [Preflight receipts](evidence/gemini-knight-follow-shared-2026-12-02/preflight)

| Frozen milestone | Commit |
| --- | --- |
| Independent reading, selector, five games, player-burden predictions and access record | `10f8a865` |
| Exhaustive blind output before Gemini received it | `8bb0bf9e` |
| Gemini’s assessment before author access | `17281943` |
| Paired trace and comparison outputs before the source comparison | `8b7f96d3` |
| Gemini’s final assessment and usage through the verdict | `42c55a10` |
| Reviewer’s access addendum and full usage after reset | `846dbaf8` |

The coordinator retained the first access file when the initial turn ran for 23 minutes without saving a rule account. Gemini resumed the same conversation with a request to write one phase at a time. The reading was saved before implementation, and the selector before the games. Gemini later appended a usage example to its reading. The original rule account and selector bytes were checked against those checkpoints. Both exhaustive checker runs executed in a separate offline sandbox. Only after the blind assessment was frozen did the coordinator export the graph and make the source available for comparison. The graph SHA-256 was `b3e333c2d21738c2bf6622cbd18b204c6f88bfb272dac601f6485e71990c0ca4`. [Initial freeze](evidence/gemini-knight-follow-shared-2026-12-02/initial/freeze.json) · [Blind assessment](evidence/gemini-knight-follow-shared-2026-12-02/blind-assessment/measurement.md) · [Final code comparison](evidence/gemini-knight-follow-shared-2026-12-02/comparison-report/comparison.md) · [Sanitized tool access](evidence/gemini-knight-follow-shared-2026-12-02/access)

## Time and tokens

From the first reviewer dispatch to Gemini saving its verdict, elapsed time was **90 min 22 s**. The initial neutral preflight had to wait approximately 69 minutes for a shared provider quota reset. The review clock began after isolation passed.

| Stage | Elapsed | Review tokens |
| --- | ---: | ---: |
| Reading, selector, sample games and player-burden assessment, through freeze | 78 min 38 s | 605,097 |
| Blind measurement and Gemini’s assessment, through freeze | 5 min 6 s | 39,280 |
| Paired check and Gemini’s saved verdict | 6 min 37 s | 54,852 |
| **Total through verdict** | **90 min 22 s** | **699,229** |

The review used 366,239 input tokens and 332,990 output tokens through the verdict. Output includes 261,932 thinking tokens. The provider separately reported 11,633,725 cache-read tokens. Isolation probes used 29,103 additional tokens, bringing the total through the verdict to **728,332**. The first three quota errors and the two fallback attempts after the verdict added zero tokens. The two shared checks took 46.02 s and 55.93 s respectively. The independent board comparator took 3.98 s. The coordinator calculated contributions from successive cumulative receipts in each conversation. [Timing receipt](evidence/gemini-knight-follow-shared-2026-12-02/receipts/verdict.json) · [Provider usage through the verdict](evidence/gemini-knight-follow-shared-2026-12-02/receipts/usage-to-verdict.json)

### Completing the access record after quota reset

The separate access addendum was the only file outstanding when Carbon High reached its quota. Neon High and Hydrogen High each returned the same quota error with zero additional reported tokens. After reset, Carbon High resumed the same conversation. It saved the addendum at 08:46:17 UTC and completed the dispatch in 70.54 seconds. The coordinator checked that the frozen comparison was byte-identical before and after the resumption. The reviewer described the interruptions as server restarts; all three provider receipts identify quota exhaustion. [Reviewer’s dated addendum](evidence/gemini-knight-follow-shared-2026-12-02/comparison-assessment/access-stage3.md) · [Provider receipts](evidence/gemini-knight-follow-shared-2026-12-02/receipts)

**Final review usage was 1,021,029 tokens** (685,954 input and 335,075 output). The last request added **321,800** tokens, comprising 319,715 input and 2,085 output. For the full review the provider reported 262,204 thinking tokens within output and 11,949,435 cache-read tokens separately. Including the 29,103 tokens for isolation probes, the total was **1,050,132**. From the first method request to the final evidence freeze, elapsed time was **4 h 59 min 13 s**, including the quota wait after the verdict. From the first preflight setup to the final freeze it was 6 h 11 min 37 s. [Complete time and token ledger](evidence/gemini-knight-follow-shared-2026-12-02/receipts/usage.json)

## Reproduction

From the reviewed checkout, with Python and python-chess available, run the following in a fresh output directory. The archived comparison-state and TSV files have lossless gzip copies. Their manifests give the SHA-256 of each original file.

```sh
e=decisions/evidence/gemini-knight-follow-shared-2026-12-02
out=$(mktemp -d)
python tools/review_checker.py --piece Q --selector "$e/initial/selector.py" --output "$out/blind"
cargo run --quiet --release --bin kqk_daniel -- graph > "$out/graph.tsv"
python tools/review_paired_compare.py --piece Q --selector "$e/initial/selector.py" \
  --graph "$out/graph.tsv" --blind-summary "$out/blind/summary.json" \
  --output "$out/paired.json" --states "$out/states.jsonl" --differences "$out/differences.jsonl"
python tools/high_level_review_compare.py --graph "$out/graph.tsv" \
  --per-start "$out/blind/per-start.tsv" --reached "$out/blind/reached.tsv" --output "$out/by-board.json"
```
