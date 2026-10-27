# Independent first reading

Only the supplied `prompt.md` and `instructions.md` were used as project inputs. This is the reading/implementation stage, with five selected games and small individual checks. There was no enumeration of starting positions, exhaustive game search, engine, tablebase, or author implementation access. Source and initial report files were saved before the local checks.

The five games ended in White checkmate after 17, 9, 10, 7 and 1 White moves. No phase-result or continuation mismatch was observed in those games, or in the immediate White-move terminal audits of their 62 returned candidates. That is chess success on these examples, not a proof of the method's claims. The nine named probes and additional hand-calculated checks exercise all 14 rules across the combined checks. All ten selected starred-rule occurrences in the saved games/probes supplied exactly one move; no selected starred occurrence supplied zero or several. Definitions have an unresolved overlap described below. Full instruction compliance and universal success are **not** declared.

## Rule account

### Shared control, mechanics and memory

The controlling quotations are:

> Start with the first phase. Enter a phase if its entry condition holds; otherwise skip it.

> Phases go forward only. Once you leave or skip a phase, never return to it.

> Check a phase's entry condition when starting the method or when told to proceed to that phase. When told to proceed to a phase, enter it only if its entry condition holds; otherwise continue to the next phase and apply the same check.

> When an instruction names a rule, continue at that rule without rechecking a phase's entry condition. This applies both within a phase and when continuing in a later phase. From there, check the rules in order and use the first one that supplies a candidate.

> On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen.

Thus a phase entry and a named-rule jump are different operations. A pass begins at the named rule and scans forward in that phase. It does not restart an earlier rule, and exhausting a pass does not authorize advancing to a later phase. An explicit condition that is false supplies nothing; a fully defined candidate set that is empty supplies nothing. An undefined predicate or lookup stops with an instruction-gap result naming the rule; it is not treated as a false condition.

Every rule below inherits the quoted tie policy: **return all candidates of the first supplying rule; any one may be selected.** There is no preference for a smaller cage, a shorter game, less danger, or a particular SAN/UCI order in the method. UCI sorting makes the output reproducible, not a rule for selecting between rules. The example driver chooses among an already complete candidate set.

> (*) When this instruction applies, it allows exactly one move. This describes positions reached by following the method and adds no check for the player.

The starred rules are **ZB1, K3, F1, F2, M2**. The code tests rather than enforces their cardinality. ZA1, C1–C3, K1–K2, F3–F4 and M1 allow choices; they can happen to supply only one candidate. No rule's candidate set is truncated to satisfy a star.

> Exit state describes the position when a phase is left: after Black's reply to the phase's last White move, or at mate. It adds no check for the player.

The exit states are assertions audited separately; they do not add candidate filters. Explicit “This is mate” statements are also checked separately. The code does not discard a literal candidate because it causes stalemate, loses the queen, or contradicts a continuation. A terminal White move in a rule requiring a Black reply receives a prominent `DEEP-RED-INSTRUCTION-CONTINUATION-MISMATCH` audit. The broad “or at mate” description is not used to erase a rule's explicit requirement for a Black reply. ZA1, ZB1 and M2 explicitly prescribe mate and need no further reply.

Only chess-legal moves are moves. Supporting definitions include:

> Available square. A square to which the named piece can legally move.

> Square guarded by our king. A square next to our king, including diagonally.

> Queen knight distance. Our queen is two squares along a rank and one along a file from the black king, or two along a file and one along a rank.

The library supplies legality, attack mechanics, SAN/FEN and terminal detection. Knight distance is a geometric (1,2)/(2,1) displacement; no actual knight is introduced. An enemy king attacks each adjacent square, including squares it could not safely enter because our king guards them. Thus “guarded ... or ... not attacked” and “not attacked” remain distinct restrictions.

The memory is primarily the control cursor (phase entry versus named rule). The current cage corner, and the final lock/support/mating row, are geometrically recoverable from the board and are exposed in every move log. “Same corner” compares the pre-move cage's corner with the post-move cage's corner, not a newly convenient corner. The code retains the K1 last-White-knight fact for the phase-two exit audit. A continuation chosen by an after-White test is fixed before Black replies; C2's after-Black cage test is performed later. No direction, shortest route, selected empty edge, or tie preference is prescribed as additional method memory. No such additional memory is invented. Memory fields that are null are not yet applicable, not missing defaults.

