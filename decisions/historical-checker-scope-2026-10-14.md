# Historical checker scope and recoverable sources

Development correction, 2026-10-14, following the review of `cf5e593`.
The checking tools and Daniel's new policy were committed as **`82fded3`**
before the new permanent results below were recorded. The current production
source is **`4034ef255d2957b4`**, already retained at `cf5e593` and other commits.
No playing rule or Rust implementation changed in this correction.

## The F4 model

The retained `review07_check.py` models the F4-adoption source
**`296768064c0f1e99`**, available at `3660e4f` through `ce03656` (seven commits).
It does not model release 0.2.0's **`846b6a64774e8692`**. That tag's checker is
a different version. The erroneous release pin was introduced at `cbd8350`;
its guard, description and affected records now name the F4 source instead.

The retained model functions were compared by AST against
`3660e4f:review/review07_check.py` and match exactly. That historical file with
CRLF endings has hash
`608a229d8f4cb35f33e6b675ef5ce493654483a70c9b57a1ecfd98e4a8b60608`, matching
the F4-adoption record. The independent review rebuilt both historical versions:
the retained model passed the F4 graph (171,108 states / 474,760 choices) and
failed the release graph. This completion verified the code/version mapping;
it did not repeat those two complete historical-model runs.

`kqk_model.expected` is that historical reading. Today's preparation is supplied
by `proposal_model`; the current full rule checker uses that wrapper.

## Missing snapshots and a correction to the review's count

[source_history.py](../tools/checks/source_history.py) recomputes each retained
commit's digest from its own Rust included sources and checks the corresponding
Python list when present. The [saved mapping](evidence/source-history-2026-10-14.json)
scanned **317 reachable commits**, found **43 distinct identities**, and found
no Python/Rust source-list mismatch. It found **21 referenced identities without
a matching committed library tree**, rather than the review's 23.

The scan requires a **full clone** and now refuses shallow history before
scanning or writing results. Its coverage begins with the library source list
at `66708ec`: **156 earlier commits** in the saved scan were skipped and are
listed in the JSON. It does not calculate the separate `kqk_daniel` executable
identities from `66708ec` through `cd33555`. All 21 unmatched cited identities
are from the covered era, so this limitation does not change the twelve/nine
split below. This is not an inventory of every executable identity ever built.

Nine are described in their records as patched experimental variants, for which
the absence of a direct commit is expected. That does not itself prove their
base/patch is recoverable. The other twelve are production/baseline identities:

```text
0c7796e35a1a488f  242cf4d4fa554793  259351db10fe0ae6
2b376efdf088c825  2e054edc95ffb422  3edcd7af1b1d79d8
4d9db532e3f2933b  5c6e77a8ebaa041a  708513429aea3cd0
773e180236ce1ae3  79daf9b7af4e5813  ed05c9b06ff01c97
```

Two sources classified as missing in the review actually have retained commits:

| runtime source | example commit | independent confirmation |
| --- | --- | --- |
| `c8f7fee9c367a45f` | `0c86e9f` (also ten earlier commits, including `de7b3fa`) | copied the committed source without edits, built it in WSL, and reproduced the identity |
| `22e6b808595d787c` | `dc33cfa` (also `afb0b53`) | copied the committed source without edits, built it in WSL, and reproduced the identity |

Both are ancestors of the reviewed branch. The four historical game/example
drivers point to `0c86e9f`, which also contains their original checker files;
the earlier `de7b3fa` contains the source but predates those files.

The two quarter-board baselines **`79daf9b7af4e5813`** and
**`ed05c9b06ff01c97`** still have no matching retained commit. The combined
adoption `3a06eab` has identity `2fc49d89230d477f`, not either measured one.
The pins describe scope; they cannot recover the lost intermediate trees.
Their records and dependent shrink checks now state this limitation explicitly.
The scan proves absence from the reachable history it examined, not absence
from every possible external archive or dangling object.

Re-run the mapping with `python tools/checks/source_history.py`; it defaults to
ignored `target/`. The saved JSON names the scanned head. Later documentation
commits may add mappings without changing the source facts above.

## Queen safety and later corner opposition

The original Kh8/Qe4 against Kc3 witness already has a valid size-twelve cage
and starts in phase three. It was a legal capture example, but was incorrectly
presented as a C1 example. The replacement is **Ka1/Qb1 against Ka4**: the
current entry is C1, and `Qb3` would create a size-five rectangle while allowing
`Kxb3`. The ordinary instructions exclude it through queen safety.

