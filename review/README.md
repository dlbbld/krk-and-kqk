# Method review artifacts

Earlier KQK reports and saved games use L1–L2 for the former phase-two
K1–K2, H1–H4 for phase-three F1–F4, and F1–F3 for phase-four T1–T3.
Those renamings did not change moves. Phase two subsequently changed to
K1–K3 on 2026-10-12; preserve the dates and scopes of the older reports.

## Publication readiness

- [publication-readiness.md](publication-readiness.md): standing gate established
  on 2026-10-07. Current status: **NOT READY FOR FURTHER PUBLICATION**. Historical
  technical reviews below do not automatically satisfy the two independent AI
  reviews, human practice, simplification and authorship requirements.

## Release verification

- [release-0.2.0-verification.md](release-0.2.0-verification.md):
  verification of the 0.2.0 release, **Three mating methods**.

## KQK research ideas

- [kqk-order-recheck.md](kqk-order-recheck.md): fresh verification of the
  adopted K1 knight-distance, K2 adjacency, K3 final-cage priority. All
  144,508 starts still mate, with a 32-move maximum. Clarifies that the earlier
  reversed-order repetition does not apply; phase two's Result now includes
  the final cage as well as knight distance.
- [kqk-knight-adjacent-finish-adoption.md](kqk-knight-adjacent-finish-adoption.md):
  adoption of K1 knight distance, K2 wall adjacency, K3 final cage, retaining
  open C1. All 144,508 starts mate; maxima remain 23/32, phase two takes
  at most three moves, and area minimisation is removed. Development work;
  independent publication review and human practice remain pending.
- [kqk-knight-adjacent-finish.md](kqk-knight-adjacent-finish.md): the original
  checked proposal and its per-start costs, subsequently adopted above.

- [kqk-three-rule-preparation.md](kqk-three-rule-preparation.md): open C1,
  final-cage K1, adjacent-wall K2 without crossing, and knight-distance K3.
  K2 records knight completion before Black replies. The timing repair works,
  but K2 still admits a legal repetition; 82,008 starts lose the guarantee.
  Historical proposal, superseded by knight-distance K1 first on 2026-10-12.
  Its repetition does not apply to the adopted order: K1 supplies Qf6 there.
- [kqk-f4-adoption.md](kqk-f4-adoption.md): Daniel's 2026-10-10 adoption of
  any king step outside the cage, with current implementation verification.
- [kqk-diagonal-follow-statistics.md](kqk-diagonal-follow-statistics.md): follow-up
  distinguishes local first-move costs, longest-line improvements and illustrative
  mean-game models. Recommends retaining F3 freedom with a qualified optional tip
  for now; F3 remains open. These statistics use the earlier F4 distance rule.
- [kqk-diagonal-follow.md](kqk-diagonal-follow.md): development comparison of
  preferring the unique diagonal F3 choice, retaining F4 at `97f4ad4`. All starts
  mate; phase-three/overall maxima improve from 23/32 to 17/25 White moves.
  Every two-choice F3 position has one diagonal and one straight move. Not adopted.
- [kqk-f4-king-freedom.md](kqk-f4-king-freedom.md): development F4 comparison
  at `97f4ad4`. Any king step outside the cage preserves guaranteed mate and
  the 23/32-move phase-three/overall bounds; mean longest-line cost is 0.370
  White moves, with up to six extra moves for individual starts. Subsequently
  adopted; the original comparison is preserved at research commit `1931ae7`.
- [kqk-corner-final-cage-research.md](kqk-corner-final-cage-research.md): retained
  proposal from 2026-10-08 for mate in one or a final cage within two queen moves
  from every legal corner start. Specific plans checked; not adopted instructions.
- [kqk-phase-two-validity.md](kqk-phase-two-validity.md): dropping the two-square
  condition from phase-two L1 destinations admits 4,752 stalemating moves from
  4,336 current states. The existing valid L-cage definition is retained.

## KQK structure

- [kqk-module-extraction.md](kqk-module-extraction.md): method and executable
  support modules separated; history comments removed. Static comparison and
  compilation only, without running harnesses or measurements.

