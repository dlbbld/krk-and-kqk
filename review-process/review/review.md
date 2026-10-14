# Review of the shared-checker and module-maintenance handoff

Reviewed commit: **cf5e593** on `further-grinding`.
Runtime source identity: **4034ef255d2957b4**, rebuilt from that commit; Rust
and Python identities agree.
Reviewer: Claude Code. Date: 2026-10-14.
Scope: `60096f1`, `68585e7`, `a0796dd` and Codex's completion `cf5e593`, with
its reply in `review-process/feedback/`. Codex's earlier restructuring review is
kept unchanged below; its findings are closed and their lasting content is in
`decisions/restructure-2026-10-14.md`.

## Verdict

The current methods are sound and Codex's completion is accurate where it
measures the current build: every figure it reports reproduces. The module
grouping, the library extraction and the restored task notes are correct.

The historical-checker work is not finished. Two pins name the wrong build or
a build that never existed, the C1 counterexample is not a phase-one position,
and a systematic sweep finds more unpinned checkers of the class `60096f1`
identified. None of this changes a playing rule or a measured bound of the
current methods; it changes what the records say can be reproduced, and how.

| | finding | severity |
| --- | --- | --- |
| D1 | `review07_check.py` is pinned to release 0.2.0, but models `296768064c0f1e99` | P1 |
| D2 | the two new quarter-board pins name builds that were never committed | P1 |
| D3 | the C1 witness Kh8/Qe4 v Kc3 is a phase-three start; the conclusion holds | P2 |
| D4 | more unpinned historical checkers fail or silently mis-run on today's build | P2 |
| D5 | "verification does not overwrite evidence" holds for one checker only | P3 |
| D6 | stale counts and labels in the implementation guide, PROJECT_DNA and README | P3 |
| D7 | the prune dropped one supporting fact for the Z1 task | P3 |

## D1 — P1: the review07 pin names the wrong build

Location: `tools/checks/review07_check.py:1–33`; `docs/implementation.md:189`;
`decisions/restructure-2026-10-14.md`, "Resolved at cbd8350".

The pin added at `cbd8350` requires `846b6a64774e8692` (release 0.2.0) and the
docstring says the file matched 173,468 states and 475,296 choices there. The
file's content is the model from `3660e4f`, the F4 adoption of 2026-10-10, four
days after 0.2.0:

- `git show 3660e4f:review/review07_check.py` with CRLF line endings hashes to
  `608a229d…`, exactly the "independent instruction model" SHA-256 that
  `decisions/kqk-f4-adoption.md` records for source `296768064c0f1e99`.
  `decisions/evidence/kqk-k2-phase-entry-results.json` records the same model
  hash with the same source.
- I built both historical revisions in separate worktrees (`3660e4f` reports
  `296768064c0f1e99`, tag `0.2.0` reports `846b6a64774e8692`) and ran today's
  `review07_check.py` against each with only its guard removed (the scratch
  `3660e4f` worktree also received a copy of the method document at its new
  `docs/methods/` path, which the script reads for its example checks):

| build | result |
| --- | --- |
| `296768064c0f1e99` (`3660e4f`) | **passes**: 171,108 states and 474,760 White choices agree, including every next phase; Z1, F2, F4 and all document examples pass |
| `846b6a64774e8692` (tag `0.2.0`) | **fails on the first state**: `assert phase==initial(k,q,b)` |

So the guard refuses the one build the file models and admits one it cannot
model. The 0.2.0 measurement is reproduced by the tag's own
`review/review07_check.py` (a different file, `65c73423…` with LF endings),
not by this one.

Requested correction: pin `296768064c0f1e99`; name the commits that carry it
(`3660e4f` through `ce03656`, seven commits) and the measured scope (171,108 /
474,760); correct the docstring, the restructure record's "the build it actually
matched" sentence, and the implementation guide's "historical model of the
release 0.2.0 rules". That guide paragraph cites the model at source
`0c7796e35a1a488f` (see D2), so describe it as the version of
`review07_check.py` current at that update. Note also that `kqk_model.expected`
is this 2967 model; the current check is valid only because `proposal_model`
overrides phase two, which is worth one sentence in `kqk_model`'s docstring.

## D2 — P1: the new quarter-board pins cannot be satisfied

Location: `tools/checks/krk_quarter_open_cage_task_check.py`,
`krk_quarter_five_reduction_rules_check.py`; the two records' reproduction
sections; `decisions/checker-and-module-maintenance.md`.