The quarter-cage predicate is implemented in full:

> Consider the rectangular blocks of board squares whose opposite corners are the queen's square and a board corner, including both. We call such a block a queen quarter cage when Black's king occupies a square of the block that is not on the queen's rank or file, our king is outside the whole block, and the queen is not a knight's move from the block's corner.

In particular, our king must be outside **the whole inclusive rectangle**, including its queen boundary. Black's king must be inside but off both queen lines. A knight displacement from the *board corner*, even when Black stands elsewhere, excludes that rectangle. There is no extra test that Black's king is not in queen check. In ordinary nonterminal White-to-move positions Black cannot already be in check, but a cage created by White can check Black. Black's location off both queen lines determines at most one corner, since it determines a file-side and rank-side. No arbitrary corner selection is needed in the exercised domain.

### Phase zero A — corner opposition

Entry:

> Black's king is in a corner and our king stands on a bordering edge with one square between the kings.

Exit:

> mate.

**ZA1, choice.**

> Play any mate in one.

Candidate set: every legal White move that leaves Black checkmated, including a king move if one meets that delegated task. This is the only general mate-in-one search delegated by the text; the library tests each one-ply result, without an engine. It does not mean “choose a move that seems to prepare mate” or “use an engine's best move.” Entry uses the corner's two bordering edge lines and king separation two on a shared line. Memory: entry cursor only, plus the visible corner. Result: immediate mate; no continuation is written if no candidate exists, and exhaustion becomes a labelled gap rather than a new phase.

### Phase zero B — guarded corner mate

Entry:

> Black's king is in a corner, our queen is at knight distance from Black, and our king guards the square one step diagonally inward from that corner.

Exit:

> mate.

**ZB1, starred exactly-one claim.**

> Move the queen to the square one step diagonally inward from Black's corner. This is mate.

Candidate set: legal queen moves to that one geometric square. The statement “This is mate” is an assertion, not an additional safety filter. Memory: current Black corner; no remembered approach direction. Result: immediate mate, authorized here. A nonmate target move would be preserved, reported as an exit failure, and have no invented continuation.

### Phase one — build a queen quarter cage

Entry:

> there is no queen quarter cage.

Exit:

> a queen quarter cage.

**C1, choice.**

> If a queen move to a square guarded by our king or a square not attacked by the black king can build a queen quarter cage, play it - Then after any Black move, proceed to phase two.

Candidates: all legal queen moves satisfying that disjunction and making at least one full quarter cage after White's move. No cage-size preference and no mate/stalemate filter. Memory: creates/reveals a cage corner. Continuation: take Black's reply, audit the cage exit, then check phase two's entry; skip forward if it fails. A game-ending White candidate would still be returned and its impossible reply requirement flagged.

**C2, choice.**

> If the queen is neither in a corner nor on an empty edge line, move it to any empty edge line, to a square not attacked by the black king - Then after Black's move, if there is a queen quarter cage, proceed to phase two. Otherwise, continue with C1.

Candidates: only if both current-square exclusions hold, all legal queen moves onto any currently empty edge line, with destination not attacked by Black's king. “Empty edge line” means neither **king** stands on it; it may contain the queen. A target can be at an intersection of an empty edge and a nonempty edge; belonging to one empty edge suffices. King-guarded but Black-attacked destinations are not added. Memory: no chosen edge needs to be preserved. After Black replies, test for a cage: if yes, leave phase one and check phase two entry; if no, resume C1 without rechecking phase-one entry. There is no generic early transition on an after-White goal.

**C3, choice.**

> Move the queen to any free corner not attacked by the black king - Then after any Black move, continue with C1.

Candidates: all legal queen moves to an unoccupied corner outside Black king attack. No guarded-square exception and no alternative destination if none exists. Memory: no selected destination memory beyond the resulting board and C1 cursor. Continuation: Black reply, then named C1 in phase one; do not automatically leave this phase just because a cage is noticed elsewhere in the implementation.

### Phase two — bring the queen to knight distance

Entry:

> there is no final cage and our queen is not at knight distance.

Exit:

> the final cage, or a queen quarter cage in which our last move put the queen at knight distance. Black's reply may have left knight distance.

A quarter cage is expected from prior play or the initial phase checks, although it is not repeated in this entry sentence. Code needing its corner reports a gap if none exists. It does not infer a rectangle from a nearest corner.

**K1, choice.**

