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
  Coordinate this with the vocabulary work already underway. O3's introductory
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
  queen's square to a board corner, is called the **queen box cage**. Coordinate
  its implementation with the vocabulary work already underway.

## Checker maintenance

- [ ] Move the remaining live checkers' default result destinations from
  permanent evidence to ignored `target/`, with an explicit option for recording
  new evidence. Preserve historical files and update any output dependencies;
  the current KQK rule checker already follows this convention.
