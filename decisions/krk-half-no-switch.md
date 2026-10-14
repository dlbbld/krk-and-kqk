# Half-board method without the optional switch

Research, 2026-10-13. Input is the complete adopted half-board graph with
source identity `259351db10fe0ae6`. This study does not remove the switch
from the instructions or production implementation.

## Result

Removing every optional rank/file switch preserves the longest-line bound
of **every starting position**, not only the overall maximum.

| Measure | Current method | Always decline switches |
| --- | ---: | ---: |
| Legal starts with universal mate | 175,168 | 175,168 |
| Maximum White moves | 47 | 47 |
| Mean longest line | 21.982188528 | 21.982188528 |

No starting bound rises or falls. The maximum start still includes
`8/8/8/8/8/1k6/8/K1R5 w - - 0 1`.

The switch can nevertheless shorten a particular continuation. Among the
11,896 switch choices from states with a held axis, 11,776 have a shorter
worst continuation than the worst available declining choice, and 120 have
the same bound. None is longer under this comparison. This compares the
method's all-choice remaining bounds, not optimal tablebase distance.
Initial states with free direction selection are excluded from that branch
comparison so that changing the initial direction is not confused with a switch.

## How the count was made

[krk_half_no_switch_check.py](../tools/checks/krk_half_no_switch_check.py) reads the full
baseline graph. CR1 Optional switch choices are removed; within the combined
CF1 rule, only choices whose remembered next axis is Rank are removed.
That removes 11,708 switch choices in each direction. Initial selection,
same-axis tightening, evading, checking, approaching and waiting remain intact.

The checker asserts that every method state retains a move. It recomputes
the longest remaining line using the maximum over every retained White choice
and every Black reply, processing nodes in increasing baseline length. The
original verified graph is acyclic in this ordering, and removing choices
cannot introduce a cycle. The new bound is checked not to exceed the original
bound at every state. All starting bounds are equal.

Run against a fresh complete graph at the recorded source:

```bash
python ../tools/checks/krk_half_no_switch_check.py --graph PATH_TO_HALF_GRAPH.tsv
```

The default path uses the development graph under
`target/half-startup-split/wait-merged.tsv`.
[Saved results](evidence/krk-half-no-switch-results.json) include the source identity,
counts, averages, maximum and branch comparison.

This supports separating the optional shortcut from the core instructions
without weakening the existing 47-move guarantee. Daniel subsequently decided
on 2026-10-13 to retain CR1 in the core instructions and streamline its wording.
He subsequently superseded that decision: the core now omits switches, with
CR0/CF0 in a separate optional extension. See the
[adoption verification](krk-half-optional-optimization.md). This is not human-usability evidence
or publication-readiness approval.