> If the queen can reach knight distance while keeping a queen quarter cage with the same corner, play it - Then after any Black move, proceed to phase three.

Candidates: all legal queen moves ending at knight distance from the current Black king and preserving a full cage with the current cage's corner. A move is required: already being at knight distance does not authorize a null move. No additional safety restriction is supplied. Memory: current corner; records that this White move achieved knight distance. Continuation: Black reply, then phase-three entry check, even if Black moved out of knight distance. If K1 created a final cage, phase three is skipped and phase four's entry is checked.

**K2, choice.**

> If Black's king is adjacent to neither the queen's rank nor the queen's file, move the queen to a square guarded by our king or a square not attacked by the black king, keeping a queen quarter cage with the same corner and with Black's king adjacent to the queen's rank or file - Then if after White's move there is a final cage, after any Black move, continue with M1. Otherwise, after any Black move, continue with K1.

Condition: the absolute rank difference and file difference are both unequal to one. Since a current cage is required, neither difference is zero in the applicable domain. Candidates: legal queen moves satisfying the destination safety disjunction, retaining the corner, and making at least one of those differences equal to one. Adjacency here concerns a rank/file line, not king adjacency to the queen square. Memory: retain corner; fix the continuation by the **after-White** final-cage test. Final after White means Black reply then named M1, bypassing phase-four entry; otherwise Black reply then named K1, bypassing phase-two entry. Do not retest K's entry merely because Black has moved to knight distance.

**K3, starred exactly-one claim.**

> There is a one-line cage: move the queen to its cage lock square - Then after any Black move, continue with M1.

Candidates: all legal queen moves to the lock specified by that one-line cage. “There is a one-line cage” is an assertion whose falsehood is reported; it is not permission to invent one or skip to M1. A one-rank cage selects its corner's lock on the queen's rank; a one-file cage selects its lock on the queen's file. If these tests give zero or multiple table rows, code returns a K3 instruction gap. It does not choose the closest row. Memory: current corner and lock row. Continuation: Black reply then named M1, bypassing phase-four entry. Expected result is a final cage; phase-two exit and the subsequent M1 lookup are checked, not enforced as extra White filters.

### Phase three — reach the final cage

Entry:

> there is no final cage.

Exit:

> the final cage.

**F1, starred exactly-one claim.**

> If Black is in a corner, move the queen to a cage lock square of that corner - Then after any Black move, continue with M1.

Supporting assertion:

> In positions reached here, the queen can reach exactly one of the two cage lock squares, and this move creates the final cage.

Candidates: all legal queen moves to either listed lock for Black's actual corner. The code does not choose one by table order, require that a final cage result as a candidate filter, or restrict the candidate set to a previously preferred orientation. Memory: read Black corner and resulting final row. Continuation: Black reply then named M1. The final-cage assertion and cardinality assertion are independently audited.

**F2, starred exactly-one claim.**

> If the queen stands on a board edge and Black's king is at knight distance, move the queen orthogonally inward to knight distance from Black's king - Then after any Black move, continue with F1.

Candidates on a single edge: all legal queen moves perpendicular away from that edge, ending at knight distance. “To knight distance” determines the travel distance; “inward” is not an added one-square restriction. No same-corner, smaller-cage or safety condition is added. Memory: determine the queen's occupied edge from the current board; no permanent inward direction is prescribed. At a board corner, which edge or edges specify “inward” is not settled; the code raises an F2 gap instead of picking an edge (see finding U2). Continuation: Black reply then named F1, not a new phase-three entry check.

**F3, choice.**

> If you can move the queen to another square at knight distance, keeping a queen quarter cage with the same corner, play it - Then if after White's move there is a final cage, after any Black move, continue with M1. Otherwise, after any Black move, continue with F1.

Candidates: every legal queen move to a different square at knight distance from the current Black king, retaining the full cage and its corner. It does not require knight distance to hold before White moves. It does not require cage area to decrease. Memory: corner; fix M1 versus F1 by final-cage presence immediately after White's move. Continuation after Black: the chosen named rule, with no entry check. No king move is considered while even one F3 candidate remains.

**F4, choice.**

> Move our king to any square outside the queen quarter cage - Then after any Black move, continue with F1.

Candidates: all legal White king moves outside the inclusive current cage rectangle. No distance-to-support optimization, “toward Black” restriction, or additional safety test is written. Memory: current rectangle and F1 cursor; queen stays where it is. Continuation: Black reply then named F1. The phase does not end merely because a king march seems to have achieved a useful support square.