## KQK review

- [kqk-cage-size.md](kqk-cage-size.md): current definition uses interior cage
  size greater than two; K2 minimises that size. Resolves the four-picture
  omission, checks all 80,980 safe cages and all 171,108 reachable states;
  maximum remains 32 White moves.
- [kqk-geometric-valid-cage.md](kqk-geometric-valid-cage.md): historical proposal
  for the four-picture definition, superseded by interior cage size.
  Its four pictures omitted the size-one corner cages identified in review09.
- [kqk-qc7-stalemate.md](kqk-qc7-stalemate.md): Daniel's C1-to-L1 corner
  stalemate example. The existing validity condition rejects Qc7, but was
  too easy to miss in L1's local wording. L1 and H3 now state it explicitly;
  the verified alternative uses L2 Qd7 and reaches mate in four White moves.
- [review08-h4-response.md](review08-h4-response.md): current KQK verification
  at source identity `297686c4823b6456`. H4 reduces king distance if possible,
  otherwise keeps it unchanged. All legal starts still mate; maximum 32 White
  moves, mean longest line 14.295983613. Includes full instruction alignment
  and independent graph replay.
- [review08-h1-response.md](review08-h1-response.md): preceding KQK verification
  at source identity `2a7f279ef2bdb9ce`. Adopts H1 as one queen step towards
  the nearest edge, scopes the guarantee to reachable phase three, and confirms
  the complete graph is unchanged. Includes the dedicated geometry comparison
  and fresh full instruction alignment.
- [kqk-corner-finish.md](kqk-corner-finish.md): preceding KQK verification
  at source identity `3862b13d949db253`. H1 is corner-only; non-corner Follow
  retains both finishing and continuing moves where available.
- [kqk-knight-distance.md](kqk-knight-distance.md): historical KQK verification
  at runtime source identity `c8f7fee9c367a45f`. Replaces the L-cage terminology
  with queen knight distance and an explicit valid-cage requirement. Includes
  the complete measurement of Follow's effect on cage size.
- [review07-response.md](review07-response.md): historical KQK verification at
  runtime source identity `468bdfef82c6653f`. L3/L4 removed; Q1 plays mate in one.
  All legal starts mate under every permitted continuation. Includes the
  independent instruction comparison, graph replay and 400 game checks.
- [review07_check.py](review07_check.py): independent comparison of every
  reachable KQK state's complete instructed move set and next phase.
  After a release build, run `python review/review07_check.py`.
- [review15.md](review15.md): ground-up review of the rewritten **half-board** method at
  **e5dbc0c**, source identity `3e945755b421909b`. One serious defect: FR0 and FF0, the
  newly adopted optional optimization, no longer state that the rook must not be
  capturable on its new square. The implementation still enforces it, but following the
  rule text as written loses the rook — **124,152 of 175,168 starts stop mating**, e.g.
  Ka1 Ra2 against Kd3, where FR0 as worded names Rc2 and Black takes it. The clause was
  in the previous CR1 wording and now survives only in the explanations, as a permission
  rather than a requirement. Everything else checks out: both the base method and the
  optimization agree with an implementation written from the document on 241,680 and
  240,880 states with zero differences, 47 and 31 are exact, and the two corner sequences
  are exact over all 56 starts. FR4/FF4 rely on "opposition", defined only inside an
  example. Not independent evidence for the publication gate.
  **Response, 2026-10-14:** R15-1 and R15-2 addressed. FR0/FF0 now explicitly
  choose the smallest qualifying cage on a square where the rook cannot be
  captured; opposition is defined under The words for both directions.
  The independent checker agrees on all 241,680 ordinary base states and
  240,880 optimized states; both sets of 56 corner starts pass. All four
  half-board Rust tests and 40 documented examples pass in Ubuntu/WSL.
  Runtime source `3e945755b421909b` is unchanged, retaining the 47/31 bounds.
  The capture mechanism was re-derived independently: Ka1/Ra2 vs Kd3 must
  use Kb1, Ka1/Ra2 vs Ke3 switches to safe Rc2 rather than capturable Rd2,
  and Ke1/Ra2 vs Kg3 permits guarded Rf2. The regression covers all eight
  symmetries. In the first example FR1 cannot tighten, despite the review's
  sentence saying it can. The checker's final unsafe comparison remains a
  counterfactual of the old wording: 6,408 optimized states are reproduced;
  the reviewer's unsafe patched-build audit was not rerun for this correction.
