# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).
Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

## Round-two wording follow-up (2026-10-25)

Daniel approved and implemented O1, O2, O4, O5 and O6. KRK quarter-board's
reduction rules are R1–R4, and R2's rook restoration explicitly keeps the
same corner. KQK half-board's far-edge moves name the black king's file/rank.
Knight approach C2 makes the after-Black test explicit; F2 says "Black's
king" and its explanation includes the two-square Qa4–c4 example.
The [adoption record](decisions/round-two-wording-followup.md) records the
scope and focused checks.

- [ ] O8 remains pending by Daniel's explicit instruction: glossary and
  vocabulary work, including "available square", "free corner", "bordering
  edge", "inward", the two square-safety phrasings and the plan's cage names.
  Coordinate this with the shared-vocabulary task below. O3's introductory
  target wording, O7's 2×2 explanation and O9's optional guarantee sentence
  were not approved by this request.

## After the upcoming release: KQK Knight Push

- [ ] Deferred plan from Daniel, 2026-10-25: finish the current review
  findings and complete the upcoming release under the existing release
  policy first. Only afterwards begin developing **KQK Knight Push** for
  a later release. This task does not start that investigation now.
- [ ] Develop queen-led confinement: push Black along a rank cage or file
  cage towards the final cage, then bring our king to support mate. Explore
  using the queen's knight-distance geometry to make progress without the
  king-assisted shrinking inherited from the rook methods. Aim to avoid
  the cage reopening permitted by the current knight approach. These are
  design goals, not adopted playing instructions or established guarantees.
- [ ] Resolve preparation and interference cases, including White Kb1/Qa2
  against Kb4. Daniel suggests the inward queen preparation already seen
  in knight approach as a possible technique; its exact rule is undecided.
- [ ] Once the rules are specified, check every permitted choice and Black
  reply, termination, draw limits and player burden. Compare the result
  with all three existing queen methods. If successful, Knight Push is
  intended to replace KQK half-board, KQK quarter-board and KQK knight
  approach. This is conditional future work, not permission to remove or
  alter those methods now. The KRK methods are outside that replacement.

Daniel's supplied game and variations, retained as input for that later
work. These examples do not establish a complete method or a universal bound:

```pgn
[FEN "8/8/8/8/8/8/3k4/QK6 w - - 0 1"]

1. Qa8 Kd3
(1... Kd1 2. Qc8 Kd2 3. Qc4 Ke3 4. Qd5 Kf4 5. Qe6 Kg5
6. Qf7 Kh6 7. Qg8 Kh5 8. Qg7 Kh4 9. Qg6 Kh3 10. Qg5 Kh2
11. Qg4 Kh1 12. Kc2 Kh2 13. Kd2 Kh1 14. Ke2 Kh2 15. Kf2 Kh1
16. Qg2#)
(1... Kc3 2. Qa2 Kb4 3. Qc2 Ka3 4. Qb2+ Ka4 5. Kc2 Ka5
6. Qb3 Ka6 7. Qb4 Ka7 8. Qb5 Ka8 9. Kc3 Ka7 10. Kc4 Ka8
11. Kc5 Ka7 12. Kc6 Ka8 13. Qb7#)
2. Qc8 Kd4 3. Qc6 Kd3 4. Qc5 Kd2 5. Qc4 Kd1 6. Qc3 Ke2
7. Qd4 Ke1 8. Qd3 Kf2 9. Qe4 Kf1 10. Qe3 Kg2 11. Qf4 Kg1
12. Qf3 Kh2 13. Qg4 Kh1 14. Kc2 Kh2 15. Kd2 Kh1 16. Ke2 Kh2
17. Kf2 Kh1 18. Qg2#
```

## Top: six-square blocks are not cages (KQK knight approach, quarter-board)

