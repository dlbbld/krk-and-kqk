# Review 6: `the-hard-work-claude-krvk` (Codex, 2026-08-24)

Remote head reviewed: `060a330629fdce588367b51295f38392d2229845`
(`4a034919` for the code and method-document changes).

Verdict: **not clean.**  The two shipped executables still convert every root
in the board-state domain they enumerate, and an independent all-action,
all-defence graph reproduced both headline results.  Review 5's statement that
all nine findings were fixed is nevertheless false.  Several repairs are only
partial, several diagnostic controls do not measure what their names claim,
and fresh ground-up review found live policy decisions absent from the human
method statements.

The most important boundary is:

- **executable policy result:** still valid for legal White-to-act KRK board
  placements with a fresh halfmove clock;
- **human-method claim:** not established, because the written rules do not
  reproduce every live executable decision;
- **official evidence tooling:** not fail-closed yet, although the independent
  review below closes the principal gaps for this exact commit.

## P1 findings

### 1. The quarter waiting branch does not execute the documented mate-next rule

The written rule says to select a safe rook action after which every Black
reply permits mate on White's next turn
(`docs/krk-quarter-method-audit.md:74-76,256-260,585-587`).  The executable
instead uses an existential gate: it asks whether **some** safe rook action has
that property (`src/bin/krk_daniel.rs:2723-2739`).  Once the gate succeeds, the
final selector ranks **all** safe non-stalemating rook actions, without
restricting the candidates to those that passed the gate
(`src/bin/krk_daniel.rs:2810-2839`).

Independent replay of all 76 attributed waiting decisions found:

- every selected action leaves exactly one legal Black reply;
- 56 selected actions satisfy the documented mate-next condition;
- **20 selected actions do not.**

The executable still converts universally.  What fails is the central claim
that the proved controller implements Daniel's stated waiting rule.

### 2. Direct quarter setup contains an undocumented live selector

The written setup rule says smallest cage, then nearer the centre, followed by
the global centre/rank tie-break
(`docs/krk-quarter-method-audit.md:56-60,94-97,574-591`).  The executable
inserts another key before the global tie-break: distance from the candidate
square to the rook's current square (`src/bin/krk_daniel.rs:2274-2314`, in
particular 2300-2308).

Independent candidate regeneration across all 81,384 direct-setup decisions
found:

- the undocumented key separates **1,760** decisions;
- without it, the documented keys leave all 1,760 decisions tied;
- generator-first resolution without it changes **880** selected actions.

The reported zero ties therefore prove that an undocumented key totalizes the
choice, not that the written human rule is complete.  No current provenance
row names this key.

### 3. The quarter L fallback is controlled by an unstated target ordinal

The prose specifies a protected target and vertical-first L routing
(`docs/krk-quarter-method-audit.md:56-60,449-470,580`).  Source constructs a
centreward target first, then side targets ordered by current-rook distance
(`src/bin/krk_daniel.rs:2071-2085`), and orders routes by the unique pair
`(target index, leg index)` (`src/bin/krk_daniel.rs:2118-2145`).  The generic
tie counter consequently cannot find a tie even when the person applying the
published method does not know which target comes first.

Across 72,640 L-route decisions:

- 72,328 roots have multiple valid first-leg candidates;
- the unstated target-list ordinal determines **72,076** roots;
- vertical-before-horizontal determines 47,288.

This missing priority controls almost the entire branch, and that branch alone
decides 41.47% of all roots.

### 4. The half-board rule list omits a live corner-to-corner entry rule

The formal rule list at `docs/krk-daniel-method-audit.md:29-76` names
`cage-now`, `tighten`, and `entry4`, but never states when or how to execute the
corner-to-corner transfer.  Dispatch is at
`src/bin/krk_daniel.rs:2922-2932`; the selector is at 3851-3915.  It decides
**220** roots.

Applying the source cage predicate after every selected action found **0/220**
resulting cages.  The branch label `corner to corner (cage-now)` at source line
500 is therefore also false rather than a synonym for the generic cage-now
rule.  The executable conversion result survives; a person cannot reproduce
these 220 decisions from the written method.

### 5. The Review 5 Manhattan diagnostic changes meaning under its own controls

