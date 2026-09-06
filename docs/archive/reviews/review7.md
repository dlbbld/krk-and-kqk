# Review 7: `the-hard-work-claude-krvk` (Codex, 2026-08-24)

Remote head reviewed: `67b834dbe6277a5ecba8f3966ef75d88e78d154f`
(`Act on Codex review 6: twenty findings, twenty fixes`).

Verdict: **not clean.**  Both shipped executables still mate from every one of
the 175,168 legal White-to-act KRK roots with a fresh halfmove clock, and fresh
independent all-action/all-defence graphs reproduce both headline results.
However, the claim in `docs/review6-brief.md` that all twenty Review 6 findings
were fixed is false.  Several repairs are partial, the quarter policy change
invalidated dependent evidence that was not rerun, and a ground-up review found
two fundamental live branches that the written human methods still do not
describe truthfully.

The evidence boundary at this commit is therefore:

- **executable policies:** independently verified on the stated board-state
  domain;
- **human-readable methods:** not established, because the prose still does
  not reproduce live executable choices;
- **official evidence wrappers:** useful on the real streams, but not yet
  fail-closed against several contradictory or misidentified streams.

## P1 findings

### 1. Half-board `cage-now` does not require the king protection promised by the rule

The written method says `cage-now` sends the rook to a square protected by the
white king (`docs/krk-daniel-method-audit.md:64-65,100-102`).  The executable
label makes the same claim (`src/bin/krk_daniel.rs:501`).  The selector instead
requires only that the rook cannot be captured immediately and that the result
is not stalemate (`src/bin/krk_daniel.rs:4062-4117`, especially line 4071), and
the live call is at lines 2947-2957.

An independent candidate census over all **82,196** attributed `cage-now`
decisions found:

- selected destination protected by the white king: **9,144**;
- selected destination not protected by the white king: **73,052**;
- at least one protected cage candidate exists: **27,196**;
- the executable selects an unprotected candidate despite a protected one:
  **18,052**;
- no protected cage candidate exists: **55,000**.

Thus the published human rule neither reproduces nor even covers most of this
high-volume branch.  Either the rule must say non-capturable, with provenance
for that choice, or the executable must implement the stated king-protection
requirement and be proved again.

### 2. Half-board corner transfer preempts cage creation when a cage is available

The method lists `cage-now` first and says to build a cage as soon as one is
available (`docs/krk-daniel-method-audit.md:61-75`).  Source checks the special
corner transfer before calling the cage selector
(`src/bin/krk_daniel.rs:2947-2957`).

Across all **220** corner-transfer roots:

- an executable half-board cage candidate exists in **208**;
- a king-protected cage candidate exists in **80**;
- the selected corner transfer creates a half-board cage in **0**.

The existing 0/220 postcondition measurement is correct for the selected
transfer; it is not evidence that no cage was available.  The 80 protected
cases contradict even the narrowest reading of the stated priority.  The
written method needs an explicit higher-priority corner-flight exception, or
the executable order must change and be re-proved.

### 3. The quarter “confined to one line” predicate does not test actual confinement

Rule 6 says it applies once the black king is confined to one rank or file
(`docs/krk-quarter-method-audit.md:87-92`).  Source keys the branch from blind
rectangle bounds (`src/bin/krk_daniel.rs:2377-2385,2548-2589`); it does not
require an effective rook wall or a real cage.

An independent census of all **664** Rule 6 attributions found:

- **536** start with a real cage;
- **120** have the relevant rook wall blocked by the white king;
- **8** place the white king inside the would-be cage;
- every one of the 120 blocked-wall roots gives Black an immediate legal reply
  off the allegedly confined line, **280** such replies in total;
- real-cage state before/after the selected White action is
  `(true,true)=536`, `(false,true)=120`, `(false,false)=8`.

The selected king action soundly unblocks the wall and creates a cage in all
120 blocked roots.  That is a live cage-creation-by-king branch absent from the
human rule list, not the stated confinement rule.  The executable proof
survives; the claim that the executable implements the published method does
not.

### 4. The Wait repair made the quarter confinement rule removable, but the audit retains the old result

The response changed eight baseline quarter actions in the Wait selector.  It
did not rerun dependent ablations.  Fresh exhaustive removal of the confinement
rule and its associated line constraint now gives:

    QCONFINE=0 QOFFLINE=0
    175168/175168 = 100.0000%   mean 21.195   worst 32
    baseline-versus-control action delta 92

