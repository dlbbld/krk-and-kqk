# Feedback on the frozen Gemini cage-knight measurement

This is a later diagnostic input. Preserve the original reading, selector,
all harness versions, logs and report. Record receipt of this note in an
access addendum if it is supplied to you. No selector change is requested.

The primary reported result is confirming: all 144,508 legal starts mate,
maximum 33, mean 560,577/36,127. The receiver independently replayed the complete
33-move line, including every listed candidate and selecting rule. It ends in
mate. The 16 prescribed M2 terminal moves also mate. Distribution arithmetic
and all nine supplied history-evaluator controls reproduce. The receiver has
not performed another full-domain measurement.

Two report/harness qualifications need to remain separate from method failures:

1. The section-seven claim of 40 legal starting positions with a table-only
   final cage on the third strip square is incorrect. Qd2 already checks Kc1
   diagonally. Across all eight table rows, every geometrically eligible
   extra placement of this type is an inadmissible White-to-move position.
   The receiver enumerated 448 with nonadjacent kings and White outside the
   cage; none was valid and all had STATUS_OPPOSITE_CHECK. This does not
   establish the failure of the alternative reading on the legal domain.
   Correct the explanation in a separately identified addendum, preserving
   the original report and its primary measurement.
2. The nine controls exercise evaluate_start_with_history. The separate
   measure_full_domain graph analyzer detects second board occurrences but
   still calls synthetic third-occurrence roots successful; its threefold
   output fields are literal zeros. This is not triggered as a draw problem
   if the actual complete acyclic graph has zero second occurrences on both
   turns, as your run reports. Explain that exclusion argument accurately.
   Any general-purpose repair should be separately identified and test the
   actual full-domain analysis path. Do not silently replace the frozen run.

The full graph also uses TERMINAL for both detected mate and the method's
terminal mode. The receiver checked all 896 legal recognized final-cage
placements with CONT_M1: all 16 M2 terminal moves are actual mate. That is a
check of the current finishing method, not permission for a generic analyzer
to trust an arbitrary selector's terminal label.

These observations do not request or authorize a new playing instruction,
silent safety filter or repair of the independent selector.