- [review15_check.py](review15_check.py): review15's reproducible checks, independent of
  `src/half.rs`. Run `./target/release/krk_daniel --half graph > /tmp/h.tsv` then
  `python review/review15_check.py /tmp/h.tsv`, and again with `--half-optimized` and the
  `optimized` argument.
- [review14.md](review14.md): ground-up review of the **half-board** method at
  **1647a62**, source identity `b7a958e86f1a9c91` — the method no earlier review of mine
  had covered. All sixteen rules agree with the implementation on all 242,624 ordinary
  states and 307,064 rule-and-move pairs, checked against an implementation written from
  the document's wording; every claim in "Why the method works" holds and the Q1 sequence
  is exact over its 56 starts. No defect. The major finding is about measurement: the
  47-move maximum is the worst case for a player who declines every optional switch.
  Removing the switch leaves 47 and the mean unchanged to nine decimals, yet taking the
  switches mates within **31** against any defence, shortening the best line in 125,960
  of 175,168 starts. A maximum over permitted choices cannot see the value of an optional
  rule, only its cost. Corrected after Daniel's challenge: making the switch compulsory
  gives **31** for every permitted choice, not the 58 first reported, which came from a
  faulty patch. A switch is never worse than declining in any of the 11,896 positions that
  offer both, so the 47 is the price of the licence to decline. Not independent evidence
  for the publication gate.
- [review14_check.py](review14_check.py): review14's reproducible checks, independent of
  `src/half.rs`. Run `./target/release/krk_daniel --half graph > /tmp/h.tsv` then
  `python review/review14_check.py /tmp/h.tsv`.
- [review13.md](review13.md): review of the quarter-board revision at **3a06eab**,
  source identity `2fc49d89230d477f`. All twenty-one rules agree with the implementation
  on all 180,048 states and 528,616 White choices, checked against an implementation
  written from the new document alone. Every review12 finding is addressed; the mating
  task's whole-task budget closes Q12-1 in the stronger direction, because the
  implementation now returns every move the licence allows rather than only the shortest.
  Phase three is forced except for one two-way choice in R5, and the explanation's claim
  that a non-crossing shrink uses one axis and the farthest move along it selects the
  minimum holds in all 6,720 R1 states. R5's king-distance comparison never discriminates
  in any legal position, so it can be dropped at no cost. B4 still presupposes a shared
  line. The non-crossing restriction accounts for the whole 33 to 36 rise and 0.88 of the
  1.13-move mean rise. Not independent evidence for the publication gate.
- [review13_check.py](review13_check.py): review13's reproducible checks, independent of
  `src/quarter.rs`. Run `./target/release/krk_daniel --quarter graph > /tmp/q.tsv` then
  `python review/review13_check.py /tmp/q.tsv`.
- [review12.md](review12.md): ground-up re-review of the **quarter-board** method at
  **de8e0d6**, source identity `b7a958e86f1a9c91`. All eighteen ordinary rules agree with
  the implementation on all 178,044 states and 472,288 White choices, checked against an
  implementation written from the document's wording; every worked example and all ten
  Q-table rows are correct. One defect: "find and play the mate in at most three moves"
  is unsound read one move at a time — 3,216 starts stop mating, with a two-move shuffle
  from Kc1/Rd1 against Ka1 — while the implementation plays only the shortest mate and so
  is narrower than the document in 1,628 of the 1,824 Quick positions. Also: the phases
  state no goals although the procedure refers to them, phases one to four state no move
  bounds (2, 2, 27, 12), three invariants are relied on but unstated, and C2's
  smallest-cage requirement can be dropped for 0.42 moves in the mean with the 33-move
  maximum unchanged. Not independent evidence for the publication gate.
