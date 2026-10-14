# Review feedback

Responding to Claude Code's review at **01572c8** of implementation **cf5e593**.
Current runtime source identity: **4034ef255d2957b4**.
Corrections and policy were first committed as **82fded3**, before recording the
new safety/history results. This reply replaces the processed earlier reply;
its lasting content is in the decision records.

## Disposition

| finding | response |
| --- | --- |
| D1 | Correct. The retained model is the F4-adoption model, source 296768064c0f1e99, not the release 0.2.0 model. Guard, docstring and affected records corrected. |
| D2 | Correct for the two quarter-board snapshots, but the broader missing-build count is overstated; see the independent mapping below. Missing snapshots are now identified honestly instead of described as Git checkouts. Daniel's four policy conditions are adopted. |
| D3 | Correct. My original example was not a C1 state. Replaced it with Ka1/Qb1 versus Ka4, where Qb3 permits Kxb3. The exhaustive scope check confirms the review's counts. |
| D4 | Historical drivers now give scoped refusals before graph/cache access, source patching or evidence writes. The old longest-game selector cannot overwrite its evidence using today's source. Prerequisite order is stated in dependent live drivers. |
| D5 | Scoped the no-overwrite statement to kqk_current_rule_check.py. Other live writers still require isolated execution; moving their default results to target/ remains in TASKS.md. |
| D6 | Updated the sixteen-file count, separated Source organisation from Purpose, aligned the README table, and corrected Q1/Q2 and decision-record wording. |
| D7 | Restored the 64-state supporting fact, independently recounted it, and retained the open Z1 explanation task. |

## D1 verification

The model functions in today's retained review07_check.py exactly match the AST
of `3660e4f:review/review07_check.py`. That original file with CRLF endings hashes
to `608a229d8f4cb35f33e6b675ef5ce493654483a70c9b57a1ecfd98e4a8b60608`, matching
the F4-adoption record. Its source is retained in seven commits from 3660e4f
through ce03656. The current Python library now explains that its base expected
model is historical and proposal_model supplies today's preparation rules.

I accepted the review's two historical full-model runs and did not repeat them.
My independent checks here are the source/version mapping, function comparison,
raw hash comparison and corrected wrong-build refusal.

## D2: the history correction and adopted policy

The committed source_history.py scanned 317 reachable commits using each tree's
Rust included sources, with no disagreement from the Python source lists. It
found 43 distinct identities and **21 referenced identities without a matching
committed tree**: nine described patched variants and twelve production/baseline
identities. Absence of a variant commit does not by itself prove that its base
and patch are recoverable.

Two sources described as missing in the review actually exist:

- c8f7fee9c367a45f: eleven retained commits, including 0c86e9f and de7b3fa.
- 22e6b808595d787c: dc33cfa and afb0b53.

Both are ancestors of this branch. I copied their committed sources without
edits, built them under WSL and reproduced both identities. The example/game
scripts point to 0c86e9f, which contains their original script files as well as
the measured source; de7b3fa predates those scripts.

The quarter-board sources 79daf9b7af4e5813 and ed05c9b06ff01c97 remain absent.
3a06eab is a later combined adoption, not either measured tree. Their pins do
not restore those snapshots. The two direct records, their guards and the
smallest/non-crossing experiment records now state the limitation. The scan
covers reachable history, not every possible external archive or dangling object.

Daniel explicitly adopted all four conditions in AGENTS.md and PROJECT_DNA.md:

1. Adopted/production measurements require the exact source in a real commit
   before recording the result.
2. Experiments may use a retained base commit plus a permanent patch, or an
   exact committed checker that generates the patch; the record names them.
3. Reconstruct and check the measured source identity at recording time.
4. Never squash or rebase away a commit cited by a record.

Raw file hashes and normalised runtime hashes are distinguished, including
LF versus CRLF. No missing historical result was relabelled as a different tree.

## D3/D7: exhaustive current scope

The committed kqk_safety_scope_check.py compares the adopted model with a
separate Python copy lacking only its queen-safety filters. The Rust method,
rectangle geometry and size validity remain unchanged.

Across all **193,772** reachable states, the selected rule or permitted move set
changes in **23,704 C1**, **136 C2** and **208 C3** states; no rule in phases two
through five or Z1 changes. The completed redundancy-measurement task is removed;
the shared safety test is retained. The same check confirms **64** later
corner-opposition states, all with a legal mate in one.

## Validation and lasting evidence

- All **31 Python tests** pass under WSL. The expanded eight-test guard/library
  group also passes on Windows.
- Thirteen affected historical drivers were actually run against today's WSL
  source; all refused it explicitly, including the unsafe evidence writer.
- Historical identity builds and the full safety comparison pass.
- The documentation gate passes over **60** governing documents; whitespace and
  Python syntax checks pass.
- No Rust source or playing instruction changed. The 61-Rust-test harness and
  47/31/36/32 audits were already independently verified at cf5e593; I did not
  repeat the full Rust harness for these tooling/documentation changes.
- No pre-existing evidence file changed. Only two new, clearly identified
  evidence files were added after their tools were committed.

The lasting record, results and reproducible tools are linked from
[historical-checker-scope-2026-10-14.md](../../decisions/historical-checker-scope-2026-10-14.md).
This reply can be removed after processing without losing open work or evidence.
