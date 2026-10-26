# Claude cloud trial: KQK knight approach, 2026-10-26

Instruction source: `2d007c8e884efe8bca06291231c2d8e6636bd5e8`.
Corresponding source runtime identity: `228c59ff10688b16` (not supplied to the
reviewer). Later code-comparison target remains `8778492`, runtime identity
`e4e7d81c5b593e36`. This is development review work, not a readiness verdict.

Daniel explicitly requested a new Claude Code **cloud** session for KQK knight
approach while the local subscription session was limited. This changes the
sequence of the ongoing review: the KRK quarter-board assessment and comparison
remain pending, and are not replaced by this trial.

## Inputs and access

The coordinator created a separate Git repository with exactly two tracked files,
`prompt.md` and `instructions.md`, and one input-freeze commit. It has no remote
and no project history. The official CLI uploaded this small repository as a
bundle; it did not upload the author repository. Exact input bytes, their commit
bundle, hashes, launch commands, original logs and browser observations are in
the [launch snapshot](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-launch/manifest.json).

Existing Pro OAuth authentication was used with API-key variables removed from
the child. Private credential files are excluded from evidence. No new sign-in,
purchase, billing change or project-repository permission grant was needed.

The official local CLI is version 2.1.310. Both the launch request and the cloud
page identify **Opus 5.5, high effort**. The cloud environment is named Default.
Its automatically loaded context, available tools and library identities still
require the reviewer's access audit; local Bubblewrap restrictions must not be
claimed for this cloud run.

## Session and boundary