- [review12_check.py](review12_check.py): review12's reproducible checks, independent of
  `src/quarter.rs`. Run `./target/release/krk_daniel --quarter graph > /tmp/q.tsv` then
  `python review/review12_check.py /tmp/q.tsv`.
- [review11.md](review11.md): review of **b7c7c66** on 12 October 2026 at source
  identity `4551d43e2955e6a7` — adjacency instead of area in phase two. The document
  and the implementation agree on all 193,772 states and 520,928 White choices, checked
  against an implementation written from the document's wording. Dropping the
  smallest-cage requirement costs nothing in the worst case and 0.063 moves in the mean,
  and every claim in the new phase-two explanation holds: K2 never reaches knight
  distance, K3 is unique with Black in a corner in all 2,848 states, and the three-move
  bound is tight. No defect. Counting now survives only in the valid-cage definition,
  where the corner picture is an exact substitute (zero disagreements over all 80,980
  cage placements). Skipping the entry check after K2 costs 0.007 moves. Not independent
  evidence for the publication gate.
- [review11_check.py](review11_check.py): review11's reproducible checks, independent of
  `src/kqk.rs`. After a release build, run `python review/review11_check.py`.
- [review10.md](review10.md): ground-up re-review of **cc439eb** at source identity
  `296768064c0f1e99`. The document and the implementation agree on all 171,108 states
  and 474,760 White choices, checked against an implementation written from the
  document's wording alone. The interior cage size is an exact restatement of the
  retired two-unattacked-square rule over all 80,980 cage placements, and the per-rule
  continuations close review08's R8-1 and review09's R9-1. One regression: "How to
  perform the instructions" no longer says that a phase's rules are tried in order or
  that a rule may permit several moves, and rule order decides the move in over 150,000
  states. One simplification candidate: merging phases two and three, with F1 given the
  scope the document already states, keeps every start mating and shortens the method
  to a 30-move maximum with four phases and thirteen rules. Not independent evidence
  for the publication gate.
- [review10_check.py](review10_check.py): review10's reproducible checks, independent
  of `src/kqk.rs`. After a release build, run `python review/review10_check.py`.
- [review10-response.md](review10-response.md): R10-1/R10-2 wording corrections
  adopted, phase merger declined, and the shared K1/F3 queen-move test verified.
  F3 can start off knight distance; K2 can occur twice during preparation.
  The labels remain K1 and F3 while the naming question is open.
- [review09.md](review09.md): re-review of **fc9f1cd** on 9 October 2026 at source
  identity `297686c4823b6456`, after the review08 adoptions. H4 by king distance, H1
  as an explicit one-square step and queen safety inside the cage definition are
  re-verified and clean, with the maximum unchanged at 32 White moves. The
  four-picture valid-cage wording is **not** equivalent to the implementation: it
  omits the picture with the queen diagonally next to the enclosed corner, which is
  mate, so the document permits a mate the method never plays in 80 legal positions,
  64 of them requiring it. The exact enclosed-corner restatement already recorded in
  [kqk-geometric-valid-cage.md](kqk-geometric-valid-cage.md) agrees with the
  implementation in all 80,980 cage placements. R8-1 remains open and the new
  phase-two example demonstrates it. Not independent evidence for the publication gate.
- [review09_check.py](review09_check.py): review09's reproducible checks — the three
  readings of cage validity, the 80 divergent positions, the pictures over every legal
  king placement, the new H1's scope and the phase-two example. After a release build,
  run `python review/review09_check.py`.
