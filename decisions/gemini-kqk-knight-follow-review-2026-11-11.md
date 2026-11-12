# Gemini review setup for KQK Knight Follow

**Status: first stage frozen.** Setup and reading were performed on 2026-11-11.
The independent derivation and sample games were frozen on 2026-11-12.
Full measurement and author comparison are pending.

- Candidate `7cba5bc267711c0c1aee5c89335c87f7e58fe1a8` on `codex/krk-half-magic`.
- Scope is the fixed two-square finish with the improved king walk. The
  instruction input spans `Plan of play` through the end of `How to play` in
  `docs/methods/kqk-knight-follow-method.md`.
- The [packet](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/01-initial.zip)
  contains `instructions.md` and the pinned generic litmus prompt rendered for
  this method. The [manifest](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/packet-manifest.json)
  records the extraction boundaries and hashes of the exact Git blob, packet,
  inputs and reserved measurement prompt. The instruction bytes and prompt are
  UTF-8 with LF line endings.

## Tool and access checks

Neither `agy` nor `gemini` was found on Windows or in the initial WSL
inventory. Google's official installer installed Antigravity CLI 1.5.6 in a
dedicated local WSL account, `kqkreview`. It verified the downloaded package
against the release manifest. The installed Linux binary has SHA-256
`7e5bbdcbf689354300500ba22d55c2ff1497e185ae18407325d480577a87db5d`.
The CLI help lists `--effort high`. The unauthenticated `agy models` call
requested sign-in. After sign-in, the live inventory listed Gemini 4 Argon
(High), `gemini-4-argon-high`, and Gemini 3.8 Flash (High),
`gemini-3.8-flash-high`. The selected model is Gemini 4 Argon (High) with
explicit high effort. [Google Antigravity installation and sign-in](https://antigravity.google/docs/getting-started)

The [offline mount probe](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/offline-isolation-probe.json)
ran as the dedicated user in a WSL Bubblewrap mount, PID and network
namespace with a cleared environment. Its working directory exposed exactly
the two hashed inputs, mounted read-only. The probe confirmed absence of the
checkout, Windows mounts, home directories and Git metadata. A socket probe
reported that the network was unreachable.

The [live tool probe](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/live-tool-probe/manifest.json)
used a new project and a fresh profile populated only with OAuth credentials
and a generic agent configuration. The first two dry runs used dummy input
and did not establish the intended restrictions. The accepted probe read and
copied a dummy file with the restricted agent. Its report listed `read_file`,
`write_file` and `manage_task` and reported no web search, URL fetching or
terminal execution tools. The provider connection uses shared networking.
The outer mount and PID boundary excludes the host filesystem and checkout.
The CLI init event reports the global registry, while the custom agent limits
the tools available to the model. The tool trace records actual calls.

Ordinary chess mechanics are staged for offline runs if needed. The `chess`
1.11.2 source archive has SHA-256
`a8b43e5678fdb3000695bdaa573117ad683761e5ca38e591c4826eba6d25bb39`.
A Python import and the 20 legal opening moves of the standard start passed
as a setup check. The package is outside the initial two-file mount.

The first request started in a fresh context and new project with the two
read-only packet files. The [initial attempt](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/aborted-first-reading/manifest.json)
read both files and emitted an error event before writing a report. The
coordinator stopped the stalled CLI after that event. A fresh Argon High
session then saved the [first reading part and access account](evidence/gemini-kqk-knight-follow-review-2026-11-11/initial-reading-part-one/manifest.json).
The report covers the plan, definitions, shared rules and phases one and two.
The [second part](evidence/gemini-kqk-knight-follow-review-2026-11-11/initial-reading-part-two/manifest.json)
covers phases three and four, phase transitions, player obligations and the
overall prose findings. It uses the same model and the two read-only packet
files plus the two frozen outputs of the first part. The CLI exited zero
but reported a provider output-token error after saving both requested files.
The complete saved files and the error event are retained separately from
the first part. Each turn uses a fresh CLI project with only its explicitly
staged inputs. The provider has not disclosed a checkpoint identifier beyond
the model label.

## Independent implementation

The [single-file derivation attempt](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/aborted-single-file-implementation/manifest.json)
emitted an error event before saving code. An initial module prompt led the
reviewer to try [unavailable filenames](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/aborted-core-path-discovery/manifest.json).
The coordinator stopped that attempt and named the exact mounted inputs on
retry. The [frozen core](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-core/manifest.json)
implements the definitions and phases one and two. Its [offline import and
smoke check](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-core-import/manifest.json)
passed. This is a bounded check on the first module.

The [combined phases three and four request](evidence/gemini-kqk-knight-follow-review-2026-11-11/setup/aborted-combined-phase-three-four/manifest.json)
also emitted an error event before saving code. Its replacement requests one
module at a time. Gemini saved and froze [phase three](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-phase-three/manifest.json)
and [phase four with full dispatch and advancement](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-selector/manifest.json).
All attempts used Argon High and had the same access boundary.

The coordinator independently counted 144,508 legal starts using chess
mechanics in a separate offline run. The [coverage check and PGN replay
control](evidence/gemini-kqk-knight-follow-review-2026-11-11/coordinator-mechanics/manifest.json)
were withheld from the reviewer. The coordinator's traversal uses the exact
Gemini selector for White and ordinary legal move generation for Black. The
[history controls](evidence/gemini-kqk-knight-follow-review-2026-11-11/coordinator-path-controls/manifest.json)
and [mixed mate and stalemate control](evidence/gemini-kqk-knight-follow-review-2026-11-11/coordinator-branch-control/manifest.json)
passed. In the [integrated smoke run](evidence/gemini-kqk-knight-follow-review-2026-11-11/integrated-smoke/manifest.json),
all 150 tested starts mated under every explored choice, with no flagged
continuation or draw issue. This is bounded coverage.

## Sample games and player obligations

Gemini's first sample-program request received a provider filter response and
saved no files. The [retry](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-games-source/manifest.json)
saved its deterministic game generator and a phase-by-phase player-obligation
audit. The [first execution](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-games-readonly-attempt/manifest.json)
failed because the program wrote beside its read-only source mount. The
coordinator reran the byte-identical source from the writable output directory.
All five [sample games](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-games-run/manifest.json)
replay legally to checkmate, with lengths 8, 7, 11, 7 and 5 White moves.

Independent artifacts and measurement must be frozen before author source is
staged. The previous Gemini review is coordinator-only background. Practical
usability is untested.
