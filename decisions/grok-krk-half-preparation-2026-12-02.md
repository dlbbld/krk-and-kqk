# Preparation of Grok's independent review of KRK half-board, 2 December 2026

Prepared at `02e32c5af0cc1eb298b31e47ee018de22f553905` on `codex/post-0.8.0`.
Chess runtime source identity `443117dacc17f82e`. Prepared by Claude Code as
coordinator.

**Nothing has been started.** No request was sent to Grok and no reviewer
workspace exists. Daniel asked for Codex's review of this preparation before
the launch. The run is the second independent instruction-first review of
KRK half-board, with the optional fourth stage on the explanations and the
companion, which Daniel requested for this run.

## What Grok will receive

The packet was built with
`tools/prepare_independent_review.py --method krk-half --date 2026-12-02 --with-companion`.
[Manifest](evidence/grok-krk-half-shared-2026-12-02/preflight/packet-manifest.json) ·
[Coordinator guide of the packet](evidence/grok-krk-half-shared-2026-12-02/preflight/packet-README.md)

| Stage | Given to Grok | SHA-256 |
| --- | --- | --- |
| 1 | `instructions.md` | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |
| 1 | `prompt.md` | `9228139db5c6099e72b69b8e52e18e322dfce044a1720c8975906388d0c484ee` |
| 1 | `selector-interface.md` | `21d52e505e856f7938a3c9b76c5b059a7f01f4baa69d98e7fec711ab43087ddb` |
| 2 | `02-measure.md` and `blind-result/` | `821fd6ff8bb3598f7eb8b2d04c9b228b4ee5e61023ddc206d2cb07c830237e35` |
| 3 | `03-compare.md`, `comparison/` and `03-author-source.zip` | `74b03bc2…efa531`, `184b9bf8…5e27f` |
| 4 | `04-explanations-and-companion.md` and `04-written-material.zip` | `513400f4…8dac22`, `e93d8b47…8f86a` |

- The instruction excerpt is byte-identical to the one Gemini reviewed at
  `3323d740`: the same hash is in Gemini's frozen record. The method
  document and the companion text are unchanged since that commit.
- The stage-four archive holds the method document with its explanations,
  the companion, 45 images and 15 annotated games. "Measurements and source
  status" is removed.
- The source archive of stage three has the same hash as the one Gemini
  received for quarter-board: the source is unchanged since `65728fab`.

## The coordinator's programs

| Program | SHA-256 at the packet's commit |
| --- | --- |
| `tools/review_checker.py` | `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` |
| `tools/review_paired_compare.py` | `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7` |
| `tools/high_level_review_compare.py` | `674763c52d649d6779b4892af435787fa647e34c36d8991b4270ef33b4d0679e` |

The first two hashes are those of the
[audited versions](selector-return-repair-audit-2026-12-01.md) and of
Gemini's quarter-board run. All 54 controls pass.
[Controls](evidence/grok-krk-half-shared-2026-12-02/preflight/controls.txt)

The author's half-board graph was exported from the binary of
`443117dacc17f82e`: 242,840 nodes, 175,168 starts, SHA-256 `d1360df9…8ed2`.
[Graph record](evidence/grok-krk-half-shared-2026-12-02/preflight/author-graph.txt)

## How the run is set up

The [coordinator scripts](evidence/grok-krk-half-shared-2026-12-02/coordinator)
are the scripts of the earlier Grok gate reviews, changed for the adopted
division of work. `run_review.py` is the driver.

- **Reviewer.** Grok CLI 1.0.67, model `grok-4.7`, effort high, under the
  separate macOS account `reviewer`, which cannot list the coordinator's
  home. Web search and fetch are off; the tool list leaves out the X-search
  tools. Sandbox profile `review`: read access to the working folder, system
  paths and Grok's own folder only.
- **Workspace.** A new empty folder `/Users/reviewer/gate-2026-12-02/grok/krk-half`
  with the three initial files, read back and hashed.
- **One session, four requests.** Each stage is one non-interactive request
  in the same Grok session, as in the earlier Grok gate reviews. The four
  requests are fixed sentences that name the stage file and contain nothing
  of the method. An interrupted stage is resumed with one fixed sentence,
  recorded in the freeze.
