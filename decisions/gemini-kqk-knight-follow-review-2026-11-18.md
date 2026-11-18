# Gemini independent KQK Knight Follow review — 2026-11-18

Candidate commit: `db07505aeccc5e7821bf128bf7ced447141f827d`.
Associated runtime source identity: `f22ca3c8c77ccf8d`.
Branch: `codex/post-0.7.0`.

Status: in progress. Daniel requested this fresh instruction-first review
after the two KRK reviews. Preparation was interrupted when he changed the
coordinator model; no reviewer had been launched. The resumed coordinator
launched Gemini 4 Argon High with explicit high effort through Linux AGY
1.5.10 on 2026-11-18. No completion or measurement is claimed at launch.

The [packet manifest](evidence/gemini-kqk-knight-follow-review-2026-11-18/packet/manifest.json)
pins the exact committed instructions and prompts. Initial access contains
only the definitions, starting domain, reading guidance and playing
instructions, plus the generic review request and ordinary python-chess
mechanics. Author explanations, companion, games, code, tests, prior reviews
and measurements are excluded. The first prose account is frozen before
terminal execution is enabled for independent implementation.

The [environment](evidence/gemini-kqk-knight-follow-review-2026-11-18/environment.json),
[capabilities](evidence/gemini-kqk-knight-follow-review-2026-11-18/cli-capabilities.json)
and [isolation probe](evidence/gemini-kqk-knight-follow-review-2026-11-18/isolation-probe.json)
retain identities and the boundary. A new profile receives only an OAuth
token, with no prior conversations, memories or project configuration.
Filesystem/PID namespaces exclude Windows mounts, the host home and the
repository. Provider networking remains available; URL/MCP, browsing,
delegation and project retrieval are prohibited. This is not network
isolation. Credentials and private model reasoning are excluded from
retained evidence. Coordinator scripts and prompts are retained separately.

Live WSL directory:
`/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow`.
The coordinator actively supervises each stage through source freezes,
verification, assessment and the later author comparison. No playing
instruction or production controller is changed by this review.

## Frozen first stage

The first reading exceeded the provider output limit and triggered an
automatic retry. After the retry saved only an access record and no reading
file for several minutes, the coordinator preserved the partial artifacts
and interrupted the transport. The same isolated conversation resumed with
a focused request to save small sections incrementally. No method clarification
was supplied. The complete prose account is frozen in `4d50c1ec` under
[reading-account](evidence/gemini-kqk-knight-follow-review-2026-11-18/reading-account/manifest.json).
Its speculative concerns are untested initial findings, not established failures.

The [first stage](evidence/gemini-kqk-knight-follow-review-2026-11-18/first-stage/manifest.json),
committed as `993a91d0`, retains the independent selector, five games, a saved
game checker, player-obligation assessment and an erratum correcting initial
chess/context mistakes. The coordinator reconstructed that committed source
and replayed the checker without network, profile or credentials. All five
games and 50 White moves pass, covering all twelve rules; see the
[replay](evidence/gemini-kqk-knight-follow-review-2026-11-18/first-stage-replay/manifest.json).
This is bounded evidence. The independent measurement harness and its controls
are now being prepared with a required stop before exhaustive execution.

## Independent exhaustive execution

Gemini's measurement source is frozen in `c2e6f0aa76197d9b554bf9e1c599fe0842702373`.
The coordinator reconstructed it from Git and reran all ten controls without
network/profile access. The controls include a failing permitted choice,
queen loss, a true instruction gap, cycles, twofold versus threefold board
repetition on both turns across distinct memories, branching paths that must
not be combined into a false repetition, shared-ancestor audit propagation,
halfmove boundaries and undefined all-start statistics on failure.

The complete [execution](evidence/gemini-kqk-knight-follow-review-2026-11-18/full-independent/manifest.json)
ran from 17:17:40 to 17:23:49 UTC on 2026-11-18 under Ubuntu/WSL, without
network/profile/credentials and with a six-GiB address-space limit. This is
coordinator execution of Gemini's unchanged committed source. Source hashes
matched before and after. Original logs, results and per-start CSV are retained;
the CSV is losslessly compressed. Progress was logged during graph expansion;
per-start outcomes were exported at completion, not incrementally checkpointed.

- Legal starts and universally successful starts: 144,508 each.
- Maximum: 32 White moves; exact sum of per-start longest lines: 2,127,892.
- Mean: `2127892 / 144508 = 14.725080964375675` White moves.
- Failures, instruction gaps, starred-rule violations, terminal/continuation
  mismatches and phase-exit mismatches: zero.
- Complete bipartite graph: 375,060 nodes (270,392 White, 104,668 Black),
  957,656 edges. No cycle or threefold board repetition; the zero-clock
  fifty-move checks pass.

The measurement was retained in `8573bea8` before any author exposure.
The [coordinator accounting audit](evidence/gemini-kqk-knight-follow-review-2026-11-18/independent-accounting-audit.json)
independently enumerates legal boards using python-chess, confirms exact
domain equality with the 144,508 CSV rows and recomputes the sum and maximum.
The same isolated reviewer is assessing only its own committed results and
replaying its longest witness. Author comparison remains a later stage.