### Phase four — mate

Entry:

> the final cage is present.

Exit:

> checkmate.

Shared instruction:

> Use the support mating square and mating square of the final cage.

A final cage is a quarter cage with its queen on a lock; its corner and queen lock identify exactly one of the eight table rows. The support/mating table is used exactly, with no rotation heuristic, nearest-row fallback or guessed target. The code includes all eight supplied rows. A named M1 jump requires the same lookup even though phase-four entry is not checked again.

**M1, choice.**

> If our king is not on the support mating square, move it to an available square outside the queen quarter cage with the smallest king distance to the support mating square - Then after any Black move, continue with M1.

Candidates: if king is not already on support, first take all its legal destinations outside the whole cage; then return all minimizing Chebyshev distance to the support square. Distance is minimized among those destinations, not all board squares or all legal moves before the cage restriction. No requirement to strictly reduce distance and no stored route are added. If already on support, M1 supplies no candidates and M2 is checked in the same pass. Arrival by a White M1 move still requires Black's reply and another named M1 check; no immediate second White move is permitted. Memory: final row and M1 cursor.

**M2, starred exactly-one claim.**

> Move the queen to the mating square. This is mate.

Candidates: legal queen moves to the table's mating square; do not add an independent “king is on support” condition. That condition is achieved by ordered M1/M2 selection in the intended domain, rather than stated in M2. “This is mate” is an assertion checked after the move, not a way to discard a nonmating literal target. Memory: final row. Result: authorized immediate mate. No continuation or fallback is supplied for a legal target move that fails to mate.

## Terms

- **King distance**, **opposition**, **square guarded by our king**, **available square**, **free corner**, **bordering edge**, **queen knight distance**, **queen quarter cage**, **quarter cage size**, **final cage**, **cage lock squares**, **support mating square**, **mating square**, and **empty edge line** have usable definitions. “Opposition” is not a global phase-entry test: ZA's entry further requires a corner and bordering edge. Cage size is defined but never used as a move preference.
- **Interior rank/file** is explained by “The queen's rank and file are not counted.” I count the remaining ranks/files in the inclusive corner rectangle, including the board edge. Treating “interior” as board-interior only would conflict with that cage context and the supplied lock rows. This did not leave an operational uncertainty in the selected checks.
- **One-line**, **one-rank**, **one-file** overlap: a 2×2 rectangle has one non-queen rank and one non-queen file. The first “or” is inclusive as ordinary logic; no exclusive classification is stated. The two prescriptions for “the” lock can then disagree. See U1.
- **Inward** is defined as “Away from the specified board edge or edges, towards the board's interior.” For a noncorner edge square there is one relevant edge in F2. At a queen corner two edges qualify and F2 does not specify one; see U2. The mating square is unambiguous because it says one step **diagonally** inward.
- **Adjacent to a rank/file** is not separately defined. The implemented ordinary geometric reading is absolute coordinate difference one. It is not the definition of an “available square,” nor a legal move of Black's king onto that line. This is an explicit semantic inference, with no selected-position disagreement found.
- **“Reach,” “another square,” “move ... to,” “keeping”** are ordinary movement words, not new metrics. A move changes squares. “Keeping a queen quarter cage with the same corner” checks the full post-move cage predicate; it does not mean freezing its dimensions.
- **“Any mate in one”** delegates one White move ending in checkmate. **“This is mate”** in ZB1/M2 asserts the prescribed move's result. These uses do not delegate a general mating algorithm in other phases.
- **“Check,” “attacked,” “legally move,” “mate/checkmate,” “half-move clock”** use ordinary chess meanings. No method-specific redefinitions are supplied. King attack uses geometric adjacency even if a capture there would expose that king to attack.
- **“Phase,” “entry condition,” “continue with,” “proceed to,” “candidate,” “Exit state”** are governed by the shared control quotations above. A candidate is a legal move satisfying the currently examined rule, not any legal move of a desirable kind. No automatic phase advancement on a newly achieved goal is defined.
- **“Long defence”** is a deliverable goal in the prompt, not a method term or a specified optimal Black policy. The examples state their local Black policy and do not claim optimal resistance.

## Inferences and implementation boundaries

