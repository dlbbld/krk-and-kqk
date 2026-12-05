# KRK half-board first reading

## Rule account

### Entry, priority and continuation

- **Start and phase entry.** “Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase.” “Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition.” I use `('phase', 0)` at the start and `('phase', 2)` after a 1.1 move and reply. No phase-entry check consumes a turn.
- **Referral and order.** “When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition.” “From there, check the rules in order and use the first one that supplies a candidate.” At entry the same priority applies, with “If it supplies several candidates, any may be chosen.” A `('rule', number)` memory begins the next scan. A rule with an undefined required lookup returns a gap at that rule.
- **Steps.** “Perform its steps in order before resuming the rule checks as instructed.” A `('step', rule, n)` memory makes the numbered move next, without a rule scan. The 2.R5 and 2.F5 checks themselves are not numbered manoeuvre steps. A check can lead to a new scan without entering the trap manoeuvre.
- **Exit timing.** “**Exit state** describes the position in which a phase is left: after Black's reply to the phase's last White move, or immediately after that White move if it delivers the phase's prescribed checkmate.” “A phase that can end the game says so in its exit state. It adds no check for the player.” Exit descriptions are checked against play and supply no extra move filter. Each phase-two rule has a determinate `expect` for the specific position. Even the opposition checks distinguish the edge and interior cases explicitly, so no entry needs `either`.
- **Metadata.** “Rule numbers identify the phase and the rule within it” supplies `rule` from the labels quoted below. The numbered manoeuvre headings supply `step`. “An instruction marked (*) allows exactly one move when it applies” supplies `one_move`. The quoted reply and mate clauses supply `expect`. A `True` marker is retained regardless of the candidate count.

### Phase zero

Entry is the stated corner and opposition condition: “Black's king is in a corner, the kings are in opposition, and either the kings share a file and the rook stands on the neighbouring file, or the kings share a rank and the rook stands on the neighbouring rank.” Opposition means the kings “share a rank or file with one square between them.” Exit is “checkmate.” For 0.1 “If the kings share a file, perform this three-move manoeuvre” assigns the file-sharing branch. For 0.2 “Perform this three-move manoeuvre” supplies the other branch when reached in order on phase-zero entry. The headings add no condition.

Each row gives `rule`, `step`, `one_move` and `expect`, and the wording that yields the candidate set and continuation. Each starred step claims a single move. All legal moves satisfying the described step are returned.

| Rule | Step | One move | Expect | Wording and memory |
| --- | --- | --- | --- | --- |
| 0.1 | 1 | True | reply | “Move the rook to file c if the kings are on file a, or to file f if the kings are on file h. *” Step 2's “After Black's reply” sets step 2 as the next memory. |
| 0.1 | 2 | True | reply | “After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. *” Compute from the position after the reply to step 1. Step 3's “After Black's reply” sets step 3 as the next memory. |
| 0.1 | 3 | True | mate | “After Black's reply, move the rook onto Black's king's rank: mate. *” Use Black's current rank. No further memory is prescribed. |
| 0.2 | 1 | True | reply | “Move the rook to rank 3 if the kings are on rank 1, or to rank 6 if the kings are on rank 8. *” Step 2's “After Black's reply” sets step 2 as the next memory. |
| 0.2 | 2 | True | reply | “After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. *” Compute from the position after the reply to step 1. Step 3's “After Black's reply” sets step 3 as the next memory. |
| 0.2 | 3 | True | mate | “After Black's reply, move the rook onto Black's king's file: mate. *” Use Black's current file. No further memory is prescribed. |

### Phase one

“**Enter if:** there is no half cage.” “**Exit state:** a half cage.” For a rank cage “the kings are on opposite sides of the rook's rank” and it includes the rook's rank and the edge rank on Black's side. For a file cage the same definition uses files. Depth is “the number of ranks in a rank cage or files in a file cage.” The attack and guard tests mean “a square next to” the respective king, “including diagonally.”

All phase-one rules have `step=None`, `one_move=False` and `expect='reply'` as unnumbered, unstarred moves with the quoted reply clauses. All allow choices whenever the candidate predicate gives more than one move.

