# Gemini independent KRK quarter-board review — 2026-11-18

Candidate commit: `c9922e39205d9abded8891f7731d46b849c5af11`.
Associated runtime source identity: `f22ca3c8c77ccf8d`.
Branch: `codex/post-0.7.0`.

**Development review: independent derivation, exhaustive measurement and
complete code-aware comparison passed.** This is evidence about the pinned
candidate, not publication-readiness certification. Practical usability is
untested. No playing instruction or production controller was changed.

## Reviewer and isolation

Daniel requested a fresh independent review and active supervision through
completion and push. Gemini `gemini-4-argon-high`, with explicit high effort,
performed this review in one fresh conversation. No model fallback was used.
The actual Linux AGY version is **1.5.10**, despite its older installation
directory name. The [environment](evidence/gemini-krk-quarter-review-2026-11-18/environment.json),
[CLI capabilities](evidence/gemini-krk-quarter-review-2026-11-18/cli-capabilities.json)
and [isolation probe](evidence/gemini-krk-quarter-review-2026-11-18/isolation-probe.json)
retain the binary/library identities and access boundary.

The fresh profile received an OAuth token, but no prior conversations,
project configuration or memories. Filesystem/PID isolation excluded the
repository, Windows mounts and host home. Provider networking remained
available; the live reviewer was **not network-isolated**. Browsing and
project retrieval were prohibited, with URL/MCP and later additional search,
delegation and workflow tools denied. Initial terminal execution was disabled
until the prose reading was frozen. Separate coordinator executions of frozen
programs had no network, profile or credentials and a six-GiB address-space limit.
Validation ran in Ubuntu/WSL; no native Windows execution is claimed.

The [packet manifest](evidence/gemini-krk-quarter-review-2026-11-18/packet/manifest.json)
pins the instruction-only input, excluding author explanations, examples,
source, tests, prior reviews and measurement results. Gemini first derived
the method, wrote five games and audited player obligations. Its selector
was frozen in commit `a49f32363da87d9708a2d41ec22ed8d3380bb1fa` and remained
unchanged through measurement and comparison. The exhaustive checker was
committed as `4354d8b4ec63f294ecb69842224e5fcee12ad1d2` before its full run.
The independent assessment was frozen in
`b1fca56022a723ce981c3e506147c7113b29a083` **before** author disclosure.

Two early reading turns were interrupted after prolonged absence of observable
file/tool progress, with partial artifacts preserved and the same context
resumed. Later supervision also checked provider database activity to avoid
mistaking a quiet stream for a stall. These are operational interruptions,
not established provider outages or quota failures. Prompts, interruption
records, supervision samples and filtered access traces are retained. Credentials
and private model reasoning are excluded from the repository.

## Exhaustive independent result

The [full execution](evidence/gemini-krk-quarter-review-2026-11-18/full-independent/manifest.json)
used Gemini's exact committed selector and checker, reconstructed from Git.
The source bytes were verified before and after execution. Its eleven
measurement controls and the five-game replay also passed in separate
coordinator executions.

| Quantity | Result |
| --- | ---: |
| Legal starting positions | 175,168 |
| Starts mating under every permitted White choice and Black reply | 175,168 |
| Maximum per-start longest line | 36 White moves |
| Sum of per-start longest lines | 4,363,236 |
| Exact mean | 1,090,809 / 43,792 = 24.9088646328 White moves |
| Distinct board/method-state transitions audited | 288,928 |
| Distinct canonical method states | 28 |

All reported failure categories are zero: illegal moves, instruction gaps,
stalemate, rook capture, fifty-move failure, threefold repetition on either
turn, state cycles and failed prescribed mates. Phase exits, continuations
and marked single-move claims passed. The starting halfmove clock is zero;
the checker uses the 100-ply boundary. Same-move/different-memory choices
remain distinct. The mean is over each start's **longest permitted line**,
not an average human or randomly selected game.

The full run took 882.87 seconds and reported peak resident memory of
1,274.61 MiB. A separate [coordinator data audit](evidence/gemini-krk-quarter-review-2026-11-18/coordinator-independent-data-audit.json)
re-derived the complete legal root set with python-chess, checked every
per-start record, and reproduced the counts, exact sum, maximum and zero
failure totals. Witness replay passed from the frozen assessment source.

## Complete code-aware comparison

Only after the independent assessment freeze did Gemini receive the exact
candidate's source and complete production graph. The graph was built in WSL
with runtime identity `f22ca3c8c77ccf8d`. It contains 175,168 roots, 176,672
nodes, 509,496 White choices and 2,611,664 edges. Its raw SHA-256 is
`0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`.

The final comparator was committed as
`df35465801a91560318fa83c8f826192cf6be6cd` before full execution. Ten base
controls and two supplementary diagnostic controls passed, including injected
missing/extra candidates, Black replies, wrong boards, successor memories,
fixed targets, manoeuvres, root domains, terminal states and source identities.

The [full comparison](evidence/gemini-krk-quarter-review-2026-11-18/full-comparison/work/comparison-summary.json)
reports **zero mismatches**, with no pruned alternatives or Black replies:

| Coverage | Matched |
| --- | ---: |
| Paired White states | 288,928 |
| White candidate variants | 671,760 |
| Paired Black states | 671,208 |
| Black-reply/successor-memory pairs | 3,407,248 |
| Terminal variant pairs | 552 |
| Visited author nodes | 176,672 of 176,672 |
| Per-start longest-line values | 175,168 of 175,168 |