- [ ] Proposal, not adopted. Today knight approach enters phase one when
  "there is no cage, or the cage is forbidden", and C1, K1, K2 and F3 each
  repeat "excluding the forbidden cages". Measured on the controller
  (2026-10-24): a forbidden cage occurs only in starting positions (464 of
  144,508; ZA1/ZB1 mate in 24, C1 resolves the other 440 in one move, longest
  line 14) and never later in play. Instead of a phase-zero special case,
  say once in the cage definition that a block of six squares is not a cage.
  Phase one then enters on "there is no cage", and the four exclusions and
  the term "forbidden cage" go (the explanation keeps why six squares are
  excluded: the stalemate trap). Check C2's "proceed to phase two if there is
  a cage", which would read differently if a six-square block arose mid-game.
  Verify with the graph comparison and the continuation checker that no move
  changes, and decide whether KQK quarter-board, which shares the
  definitions, changes the same way.
- [ ] Name: Daniel decided on 2026-10-24 that this rectangular cage, from the
  queen's square to a board corner, is called the **queen box cage**. This
  overlaps the shared-vocabulary task below (rank/file cage and cage mean
  different things across methods); do both together.

## KQK half-board: close waiting move experiment (2026-10-25)

**Closed by Daniel on 2026-10-25.** Keep the adopted KQK half-board method
exactly as it stands. None of the following variants is adopted; no further
work or adoption decision is pending. The results remain as research history.

- [x] Measure Daniel's proposed FR2/FR7 changes, mirrored as FF2/FF7:
  keep the queen on its current rank/file; FR7 approaches Black's other
  coordinate without crossing or checking, FR2 crosses to knight distance;
  exclude six-square boxes from those moves. The literal controller
  substitution mates from 125,856/144,508 starts; 18,652 fail. Its 39-move
  maximum applies only to successful starts. Kd1/Qa2 against Kc3 in rank
  play has no move; FR2 can also arise with the queen away from an edge.
- [x] Investigate a separate correction without adopting it: use the
  proposed move if available, otherwise the original move for that rule.
  This variant mates from all 144,508 starts, maximum 40 White moves.
  Independent graph replay and changed-rule move-set checks agree.
- [x] Daniel's follow-up: allow FR7/FF7 to cross Black's line and choose
  the smallest corner rectangle, keeping the same queen rank/file and
  excluding checking moves and six-square boxes. With no far-edge
  fallback, all 144,508 starts mate in at most 45 White moves. Independent
  replay and the move model agree. FR6/FF6 supply no candidate where
  their written target is undefined. Retaining FR2's old fallback in a
  separate controller comparison also gives maximum 45.
- [x] Daniel's next experiment: try the strictly reducing sideways-box
  move immediately after FR1, replacing FR2. With FR7 retained this
  permits cycles: 61,616/144,508 starts still guarantee mate. Removing
  FR7 gives 61,008 and 640 reachable states without a move. Moving checks
  before the new shrink still permits cycles (64,280 mating starts),
  because it can pre-empt king approach. Concrete loops and the no-move
  example are retained in the [priority record](decisions/kqk-half-sideways-priority.md).
  The main variant has independent graph replay and move-model agreement.
- [x] Closed without adoption: any renewed early sideways-shrink proposal
  would need a progress mechanism
  preventing it from undoing a waiting move before the required check or
  king approach. Do not remove FR7: some positions require a waiting
  move that temporarily enlarges the queen box. No early-priority change
  or additional correction has been adopted.
- [x] Closed without adoption: the proposal to retain the original FR2/FF2 far-end
  move and FR7/FF7 far-edge/inward waiting move as fallbacks only when the
  proposed close move is unavailable. The correction is experimental;
  adopted instructions and controller logic are unchanged. Any global
  forbidden-cage exclusion changing earlier rules needs a separate scope
  decision. Exact variants, witnesses and reproduction are in the
  [experiment record](decisions/kqk-half-close-wait.md).

## True rule conditions must supply moves (2026-10-25)