`docs/krk-quarter-method-audit.md:203,224-227,290-295,694` still reports
174,816/175,168, mean 21.202, and **352 loops**, and says the rule carries those
last roots.  Restoring the historical Wait selector reproduces that old result
exactly.  Under the confinement ablation the new selector changes 16 actions
and rescues all 352 roots.

The confinement rule is now length-only under the documented control, not
conversion-carrying.  This is a substantive provenance reversal caused by the
repair itself, and it demonstrates why every dependent ablation must be rerun
after a policy action changes.

### 5. The promised rule-removal contract remains unimplemented and was not relabelled

Review 6 found that setup, shrink and close-in lack true off controls, and that
`--no-cage-now` retains part of the named rule.  The response says the tables
were relabelled as controls rather than removals
(`docs/review6-brief.md:56-67`).  They were not:

- `docs/krk-quarter-method-audit.md:192-195` still says “One rule off at a
  time” and labels the column `rule off`;
- `docs/krk-daniel-method-audit.md:188-192` does the same;
- `src/bin/krk_daniel.rs:2338-2342` still says every active quarter rule has an
  off switch.

The underlying controls are unchanged.  The current tables therefore continue
to make a single-removal claim that the executable controls cannot establish.
This is the prior P1-8 finding, still open despite being reported fixed.

### 6. `krk_validate.py` accepts semantically contradictory exhaustive evidence

The new whole-line matching and known-line grammar correctly reject the five
Review 6 mutations.  The grammar at `tools/krk_validate.py:84-121` nevertheless
recognises shapes without validating the claims inside those shapes.
Controlled mutations of fresh real quarter output each exited **0**:

- change the reported illegal-output count from zero to nine;
- delete the legality line entirely;
- report nine no-action failures beside an overall failure count of zero;
- report a worst case of 99 and a broken budget status while the over-budget
  row remains zero;
- replace the histogram by impossible counts;
- append a fatal contradictory diagnostic behind the accepted
  `quarter rule` prefix.

The wrapper must require exactly one legality row with zero, reconcile the
failure breakdown and histogram with the summary, validate the worst/budget
fields, and replace wildcard diagnostic prefixes with a finite semantic
grammar.  Merely recognising a line shape is not fail-closed verification.

### 7. The validator still trusts the advertised 200+200 sample composition

The header parser now reads the promised counts
(`tools/krk_validate.py:129-143`), but the stream checks at lines 165-202 never
reconstruct which roots belong to either advertised half.

A controlled stream containing complete, legal, mating records for an
arbitrary first 400 roots passed under the unchanged “200 uniform plus 200
longest” header.  Only **1/400** starts overlapped the genuine quarter sample,
and the accepted substitute stream had longest length 31 rather than the
quarter worst of 32.

The current Rust-generated sample itself was reconstructed independently and
is correct.  The finding is that the official Python verifier does not prove
the composition it prints.  It must verify deterministic membership or stop
claiming that composition as independently checked.

### 8. `krk_pgn.py` still accepts a false no-action assertion

The Review 6 ordering repairs work: a status after a White action, an action
after status, and a repeat-then-diverge record all reject.  The new test at
`tools/krk_pgn.py:185-199` checks only that `NOMOVE` appears on a White-to-act
boundary, ends the record, has a negative child label, and does not end in
mate.

A controlled negative record containing immediate `NOMOVE` at a valid live
root exited **0** under `--allow-nomate`, even though the same reviewed policy
emits a complete mating game from that root.  The tool rendered the false local
claim as verified output.  Marker placement is now bound to a state; marker
truth is not.  The verifier needs to establish that the named controller is
actually undefined at that exact state before rendering the assertion.

## P2 findings

### 9. The second quarter Wait entry is “no admissible king action,” not “no king action”

`docs/krk-quarter-method-audit.md:99-117` and
`docs/review6-brief.md:14-25` explain the 12 residual Wait roots by saying the
king has no action at all.  Exact strict-selector reproduction does leave 12
undefined roots, but those roots have **52 legal king actions** in total, three
or seven per root:

- 16 keep the rook safe but immediately stalemate;
- 36 avoid stalemate but expose the rook;
- zero satisfy both universal constraints.

Source reaches Wait after filtering the close-in set through rook safety,
stalemate, guarding and line constraints
(`src/bin/krk_daniel.rs:2637-2655,2721-2773`).  The reproducible second entry is
therefore “no admissible king action after the method constraints,” not absence
of a legal king action.