- **Freezes.** After every stage the workspace, Grok's session store and the
  run stream are copied to the coordinator, hashed and made read-only.
- **Checker and comparison.** The selector is the reviewer's code. The
  coordinator runs it under the `reviewer` account, in a folder outside
  Grok's workspace that Grok's sandbox cannot read, with the network denied
  by a system sandbox profile. The three programs are copied from the
  packet's commit and removed after each run. The author's graph is in the
  reviewer account only for the paired run, after the blind assessment is
  frozen, and is removed before stage three is given.
- **Second readings.** Every `selector-<name>.py` saved at stage one gets
  its own blind result, given as `blind-result-<name>/`.
- **Python.** Reviewer and coordinator use the same Python 3.12.8 with
  python-chess 1.11.1.
- **Clarifications.** The only answer is: "No clarification is available;
  record the uncertainty as a finding."

The driver stops and starts nothing further when:

- stage one leaves no `selector.py`;
- the blind walk is incomplete;
- the reviewer saved `selector-corrected.py` at stage two: its separate
  result is run and recorded, and the coordinator decides what is compared;
- the paired comparison wrote no result, or did not complete;
- a stage does not end normally after four attempts.

## Rehearsal of the coordinator's steps

`run_checker.sh` and `run_compare.sh` were run once on Gemini's frozen
quarter-board selector with the quarter-board graph, through the same
account, sandbox profile and copy steps. No Grok request was involved.

| Check | Rehearsal | Gemini's record |
| --- | ---: | ---: |
| Starts, all mating | 175,168 | 175,168 |
| Longest line | 36 | 36 |
| Mean | 24.908864633 | 24.908864633 |
| Paired states | 288,928 | 288,928 |
| Differences | 0 | 0 |
| Board/move pairs with equal rules | 508,056 | 508,056 |

The checker took 45 seconds and the two comparisons 59 seconds. A connection
attempt under the network profile was refused; without the profile it
succeeded. The rehearsal folder was removed from the reviewer account
before the isolation check.
[Blind run](evidence/grok-krk-half-shared-2026-12-02/preflight/rehearsal/blind/run.txt) ·
[Paired run](evidence/grok-krk-half-shared-2026-12-02/preflight/rehearsal/paired/run.txt)

## State of the reviewer account

Checked on 2 December at 07:08 UTC, after the rehearsal was removed.
[Check](evidence/grok-krk-half-shared-2026-12-02/preflight/pre-run-check.txt)

- No Grok session, memory or trace. No reviewer file in the shared temp
  folders. The earlier review folders are empty.
- The content scan for method terms and program names finds nothing.
- Grok is signed in. The first call renewed an expired token.

The check is repeated immediately before the launch.

## Points for the review

1. **Network of Grok's own commands.** On macOS Grok's sandbox does not
   block the network for the commands Grok runs; its documentation says that
   block exists on Linux only. Web search, fetch and X-search are off. As in
   the earlier Grok gate reviews, the coordinator reads every path and web
   address in the run stream after each stage and records them. The project
   is public, so this audit is what the isolation rests on for that channel.
2. **Same session for stage four.** The procedure allows a later session
   that receives only the frozen artifacts. This run keeps the one session,
   so Grok has its own reading at hand without a new upload.
3. **Corrected selector.** The driver stops for a decision. The request for
   stage three speaks of the frozen `selector.py` only.
4. **Plan of play.** The request for stage four says that only
   "Explanations" is new to the reviewer. The method document in the archive
   also has "Plan of play", which the first three stages did not include.
   For half-board it is two lines: build a half cage, shrink it until mate.
   The packet is unchanged.
5. **Time and tokens.** Every stage's wall time and the token counts from
   the run stream are recorded, as for Gemini's quarter-board review.

## After the launch

The coordinator stays with the run through all four stages, checks every
finding of Grok itself before reporting it, and records the review under
`decisions/` with this evidence folder. Every proposed change to the playing
instructions goes to Daniel for decision; none is adopted by the coordinator.