Session: [KQK knight approach first reading](https://claude.ai/code/session_01JJzA5quodWmgxr3HJWh66t).

The first response says it will read the two inputs and inspect the repository.
The browser's Files panel shows only those two files. The requested deliverables
are the independent selector, reading, three to five complete games, usability
predictions and access account. Exhaustive measurement and author-code access
remain outside this first stage. Freeze the resulting artifacts before either.

The browser displays a five-hour usage-limit banner, reset at 11:10 on 2026-10-26
Europe/Zurich. That banner alone is not proof that cloud execution is blocked.
Daniel reports that his cloud sessions can continue despite it and explicitly
asked the coordinator to send the actual task. The official follow-up interface
accepted both an initial boundary reminder and a direct continue-now request.
Delivery acknowledgment alone does not establish review execution or completion.
After the direct request, the browser shows both follow-ups, completed reads of
the two files, further commands, and Claude's new response that it will derive
its own KQK move generator and audit automatically loaded environment context.
The cloud is therefore executing the review despite the usage banner. The
coordinator's earlier assumption that the banner proved a blocker was incorrect.
Claude subsequently reports that it found no `CLAUDE.md` or memory files, that a
python-chess installation failed, and that it is writing its own mechanics with
self-checks. Source creation at `src/kqk_mechanics.py` is visible. These are
progress observations; the completed access audit and source are still pending.

## First reading finished and frozen

The cloud reviewer committed the completed first stage as
`dc10c35fa0ef916db85f326b8aa26e5b073fd8de`, descended from the two-file input
commit. The coordinator downloaded its Git bundle and reviewer manifest through
the session's attachment links. The bundle's raw SHA-256 is
`e5c98d1ba70d4fea782267af143489a940c739b8fb4d5d8c38b07d5e5fa761a3`.
Cloning and Git object checks pass, both initial input files are byte-identical
to the supplied packet, and all 16 current tracked files are retained in the
[first-reading snapshot](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-reading/manifest.json).
This snapshot was committed as `870c07b` before measurement preparation began.
The bundle preserves the original commits and the earlier checkpoint; no history
was rewritten. The historical checkpoint includes subsequently untracked Python
cache files, although the final tracked tree excludes them.

The report lists F-01–F-13, including a C1 terminal-continuation concern, K3
safety/target questions and starred-rule claims in hand-set memories. The five
presented games mate in 3–14 White moves; 128 small trial games from eight
hand-picked starts also mate. These samples do not establish full-domain success
or the reachability of the constructed findings. No adopted method correction
follows from the first reading alone.

The first-stage access record discloses the generic cloud system context, skills
catalogue and stop hook; no project instructions, memories, author source or
prior results were loaded. The reviewer used its own chess mechanics after the
ordinary library installation failed. The full structured cloud event stream is
not exposed by the supported CLI. Retained browser observations and original
source are not presented as an equivalent complete API/tool transcript.

The cloud is now preparing a generic exhaustive harness and controls without
author code. It must stop at a separately committed and exported harness
checkpoint before full execution. Both initial inputs, the selector and the
original findings remain frozen. No measurement or code-equivalence verdict is
recorded yet. No playing instruction or production code has changed. Browser
proof hides unrelated session titles before being retained in the repository.

## Current authorized scope

On 2026-10-26 Daniel explicitly limited continuation to finishing **KRK
quarter-board locally** and **KQK knight approach in the cloud**. KRK half-board
is already finished. Do not start or schedule KQK half-board, KQK quarter-board
or any additional method under this continuation.

## Measurement complete; code-aware comparison started

The cloud completed both exact full-domain commands with harness v4, without
changing any selector or preparation file. Cloud measurement commit:
`c61ca2890eae76a33271f14d25859b627b4a13c1`. The coordinator downloaded and
verified the bundle, manifest, raw-results archive and redacted transcript,
all 174 tracked file hashes, Git object integrity and the unchanged preparation
files. The [measurement snapshot](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-measurement/manifest.json)
was committed as `01393e1` before author-code access.

Both readings report all 144,508 starts mating under every candidate and reply,
maximum 33 White moves, mean 80,081/5,161, and identical per-start output bytes.
Neither reports a repetition, draw, gap, continuation mismatch, exit-state
failure or starred-rule violation. Hand-set counterexamples are unreachable.
The K1 already-at-knight-distance situation is reached at 3,528 positions; the
literal reading always supplies one move, but the alternative early exit was
not measured. The [report](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-measurement/work/measurement.md)
keeps that wording concern and usability predictions distinct from chess success.

The deleted first v2 smoke output remains unavailable. The provider's redacted
transcript removes only account identifiers and discloses replacements and the
private original's hash. Its snapshot precedes the final measurement reply,
which browser evidence retains. Two failed intermediate redaction attempts
were deleted before publication and disclosed rather than claimed as retained.

After this freeze the coordinator attached `03-author-source.zip`,
`03-compare.md` and `manifest.json` for `8778492`, runtime identity
`e4e7d81c5b593e36`. The cloud verified all 21 author file hashes, kept the
extracted source read-only, and began the full paired-state comparison.
No code-equivalence verdict exists yet. The [revised allocation](review-allocation-2026-10-26.md)
governs Daniel's later authorization for the other two methods; this cloud
session remains limited to finishing KQK knight approach.

## Code-aware comparison completed and retained

Cloud commit `c140f394048e170484308c4141473537211bfb8a` completes the review.
The [comparison report](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-comparison/work/comparison.md)
and machine summaries report complete equivalence in reached play for both
the default and strict-star readings. Each run pairs all 144,508 starts and
405,332 states, comparing 289,168 White candidate sets, 662,168 candidates,
116,164 Black reply sets, 405,288 replies and their successor memories.
Every mismatch count is zero, every author state and independent White state
is covered, and all per-start longest lines agree. Maximum remains 33.

The verdict uses the unmodified author CLI graph directly. A separate public-API
adapter used for finding reconciliation was validated against all 193,772 CLI
states, 520,752 moves and 1,764,016 successor phases. Comparator v1's 96 memory
correspondence mismatches were its own table defect; v1 and its output remain
retained beside v2. Dropped candidates, dropped replies, altered successor
memories and an empty author graph all cause the expected failures.

The coordinator verified the Git bundle, all 241 tracked file hashes, unchanged
measurement/earlier files, and every compressed and raw hash, byte count and row
count of the nine full evidence files. The exact 70,819,840-byte evidence tar
contains the complete per-state files for all clean and faulty runs and the
compressed author graph. Each clean state file has 405,332 rows and
258,057,344 raw bytes; its SHA-256 is
`8e3e44c27df822941f10a8ff928b9845f727c5f713503f96b18542981624d350`.
The [snapshot manifest](evidence/claude-review-2026-10-26/kqk-knight-approach/cloud-comparison/manifest.json)
records the retained archive identities and verification. Downloads were
retrieved again after the quota interruption and copied into the private work
directory before retention; their hashes match the original cloud export.

The redacted transcript continuation preserves records 855–1,167, following
854 earlier byte-identical records. Its unchanged redaction script also masks
70 occurrences of the first-name component inside author CLI names; this
over-redaction is disclosed and the actual commands remain in the comparison
report. No earlier archive was rewritten. The original first v2 smoke output
is still unavailable, as recorded at measurement time.

K1's already-at-knight-distance case remains a wording uncertainty: all 3,528
reached positions match the author's `ContinuePreparation`, with one candidate
each, but the competing early-exit reading was not measured. Hand-set cases
F-01–F-10 are unreachable; the report distinguishes shared literal consequences
from inert code differences there. No reached code error was found. No playing
instruction or controller was changed, and this is not human-usability evidence
or permission for a release. Both local KRK reviews and this cloud assignment
are now finished. Gemini's two separately authorized reviews continue.