### 10. The raw-FEN domain repair remains lossy

`qrule` now rejects Black-to-act input, nonzero halfmove clocks and some illegal
piece placements.  `parse_fen()` still keeps only the last occurrence of each
required piece and validates neither eight-rank/eight-file geometry nor a
complete state record (`src/bin/krk_daniel.rs:6584-6615`).  The `qrule` field
checks are conditional (`src/bin/krk_daniel.rs:5382-5401`).

Fresh probes received ordinary rule/action answers for each of these classes:

- placement-only input with no turn or clock fields;
- malformed board width;
- duplicate white king;
- extra white rook;
- castling rights in a KRK record;
- a truncated five-field record.

`game` is looser still: it accepts the same parsed placement and silently
re-emits a canonical fresh White-to-act state
(`src/bin/krk_daniel.rs:3316-3334`).  The Python PGN front end protects its own
path, but the directly documented raw interfaces remain outside the claimed
domain contract.

### 11. The new self-test is useful, but it is not the claimed regression suite

The added assertions are a real improvement: baseline `selftest` passes, and a
documented destructive environment perturbation now makes it exit 1.  The
coverage remains materially short of `docs/review6-brief.md:127-133`:

- `cargo test --release --bin krk_daniel` runs **zero tests**;
- no validator or PGN adversarial harness is committed;
- `selftest()` uses depth/cut **4/4**, while the official wrappers force **7/7**
  (`src/bin/krk_daniel.rs:6463-6489`);
- its means are rounded targets with a tolerance, not exact action-map or exact
  aggregate assertions;
- it contains no ablation checks, so the Wait/confinement regression above
  passed unnoticed;
- incompatible modes still exit 0 and resolve by priority, for example
  `selftest` with `full`, or `validate` with `qrule`
  (`src/bin/krk_daniel.rs:6795-6931`);
- `allmoves_mode()` still serialises controller output without the membership
  check added to `full_solve()` (`src/bin/krk_daniel.rs:3147-3163`).

The fresh build also emits eight nonfatal Rust warnings.  A durable regression
suite needs executable parser cases, action-map or digest expectations,
dependent ablations, explicit mode exclusivity, and the same configuration as
the official evidence path.

### 12. Named evidence still has no binary, method or effective-configuration identity

Environment sanitation now works for default named runs, and that repair is
verified.  Both wrappers still execute a relative unversioned binary
(`tools/krk_validate.py:32,46-53`; `tools/krk_pgn.py:16,78-83`) and emit no
source revision or effective-configuration manifest.  PGN headers at
`tools/krk_pgn.py:149-158` do not even identify which of the two methods made
the record.

A live experimental Wait variant run deliberately through `--keep-env`
produced the same generic headers as a baseline record.  Sanitation prevents an
accidental environment override; it does not bind the resulting artifact to a
method, configuration, binary or commit.  Review 6's P2-14 was only partly
fixed.

### 13. Quarter provenance and exact measurements remain stale

The main rule list now documents both setup selectors, which is a verified
repair.  The provenance section does not:

- the current-rook setup key is labelled audit-authored at
  `docs/krk-quarter-method-audit.md:66-69`;
- the L target ordinal is identified as unstated at lines 70-79;
- the Manhattan closing key is audit-authored at lines 647-676;
- the provenance table at lines 620-640 omits the first two;
- line 641 nevertheless says every rule is Daniel-authored;
- the open list at lines 736-743 omits all three live audit-authored selectors.

The Wait change also staled the waiting tie-break row: current exhaustive
action delta for `QWTIE=box` is **20**, not 28 as printed at lines 209 and 581;
the historical Wait selector restores 28.  Several means in the same table
differ by 0.001 after fresh measurement.  These are smaller than the
confinement reversal, but they confirm that the response did not rerun the
dependent evidence set.

### 14. Half-board labels, branch metadata and dead-clause accounting remain stale

The corrected `HNAMES` label is real, but `qrule` uses a separate table.
`hrule_name()` still labels all 220 corner transfers as a cage-now branch
(`src/bin/krk_daniel.rs:500,5420-5422`).

Source metadata says branches labelled `unverified` are not reached by tested
configurations (`src/bin/krk_daniel.rs:461-470`).  Documented controls reach
them extensively: the no-cage control reaches two such branch IDs in 220 and
10,332 roots, and pairing it with the no-entry control also reaches three more
in 10,332, 320 and 76,488 roots.