1. **Ordinary chess mechanics:** all queen/king moves must be legal even where “available” is not repeated. No null move; no king capture; blocking pieces matter. The library validates KQK boards and legal side to move. The code never uses chess legality to add an unstated method-specific safety condition.
2. **Ordinary geometry, explicit semantic mapping:** knight displacement, Chebyshev distance, rectangular inclusion, rank/file adjacency, unoccupied corners, king attack and guard sets. The condition “guarded ... or ... not attacked” is tested as written; “not attacked” alone does not inherit a guarded-square exception.
3. **Cage counting:** the inclusive rectangle and explicit exclusion of the queen's line yield non-queen rank/file counts equal to the corner/queen coordinate differences. The definitions do not give an exclusive tie-break when both equal one. No such tie-break is implemented.
4. **F2 travel:** “orthogonally inward” from a single occupied edge is perpendicular travel toward the interior by any legal queen distance, constrained by the required final knight distance. The text gives no single-step length. At a corner, resolution is deliberately missing; an explicit gap is returned.
5. **Delegated mate task:** only ZA1 enumerates legal moves and filters for checkmate because it explicitly asks for “any mate in one.” The fixed-target mate rules ZB1/M2 are not mate-filtered. No general engine, tablebase, mating fallback or repair is used.
6. **Rule selection:** no chess-informed fallback, first legal move, phase restart, automatic goal transition, or nearest table row. Empty explicit candidate sets permit ordered scanning; missing information does not. If an asserted cage or lookup is unavailable, the named rule returns an instruction gap. Exhausting all rules in the active pass also produces a labelled gap rather than an invented move.
7. **Instrumentation rather than method:** stored corner/table labels and last-White-knight fact make explanations and exit audits reproducible; they do not change candidates. Entry predicates and geometrically derived values are recomputed from the board when instructed, not used to force a phase change. Star assertions and exit assertions are observed, not enforced as filters.
8. **Ordinary terminal mechanics:** the runner stops on checkmate, stalemate, insufficient material or an automatic chess draw, preserving and auditing the terminal move. It does not assume terminal means instruction compliance. Claimable threefold/50-move draws are not auto-claimed: the method gives no claim instruction. Board history is preserved in game copies for automatic repetition; a standalone FEN cannot encode earlier repetition history. All supplied game starts use clock zero, as assumed by the text. Acceptance of a nonzero-clock CLI input does not extend the text's guarantee.
9. **Driver choices, not method additions:** seeded selection among the full permitted White set and the stated one-ply geometric Black policy are example choices authorized by “any may be chosen” and the prompt's request to choose Black replies. They are disclosed in `games.md`. The driver's 60-White-move diagnostic cap would report an unfinished trace, not a method rule; it was never reached. No rejected example was searched away to hide a method failure.
10. **Input/setup mistakes, not wording findings:** an initial draft game used Qd1/BKd5 with White to move, so Black was already in queen check and the library correctly rejected it as an invalid position. It was replaced before the saved five games with the valid A starting position. Two draft probe names also incorrectly anticipated which rule would select; their actual candidate results prompted correction of the probe positions/names. These were reviewer setup errors, not rule failures or evidence of ambiguity.

## Findings and uncertainty register

### U1 — overlapping one-line classifications leave a lock lookup unresolved

Exact quotations:

> One-line cage. A queen quarter cage with exactly one interior rank or exactly one interior file. The queen's rank and file are not counted.

> One-rank cage. A one-line cage with exactly one interior rank.

> One-file cage. A one-line cage with exactly one interior file.

> Cage lock square of a one-line cage. For a one-rank cage, the cage lock square of its corner on the queen's rank. For a one-file cage, the one on the queen's file.

> K3 Create the final cage. * There is a one-line cage: move the queen to its cage lock square - Then after any Black move, continue with M1.

Concrete reached witness: before White, FEN `7k/8/5KQ1/8/8/8/8/8 w - - 0 1`, memory `cursor=enter:ZA` initially, resolved `rule:ZB1`, no prior cage memory. Selecting rule **ZB1** says “Move the queen to the square one step diagonally inward from Black's corner. This is mate.” The complete actual line is **1.Qg7#**, terminal FEN `7k/6Q1/5K2/8/8/8/8/8 b - - 1 1` (game E).

