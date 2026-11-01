# Release 0.6.0 verification

Release title: **Six methods, explicit instructions**. Date: **2026-11-01**.
This is a **development release; practical usability has not been tested**.
The [scientific publication gate](../publication-readiness.md) remains pending.

Candidate measured commit: **`97e65d70f89f4204781c08fdc84c2b502348feaf`**.
Cargo package and generated lockfile version: **0.6.0**.
Runtime source identity: **`584796f78a4b951f`**.
Git commit, runtime digest, executable SHA-256 and individual file hashes are
distinct identities. The runtime digest covers the ordered 22 Rust source files;
the package version and full measured tree are pinned by the candidate commit.

## Scope and outcome

All six methods and the existing KRK half-board axis-switch variant mate from
every legal White-to-move starting position under every permitted White choice
and every legal Black reply. The starting halfmove clock is zero. Length is
the longest permitted continuation, in White moves; means weight each starting
position once. These are method bounds, not optimal chess distance to mate or
average human play.

| Method / variant | Mating / legal starts | Reached states | Maximum White moves | Mean per-start longest line |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board core | 175,168 / 175,168 | 260,160 | 47 | 21.984654731 |
| KRK half-board axis-switch optimization | 175,168 / 175,168 | 259,360 | 31 | 16.773040738 |
| KRK quarter-board | 175,168 / 175,168 | 176,672 | 36 | 25.037769456 |
| KQK Knight Follow | 144,508 / 144,508 | 176,756 | 33 | 15.154455117 |
| KQK half-board | 144,508 / 144,508 | 203,516 | 37 | 16.448833283 |
| KQK quarter-board | 144,508 / 144,508 | 279,368 | 30 | 13.694660503 |
| KQK Knight Push | 144,508 / 144,508 | 293,968 | 30 | 13.021673541 |

This release preserves the **47-move adopted KRK half-board core**. The
[37-move edge-push refinement](krk-half-edge-push-2026-11-01.md) remains an
isolated experiment, with no adopted playing-rule or production change here.
The subsequent drafting, recovery checks and review are recorded in
[TASKS.md](../TASKS.md).

## Checks

- `cargo check --all-targets`, release builds of all binaries, formatting and
  Clippy with warnings denied pass.
- All **138 Rust tests** and **83 Python tests** pass.
  Harness Python rejection controls are included in the full discovery count.
- The documented evidence harness independently replays all seven complete
  graphs with python-chess and recomputes all-successor longest-line values.
  White moves, full Black reply sets, captures, successor boards and terminal
  mates are checked. All **2,800** complete sample games replay to mate.
- All **33 live checks** pass: document models and controller pairings,
  continuation text, rule forms, definition inventory, move-choice claims,
  finishing tables, Knight Push geometry/symmetry, terminal choices, examples,
  phase exits, skipped conditions and both-turn board history. No permitted
  path has a third occurrence. All bounds are below the fifty-move boundary
  with the stipulated starting clock.
- Current method surfaces, illustrated guide provenance and rule-labelled
  illustrated decisions pass. The standalone illustrated adapter is compiled
  against the same candidate library. The documentation/dependency gate passes.
- All seven public `audit` commands pass and report zero failing starts.

The executed commands are exactly those documented in [README.md](../README.md),
plus Python discovery, current surface and illustrated checks. The committed
`tools/stage_three_checks.py` orchestrates those checks; it does not start an
independent AI review. This fresh release verification is separate from the
retained Gemini KRK half-board and Grok Knight Follow instruction-first reviews
and the code-aware Knight Push audits. Each prior review retains its own exact
candidate and scope; this release is not a publication-readiness certification.

## Reproducibility and retained evidence

The initial candidate `5d8a968` was stopped as an incomplete attempt after a
focused preflight exposed a stale illustrated-guide provenance allowance for
the already approved Knight Follow rule split (`fe49cb3`). No playing defect
was demonstrated. The corrected checker retains the original guide commits
and identities and accepts only the exact known unused-controller file pair;
it continues to reject an arbitrary extra edit and a changed legality guard.
None of these guides calls Knight Follow. The stopped logs and corrective
focused preflight are retained separately in the evidence directory. All
results above come from the new full run at the corrected candidate, without
combining successes from the stopped run. Runtime and playing instructions
were unchanged by the checker repair.
The stopped attempt's inline transport coordinator was not retained as a
separate source file; its commands, receipts and exact committed stage-three
checker remain available. The final coordinator is retained with its raw hash.

Verification used a clean detached Linux checkout of the candidate, isolated
from the Windows working tree. The checkout remains clean after verification.
All 453 declared inputs were compared byte-for-byte with
`git archive` of the candidate. Reconstructing the ordered FNV-1a digest from
the committed Rust blobs reproduces the measured source identity. All six
method documents and package files match their measured committed bytes.

Environment: Ubuntu through WSL, rustc 1.96.0 (ac68faa20 2026-05-25),
cargo 1.96.0 (30a34c682 2026-05-25), Python 3.14.4, python-chess
1.11.2, git version 2.53.0.
Windows security settings and native Windows artifacts are preserved. This run
does **not** claim native Windows executable validation.

The [manifest](evidence/release-0.6.0/manifest.json) retains exact input hashes,
source identity, executable observations, graph hashes, counts, versions and
recording-time reconstruction results. Raw hashes describe actual bytes;
the stage runner's separate LF-normalized hash fields are labelled explicitly.
Executable hashes identify this Linux build and do not themselves prove provenance.

The [execution record](evidence/release-0.6.0/execution.json),
[step summary](evidence/release-0.6.0/summary.json) and
[live summary](evidence/release-0.6.0/live-summary.json) retain commands, times
and exit statuses. The [log archive](evidence/release-0.6.0/verification-logs.zip)
contains original logs and check receipts without reconstructing their output.
Its raw SHA-256 is `b1b660e741073de3a2a80b012e12cb98886ccf091b90754e3cf86558e6c63f61`.
Every archived member's raw hash is listed and checked in the manifest. Full
graphs remain ignored build artifacts and are regenerated by the documented
commands. Evidence bytes are protected from checkout newline conversion.

## Release preflight

The authenticated GitHub API reports **zero repository webhooks** and **zero
Actions workflows** in the retained preflight receipts. Automatic repository
archiving is off at these checks; no archival deposit is authorized. Repeat
the checks immediately before publishing the GitHub release.

After this measured candidate, only release evidence and documentation may
change. Before tagging, rerun the documentation gate on the merge commit and
require the candidate-to-final diff to contain no runtime source, method
document or package configuration change. Merge without squash/rebase so
all cited research and measurement commits remain reachable.
