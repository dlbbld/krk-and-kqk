# KRK half-board illustrated companion: review of the rebuild

Reviewed commit: `431dc6c7b54ba54bde6463589fdc2810cc89629f`
("Rebuild the KRK half-board illustrated companion").
Runtime source identity: `acfe184fda388108` (`krk_daniel build-id`, macOS).
Reviewer: Claude, 2026-11-14; code-aware review of the companion, its eight
games, the builder and the companion check.
This is not an independent instruction-first review and does not count
towards the two independent AI reviews of the publication gate.

## Verdict

The chess content is correct. All 45 White moves of the eight half-board
games, with their rule labels, agree with the instruction text and with the
current controller. The four new mate-trap games show both replies to
2.R5(1) and 2.F5(1), and the file games are exact reflections of the rank
games.

Four findings remain. None concerns a playing rule; no method change is
proposed.

| # | Finding | Kind |
| --- | --- | --- |
| 1 | The four older games keep a source pin from before phase zero and the mate trap; the check now skips the comparison instead | Provenance |
| 2 | The step-1 captions do not say why Check with mate trap applies | Explanation |
| 3 | The new captions say "line" where the instructions say rank or file, and "crosses the checking line" is not what Black does | Wording |
| 4 | Smaller points: lost game-count guard, a pending note no task tracks, 0.1 steps in the PDF rule map, apostrophes | Minor |

## What the rebuild changed

- Games 1 and 2 (rank play, file play) and the two entry cases (0.1, 1.4)
  are unchanged: same moves, same captions, same source pin.
- Four three-move games were added as games 3 to 6:

| Game | Start (White to move) | Play | Line | Rules |
| --- | --- | --- | --- | --- |
| 3 | White Kc5, Rh6 v Black Ka7 | rank play | 1. Rh7+ Ka8 2. Kb6 Kb8 3. Rh8 mate | 2.R5(1), 2.R6, 2.R4 |
| 4 | White Kc3, Rh4 v Black Ka5 | rank play | 1. Rh5+ Ka4 2. Rg5 Ka3 3. Ra5 mate | 2.R5(1), 2.R5(2), 2.R5(3) |
| 5 | White Ke3, Rf8 v Black Kg1 | file play | 1. Rg8+ Kh1 2. Kf2 Kh2 3. Rh8 mate | 2.F5(1), 2.F6, 2.F4 |
| 6 | White Kc3, Rd8 v Black Ke1 | file play | 1. Re8+ Kd1 2. Re7 Kc1 3. Re1 mate | 2.F5(1), 2.F5(2), 2.F5(3) |

  Game 4 is the example in the method's own explanation of 2.R5.
- The builder draws no cage shading during steps 2 and 3, which matches the
  method's remark that there is temporarily no half cage.
- The companion check gained `--method krk-half-board`, the three step labels
  of 2.R5 and 2.F5, and a source-pin exception (finding 1).

## What was run

| Check | Result |
| --- | --- |
| `half_companion_check.py` beside this review: the instructions implemented from the method text alone, compared with every White move and rule tag of the eight games | 8 games, 45 White moves, 0 differences |
| Same check, caption facts: every named king approach square, every "one reply" claim, and the side Black goes to after 2.R5(1)/2.F5(1) | all agree |
| `tools/checks/illustrated_guides_check.py`, all games | passes: 26 games, 190 White choices, false label rejected |
| Same, `--method krk-half-board` | passes: 8 games, 45 White choices, 25 rule and step labels |
| `tools/checks/example_games_check.py` | 66 of 66 |
| `tools/doc_gates.py`, `pytest tests` | pass; 82 pass |
| Rebuild with `tools/build_illustrated_guides.py` | Markdown and all SVGs byte-identical; the PDF has identical text but different bytes (see minor points) |
| All 13 PDF pages read as images | no clipped caption, no misplaced arrow or shading |

The text-derived check found its own first bug by failing on every phase-two
label, so a wrong label does make it fail.

Not run: the live checks (this commit changes no source), and no check of
the companion by a reader without project knowledge.

## Finding 1: the older games' source pin is stale, and the check now skips it

Games 1 and 2 and both entry cases carry

```text
[Source "5fbec7df062d2463"]
[SourceCommit "e06a5f0e0ab1aa8d5d3b4019ee27a0a0d48d8605"]
```

Commit `e06a5f0` is from 2026-10-31. Its half-board method had rule 1.0 and
no phase zero, and its 2.R5 was King approach. So:

- the entry case for 0.1, dated 2026-11-12, plays the three steps 0.1(1),
  0.1(2), 0.1(3), which did not exist in that source;
- games 1 and 2 label King approach 2.R6 and Wait 2.R7, which were 2.R5 and
  2.R6 there.

Until this commit the check required the pinned sources to equal the current
ones, apart from listed exact file pairs, and it failed for these games. The
commit does not re-pin them. It adds `REPLAYED_SOURCE_PAIR`, which skips the
source comparison for exactly this old commit and the current identity, and
`--method krk-half-board` skips it for every commit.

Consequences:

