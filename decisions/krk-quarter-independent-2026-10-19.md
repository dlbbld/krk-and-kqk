# Fresh KRK quarter-board review packet

Prepared 2026-10-19 at Daniel's request, as the next method in his independent
review pass. Status: Gemini's first reading and implementation received and
retained; full-domain measurement and author-code comparison remain pending.

## Candidate and frozen inputs

Instruction and production source commit:
`ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`.
Runtime source identity: `5aea58a16fad4193`, reconstructed from the retained
committed runtime files and matched against the checkout at preparation time.
The source document is `docs/methods/krk-quarter-board-method.md`.

The [coordinator guide](evidence/krk-quarter-independent-2026-10-19/README.md)
and [manifest](evidence/krk-quarter-independent-2026-10-19/manifest.json)
record delivery order, exact extraction boundaries, source identities and hashes.
The [initial ZIP](evidence/krk-quarter-independent-2026-10-19/01-initial.zip)
contains only `instructions.md` and `prompt.md`. The written input starts at
Plan of play and ends immediately before Explanations. It includes the approved
overview, definitions and complete playing instructions; no project code,
explanations, example games, prior reviews or measurement results are supplied.

The prompt requires a fresh context without earlier project knowledge, chats,
saved memories or implementations. Ordinary chess knowledge and libraries for
legality are allowed. Prior remembered project knowledge must be disclosed;
asking a model to forget does not establish independence. The access record must
identify the actual inputs, tools, libraries, model and subsequent clarifications.
Player burden, genuinely unresolved wording, all tied choices, remembered state,
target arrival and conditions reached by Black's reply are explicit review topics.

## Staged procedure

1. Give only the initial ZIP or its two extracted files to a fresh reviewer in
   a separate workspace outside the repository. Retain and hash the reading,
   implementation, access record, full conversation and every additional input.
2. Only after freezing that snapshot, supply
   [the measurement prompt](evidence/krk-quarter-independent-2026-10-19/02-measure.md).
   It requires every permitted White choice and legal Black reply, complete
   state and draw checks, independently derived counts, failures, exact move-count
   conventions and a replayable line. Freeze that stage separately.
3. Only then give the
   [comparison prompt](evidence/krk-quarter-independent-2026-10-19/03-compare.md)
   and [author source archive](evidence/krk-quarter-independent-2026-10-19/03-author-source.zip).
   The archive contains exact Git-blob bytes for Cargo build files and production
   source, including modules required to build the CLI. It has no tests, previous
   reviews or result files. Preserve the independent selector and all differences.

The coordinator's packet is also copied to
`C:/temp/krk-quarter-review-2026-10-19/`. A separate initial workspace at
`C:/temp/krk-quarter-independent-2026-10-19/` contains exactly the two initial
files. These are delivery copies; the permanently retained packet is under
`decisions/evidence/krk-quarter-independent-2026-10-19/`.

## Reproducibility and limits

The committed `tools/make_instruction_litmus.py` supplies `instruction_excerpt`,
`render` and deterministic `archive_bytes`. Select its KRK quarter-board method
with start heading `## Plan of play`, retaining end heading `## Explanations`.
Read the candidate document and both prompt templates from the named source
commit, not a future working tree. The initial ZIP consists of that excerpt and
the rendered first-stage prompt. The source ZIP uses exact `git show` bytes for
each Cargo/src path listed by the manifest's Git command. All archive members,
hashes and local delivery copies were checked. The six existing input-isolation
and reproducibility tests and the documentation/whitespace checks pass.

The coordinator manifest and later-stage files are not initial reviewer inputs.
Existing frozen packets are unchanged. Each genuinely independent repeat uses
a fresh context and separate snapshots; an informed revision remains distinct.
This packet does not certify publication readiness or human usability.

## Gemini first-stage receipt, 2026-10-19

Retained exactly as received:
[reading](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/reading.md),
[independent source](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/krk_quarter.py)
and [access record](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/access.md).
The [receipt](evidence/krk-quarter-independent-2026-10-19/gemini-stage1/receipt.json)
records raw-byte hashes and the exact retained initial inputs. External files
retain their original line endings. The selector SHA-256 is
`89b377d636fc9ef515226b190c2bf42723752394fd56da00c2f497daef0fcbd4`.
The frozen delivery copy is in the coordinator packet's
`received-gemini-stage1/` folder. The original reviewer workspace is untouched.

The access record identifies the reviewer as Google DeepMind Gemini 4 Argon
(High) in Antigravity, with Python 3.12.10 and the chess module reported as
1.11.2. These are reported identities, not independently verified provider or
environment facts. It reports a fresh context, exactly the two expected inputs,
no other project access and no additional clarifications. The input files at
the reported paths match the frozen packet. A complete conversation/tool trace
was not supplied, so this receipt alone does not independently establish the
whole access history or satisfy every publication-readiness evidence requirement.

### First-reading findings

- **GQ1: C4's second segment.** Gemini genuinely considered whether a two-move
  rook route must be unobstructed by both kings in the current position, or
  whether a currently blocking Black king may be expected to move after check.
  It implemented the former. The C4 source's second-segment check against both
  kings matches that declared choice. Its reported local position counts and
  claims about the alternative are retained as reviewer claims, not reproduced
  or adopted as project measurements here. This remains a wording question for
  assessment after the frozen selector's measurement and later comparison.
- **GQ2: Mating-task choices.** Gemini considered all moves forcing mate within
  the remaining three/two/one-White-move task budget versus shortest mates only.
  It implemented all moves within the remaining budget, explicitly committing
  to finishing the task. Static inspection of its search agrees with this
  account. Preserve this initial interpretation during subsequent measurement.
- **GQ3: Cage size was clear.** The reviewer reads cage size as the full block
  including its walls. It lists interior area only as an alternative for
  completeness, not a genuine uncertainty it had to resolve. Its claimed
  equivalence of candidate ordering is not newly validated by this receipt.

The reading explicitly identifies named-rule continuation, fixed finishing
targets and a remaining mating-task budget as remembered state. It addresses
target arrival, already satisfied goals and goals reached by Black's reply,
including temporary cage loss after R3 and the final waiting move. It also
identifies player calculations and tactical lookahead. These are AI assessments
of likely player demands, not observations of human learners.

### Verification and next stage

The received Python source parses successfully. It has not been executed or
exhaustively checked by the receiving assistant, and no new universal mating
result is claimed. Its game-playing CLI uses random choices; exhaustive testing
must instead explore all candidates from `select_candidates` while retaining
`MethodState` and each move's continuation. The independent reviewer should now
receive only the already frozen measurement prompt, keeping this selector and
reading unchanged. Retain failures before any separate correction run, then
freeze all measurement outputs before revealing author code or resolutions.
The full conversation/access history should be retained alongside those outputs
if it becomes available. Original packet files remain unchanged.