| Rule | Condition and all candidates | Written continuation and memory |
| --- | --- | --- |
| 1.1 | “If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make.” Retain the minimum of each available set separately, including all ties. “If both can be made, either may be chosen, even when their depths differ”. | “Then after any Black move, proceed to phase two.” Store phase-two entry, without committing to a direction before Black replies. |
| 1.2 | “If the rook is off the edge, move it to any edge square that Black's king does not attack”. The full set of such legal destinations includes corners. | “Then after any Black move, continue with 1.1.” Store the 1.1 referral. |
| 1.3 | “If the rook is not in a corner, move it to a corner where Black's king does not attack it”. Retain all such legal destinations. | “Then after any Black move, continue with 1.1.” Store the 1.1 referral. |
| 1.4 | “Move the rook to another corner where Black's king does not attack it”. Reached with the rook in a corner in the applicable ordered sequence. Retain all such legal destinations other than its current square. | “Then after any Black move, continue with 1.1.” Store the 1.1 referral. |

### Phase two

“**Enter this phase whenever you reach it.**” “**Exit state:** checkmate.” On entry, “Before your first move in this phase, select the playing direction”. “If only a rank cage exists, the playing direction is rank play.” “Otherwise, if only a file cage exists, it is file play.” “Otherwise, both half cages exist: choose either direction.” Start the appropriate scan immediately and retain both branches if both directions are available. “Keep the chosen playing direction for the rest of the game.” Subsequent referrals and manoeuvre memories encode this direction in the rule label.

The distance used for tightening comes from “**Tightening.** Reducing the depth of a half cage.” For approach, rank play requires Black to be “on a rank immediately next to the rook's rank.” The target begins “on Black's king's file, on the rank immediately next to the rook's rank on the opposite side from Black's king.” The offset is “one square along the same rank towards file h if Black's king is on files a-d, or towards file a if Black's king is on files e-h.” In file play Black is “on a file immediately next to the rook's file.” The target begins “on Black's king's rank, on the file immediately next to the rook's file on the opposite side from Black's king.” The offset is “one square along the same file towards rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king is on ranks 5-8.” A king move toward it follows “Step towards it along the shared rank or file. If neither is shared, step diagonally, reducing both coordinate differences.”

All the following check-list rules are marked `*`, so `one_move=True` and their prose is a claim of one move within the chosen direction. All have `step=None`. All legal matches at the selected rule are returned. For minimization, that includes any ties at the best depth.

| Rule | Condition and candidates from the text | Expect and memory from the text |
| --- | --- | --- |
| 2.R1 | “If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible”. Keep moves achieving the minimum smaller rank depth on an unattacked square. | `reply`. “Then after any Black move, continue with 2.R1.” |
| 2.R2 | “If Black's king is a knight's move from the rook and there is one rank between them, move the rook to the edge file farthest from Black's king's file”. | `reply`. “Then after any Black move, continue with 2.R1.” |
| 2.R3 | “If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge file farthest from Black's king's file”. | `reply`. “Then after any Black move, continue with 2.R1.” |
| 2.R4 | “If the kings stand in opposition, move the rook onto Black's king's rank to check.” | `mate` and no next memory for “A check on rank 1 or rank 8 is mate.” Otherwise `reply` and 2.R1 for “If the check is on another rank, then after any Black move, continue with 2.R1.” |
| 2.R5 | “If our king, the rook and Black's king stand on three consecutive ranks with the rook on the middle one, Black's king is not on rank 1 or rank 8, and either our king is on file c with Black's king on file a or b, or our king is on file f with Black's king on file g or h, move the rook onto Black's king's rank to check”. | `reply`. “Then after Black's reply, if we still have a rank cage, continue with 2.R1.” “Otherwise perform the [trap mate in rank play](instructions.md#trap-mate-in-rank-play-2r5).” Token records the branch to evaluate after Black moves. |
| 2.R6 | “Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square”. A single geometrical king step if legal. When the king already occupies the target, the condition is false. | `reply`. “Then after any Black move, continue with 2.R1.” No saved target. |
| 2.R7 | “Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead”. This is the unconditional end of the list. | `reply`. “Then after any Black move, continue with 2.R1.” |
| 2.F1 | “If you can tighten the file cage by moving the rook to a square Black's king does not attack, tighten as much as possible”. Keep moves achieving the minimum smaller file depth on an unattacked square. | `reply`. “Then after any Black move, continue with 2.F1.” |
| 2.F2 | “If Black's king is a knight's move from the rook and there is one file between them, move the rook to the edge rank farthest from Black's king's rank”. | `reply`. “Then after any Black move, continue with 2.F1.” |
| 2.F3 | “If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook to the edge rank farthest from Black's king's rank”. | `reply`. “Then after any Black move, continue with 2.F1.” |
| 2.F4 | “If the kings stand in opposition, move the rook onto Black's king's file to check.” | `mate` and no next memory for “A check on the a-file or h-file is mate.” Otherwise `reply` and 2.F1 for “If the check is on another file, then after any Black move, continue with 2.F1.” |
| 2.F5 | “If our king, the rook and Black's king stand on three consecutive files with the rook on the middle one, Black's king is not on file a or file h, and either our king is on rank 3 with Black's king on rank 1 or 2, or our king is on rank 6 with Black's king on rank 7 or 8, move the rook onto Black's king's file to check”. | `reply`. “Then after Black's reply, if we still have a file cage, continue with 2.F1.” “Otherwise perform the [trap mate in file play](instructions.md#trap-mate-in-file-play-2f5).” Token records the branch to evaluate after Black moves. |
| 2.F6 | “Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square”. A single geometrical king step if legal. When the king already occupies the target, the condition is false. | `reply`. “Then after any Black move, continue with 2.F1.” No saved target. |
| 2.F7 | “Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead”. This is the unconditional end of the list. | `reply`. “Then after any Black move, continue with 2.F1.” |

