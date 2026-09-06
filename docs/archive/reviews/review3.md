# Review 3: `the-hard-work-claude-krvk`

Date: 2026-08-17

Reviewed commit: `536e596f15a3a981da8c450f03842ae7f5a42a1a`

This is a from-scratch re-review of the response and changes in
[`docs/review2-response.md`](review2-response.md). It used a fresh release build,
re-ran the documented ablations, exercised both Python wrappers with controlled
child streams, and reconstructed the 175,168-state in-scope set and each
Rust-emitted `allmoves` policy's induced Black-reply graph with `python-chess`
rather than the Rust move generator.

## Verdict

**Request changes.** The executable quarter-board and half-board policies pass
exhaustive legality and all-defense convergence checks against an independently
generated reply graph. However, the statement that all nine review-2 findings
are fixed overstates closure. Four release-blocking defects remain in rule
attribution, provenance, and fail-closed validation; several instrumentation
and current-state documentation claims are also still wrong.

## Independent policy baseline

The core policies are in good shape:

- Exactly 175,168 legal in-scope White-to-move KRK states were reconstructed.
- Quarter-board `allmoves` has no missing or extra states, no illegal selected
  moves, and no invalid successors. Across 869,344 independently generated
  legal Black reply edges there are no failures or cycles. Mean length is
  21.185376 White moves and the worst case is 32, attained by 2,940 roots.
- Half-board `allmoves` has the same zero-error checks. Across 660,148
  independently generated legal Black reply edges there are no failures or
  cycles. Mean length is 16.373927 White moves and the worst case is 33,
  attained by 28 roots.
- Fresh Rust `selftest` and `full` runs agree with these results. The shipped
  validators pass 400/400 distinct starts, with maximum mate clocks of 63 and
  65 halfmoves respectively.

These results clear the shared-generator concern. The findings below concern
whether the published human methods, provenance, attribution, and validation
tools faithfully describe and test those working policies.

## Findings

### P1 - Half-board `qrule` conflates 139,900 composed returns

`qrule` resets `LAST_HRULE` and calls `composed()` at
[`src/bin/krk_daniel.rs:5253`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L5253-L5257).
The composed controller then returns directly for tightening and three entry
branches at
[`src/bin/krk_daniel.rs:2833`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L2833-L2870)
without setting that variable. The sentinel is rendered as `ENTRY (no cage
yet): see composed()` at
[`src/bin/krk_daniel.rs:467`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L467).

The exact decomposition of the published generic count is:

| Actual deciding branch | Positions |
|---|---:|
| tightening | 52,540 |
| corner cage | 82,196 |
| corner to corner | 220 |
| entry4 | 4,944 |
| **generic labels printed** | **139,900** |

Thus 52,540 labels are affirmatively false -- those positions already have a
cage -- and the other 87,360 labels discard which entry branch decided. Four
different branch examples all print the same label:

```text
tightening:        8/8/8/8/8/8/4k3/KR6 w - - 0 1
corner_cage():     8/8/8/8/2k5/8/8/K2R4 w - - 0 1
corner_to_corner(): 7R/6k1/8/8/8/8/8/K7 w - - 0 1
entry4:            8/8/8/8/8/1k6/8/K1R5 w - - 0 1
```