- The check no longer says anything about the source of the four older
  games beyond "that commit hashes to that identity".
- The lists `APPROVED_FILES` and `APPROVED_BODIES` no longer take effect for
  the only old pin; they are dead code while the exception stands.
- The six Knight Push games, pinned to the same commit, pass through the
  same exception. They were not part of this rebuild.
- The companion now says "Each annotated PGN records its original source
  commit and runtime identity." For the 0.1 entry case that is not accurate.
- The exception names the current identity, so the next source change breaks
  the check again.

Recommendation: re-pin the four older half-board games to the current source
(`338dfa1cc32973a904352723f35a363aef104280`, `acfe184fda388108`), as was done
after earlier changes ("Re-pin the companions after the rule-title fix"),
then remove the exception and the `half_only` skip and restore the single
provenance line. Their moves and labels already replay against that source.
Whether to re-pin the Knight Push games in the same step is a separate
decision.

## Finding 2: the step-1 captions do not say why the rule applies

2.R5 has three conditions: the rank cage has depth greater than one; Black's
king is two ranks from ours with the rook on the rank between; and our king
is on file c with Black on file a or b, or on file f with Black on g or h.
The third is the trap itself: after the refusal our king covers the
neighbouring file, so Black's king is held on the edge file.

| Game | Caption for move 1 | Conditions stated |
| --- | --- | --- |
| 3 | "The cage has depth two. The rook checks on Black's rank. Black crosses the checking line, leaving a cage of depth one. Resume with 2.R1." | depth only |
| 4 | "The rook checks on Black's rank. Black stays on our king's side of that line, so the half cage is gone. Continue directly with step 2." | none |
| 5, 6 | the same with file for rank | as above |

A reader cannot tell from the caption why this position gets the check and
not 2.R6 King approach, which is the rule that would otherwise move here.
The project's own guidance for the companions asks for exactly that:
examples should show what a rule solves, not only carry its label.

Suggested caption for game 4, move 1 (the others follow the same pattern):

> The rank cage has depth four. Black's king is two ranks from ours with the
> rook's rank between them, and our king is on the c-file with Black on the
> a-file: Check with mate trap. Rh5+ checks on Black's rank. Black steps to
> a4, on our king's side of the rook's rank, so there is no rank cage now.
> Continue with step 2.

## Finding 3: "line" for rank and file; "crosses the checking line"

The method writes rank play and file play out separately so that the reader
need not turn a position in the head. The new captions use one neutral text
for both directions:

| Caption (game 4) | Instruction | Suggested |
| --- | --- | --- |
| "The rook already stands at the far end of its line, so step one square inward." | "Move the rook along its rank to the edge file farthest from Black's file. If it is already on that file, move it one square inward instead." | "The rook is already on the h-file, the edge file farthest from Black's file, so it moves one square inward: Rg5." |
| "The rook moves onto Black's line and mates." | "Move the rook along its rank onto Black's file: mate." | "Move the rook along its rank onto Black's file: Ra5 mate." |

"Black's line" in step 3 can be read as Black's rank, which is the wrong one
in rank play.

In games 3 and 5, "Black crosses the checking line" does not describe the
move: Black's king stands on the checked rank or file and steps off it to the
far side. The instruction says "on the opposite side of the rook's rank from
our king". Suggested: "Black retreats to the far side of the rook's rank,
leaving a rank cage of depth one."

The older games say "fence" throughout; the new ones say "cage" and
"checking line". Both are understandable, since the plan defines the fence
as the line that bounds the half cage, but one vocabulary would read better.

## Finding 4: minor points

- **Game count.** The check used to assert the number of illustrated games.
  That assertion was removed and not replaced. Rule coverage is still
  compared, so a lost rule is caught; an extra or unregistered game is not.
- **Pending note without a task.** The TASKS item for refreshing the
  companion and example games was removed. The method's section "The rules
  in detail, with examples" still says its examples "are pending a refresh
  for 2.R5/2.F5 Check with mate trap" and has no example for either rule. No
  open task covers that now.
- **0.1 in the PDF rule map.** The map lists 0.1(1) only. The Markdown guide
  explains that the complete line shows all three steps; the PDF page does
  not carry that sentence.
- **Apostrophes.** The four new PGNs use the typographic apostrophe (’); all
  other PGNs and the method documents use the plain one. They render
  correctly in the PDF.
- **Companion index.** `docs/methods/illustrated/README.md` still says the
  optional half-board switching extension is outside the collection. The
  instructions dropped that variant on 2026-11-12.
- **PDF bytes.** Rebuilding here reproduces the Markdown and SVGs exactly
  and the same PDF text, but not the same PDF bytes. The other three PDFs
  rebuild byte-identically here, so this one was built with different
  library versions. Not a content problem.

## Observation, not a finding

The mate trap is shown only from set positions that start in phase two.
Neither full game reaches it, so the companion does not show the trap
arising in play, at the point where 2.R6 King approach would otherwise move.
A full game that passes through 2.R5 would show that. This is a possible
improvement; the present games are sufficient for rule coverage.