- [x] Check Daniel's requirement across all five core methods. No empty
  selected rule or explicitly tested true guard without a move was found
  across reached states. Three instructions relied on implicit availability:
  KRK quarter-board C3 and KQK half-board FR1/FF1. C3 can have no guarded
  rook move (Ka1/Rc3 against Kd1), and FR1 can have no rank tightening
  (Ka1/Qa2 against Kc3). Controllers correctly use later rules, but the
  written availability condition was missing. Exact scope, diagnostics,
  examples and adopted wording are in the
  [condition/move check](decisions/rule-condition-moves.md).
- [x] Daniel approved the three explicit availability conditions on
  2026-10-25; implemented in C3 and FR1/FF1. C3 now begins "If the rook can
  move to a guarded square". FR1/FF1 explicitly require a permitted
  unattacked tightening move, including their existing corner exclusion.
  All move choices, priorities and continuations are preserved. Do not add
  a general instruction to skip
  a rule whose condition is true, or revive closed half-board experiments.

## First priority today (2026-10-24): continuation form

Agreed on 2026-10-25: restarting means scanning from the first playing rule
of the current phase or selected direction, without rechecking phase entry
or repeating direction selection. Phase advances remain explicit in the
rule. The player does not check phase entry after each move or Black reply.

- [x] Record the agreed scheme in
  [instruction-structure.md](instruction-structure.md): name a phase when
  it may apply or be skipped; name its first appropriate rule when entry
  is guaranteed. KRK quarter-board FR3/FF3 now name MR1/MF1 directly.
- [x] Go through the requested continuations with Daniel and check all five
  methods against the agreed scheme. The 2026-10-25
  [structure check](decisions/instruction-structure-check.md) covers text,
  references, symmetry, forward routing and the entry-condition reasoning,
  using existing exit-state evidence without rerunning exhaustive play.