The h8–g7 rectangle is a quarter cage under the definition: Black h8 off both queen lines, White f6 outside the whole block, queen g7 not a knight displacement from h8. It has one non-queen rank and one non-queen file, hence is both types. The one-rank prescription picks **e7**, while the one-file prescription picks **g5**. No priority or exclusive classification is stated. The symmetric a8 witness `k7/1Q6/2K5/8/8/8/8/8 b - - 1 1` yields d7 versus b5 and is checked directly in `verify.py`.

**Status:** genuine definitional overlap; no observed operational K3 failure. The reached witness is already checkmate under ZB1's explicit mate instruction, so K3 is not selected there. There is no unfulfilled ZB1 result or continuation in this line. It would be incorrect to present this as a played-game instruction failure. If the dual lookup is required, code raises `INSTRUCTION-GAP [K3]` reporting two matching rows; no choice is invented. Whether any nonterminal position reached by the method requires that ambiguous lookup remains unmeasured. In a legal nonterminal White-to-move position, a 2×2 cage puts the corner king in queen check, so this particular shape cannot be a normal starting K3 position.

### U2 — F2's inward edge at a queen corner is not specified; diagnostic domain only

Exact quotations:

> Inward. Away from the specified board edge or edges, towards the board's interior.

> If the queen stands on a board edge and Black's king is at knight distance, move the queen orthogonally inward to knight distance from Black's king - Then after any Black move, continue with F1.

Witness FEN `7K/8/8/8/8/1k6/8/Q7 w - - 0 1`. Imposed diagnostic memory `cursor=rule:F2`, queen a1, Black b3, White h8. This is a legal chess position, but **not a demonstrated method-reached F2 state**. From a1, moving orthogonally away from the a-file allows **Qc1**, still on rank 1; away from rank 1 allows **Qa5**, still on the a-file. Both arrive at knight distance from b3. Requiring departure from both bordering edges allows no orthogonal move. The text does not select which edge is “specified” in this corner case.

Concrete diagnostic alternatives are `1.Qc1 Ka2` and `1.Qa5 Kc2`, each a legal two-ply chess line; they are not claimed to be authorized method games. The implementation instead stops at `INSTRUCTION-GAP [F2]` before choosing. There is no actual selected F2 move, promised exit failure or impossible continuation demonstrated here: the gap is the unresolved target set in the imposed cursor. Default startup on the same FEN enters C1, not F2. A corner queen and Black off its rank/file would need the whole-board rectangle as its cage, from which White's king cannot be outside; thus a valid cage already excludes this geometry in normal phase-three play. This guard records an undefined request rather than repairing an out-of-domain invocation. The text's reached-position claims were not exhaustively tested.

### Local terminal/continuation and cardinality findings

No **DEEP RED — INSTRUCTION/CONTINUATION MISMATCH** was observed. No played rule's phase exit was contradicted. No selected starred-rule zero/multiple-candidate case was observed. These are limited observations, not proofs or reasons to disable their diagnostics. In particular, the program would preserve and flag a mating White move under C1/C2/C3/K1/K2/K3/F1/F2/F3/F4/M1 if it required a subsequent Black reply. It does not use a win to excuse such a continuation.

The five games' terminal selectors are M2 four times and ZB1 once, each explicitly authorizing mate. Example: game A's final White FEN is `8/k1K5/8/1Q6/8/8/8/8 w - - 32 17`; memory is named M1, corner a8, lock b5, support c7, mating b7. M1 is inapplicable because White's king already occupies c7; M2 supplies **17.Qb7#**, fulfilling its quoted result without a further required Black move. The phase-zero-A probe likewise ends **1.Qb7#** by ZA1, whose delegated result is mate.

No other missing lookup, materially different candidate reading, unsupported playing assumption or operational instruction gap was found in the performed checks. Black's policy is a disclosed example choice, not an unstated assumption that all Black defence behaves that way. No statement is made about unvisited positions, all tie branches, all Black replies or the universal 50-White-move guarantee.

## Selected boundary checks

These are small examples, not exhaustive measurement. Their positions and candidate sets are saved in `checks.json` and hand-checked in `verify.py`.

