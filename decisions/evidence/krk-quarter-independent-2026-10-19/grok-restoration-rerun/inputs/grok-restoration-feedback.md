# Follow-up to the frozen KRK quarter-board measurement

Preserve the original reading, selector, harness, report, result and logs. Your
selector still matches its first-stage SHA-256:
`e04d0a779f502adbed769d52695dd179ff7c9a785817e2dc0324822cf523fb4b`.
Record this feedback as an additional input. This follow-up does not provide
the author's code or known aggregate results.

The reported loop was independently replayed against that exact selector.
Every move is legal and selected by it. Repeating the cycle produces a third
board occurrence, so the implementation failure is real.

The first missed restoration is:

```text
Start: 8/8/8/8/3K4/2R5/8/k7 w - - 0 1
1. Kc4 {R5} Kb1 2. Kb3 {R3} Ka1
Position: 8/8/8/8/8/1KR5/8/k7 w - - 4 3
Memory: continue R2, had_cage=false, targets unset.
Actual selection: R3 Kc2.
```

Your `stamp_after` records whether a cage exists after White's move. R3 puts
our king on a shrink target inside the rectangle, so it records false. Your
R2 immediately returns no candidates on that flag, even though the previous
rule explicitly continues with R2 for restoration. Its fallback then selects
R3 again. This is distinct from Black's reply breaking a cage that existed
after White's move.

As a one-turn diagnostic only, setting had_cage=true in a COPY of this state
causes the unchanged selector to choose only R2 Rc2. That move is legal and
rebuilds the geometric cage. This probe is not a complete correction or a
corrected-method measurement; do not indiscriminately set the flag everywhere.

Please:

1. Explain whether this came from a coding error or your reading of "the cage
   was lost". State the temporal reference you originally assumed and what
   wording would have made the intended restoration clear.
2. Reconcile the implementation with the written R3-to-R2 restoration and keep
   the correction in a separately named selector/version. Preserve all other
   initial readings and tied choices for this comparison. Record exact hashes
   before measuring; do not silently replace the original failed result.
3. Exhaustively measure that separate version, retaining all method memory,
   candidates, Black replies and draw checks. Report all new failures rather
   than adding further playing conditions or fallbacks to obtain success.
4. Reassess the earlier final-target arrival claim with a complete reachable
   line. Its cited starting position Kb3/Rd2 against Ka1 is not connected.
   Keep that question separate from the restoration failure reproduced here.
5. Return the revised source, harness, full report and logs, plus an updated
   access record covering the measurement prompt and this feedback. The
   originally supplied access.md still describes only the first two inputs.

The original aggregate counts have not been independently rerun by the
receiving assistant. This diagnosis establishes the cause of the supplied
witness; it does not claim that all failures disappear after a correction.
Freeze the revised artifacts before any subsequent author-code comparison.
