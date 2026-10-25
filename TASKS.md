# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).
Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

## Remaining review wording

- [ ] O8 remains pending by Daniel's explicit instruction: glossary and
  vocabulary work, including "available square", "free corner", "bordering
  edge", "inward", the two square-safety phrasings and the plan's cage names.
  Coordinate this with the shared-vocabulary task below. O3's introductory
  target wording, O7's 2×2 explanation and O9's optional guarantee sentence
  remain unadopted. The completed changes and remaining scope are recorded in
  [the wording follow-up](decisions/round-two-wording-followup.md).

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

## Six-square blocks and cage naming

- [ ] Proposal, not adopted. The current knight approach enters phase one when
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

## Continuation presentation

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

## One vocabulary across all methods

- [ ] Goal: if the terms of all five methods are put in one bucket, terms
  with the same name have the same meaning. The remaining naming and glossary
  proposals are unadopted; keep the work small for now. A scan of every
  bold-defined term on 2026-10-24 found:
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
  corner is the **queen box cage** (see the cage-naming task above).
  Proposal discussed, not adopted: keep "rank/file cage" for the half-board
  meaning; in KRK quarter-board, KQK quarter-board and knight approach use
  "edge-rank cage" / "edge-file cage" with identical definitions; decide
  "final cage" separately (one meaning, or explicitly method-specific).
  Add a document gate: a term defined in several methods must have the same
  definition, up to rook/queen, unless it is on a short declared list of
  method-specific terms with reasons. Verify that renaming changes no move.

## Further independent review

- [ ] Finish resolving the outstanding findings and prepare fresh,
  instruction-only reviews of the methods revised since round two. Earlier
  rounds are diagnostic, not confirmation that the methods are finished. Use
  fresh reviewer contexts and the exact revised inputs; repeat further if needed.
- [ ] After replacement review results have been received and recorded,
  remove superseded first-round results and redundant review artifacts.
  Daniel does not need a historical collection. Preserve current decisions,
  unresolved findings and evidence needed by the current candidate; update
  affected links and dependencies. This cleanup is authorized for that later
  point, not requested now.

## KQK knight approach: original review follow-up

- [ ] Complete the outstanding code comparison and wording assessment for the
  original 2026-10-20 cage-knight packet.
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

## Queen methods: remaining presentation and comparison

- [ ] Consider an explanatory example of a shrinking move mating in a
  four-square KQK quarter-board cage. The original findings and their scope
  remain in
  [the independent review record](decisions/kqk-quarter-independent-2026-10-21.md).
  Further examples are presentation recommendations, not playing changes.
- [ ] Move the half-board explanation's development history (global-filter
  baseline and earlier implementations) into the existing decision
  records before presenting the document to learners. This is the remaining
  K4 cleanup.
- [ ] Compare the queen half-board baseline with the rook half-board and queen
  cage-knight methods, distinguishing worst-case length, allowed choices and
  human playability. The written instructions need independent interpretation
  and actual human practice before the publication gate can be satisfied.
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

## KRK quarter-board: continued simplification

- [ ] Simplify the rank/file presentation in phases four and five, keeping
  their corresponding finishes clear. This remains a discussion task.

## KQK: an illustrated introduction

Use the existing [complete 14-move game](docs/methods/kqk-knight-approach-method.md#a-complete-game),
starting with White Kf2/Qg2 against Kc4 and using the current four-phase
method and fixed-square finish.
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

- [ ] Add visible board pictures for the current six-square forbidden-cage
  configurations so readers can recognize them during play. Use the current
  definitions and preserve the distinction between cages and square safety.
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
  - Add phase information to the explanations of the current phases three
    and four. Check the bounds for the current phase layout before using the
    old split-phase figures. Explain the margin between the method's
    33-move maximum and the fifty-move limit, making the assumption of a
    starting half-move clock of zero clear.
  - Explain why ZA1 is a startup check rather than a rule repeated during play.
    The startup-only scope is established; its reason is not explained there.
    Recount later corner-opposition positions under the fixed-square finish
    before illustrating how the method continues after startup.
  - Make ZA1's list of mates explicitly illustrative or include the omitted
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
