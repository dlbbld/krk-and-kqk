# Plan 02: separate the method, the record and the exchange

Written 14 October 2026 for Daniel, at commit **a95ad18** of `further-grinding`,
and **corrected twice on the same day**: once after ChatGPT's second review, and
once to adopt Daniel's `review-process/` rename. This replaces
[restructure-plan-01.md](restructure-plan-01.md). Nothing in it has been
executed. Every count is reproducible with the commands in
[Checking the figures](#checking-the-figures).

## Corrections after review

ChatGPT reviewed this plan three times, raising eight points in all.
**All eight were verified and all eight were right.** The layout survives; the
execution order changed once, and these specifics were wrong.

| # | the point | verified | what changed |
| --- | --- | --- | --- |
| 1 | Retained checkers *do* write into `review/` | **true** — **25** scripts write there, 22 retained. My detector only matched a literal `review/` inside the call, so it missed `ROOT/'review'/(…)` joins | phase 5 repairs **output** paths too; these writes are what regenerate the cited evidence |
| 5 | Importing a pinned script does not fire its pin | **true** — all 11 pins sit in `main()`; importing `kqk_f4_check` and calling `solve()` on HEAD succeeds | a pin is not inherited; they take build-independent utilities, which phase 5 extracts into a library |
| 8 | …but that does not make every importer unpinned | **true** — **8 of the 21** carry their own pin | every checker is classified individually, per file, in the manifest |
| 6 | The early rename contradicts the harness invariant | **true** | rename and repair are **one commit**; no phase boundary may be red |
| 7 | A wrong-build rejection is not a reproduction | **true** | three distinct verification classes, below |
| 2 | "`current-verification/` is unreferenced" is wrong | **true** — `provisional-verification.md:10` links to `current-verification.md`, which links to 11 files in that directory | it is a **declared cut** with an extraction action, not an orphan |
| 3 | A literal `review/` grep would reject the protocol itself | **true** — `AGENTS.md` must name the exchange folder to describe it | the rule forbids permanent **dependencies** on files inside it, not the folder's name |
| 4 | Historical checkers need historical targets | **true** — **11** scripts assert a past source identity, and `kqk_f4_check.py:75` *exits* unless the build is `c9bda8d47ee924c4` ("check out research commit 1931ae7") | phase 5's criterion is per-checker and preserves the pins |

Both smaller points are confirmed too: **R15-2 is fixed** —
`docs/krk-half-board-method.md:39` defines Opposition in "The words", for both
axes — and the manifest must be published with a per-file reason before anything
is deleted.

Point 2 matters most, because it exposed a bug in my own closure rather than a
detail: **I never followed record-to-record links.** Fixing that changed the
answer twice, and the second answer is the interesting one.

## Why counting references cannot decide this

Three relations, three different answers over the same 335 files:

| relation | retain | delete | why it is wrong, or right |
| --- | ---: | ---: | --- |
| "the filename is mentioned anywhere" (plan 01) | 301 | 33 | `review/README.md` names files by design, so almost everything looks load-bearing |
| hard dependencies, data and code only (plan 02, first version) | 177 | 157 | **bug**: never followed record-to-record links, so whole families looked orphaned |
| hard dependencies, links followed | 305 | 30 | correct but useless: `review08.md` links back to `review/README.md`, which reaches everything |
| **hard dependencies, with a declared cut set** | **188** | **147** | the only relation that answers the question |

The link graph inside `review/` is strongly connected — through the index, and
through backward "preceding report" links. **No closure can produce a clean-up on
its own.** What produces it is an explicit, reviewable decision about which edges
to *sever*, and that is what the manifest must record. This is ChatGPT's point 2
generalised: the manifest must distinguish a retained dependency from a link
deliberately removed.

### The cut set, declared

Eleven edges are cut. Each is a decision with an action, not a measurement:

| cut | edges | reason and action |
| --- | ---: | --- |
| **A** links into `review/README.md` | 1 | The index is replaced by the protocol in `AGENTS.md`. It names 90 of 335 files and is the reason every naive closure explodes. |
| **B** links into review artifacts | 9 | Reviews are throwaway. Prose citing a review is **reworded**, not preserved. Two exceptions are retained as code: `review07_check.py` and `review12_check.py`. One as a record: `review08-h4-response.md`. |
| **C** `provisional-verification.md:10` → `current-verification.md` | 1 | The 4 October report is explicitly superseded. **Extract any needed historical summary into `provisional-verification.md` first, then remove the backward link**, then the 18-file family goes. |

With those eleven edges cut, the closure from 40 retained seeds gives — and
these figures stay **provisional until the per-file manifest of phase 1 exists**,
per ChatGPT, because a count cannot show that a selection is right:

| | files |
| --- | ---: |
| tracked in `review/`, recursively | **335** |
| seeds cited from outside | 43 — of which 40 retained, 3 cut |
| **retain** | **188** (44 records, 39 scripts, 105 evidence) |
| **delete** | **147** |

The 3 cut seeds are `review08.md` and `review10.md`, cited by two open
`TASKS.md` items, and `review10_check.py`. The action is to restate each finding
in `TASKS.md` and drop the link.

Only **three** `reviewNN*` files survive, each for a stated reason:
`review12_check.py` (loaded as the reference model by four retained quarter-board
checkers), `review07_check.py` (cited by `docs/implementation.md` and three
retained records) and `review08-h4-response.md` (misfiled: it is the record
behind the KQK 32 in the README table).

Deletions by directory: 119 at top level, plus `current-verification` (17),
`review06-verification` (5), `provisional-verification` (4),
`one-strip-experiment` (2). Both restructure plans are in the delete set, as they
should be.

## The rules this plan implements

1. **A review is throwaway**, and deletion is a *consequence* of extraction, not
   a step that can be taken first.
2. **Nothing outside the exchange folder may depend on a file inside it.**
3. **One folder holds only the three method documents.**
4. **Permanent results live in their own folder**, with their evidence.
5. **The exchange is two owned folders in the repository** — `review/` and
   `feedback/` — not GitHub issues, and no bundle file.

## Target layout

Adopting Daniel's rename and ChatGPT's two ratified folder choices:

```
docs/
  methods/                       ← rule 3: the three instruction documents, nothing else
    krk-half-board-method.md
    krk-quarter-board-method.md
    kqk-cage-knight-method.md
    examples/                    ← the 40 half-board example PGNs the tool checks
  implementation.md
  authorship-and-publication.md
decisions/                       ← rule 4: 43 records
  evidence/                      ← the 105 PGN/JSON/log files they cite
publication-readiness.md         ← the gate, at top level beside RELEASING.md
tools/
  checks/                        ← the 39 retained checkers, as a package
review-process/                  ← rule 5: the exchange only, depended on by nobody
  review/                        ← the reviewer writes here, and clears only this
  feedback/                      ← the implementer replies here, and clears only this
```

`review/`, `exchange/` and `tools/make_exchange.py` disappear. One `decisions/`
folder, not adopted/rejected — each record states its own status in its first
lines, and a second folder would add a filing decision to every future round.
Evidence in a subfolder, so `ls decisions/` shows 43 readable records rather
than 148 files.

### Why the rename is more than cosmetic

**The rename is a runtime tripwire, and it is the best idea in this plan.**

25 scripts write into `review/` — `(ROOT/'review/krk-quarter-r5-adoption-results.json').write_text(…)`
and 40 similar lines. Once `review/` does not exist, every one of them raises
`FileNotFoundError` on its first write instead of silently repopulating a folder
that is supposed to be disposable. Verified: **no script creates a `review/`
path with `parents=True`**, so nothing can mask the trap. The only two that
`mkdir` under it — `kqk_fastest_examples.py:101` and
`kqk_select_longest_examples.py:139` — use a plain `mkdir(exist_ok=True)`, which
raises just the same. Stale *reads* fail identically.

Three consequences, the third of which corrects an outright contradiction in
the first version of this plan:

1. **The tripwire finds stale paths when execution reaches them.** It is not a
   dependency check and does not replace one: a path never executed stays
   broken and silent. The grep in phase 2 is what finds those.
2. **It does not do the repair.** 40 input paths and 25 output destinations
   still have to be rewritten by hand. The rename converts silent breakage into
   loud breakage, which is worth a great deal, and nothing more.
3. **The rename and the repair are one commit, not two.** An earlier version of
   this plan put the rename early *and* claimed the harness passes at every
   phase boundary. Those contradict: removing `review/` before repairing the
   paths deliberately breaks the intermediate state. The invariant wins, because
   a broken committed state cannot be verified against anything. So the tripwire
   is a **development tool inside the phase** — rename locally, let the failures
   enumerate the work, repair until green, commit once — and never a committed
   intermediate. No phase boundary in this plan is allowed to be red.

### The exchange, decided

**Daniel's decision, 14 October: one current review folder, one current feedback
folder, no numbering and no bundle.** Each assistant clears only its own folder,
and only once the other side has been processed and anything lasting extracted.

The reason it is the right call: the complaint being fixed here is accumulation,
and two owned folders *cannot* accumulate — there is no NN to increment and no
backlog to purge later. The ownership rule removes the only real conflict risk
when two assistants write to one repository. Numbering would buy an audit trail
of past rounds, which is precisely what 147 deletions exist to remove.

A round's folder carries its own checker and evidence — review15 arrived with
`review15_check.py` — so closing a round is `rm -rf` on one folder.

**One collision to clear first:** a `review-process/` folder already exists with
5 files (`README.md`, `q1_edge_line_check.py`, three review responses). All 5 are
already slated for deletion, but they must go **before** the rename, or git will
merge the old contents into the new exchange folder.

## The rule-2 check

Per ChatGPT's point 3, the rule is about dependencies, not about the word. The
check must reject a link or path to a *specific file* inside the exchange folder,
while allowing `AGENTS.md` to describe the folder and its naming scheme:

```bash
# fails on a dependency; passes on prose naming the folder or its NN scheme
grep -rnE 'review-process/[A-Za-z0-9._-]+' \
  README.md AGENTS.md CLAUDE.md PROJECT_DNA.md TASKS.md RELEASING.md \
  CHANGELOG.md publication-readiness.md docs/ decisions/ tools/ tests/ \
  | grep -vE 'review-process/(review|answer)-NN'
```

Plan 01's test, `grep -r "review[0-9]" --include='*.md'`, catches **18**
references and is blind to **70**: 67 markdown references whose path carries no
digit — every citation of a record such as `review/kqk-cage-size.md` — and 3 in
the `tests/` fixtures, which the `*.md` filter excludes outright.

`tools/doc_gates.py` must be extended too. It resolves relative links in **5**
documents (`README.md`, `docs/implementation.md`, the three methods) and checks
nothing else. It must cover the document set above, and the grep should run
inside it so the rule is enforced in CI rather than asserted in a plan.

### The live references rule 2 forbids

| citation | where | action |
| --- | --- | --- |
| `review/review08-h4-response.md` | `README.md:93` | move to `decisions/`, rename, repoint |
| `review/review08.md` | `TASKS.md:210` | restate the open finding inline; drop the link |
| `review/review10.md#r10-5-smaller-items` | `TASKS.md:258` | restate; drop |
| `review/review07_check.py` | `docs/implementation.md:188` | move to `tools/checks/`, repoint |
| `review/provisional-verification.md` | `tests/guard-manifest.txt`, `tests/last-run.txt`, `tests/case-inventory.txt` | repoint to `decisions/` |
| 7 prose mentions of `reviewNN` | `TASKS.md` | reword; they are history, not links |
| `review/review15*`, `review/publication-readiness.md` | `exchange/` | none: `exchange/` is deleted |

## The checkers: a utility library, and eleven guards

`kqk_f4_check.py` is imported by **21** of the checkers, KQK *and* quarter-board
alike. It is the shared solver, despite being named after one KQK experiment.

| | scripts |
| --- | ---: |
| tracked `review/*.py` | 62 |
| import a utility from a pinned script, **unpinned themselves** | 21 |
| derive a path from `__file__` / `parents[]` | 56 |
| hard-code a `review/…` **input** path | 40 |
| **write into `review/`** | **25** |
| import a sibling review module | 27 |
| load another script by path (`model_path`, `spec_from_file`) | 18 |
| invoke `target/release` binaries | 28 |
| **assert a historical source identity** | **11** |

`kqk_f4_check.py:75` raises `SystemExit` unless the build digest is
`c9bda8d47ee924c4`, directing you to research commit `1931ae7`;
`kqk_adjacent_cage_check.py:31` asserts `296768064c0f1e99` with "Research
baseline has changed." Four more assert `296768064c0f1e99`, and
`kqk_corner_finish_check.py`, `kqk_diagonal_follow_check.py` and
`krk_quarter_phase_zero_connection_check.py` each pin their own.

**But a pin only fires on direct execution.** All eleven sit inside `main()`,
guarded by `if __name__ == '__main__'`; module scope holds nothing but imports
and function definitions. Importing `kqk_f4_check` and calling `solve()`
succeeds on HEAD — verified. So a pin is **not inherited**, and current checkers
such as `krk_quarter_r5_adoption_check.py` must run normally.

But not inheriting a pin does not make an importer unpinned: **8 of the 21 carry
their own** (`kqk_adjacent_cage_check`, `…_corner_prep_check`,
`…_corner_task_check`, `kqk_adjacent_k1_check`, `kqk_diagonal_follow_check`,
`kqk_knight_adjacent_finish_check`, `kqk_one_shrink_check`,
`kqk_three_rule_preparation_check`), and 13 do not. **Each checker is classified
on its own pin, never on what it imports** — the manifest does this per file.
Two earlier claims of mine were wrong in opposite directions: that all 21
inherited the pin, and then that all 21 were unpinned.

What they import is small and build-independent: `solve` (21),
`instruction_model` (10), `linux_path` / `run_binary` (6) and `adjacent_wall`
(3). `solve(edges, bad, active, weights)` is a longest-path utility over an
exported graph and knows nothing about any build. **So phase 5 extracts those
five functions into a library module and the importers stop depending on review
scripts at all** — the "shared hub" is a utility file, not a research artifact.

Three verification classes, kept distinct, which is ChatGPT's point 3:

| class | applies to | what passing means |
| --- | --- | --- |
| **guard verified** | the 11 pinned, run directly on HEAD | it *refuses* the wrong build, message intact. The refusal **is** the pass. |
| **paths verified** | all 39 moved checkers | imports resolve, every input path it reads exists, every output destination is writable — testable without reproducing anything |
| **experiment reproduced** | the unpinned only | run against HEAD, figure compared with the record's |

A wrong-build rejection proves only the guard. It says nothing about whether the
relocated input and output paths work, so **paths verified** is checked
separately for every moved script, pinned or not. Reproducing a pinned
experiment means checking out its research commit, which is not part of this
restructure. Relaxing a pin to make a checker "pass" would destroy the only
thing that makes these records falsifiable; any checker that cannot be verified
in one of the three classes is recorded as such in the manifest rather than
quietly moved.

## The review protocol, as it would be written into AGENTS.md

> `review-process/` is the exchange between two assistants, and nothing outside
> it may depend on a file inside it. The reviewer writes into
> `review-process/review/`; the implementer replies in
> `review-process/feedback/`. **Each clears only its own folder**, and clears it
> only once the other side has been processed and anything lasting extracted. A
> round carries its own checker and evidence, so closing it is `rm -rf` on one
> folder.
>
> A review states, in its first lines, the commit and the runtime source
> identity it describes, so the implementer can verify it is reading a review of
> the code it has. Figures from patched builds are labelled as such.
>
> Anything that must outlive the round is extracted **before the round is
> closed**: rules into the method documents, tasks into `TASKS.md`, standing
> decisions into `PROJECT_DNA.md`, measured evidence into a record under
> `decisions/` with its evidence under `decisions/evidence/` and its checker
> under `tools/checks/`. A checker another record will need is a library module
> from the start, never a `reviewNN_check.py`. A checker pinned to a research
> commit says so, and keeps its pin. A round is finished when both folders can
> be deleted without losing anything.

The last four sentences are the lesson of the whole exercise. The 147 deletable
files, the 11 cut edges and the 3 undeletable reviews all exist because
extraction happened late or not at all. The protocol's job is to make a plan 03
unnecessary.

Folders give no per-finding threading the way an issue tracker would, so **the
reply must address findings by their identifiers** (`R15-1`, `R15-2`) for the
correspondence to stay legible. No bundle file is needed: the repository is the
transport, and `exchange/` with `tools/make_exchange.py` is deleted in phase 7.

## Execution order

ChatGPT's order — inventory and dependency mapping → strengthen checks → move and
repair → verify → delete last — with the rename inserted early, because it is
what makes "repair" verifiable.

1. **Commit the closure and publish the manifest.** ✅ *Done:*
   [`tools/restructure_manifest.py`](../tools/restructure_manifest.py) reproduces
   335 / 43 / 188 / 147 and prints a reason per file, plus a per-checker pin
   classification. Output: [restructure-manifest.md](restructure-manifest.md).
   Nothing moved. The manifest is the reviewable artifact; counts alone cannot
   show the selection is right.
2. **Strengthen the checks.** Extend `doc_gates.py` to the full document set and
   add the dependency grep. It will *fail* here — that is the point, and it is
   what makes every later phase verifiable.
3. **Move the gate to the top level and edit its own text** so candidate
   evidence lands in `decisions/`, not the exchange folder (lines 15 and 93).
   Rewrite its 6 citations.
4. **Create `decisions/` and `decisions/evidence/`, move the 43 records and 105
   evidence files.** Rewrite citations in `PROJECT_DNA.md`, `TASKS.md`,
   `README.md`, `docs/implementation.md`, `docs/krk-half-board-method.md`,
   `CHANGELOG.md`, `AGENTS.md` and the three `tests/` fixtures. Extract the
   historical summary from `current-verification.md` and remove the backward
   link, per cut C.
5. **Create `tools/checks/`, move the 39 retained checkers and repair them, and
   in the same commit delete the old `review-process/` (5 files) and rename
   `review/` to `review-process/`.** The largest phase, and deliberately one
   commit: the rename arms the tripwire, the failures enumerate the work, and
   the commit lands only once everything is green. A package, 56 root
   derivations, 40 input paths, 25 output destinations, 18 loader paths, the five
   shared utilities extracted into a library module, and `review12_check.py` /
   `review07_check.py` losing their review names. Pins preserved; all three
   verification classes checked.
6. **Create `docs/methods/`, move the three documents and the 40 examples.**
   Update `tools/krk_half_board_examples.py`, `tools/doc_gates.py`,
   `tools/method_tools.py`, `tests/test_half_board_examples.py`.
7. **Delete, last.** The 147 files, `exchange/`, `tools/make_exchange.py`;
   restate the two `TASKS.md` findings and reword the 7 prose mentions; write the
   protocol into `AGENTS.md`. Re-verify the manifest before deleting, not after.

Verification at every boundary: `tools/doc_gates.py`, the dependency grep,
`cargo test --all-targets`, `python tests/evidence_harness.py`,
`python tools/krk_pgn.py --half-board-examples --check`, and the four audits.

Phases 1–3 are reversible and cheap. Phase 5 is where the real work is, and it
is the one commit that may not be split. Phase 7 is irreversible only in the
working tree.

## Invariants

At **every** phase boundary, unchanged:

| | |
| --- | ---: |
| KRK half-board, longest | **47** |
| KRK half-board with the optional FR0/FF0 optimization | **31** |
| KRK quarter-board, longest | **36** |
| KQK cage, longest | **32** |
| starts mating | 175,168 / 175,168 and 144,508 / 144,508 |
| `python tests/evidence_harness.py` | passes |

If any number moves, the phase is wrong. The 31 is included because it is a
published figure in `README.md` and in the half-board document, so it is an
invariant whether or not the optimization is optional.

## What this plan does not do

- It does not rewrite history, so it is **not a privacy measure**. 339 files have
  been added under `review/` across 71 commits and remain readable by anyone who
  can read the repository. Daniel has accepted that for now.
- It does not change any method, any rule, or any measured figure.
- It does not relax a single historical pin.
- It does not touch the open KQK and quarter-board wording items in `TASKS.md`.
  Those outrank this paperwork, and review15's R15-1 and R15-2 are both already
  fixed in `f2005dc`.

## Checking the figures

```bash
git ls-files review | wc -l                        # 335
git ls-files review | xargs -n1 dirname | sort -u  # 7 directories
git log --oneline -- review/ | wc -l               # 71 commits
python tools/restructure_manifest.py --expect 188/147   # phase 1, with reasons
./target/release/krk_daniel --half audit
./target/release/krk_daniel --half-optimized audit
./target/release/krk_daniel --quarter audit
./target/release/kqk_daniel audit
```

The split comes from a closure over hard dependencies — for each record, its
markdown-linked evidence, the records it links and the checker its reproduction
command names; for each script, its `review/…` paths, its `ROOT/'review'/…`
joins and its sibling imports — minus the eleven declared cuts. Phase 1 commits
that script, so the numbers are re-derived rather than trusted. The same closure
without the cuts gives 305 retained, and under plan 01's "mention" relation 301:
the gap between 188 and 305 is precisely the eleven decisions above, which is why
they are listed rather than buried.