The summary distinguishes behavioral equivalence from instruction audits.
The original independent checker did not aggregate all step diagnostics or
prove that rule 3.4 always offers both listed moves. The **later code-aware
supplementary audit** closes that reporting limitation: all 288,928 independently
reached states were audited, all 4,800 rule-3.4 states had exactly two candidates,
and diagnostics, gaps and single-move violations were zero. This supplement
does not retroactively change the original independent report.

The comparison took 398.27 seconds and reported peak resident memory of
1,556.14 MiB. The [coordinator coverage audit](evidence/gemini-krk-quarter-review-2026-11-18/coordinator-comparison-data-audit.json)
independently counted the retained graph and reconciled coverage and rule
histograms with the original measurement. `comparison-states.jsonl` is an
intentionally empty **mismatch-only** export. The summary retains the exact
`--states-mode all` command to regenerate every paired-state record.

## Findings and editorial disposition

Initial concerns were hypotheses, not demonstrated method defects. Stable
identifiers refer to the initial reading; the addendum's reused F5 identifier
is distinguished as RA-F5.

| Finding | Final technical disposition |
| --- | --- |
| R-F1: premature terminal/continuation boundary | No reachable violation; exits and continuations verified. |
| R-F2: rule 2.3's “Otherwise” assumes a shared rook/king line | Earlier rules exclude the proposed diagonal case; no functional defect. Optional editorial observation only. |
| R-F3: king already on the lock square leaves “towards” undefined | Not reached when the relevant instruction applies. |
| R-F4: equal-area single-move ambiguity | Initial geometric hypothesis retracted; no marked-rule violation. |
| R-F5: phase-four “On entering” paragraph precedes “Enter if” | General entry guidance establishes the order; optional presentation observation only. |
| R-F6: legality and uniqueness | All checks passed; the later rule-3.4/diagnostic audit closes the original reporting limitation. |
| RA-F5: permitted ties give different game lengths | Legitimate choice, not a defect; the longest-line metric includes every choice. |

No wording change is adopted here. Replacing rule 2.3's “Otherwise” with a
new condition could add a player check and must not be treated as an approved
clarification. Likewise, preliminary usability suggestions about time, ease,
tables, shortcuts or unified rules are untested proposals, not validated
equivalences or human-usability findings. Complete computational success does
not demonstrate easy learning, remembering or playing.

## Reproduction and retained identities

Gemini's [final assessment](evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/final-review.md),
[comparison report](evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/comparison.md)
and [final access account](evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/access-final.md)
are preserved verbatim. Their `/work` links describe the isolated runtime;
the enclosing snapshot retains the corresponding files. The earlier independent
reports remain separate, including their original hypotheses and limitations.

The [annotated longest-game PGN](evidence/gemini-krk-quarter-review-2026-11-18/final-assessment/work/longest-game.pgn)
starts from `8/8/8/8/8/4R3/8/1K1k4 w - - 0 1` and ends after 36 White moves
and 35 Black moves in prescribed mate by rule 5.F2.2. Its annotations name
the selecting rules. The generator derives this game from the frozen independent
witness, rather than selecting a new line or using author outputs.
The [coordinator PGN replay](evidence/gemini-krk-quarter-review-2026-11-18/final-pgn-replay/manifest.json)
reconstructed generator source from commit
`ee1202b79a725cf38a74634713d34edb3a8e3aea` and passed in a separate
network-disabled sandbox. It checked all 71 legal plies, White candidate
membership, rule comments, method-memory transitions, the frozen per-start
record, draw boundaries and the authorized final mate. It reproduced the PGN
byte-for-byte (SHA-256
`530f4145261cc9036dc20e096de23abec1f3542c6bd53294c963ef9e9eb88c5e`).

Snapshots, execution status, manifests, raw logs and losslessly compressed
per-start records are under
`decisions/evidence/gemini-krk-quarter-review-2026-11-18/`.
Each execution status records its exact command and source commit. The retained
coordinator scripts reconstruct source from those commits, verify raw bytes,
run in the isolated WSL environment and collect outputs without overwriting
earlier snapshots. Keep these cited commits reachable; do not squash or rebase
them away. Raw checker hashes below are for LF bytes, not runtime identities.

| Artifact | SHA-256 |
| --- | --- |
| Instruction excerpt | `f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff` |
| Independent selector | `5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d` |
| Exhaustive checker | `70b166f2f7995c99f3d20ae428b14b12b9dc247ecb4d60cda12300c33185f759` |
| Comparator v1, imported by v2 | `dd439e85cf3147664b445a312596286e5f5c8c7aeeffa89420ab8df1e6d90fac` |
| Comparator v2 | `0aa9a7a5b63f9738951ead231e9eb9369946d976056cbf4db9d43e9cfb8615eb` |

Final retention verification at commit
`8c4dc8259833ae0a9c3c166bf9a123266501ed3d` checked 348 files across 16
snapshots against Git and reconstructed 306 cited execution inputs: all
hashes matched. The documentation dependency/link gate passed, as did all
24 documentation-gate tests. Diff whitespace checking reports a trailing
blank line in the verbatim reviewer `games.md`; that frozen artifact is
preserved rather than normalized after its hashes were recorded.

The final publication candidate still requires its applicable review and
verification gates. This completed development review does not certify later
edits or replace the other required independent assessment.
