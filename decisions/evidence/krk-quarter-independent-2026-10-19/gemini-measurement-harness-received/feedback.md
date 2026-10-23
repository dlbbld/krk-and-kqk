# Feedback on the received KRK quarter-board measurement harness

Retain the original running run and its complete console output before making
any change. Keep the independent selector and first reading frozen. Record this
feedback as an additional input in the second-stage access log. This feedback
does not disclose the author's code or known method measurements.

Received harness raw SHA-256:
`7b6fc3dc828ce7e3ceac130b81101865b373175f401d83ba8b34088437d118b6`.
Frozen selector raw SHA-256:
`89b377d636fc9ef515226b190c2bf42723752394fd56da00c2f497daef0fcbd4`.

Small synthetic controls on the actual graph-analysis body reproduced these
issues. They are analyzer tests, not games or failures of the chess method.

1. **Threefold history pruning.** An acyclic path with White-to-move board
   sequence A, B, A, C, A, using distinct method memories, contains three A's.
   The analyzer marks a twofold repeat but reports zero threefolds. After the
   second A, its child C may have no repeated board wholly inside its own
   descendant graph; pruning there loses the earlier A occurrences. History
   accumulated before C still matters. Add positive and negative controls for
   repeats separated by unique positions, on both sides' turns.
2. **Universal statistics.** A root with one mate choice and one rook-losing
   choice is correctly flagged as failing, but still receives numeric all-start
   maximum and mean. Those all-start values must be undefined if any start
   fails or the run is incomplete. Report successful-cohort figures separately.
3. **Failure reporting.** A cyclic root is excluded from max_moves, then indexed
   unconditionally in the lengths list and raises KeyError. Preserve and report
   failure categories even when some roots have no finite mating value.

After the original run finishes, report whether these cases affect its result.
If the complete graph is acyclic and the exact possible-twofold counts on both
turns are zero, threefold is excluded without that recursive pass. If the graph
has no failing starts, the statistics issue does not by itself invalidate that
run's numbers. Do not infer either condition without the actual output.

If repair is needed, identify the revised harness and retain the original run,
hashes and results. Do not alter the selector to improve the result. A new
selector interpretation or coding correction would be a separate run. Supply
measurement.md, reproducible commands, full result/failure table, longest-line
or failure FEN/PGN, and an updated access log. Do not consult the author's code
or prior measurements yet. Freeze all completed measurement artifacts before
the comparison stage.