In both trap branches, “Perform this two-move manoeuvre” means resume its steps without scanning the earlier rules. The checking move used to enter it has already been played. All legal matches at the step are returned.

| Rule | Step | One move | Expect | Wording and memory |
| --- | --- | --- | --- | --- |
| 2.R5 | 1 | True | reply | “Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. *” Step 2's “After Black's reply” sets the next memory to step 2. |
| 2.R5 | 2 | True | mate | “After Black's reply, move the rook onto Black's king's file: mate. *” Use Black's current file. No further memory is prescribed. |
| 2.F5 | 1 | True | reply | “Move the rook to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead. *” Step 2's “After Black's reply” sets the next memory to step 2. |
| 2.F5 | 2 | True | mate | “After Black's reply, move the rook onto Black's king's rank: mate. *” Use Black's current rank. No further memory is prescribed. |

### Delegated mating moves

The mating steps specify the rook's destination line directly by Black's current square. The geometry of a legal rook move supplies the destination on that line. The word “mate” and its counterparts in 2.R4 and 2.F4 predict what that prescribed move achieves. I encode that claim with `expect='mate'`. I do not search a set of arbitrary mates, choose one by engine evaluation, or require mate before returning the geometrical candidate. The same distinction applies to “to check” and to `expect='reply'`. The selector does not replace a reply continuation with a mate continuation if the board is terminal.

## Terms

| Term or phrase | Reading and definition status |
| --- | --- |
| Legal position and reply, move, check, mate, stalemate, castling rights, halfmove clock | Ordinary chess terms or notation assumed by the instructions. The specific scope is KRK, White to move, no castling rights, with a zero clock at the start. |
| Rank, file, edge, corner, neighbouring line, consecutive lines, knight's move | Ordinary board geometry. Edge squares lie on rank 1 or 8 or file a or h, so corners qualify. Neighbouring lines differ by one. A knight offset is one by two. |
| Opposite sides | The cage definitions require strict separation by the indicated line. A king on the rook's line is on neither side. |
| Opposition | The supplied local definition concerns king placement only. Whose turn it is does not add a condition. |
| Attacks and guards | The supplied adjacency definitions control these terms. “Black's king does not attack” is a geometric destination test independent of whether the king could legally capture a guarded rook. Rule 1.1 explicitly permits a guarded destination. |
| “Smallest”, “tighten”, “tighten as much as possible” | Compare depth in the relevant direction. Making a cage in 1.1 means creating one, while tightening in phase two compares an existing cage with a strictly smaller one. |
| “Farther from” and “farthest from” | Compare ranks or files by absolute coordinate distance. The two opposite edge lines cannot tie on an eight-by-eight board. “Inward” is defined by the given edge. I keep the rook on the same line of travel for the one-square inward alternative. |
| King approach square | One partial definition per direction. Its adjacency precondition is part of the definition. The rank and file cases are transposes. |
| “Moving our king towards a square” | The supplied definition directs a single step, with both coordinates changed when neither is shared. “If our king is elsewhere” is the step's applicability condition after locating the target. |
| Rule condition and “supplies a candidate” | Conditions can be explicit, implicit in the candidate predicate, or unconditional. The ordered scan is defined by first supply, and the text separately claims that a true condition always supplies a move. |
| Manoeuvre, step, “continue with”, “proceed to”, exit state | The instructions define steps and the distinction between rule referrals and phase entry. A result after a Black reply is evaluated on the post-reply board. |
| “To check”, “mate”, “after any Black move” | “Check” and “mate” use ordinary chess meanings. In the mate steps the move is already specified by destination. The exit-state convention expressly permits immediate termination only at a phase's prescribed mate. |
| “Note” and headings | The text excludes Notes from the playing instructions and says headings add no instruction. The rule numbers still identify referrals and output labels. |

