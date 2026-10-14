# Plan 02: separate the method, the record and the exchange

Written 14 October 2026 for Daniel, at commit **7d00fab** of `further-grinding`.
This replaces [restructure-plan-01.md](restructure-plan-01.md), which was
reviewed by ChatGPT. Nothing in it has been executed. Every count is
reproducible with the commands in [Checking the figures](#checking-the-figures).

## What changed since plan 01, and why

ChatGPT raised five points. **All five were verified and all five were right.**
Two of them invalidate plan 01's central numbers, so this is a rewrite rather
than an amendment.

| # | ChatGPT's point | verified | consequence |
| --- | --- | --- | --- |
| 1 | The inventory omits nested files | **true** — 273 direct, **334** tracked recursively across 7 subdirectories | every count in plan 01 was computed on 81% of the folder |
| 2 | Deleting reviews breaks retained records' dependencies | **true** — 4 retained quarter-board checkers load `review12_check.py`; `review07_check.py` is cited by 3 retained records plus `docs/implementation.md` | "delete all old reviews" cannot be a rule; it must be a consequence of extraction |
| 3 | Moving checkers needs code changes, not just `git mv` | **true** — of 62 scripts, 56 derive paths from `__file__`, 40 hard-code `review/…`, 27 import a sibling, 18 load another script by path | phase 3 is a code change with tests, not a file move |
| 4 | The proposed link checks are insufficient | **true** — `doc_gates.py` resolves links in **5** documents only, and `grep review[0-9]` misses `review/kqk-…` style paths | the check must be `grep -r "review/"` over a named document set |
| 5 | The gate's own text mandates storing reports under `review/` | **true** — `review/publication-readiness.md:15` and `:93` | the gate must be edited in the same phase it moves, or it contradicts rule 2 on arrival |

Plan 01 estimated **~215 deletions**. The real figure, computed properly, is
**157** — and getting there requires extracting dependencies first.

### The measurement error in plan 01, named

Plan 01 classified files by "is this filename mentioned anywhere". That relation
is wrong in both directions. `review/README.md` names files by design, so
including it as a referrer makes almost everything look load-bearing; and a
record that *mentions* `review12` in prose does not *need* `review12` to exist,
because prose can be reworded. My first attempt at a closure under the
mention relation retained **301 of 334** files, which is not a clean-up at all.

This plan uses **hard dependency** instead: a record needs the evidence files it
links and the checker it tells you to run; a script needs what it imports or
loads by path. Prose mentions are rewritten, not preserved. Under that relation
the retain set is **177** and the deletable set **157**.

## The rules this plan implements

Daniel's instructions, restated so they can be argued with:

1. **A review is throwaway.** Old reviews are deleted, not archived.
2. **Nothing outside the review folder may reference anything inside it.**
3. **One folder holds only the three method documents.**
4. **Permanent results from reviews live in their own folder.**
5. **The exchange is numbered files in the repository**, not GitHub issues:
   `review-result-NN.md` and `review-answer-NN.md`, 01 upward to 99, the whole
   folder deletable at any time.

Rule 1 is a *consequence*, not a step. A review becomes deletable once nothing
needs it; the work is the extraction, and deletion is the last line of the last
phase.

## Where we are now

| | files |
| --- | ---: |
| `review/` tracked, recursively | **334** |
| of those, in 7 subdirectories | 61 |
| named in `review/README.md` | 90 |
| `review-process/` | 5 |
| `exchange/` | 4 |
| `docs/` | 5 markdown + 40 example PGNs |

That the index names **90 of 334** files is the clearest statement of the
problem: three quarters of the folder is not even listed, let alone referenced.

### The dependency closure

Seeds are the files in `review/` cited from outside it: **43**, found in
`README.md`, `AGENTS.md`, `CLAUDE.md`, `PROJECT_DNA.md`, `TASKS.md`,
`RELEASING.md`, `CHANGELOG.md`, `docs/` and `tests/`.

| | files |
| --- | ---: |
| seeds: cited from outside `review/` | 43 |
| **retain**: seeds plus their hard dependencies | **177** |
| pulled in only as a dependency | 134 |
| **deletable** | **157** |

The retain set is 40 markdown records, 41 scripts, 44 PGNs, 34 JSON results and
18 logs. The 157 deletable files are 119 at top level plus 6 whole
subdirectories: `current-verification` (17), `kqk-fastest-examples` (6),
`review06-verification` (5), `kqk-longest-examples` (4),
`provisional-verification` (4), `one-strip-experiment` (2).

**`review/current-verification/` is deletable in full and nothing references
it.** A directory called "current" that no document cites is worth a second
look before it goes — it is the one deletion in this plan I would want Daniel to
confirm by eye rather than by count.

### The 12 reviews that are not throwaway yet

Of the 334 files, only **12** named `reviewNN*` are in the retain set, and each
is there for a stated reason:

| file | needed by | extraction |
| --- | --- | --- |
| `review12_check.py` | `krk_quarter_five_reduction_rules_check.py`, `krk_quarter_noncrossing_adoption_check.py`, `krk_quarter_open_cage_task_check.py`, `krk_quarter_r5_adoption_check.py` — all four load it as their reference model | becomes a library module, not a review artifact |
| `review07_check.py` | `docs/implementation.md`, `kqk-cage-size.md`, `kqk-f4-adoption.md`, `release-0.2.0-verification.md` | same |
| `review08.md`, `review10.md` | `TASKS.md` (2 open items) | restate the finding in `TASKS.md`; drop the link |
| `review08_check.py`, `review08_variants.py` | `review08.md` | delete with it, once `TASKS.md` is restated |
| `review10_check.py` | `review10.md` | same |
| `review08-h4-response.md` + 4 artifacts | `README.md`, `docs/implementation.md` — it is the KQK 32-move verification record | **move to `decisions/`**; it is a record, not a review |

So the "delete all old reviews" rule holds for 15 of my 16 review documents. The
exception is `review08-h4-response.md`, which was misfiled as a review response
and is in fact the record behind a published figure in the README table.

### The checkers are a library, not 20 scripts

`kqk_f4_check.py` is imported by **20** of the retained checkers — KQK *and*
quarter-board alike. The retained check suite is a package with a shared solver
at its hub, and `kqk_f4_check.py` is that solver despite being named after a
single KQK experiment.

| | scripts |
| --- | ---: |
| tracked `review/*.py` | 62 |
| derive a path from `__file__` / `parents[]` | 56 |
| hard-code a `review/…` input path | 40 |
| import a sibling review module | 27 |
| load another script by path (`model_path`, `spec_from_file`) | 18 |
| invoke `target/release` binaries | 28 |

Moving the 41 retained scripts therefore means: a package with `__init__.py` or
a `sys.path` convention, 56 root derivations re-pointed, 40 input paths
rewritten, 18 loader paths rewritten, and the shared solver renamed to something
that says what it is. **No retained script writes into `review/`**, which is one
problem we do not have. `tools/measure_one_strip.py` takes `--output` as an
argument, so `review/one-strip-experiment/` is only where someone once pointed
it — no code change needed there.

## Target layout

```
docs/
  methods/                       ← rule 3: the three instruction documents, nothing else
    krk-half-board-method.md
    krk-quarter-board-method.md
    kqk-cage-knight-method.md
    examples/                    ← the 40 half-board example PGNs the tool checks
  implementation.md
  authorship-and-publication.md
decisions/                       ← rule 4: 37 records and their evidence
  <34 adopted and research records, plus provisional-verification,
   release-0.2.0-verification, and the renamed review08-h4-response>
  evidence/                      ← the 96 PGN/JSON/log files those records cite
publication-readiness.md         ← the gate, at top level beside RELEASING.md
tools/
  checks/                        ← the 41 retained checkers, as a package
review/                          ← rule 5: the exchange only, referenced by nobody
  review-result-NN.md
  review-answer-NN.md
```

`review-process/` and `exchange/` disappear, with `tools/make_exchange.py`.

### Two decisions for Daniel

1. **Does `decisions/` separate adopted from rejected?** 37 records mix adoption
   records with research records for ideas that were measured and *not* adopted
   (`kqk-diagonal-follow.md`, `krk-quarter-manhattan-distance.md`,
   `kqk-corner-final-cage-research.md` and others). **Recommendation: one
   folder**, because each file states its own status in its first lines, and a
   second folder adds a filing decision to every future round.
2. **Does the evidence sit beside the records or under `decisions/evidence/`?**
   96 of the 177 retained files are evidence. **Recommendation: a subfolder**,
   so `ls decisions/` shows 37 readable records instead of 133 files.

## What must be true before anything is deleted

The test for rule 2, strengthened per ChatGPT's point 4:

```bash
grep -rn "review/" README.md AGENTS.md CLAUDE.md PROJECT_DNA.md TASKS.md \
  RELEASING.md CHANGELOG.md docs/ decisions/ tools/ tests/ publication-readiness.md
```

must come back empty. Plan 01's test, `grep -r "review[0-9]"
--include='*.md'`, catches **18** references and is blind to **70**: 67
markdown references whose path carries no digit — every citation of a record
such as `review/kqk-cage-size.md` — and 3 in the `tests/` fixtures, which the
`*.md` filter excludes outright.

`tools/doc_gates.py` must also be extended. It currently resolves relative
links in **5** documents (`README.md`, `docs/implementation.md` and the three
methods) and checks nothing else. It must cover the document set above, and the
rule-2 grep should run inside it so the check is in CI rather than in a plan.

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

## The review protocol, as it would be written into AGENTS.md

> `review/` is the exchange between two assistants and is referenced by nothing
> outside it. A reviewer writes `review/review-result-NN.md`; the implementer
> replies in `review/review-answer-NN.md`, in the same numbered round. `NN` runs
> from 01 upward. The folder may be emptied at any time.
>
> A review states, in its first lines, the commit and the runtime source
> identity it describes, so the implementer can verify it is reading a review of
> the code it has. Figures from patched builds are labelled as such.
>
> Anything that must outlive the round is extracted **before the round is
> closed**: rules into the method documents, tasks into `TASKS.md`, standing
> decisions into `PROJECT_DNA.md`, and measured evidence into a record under
> `decisions/` with its checker under `tools/checks/`. A checker that another
> record will need is a library module from the start, never a `reviewNN_check.py`.
> A round is finished when the review and the answer can both be deleted without
> losing anything.

The last two sentences are the lesson of this whole exercise: the 157 deletable
files and the 12 undeletable ones exist because extraction happened late or not
at all. The protocol's job is to stop a plan 03 from being necessary.

Numbered slots give no per-finding threading, so **the answer must address
findings by their identifiers** (`R15-1`, `R15-2`) for the correspondence to
stay legible.

## Execution order

ChatGPT's order, adopted: **inventory and dependency mapping → strengthen checks
→ move and repair → verify → delete last.** Seven phases, one commit each,
each independently verifiable. Stop after any of them.

1. **Re-derive the inventory and the closure** as a script committed to
   `tools/`, so the 177/157 split is reproducible and not a number in a plan.
   No files move. Verify: the script reproduces 334 / 43 / 177 / 157.
2. **Strengthen the checks first.** Extend `doc_gates.py` to the full document
   set and add the rule-2 grep. It will *fail* at this point — that is correct,
   and it is what makes every later phase verifiable. Verify: the new check runs
   and reports exactly the live references listed above.
3. **Move the gate to the top level, and edit its own text** so candidate
   evidence lands in `decisions/`, not `review/` (lines 15 and 93). Rewrite its
   6 citations. Verify: `doc_gates.py`, `grep -rn publication-readiness`.
4. **Create `decisions/`, move the 37 records and their 96 evidence files.**
   Rewrite citations in `PROJECT_DNA.md`, `TASKS.md`, `README.md`,
   `docs/implementation.md`, `docs/krk-half-board-method.md`, `CHANGELOG.md`,
   `AGENTS.md` and the three `tests/` fixtures. Verify: `doc_gates.py`,
   `cargo test --all-targets`, `python tests/evidence_harness.py`.
5. **Create `tools/checks/`, move the 41 retained checkers and repair them.**
   The largest phase: a package, 56 root derivations, 40 input paths, 18 loader
   paths, and `kqk_f4_check.py` renamed to the shared solver it is.
   `review12_check.py` and `review07_check.py` lose their review names here.
   Verify: every moved checker runs and reproduces the figure its record states.
   **This is the phase that can fail silently** — a checker that imports but
   measures nothing still exits 0, so each one must be run and its number
   compared, not merely imported.
6. **Create `docs/methods/`, move the three documents and the 40 examples.**
   Update `tools/krk_half_board_examples.py`, `tools/doc_gates.py`,
   `tools/method_tools.py`, `tests/test_half_board_examples.py`. Verify:
   `doc_gates.py`, `python tools/krk_pgn.py --half-board-examples --check`,
   `cargo test --all-targets`, `python tests/evidence_harness.py`.
7. **Delete, last.** The 157 files, `review-process/`, `exchange/`,
   `tools/make_exchange.py`; restate the 2 `TASKS.md` findings and reword the 7
   prose mentions; write the protocol into `AGENTS.md`; replace
   `review/README.md` with the protocol. Verify: the rule-2 grep is empty,
   `review/` holds only the current round, the full harness passes.

Phases 1–3 are reversible and cheap. Phase 5 is where the real work is. Phase 7
is irreversible only in the working tree.

## Invariants

At **every** phase boundary, unchanged:

| | |
| --- | ---: |
| KRK half-board, longest | **47** |
| KRK half-board with the optional FR0/FF0 optimization | **31** |
| KRK quarter-board, longest | **36** |
| KQK cage, longest | **32** |
| all three audits, starts mating | 175,168 / 175,168 and 144,508 / 144,508 |
| `python tests/evidence_harness.py` | passes |

If any number moves, the phase is wrong. The 31 is included on ChatGPT's point:
it is a published figure in `README.md` and in the half-board document, so it is
an invariant whether or not the optimization is optional.

## What this plan does not do

- It does not rewrite history, so it is **not a privacy measure**. 339 files
  have been added under `review/` across 71 commits and remain readable by
  anyone who can read the repository. Daniel has accepted that for now.
- It does not change any method, any rule, or any measured figure.
- It does not decide the two questions above.
- It does not address review15's **R15-2** (FR4/FF4's "opposition" is defined
  only inside examples, 390 lines after the rule). R15-1 was fixed in `f2005dc`.
  That is a method fix and outranks this paperwork.

## Checking the figures

```bash
git ls-files review | wc -l                        # 334
git ls-files review | xargs -n1 dirname | sort -u  # 7 directories
git log --oneline -- review/ | wc -l               # 71 commits
python tools/closure.py                            # phase 1: 43 / 177 / 157
./target/release/krk_daniel --half audit
./target/release/krk_daniel --half-optimized audit
./target/release/krk_daniel --quarter audit
./target/release/kqk_daniel audit
```

The 43 / 177 / 157 split comes from a closure over hard dependencies: for each
`.md`, its markdown-linked evidence and the checker named in its reproduction
command; for each script, its `review/…` paths and its sibling imports. Phase 1
commits that script so the numbers can be re-derived rather than trusted. The
same method, under the weaker "mention" relation, gives 301 retained — the
difference between the two is the measure of how much of `review/` is prose
cross-reference rather than dependency.
