# Complete Knight Follow demonstration - 2026-11-18

Daniel requested one complete main game that starts without a possible
one-move cage construction, first reaches a king-free edge file, and teaches
the method's cases through mate. He then requested two inversions, preferably
one from a rank and one from a file. This selection prioritizes the requested
cases over the shortest or simplest demonstration.

## Selected game

The [sixteen-move game](../docs/methods/examples/kqk-knight-follow-illustrated-complete.pgn)
starts with White Kb1/Qd7 against Black Kc3:

`1.Qa7 Kb4 2.Qa2 Kb5 3.Qa3 Kc4 4.Qe3 Kd5 5.Qf4 Ke6 6.Qg5 Kf7
7.Qh6 Kg8 8.Qf6 Kh7 9.Qg5 Kh8 10.Kc2 Kh7 11.Kd3 Kh8 12.Ke4 Kh7
13.Kf5 Kh8 14.Kf6 Kh7 15.Kf7 Kh8 16.Qg7#`

- No initial queen move builds a valid cage. Move 1 reaches the king-free
  a-file, without going to a corner. Move 2 builds a 56-square cage and
  move 3 shrinks it to 48 squares, counting the queen boundaries.
- Move 4 inverts from the a-file, changing the cage corner from h8 to a8.
  Three following moves take the queen to h6. Move 8 inverts from the
  h-file, changing the corner back to h8. Move 9 follows to the lock square g5.
- The king approaches the support mating square f7 via b1-c2-d3-e4-f5-f6-f7:
  four diagonal steps, then two straight steps. The queen mates on g7.

The companion now has this one main walkthrough. The previous games remain
as checked PGNs. Eight short examples include the rank-inversion counterpart,
restoring knight distance and the king waiting move; these last two do not
occur in the selected main line. The companion does not claim that this
one line contains every instruction.

Deep-red rings mark the occupied queen cage lock square and the king support
mating square during the approach, including the target-cage overview.
Mating diagrams omit both rings. The manuscript retains its earlier figure;
its caption now identifies a retained example instead of the former Game 2.

## Why the two inversions use parallel edges

The [complete-path result](evidence/knight-follow-complete-demonstration-2026-11-18/inversion-paths.json)
covers all 144,508 legal starting positions and 176,756 method states in the
current Knight Follow graph. No root has a path containing both rule 3.2
and rule 3.3. The maximum number of inversions in any game is two; both
must therefore be of the same type. This is a computational result for the
current method, not an added playing restriction or an informal geometric proof.

The [path checker](../tools/checks/knight_follow_inversion_paths.py) works
backwards through the acyclic graph. At each state it retains every attainable
suffix mask: no inversion, rank only, file only, or both. It also computes
the maximum inversion count. Every edge must lead to a lower-valued state.

## Source identity and verification

The exact games, checkers and rendered companions are in commit
`1e61f7d9128187498fda08fc276fd2f5ffba45de`. The PGN and graph use unchanged
production source from commit `e4ac72ab49ccfd1b098e4d55c4f52ca4e8ad6f29`,
runtime identity `f22ca3c8c77ccf8d`. The source identity was checked at
recording time. The [manifest](evidence/knight-follow-complete-demonstration-2026-11-18/manifest.json)
records checker Git-blob hashes (LF bytes) and result hashes. No controller
or playing instruction changed. Controller execution and graph export used WSL.

The [feature check](evidence/knight-follow-complete-demonstration-2026-11-18/features.json)
independently verifies the initially unavailable construction, edge-file
preparation, cage areas, both inversions and their changed corners, four
following moves, and the final king route. All sixteen White moves and rule
labels match the current stateful controller. The
[retained-game check](evidence/knight-follow-complete-demonstration-2026-11-18/all-games.json)
passes all 57 games and 523 White choices, chess legality, final mate, draw
history and the false-label negative control.

To reproduce the inversion analysis, build the cited production source and run:

```text
kqk_daniel --knight-follow graph > target/knight-current-teaching.tsv
python tools/checks/knight_follow_inversion_paths.py --graph target/knight-current-teaching.tsv --output target/knight-inversion-paths.json
```

The graph's raw LF-byte SHA-256 is retained in the result. This analysis does
not replace the publication gate or constitute a new independent AI review.

All eight companion pages were rendered and visually inspected. The six final
king-approach diagrams have both red rings; the mate has neither. The manuscript
builds without warnings, retains 25 pages and changes visually only on page 6,
which was inspected. The document dependency and whitespace checks pass.

## Update, 2026-11-23

Knight Follow's support mating square changed on 2026-11-23; see the
[adoption record](kqk-knight-follow-support-square-2026-11-23.md). The
game's first eight moves are unchanged. Its king now walks d2-c3-c4-c5-c6,
one diagonal step followed by three straight steps, and the queen mates on
move 13 as before. The text and evidence above describe the game as it was
on the date of this record.