## Inferences

- **Ordinary chess mechanics.** Move sets use only legal rook or king moves. A rook sliding onto a named rank changes rank, and a rook sliding onto a named file changes file. The other coordinate is fixed by rook movement. The library enumerates legality and reports outcomes in the local checks. Terminal status, guard strength beyond the written tests, and draw counters do not prune the candidates.
- **Ordinary board geometry.** “One rank between” means a difference of two ranks and the knight condition then requires a difference of one file. The transpose applies to 2.F2. The far edge is opposite the board half that contains Black. The one-square inward alternatives preserve the rook's current rank in rank play and current file in file play. The move is away from the specified edge, as in the definition.
- **Method reading.** When only one direction is picked on entry, the next restart retains it even if the other cage later exists. When both are initially available I evaluate both scans independently and preserve rule and token on each resulting entry. I do not use the starred marker to break ties across branches.
- **Method reading.** In 1.1 I interpret “make” as creating a cage in a direction in which there was none before the White move. On the tested 1.1 referrals no cage already existed. Phase one's entry only checks this on entry, while an explicit referral bypasses that check. The implementation does not promote a referral to phase two based on a fresh cage test.
- **Method reading.** A geometrically specified but illegal move has no legal candidate. If a starred rule in an ordered scan has a true condition and gives a determined empty set, the first-candidate rule permits continuing with a note for the violated cardinality claim. A committed manoeuvre with no legal move returns empty options and a note. An undefined required target or direction gives a labelled gap immediately, since the instruction's permitted set is unknown. No boundary between rules becomes an implicit phase exit.
- **Method reading.** In a phase-zero waiting step the reversal applies when the farther step would go off board. A blocked on-board step would not trigger the reversal. If equal coordinates were ever encountered, every one-square direction increasing the distance would satisfy the literal comparative wording. Equal coordinates did not occur on the checked lines.
- **Method reading.** 2.R5/2.F5 require an actual reply before the board is tested for the surviving cage. Selecting the trap because a move looks like a net would perform manoeuvre steps too early. A reply that restores opposition or changes the approach goal is handled by the resumed rule scan. There is no “target reached” memory and no consecutive king move without a reply.
- **Interface representation.** A gap uses the printed rule label or, for the unnumbered initial direction instruction, its heading. The interface has one gap result shape; if an initial direction choice ever exposes a required lookup gap alongside another branch with candidates, the selector reports the gap because a complete candidate set cannot be returned. I found no such position. Final tokens are null because those moves prescribe mate.
- **No inferred terminal exception.** In particular, 1.1 through 1.4 and 2.R1/2.F1 always keep their written `reply` metadata. I did not infer that any incidental win overrides a continuation. The records below check terminal outcomes separately from written obligations.

## Findings and local evidence

### Deep-red check and starred-rule check

I found no **DEEP RED — INSTRUCTION/CONTINUATION MISMATCH** or starred-rule cardinality violation in the five recorded games or the selected in-method positions checked below. In the five games, every instruction that required a reply received one, every 1.1 exit left a half cage, and the prescribed mates were checkmate. The recorded Black choices exercise particular continuations. The statements that a full pass always supplies a move and that every branch mates within 50 White moves were not verified across all positions. Chess success here is five checkmates. Instruction compliance here is confined to the recorded lines and checks.

### Two independent choices at different stages