In the baseline closing key, tuple field 1 is Manhattan distance.  Under
`QORD=danielonly` and `QORD=danielraw`, the same field becomes the opposition
Boolean (`src/bin/krk_daniel.rs:2658-2678`).  The diagnostic at 2690-2704 still
interprets that field as Manhattan, and the report at 3184-3192 always prints a
Manhattan label.

Fresh exact results:

- baseline: 2,440 Manhattan separations among Chebyshev-tied candidates;
- the opposition component: 912;
- incremental audit-only Manhattan separations: **1,528**;
- `danielonly`: 112 unresolved closing ties and 71,590/175,168 conversion;
- `danielraw`: **1,848** unresolved closing ties and 29,697/175,168 conversion.

`docs/review5-response.md:23-34` and
`docs/krk-quarter-method-audit.md:611-620` assign 112 ties to `danielraw`; that
number belongs to `danielonly`.  The published 2,768 no-opposition count is a
broader population and includes 1,240 consultations in which Manhattan does
not separate a candidate.

The provenance text also contradicts itself: lines 592-593 call Manhattan
audit-authored, lines 595-598 say every rule is Daniel-authored, and the open
list at 682-688 omits Manhattan.

### 6. `--tie-near-rook` measures an inversion, not a stay-near control

The document and field comment describe a near-rook alternative
(`docs/krk-daniel-method-audit.md:185`,
`src/bin/krk_daniel.rs:317`).  The live conditional is
`reachable != tie_near_rook` at source line 4170, which swaps both sides of the
reachability decision.

Of the 1,008 Pass roots, 144 are in the reachable class and 864 are not.  The
672 changed outputs consist of:

- all 144 reachable roots switched to the near branch;
- 528 non-reachable roots switched in the opposite direction;
- another 336 non-reachable roots sent through the opposite branch but
  retaining the same output extensionally.

Mean 22.402/worst 44 therefore prices a branch inversion.  The genuine
never-cross control changes 144 outputs and yields mean 19.803/worst 41.

### 7. `--no-cage-now` retains part of cage-now

`c.cage_now` controls the main branch at
`src/bin/krk_daniel.rs:2922-2943`, but with the flag disabled the legacy corner
paths still call the same generic cage selector at 2962, 2971, and 2973.

The advertised control changes 71,864 outputs while retaining **10,332 of
82,196** baseline cage-now selections.  Its 96.7094% result therefore measures
a corner-start restriction plus changed downstream control flow, not removal
of the rule.  The non-monotonic interaction is large:

- `--no-cage-now`: 169,404/175,168;
- `--no-cage-now --no-entry4`: **174,053/175,168**.

The literal conclusion that no tested pair is removable remains true, but the
controls do not isolate the named rules.

### 8. The claimed quarter active-rule ablation contract is not implemented

Source says every active rule has an off switch
(`src/bin/krk_daniel.rs:2331-2340`), and the audit presents its table as one
rule off at a time (`docs/krk-quarter-method-audit.md:149-169`).  Setup, shrink,
and close-in have no true off switch:

- `QSETUPCAGE` swaps setup implementations and enables a historical branch;
- shrink controls alter gates or metrics;
- `QORD` changes the closing order.

The current evidence therefore cannot establish single-removal or
pair-removal behavior for all eight active rules.  The completed pair sweeps
cover advertised restore or variant controls, not these missing removals.

### 9. The exhaustive solver does not assert that controller output is legal

`full_solve()` enumerates legal roots, but accepts the result of `composed()`
and passes its destination directly to Black-reply generation
(`src/bin/krk_daniel.rs:3027-3059`).  Successor indexing at 3068-3084 likewise
uses the unchecked result.  There is no membership check against
`white_moves()`.  `allmoves_mode()` also emits unchecked outputs at 3109-3124.

A non-adjacent king transition or a rook transition through a blocker could
therefore contribute to a reported universal proof.  Destination-only reply
generation cannot reconstruct the missing path, and the official Python
validator samples only 400 roots.

This is a verifier defect rather than a current policy defect: the independent
review checked all 175,168 outputs from each shipped policy and found zero
illegal actions.

### 10. `krk_validate.py` still accepts unparsed and contradictory evidence

