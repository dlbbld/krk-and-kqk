# Gemini review setup for KQK Knight Follow

**Completed diagnostic review.** Setup and reading were performed on
2026-11-11. The derivation, sample games, independent measurement and
code-aware follow-up were completed on 2026-11-12.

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
The original heading of game 4 says phase three entry. Its actual first move
is 2.1 Qe7, after which the reply Kh8 leads directly to 4.1. The heading is
preserved with the original sample output.

## Exhaustive independent traversal

The coordinator executed the [committed traversal source](evidence/gemini-kqk-knight-follow-review-2026-11-11/coordinator-survey-source/manifest.json)
in network-isolated WSL against Gemini's frozen modules. White's candidate
sets and raw successor memories came from Gemini's code. Chess 1.11.2
generated every legal Black reply and checked physical outcomes. The graph
contains both turns. Repetition uses the physical board and side to move,
including visits with different method memories. The selector has no
history- or clock-dependent choice. The clock starts at zero and any queen
capture terminates the KQK play.

| Measure | Result |
| --- | ---: |
| Legal starts | 144,508 |
| Starts that mate under every candidate and reply | 144,508 |
| Reached White states, including actual continuation memory | 296,776 |
| White candidate contexts / legal Black replies | 618,272 / 1,993,560 |
| Maximum per-start longest line in White moves | 32 |
| Mean per-start longest line | 2,127,892 / 144,508 = 14.725080964375675 |
| Maximum plies before a live state | 62 |
| Stalemate, queen loss, cycles, threefold and fifty-move failures | 0 |
| Reached DEEP RED, one-move and instruction-gap findings | 0 |

The [full run](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-full/manifest.json)
retains exact argv, timestamps, logs, raw and compressed hashes, the complete
graph and per-root results, and the 32-move rule-labelled PGN. The [integrity
check](evidence/gemini-kqk-knight-follow-review-2026-11-11/independent-full-integrity/manifest.json)
matched every root to the independently counted chess domain, recomputed
the aggregates and replayed the longest PGN to mate. The measurements apply
to the frozen Gemini selector. Author comparison must test policy and memory
directly rather than infer equivalence from matching length statistics.

## Blind measurement audit and dispositions

Gemini [audited the traversal source](evidence/gemini-kqk-knight-follow-review-2026-11-11/measurement-audit/manifest.json)
without author code or measured results. Its synthetic control reproduces a
reporting limit when a root can reach a cycle. The checker marks the root as
capable of repetition but does not reconstruct the cycle or report additional
threefold witnesses and clock limits on acyclic sibling branches. The full
candidate graph has no cycle-reachable root. The checker consequently applied
the exact both-turn history and clock audit to every start in this run.

| Question raised in the blind reports | Disposition on the pinned candidate |
| --- | --- |
| Mandatory replies after 1.2, 1.3, 3.1–3.6 or 4.1 | No reached candidate under these rules ended the game. The separate terminal audit found 72 immediate mates under 1.1, 240 under 2.1 and 48 under 4.2, all expressly authorized. There were no stalemates or captures. The harness's secondary phase-exit check on hypothetical undocumented mates or capture after a transition to phase four was therefore unused. |
| Corner finish with two locks, or a lock with White's king in the block | The two concrete boards in Gemini's audit are reached as starting positions. Their first rules are 2.1 and 1.1 respectively. Neither board is reached at rule 3.1. All reached 3.1 cases supply exactly one move and form the final cage. |
| Inversion and follow uniqueness | Every reached starred rule supplies its claimed choice. In Gemini's inversion illustration, d7 is one file and one rank from Ke6, so it is outside the knight-distance candidates. |
| King-walk obstruction or premature 4.2 | No reached 4.1 case failed to supply its prescribed king step. Every reached 4.2 has the king on the table's support square. The model's diagonal obstruction example, `8/k7/8/1Q6/K7/8/8/8 w - - 0 1`, uses 4.1 Kb4 as predicted. |
| Possible loops through 3.6 or exhaustion of phase one | No such reached position or line in the complete graph. The longest permitted play is 32 White moves. |
| One-line definition overlaps for a 2×2 block | A 2×2 block can meet both geometric labels. Black then occupies the opposite corner and is checked by the diagonally adjacent queen, so this cannot be a legal White-to-move selection. No ambiguous finishing lookup was reached. |
| Rule 1.2's safety wording and player obligations | The independent selector uses the rule's strict unattacked condition. The audit records phase entry, named resumptions, cage geometry and tie handling, the finishing table and king-step geometry. The `R`/`F` notation is unused in this method. The phase-two prose prescribes a single shrink, which its continuation makes explicit. |

The [reproduced controls](evidence/gemini-kqk-knight-follow-review-2026-11-11/measurement-controls/manifest.json)
retain both the synthetic limitation and the separate candidate-specific
terminal and board checks. The original prose, source, findings and provider
failures remain in their frozen stages. Practical usability is untested.

## Author comparison and technical verification

The complete independent traversal was committed in `1e1b9f57936e2b14a1d7ec5d09599654656910f1`
before author verification. The [pinned WSL build](evidence/gemini-kqk-knight-follow-review-2026-11-11/author-verification/manifest.json)
was reconstructed from the candidate's Git tree. Its runtime source identity
is `ef5e18d5bdc1abd0`. The [Knight Follow instruction suite](evidence/gemini-kqk-knight-follow-review-2026-11-11/author-instruction-tests/manifest.json)
passed all 34 tests. The author graph independently passed legality, the
complete longest-line check, both-turn repetition and the zero-clock limit.

The [paired comparison](evidence/gemini-kqk-knight-follow-review-2026-11-11/paired-comparison/manifest.json)
started from all 144,508 roots and followed each side's actual successors.
It matched 296,776 paired White states, 618,272 White candidate contexts,
1,993,560 Black replies and all 1,993,560 corresponding successor memories.
It covered all 176,756 author states and all 296,776 independent states.
There were zero mismatching state records and zero differences in the
144,508 per-root longest-line values.

The implementations retain different state representations. Gemini preserves
the requested entry or named continuation and a diagnostic last-rule label.
The author stores a phase, precomputes the initial phase, and may recheck a
phase's entry geometry. The comparison retains both raw memories and checks
each documented mapping against the actual reached phase and full candidate
set. This includes 256 states where the author's startup recheck implements
1.2's conditional phase-two transition. The frozen summary records the
command to regenerate all state rows. The retained mismatch JSONL is empty
because every pair matched. Decompress the retained graph and per-root files
and run the frozen comparison program with `--all-states` to regenerate the
matched rows.

Gemini's [code-aware follow-up and access record](evidence/gemini-kqk-knight-follow-review-2026-11-11/final-gemini-comparison/manifest.json)
confirmed the paired result and resolved its earlier playing concerns for the
reached domain. It retained the out-of-context examples and the synthetic
cycle-reporting limitation. That limitation remains in the review checker
outside the acyclic domain verified here. No method correction is proposed.

This is one diagnostic review. The earlier Gemini review stayed
coordinator-only. No playing instruction, production code or Windows security
setting changed.