- **Ties and no cage-size preference:** at `k7/8/8/8/3Q4/8/8/7K w - - 0 1`, K2 returns **Qb2, Qb4, Qd7, Qg7**. Qd7 is already a final lock, while the other permitted choices need not be. The implementation returns all four.
- **Stalemate risk:** in that same position, the chess-legal **Qb6** would stalemate. It is not a method candidate because b6 is a knight displacement from the a8 cage corner, violating the quarter-cage definition. This exclusion comes from the written geometry, not an added stalemate filter. Concrete nonmethod line **1.Qb6 ½–½** ends immediately; the played game B instead uses K2's **1.Qb2 Ka7** and finishes by mate.
- **Already on support:** `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1` starts with White b6 at the support for a8/d7. Phase-four M1 supplies nothing by its explicit condition; M2 gives **1.Qb7#**. No extra king move or phase restart is inserted.
- **Arrival on support:** `k7/3Q4/2K5/8/8/8/8/8 w - - 0 1` selects M1's **1.Kb6**, requires **...Kb8**, resumes named M1, and only then selects **2.Qb7#**. It does not skip the Black reply because the target has been reached.
- **Black reply changes a goal predicate:** from `8/8/1k6/8/8/3Q4/8/7K w - - 0 1`, K1 permits **1.Qd5**, placing the queen at knight distance from b6; **...Ka7** leaves it. The exit remains valid by its last-White-move wording; the method proceeds to phase three rather than returning to phase two. Conversely no global rule advances phases when Black's reply newly makes a goal true: C2's cage test is explicitly after Black; K2/F3's final-cage branch is explicitly after White. White's king cannot newly arrive on its support square through Black moving only Black's king, and Black cannot move the White queen onto a lock. Existing targets are handled by predicates, not invented arrivals.
- **Goal already achieved before an entry:** game B's **2.Qb5 Ka8** is K1 creating a final cage; phase-three entry fails and phase four is entered. A named M1 jump from K2's **Qd7** instead bypasses the phase-four entry check. Both routes are separately checked.
- **F4's unrestricted choice:** `8/8/k7/2K5/1Q6/8/8/8 w - - 0 1` has a cage a8–b4; White c5 occupies the otherwise available follow target. F4 returns **Kc4, Kc6, Kd4, Kd5, Kd6**, with no support-distance tie-break. A concrete continuation is **1.Kd4 Ka7 2.Qb5 Ka8 3.Kc5 Ka7 4.Kc6 Ka8 5.Kc7 Ka7 6.Qb7#**; the first move frees a queen follow rather than requiring a march toward a guessed support before the final cage exists.
- **Both lock orientations:** K3's one-rank probe returns e7–d7 for corner a8, while its one-file probe returns b2–b5. Mating lookup uses the corresponding b6 versus c7 support, respectively.

## Main wording points (two)

1. **Actual unresolved uncertainty: overlapping one-line types.** “exactly one interior rank or exactly one interior file,” followed by “For a one-rank cage ... For a one-file cage ...”, gives two prescriptions when both descriptions hold. Chosen reading: keep both classifications and stop if a required lookup is nonunique. Choosing one interpretation silently would change K3's queen target and later support row. The terminal witness above establishes the overlap but does not establish a reached K3 blocker.
2. **Clear and consequential: phase entry versus named-rule continuation.** “When an instruction names a rule, continue at that rule without rechecking a phase's entry condition,” together with “Black's reply may have left knight distance,” is explicit. Chosen reading follows the cursor and each stated test time. Rechecking entry after every Black move, or advancing immediately whenever a goal happens to hold, would change which rule selects. This was a control-flow implementation requirement, not an ambiguity I needed to repair. It is included because it most affected implementation confidence, not to manufacture a wording complaint.

Wording proposals are confined to `usability.md`.

## Run and inspect

- One decision, all candidates and immediate White terminal audits: `python3 /work/method.py 'k7/8/8/8/3Q4/8/8/7K w - - 0 1'`
- Named resume point, when reconstructing a trace: append, for example, `--cursor rule:F1`. A cursor alone is not evidence that a position was method-reached.
- Reproduce the five games and nine probes: `python3 /work/local_checks.py`.
- Run the small hand-calculated and replay checks: `python3 /work/verify.py`.

`method.py` exposes `select`, `advance`, `audit_white`, `audit_exit`, `Memory`, and explicit `InstructionGap` results/exceptions. `select` names the selecting rule and reports every permitted candidate; `advance` requires the actual Black reply. `games.md` gives each pre-White FEN, selected move, selecting rule, resolved memory, all candidates, and chosen Black move. `checks.json` additionally saves incoming memory and post-move positions. These first-stage artifacts are saved without requesting or performing further measurement.