`only()` is an unanchored substring search
(`tools/krk_validate.py:42-47`), full stdout is never parsed as a complete
grammar (61-77), and the validation header parser reads only its first two
fields (81-87).  Controlled streams based on fresh real output all exited 0
after each of the following independent mutations:

- add an unrecognized diagnostic to exhaustive stdout;
- change the only percentage from 100.0000% to 0.0000%;
- change the advertised sample-failure count from 0 to 400;
- wrap the header in arbitrary text;
- replace the exact game discriminator with a longer token sharing its prefix.

This directly contradicts `docs/review5-response.md:63-69`.  The current real
stream is sound; the parser still does not prove that fact.

### 11. `krk_pgn.py` does not bind `NOMOVE` to a state or make it terminal

The parser accumulates actions and the status marker independently
(`tools/krk_pgn.py:83-94`).  Final validation at 165-176 checks only the allow
flag, result sign, and final non-mate state.  Controlled legal streams exited 0
when:

- the marker was asserted after one White action, hence on Black's turn;
- an action appeared after the marker;
- a state repeated once and the stream then diverged, while the rendered
  caption still claimed a repeating sequence.

Earlier complete White/Black action pairs must remain permissible because a
method can become undefined later.  The fix is to attach the marker to its
actual state, require a White-to-act boundary, forbid subsequent actions, and
require the terminal suffix to demonstrate the claimed cycle.

## P2 findings

### 12. The quarter close-in rule sometimes increases distance

The main rule says the white king approaches
(`docs/krk-quarter-method-audit.md:73`), and source comments say distance never
increases (`src/bin/krk_daniel.rs:2617-2625`).  The non-retreat filter is
actually enabled only by the retired `QNEARER=1` control at 2641-2647.

Across 3,744 attributed closing decisions:

- Chebyshev distance decreases in 2,840, stays equal in 896, and increases in
  **8**;
- Manhattan distance decreases in 3,592 and increases in **152**.

The document partly discloses that restoring the filter breaks 72 roots, but
the primary human rule remains false as written.

### 13. The Pass attack-safety key is a fourth dead or subsumed clause

The new prose faithfully describes `attack_proof` at
`src/bin/krk_daniel.rs:4152-4156`.  Removing that first sorting key while
retaining the distance keys changes **0/144** reachable Pass selections and
therefore 0/1,008 Pass roots.  Claims of exactly three free clauses at
`docs/krk-daniel-method-audit.md:153-165,190-195` and
`docs/review5-response.md:81-89,121-123` are incomplete.

### 14. A named method is not bound to its effective configuration or binary

Both wrappers inherit all environment variables and execute a relative,
unversioned binary (`tools/krk_validate.py:31-39`,
`tools/krk_pgn.py:14,65-70`).  Rust reads numerous `Q*` experiment variables
inside policy decisions.

A fresh documented variant changing 2,520 outputs and worsening the worst case
to 40 passed `krk_validate.py --daniel` as clean named-method evidence.  A
captured quarter stream also passed under a half-board-labelled wrapper call
because the stream contains no machine-checkable method/configuration identity.

The validator additionally checks only 400 distinct canonical starts, not the
advertised 200 uniform plus 200 longest composition.  A stream built from the
first 400 legal roots passed with the original sampling claim.  The current
Rust sample itself was independently reconstructed and is correct.

Shipped-method evidence should either sanitize recognized experiment variables
or emit and require an exact effective-configuration manifest, source revision,
and binary identity.

### 15. Raw FEN consumers accept states outside the audited domain

`parse_fen()` reads only piece placement and validates neither state fields nor
board legality (`src/bin/krk_daniel.rs:6471-6502`).  `qrule_mode()` adds no
scope gate at 5341-5375, and `game` normalizes accepted input to White-to-act,
clock zero at 3286-3294.

Fresh probes were accepted for a Black-to-act nonzero-clock record, malformed
board shape, and duplicate white kings.  The Python PGN wrapper protects its
own path; the directly documented `qrule` interface does not.

### 16. The fifty-move headline needs an explicit state qualification

The proof enumerates only `legal_wtm` board placements
(`src/bin/krk_daniel.rs:68-75,3027-3040`), generated records start at halfmove
clock zero, and `full` infers budget satisfaction from White-action count.