- [review08.md](review08.md): review of **87f5238** on 9 October 2026 — the KQK
  instructions, the implementation and what is left to simplify, at source identity
  `3862b13d949db253`. The verdict is that the method is correct and the code follows
  the instructions, with every self-claim and both tables re-derived exhaustively.
  One instruction defect: the phase-advance procedure does not say when a phase goal
  is re-examined, so a literal reader can abandon a finished final cage. One unscoped
  claim: H1's uniqueness holds in reachable phase three, not in every position meeting
  its stated condition. The final cage is shown to have exactly one shape, which lets
  H1 become a one-square step with a bit-identical graph. Measured candidates: marching
  by king distance removes Manhattan distance from the method at the same 32-move
  maximum, and defining the valid cage as "Black is not in check and still has a move"
  costs one worst-case move. Not independent evidence for the publication gate.
- [review08_check.py](review08_check.py) and
  [review08_variants.py](review08_variants.py): review08's reproducible checks and
  its seven instruction experiments. After a release build, run
  `python review/review08_check.py`. The variant runner targets the reviewed
  sources at `d623e12`, before the adopted H1 step; from that version run
  `python review/review08_variants.py`;
  the second builds throw-away copies of `src/` and changes no repository file.
- [review07.md](review07.md): review of **2d53abb** on 6 October 2026 — the reworked
  five-phase KQK method read against `docs/kqk-cage-knight-method.md`, rule by rule. The
  verdict is that the code follows the instructions, and review06's R6-1 is fixed by
  stating the crossing restriction per rule rather than globally. Four findings: L3 and L4
  decide nothing, Q1's explanation and its rule disagree over preferring the mate in one,
  four of the five new KQK verification reports are superseded and none of the five is
  indexed, and "opposition" is undefined. The current report's figures were reproduced at
  its source identity. Report modes and read-only programs only: no harness, no
  validator, no `cargo test`, no doc gates.

### Historical KQK verification