I recomputed the source identity (`method_tools.source_digest`'s FNV-1a over
each commit's own `SOURCE_FILES`) for every commit in the repository: 36
distinct identities. Neither `79daf9b7af4e5813` nor `ed05c9b06ff01c97` is among
them. Both first appear in `3a06eab` ("Simplify quarter-board phases and adopt
non-crossing minimum shrink"), which squashed several adoption stages; built,
`3a06eab` reports `2fc49d89230d477f` and its parent `8e6d1f7` reports
`b7a958e86f1a9c91`. The measured builds were intermediate working trees.

Consequences:

- The guards are correct to refuse today's build but can never pass. Their
  message, "Reproduce the revision recorded in decisions/…", points to a
  revision the records do not and cannot name; the records' "Use the matching
  historical source and checker from Git history" cannot be followed, and the
  "Original validation commands, from that historical checkout's repository
  root" describe a checkout that does not exist.
- `krk_quarter_smallest_shrink_check.py` and
  `krk_quarter_noncrossing_shrink_check.py` read
  `target/quarter-five-reduction-rules/graph.tsv`, which only the now-refusing
  checker exported. They now fail with a bare `FileNotFoundError`. Both records
  name `ed05c9b06ff01c97` as their baseline, so they were already unreproducible;
  the failure should say so.

This is not confined to these two. Of the identities cited in `decisions/` and
the implementation guide, 23 match no commit. Nine are deliberately patched
research variants (`25bec6ef…`, `370da11d…`, `3c2a1aec…`, `646b0760…`,
`85090ea2…`, `a176ba89…`, `b80582b7…`, `bb800eee…`, `fc16ec4e…`), which is
expected. Fourteen name production or baseline builds that were never
committed: `0c7796e3…`, `22e6b808…`, `242cf4d4…`, `259351db…`, `2b376efd…`,
`2e054edc…` (stated as having local edits), `3edcd7af…`, `4d9db532…`,
`5c6e77a8…` (the R5 adoption), `70851342…`, `773e1802…` (the half-board
optional-optimization adoption), `c8f7fee9…`, plus the two above.

Requested correction: in the two records and guards, state that the measured
build was never committed, that the evidence file is the only record, and that
`3a06eab` is the nearest committed state, not the measured one. Give the two
downstream checkers the same scoped refusal. Record the general limit once,
for example in `AGENTS.md` beside the hash policy: a pinned identity is
reproducible from Git only if a commit carries it.

For Daniel, not for Codex to decide: whether to adopt a standing practice of
committing the exact measured tree before recording a measurement. Without it,
"reproduce from Git history" stays unavailable for most adoptions.

A related caveat for reproducers: recorded `checker_sha256` values hash raw
bytes, and the repository has no `.gitattributes`, so a file recorded from a
Windows CRLF checkout hashes differently on Linux (`608a229d…` versus
`3a2dbfb0…` above). Records could say which form they hashed.

## D3 — P2: the C1 witness is not a phase-one position

Location: `review-process/feedback/feedback.md`, "Restored task notes";
`decisions/checker-and-module-maintenance.md`, "Task-note reconciliation";
`TASKS.md`, "Checker maintenance".

With White Kh8/Qe4 against Kc3 there is already a valid cage (queen e4, size
4 × 3 = 12, the queen not attacked). The position is reachable root node
143198 of today's graph, starting in phase three (`ReachFinalCage`); C1 never
applies there. C2 and C3 leave the queen on an edge or in a corner, so C1
cannot meet it later either.

The conclusion is right, and an exhaustive check shows exactly where. I took
every one of the 193,772 reachable states of today's KQK graph, built a second
copy of `kqk_model` with the safety clause removed from `cage()` and from
`expected()`'s explicit queen filter, and compared the selected rule and its
permitted moves:

| rule | states whose rule or move set changes without the safety clause |
| --- | ---: |
| C1 | 23,704 of 73,716 |
| C2 | 136 of 168 (C1 would apply instead) |
| C3 | 208 of 328 (C1 would apply instead) |
| K1, K2, K3, F1, F2, F3, F4, T1, T2, T3, M1, Z1 | 0 in every rule |

A correct witness is White Ka1/Qb1 against Ka4, a C1 state: Qb3 builds a
rectangle of size five with our king outside, but allows Kxb3.

Requested correction: replace the witness in the record and in `TASKS.md`. The
task "Assess queen-safety filter redundancy" can be answered now: the clause is
necessary in phase one and has no effect on any permitted move in phases two to
five. Whether to say so in the explanations is a presentation decision; the
measurement belongs in a record with its checker under `tools/checks/`. The
script used is reproduced at the end of this review.

## D4 — P2: more unpinned checkers of the class `60096f1` identified

`60096f1` concluded that an unpinned checker had been wrongly classified as
current and fixed the two it had run. I ran every driver in `tools/checks/`
against today's build, in an isolated worktree so that no evidence in this
checkout was touched, rerunning order-dependent ones after their prerequisites:

| checker | record's source | today |
| --- | --- | --- |
| `kqk-k2-phase-entry-check.py` | `296768064c0f1e99`, recorded in its own results | fails: `AssertionError` at state 15, the same mismatch review07 showed |
| `kqk_near_corner_trigger.py` | `c8f7fee9…` | fails: `AssertionError` |
| `kqk_fastest_examples.py` | `c8f7fee9…` | fails: `AssertionError` |
| `kqk_explain_fastest_games.py` | `c8f7fee9…` | fails: `KeyError: 'K'` (retired L/H labels) |
| `krk_half_target_check.py` | `2e054edc…` with local edits | fails: patches source text `king_between` that no longer exists |
| `krk_quarter_noncrossing_runtime_check.py` | `ed05c9b0…` baseline | fails: patches `rook_shrinks(...)` text that no longer exists |
| `kqk_select_longest_examples.py` | `c8f7fee9…` | **runs and overwrites** `decisions/evidence/kqk-longest-examples/` with different content: maximum starts 48 → 64, symmetry classes 6 → 8, path states 520 → 984, stamped with today's source |
| `kqk_diagonal_follow_stats.py` | `1931ae7` | refuses through a bare identity `assert`, with no message |

The `kqk_select_longest_examples.py` row is the most important: a historical
record's evidence can be replaced by a run that looks successful. Requested correction: give each of
these a scoped refusal like the others, naming the commit where one exists
(D1, D2), and keep `kqk_select_longest_examples.py` from writing into
`decisions/evidence/` unless the build matches. Do not regenerate the recorded
evidence.

These pass against today's build, reproducing their evidence except for identity
stamps and one platform label: `kqk_current_rule_check.py`,
`krk_half_optional_optimization_check.py`, `krk_half_wait_edge_adoption_check.py`,
`krk_quarter_king_distance_check.py`, `krk_quarter_noncrossing_adoption_check.py`,
`krk_quarter_r5_adoption_check.py`, `krk_quarter_r5_equal_targets_check.py`,
`krk_quarter_rook_route_distance_check.py`, and, once the noncrossing adoption
graph they read exists, `krk_quarter_king_distance_fallback_check.py`,
`krk_quarter_manhattan_distance_check.py`, `krk_quarter_manhattan_fallback_check.py`,
`krk_quarter_minimum_manhattan_check.py` and
`krk_quarter_minimum_manhattan_equivalence.py`. That ordering dependency is
undocumented in the scripts themselves; one line in each would help.

## D5 — P3: the no-overwrite statement covers one checker

`decisions/checker-and-module-maintenance.md` says "Verification does not
silently overwrite an old evidence file with new identities." That is now true
of `kqk_current_rule_check.py`. The other current checkers that record results
still write into `decisions/evidence/` by default: in my run,
`krk_half_optional_optimization_check.py`, `krk_quarter_king_distance_check.py`,
`krk_quarter_noncrossing_adoption_check.py`, `krk_quarter_r5_adoption_check.py`,
`krk_quarter_r5_equal_targets_check.py` and
`krk_quarter_rook_route_distance_check.py`, and the five dependent quarter-board
research checkers listed in D4, rewrote their evidence files. Their
measurements reproduce, so only identity stamps changed, but running them
dirties the record.
Either scope the sentence to the one checker or give the others the same
`target/` default and `--output` option.

## D6 — P3: stale statements

- `docs/implementation.md:171` says the identity covers "the twelve runtime
  files listed in `lib.rs`"; there are sixteen. `decisions/provisional-verification.md`
  correctly says twelve for its own date.
- `PROJECT_DNA.md`: the new "Source organisation" paragraph sits under
  `## Purpose`, before the purpose statement. It reads as part of the purpose;
  give it its own heading.
- `README.md:28–39`: the source table's columns are misaligned after the rename,
  "remembered axis/Q1 sequence" predates the Q1/Q2 split, and "the review
  records" should be "the decision records" since the restructure.

## D7 — P3: a supporting fact lost in the prune

The removed note for Z1 recorded that 64 reachable non-mating states have corner
opposition and the method plays past a mate in one. Today's graph still has
**64** such states outside Z1, and a mate in one exists in every one. The
remaining task ("Explain why Z1 is a startup check") is the place for it.

## Independently verified

All on Linux, at `cf5e593`, from a clean release build.

- `tests/evidence_harness.py` exits 0: **61 Rust tests**, **29 Python tests**
  (9 + 2 + 12 + 6), all four complete-graph checks and **1,600** replays.
- Audits reproduce 47 / 31 / 36 / 32 with zero failing starts and means
  21.982188528 / 16.770574534 / 24.956658750 / 14.722672793.
  `cargo fmt --check` and `cargo clippy --all-targets -D warnings` are clean.
- `kqk_current_rule_check.py` passes; all eleven non-identity fields of its
  fresh result equal the preserved adoption record.
- `kqk_model.py`: all seventeen model functions and `adjacent_wall` are
  byte-for-byte copies of `review07_check.py` and
  `kqk_knight_adjacent_finish_check.py` respectively.
- `runtime_tools` did lack `import os`; the six new tests pass.
- `SOURCE_FILES` holds the same sixteen paths in the same order in `src/lib.rs`
  and `tools/method_tools.py`, and they are exactly the files under `src/`.
- The complete 13-move game replays through today's controller graph as C1,
  K1, F3 × 6, T2 × 3, T1, M1 to legal checkmate, as `TASKS.md` states.
- The task prune: every removed open item is either completed or superseded by
  the 12 October K1–K3 adoption, apart from D7. Codex was right to retire the
  C1 wording item: the cage definition now carries the unambiguous clause.
- `python tools/doc_gates.py` passes over 59 governing documents.
- CHANGELOG's Unreleased entry describes the API paths correctly.

## Publication gate

Daniel asked for a clean status and then a release. The findings above are
fixable as development work. A release is a separate matter: the gate requires,
for the exact candidate, two independent AI reviews of the written instructions
and recorded human practice. Neither exists for this version, and this review
is not one; it is a technical review by an assistant that has worked on the
code. Status remains **NOT READY FOR FURTHER PUBLICATION**.

## Script used for D3

Run from the repository root with python-chess, after
`target/release/kqk_daniel graph > graph.tsv`:
`python safety_rules.py graph.tsv tools/checks`.

```python
"""Per rule: which permitted move sets change if queen safety is dropped?

Builds a second copy of kqk_model with the safety clause removed from cage()
and from expected()'s explicit queen filter, then compares (rule, moves) at
every reachable state of the exported controller graph.
"""
from collections import Counter, defaultdict
import re
import sys
import types

import chess

checks = sys.argv[2]
sys.path.insert(0, checks)
import kqk_model as safe

source = open(f'{checks}/kqk_model.py', encoding='utf-8').read()
patched = source.replace("    if kingdist(q,b)==1 and kingdist(q,k)!=1:return None\n", "")
patched = patched.replace("\n            and (kingdist(m.to_square,b)!=1 or kingdist(m.to_square,k)==1)]", "]")
assert patched.count('kingdist(q,b)==1') == 0 and 'kingdist(m.to_square,b)!=1 or' not in patched
loose = types.ModuleType('kqk_model_loose')
exec(compile(patched, 'kqk_model_loose', 'exec'), loose.__dict__)

aliases = {'ReachKnightDistance': 'PrepareEntry', 'ContinuePreparation': 'PrepareRepeat'}
nodes = []
for row in open(sys.argv[1], encoding='utf-8'):
    f = row.rstrip('\n').split('\t')
    if f[0] == 'node':
        b = chess.Board(f[5])
        phase = re.search(r'phase: (\w+)', f[6]).group(1)
        nodes.append((b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False), aliases.get(phase, phase)))

_, s_scope = safe.proposal_model()
_, l_scope = loose.proposal_model()
changed, total = defaultdict(list), Counter()
for i, (k, q, b, phase) in enumerate(nodes):
    sl, sm = s_scope['moves_at'](k, q, b, phase)
    ll, lm = l_scope['moves_at'](k, q, b, phase)
    total[sl] += 1
    if sl != ll or set(sm) != set(lm):
        changed[sl].append((chess.square_name(k), chess.square_name(q), chess.square_name(b), phase,
                            sl, sorted(sm), ll, sorted(set(lm) - set(sm))))
for label in sorted(total):
    rows = changed.get(label, [])
    print(f'{label}: {len(rows)} of {total[label]} states change without the safety clause')
    for r in rows[:2]:
        print('   ', r)
```

No method, production code, task list or evidence was edited for this review.
Only this report is published through the agreed review exchange, following
Daniel's standing instruction to push reviews.

---

## Earlier review


# Review of the repository restructuring

Reviewed commit: **ba540e1** on `further-grinding`.
Runtime source identity: **d71f789e195bdc0a**.
Reviewer: Codex. Date: 2026-10-14.
Feedback follow-up reviewed at **cbd8350**, with the same runtime identity;
see the follow-up assessment at the end.

## Verdict

The new layout follows Daniel's agreed direction. I found no regression in the
playing methods or loss of the retained historical evidence. Two supporting
tooling defects need correction: the manifest cannot be reproduced by its
documented command, and the new exchange-dependency gate misses ordinary ways
to express a dependency. Neither finding changes the measured mating bounds.

Deferring shared-library extraction is reasonable for this cleanup. The moved
checkers can be refactored separately, without expanding the scope of this move.

## R1 — P2: the manifest's reproduction instructions select the wrong tool version

Location: `decisions/evidence/restructure-2026-10-14-manifest.md:3`;
`tools/restructure_manifest.py:118–122`.

The saved manifest instructs the reader to check out `1015522` and run:

```text
python tools/restructure_manifest.py --folder review --expect 191/144
```

That revision contains an earlier classifier. Executing the stated command on
Linux produces **190 retained / 145 to go**, and reports drift. On Windows it
produces **107 / 228**: Markdown dependency candidates are converted with
`str(Path(...))`, producing backslashes, while the tracked-file set uses Git's
forward slashes. The comparisons consequently lose dependency edges.

I separately applied the **ba540e1 classifier to the 1015522 input tree** on
Linux. It produces **191 / 144**, and its 191 retained paths match the saved
manifest exactly. This confirms the selection; the documented reproducer is
the defect.

Requested correction: identify the classifier revision separately from the
input-tree revision and supply a command that actually runs that combination.
Normalize dependency paths to Git's separator convention, including on Windows.
Keep the original manifest as historical evidence; place the corrected
reproduction instructions in the permanent record if preserving it byte for
byte is the policy. Verify both platforms, or clearly restrict the tool's
supported platform rather than claiming an unrestricted command.

## R2 — P2: the exchange-dependency gate has false negatives

Location: `tools/doc_gates.py:34`, `:66–81`, `:102`;
`AGENTS.md`'s claim that the gate fails on any path naming an exchange file.

I called `check_exchange_dependencies()` with three small Python files. The
first dependency is detected; the equivalent next two are accepted:

```python
ROOT / "review-process/review/probe.md"             # detected
ROOT / "review-process" / "review" / "probe.md"    # missed
Path(r"review-process\review\probe.md")            # missed
```

Also, `searched_files()` does not include `src/` or root build configuration
such as `Cargo.toml`. A source or configuration dependency can therefore evade
the check regardless of how it is written.

Requested correction: cover the relevant source/configuration files and the
common path forms used by the project. Add negative-control checks for literal,
joined and Windows paths. If the gate intentionally checks only a limited
syntax, its description and the standing policy must state that limitation.
The rename tripwire remains useful but cannot substitute for this check: a
stale path fails only when execution reaches it.

I did not find an active dependency on the exchange folders in the current
tree. This finding concerns the new gate's claimed enforcement, not a currently
broken method or a demonstrated missing retained artifact.

## R3 — follow-up: the disclosed historical checker still presents itself as current

Location: `tools/checks/review07_check.py`; historical references in
`docs/implementation.md`.

Confirmed the disclosed failure against the current build. It exports source
`d71f789e195bdc0a`, with 193,772 states, then asserts at state 15:

```text
(0, 1, 30, 'ReachKnightDistance')
{'b1d3', 'b1f1', 'b1b3'} versus {'b1f1'}
```

This is pre-existing and not a restructuring regression. Its introductory
description still calls it a current-rule check, and it has no build guard.
Retain the historical model where needed, but label/pin its scope and direct
current validation to the appropriate current checker. The implementation
guide's citation is within historical discussion; do not describe that entire
section as a claim about today's method.

## R4 — wording: a move does not itself invalidate a content hash

Location: `AGENTS.md:70–71`; `decisions/restructure-2026-10-14.md:94–100`.

The statement that a checker hashing itself cannot be moved is too strong.
Moving byte-identical content preserves its SHA-256. Editing root calculations,
input paths or output paths changes the bytes and therefore the hash.

Preserving the original evidence rather than restamping it was correct. Explain
the distinction precisely: historical records retain the identity of the
original checker and build; a changed checker has a new identity. Git history
can supply the original checker for historical reproduction. Hashes do not
prohibit future relocation or library extraction.

## Independently verified

- The Rust implementation changes from `f2005dc` to the reviewed commit only
  update the method-document paths in source comments; the playing logic is
  unchanged.
- Fresh WSL release builds and all **18 half-board/quarter-board rule tests**
  pass. This is Linux/WSL validation, not native Windows execution validation.
- Fresh audits reproduce all four bounds, with zero failing starts:

| method | mating starts | maximum White moves | mean longest line |
| --- | ---: | ---: | ---: |
| half-board | 175,168 / 175,168 | 47 | 21.982188528 |
| half-board, optimized | 175,168 / 175,168 | 31 | 16.770574534 |
| quarter-board | 175,168 / 175,168 | 36 | 24.956658750 |
| cage-knight queen | 144,508 / 144,508 | 32 | 14.722672793 |

- The current documentation gate passes over **58 governing documents**.
  R2 describes separately tested false negatives in that gate.
- `docs/methods/` contains the three method documents and 40 example PGNs.
- All **112 retained historical evidence files** match their pre-cleanup Git
  contents byte for byte, including the four renamed H4 evidence files. The
  newly created restructuring manifest is not part of this comparison.
- The latest classifier, applied to the old snapshot on Linux, reproduces the
  saved manifest's complete retained set, not merely its count.

Claude reports a successful full harness run. I did not repeat that entire
harness; the checks above are the independent verification performed here.

No method, production code or historical evidence was edited for this review.
Only this report is being published through the agreed review exchange.

## Feedback follow-up at cbd8350

The fixes address the original reproductions. No production Rust implementation
or build configuration changed. I independently checked:

- All ten new gate tests pass on native Windows, and the gate passes over 58
  governing documents.
- Copying the corrected classifier into the `1015522` input checkout and running
  the documented classification **on native Windows** produces
  `matches --expect 191/144`. The old checkout was restored afterwards.
- The historical checker refuses the current WSL binary with the documented
  source-identity message. Loading its functions through the shared helper's
  AST extraction still succeeds; the new driver guard does not block that use.
- The hash policy now correctly distinguishes moving unchanged bytes from
  editing a checker. Keeping library extraction separate is reasonable for
  scope, although it also improves dependency structure, not merely naming.

Two small follow-ups remain before saying all descriptions are consistent:

### R2a — state the same-line limitation, or support multiline literal joins

The new gate catches the three original probes. It still operates one line at a
time. This ordinary literal join is not detected:

```python
x = (ROOT / "review-process"
     / "review"
     / "probe.md")
```

`AGENTS.md` currently claims coverage for segments joined by `/`, with only
variable assembly mentioned as a limitation. Either add multiline coverage and
a negative control, or state explicitly that literal joins must be on one line
for this gate to detect them. This is a remaining scope mismatch in the gate,
not evidence of a present exchange dependency in production files.

### R3a — update the permanent record's obsolete ending

The final section of `decisions/restructure-2026-10-14.md` still says
`review07_check.py` carries no pin and needs one. That now contradicts the actual
fix and the corrections table above it. Rewrite that paragraph as a description
of the defect found at `ba540e1` and its resolution at `cbd8350`.

The old 173,468-state count describes an older method. There is no requirement
to reproduce that same count for today's changed method; current verification
has its own graph and scope. A new independent current instruction model could
be useful, but is a separate decision, not an unresolved consequence of pinning
this historical checker.

I did not repeat the full harness or four exhaustive audits for these tooling
and documentation fixes. Their production implementation is unchanged, and the
focused checks above are appropriate. This follow-up is published through the
agreed review exchange, following Daniel's standing instruction to push reviews.
