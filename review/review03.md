# Review of the branch at e12aaa2 — the half-board method after two review rounds

Reviewed 28 September 2026, at Daniel's request, on commit **e12aaa2**.  Scope: the
half-board instructions, the program, and the two earlier review rounds with their
responses.  Quarter-board and KQK were not reviewed.

## Verdict

**The method's guarantee stands, and I found no functional defect.**  Everything
the branch claims about the ordinary rules, Q1 and the two optional hints
reproduces here, including the parts I did not write and the parts written against
me.  Codex's code change in `e12aaa2` is comments and one printed banner — no
move-selection logic.

Three defects remain, all documentary or diagnostic, and one of them is the same
misreading review02 corrected in one place and left standing in another.  A fourth
item is a judgement for Daniel rather than a defect.

## Findings

### R3-1 — [P2] the state excess is still asserted as a count of positions — FIXED

`docs/krk-half-board-prose-vs-program.md` line 77 said "15,468 positions are
reachable under two different holds".  That is the exact misreading review02 found
and its response corrected for the current figures at line 593 — while leaving the
historical sentence asserting it.  An excess of states over positions is not a
count of positions: a position reachable under **all three** histories contributes
two to it.

Measured rather than hedged, with a new `krk_multi hold-census`: of the 175,120
positions the ordinary rules own, **10,208** can be reached under more than one
history — **5,016** under two and **5,192** under all three — and
5,016 + 2 × 5,192 = **15,400**, exactly the current excess.  The mode's own state
total agrees with the audit's (190,520), which is the check that it counts the same
thing.

Both places now carry the measured number.

### R3-2 — [P2] the detail section has no Q1

"The rules in detail" covers **P** and **C**.  **Q1** has no entry: no detailed
treatment, no worked example, no statement of what a reader should check before
trusting it — and it is the one rule whose correct execution the whole guarantee
rests on for its 48 positions, the one most recently rewritten, and the only one
that is a *sequence* rather than a move.

Not written here: Daniel has ruled that detailed instructions and worked examples
come later, for the video.  Recorded so that "later" includes Q1.

### R3-3 — [P3] `prose-cmp` silently ignores `AXIS` — FIXED

`AXIS=narrow krk_multi prose-cmp` reports zero differences and reads as a clean
check of the hint.  It is not: the mode passes `THE_METHOD` explicitly, so `AXIS`
never reaches it.  I ran exactly that command while reviewing, believed it for a
moment, and only caught it because the count disagreed with review02's.

The mode now says so in its own output when `AXIS` is set, and points at the check
that does answer the question.  Which brings a second gap worth closing: the hints'
restriction property was established by an external script needing `rustc`
(`review/review02_hint_check.py`).  It is now checkable from the repository's own
binary as well — `krk_multi hint-subset`:

    AXIS=narrow   restricts 6,592 states; ADDS 0 moves; leaves 0 states without a move
    AXIS=fast     restricts 18,456 states; ADDS 0 moves; leaves 0 states without a move

The counts differ from review02's 9,984 and 27,744 because the domains differ —
that report counts over its 275,472-state comparison domain, this over the 200,208
position-plus-consistent-hold states — and **the property both measure is the same
and both find it holds**: neither hint ever allows a move the method does not.

### R3-4 — Q1 now has no position a reader can set up — Daniel's call

Review02's response removed Q1's FEN example and its explanatory paragraph, at
Daniel's request.  Q1 is now the only rule group in the document with no FEN
anywhere: its shape and its three moves are given in words alone.  The geometry is
correct — see below — but a reader cannot put the shape on a board from the
document, and the project's standing rule is that a position is given as a FEN.

Left as it is, because Daniel asked for the removal.  Flagged because Q1 is the
part of the method a human is most likely to meet cold, at move one.

## What I verified, and how

### The rewritten Q1, in both cases

Read Q1's two cases and checked each against the moves the program actually plays,
not against its own description.  The rank case, which the rewrite states first:

```
[Event "KRK half-board, Q1 in the rank case (kings on rank 1)"]
[Site "krk_multi, exhaustive multi-valued fixpoint"]
[Date "????.??.??"]
[Round "?"]
[White "?"]
[Black "?"]
[Result "1-0"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/5R2/k1K5 w - - 0 1"]

1. Rf4 Ka2 2. Rf3 Ka1 3. Ra3# 1-0
```

The rook goes along its **file** two ranks farther from the rank the kings stand
on, comes one rank back, then travels along its **rank** onto the black king's
**file** — word for word what the document's rank case says, and mate.  The file
case reproduces the same way.  `review-process/q1_edge_line_check.py` covers all
48 roots in both orientations: 48 mates, 96 forced replies, and the other edge
line legal-but-not-mate in 40, illegal in 8.

### Everything else, re-derived

| Check | Result |
| --- | --- |
| `audit-stateful` | 190,520 / 190,520, mean 21.817, worst 47 |
| `audit` (stateless cross-check) | 175,120 / 175,120, mean 21.409, worst 47 |
| `prose-cmp` | 0 differences over 275,472 states |
| `corner-series` | 48 / 48 mate in exactly three, Black forced |
| `stale-entry` | the 48 are exactly the shape; play enters it 0 times |
| `prose-fail` | 0 failing states; 0 permitted stalemates |
| `switch-unique` | one offered switch in 13,872 states, none in 86,480, never more |
| `AXIS=narrow audit-stateful` | 189,968 / 189,968, mean 19.249, worst 39 |
| `AXIS=fast audit-stateful` | 188,776 / 188,776, mean 16.648, worst 31 |
| `hint-subset` | both hints add 0 moves, leave 0 states without a move |
| `review/review02_hint_check.py` | 0 mismatches, 0 added moves, 0 empty sets |
| `review/review_b22be3c.py` | 0 differences over 275,472 states; 48 Q1 mates |
| `krk_daniel selftest` | passes; the file is untouched |
| `tests/evidence_harness.py` | see below |

**The 98-case evidence harness.**  Review02 explicitly did not run it, on the
grounds that its runner assumes Unix paths.  That leaves the branch's most
wide-ranging gate unverified by that round, so I ran it here.  Result recorded in
the response beside this report.

### Codex's code change

`e12aaa2` touches `src/bin/krk_multi.rs` in three places: the module header's mode
list, the doc comment on `solve_all_free`, and the string printed by `audit`.  No
logic, no move selection.  The new banner is correct: that mode is the stateless
cross-check, and the old banner's "mate in one optional, any first cage" had not
described `THE_METHOD` for two days.

## On the two reviews themselves

Review01 and review02 were right on every finding I could re-derive, including
the two that contradicted me, and review02's hint checker is the more independent
of the two artifacts because it computes the expected restriction from coordinates
rather than from this repository's helpers.

The one place review02's response overreached is R3-1: it says the remaining stale
summaries were corrected, having corrected the current one and left the historical
one asserting the same wrong thing.  That is the same shape of error as the one I
made in review01's response — claiming completeness for a class of fix after
handling the instances someone else listed.  Worth naming, because it has now
happened twice in two directions.
