# KQK half-board: local queen restrictions and a corner-startup finish

2026-10-15. Research requested by Daniel, not adoption of changed playing rules.
The implemented corner condition remains in place.

## Proposal checked

Remove the two general restrictions from the reading guidance. Put the queen
destination restriction locally into B1, FR1 and FF1, before cage minimization:
when Black is in a corner, do not move the queen to knight distance from it.

For a starting position with Black in a corner and the queen already at knight
distance, introduce a phase-zero finish: move the queen one square along the
near-edge rank or file to leave a two-square corner confinement, approach with
our king and mate. For Ka8 this means **Qc7-d7** or **Qb6-b5**. These moves
extend the longer coordinate difference from two to three. This specifies the
tested interpretation of the proposed one-square shift.

For "approach and mate", the bounded positive check uses the existing
cage-knight target-band and mate instructions, not an unspecified free king
walk. No full combined controller was implemented or verified.

## Result: the simple startup rule does not cover every case

There are **472 legal White-to-move starting positions** with Black in a corner
and the queen at knight distance. Exhaustive enumeration gives:

| result of the normal one-square shift | positions |
| --- | ---: |
| valid final cage for the existing finish | 448 |
| destination occupied by our king | 8 |
| shift stalemates because of our king | 8 |
| continuing two-square confinement, but our king is on its wall | 8 |

In all 448 valid entries, after Black's forced reply the existing cage-knight
controller enters T1/T2/T3 or M1 directly. Every permitted continuation mates;
the maximum, **including the initial queen shift**, is **eight White moves**.
This bound is taken from the current, previously validated cage-knight graph.

The last table row is an entry-definition issue, not a claim that the position
cannot be won. The existing cage definition requires our king outside the cage
including its walls. Its finishing procedure cannot simply be assumed to apply
when that prerequisite is missing.

### Concrete exceptions

- **Kc8/Qc7 v Ka8:** Qd7 is legal but stalemates. The queen covers a7/b7 and
  our king covers b8. Qb7# is available instead (as are Qb8# and Qa5#).
- **Kd7/Qc7 v Ka8:** Qd7 is unavailable because our king occupies d7. There
  is no mate in one in this position.
- **Kd8/Qc7 v Ka8:** Qd7 Kb8 leaves the two-square confinement, but our king
  is on its d-file wall. It needs an explicit suitable entry into the approach.

## Startup is not the only entry

Black can move into the corner after a queen check. Local restrictions that
apply when Black is already in a corner do not prevent this.

Example: **White Kd8/Qc6, Black Kb8, White to move**, file play:

```
1. Qb6+ Ka8 2. Kc7 stalemate
```

Qb6+ is the half-board **FF4** opposition check. Black was not in a corner
when the queen moved. After Ka8 the queen is at knight distance and FF5's
otherwise prescribed king approach Kc7 would stalemate. The current general
restriction correctly skips it and plays FF6. A phase zero checked only at
startup would already have been passed and cannot supply that protection.

In the current half-board graph there are **696** corner/knight position-and-axis
states, including **472** legal-start roots. **736 continuing edges** enter the
pattern: B1 368, FR1/FF1 176 each, FR4/FF4 eight each. Of those, **216** enter
states whose current allowed set includes the waiting rule: B1 200, FR4/FF4
eight each. Waiting may also apply when the king is already on its target;
this count is not a count of excluded king moves. These are baseline-graph
counts, not a proof of a modified method's reachability or whole-game bound.

The proposal therefore needs explicit local routes into the corner finish
during ordinary play as well as startup, plus instructions for our king
occupying or interfering with the proposed queen destination. It does not yet
justify removing the existing king-move restriction.

## Source and reproduction

Exact committed checker and unchanged runtime sources:
**1566388050ce69c5d26db3829f1d4ea2c92ee85f**.
Runtime source identity: **97db85163ea3b397**, the implemented corner-condition
build retained at `d31b6ae`. No source patch is used.

Checker: `tools/checks/kqk_half_corner_finish_check.py`, committed before the
retained run. Its normalized-LF SHA-256 is
`6bcbb0bb14e08db7ce0af7b34ed1e4c594325dfde73dc6b67ed5f7963b09345f`.
The checker verifies its committed sources and dependencies, pins the runtime
identity, enumerates with python-chess, and exports fresh source-matched
half-board and cage-knight graphs through Ubuntu/WSL. It reads finishing values
from the latter; this is not a new independent derivation of that finish.

```
python tools/checks/kqk_half_corner_finish_check.py --output target/kqk-half-corner-finish.json
```

[Raw results](evidence/kqk-half-corner-finish-results.json) retain source and
checker identities, dependency hashes, graph payload hashes, all counts and
counterexamples. The half-board payload remains `113c6a4f…f81070`; the
cage-knight payload remains `783f67ba…38dd`, as recorded in the
[corner-condition adoption](kqk-half-corner-condition.md). Existing release
binaries were reused after identity checks; no Rust source or playing
instruction changed, and no new Rust build or test-suite rerun is claimed.

## Follow-up: avoid the knight post when giving the opposition check

Daniel proposed giving the check on the penultimate rank/file without stepping
onto a square at knight distance from a corner. For the FR4/FF4 opposition
checks, the required safe alternative always exists.

The half-board boundary lies strictly between kings in opposition, so our queen
is exactly one line from the checking rank/file. If the ordinary straight move
lands at knight distance from a corner, instead move diagonally onto the same
checking line, one square farther from Black. The current legal White-to-move
position ensures the ordinary checking post is at least two king steps from
Black; the alternative is at least three away. It is on the board, cannot be
occupied by our king, gives check and is not at knight distance from any corner.

Checked all **988 FR4 and 988 FF4 source-state/move choices** in the current
complete graph. Each direction has **120** checking posts at knight distance
from some corner, and every one has that safe diagonal alternative. Of those,
**40 per direction** lie on the penultimate checking line; the alternative
stays on that same line. Every legal Black reply leaves the chosen half-board
axis separating the kings. There are no queen-capture replies.

For the previous counterexample **Kd8/Qc6 v Kb8**, play **Qb5+** instead of
Qb6+. Black can play only **Ka8 or Ka7**. Either gives the final cage with
Qb5; **Kc7**, Black's forced reply, then **Qb7#** finishes. Thus this suggested
check replacement resolves that FF4 example and, symmetrically, its FR4 forms.
The old checks had eight corner/knight reply edges per direction; none is
possible from the alternative post because it is not knight-distant from any
corner.

This establishes availability, capture safety and preservation of the held
axis for the proposed checking moves. It does not claim a verified whole-method
replacement or an unchanged graph: the new moves can give Black different
replies. B1/FR1/FF1 entry cases and the startup-shift exceptions remain separate
work. No playing rule or runtime controller was changed by this follow-up.

Checker and unchanged source context: commit
**828388bee7491659ec9a4585aca00f0a1b285058**, runtime **97db85163ea3b397**.
Run `python tools/checks/kqk_half_checking_post_check.py`. The exact checker was
committed before measurement; normalized-LF SHA-256:
`7f82e93ad012d7e3d913b0416a19cfabd0f8714e89f69dbe73a41ea8a4000720`.
[Checking-post results](evidence/kqk-half-checking-post-results.json) retain
all counts, source and dependency identities. This uses python-chess with a
fresh source-matched baseline graph exported through Ubuntu/WSL.