- [x] Resolve the two remaining structure points, approved on 2026-10-25:
  KQK quarter-board R1's non-final-cage branch now names L1 directly.
  The structure scheme records the exception for a required, unlabelled
  direction-selection step. Both half-board methods retain phase-two
  references from B1 (also KQK B2's cage branch), preserving the initial
  rank/file choice rather than jumping straight to FR1 or FF1.
- [ ] Separately assess the earlier presentation proposals below.
  A measurement on the KRK quarter-board controller shows that "continue
  with FR1" mostly says where the next scan starts, not which rule will
  apply: after FR1, FR4 applies 89% of the time, FR1 7%, FR2 3%. Proposal,
  not adopted, and no prototype for now:
  - Playing rules: write "continue with the first rule of the phase"
    wherever skipping changes no move. Keep explicit continuations only
    where they change the move or carry memory (R2 step 1 to step 2, the
    MR2/MF2 waiting move followed by mate, the mating task, B2's "if there
    is a cage" test). Grok predicted continuation memory as the main human
    burden in round two.
  - Explanations: keep Daniel's exact direct steps as a short "What comes
    next" table per phase, showing which rule actually follows each rule.
    Generate it from the controller graph with a checker that fails if the
    text and the behaviour drift apart.
  - Any simplification must be shown by the checker to play identical moves.
  KRK half-board FR4/FF4 is resolved: Daniel adopted FR1/FF1 on 2026-10-25,
  matching the existing controller. Round-two finding K1 had established
  that this changes no move on the 2,280 relevant reply positions.

## Phases only forward

- [x] Approved and implemented on 2026-10-25 in all five methods' shared
  reading guidance and [instruction-structure.md](instruction-structure.md):
  "Phases go forward only. Once you leave or skip a phase, never return to
  it." The [structure check](decisions/instruction-structure-check.md)
  already confirmed forward routing. KRK quarter-board C1/B1 perform the
  shared mating task instead of returning to Z1. Current-phase restarts
  and remembered manoeuvre steps remain unchanged.

## Today (2026-10-24): one vocabulary across all methods

- [ ] Goal: if the terms of all five methods are put in one bucket, terms
  with the same name have the same meaning. Not decided or started yet; keep
  it small for now. A scan of every bold-defined term on 2026-10-24 found:
  - **Rank cage / file cage**: three meanings. Half-board methods: Black on
    one side of the piece's rank or file, any depth. KQK quarter-board and
    knight approach: a one-line cage with exactly one interior rank or file.
    KRK quarter-board: a one-line cage along an edge rank or file.
  - **Final cage**: three meanings (KQK half-board corner rectangle; one-line
    cage with the queen on its lock square; KRK quarter-board rook and king
    on their final targets).
  - **One-line cage**: two wordings (KQK "exactly one interior rank or file";
    KRK quarter-board "confining the black king to a single rank or file").
  - **Cage** itself: a half-board region in the half-board methods, a
    rectangle to a corner in the quarter-type methods.
  - Harmless differences to tidy: rook/queen in "cage"; KRK quarter-board's
    extra "smaller" sentence; the half-board opposition note; two wordings
    of queen knight distance.

  Decided name (2026-10-24): the quarter-type rectangle from the queen to a
  corner is the **queen box cage** (see the top task).
  Proposal discussed, not adopted: keep "rank/file cage" for the half-board
  meaning; in KRK quarter-board, KQK quarter-board and knight approach use
  "edge-rank cage" / "edge-file cage" with identical definitions; decide
  "final cage" separately (one meaning, or explicitly method-specific).
  In the same change, restructure KQK quarter-board's and knight approach's
  "The words": a section "Finishing squares for one-line cages" with the
  lock, support mating and mating squares and the two tables, whose captions
  must not look like definitions (today "**Rank cage.**" above a table reads
  as a new definition); then a section "Edge lines" with the empty edge line.
  Add a document gate: a term defined in several methods must have the same
  definition, up to rook/queen, unless it is on a short declared list of
  method-specific terms with reasons. Verify that renaming changes no move.

## Next independent review round

- [ ] Finish resolving the initial round's findings and prepare fresh,
  instruction-only reviews of the revised methods. The first round is
  diagnostic, not confirmation that the methods are finished. Use fresh
  reviewer contexts and the exact revised inputs; repeat further if needed.
- [ ] After replacement review results have been received and recorded,
  remove superseded first-round results and redundant review artifacts.
  Daniel does not need a historical collection. Preserve current decisions,
  unresolved findings and evidence needed by the current candidate; update
  affected links and dependencies. This cleanup is authorized for that later
  point, not requested now.

## Possible later phase-zero references

- [ ] Discuss whether any later instruction should address phase zero rather
  than its current named rule, and how that would interact with an active
  mating sequence or task: original corner, sequence step and remaining
  move allowance. The common entry/result layout is adopted in all five
  methods; queen half-board and quarter-board now split startup into zero A
  and zero B, both finishing in mate. This adds no new later references, automatic phase-zero rescans or
  task restarts. KRK quarter-board C1/B1 still address Z1 alone. Any proposed
  playing change needs Daniel's separate agreement. The adopted layout and
  unchanged entry sets are recorded in `decisions/phase-zero-form.md` and
  `decisions/kqk-startup-phases.md`.

## KRK half-board: interpretation and wording

- [ ] Check the revised half-board wording's full-document consistency
  and unchanged method scope. Tightening is now explicitly defined as reducing
  cage depth; the geometric cage, local B1 safety, independent axis minima,
  phase-entry convention and explicit king steps are already applied.
  B2 now uses the single defined term "empty edge line" and explicitly asks
  whether an unattacked move to one is available. Its aligned controller
  preserves the complete core and optional-switch move graphs; evidence is in
  `decisions/krk-half-empty-edge-line.md`. The geometric adaptation's evidence and scope
  are in `decisions/krk-half-geometric-cage-proposal.md`.
  Any fresh instruction-only reading of the revised
  text needs a newly identified packet; keep the original inputs, code and
  measurements unchanged. Diagnostic collection from both original reviewers
  is complete and need not be repeated merely because alternatives were listed.

## KRK quarter-board: independent review

- [ ] Use a newly identified instruction packet for the next independent
  reading of the adopted C4 preparation and two-move KRK quarter-board R2
  manoeuvre, including R3's explicit step beside the same shrink target.
  C4 now uses a safe rook destination on a rank or file through or
  next to our king, with no chosen guarded target. The 2026-10-20
  document removed the former standalone R2 and stated the king step followed
  by compulsory guarded rook restoration; the combined manoeuvre is now R2
  after the 2026-10-25 renumbering. Keep the original 2026-10-19 packets, readings and
  measurements unchanged, and distinguish any old-selector correction from
  a reading of the revised instructions. The adoption and verification are in
  `decisions/krk-quarter-r3-maneuver.md` and
  `decisions/krk-quarter-c4-alignment.md`.

## KQK knight approach: independent review

Knight approach Z2 is now adopted as a startup rule after Z1, with only
six-square cages forbidden. The four-square exclusion and previous cross-method
early-mate policy question are resolved by this explicit choice:
knight approach retains startup Z1/Z2 and finishing M2; quarter-board
also explicitly permits A1 mate-or-continue. No general mate override or
new exclusion was adopted. The implementation and complete comparison are
recorded in `decisions/kqk-knight-z2.md`.

- [ ] Complete the later cage-knight code comparison and wording assessment.
  Both independent measurements are frozen and their primary results confirm
  all 144,508 starts mating, maximum 33, mean 560,577/36,127, with identical
  reported length histograms. Grok's v4 corrects its v3 example selection;
  original versions, inputs and access records remain retained. Author-code
  comparison may now proceed separately for each reviewer. Keep Grok's
  after-Black K2/F3 test and Gemini's after-White test distinct; aggregate
  agreement does not prove candidate equivalence or per-start length identity.
  Daniel clarified K2/F3 on 2026-10-20: check for the final cage immediately
  after White's move, as the controller already does. He also approved K2's
  condition and destination wording using the queen's rank or file instead
  of a wall, and accepted "Reposition the queen" as its title, also used in
  the controller's displayed rule label. Assess the consequences of the differing timing readings
  and nearest-edge scope through complete legal method lines.
  Preserve its original report and note that the
  ancillary claim of 40 legal table-only extra starts uses inadmissible checked-Black
  White-to-move positions. Also retain the primary graph analyzer's limitation:
  it relies on zero second occurrences to exclude threefold, rather than its
  hardcoded threefold counters. No primary method failure is demonstrated by
  either issue. Revised reports/readings remain separate. Exact findings are in
  `decisions/kqk-cage-knight-independent-2026-10-20.md`.

## KQK half-board: independent review

- [x] Complete the staged Gemini and Grok computational review of the
  2026-10-20 instruction packet, source commit
  `0e95267ccd2de8123fa6f9c0e6c6be798216103b`, runtime `cb118d80c3a47924`.
  Both frozen independent measurements report all 144,508 starts universally
  mating, maximum 47 and mean 695,739/36,127. Both later author-code comparisons
  agree on all reachable White moves, base rules, legal replies and successor
  boards. Receiver traversals cover 249,576 Gemini states and 249,544 Grok
  states against all 202,836 author states; author lengths and the root
  histogram agree. The approach-square formulas differ on 51,520 legal cage
  scans but none selects king approach; differing continuations and corner
  shortcuts produce no reached move difference. Preserve the initial wording
  findings and frozen artifacts; no additional playing correction is adopted.
  Full evidence, access limitations, report qualifications and reproducible
  checks are in `decisions/kqk-half-independent-2026-10-20.md`.
  This completes the computational review cycle, not human practice or
  publication-readiness certification.

## KQK quarter-board: independent review

- [x] Complete the staged computational review of the 2026-10-21 packet,
  source `a4d9267e114422410dbb41ad06fbcc210dde0ed3`, runtime
  `cb118d80c3a47924`. Both providers' initial readings, code, access records,
  measurements and comparisons are frozen. Gemini's original L1 reaching
  exclusion remains preserved beside revision-02, corrected after the specific
  post-initial question; no prototype result transfers to that revision.
  Both measured selectors mate from every one of the 144,508 legal starts,
  maximum 37 White moves, sum 2,244,404 and mean 561,101/36,127. The receiver
  pairs 294,072 Grok states and 407,360 Gemini states with all 293,128 author
  states, checking every candidate, base rule, Black reply, concrete successor,
  memory and each start's L(s). Inactive state fields explain the extra records.
  Gemini's own comparison covered roots and a 10,000-edge sample; the receiver
  supplies its missing complete later-state comparison. Preserve that scope,
  corrected raw/normalized counts and the 73-ply longest-line unit correction.
  The demonstrated Gemini history-cache defect remains qualified; a separate
  receiver graph/history audit confirms no actual third repetitions or
  fifty-move draws. Grok's no-threefold result does not prove at-most-once.
  Two manually injected continuation differences are outside reached play;
  no additional method correction is adopted. Exact source identities,
  original artifacts, reproducible checkers, access limits and report
  qualifications are in `decisions/kqk-quarter-independent-2026-10-21.md`.
  This completes computational checks, not human practice or publication
  readiness. The original and revised provenance remains part of the evidence.

## Queen versions of the rook methods

- [x] Adopt cage-based boundary wording for KQK quarter-board L1/L2:
  "retaining the one-line cage with the same corner" in the availability
  condition, replacing the current Black-rank/file boundary wording. Keep
  destination safety, L2's orthogonal moves and minimum distance, and its
  forbidden-cage exclusion. Preserving just a one-line cage is insufficient:
  Ka1/Qg8 against Kh6, Qg4 changes the cage's corner from h1 to h8.
  The geometric equivalence and scope are in
  `decisions/kqk-quarter-l1-final-cage.md`. Daniel approved implementation
  on 2026-10-22. The updated literal model matches every reached phase-four
  state; the production controller and its permitted choices are unchanged.

- [x] Make KQK quarter-board L1 follow Daniel's Kb6/Kc8, Qe7/Kb8,
  Qd7/Ka8, Qb7# example from Kc6/Qf7 against Kd8. L1 now excludes reaching
  as well as crossing Black's rank or file. The PGN, eight-orientation
  regression, scoped adoption and full-method checks are recorded in
  `decisions/kqk-quarter-l1-final-cage.md`.

- [ ] Audit stated intermediate phase results against actual terminal
  outcomes in the other rules and methods. Report unexpected mates under
  non-mating tasks separately from chess success; do not silently reject
  prescribed moves or adopt new exclusions. The initial-review prompt now
  explicitly requests this distinction. The 2026-10-22 L1 correction alone
  does not adopt a global rule that mating may occur only in a named mating phase.
  On 2026-10-23 Daniel adopted A1's explicit ending: if the move produces
  mate, we are finished; otherwise, after any Black move, proceed to phase
  three. This resolves A1's promised-reply mismatch without removing its
  200 reached mating choices or changing its permitted moves. The full
  reached graph has no terminal B1 choice, so B1 does not need that exception.
  The audit of other rules and methods remains open.

- [x] Clarify KQK half-board B1's local availability wording: apply the
  existing safety and corner exclusions before testing whether any moves
  remain, then choose the rank/file minima and apply the continuation only
  after playing a candidate. The common first-candidate convention already
  handles an empty set by continuing at B2. Retain the diagonal-corner
  exclusion: Kd6/Qd8 against Kb7 would otherwise allow Qc7+ Ka8, after which
  S3 permits rank play and FR6 Kc6 stalemates. A half-board file cage exists
  after Qc7 despite Black sharing the queen's rank. The analysis, eight-
  symmetry checks and distinction from quarter-board cages are in
  `decisions/kqk-half-b1-diagonal-analysis.md`. Daniel approved the wording
  on 2026-10-22: the combined corner exclusion is inside the availability
  condition, followed by the three cage choices and the existing continuation.
  Permitted moves are unchanged.

- [x] Define KQK quarter-board finishing-table selection before the final
  cage exists. On 2026-10-22 Daniel approved separate four-row rank-cage and
  file-cage tables, selected by the current one-line cage's interior rank
  or file and its corner. Remove the explanation about Black alternating.
  The eight finishing configurations and controller are unchanged. The
  discussion and adoption are recorded in
  `decisions/kqk-quarter-independent-2026-10-21.md`.

- [ ] Discuss the remaining KQK quarter-board readability recommendations
  from the 2026-10-21 Gemini/Grok retrospective. The distance point was resolved
  on 2026-10-23: R3 uses ordinary king distance to the nearest shrink target,
  with legal outside king moves checked separately; the special route definition
  is removed. The unchanged-play verification is in
  `decisions/kqk-forbidden-cages-and-target-distance.md`.
  Consider examples for the adopted L1 same-corner condition and
  a shrinking move mating in a four-square cage. Do not introduce an empty-phase
  restart, another quarter-board forbidden cage or a final-cage test counting
  White king attacks. Further examples remain recommendations, not playing changes.
  The original findings, delay evidence and qualifications remain in
  `decisions/kqk-quarter-independent-2026-10-21.md`.
  The 2026-10-22 empty-edge-line definition and B2–B4 alignment are already
  adopted and fully compared in `decisions/queen-edge-line-alignment.md`.
  Keep the original 17-rule review packet frozen; a fresh instruction-only
  reading of the revised 18-rule method requires a new packet.

- [ ] Move the half-board explanation's development history (global-filter
  baseline and earlier implementations) into the existing decision
  records before presenting the document to learners. This is the remaining
  K4 cleanup.
- [ ] Investigate further KQK half-board simplification. Every remaining rule
  fires in the checked graph; this does not establish that each is necessary
  under a redesigned method. Validate complete move sets and remembered
  continuations after each adopted change.
- [ ] Compare the queen half-board baseline with the rook half-board and queen
  cage-knight methods, distinguishing worst-case length, allowed choices and
  human playability. The written instructions need independent interpretation
  and actual human practice before the publication gate can be satisfied.
- [ ] Discuss the remaining KQK quarter-board review points. Daniel kept
  Z2 and A1 and adopted B2's explicit conditional cage exit. The
  [one-square R1](decisions/kqk-quarter-one-step-r1-adopted.md)
  (orthogonal or diagonal) is now adopted and verified;
  [its test and the B2 check](decisions/kqk-quarter-b2-and-one-step-r1.md)
  retain the original experimental scope and reproduction inputs. Do not
  adopt additional R1 restrictions without agreement. The cage definition remains open for
  Daniel's discussion; forbidden cages are now defined by their six-square
  cage size. The L1 question concerns landing
  on Black's perpendicular line: Kc6/Qf7 against Kd8 permits Qd7 mate,
  on Black's file while staying on rank seven. L1 is unchanged.

## KRK quarter-board: continued simplification

- [ ] Resolve when a cage is evaluated and what queen safety means in the KQK
  quarter-board definition. Distinguish phase entry with White to move, a
  proposed cage immediately after White's move with Black to move, and the
  position after Black's reply. Decide explicitly whether one position-based
  definition covers all three, and check whether every permitted Black reply
  preserves a cage established by White; do not leave these timing assumptions
  hidden in the controller or checker. In a legal White-to-move KQK position,
  Black's king cannot be adjacent to the queen, whereas White can move the
  queen next to Black's king with check and protection from our king. Explain
  this distinction accurately. Review the wording "unattacked or guarded" and
  consider the direct chess wording "Black cannot capture the queen"; verify
  its exact scope before adopting it. Keep this as definition work in the
  backlog, not an additional player check or an adopted playing-rule change.
- [ ] Simplify the rank/file presentation in phases four and five, keeping
  their corresponding finishes clear. This remains a discussion task.

## KQK: an illustrated introduction

Use the existing [complete 14-move game](docs/methods/kqk-knight-approach-method.md#a-complete-game),
starting with White Kf2/Qg2 against Kc4. Updated on 2026-10-15 for the support mating square: it enters phases one
through five, with C1, K1, F3, T1 and M1.
The [three fastest games explained by phase](decisions/kqk-fastest-examples.md)
are additional historical candidates; their recorded version should not be
mistaken for current validation.

- [ ] Present the selected game before the formal instructions so readers can
  first see the full method in action. Explain each White move in plain chess
  language, showing why its instruction applies and how it advances the phase.
- [ ] Add accurate board images at the start, at phase transitions and at any
  move where the cage or choice is difficult to see. Make the queen's walls,
  the final cage and the support mating square clear without relying on colour alone.
- [ ] Use the game to demonstrate the scope of the instructions. Keep any
  additional examples needed for rules absent from the game separate; do not
  imply that one line demonstrates every allowed choice or Black reply.
- [ ] Check the introduction with readers: can they explain the phases and
  then play from the instructions? Record where they hesitate or misread.

## KQK: continued simplification

- [ ] Make the extra cage-size validity check practical for play, as Daniel
  requested on 2026-10-12. The details already list the size-one/size-two corner
  configurations. Add visible board pictures and check the scope of applying
  the extra size test only when Black occupies a corner or a neighbouring edge
  square. Preserve the cage's king-outside and queen-safety conditions.
- [ ] Decide whether to adopt the F3 diagonal preference. The
  [investigation](decisions/kqk-diagonal-follow.md) measures an earlier version;
  it remains development research, not a current playing instruction. Verify
  the proposal against the current method before any adoption.
- [ ] Decide the structure of optional optimization tips and try the qualified
  F3 tip in human practice before changing the basic method. Keep the
  [game-length statistics](decisions/kqk-diagonal-follow-statistics.md) distinct
  from ordinary-game averages and distinguish optional from mandatory play.
- [ ] Decide whether to reuse K1's label for F3; the continuations differ,
  and the current labels remain K1 and F3.
- [ ] Resolve the remaining KQK presentation items:
  - Add phase information to the explanations of phases three, four and five.
    Measured: phase three at most **23** White moves, queen and king; phase four
    at most **7**, king only; phase five **1**, queen. Explain the 17-move margin
    between the method's 33-move maximum and the fifty-move limit, with the
    assumption of a starting half-move clock of zero made clear.
  - Update the three retired validity descriptions: the phase-three explanation
    says "would leave only one unattacked square in the cage. Such a cage is
    invalid", the Qc7 example says "a8 is the cage's only unattacked square",
    and the table is headed "Queen positions leaving only one unattacked
    square". Align these with interior cage size greater than two. The
    phase-one explanation's use of "unattacked" is different and fine.
  - Explain why Z1 is a startup check rather than a rule repeated during play.
    The startup-only scope is established; its reason is not explained there.
    Recount later corner-opposition positions under the fixed-square finish
    before illustrating how the method continues after startup.
  - Make Z1's list of mates explicitly illustrative or include the omitted
    queen moves between the kings: **Qb1** with our king c1, queen c2 and Black
    a1; **Qa2** with our king a3, queen c2 and Black a1.
- [ ] Review the remaining vocabulary. Keep only terms that help the reader;
  assume ordinary chess knowledge rather than defining familiar chess words.
  In particular, assess whether "Invert" helps a reader remember F2's action.
- [ ] Read through each phase for clarity and consistent terminology. Keep
  playing rules, explanations and examples visibly distinct, with explanations
  and examples in phase order.
- [ ] Use reader feedback to simplify wording and presentation, and verify any
  proposed change to the playing rules before adopting it.

## Checker maintenance

- [ ] Move the remaining live checkers' default result destinations from
  permanent evidence to ignored `target/`, with an explicit option for recording
  new evidence. Preserve historical files and update any output dependencies;
  the current KQK rule checker already follows this convention.

## Paused research

- [ ] Resume the full-method measurement of the
  [two-move corner task](decisions/kqk-adjacent-corner-prep.md) only when Daniel
  requests it. He explicitly stopped further checking on 2026-10-10; the draft
  checker has no completed global results. The subsequent K1–K2–K3 adoption
  did not resume this experiment.