- **Phase one.** FEN `8/4k3/8/8/8/8/1K6/R7 w - - 0 1`, memory `('phase', 0)`, rule **1.1**. “If both can be made, either may be chosen, even when their depths differ”. Both `a1a6` (depth 3) and `a1d1` (depth 5) are candidates. The prefix `1.Ra6 Kd8` leaves a rank cage and reaches 2.R1. Minimizing jointly would lose `Rd1` before any reply, despite the explicit choice. This is a wording check, with no mismatch observed.
- **Phase two.** FEN `8/k7/8/1R6/3K4/8/8/8 w - - 0 1`, memory `('phase', 0)`, rules **2.R2** and **2.F6**. “Otherwise, both half cages exist: choose either direction.” Rank play offers `b5h5` with a 2.R1 restart and file play offers `d4c5` with a 2.F1 restart. The two entries reflect the direction choice. Each individual starred rule has one move. Treating the two entries as a tie within either starred rule would misstate what occurred.

### Arrival, occupation, and Black reaching a rule condition

- FEN `8/8/8/4K3/8/7k/8/6R1 w - - 8 5`, memory `('rule', '2.F1')`, selecting rule **2.F6**. “Determine the king approach square anew from Black's king's current position.” “Then after any Black move, continue with 2.F1.” `5.Kf4 Kh2` first reaches f4, then changes the approach target to f3 while attacking the rook. The next move is `6.Rg8` under 2.F3. Treating arrival as an instruction to wait would miss the attack.
- FEN `6R1/8/8/8/5K2/7k/8/8 w - - 12 7`, memory `('rule', '2.F1')`, selecting rule **2.F7** after 2.F6's “If our king is elsewhere, move it towards that square”. The target f4 is already occupied. `7.Rg7 Kh4 8.Rh7#` shows that 2.F7 makes the waiting move, then Black's reply supplies the opposition tested by 2.F4. A saved target or mandatory king approach move would give the wrong candidate at one of these turns.

### Trap continuation

