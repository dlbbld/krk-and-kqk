# Preparation of Grok's independent review of KQK Knight Follow, 2 December 2026

Packet candidate `a79a3c6f4a09e0883f2a7cef611b4bff56defc60` on
`codex/post-0.8.0`. Chess runtime source identity `443117dacc17f82e`.
Prepared by Claude Code as coordinator, on Daniel's request of 2 December for
Grok's instruction-first review of KQK Knight Follow. The coordinator
included the optional fourth stage on the explanations and the companion, as
in the two rook reviews of the same day, and told Daniel so before the
launch.

**Later the same day:** the review ran; see the
[review record](grok-knight-follow-shared-2026-12-02.md). The rest of this record
describes the state before the launch.

It is the second independent instruction-first review of this wording;
[Gemini's](gemini-knight-follow-shared-2026-12-02.md) is the first.

## What Grok receives

Built with
`tools/prepare_independent_review.py --method kqk-knight-follow --date 2026-12-02 --with-companion`.
The packet manifest has SHA-256
`49be00f02e82acb5c6516b5d9cf6506e46503c14578e3c611919bfd0d9d077a1`.
[Manifest](evidence/grok-knight-follow-shared-2026-12-02/preflight/packet-manifest.json) ·
[Coordinator guide of the packet](evidence/grok-knight-follow-shared-2026-12-02/preflight/packet-README.md)

| Stage | Given to Grok | SHA-256 |
| --- | --- | --- |
| 1 | `instructions.md` | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` |
| 1 | `prompt.md` | `8d8a128b0d9cde08e6c34486dbfcaaf1caf3a163012491f52eafffe6e775d2f4` |
| 1 | `selector-interface.md` | `21d52e505e856f7938a3c9b76c5b059a7f01f4baa69d98e7fec711ab43087ddb` |
| 2 | `02-measure.md` and `blind-result/` | `d20770fd…d810c` |
| 3 | `03-compare.md`, `comparison/` and `03-author-source.zip` | `04417a7c…db2a5`, `184b9bf8…5e27f` |
| 4 | `04-explanations-and-companion.md` and `04-written-material.zip` | `f74e9a0c…b64b3`, `1d7b994a…7df17` |

The instruction excerpt is byte-identical to the one Gemini reviewed at
`f82b7022`. The fourth-stage archive holds the method document, the
companion, its 21 games and 28 diagrams.

## How the run is set up

The coordinator programs are those of the two rook reviews, unchanged since
[Codex's audit](grok-krk-half-preparation-reaudit-2026-12-02.md) at
`8d1613b6`. Two files differ, and only in names and pins:
[config.py](evidence/grok-knight-follow-shared-2026-12-02/coordinator/config.py)
and
[watch_stage.sh](evidence/grok-knight-follow-shared-2026-12-02/coordinator/watch_stage.sh).

| Setting | Value |
| --- | --- |
| Method, piece | `kqk-knight-follow`, queen |
| Checker, paired comparison, board comparison | `f379ab58…561c`, `e922cffd…7ba7`, `674763c5…679e`, unchanged |
| Author's graph | header "KQK knight follow method", 195,148 nodes, 144,508 starts, SHA-256 `b3e333c2d21738c2bf6622cbd18b204c6f88bfb272dac601f6485e71990c0ca4` |
| Reviewer | Grok CLI 1.0.67, model `grok-4.7`, effort high, account `reviewer` |
| Workspace | `/Users/reviewer/gate-2026-12-02/grok/kqk-knight-follow` |

[Graph record](evidence/grok-knight-follow-shared-2026-12-02/preflight/author-graph.txt)

## Checks made

- All 50 coordinator controls pass with these settings.
  [Output](evidence/grok-knight-follow-shared-2026-12-02/preflight/coordinator-controls.txt)
- Preflight at the review's settings, 2 December, 15:30 UTC: packet, pins,
  proxy, 13 sandbox checks and the account check pass. The account holds no
  Grok session, memory or temp entry and no file with method terms, and no
  process of the coordinator runs under it.
  [Sandbox checks](evidence/grok-knight-follow-shared-2026-12-02/preflight/sandbox-selftest.txt) ·
  [Account check](evidence/grok-knight-follow-shared-2026-12-02/preflight/account-check.txt)

## Limits carried over

- This is the first run of the driver with a queen. The checker and the
  comparison take the piece as a setting, and Gemini's Knight Follow review
  used the same two programs.
- The driver does not pin the packet manifest; the coordinator compares it
  with the digest above before the first request. Codex has not rebuilt this
  packet.
- Manual recovery only with zero changed protected files; the close is done
  by hand.