[kqk_safety_scope_check.py](../tools/checks/kqk_safety_scope_check.py) compares
the safe model with a separate Python copy lacking only its two queen-safety
filters, over the current exported graph. Cage geometry and size validity are
left intact. The [results](evidence/kqk-safety-scope-2026-10-14.json) confirm:

| selected rule | states whose rule or permitted move set changes |
| --- | ---: |
| C1 | 23,704 / 73,716 |
| C2 | 136 / 168; C1 would apply instead |
| C3 | 208 / 328; C1 would apply instead |
| every rule in phases two through five, and Z1 | 0 |

All **193,772** states were compared. The clause is necessary in phase one;
under the current reachable method states it changes no permitted move later.
The shared safety test stays. The completed redundancy-measurement task is
removed; deciding whether to explain this finding to readers remains separate
from altering the bare instructions.

The same check confirms **64** reachable corner-opposition states outside Z1,
each with a legal mate in one. A focused recount splits them into **56** that
play past the available mate (**24 C1, 32 K3**) and **8 M1** states where the
method plays the mate. The open Z1-explanation task now states that distinction.

Reproduce with a graph matching the checkout's runtime identity:

```text
python tools/checks/kqk_safety_scope_check.py target/kqk-knight-adjacent-finish-adoption/graph.tsv
```

The result records the code commit, source identity, graph hash and raw
checker/model hashes. The checker hash was taken from LF bytes; the model hash
was taken from CRLF bytes. Restore the stated newline form before comparing
these raw hashes. Do not silently normalise historical hash evidence.

## Driver safeguards and remaining output work

The K2-entry, near-corner, fastest-game, explanatory-game, longest-game,
diagonal-statistics, half-target and historical quarter-shrink drivers now refuse
other sources explicitly before reading caches, patching code or writing
results. The longest-game selector therefore cannot silently replace its old
evidence using today's graph. Dependent current quarter-board scripts state
their prerequisite order; minimum-Manhattan equivalence needs the minimum
checker after the adopted graph exporter.

Only `kqk_current_rule_check.py` has been migrated to ignored results by default.
Other live writers still require isolated execution to preserve historical
files; migrating their outputs remains an explicit task. Existing historical
evidence files were not rewritten by this completion.

Daniel's four adopted conditions are recorded in `AGENTS.md` and
`PROJECT_DNA.md`: commit production/adoption sources before recording results;
retain an experimental base plus permanent patch or exact committed generator;
verify reconstructed identities; never squash or rebase away cited commits.

## Validation scope

The expanded eight-test library/guard group passes on Windows. All **31 Python
tests** pass in WSL, including examples; native Windows cannot run the Linux
executables in this checkout, so the complete Python suite was validated in WSL.
The history scan, two historical identity builds and full safety-scope check
also pass. The documentation gate and whitespace checks pass.

The Rust source and playing methods are unchanged. The full 61-Rust-test harness
and 47/31/36/32 audits were already independently verified at `cf5e593`; this
completion uses focused checks and does not claim another full Rust harness run.

## Follow-up corrections to the records and guards

The follow-up review at `487f5b8` confirmed the current methods and measurements.
The remaining corrections concern historical scope and reproduction:

- The release 0.2.0 record links to its tag's own checker. The retained F4
  checker remains scoped to `296768064c0f1e99`.
- The K2-entry driver names `ce03656`, which contains both source and checker;
  `3660e4f` and `02c36ac` predate that checker. The game/example drivers name
  `0c86e9f`. Historical commands now use their original `review/` paths.
- The half-target and two quarter-shrink records label their old commands as
  recorded working-tree commands, since their measured snapshots are missing.
- The phase-zero connection driver now refuses any source except the updated
  `b7a958e86f1a9c91`, retained with its checker at `de8e0d6`.
- Seven F4-baseline research drivers now give scoped refusals. Five have source
  and checker together at `ce03656`. The knight/adjacent/final and three-rule
  checkers first appear at `b7c7c66`, after production changed; their messages
  name **separate snapshots**: source at `ce03656`, checker and dependencies
  at `b7c7c66`. This does not assert that one checkout contains both. The paused
  corner-task draft was only tested for wrong-build refusal, not resumed.
- The diagonal-statistics record states its historical mixed newline forms:
  LF for its two prior checkers, CRLF for the `review07` model. Its saved hashes
  are unchanged.
- Three memoization decorators omitted during model extraction are restored.
  Their pure function bodies and the permitted playing moves are unchanged.

Existing saved evidence remains unchanged. Focused guard tests, the shallow-clone
negative control, the current complete KQK alignment and documentation checks
validate these changes; no historical experiment was rerun.
