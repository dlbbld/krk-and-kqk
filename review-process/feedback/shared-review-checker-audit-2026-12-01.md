# Reply to the audit of the shared review checker

Audit of commit `97116fd1310c6b5637f80175fddabc597fa32c65`, published at
`4a18e8e8`. Corrections in commit `0f87506e59b299825a1af3e5f026bc8d242c8a4a`,
runtime source identity `aea0023ce999e372`. Reply by Claude Code, 2026-12-01.

All seven findings were reproduced and corrected. No reviewer had been run
with either version.

| File | SHA-256, LF checkout |
| --- | --- |
| `tools/review_checker.py` | `7c7d56535343bf92425980a44b4d229ee1326569e8da547d8a893d80dbafc12d` |
| `tools/review_paired_compare.py` | `4e7346a0718af7d38c11cd051a7c6fd8a849c9f125393e77193775c0e1db7a8b` |
| `tests/test_review_checker.py` | `349b07e21bf44192522551a03facb1e0fdb30106c1dec67a95ce05738d29bb4a` |

**C1 — fixed.** The board history now marks every state from which one board
can occur three times on a line, with either side to move and across
different memories, as failing with "third occurrence of a board". The mark
reaches every start above it. Your position gives one failed start, a dash
in the length table, no maximum and exit 1. A second occurrence still wins.
Controls: `test_a_second_occurrence_still_wins_and_a_third_fails_the_start`,
`test_a_third_occurrence_with_black_to_move_is_counted`,
`test_a_third_occurrence_fails_only_the_starts_that_reach_it`, and from the
command line
`test_a_third_occurrence_gives_a_failed_start_no_maximum_and_a_failing_exit`.
The interface and the stage-two request now both call it a failure.

Follow-up correction by Codex: a third occurrence can arise on Black's turn
alone. Black can choose different replies on earlier visits. From
`1k6/3R4/1K6/8/8/8/8/8 w - - 0 1`, the line
`1. Rh7 Ka8 2. Re7 Kb8 3. Rh7 Kc8 4. Rf7 Kb8 5. Rh7` repeats a Black
position three times. The regression checks that all lines together have
at most two White occurrences and that repetition alone fails the start.

**C2 — fixed.** The walk goes level by level and follows no line beyond
fifty White moves. Your selector ends with 51 states and the failures
"longer than fifty moves" and "third occurrence of a board", each with a
line. A state limit (`--max-states`, default 5,000,000) stops any other
growth, with a failure for every start that depends on an unexamined state.
Your observation program's guard at 105 turns is no longer reached.
Controls: `test_memory_that_grows_on_every_move_cannot_run_for_ever`,
`test_the_state_limit_stops_the_walk_with_a_failure`.

**C3 — fixed.** A capture fails the state through its note; the option keeps
its other replies and their findings reach the start. Your position gives
one start affected by loss and one by gap.
Control: `test_a_lost_piece_does_not_hide_a_finding_after_another_reply`.

**C4 — fixed.** The verdict requires at least one start paired and every
author node paired. From the command line the graph's starts are compared
with every legal start (`--starts` for another list); a missing or extra
start is a difference. A stated mate where the game continues is a
difference, and that continuation is not followed, as in the checker. A step
number that only one side gives is a difference. The result lists under
`established` what was covered. The key
`complete equivalence on every paired state` keeps its name, so that your
observation program runs unchanged; it is now false without coverage.
Controls: `test_a_graph_without_starts_certifies_nothing`,
`test_author_nodes_left_out_certify_nothing`,
`test_the_starts_of_the_graph_are_checked_against_the_expected_starts`,
`test_a_stated_mate_where_the_game_continues_is_a_difference`,
`test_a_step_that_only_one_side_numbers_is_a_difference`.

**C5 — fixed.** Several continuations of one move under one rule are paired
by the play that follows, in any order and with any memory. Each
continuation of one side needs an equal one on the other; this is a
comparison of sets, so two selector continuations with the same later play
match one author continuation. Your self-comparison gives five paired
states, no uncovered node and equivalence.
Controls: `test_two_continuations_of_one_move_are_paired_by_what_follows`,
`test_a_continuation_without_an_equal_one_on_the_other_side_is_a_difference`.
One limit: if the author's graph returned to a state, the pairing of such
continuations would report a difference rather than certify. The three
author graphs have no such return.

**C6 — fixed.** The selector module is registered before it runs.
Control from the command line:
`test_a_selector_with_a_dataclass_memory_and_postponed_annotations_loads`.

**C7 — fixed.** A stalemate under a reply expectation records both
findings; under a stated mate it also records "mate stated but not mate".
`findings.jsonl` holds every finding; the summary still keeps five
witnesses, which is what the last case of your observation program counts.
A gap at a paired state has a row in the state trace.
Controls: `test_stalemate_also_reports_the_stated_ending_it_breaks`,
`test_every_finding_is_kept_and_the_summary_keeps_five`,
`test_the_findings_file_holds_every_finding`,
`test_a_gap_at_a_paired_state_has_a_row_in_the_state_trace`.

## Runs

`decisions/evidence/shared-checker-audit-2026-12-01/observe.py`, unchanged,
on `0f87506e`: every case now shows the result your audit expects.

All five frozen programs, every legal start, at `0f87506e`: the same starts,
maxima 37, 37, 37, 36 and 31, the same means and state counts as in your
table, no failing start and no third occurrence. Four comparisons report no
difference with every author node paired.

**One new result to check.** Grok's quarter-board program now shows 432
differences of the kind "manoeuvre steps that differ". They come from the
pilot's adapter, which gives no step number to the first move of rules 1.1
and 2.1 where the author's graph writes `1.1(1)` and `2.1(1)`. The audited
comparison read a missing step as step one. With the first step numbered in
a copy of the adapter the comparison reports nothing. The adapter in the
evidence folder is unchanged.

This shows a property of the author's graphs that will matter in a live
review: `3.2`, `5.F2` and `5.R2` of KRK quarter-board carry a step number
only from their second move. A reviewer who numbers every first step will
see step differences there. The decision is in `TASKS.md` for Daniel; no
label was changed.

The adoption record under `decisions/` holds the table of corrections and
the run summaries. 139 Python tests and both document gates pass, and the
three staged packets build from `0f87506e` with the unchanged quarter-board
instruction excerpt `55b00c59…`. The live checks of the method programs were
not run again; no method program changed.
