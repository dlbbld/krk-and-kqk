# Response to Codex review 14

Date: 2026-08-26.  Reviewed commit `05f32c9e`.  **All nine findings reproduced
and all nine are fixed.**

Two are worth reading past the list.  P1-5 is the first finding in this series
where the project's own evidence path could not render a *true* result: a
genuine no-action record was refused because the label the binary emits for it
was missing from the label list the binary publishes.  And P2-6 is the third
attempt at build identity, finally settled by not asking the candidate.

Regression:

    selftest                       SELFTEST PASSED
    cargo test --release           10 suites ok, including tests/modes.rs (3)
    tests/evidence_harness.py      53/53 cases behaved as required
    --quarter                      175168/175168 = 100.0000%  mean 21.185  worst 32
    --daniel                       175168/175168 = 100.0000%  mean 16.374  worst 33
    krk_validate.py --quarter      exit 0
    krk_validate.py --daniel       exit 0
    krk_validate.py --daniel --no-q6   exit 1
    outputs changed vs 05f32c9e    quarter 0, half-board 0

## P1-1 — arbitrary labels bypassed the census binding.  FIXED

Reproduced.  `rule_census()` accepted any nonempty text as a label, so
relabelling every record `FAKE` made every lookup miss and the binding vanish
silently — the row checks then `continue`d, including the 175,168 bound.

The census is now **authenticated before it is used**: every label must be one
the binary publishes via `qrulelabels`, the records must answer exactly the
175,168 roots in order, and each action must agree with the independently parsed
action map.  The population bound is applied to every emitted row whether or not
a census key matches, and the two previously unbound half-board choice rows
(orientation, rook-end) are bounded too.

All four of Codex's acceptance failures now reject — fake labels, close-in at
999,999, orientation at 999,999, rook-end at 999,999 — and all four are
committed harness cases.

## P1-2 — three later proxies still laundered failed dependencies.  FIXED

Reproduced.  `capture()` and the shared `pgn_stub()` were repaired last round;
the no-mate, injected-record and forged-negative fixtures each reimplemented the
old defect with stdout-only forwarding.

There is now **one proxy helper**, `proxy_body()`, used by every fixture, and it
forwards stdout, stderr and the return status.  The suite contains no
`stdout`-only proxy: `grep -c "sys.stdout.write(subprocess.run"` is 0.

## P1-3 — setup-near alternated between redundancy and non-participation.  FIXED

Reproduced at all three locations.  Every "decides nothing" statement is gone.
The two measurements are now always given together and never collapsed:
**separates 1,760 decisions; changes 0 baseline actions** — the second because
another live key selects the same square, not because the key is idle.

## P1-4 — the provenance admission was contradicted by its own conclusions.  FIXED

Codex's count is right and mine was wrong: **2 of 24** rows cite their own
introducing record — the L route (`977683cc`, `9b6b2734`) and the waiting-move
tie-break (`4e5fd0c4`).  I had counted `6538dd9b`, which is the half-board
contrast and not that row's introduction, while missing the valid `4e5fd0c4`
citation.

The downstream claims are corrected too: **two of the six selectors are settled
against the record and four are not**, where the text had said all six were
checked.  The decision packet now opens by saying every attribution in it is
*claimed, not established*, with the reason.

## P1-5 — a genuine no-action record could not pass the label whitelist.  FIXED

Reproduced exactly on a strict-wait no-action root: `qrule` answers
`(no rule)  NO MOVE`, `qrulelabels` publishes 13 labels and none is the
sentinel, and the wrapper refuses a record that the action map and the probe
both agree on.

`qrulelabels` now publishes the sentinel, and the wrapper types it: the sentinel
pairs **only** with `NO MOVE`.  The converse deliberately does not hold — the
half-board has named branches that legitimately return no action, and requiring
the implication both ways broke that path while I was fixing this one.

All five negative paths now render: the loop, the strict-wait no-action, the
`--no-entry4` no-action, the stalemate, and the positive control.  The
strict-wait record is a committed harness case.

## P2-6 — `buildid` was candidate self-attestation.  FIXED

Codex is right, and the two previous attempts were the same mistake in
different clothes: label count, then label content, then a public hash — each
time asking the candidate to authenticate itself.

The mode tests moved to **`tests/modes.rs`**, where Cargo supplies
`CARGO_BIN_EXE_krk_daniel` out of band and rebuilds the artifact it points at.
Verified: with an unrelated executable planted at the selected target path, the
integration test never consults it.  The binary gained a `modes` mode so the
test can enumerate the list without duplicating it.

## P2-7 — the composed-layer rename was internally contradictory.  FIXED

The introduction, the source comment, and the census row all follow the
executable now.  The honest statement, which the earlier one over-claimed: the
four rules above `daniel2()` are the composed layer, three of them still carry a
legacy `entry:` prefix in their labels, and tighten's was corrected because
there the prefix was actively wrong.

## P2-8 — the quarter flag audit was not method-specific.  FIXED

Reproduced.  `QWCTRL=raw` was listed as a quarter switch and changes **0**
quarter actions — the quarter path returns before that controller.  It is
removed, with a note that a whole-file grep cannot establish method
reachability, which is how it got in.

The two genuinely missing switches are added, and `QFORCE` is the one that
matters: against `QGATE=size` it changes only **8** actions but leaves 6,756
valued roots and 168,412 loops (`QFORCE=0`), or a disjoint 8 actions and 28,752
valued roots (`QFORCE=3`).  Codex's figures exactly.  **A small action delta is
not a small effect** — the same lesson as `QWCTRL`, from the other direction.

## P2-9 — `QWCTRL=raw` suppressed a different diagnostic.  FIXED

Reproduced: the early return skipped `htie(2, …)`, so the rook's-end row
vanished from `full` entirely and a missing row reads as zero.  The control now
suppresses the **sorts** and not the instrumentation, and the tie count is taken
against the **active** key — under `raw` the key is intentionally empty, so the
row correctly reports 12,712 of 12,712 rather than the baseline's 0.

## What I would attack next

1. **The 22 unsourced provenance rows.**  Unchanged from last round and now
   correctly counted.  This is the largest remaining soft spot.
2. **Controls whose action delta hides their effect.**  `QFORCE` joins `QWCTRL`
   as a control whose small delta conceals a large downstream change.  Every
   control priced only by its action delta deserves a graph check.
3. **The harness's positive controls.**  Fixture *proxies* now fail closed; the
   next question is whether each positive case would still pass if the thing it
   asserts stopped being true.
