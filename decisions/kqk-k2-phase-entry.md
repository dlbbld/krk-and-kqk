# Re-entering phase two after K2

Development investigation, 2026-10-10, on `02c36ac`, runtime source
`296768064c0f1e99`. This is a proposed wording correction, not an adopted change
to the playing instructions. Phases two and three remain separate.

**Decision:** Daniel rejected this continuation on 2026-10-10. Returning to
the current phase and rechecking its entry condition reads unnaturally and
does not express forward phase progress. The verification below remains
evidence of the existing prose/model gap. His requested next investigation
is one smallest valid shrink in phase two, followed by phase three.

## Recommendation

Keep K2's explicit final-cage exit. Replace its non-final continuation:

> Otherwise, after any Black move, continue with K1.

with:

> Otherwise, after any Black move, proceed to phase two.

The existing general instruction then checks phase two's entry condition on
White's next turn. If the queen is already at knight distance, skip phase two
and enter phase three. Otherwise use K1, followed by K2 if K1 supplies no move.
This makes the entry procedure after K2 consistent with the one after C1.

The proposed complete K2 instruction is:

> **K2 Shrink the cage.** If a queen move without crossing Black's rank or
> file creates a valid cage of smaller cage size, play any move creating the
> smallest cage size - Then if there is a final cage, after any Black move,
> proceed to phase four. Otherwise, after any Black move, proceed to phase two.

Keep the check for a final cage immediately after White's move, as in the
current instruction. No knowledge that the final cage survives Black's reply
is required of the player. K1 still completes phase two and proceeds to phase
three even if Black's reply subsequently moves out of knight distance.

## Daniel's examples

With White Ka1/Qf1 and Black Kd5, **1. Qf3+ Kd4 2. Qe2** follows **C1, F3**.
After Kd4 the queen is already at knight distance, so phase two is skipped.

Daniel corrected the second diagram to White **Kh2/Qh1**, Black **Kc5**.
Then **1. Qg1+ Kd6 2. Qg5 Ke6 3. Qf4** follows **C1, K2, F3** in the
implementation. After Ke6 the queen is at knight distance. Re-entering phase
two therefore skips it and proceeds to F3; the written continuation instead
calls K1 directly. This is precisely the phase-entry issue raised by the example.

## Exhaustive comparison

The [retained checker](../tools/checks/kqk-k2-phase-entry-check.py) uses the independent chess
predicates from review07, compares every selected rule and complete move set
against the historical F4-adoption exported graph, and checks remembered continuations. It
then checks the proposed K2 continuation for every permitted K2 choice and
every legal Black reply, including explicit enumeration of those replies.

The graph has **171,108 states, 474,760 White choices and 144,508 starting
positions**, all with a finite mate bound. K2 occurs in **10,688 states**, with
**12,120 White choices and 22,656 reply edges**. Every proposed continuation
agrees with the implementation's next selected rule, full move set and next
remembered phase. Consequently every complete permitted line is preserved,
not merely the maximum or average.

Among non-final K2 continuations, **6,616 reply edges** leave the queen at
knight distance: 6,312 select F3, 256 select F2 and 48 select F4.
The latter two groups give **304 reply edges** where a literal return to
K1/K2 supplies a different move set from the implementation. This discrepancy
requires a correction to the written control flow.

Two examples show why the discrepancy matters:

- White Ka1/Qb1, Black Kg4: phase two permits **1. Qf1 Kg3**. Phase entry
  skips phase two and selects F2's unique **2. Qf5**. A literal return to K1
  instead permits **2. Qe2**.
- White Kd1/Qc6, Black Ka1: phase two permits **1. Qc3+ Kb1**. The queen is
  now at knight distance, but cannot move to another knight-distance square
  with a valid cage, and K2 cannot shrink to a valid cage either. A literal
  return to K1/K2 leaves **no instructed move**. Re-entering phase two skips
  it and selects F4, permitting **2. Kd2, Ke1 or Ke2**. All 48 F4 reply
  cases have this absence of a move under the literal continuation.

With the proposed wording, the verified bounds remain:

| Measurement | Current implementation | Proposed K2 continuation |
| --- | ---: | ---: |
| Mating starts | 144,508 / 144,508 | 144,508 / 144,508 |
| Phase two, maximum White moves | 2 | 2 |
| Phase three, maximum White moves | 23 | 23 |
| Overall longest line, White moves | 32 | 32 |
| Mean of each start's longest permitted line | 14.659507 | 14.659507 |

This mean describes worst permitted continuations averaged over the starting
positions. It is not a mean over games played by people.

## Correction to the earlier review interpretation

Both review07's model and review10's `instructed` function automatically check
phase two's knight-distance entry condition whenever the remembered phase is
`ReachKnightDistance`. The Rust implementation does the same. The model thus
already implements the proposed phase entry after K2, although the written
continuation names K1 directly.

The previous zero-mismatch results establish agreement between those models
and the implementation. They do not establish that the literal K2 continuation
has the same meaning. Review10's observation that a direct rule continuation
does not check phase entry should also have been applied to this non-final
K2 case. The earlier response to that review did not identify that
assumption; this investigation records the correction without rewriting its
historical results.

For historical reproduction, use commit `ce03656`, which retains both the
measured source `296768064c0f1e99` and the original checker. Build that checkout
and run `python review/kqk-k2-phase-entry-check.py`. The opening `02c36ac` names
the investigation source; it predates the committed checker. The relocated
checker refuses today's source. The [results](evidence/kqk-k2-phase-entry-results.json)
record source and checker identities, all counts and example replays.
No Rust source change or new Rust test run is required for this proposal.
The apparent reduction in mental exceptions is a usability judgment;
actual human practice is still needed.