- FEN `8/8/1k6/7R/2K5/8/8/8 w - - 0 1`, memory `('phase', 0)`, rule **2.R5**. “Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the [trap mate in rank play](instructions.md#trap-mate-in-rank-play-2r5).” After `1.Rh6+ Kb7` the memory is `('rule', '2.R1')` and the next candidate is `2.Kc5` by 2.R6. After `1.Rh6+ Ka5` the memory is `('step', '2.R5', 1)` and `2.Rg6 Ka4 3.Ra6#` completes the manoeuvre. An unconditional restart or unconditional trap would fail one branch.
- FEN `4R3/8/8/8/8/3K4/5k2/8 w - - 0 1`, memory `('phase', 0)`, rule **2.F5**. “Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise perform the [trap mate in file play](instructions.md#trap-mate-in-file-play-2f5).” `1.Rf8+ Kg2` returns to 2.F1 and the next candidate is `2.Ke3` by 2.F6. `1.Rf8+ Ke1` instead sets `('step', '2.F5', 1)`. The two steps give `2.Rf7 Kd1 3.Rf1#`. These are the two written continuations tested separately.

### Additional local checks

| FEN | Memory | Rule | Observed move and continuation |
| --- | --- | --- | --- |
| `8/8/8/8/8/R7/7k/5K2 w - - 2 2` | `('step', '0.2', 2)` | 0.2 step 2 | `Rb3 Kh1` sets step 3 and its `Rh3#` is mate. The farther direction from Black initially points off the a-file, so the rook reverses. The earlier preparation move from a2 to a3 was also checked. |
| `8/k7/8/1R6/3K4/8/8/8 w - - 0 1` | `('phase', 0)` | 2.R2 | `Rh5 Ka8` restarts at 2.R1, where White can tighten with `Rh7`. |
| `8/8/8/8/3K4/8/4R3/6k1 w - - 0 1` | `('phase', 0)` | 2.F2 | `Re8 Kh1` restarts at 2.F1, where White can tighten with `Rg8`. |
| `8/8/8/8/7k/8/K7/5R2 w - - 2 2` | `('phase', 2)` | 2.F1 | `Rg1 Kh3` leaves a smaller file cage and restarts at 2.F1, which scans to 2.F6 and `Kb3`. |
| `8/3k4/7R/3K4/8/8/8/8 w - - 10 6` | `('rule', '2.R1')` | 2.R4 | Interior `Rh7+ Ke8` is a check with a reply. The restart at 2.R1 supplies `Kd6` by 2.R6. |
| `5R2/8/8/8/4K1k1/8/8/8 w - - 10 6` | `('rule', '2.F1')` | 2.F4 | Interior `Rg8+ Kh5` is a check with a reply. The restart at 2.F1 supplies `Kf4` by 2.F6. |
| `8/8/8/2R5/2K1k3/8/8/8 w - - 0 1` | `('phase', 0)` | 1.1 | `Rd5 Ke3` leaves a file cage. The rook destination d5 was attacked and guarded, so it qualifies under the explicit 1.1 exception. |

### Missing cases and assumptions

- **No cage on phase-two entry.** The text says “Enter this phase whenever you reach it” and “Otherwise, both half cages exist: choose either direction.” It has no direction choice for neither cage. At FEN `8/8/7R/k7/2K5/8/8/8 w - - 2 2` with deliberately substituted memory `('phase', 2)`, selector result is a **Select rank or file** gap. The actual method arrives at the same FEN by `1.Rh6+ Ka5` from the rank-trap example with `('step', '2.R5', 1)`. That memory produces the prescribed `2.Rg6`. This is a boundary check of the unprovided case, with no in-method failure established.
- **No cage at a tightening referral.** The same FEN with substituted memory `('rule', '2.R1')` produces a **2.R1** gap. “If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible” and “Reducing the depth of a half cage” provide no depth to reduce without an existing cage. An alternative reading would treat that condition as false and continue. I used the existing-cage precondition and report the missing cage rather than treating later rules as recovery. The actual trap memory and line above demonstrate why loss of the rank cage there requires a different continuation. The corresponding file case is handled identically.
- **Undefined approach target.** **2.R6/2.F6** direct “Determine the king approach square anew from Black's king's current position”, but their definitions only supply targets on adjacent ranks/files. If such a lookup were reached without that adjacency or without an on-board target, the rule returns a gap. Reading “If our king is elsewhere” as false whenever the target is undefined would silently advance to a waiting move. No in-method FEN reached that lookup without a defined target in these checks. With a cage, Black two lines away and a blocked closest tightening square are handled before approach where the knight-offset rule applies. For instance the **2.R2** example above returns `b5h5` and never needs an approach lookup in rank play.
- **Legality and progress guarantees.** The text says “The instructions guarantee that a rule whose condition holds supplies at least one move” and that “one pass through the applicable rules supplies a move.” I treated both as claims. I found no position on the checked lines where a true condition produced an empty prescribed candidate set or a pass failed to select. This sample does not establish those guarantees for unvisited positions.
- **Stalemate risk distinguished from method failure.** At FEN `k7/8/K7/8/1R6/8/8/8 w - - 0 1` with `('phase', 0)`, **0.1 step 1** says “Move the rook to file c if the kings are on file a”. `1.Rb5` would stalemate at `k7/8/K7/1R6/8/8/8/8 b - - 1 1`. The legal candidate is `1.Rc4` and the complete line is `1.Rc4 Kb8 2.Rc3 Ka8 3.Rc8#`. No extra stalemate filter is needed to account for this difference.

## Main wording points

1. **“Determine the king approach square anew from Black's king's current position. If our king is elsewhere, move it towards that square”.** I had to decide how to handle the partial definition at an actual rule lookup. The chosen reading looks up a current target, returns a gap if it is undefined, and advances in the scan when the king already occupies a defined target. A reading that treats an undefined target as ordinary inapplicability would authorize a waiting move in the missing case. Once a target is defined, recomputation and the effect of already occupying it are clear.
2. **“If both can be made, either may be chosen, even when their depths differ”.** This is clear. I minimize within direction and keep both directions at 1.1. The cross-direction minimum is listed only for comparison. It would drop the depth-5 `Rd1` in the first example above.
3. **“Move the rook onto Black's king's file: mate.”** I read this as the direct geometrical move and a mate claim. The destination specification is clear. The distinction between checking the result and using it as a selection predicate matters to the implementation. The alternative of searching for a mate or retaining only mating candidates would suppress the very candidate whose promised outcome needs testing if a mate claim fails.

## Run the selector

```sh
python3 -B selector.py '6R1/8/8/8/5K2/7k/8/8 w - - 12 7' "('rule','2.F1')"
```

This prints the 2.F7 candidate `g8g7` and its continuation token. Omit the final argument to use the initial memory. `selector.py` is the main and only implementation.