The published 100% results are correct for fresh-clock White-to-act roots.  They
do not prove conversion from arbitrary incoming FEN states with an already
consumed clock, and they do not enumerate Black-to-act roots.  This is an
evidence-boundary disclosure issue, not a failure of the fresh-clock result.

### 17. The quarter method's defining protection headline contradicts its own caveat

`docs/krk-quarter-method-audit.md:3-5` says the rook stays protected by the
white king.  Lines 109-115 later admit that every L first leg leaves the rook
unprotected and prove only non-capturability.

Fresh census confirms that all **72,640** L decisions end with king-rook
Chebyshev distance 2 through 7; zero are king-protected.  Because the detailed
section already gives the correct evidence, this is an internal definition
contradiction rather than a hidden executable defect.

### 18. Review 5's label and binding-writing cleanup remains incomplete

`docs/review5-response.md:105-113` says the method documents and source contain
none of the forbidden ambiguous forms.  The source still contains **31** such
tokens.  Several blanket substitutions also created incorrect referents at
`src/bin/krk_daniel.rs:3784,4151,4212,4263`.

The false corner label also remains in executable instrumentation:
`HNAMES` still says `entry: which corner cage` at source line 1447, and fresh
`--daniel full` prints it for 82,196 consultations.  Stale corner wording
survives in the half-board prose and provenance table as well.

The quarter document still contains action comparisons outside the complete
generated PGNs required by `CLAUDE.md`.  The response document itself also
contains prohibited ambiguous wording.

### 19. Several Review 5 documentation repairs are internally stale

- `docs/krk-quarter-method-audit.md:282` still explains the check rule using
  the cage gate even though that gate is opt-in and disabled when shipped.
- Lines 270-276 correctly list six restore controls that are nonzero today;
  lines 291-295 and 552-565 still say only three.
- Lines 595-598 say every quarter rule is Daniel-authored immediately after
  identifying the audit-authored Manhattan key.
- Lines 699-700 say `full` prints eleven choice points.  Source defines thirteen
  slots and prints only slots with nonzero consultations; shipped output has
  nine rows.
- Half-board source metadata says unverified branch labels are never reached by
  a tested configuration, but documented controls reach those labels in tens
  of thousands of roots.
- Census reproduction requires `fens.txt`, but no such corpus or canonical
  corpus generator is committed.

### 20. Regression coverage is not executable

`selftest()` at `src/bin/krk_daniel.rs:6358-6391` only prints computed values
beside references and contains no assertion.  It exits successfully even if
the root count, solvability count, or optimal distance changes.  The Rust
binary target currently reports **zero automated tests**.

The parser harnesses used to answer five review rounds are not committed as a
regression suite.  That omission is now material: the same fail-open classes
have survived repeated claims of repair.  Contradictory CLI modes are also
silently resolved by priority rather than rejected.

## Independently verified current results

Fresh isolated release build from the exact reviewed commit:

- legal White-to-act roots: **175,168**;
- `allmoves`: 175,168 exact records for each method, no missing or duplicate
  index, and **zero illegal actions**;
- `qrule` versus `allmoves`: zero selected-action disagreements for either
  shipped method;
- half-board independent graph: 660,148 Black-reply edges, zero unresolved
  roots, 175,168/175,168 conversion, mean **16.374**, worst **33**;
- quarter independent graph: 869,344 Black-reply edges, zero unresolved roots,
  175,168/175,168 conversion, mean **21.185**, worst **32**;
- both real 400-game samples matched an independent reconstruction of the
  advertised uniform-plus-longest selection and replayed cleanly;
- horizontal reflection, vertical reflection, and 180-degree covariance:
  zero mismatches for both methods;
- default depth/cut versus explicit 7/7: zero shipped-policy differences;
- current baseline action invariants: zero capturable-rook results, zero
  stalemates, and zero confined-line violations.

So the executable results at `060a330` are solid on their declared fresh-clock
White-to-act domain.  The blocking work is to make the written methods match
those executables, make every diagnostic control isolate the rule it names,
and make the official verifiers prove the complete stream and configuration
they report.