This contradicts the claim at
[`docs/krk-daniel-method-audit.md:727`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-daniel-method-audit.md#L727-L742)
that `qrule` identifies the deciding branch. Method dispatch is now correct;
branch attribution is not.

### P1 - The central Daniel-provenance conclusion remains unsupported

The audit now acknowledges at
[`docs/krk-daniel-method-audit.md:842`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-daniel-method-audit.md#L842-L849)
that applying Daniel's keys to orientation, fence, corner-cage, and
corner-to-corner choices was audit-authored and was not separately ratified.
It immediately concludes that every deciding rule is Daniel-authored.

The orientation and fence extensions happen to be extensional no-ops. The two
corner applications are not: they change 4,020 and 180 policy moves,
respectively. Reusing a key that Daniel selected at another decision site is
not provenance for these new applications. The source nevertheless labels
them as Daniel's keys at
[`src/bin/krk_daniel.rs:3800`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L3800-L3819)
and
[`src/bin/krk_daniel.rs:3945`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L3945-L3969).

The policy needs either explicit Daniel ratification or an honest label such
as "audit-derived Daniel-key extension." Until then, the review brief's main
human-provenance requirement is not met.

### P1 - `krk_pgn.py` remains fail-open and can validate a different FEN

The parser collects only `END`-terminated records at
[`tools/krk_pgn.py:56`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/tools/krk_pgn.py#L56-L68),
but the final checks at
[`tools/krk_pgn.py:113`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/tools/krk_pgn.py#L113-L120)
never require the returned records to match the requested count, termination,
or multiplicity. Controlled exit-zero child streams showed that all of the
following return successfully:

- no output for one requested FEN;
- a `GAME` record truncated before `END`;
- only one record for two requested FENs;
- two copies of the first record for two different requested FENs.

The input check constructs `chess.Board` but does not require
`Board.is_valid()`, and it compares only piece placement. This valid FEN:

```text
k7/8/8/8/8/8/8/4K2R w K - 0 12
```

is accepted and emitted as:

```text
k7/8/8/8/8/8/8/4K2R w - - 0 1
```

The castling right and fullmove number are silently removed. Castling rights,
en-passant, and fullmove number are not compared; side-to-move and halfmove
clock are separately rejected. Finally, a controlled positive mate-length
record containing `NOMOVE` is accepted under
`--allow-nomate`, because
[`tools/krk_pgn.py:95`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/tools/krk_pgn.py#L95-L103)
does not require a negative game result before taking the allowed-no-mate path.

The fixes for Black-to-move input, nonzero halfmove clocks, child return codes,
and ordinary `NOMOVE` failures are real. They do not make the wrapper
fail-closed.

### P1 - `krk_validate.py` still accepts reduced and duplicate coverage

The revised validator parses the child's advertised population and sample
sizes at
[`tools/krk_validate.py:53`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/tools/krk_validate.py#L53-L71),
then merely checks that the stream agrees with those advertised values at
[`tools/krk_validate.py:91`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/tools/krk_validate.py#L91-L99).
It never requires:

- a population of 175,168;
- 400 promised and complete records;
- 400 distinct starting positions.

This gap is reachable without a fake child. The documented complete
configuration `QSETUP=40` produces:

```text
validate: 400 games, 399 distinct starts
...
replayed 400 games, 400 verified
```

and exits zero. The duplicate is caused by the stress half being appended
without excluding positions already selected by the uniform half at
[`src/bin/krk_daniel.rs:3541`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L3541-L3563).
A controlled one-position population succeeds; a separate controlled
duplicate-start stream also succeeds.

The new empty-stream, unterminated-record, population-failure, and fifty-move
checks work. In particular, `QCREATE=0` is now rejected with its 3,252
exhaustive failures, and a complete but over-budget half-board ablation is
rejected. The documented 400-game/all-distinct contract is still unenforced.

### P2 - Squeeze is universally dominated in the canonical half-board policy

The human-method document retains Squeeze at
[`docs/krk-daniel-method-audit.md:704`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-daniel-method-audit.md#L704-L705),
and the implementation retains it at
[`src/bin/krk_daniel.rs:573`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L573-L586),
but `composed()` returns from tightening before reaching `daniel2()` at
[`src/bin/krk_daniel.rs:2833`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L2833-L2847).
The exhaustive canonical `qrule` census therefore contains zero Squeeze
decisions. This conclusion does not depend on the broken labels for direct
`composed()` returns: Squeeze is tagged inside `daniel2()`, which `qrule`
instruments correctly.

Disabling tightening changes 19,224 roots. Their subsequent deciding-rule
distribution is:

| Rule reached without tightening | Positions |
|---|---:|
| Squeeze | 8,824 |
| q6 | 6,864 |
| march | 3,176 |
| evade | 360 |

Squeeze is real code, but unreachable under the shipped priority. The 15-pair
sweep did not detect this surviving redundant clause because there is no
independent Squeeze switch. This matters to the stated smallest-human-policy
objective even though it does not harm conversion.

### P2 - The quarter audit still contradicts its `8 + 3` correction

The current-state audit correctly names rook safety and no-stalemate as two
universal constraints at
[`docs/krk-quarter-method-audit.md:557`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L557-L569)
and the conditional confinement-line prohibition immediately afterward. It
then reverts to "eight rules and one constraint" at
[`docs/krk-quarter-method-audit.md:580`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L580-L581)
and again says the list carries one constraint at
[`docs/krk-quarter-method-audit.md:814`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L814-L818).

The new evidence itself reproduces:

- neutralizing every stalemate filter in the quarter family changes 120 moves
  and collapses the result to 6,740/175,168, with 120 immediate stalemates and
  168,308 loops;
- neutralizing the confinement-line prohibition changes 56 moves while
  retaining 100% conversion, mean 21.185, and worst 32.

The honest executable description is eight top-level rules plus three
operational constraints. The response says this was corrected, but the
designated current-state document still says otherwise.

### P2 - The cage-creation table uses the wrong diff baseline and retains the old conclusion

The table defines `allmoves diff` as a comparison to the shipped policy at
[`docs/krk-quarter-method-audit.md:619`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L619-L620),
but reports 5,948 for `QCREATE=0 QCAGE=strict`.

The exact comparisons are:

| Comparison | Different moves |
|---|---:|
| shipped vs. `QCREATE=0 QCAGE=strict` | 5,956 |
| `QCREATE=0` vs. `QCREATE=0 QCAGE=strict` | 5,948 |

The 7.3529% conversion result is correct. The table has placed the paired
ablation difference in a shipped-baseline column. The revised explanation at
[`docs/krk-quarter-method-audit.md:639`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L639-L648)
also correctly identifies cage creation as load-bearing outright, but the old
statement that it carries only the final 3,252 positions survives at
[`docs/krk-quarter-method-audit.md:655`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L655-L656).

### P2 - One stale instrumentation claim and one broken counter remain

First, runtime `QFIRES` output is now honestly labelled `consulted`, but the
audit still says at
[`docs/krk-quarter-method-audit.md:593`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-quarter-method-audit.md#L593-L595)
that the counter records exactly one point of choice and sums once per
position. The default consultation rows sum to 175,224: close-in is consulted
3,800 times, including 56 forcing positions that continue and are finally
decided by waiting. Independent `qrule` final attribution has close-in at
3,744 and sums correctly to 175,168. The document must distinguish consultation
counters from final-rule attribution.

Second, `QCTCTB=0` selects generator order at
[`src/bin/krk_daniel.rs:3813`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L3813-L3819)
but still counts ties using the fully enabled Manhattan/rank key. It changes
180 moves while reporting zero ties, rather than exposing the 180 unresolved
two-candidate choices delegated to generator order. The analogous `QCCTB`
control is wired correctly and reports its 4,020 restored ties.

### P2 - The no-entry4 failure breakdown is copied from the Chebyshev ablation

The half-board audit states at
[`docs/krk-daniel-method-audit.md:796`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-daniel-method-audit.md#L796-L799)
that removing entry4 produces 128 no-moves and 206 loops while also reporting
97.1753% conversion. Those counts are arithmetically incompatible.

The fresh exhaustive breakdown is:

```text
mated 170220 / 175168
failed 4948
no move 4944
loops 4
```

The reported conversion percentage is correct. The 128 no-moves and 206 loops
belong to the Chebyshev ablation at
[`docs/krk-daniel-method-audit.md:819`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/docs/krk-daniel-method-audit.md#L819-L820).

## Additional source-comment drift

The runtime behavior is covered by the exhaustive tests, but comments around
the quarter controller preserve the precise semantic confusion exposed by the
cage ablation:

- [`src/bin/krk_daniel.rs:1975`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L1975-L1979)
  still credits cage blocking and the shrink gate with protecting
  `box_area_k`, even though strict `QCAGE` gating is now opt-in;
- [`src/bin/krk_daniel.rs:2292`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L2292-L2300)
  says cage creation is off by default, while the implementation enables it
  unless `QCREATE=0`;
- [`src/bin/krk_daniel.rs:2400`](https://github.com/dlbbld/kbnk/blob/536e596f15a3a981da8c450f03842ae7f5a42a1a/src/bin/krk_daniel.rs#L2400-L2424)
  describes `QCAGE` as the default gate, while strict gating is opt-in.

These are lower-severity than the findings above but should be corrected with
the audit text.

## Disposition of the review-2 response

The following changes genuinely work:

- both target controllers remain exhaustive, legal, cycle-free, and within
  the fifty-move budget;
- explicit method selection and the documented preset-order case work;
- canonical half-board choice keys produce zero ties at the eight instrumented
  sites;
- the cage-creation confound and strict-gate collapse are now acknowledged;
- validator sampling now prioritizes failures and rejects population failures
  and over-fifty configurations;
- Black-to-move and nonzero-halfmove PGN inputs reject;
- ordinary unpermitted no-move output rejects;
- `--no-entry4` reaches the live call site;
- all 15 documented pair interactions reproduce;
- runtime `QFIRES` wording now says `consulted`.

The following claimed closures are partial or incorrect:

- `qrule` dispatches the selected method but does not identify the composed
  half-board branch;
- audit-derived corner choices remain attributed to Daniel without
  ratification;
- both Python wrappers retain reachable fail-open paths;
- the quarter `8 + 3`, cage-ablation, and `QFIRES` corrections are contradicted
  elsewhere in the same current-state audit;
- the corner-to-corner control counter is not measuring the disabled selector;
- Squeeze remains a dominated canonical rule;
- the rewritten no-entry4 failure counts are wrong.

The strong core result should be retained: both executable policies have now
survived an independent exhaustive legal-reply proof. The human-method and
tooling claims should not be declared closed until the remaining attribution,
provenance, validation-contract, and documentation defects above are fixed.