These reports and review07's response describe earlier implementations. Their source identities come
from the reports' own headers; three entries in review07's identity table
were misassigned, as corrected in [the response](review07-response.md#r7-3-verification-records).

- [kqk-smallest-shrink-verification.md](kqk-smallest-shrink-verification.md):
  `846b6a64774e8692`; L2 chooses the smallest eligible cage and keeps all ties.
  Predates final-cage priority in phase three.
- [kqk-final-cage-priority.md](kqk-final-cage-priority.md):
  `3b7b4fc144d49b37`; gives building the final cage priority and groups the
  L-cage moves under H2. Includes the edge-restoration exception and exhaustive
  instruction alignment and graph replay. Predates removing H1's redundant
  crossing condition.
- [kqk-h1-simplification.md](kqk-h1-simplification.md):
  `1e7cc6cccea55433`; removes H1's redundant crossing condition. Every exported
  state, choice, reply and value is identical to its preceding implementation.
  Predates separating inversion from ordinary L-cage moves.
- [kqk-l-cage-inversion.md](kqk-l-cage-inversion.md):
  `22e6b808595d787c`; separates inversion from ordinary L-cage moves and combines
  the king steps. Includes full instruction alignment, graph replay and comparison
  with its preceding method. Predates the queen-knight-distance terminology.
- [kqk-q1-verification.md](kqk-q1-verification.md):
  `58c9b6dc80cdd96a`; Q1 allowed mates within two moves.
- [kqk-five-phase-verification.md](kqk-five-phase-verification.md):
  `065fcd1b73b1a5a0`.
- [kqk-phase-verification.md](kqk-phase-verification.md):
  `f72804aa13240bfd`.
- [kqk-cage-size-verification.md](kqk-cage-size-verification.md):
  `9c6dea06582f61fa`.
- [kqk-no-shortcut-verification.md](kqk-no-shortcut-verification.md):
  `c6bca63ecd91d6b0`; records eight failing starts.

## All three methods

- [review06-response.md](review06-response.md): findings checked and addressed,
  followed by the full current-source harness, complete graph replay for all
  three methods and matching native Windows measurements.

- [review06.md](review06.md): review of **f259dd8** on 5 October 2026 — all three
  methods read against their instruction documents, rule by rule, asking whether the
  code states what the instructions state. The verdict is that it does. Four
  findings; the substantive one is that KQK's C1 permits crossing queen moves the
  instructions forbid, where the code is right and the document needs the clause.
  The documents' own figures were reproduced at this source identity rather than
  taken from a record. Report modes and read-only programs only: no harness, no
  validator, no `cargo test`, no doc gates.

## Half-board optional switch

- [krk-half-optional-optimization.md](krk-half-optional-optimization.md): core
  instructions omit switches; the separate FR0/FF0 extension checks them first.
  All 175,168 starts mate in both variants; maximum 47 → 31 White moves.
  [Reproducer](krk_half_optional_optimization_check.py) and
  [results](krk-half-optional-optimization-results.json).

- [krk-half-no-switch.md](krk-half-no-switch.md): declining every optional
  switch preserves every starting bound, all 175,168 starts and maximum 47.
  Researched on 2026-10-13; subsequently adopted as the core without switches.
  Reproducer:
  [krk_half_no_switch_check.py](krk_half_no_switch_check.py).

## Half-board waiting simplification

- [krk-half-wait-edge-adoption.md](krk-half-wait-edge-adoption.md): CR7/CR8
  merged on 2026-10-13; CF6 uses the same edge-or-inward pattern. All 2,016
  waiting choices and the complete move graph remain unchanged, maximum 47.
  Reproducer: [krk_half_wait_edge_adoption_check.py](krk_half_wait_edge_adoption_check.py).

## Half-board target and continuations

- [krk-half-target-and-continuations.md](krk-half-target-and-continuations.md):
  king-target definitions and CF4 continuation checked on 2026-10-13.
  Any safe Chebyshev reduction raises the maximum to 59; CF4-to-CF5 loses
  universal mate from 100,988 starts. Retain the current approach and CF4-to-CF1.
  Reproducer: [krk_half_target_check.py](krk_half_target_check.py).

## Quarter-board review

- [krk-quarter-r5-adoption.md](krk-quarter-r5-adoption.md): adopt guarded
  orthogonal R5; retain visual R3/R4. Geometry and the forced-move property
  stay in the explanations. B4's explanation simply states the shared-line
  fact. Addresses review13's R13-2/R13-3/R13-4. Full graph unchanged except
  source identity and R5 title; all starts mate, maximum 36; 60 WSL tests pass.
- [krk-quarter-r5-equal-targets.md](krk-quarter-r5-equal-targets.md): all 1,600
  R5 positions have both targets at king distance two. R5's exact two choices
  are the guarded orthogonal king steps; the nearer-target comparison is
  unnecessary. Adopted in the R5 response above on 2026-10-13.
- [krk-quarter-minimum-manhattan.md](krk-quarter-minimum-manhattan.md): choosing
  the guarded king step with smallest Manhattan distance exactly reproduces
  R3–R5 in all 3,520 applicable boards. All starts mate; maximum 36 and mean
  longest line 24.957, with every starting bound unchanged. Complete independent
  graph and separate WSL executable agree. Research awaiting adoption.
- [krk-quarter-manhattan-fallback.md](krk-quarter-manhattan-fallback.md): reduce,
  otherwise keep, otherwise increase, without minimising within a category,
  fills move gaps but still permits cycles from 166,192 starts. A counterexample
  explains the extra precision needed by the minimum-distance rule.
- [krk-quarter-manhattan-distance.md](krk-quarter-manhattan-distance.md):
  the guarded reduce-or-keep rule using Manhattan distance supplies no move
  in 480 reachable method states. Only 8,976 starts retain universal mate.
  Independent graph and separate WSL runtime agree; full-game counterexample
  retained. No rule change.
- [krk-quarter-rook-route-distance.md](krk-quarter-rook-route-distance.md):
  shortest king routes exclude the rook's square; verified by exhaustive
  BFS/formula comparison. The guarded reduce-or-keep rule still permits
  cycles from 166,224 starts. Independent graph and separate WSL executable
  agree; new counterexample PGNs retained. No rule change.
- [krk-quarter-king-distance-fallback.md](krk-quarter-king-distance-fallback.md):
  clarified guarded king rule reduces distance if possible, otherwise keeps it
  unchanged. It supplies moves but admits cycles from 166,224 of 175,168 starts.
  The complete independent graph agrees with a separate WSL executable;
  short and full-game counterexample PGNs are retained. No rule change.
- [krk-quarter-king-distance.md](krk-quarter-king-distance.md): the proposed
  strict reduction of king distance to Black, keeping the rook guarded,
  supplies no move in 800 of the 3,520 positions where adopted R1 cannot
  shrink. Includes a counterexample checked with python-chess. No rule change.
- [krk-quarter-noncrossing-adoption.md](krk-quarter-noncrossing-adoption.md):
  adopted R1 selects the smallest cage without crossing Black's rank or file;
  crossing is excluded from optional tips. Instructions and runtime agree
  on every move, reply and remembered successor. All 175,168 starts mate,
  maximum 36 and mean longest line 24.957; 60 tests pass under WSL.
- [krk-quarter-smallest-shrink.md](krk-quarter-smallest-shrink.md): R1 always
  chooses the smallest cage, with crossings allowed. Every start mates;
  maximum remains 33 and mean longest line falls to 24.074. Improves 27,012
  starting bounds, worsens none. The complete independent graph matches a
  separate WSL executable; a 33-move PGN is retained. Research only.
- [krk-quarter-noncrossing-shrink.md](krk-quarter-noncrossing-shrink.md):
  measure R1 choosing the smallest cage without crossing Black's rank/file.
  Every start still mates; maximum rises from 33 to 36. Crossing-only shrinks
  exist in 480 positions; none also offers a non-crossing shrink. An optional
  crossing shortcut retains the 36-move universal bound. The primary variant
  agrees completely with a separate WSL runtime; longest PGNs are retained.
- [krk-quarter-five-reduction-rules.md](krk-quarter-five-reduction-rules.md):
  the former R2 is split into R2–R5, with two shrink targets defined once.
  R3 continues directly to R2; restoration is unique in all 1,392 cases.
  R1 and R2 explicitly exit to phase four when appropriate. Independent
  instruction alignment covers every move and reply; all 175,168 starts
  mate, maximum 33, and 60 tests pass under WSL.
- [krk-quarter-guarded-cage.md](krk-quarter-guarded-cage.md): cages require a
  guarded rook; C2/B2/B3/R1 no longer repeat that requirement. B/R/FR/FF
  continuations and MR2/MF2's mating follow-ups are explicit. The entire
  graph is unchanged; all 175,168 starts still mate, maximum 33. Remaining
  completion cases require the general phase-Result check; 60 tests pass.
- [krk-quarter-open-cage-task.md](krk-quarter-open-cage-task.md): C2 permits
  any guarded cage; Q1–Q3 and C1/B1 share a complete mating task of at most
  three White moves. The controller keeps a decreasing allowance and permits
  every bounded sequence. All 175,168 starts mate, maximum 33; 59 tests pass.
  Phase Results and Information are added; detailed ordinary continuations
  remain a later refinement.
- [krk-quarter-phase-zero-connection.md](krk-quarter-phase-zero-connection.md):
  phase-zero wording, C2 cage-building/C3 connection split and C4 preparation,
  with shorter instruction-reading guidance aligned with KQK. Every permitted
  move, reply, remembered state and mating bound is preserved: all 175,168
  starts mate, maximum 33 White moves. C4 must retain its C1 opposition check.
- [review05-response.md](review05-response.md): each finding checked against
  the current instructions and code; remaining stale comments removed.
  Static inspection and compilation only.

- [provisional-verification.md](provisional-verification.md): complete current-source
  verification of all three methods, including every permitted choice and reply.
- [quarter-verification.md](quarter-verification.md): the preceding exhaustive
  instruction comparison, all-choice measurement, independent replay and
  counterexamples. The code matches the instructions, but 1,392 starts admit
  stalemate. The proposed Q1 continuation is measured separately and awaits
  Daniel's instruction decision at that time. This is a historical report.
- [quarter-instruction-alignment.md](quarter-instruction-alignment.md): the
  changes published before harness execution was authorised.

- [review05.md](review05.md): review of **7c707ae** on 3 October 2026 — the rebuilt
  quarter-board method read against `docs/krk-quarter-board-method.md`, rule by rule,
  to answer one question: does the code state what the instructions state?  Static
  only, by instruction: no harness, no validator, no audit run, and the three claims
  that need a measurement are listed as such rather than guessed at.  Nine findings;
  the structural one is that the document's first instruction, the check before the
  first move, was not in the audited path at all.  **Historical**: the branch has since
  moved to 47ab880 and several findings are addressed there.
- [review04-instruction.md](review04-instruction.md): the instruction for the
  review of **abe36ee** — the split of the two methods, the quarter-board rules
  written out, the multi-valued audit, and Daniel's ruling of 2026-09-30.  It is
  an instruction, not a report: no findings yet.

## Re-review of the response

- [review02.md](review02.md): re-review at **afc40e0** on 28 September 2026. Findings 1–4 were closed; finding 5's remaining stale summaries were subsequently corrected and verified in [review02-response.md](../review-process/review02-response.md).
- [review02_hint_check.py](review02_hint_check.py): exhaustive assertion that both current stateful hints are exactly the expected restrictions of the base method. Run `python review/review02_hint_check.py` after building `krk_daniel` in release mode. It needs `rustc`, creates a temporary diagnostic under ignored `target/`, and never edits production source. It checks the current checkout, rather than the frozen b22be3c snapshot.

## Original review

This folder contains the review of commit **b22be3c**, performed on 27 September 2026:

- [review01.md](review01.md): findings, measurements, and scope.
- [review_b22be3c.py](review_b22be3c.py): independent direct-coordinate interpretation of the ordinary rules, exhaustive action-set comparison, and python-chess verification of Q1, including its ambiguous final destination.
- [review_b22be3c_hint.rs](review_b22be3c_hint.rs): snapshot of the reviewed audit source with a reviewer-only diagnostic entry point and a stateful two-line hint restricted to switches actually offered by the base method.

The review is historical: later fixes do not change what was measured at b22be3c. The Rust file preserves the reviewed implementation rather than following subsequent changes to `krk_multi.rs`. Its inherited comments describe that implementation; the diagnostic `main` at the end is the actual entry point.

## Running the checks

Use a separate checkout of **b22be3c** and copy this `review/` folder into its repository root. Do not reset a working checkout containing other work. Run the commands below from that separate repository root. Prerequisites are Rust/Cargo and Python with `python-chess` installed (the original independent check used chess module version 1.11.2).

Start with a fresh terminal without policy-override environment variables such as `AXIS`, `SWITCH`, `Q1`, `KING`, `ENTRY`, `PROSE`, `STALE`, or `CAGE` set. Overrides can change the policy being measured.

```powershell
cargo build --release --bin krk_daniel --bin krk_multi
python review/review_b22be3c.py
rustc --edition=2024 -O review/review_b22be3c_hint.rs -o target/release/review_b22be3c_hint.exe
./target/release/review_b22be3c_hint.exe
```

On Linux/macOS omit `.exe` from the Rust output and executable name; the Python checker selects the platform's binary name automatically. The diagnostic executable must remain beside `krk_daniel` in `target/release`, because it invokes that binary for the fallback action map.

Expected main results at the reviewed revision:

- Python: 275,472 compared states, zero differences; 48 verified Q1 mates; 40 legal non-mating alternatives under the ambiguous final-step interpretation.
- Rust: 3,600 stateless positions with a hint move excluded by the base policy; corrected reviewer-only stateful hint 189,968/189,968 mating states, mean 19.249095, maximum 39 White moves.

The other reproduced checks use the repository's existing `krk_multi` commands listed in the report, including `audit-stateful`, `prose-solve`, `prose-cmp`, `corner-series`, `stale-entry`, `tighten-cmp`, and `cage-time-free`.

Paths in the two scripts were made repository-relative when publishing them. Their rule logic was not changed. Generated binaries, Python caches, and duplicate local report copies are not review source artifacts and are not included.
