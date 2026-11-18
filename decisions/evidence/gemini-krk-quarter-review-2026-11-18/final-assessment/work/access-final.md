# Final Access Record Addendum (Stage 3 Completion)

- **Date (UTC):** `2026-11-18` (final turn starting `2026-11-18T14:09:10Z`)
- **Stage:** Code-aware full comparison inspection, longest-game PGN generation/verification, and final review synthesis
- **Observable model / provider / effort:** Gemini 4 Argon (High effort), Antigravity CLI (Google DeepMind); exact underlying checkpoint/build string is not directly exposed to the agent and remains unknown.
- **Operating system & runtime:** Linux, Python `3.14.4`, `python-chess 1.11.2`.
- **Network & isolation distinction:**
  - **Live Gemini session:** Operated with provider networking under filesystem/PID isolation. No web search, browsing, remote fetch, delegation, or model switching was performed.
  - **Coordinator frozen-program executions (`frozen-controls`, `full-independent`, `full-comparison`):** Executed by the coordinator in network-disabled (`--unshare-net`), PID/filesystem-isolated Ubuntu WSL (`bwrap`) sandboxes with a 6 GiB address-space limit (`6,442,450,944` bytes) and `source_unchanged = true`.
- **Conversation transcript location (read in this turn only to recover the untruncated current user prompt after context compaction):** `/home/reviewer/.gemini/antigravity-cli/brain/fb0e8e54-1a7a-4e6d-b7e4-0b81fc3e277c/.system_generated/logs/transcript_full.jsonl`.

---

## 1. Author Source Identity (Confirmed Unchanged)

- **Candidate commit:** `c9922e39205d9abded8891f7731d46b849c5af11`
- **Runtime source identity:** `f22ca3c8c77ccf8d`
- **Author binary SHA-256:** `8e31820aa0394a2aeb46c8970db3fae7ed2645a77f55f076862d218feda3b96c`
- **Author graph uncompressed SHA-256:** `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`

---

## 2. New Inputs Read in This Turn (`/work/comparison-results/`)

All seven coordinator comparison-result files matched [input-hashes.json](file:///work/comparison-results/input-hashes.json) (`0` mismatches):

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json) | `8,845` | `726c0bf45fd5e77fb5ec8bec8a1dda4053fed1e4f722c50ce4fb5c483389ec32` |
| [comparison-states.jsonl](file:///work/comparison-results/work/comparison-states.jsonl) | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| [comparison-progress.log](file:///work/comparison-results/work/comparison-progress.log) | `2,599` | `8c75bed128e8eb7b470cdf57530d075e4d80f99be00ed75f12adc0a46c23e9e5` |
| [stdout.log](file:///work/comparison-results/stdout.log) | `2,599` | `8c75bed128e8eb7b470cdf57530d075e4d80f99be00ed75f12adc0a46c23e9e5` |
| [stderr.log](file:///work/comparison-results/stderr.log) | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| [manifest.json](file:///work/comparison-results/manifest.json) | `1,684` | `d0d63b31dda5f0265debc01771b1605ad9ebb647695b06697a1e11982a655bcc` |
| [status.json](file:///work/comparison-results/status.json) | `26,432` | `de542280bac93106a75ebf796d44f621ab0452adf1f0c4257f693917d54d6eea` |

Coordinator execution identity: `source_commit = df35465801a91560318fa83c8f826192cf6be6cd` (`source_snapshot = comparison-source-v2`, `exit_code = 0`, `elapsed_seconds = 398.2668`, `peak_rss_mib = 1556.14`).

---

## 3. Earlier Frozen Files Re-Read for Cross-Checking (Unchanged)

- [prompt.md](file:///work/prompt.md), [author-comparison/03-compare.md](file:///work/author-comparison/03-compare.md)
- [usability.md](file:///work/usability.md) (for complete audit of Stage-1 wording proposals)
- [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md)
- [independent-results/full-independent/work/measurement-summary.json](file:///work/independent-results/full-independent/work/measurement-summary.json) and [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz) (to derive and verify `longest-game.pgn` from the frozen independent longest witness)
- [replay-independent.py](file:///work/replay-independent.py), [comparison.py](file:///work/comparison.py), [author-comparison/source/src/krk/quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs)

---

## 4. New Final Deliverables Written in This Turn

| File | Purpose | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [generate_longest_game.py](file:///work/generate_longest_game.py) | Reproducible generator and `--check` verifier for `longest-game.pgn` against frozen `krk_quarter_board.py` and the frozen independent longest witness | `17,573` | `a7959ddedad23d1f5171c6af9357fc0bf39707f8b6caa66d43b194e31bb3c037` |
| [longest-game.pgn](file:///work/longest-game.pgn) | Rule-annotated 36-move (71-ply) PGN derived strictly from the frozen independent longest witness (`8/8/8/8/8/4R3/8/1K1k4 w - - 0 1` → `7k/5K2/7R/8/8/8/8/8 b - - 71 36`, `1-0`) | `1,259` | `530f4145261cc9036dc20e096de23abec1f3542c6bd53294c963ef9e9eb88c5e` |
| [comparison.md](file:///work/comparison.md) | Code-aware author comparison report + v2 supplemental frozen-selector audit | `26,476` | `15ec776c51bd2a803fd8997b8cf37edfd66284989afb0b629b1ec000e2514deb` |
| [final-review.md](file:///work/final-review.md) | Comprehensive final review with separate verdicts, coverage, findings disposition, and `usability.md` proposal audit | `26,474` | `51f5600e0709944c4c147352005afe408c774c77345c712eb34fef2cc2854b7b` |
| [access-final.md](file:///work/access-final.md) | This final dated access addendum | *(self)* | *(computed externally upon commit)* |

---

## 5. Tools, Commands, and Frozen Integrity Verification

- **Tools used:** `read_file`, `write_file`, `edit_file`, `run_command` (local Python verification only; no new exhaustive searches, no Rust builds, no `search_web`, no subagents/swarms, no model switching).
- **Verification commands run:**
  1. `python3 /work/generate_longest_game.py` and `python3 /work/generate_longest_game.py --check` → both returned `verified_ok: true`, `errors: []`, exit `0`.
  2. Arithmetic cross-check of [comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json) per-rule invocation totals (`288,928`), variant totals (`671,760`), mating-rule terminal total (`552`), and non-terminal Black states (`671,208`).
  3. Full SHA-256 verification of all `77` frozen source/report/independent-result/author-comparison files listed in [status.json](file:///work/comparison-results/status.json) (`0` mismatches) and all `7` files in `/work/comparison-results/` (`0` mismatches).
- **Prior access records preserved unchanged:** [access.md](file:///work/access.md), [access-implementation.md](file:///work/access-implementation.md), [access-measurement.md](file:///work/access-measurement.md), [access-assessment.md](file:///work/access-assessment.md), [access-comparison.md](file:///work/access-comparison.md), [access-comparison-v2.md](file:///work/access-comparison-v2.md).
