# Development tasks

The aim is a method a reader can understand and remember with as little effort
as possible. These are development tasks, not approval to publish. Publication
requirements remain in [publication readiness](publication-readiness.md).
Completed and superseded tasks are removed; their history remains in Git and
the permanent decision records.

## KRK half-board: interpretation and wording

- [ ] Check the revised half-board wording's full-document consistency
  and unchanged method scope. Tightening is now explicitly defined as reducing
  cage depth; the geometric cage, local B1 safety, independent axis minima,
  phase-entry convention and explicit king steps are already applied.
  The controller is unchanged. The geometric adaptation's evidence and scope
  are in `decisions/krk-half-geometric-cage-proposal.md`.
  Any fresh instruction-only reading of the revised
  text needs a newly identified packet; keep the original inputs, code and
  measurements unchanged. Diagnostic collection from both original reviewers
  is complete and need not be repeated merely because alternatives were listed.

## KRK quarter-board: independent review

- [ ] Use a newly identified instruction packet for the next independent
  reading of the adopted C4 preparation and two-move KRK quarter-board R3
  manoeuvre, including R4's explicit step beside the same shrink target.
  C4 now uses a safe rook destination on a rank or file through or
  next to our king, with no chosen guarded target. The 2026-10-20
  document removes standalone R2 and states the king step followed by compulsory
  guarded rook restoration. Keep the original 2026-10-19 packets, readings and
  measurements unchanged, and distinguish any old-selector correction from
  a reading of the revised instructions. The adoption and verification are in
  `decisions/krk-quarter-r3-maneuver.md` and
  `decisions/krk-quarter-c4-alignment.md`.

## KQK cage-knight: independent review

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

- [ ] Complete fresh Gemini and Grok reviews of the 2026-10-21 packet from
  commit `a4d9267e114422410dbb41ad06fbcc210dde0ed3`, runtime
  `cb118d80c3a47924`. Each prepared reviewer workspace contains only the same
  initial prompt and instructions. Preserve independent readings, all tied
  candidates, method memory, wording/player-burden findings and access traces
  before giving the measurement prompt. Freeze each measurement with draw
  checks, controls, hashes and original logs before revealing author code.
  Compare complete reachable states and successors using each controller's
  own memory; do not silently repair either implementation. Grok's initial
  reading and custom Python selector are frozen. Its choices concern phase
  skipping, geometric routes to shrink targets and queen-only confinement.
  Reproduced selfchecks and independent replay of 112 sample games pass;
  scoped move-generator checks against python-chess pass on 256 positions.
    Its frozen stage-two measurement covers every choice and reply from all
    144,508 starts: all mate, maximum 37, mean 561,101/36,127. The receiver
    reproduces the full graph, histogram, draw checks, mechanics comparison
    and longest game. Grok's later author comparison is also frozen and
    reproduced: 294,072 independent states pair with all 293,128 author
    states, matching candidates, base rules, replies, concrete successors and
    each start's L(s). The extra records carry an unused original corner.
    Final-cage and two-target filters agree across their complete legal
    domains. Two injected continuation differences lie outside reached play;
    no correction is adopted. The no-threefold conclusion stands; the broader
    claim that no board occurs twice was not established by the harness.
    Grok's computational review cycle is complete, without a human-usability
    certification. Gemini's original files remain frozen from one
    Argon-to-Flash session. Its follow-up confirms Qd7# and the erroneous
    reaching exclusion in L1. A separate revision-02 is now frozen; only L1's
    executable selection changes. Receiver checks confirm all eight reflected
    mates and unchanged four-square A1 mates. Gemini's revision-02 measurement
    is now frozen: it reports the same maximum 37 and mean 561,101/36,127.
    Its evaluator can miss a repetition through a warmed cache, and one
    boundary control uses a mock. The receiver reproduces the cache defect
    on a legal toy history, then separately expands all 407,360 actual states:
    every saved per-start length matches, and an independent both-turn path
    audit excludes threefold and fifty-move draws on the method's actual lines.
    Preserve that distinction; do not silently repair or re-certify the original
    harness. Gemini may now receive the comparison feedback note, common
    comparison prompt and author archive. Request a separate clarification/access
    addendum and compare all reached concrete successors and each root's L(s).
    Preserve post-initial-question provenance and all original/revised artifacts.
    No prototype result transfers to this source; the author comparison remains
    pending. Do not supply Grok's source or results to Gemini's review.
  Delivery stages and exact identities are in
  `decisions/kqk-quarter-independent-2026-10-21.md`.

## Queen versions of the rook methods

- [ ] Once the revised KQK quarter-board method works as a whole, align the
  KQK half-board phase zero with its improved corner preparation. Z2 requires
  both the cage lock square and its orthogonal neighbour on the board edge
  to be unoccupied. If either is occupied by our king, use Z3's perpendicular
  queen move followed by Z4's diagonal move to the other cage lock square,
  covering both the blocked destination and the former wall case. Adapt the
  local continuations to the half-board finish and verify the complete
  half-board method after the change. Defer this alignment until the
  quarter-board verification is complete; the bounded phase-zero check alone
  does not trigger it.
- [ ] Fix two KQK half-board wording points from the 2026-10-14 review:
  - The **king approach square** exists only when Black stands on the line next
    to the queen's line, but the definition does not say so. The approach rules (now FR6/FF6) are never
    reached otherwise in the reviewed 194,492-state baseline: FR1/FF1 or FR2/FF2 supply a move
    first. Either say this in the phase-three explanation, or begin the
    definition with "With Black on the line next to the queen".
  - **Vocabulary.** "Remain on our king's side of the chosen queen boundary"
    uses an undefined term, and the clause is redundant: a step
    towards the target never crosses the queen's line.
- [ ] Move the half-board explanation's development history (global-filter
  baseline and earlier implementations) into the existing decision
  records before presenting the document to learners. This is the remaining
  K4 cleanup, alongside the two wording points above.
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

## KRK half-board: wording

- [ ] FF2's bare rule carries "(never increases distance to mate)", added on
  2026-10-14 without a recorded check, an undefined metric and no matching
  statement on FR2. Remove the parenthetical, or verify it, define the measure
  and state it for both FR2 and FF2 in the explanations. Daniel decides; the
  wording shipped unchanged in development release 0.3.0.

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

Use the existing [complete 14-move game](docs/methods/kqk-cage-knight-method.md#a-complete-game),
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