The inactive-clause count is also internally inconsistent.  The document names
the no-closer Pass fallback at `docs/krk-daniel-method-audit.md:58-60`, then the
fence fallback, Pass attack-safety key and corner-vacating branch at lines
170-181.  That is four inactive shipped clauses; adding the removed squeeze
clause gives five historically.  Lines 183-186 say four including squeeze,
while lines 211-216 revert to three active clauses and omit attack-safety.

Finally, the two methods use different executable cage predicates.  The strict
half-board predicate reports 0/220 cages after corner transfer, while the
generic predicate labelled as Daniel's cage definition reports 28/220.  The
response's unqualified 0/220 claim needs to name the half-board predicate and
must not be reused across the separate method boundary.

### 15. The binding-writing and reproduction cleanup is still incomplete

A case-insensitive whole-word census finds **21** ambiguous-pronoun forms
forbidden by `CLAUDE.md:4-17` in `src/bin/krk_daniel.rs`, plus two more in
`docs/review6-brief.md:123`.  At least 18 source-comment locations still contain
hand-written specific chess-action fragments rather than complete generated
PGNs, contrary to `CLAUDE.md:20-43`; representative locations include
`src/bin/krk_daniel.rs:441-443,927,2009-2010,2196,2260-2261,2464,2508,2652-2653,2726-2729,2818-2829`.

Other explicitly reported cleanup remains undone:

- `docs/krk-quarter-method-audit.md:754` still says eleven choice points;
  source declares 13 slots and shipped output prints nine nonzero rows;
- both method documents invoke an absent `fens.txt`
  (`docs/krk-quarter-method-audit.md:186` and
  `docs/krk-daniel-method-audit.md:316`) without a committed corpus or generator;
- the revised quarter headline calls the L route the systematic protection
  exception (`docs/krk-quarter-method-audit.md:3-8`), although 64 of 76 waiting
  actions also finish without king protection, as the detailed rule itself
  acknowledges at lines 107-109.

The response's blanket cleanup claim is therefore false, and several remaining
violations sit in the exact files changed to answer Review 6.

## Independently verified repairs and current results

Fresh isolated WSL release build from the exact reviewed commit:

- legal White-to-act roots: **175,168**;
- optimal solver: zero unsolved roots, worst **31 plies**;
- half-board all-defence graph: **660,148** Black-reply edges, zero immediate
  failures, zero unresolved roots, 175,168/175,168 conversion, exact mean
  **16.3739267**, worst **33**;
- quarter all-defence graph: **869,344** Black-reply edges, zero immediate
  failures, zero unresolved roots, 175,168/175,168 conversion, exact mean
  **21.185331**, worst **32**;
- each `allmoves` stream has 175,168 unique indexed records, no missing roots,
  no undefined output and **zero illegal selected actions**;
- each `qrule` census sums to 175,168 and agrees with `allmoves` on every
  selected action;
- horizontal reflection, vertical reflection and 180-degree rotation:
  **zero covariance mismatches** for either method;
- official Python validators: **400/400** verified for each method, with the
  actual advertised 200-uniform plus 200-longest membership, longest 33/32 and
  worst fresh halfmove clock 65/63;
- `selftest` passes; the new legality gate reports zero illegal controller
  outputs for both shipped policies.

The substantive Review 6 repairs that do verify independently are:

- the quarter Wait selector now prioritises qualifying actions; baseline versus
  its historical selector changes exactly **8** actions without changing the
  headline result;
- the two quarter setup selectors are now stated in the main rule list, and an
  independent direct-setup candidate reconstruction has zero disagreements;
- corner transfer is now present in the half-board rule list, and its selected
  action creates no half-board cage in all 220 attributed roots;
- the Manhattan diagnostic now reports only where its tuple field really is
  Manhattan, with the corrected 112/1,848 unresolved-choice attribution;
- the inversion, partial-cage control and missing true off-controls are
  disclosed in prose, although the table headings remain wrong;
- `full_solve()` now checks controller output membership, and both shipped maps
  pass exhaustively;
- the five Review 6 validator mutations and three PGN state-ordering mutations
  now reject;
- default wrapper runs sanitise experiment variables;
- both method documents now state the fresh-clock White-to-act evidence domain;
- `selftest` now contains real assertions and fails under the tested destructive
  environment perturbation.

These successes preserve confidence in the two executable conversion results.
They do not close the human-method or verifier findings above.
