# Preparation of Grok's independent review of KRK quarter-board, 2 December 2026

Packet candidate `d8e3ba2e9d6abc90857a919a37d76aac4c425124` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`.
Prepared by Claude Code as coordinator, on Daniel's request of 2 December for
the instruction-first review of KRK quarter-board with the optional fourth
stage on the explanations and the companion.

**Later the same day:** Daniel said to start, and the review ran; see the
[review record](grok-krk-quarter-shared-2026-12-02.md). The rest of this record
describes the state before the launch.

**The review has not started.** No request was sent to Grok and no review
workspace exists. It would be the second independent instruction-first
review of this wording; [Gemini's](gemini-krk-quarter-shared-2026-12-02.md)
is the first.

## What Grok will receive

Built with
`tools/prepare_independent_review.py --method krk-quarter --date 2026-12-02 --with-companion`.
The packet manifest has SHA-256
`fc9a4e496c463f46b62c9d2338476368afa37ce9f7714c2f898aed2313f39e8f`.
[Manifest](evidence/grok-krk-quarter-shared-2026-12-02/preflight/packet-manifest.json) ·
[Coordinator guide of the packet](evidence/grok-krk-quarter-shared-2026-12-02/preflight/packet-README.md)

| Stage | Given to Grok | SHA-256 |
| --- | --- | --- |
| 1 | `instructions.md` | `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d` |
| 1 | `prompt.md` | `f3a1c0e93a73044e42ae8dcc09966ed2c27a7c9dd206e082b1c6a4348df5b771` |
| 1 | `selector-interface.md` | `21d52e505e856f7938a3c9b76c5b059a7f01f4baa69d98e7fec711ab43087ddb` |
| 2 | `02-measure.md` and `blind-result/` | `35211f8c…69b8a` |
| 3 | `03-compare.md`, `comparison/` and `03-author-source.zip` | `b077724f…da71f`, `184b9bf8…5e27f` |
| 4 | `04-explanations-and-companion.md` and `04-written-material.zip` | `eb4dbc07…303bd`, `f2ddaab5…4d73b` |

The instruction excerpt is byte-identical to the one Gemini reviewed at
`65728fab`. The selector form and the author's source archive are the same
files as in [Grok's half-board review](grok-krk-half-shared-2026-12-02.md).
The fourth-stage archive holds the method document, the companion, its 14
games and 48 diagrams.

## How the run is set up

The run uses the coordinator programs of the half-board review without
change: the same driver, gates, sandbox profiles, proxy and controls that
[Codex audited](grok-krk-half-preparation-reaudit-2026-12-02.md) at
`8d1613b6`. Two files differ, and only in names and pins:
[config.py](evidence/grok-krk-quarter-shared-2026-12-02/coordinator/config.py)
and
[watch_stage.sh](evidence/grok-krk-quarter-shared-2026-12-02/coordinator/watch_stage.sh).

| Setting | Value |
| --- | --- |
| Method, piece | `krk-quarter`, rook |
| Checker, paired comparison, board comparison | `f379ab58…561c`, `e922cffd…7ba7`, `674763c5…679e`, unchanged |
| Author's graph | KRK quarter-board, 176,672 nodes, 175,168 starts, SHA-256 `822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912` |
| Reviewer | Grok CLI 1.0.67, model `grok-4.7`, effort high, account `reviewer` |
| Workspace | `/Users/reviewer/gate-2026-12-02/grok/krk-quarter` |

The graph has the hash of the one used in the rehearsal of the half-board
preparation, where Gemini's frozen quarter-board selector reproduced its
recorded figures through this driver.
[Graph record](evidence/grok-krk-quarter-shared-2026-12-02/preflight/author-graph.txt)

## Checks made

- All 50 coordinator controls pass with these settings.
  [Output](evidence/grok-krk-quarter-shared-2026-12-02/preflight/coordinator-controls.txt)
- Preflight at the review's settings, 2 December, 13:00 UTC: packet, pins,
  proxy, 13 sandbox checks and the account check pass. The account holds no
  Grok session, memory or temp entry and no file with method terms. The
  proxy was stopped again afterwards.
  [Sandbox checks](evidence/grok-krk-quarter-shared-2026-12-02/preflight/sandbox-selftest.txt) ·
  [Account check](evidence/grok-krk-quarter-shared-2026-12-02/preflight/account-check.txt)

## Limits carried over from Codex's re-audit

- The driver does not pin the packet manifest. Before the first request the
  coordinator compares the local manifest with the digest above. Codex has
  not rebuilt this packet.
- Manual recovery of an interrupted stage only with zero changed protected
  files.
- The close is done by hand; the close script's selection of shared temp
  entries by owner and age is not used.
