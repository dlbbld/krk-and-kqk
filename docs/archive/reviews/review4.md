# Review 4: `the-hard-work-claude-krvk`

Date: 2026-08-17

Reviewed commit: `991f1562ca1df2e215524bbcdac67a9656917268`

This is a from-scratch re-review of
[`docs/review3-response.md`](review3-response.md), the implementation changes
that precede it, the subsequent Squeeze removal, and the final current-state
document cuts. It used a fresh isolated WSL release build, exhaustive move and
rule comparisons, controlled child streams for both Python wrappers, and a
`python-chess` reconstruction of each Rust-emitted policy's complete induced
Black-reply graph.

## Verdict

**Request changes.** The executable quarter-board and half-board policies remain
sound under independent exhaustive verification. The response's claim that all
ten findings are fixed is nevertheless too strong. The live half-board method
still contradicts its provenance table; the Squeeze change combines old and
new configurations in the published evidence; both Python tools retain
fail-open or identity gaps; and several current-state method claims are false or
unreproducible.

## Independent policy baseline

The core result passes again:

- `selftest` finds exactly 175,168 legal in-scope positions, no unsolved
  position, and the optimal 16-White-move maximum.
- Quarter-board `allmoves` has no missing or extra state, illegal selected move,
  invalid successor, stalemate, or capturable-rook reply. Across 869,344
  independently generated legal Black reply edges, the induced graph has no
  failure or cycle. Mean length is 21.185376 White moves and the worst case is
  32, attained by 2,940 roots.
- Half-board `allmoves` passes the same checks across 660,148 independently
  generated legal Black reply edges. Mean length is 16.373927 and the worst
  case is 33, attained by 28 roots.
- Fresh real-wrapper runs replay 400/400 distinct canonical starts for each
  reviewed policy. The sampled worst halfmove clocks at mate are 63 and 65.

The findings below do not challenge those executable-policy results. They
concern the claimed human policy, the evidence attached to it, and whether the
tools actually enforce their published contracts.

## Findings

### P1 - The live half-board method still contradicts itself about provenance

The rules section says at
[`docs/krk-daniel-method-audit.md:56`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L56-L59)
that Daniel's tie-break applies throughout. The choice audit repeats at
[`docs/krk-daniel-method-audit.md:110`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L110-L116)
that the keys at all eight sites are Daniel-authored.

The provenance table correctly says the opposite at
[`docs/krk-daniel-method-audit.md:193`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L193-L203):
applying those keys at corner-cage and corner-to-corner was an audit decision,
was never separately ratified, and changes 4,020 and 180 selected actions. The
source call sites are now accurately qualified at
[`src/bin/krk_daniel.rs:3834`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L3834-L3863)
and
[`src/bin/krk_daniel.rs:3985`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L3985-L4017).

The response says the document no longer makes the broad authorship claim at
[`docs/review3-response.md:26`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/review3-response.md#L26-L35),
but the live rules and choice sections still do. The method statement must
distinguish Daniel-selected keys from the two material audit-selected
applications, not defer that qualification until the provenance appendix.

### P1 - The Squeeze removal mixed two configurations in the current ablation evidence

The Squeeze removal itself is extensionally safe: shipped versus
`QSQUEEZE=1` has zero differences across all 175,168 actions, and both are
100%, mean 16.374, worst 33.

The revised ablation table is not internally from the new configuration.
[`docs/krk-daniel-method-audit.md:136`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L136)
combines the new Squeeze-off conversion result with the old Squeeze-on action
difference:

| Comparison | Different actions |
|---|---:|
| shipped vs. bare `--no-tighten` | **52,540** |
| shipped vs. `QSQUEEZE=1 --no-tighten` | **19,224** |
| bare `--no-tighten`, Squeeze off vs. on | **42,140** |

Bare `--no-tighten` now converts only 29,372/175,168 = 16.7679%, with 145,796
loops; among converted roots, mean length is 8.439 and the worst is 14. The
table prints that new conversion beside the old 19,224 difference.

The pair block at
[`docs/krk-daniel-method-audit.md:151`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L151-L165)
has the same problem. Its printed bare commands no longer produce the printed
100%/47 and 100%/68 results:

- bare `--no-tighten` produces 16.7679%; among converted roots, mean length is
  8.439 and the worst is 14;
- bare `--no-herd --no-tighten` produces 16.7679%; among converted roots, mean
  length is 10.772 and the worst is 18;
- the historical 100%, worst 47 and 100% with 18,336 over fifty/worst 68 require
  `QSQUEEZE=1`.

The caveat that the block predates the drop is not enough when the displayed
commands reproduce a different experiment. Add the restore environment to the
historical commands or replace the block with the current pair sweep. The
current all-15-pair conclusion still passes: no pair is removable.

The new source comment also says at
[`src/bin/krk_daniel.rs:603`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L603-L608)
that restored Squeeze decides 8,824 roots when tightening is disabled.
Exhaustive `qrule` attribution gives **42,140**, matching bare
`--no-tighten` with Squeeze off versus `QSQUEEZE=1`. The 8,824 count described
only one subset of the prior 19,224-root comparison; it is not the restored
rule's decision count.

### P1 - `krk_pgn.py` still accepts malformed and contradictory child streams

The parser at
[`tools/krk_pgn.py:64`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L64-L75)
overwrites an unfinished record when another `GAME` begins and never checks for
a residual unfinished record at end of stream. Both controlled forms below exit
zero and render output:

- an unfinished record followed by one valid complete requested record;
- one valid complete requested record followed by an unfinished record.

This shows that the fix described at
[`docs/review3-response.md:39`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/review3-response.md#L39-L47)
is incomplete: empty and simple truncated streams now reject, but these nested
and trailing-unfinished forms do not. A scalar status field can also be
overwritten by a later contradictory marker.

The negative-result gate has another missing branch at
[`tools/krk_pgn.py:115`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L115-L133).
A complete legal checkmating record whose audit result is changed to a negative
value renders without `--allow-nomate`. With the flag it also renders, but adds
a false repetition comment to a checkmated terminal board. The comments at
[`tools/krk_pgn.py:18`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L18-L24)
promise that negative records are printed only through that flag.

Fail-closed parsing needs an explicit record-state machine: reject a new header
while a record is open, reject end-of-file while one is open, reject conflicting
status markers, and require the audit result and terminal board to agree.

### P1 - PGN request/output FEN identity is still placement-only

Inputs are now required to be valid canonical `w - - 0 1` positions, which is a
real improvement. The child output is not checked against that same identity.
The request set at
[`tools/krk_pgn.py:56`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L56)
and the count/membership checks at
[`tools/krk_pgn.py:82`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L82-L94)
compare only piece placement. The child FEN is then trusted for replay and
rendering at
[`tools/krk_pgn.py:96`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L96-L107).

Controlled exact reproductions:

- changing only the child fullmove number from 1 to 42 succeeds and emits the
  changed FEN;
- changing only the child halfmove clock from 0 to 99 succeeds and emits a
  checkmating PGN whose final halfmove clock is 158.

Thus the wrapper can still validate and print a different FEN, including a
replay whose terminal halfmove clock exceeds 100, after refusing the same
discrepancy on input. Match the exact canonical FEN multiset, not only
placement, and enforce the output clock as well.

### P1 - `krk_validate.py` counts distinct strings rather than distinct positions

The new fixed-size checks are useful and the real sampler bug is fixed:
`QSETUP=40` now emits and verifies 400 distinct canonical starts. However,
[`tools/krk_validate.py:106`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_validate.py#L106-L116)
uses raw FEN strings for distinctness, and the replay at
[`tools/krk_validate.py:123`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_validate.py#L123-L143)
does not require canonical in-scope White-to-move KRK starts.

A controlled child supplied 400 complete, legal, checkmating copies of one board
position, changing only the fullmove field from 1 through 400. The wrapper
exited zero, reported "400 distinct starts," and separately reported "400
verified." This contradicts the fixed all-distinct contract claimed at
[`docs/review3-response.md:49`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/review3-response.md#L49-L59).

Normalize and validate every sample FEN, require the exact in-scope canonical
form, and measure distinctness by board position rather than by a raw metadata
string.

### P2 - Both wrappers accept two mutually exclusive methods and silently run quarter-board

Both wrappers require only `any` recognised method at
[`tools/krk_pgn.py:30`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L30-L31)
and
[`tools/krk_validate.py:44`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_validate.py#L44-L45).
Passing both `--daniel` and `--quarter` is therefore accepted. Rust applies the
Daniel preset in its first pass at
[`src/bin/krk_daniel.rs:6489`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L6489-L6492),
sets quarter mode in its second pass at
[`src/bin/krk_daniel.rs:6588`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L6588),
and gives quarter-board precedence at
[`src/bin/krk_daniel.rs:2800`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L2800-L2804).

Both flag orders silently select quarter-board:

```text
quarter and both dual-flag orders: 3f5774768ac6f78b4b11a0ea2f7c4461c496a1842d106177dc05caf31c7f9292
Daniel only:                        a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c
```

A real dual-flag validator run exits zero with quarter-board's worst 32 and
clock 63. This can again attach clean evidence to the wrong named method. Require
exactly one method flag in both wrappers and preferably in the Rust CLI.

### P2 - The quarter audit's setup postcondition is false for every L-route decision

The independent-check paragraph at
[`docs/krk-quarter-method-audit.md:101`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L101-L107)
says setup leaves the rook unprotected zero times. That is true only of the
81,384 direct setup decisions. All **72,640** L-route decisions end after the
first leg with the rook not adjacent to the White king. This is intentional:
the rule at
[`docs/krk-quarter-method-audit.md:55`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L55-L60)
says it is only the first leg toward a protected destination.

The exhaustive check does show that all those intermediate rook squares are
safe and not capturable. State that postcondition, or explicitly limit the
protection claim to the direct one-move branch. The other postcondition counts
in that paragraph reproduce as zero.

### P2 - The claimed source-comment cleanup did not remove the cited stale mechanisms

The response says all three source-comment problems were fixed at
[`docs/review3-response.md:125`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/review3-response.md#L125-L128).
The current source still says:

- [`src/bin/krk_daniel.rs:2321`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L2321-L2327)
  that `quarter()` is an untouched frozen copy and cage creation is off by
  default, although cage creation is on unless `QCREATE=0`;
- [`src/bin/krk_daniel.rs:2430`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L2430-L2434)
  that there is a default strict cage gate;
- [`src/bin/krk_daniel.rs:2448`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L2448-L2453)
  that the gate below rejects every checking shrink, although the actual gate
  is opt-in at
  [`src/bin/krk_daniel.rs:2470`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L2470-L2477).

The live quarter document repeats the inactive-gate explanation at
[`docs/krk-quarter-method-audit.md:262`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L262-L270).
The restored check rule still changes zero actions, even with cage creation or
same-line disabled, but the stated reason and control path are false.

The half-board source also retains the retracted 558 no-action Chebyshev figure
at
[`src/bin/krk_daniel.rs:1546`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L1546-L1550),
while the current audit correctly reports 334 failures: 128 no-action roots and
206 loops.

### P2 - The half-board phase description and one Pass subclause are not faithful to execution

The rules place tightening under "before the cage exists" at
[`docs/krk-daniel-method-audit.md:47`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L47-L50)
and then call all 139,900 composed-layer decisions an entry phase at
[`docs/krk-daniel-method-audit.md:78`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L78-L79).
In source, a current cage is found first at
[`src/bin/krk_daniel.rs:2831`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L2831-L2858),
and only then can tightening run at lines 2859-2866. Genuine no-cage entry
decisions total 82,196 + 4,944 + 220 = **87,360/175,168 = 49.8721%**, not four
fifths. Calling the larger set a composition layer would be accurate; calling
it the before-cage phase is not.

The human Pass rule at
[`docs/krk-daniel-method-audit.md:44`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-daniel-method-audit.md#L44-L45)
also contains two subclauses. Exhaustive canonical `qrule` attributes 1,008
decisions to the in-post subclause and **zero** to the no-closer-king-step
fallback at
[`src/bin/krk_daniel.rs:854`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/src/bin/krk_daniel.rs#L848-L854).
That fallback is another removable human clause after Squeeze.

### P2 - Two published box/cage control counts are no longer reproducible

The current quarter audit says at
[`docs/krk-quarter-method-audit.md:462`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L462-L464)
that relaxed gates make three cage-measure controls change 720, 8, and 28
actions. On the current commit all three change zero actions as shipped.
Restoring the blocked-cut measure makes the shrink control reproduce 720, but
`QBOX=1 QGATE=size QFORCEM=cage` still changes zero, as does
`QBOX=1 QWTIE=cage`. Cage-creation and same-line relaxations also leave the
latter two controls at zero. The document provides no exact command that
produces 8 or 28.

Those two values appear to have survived from an earlier policy. Either publish
the exact current reproducer or remove them; a current-state proof cannot rely
on an unspecified historical configuration.

### P2 - The rewritten documents violate both binding chess-writing contracts

The repository requires unambiguous piece naming and complete generated PGN at
[`CLAUDE.md:4`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/CLAUDE.md#L4-L17)
and
[`CLAUDE.md:20`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/CLAUDE.md#L20-L40).
The response and two current method documents contain **111 occurrences** of
the two ambiguous forms expressly banned by that naming contract: 4 in the
response, 23 in the half-board document, and 84 in the quarter document. They
alternately refer to Daniel and the black king, which is the ambiguity the rule
was written to prevent.

The quarter document also contains:

- an intentionally ellipsized, incomplete negative PGN at
  [`docs/krk-quarter-method-audit.md:379`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L379-L390);
- standalone move fragments rather than complete generated PGNs at
  [`docs/krk-quarter-method-audit.md:85`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L85-L88)
  and
  [`docs/krk-quarter-method-audit.md:543`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L543-L545);
- incomplete FENs at
  [`docs/krk-quarter-method-audit.md:194`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L194-L200)
  and line 544.

The development-history cut made the documents shorter, but it did not make
the surviving live presentation comply with the project's highest-priority
publication rules.

## Lower-severity accuracy and reproducibility drift

- [`docs/krk-quarter-method-audit.md:456`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/krk-quarter-method-audit.md#L456-L459)
  calls 103,880 the result over every placement. That is the legal
  White-to-move population. There are 106,624 cages over all distinct-piece
  placements, or 109,760 over every raw three-square triple. The claimed zero
  box/cage disagreements is correct in all three populations.
- The response promises at
  [`docs/review3-response.md:117`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/review3-response.md#L117-L122)
  that the no-entry4 transposition remains noted in place. The later history
  cut removed the note; the current audit silently carries only the corrected
  result.
- [`docs/review3-response.md:42`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/docs/review3-response.md#L42-L44)
  says a nonzero fullmove number is refused. The actual input contract rejects
  a fullmove number other than 1; a nonzero halfmove clock is the separate
  refusal.
- Both Python tools hardcode a working-directory-relative release binary at
  [`tools/krk_pgn.py:14`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_pgn.py#L14)
  and
  [`tools/krk_validate.py:31`](https://github.com/dlbbld/kbnk/blob/991f1562ca1df2e215524bbcdac67a9656917268/tools/krk_validate.py#L31),
  with no source or commit fingerprint. A stale binary is indistinguishable
  from the reviewed build. This review avoided that ambiguity with an isolated
  target and explicit launch symlink.

## What passed from the response

The following fixes and claims reproduce exactly:

- Half-board composed-return tagging now gives a complete final census with no
  generic, unnamed, sentinel, or Squeeze label: 82,196 corner-cage; 52,540
  tighten; 21,548 march; 7,284 evade; 4,944 entry4; 4,420 `q6`; 1,008 check;
  1,008 in-post Pass; and 220 corner-to-corner, summing to 175,168.
- The source call sites now accurately mark the two material corner keys as
  audit-selected applications.
- Squeeze removal changes zero canonical actions, and `QSQUEEZE=1` restores the
  old policy exactly. Restored Squeeze plus disabled tightening is 100%, mean
  19.992, worst 47.
- `QCTCTB=0` now reports 180 delegated ties and changes 180 actions. The other
  three half-board tie controls reproduce 4,020, 2,240, and 48 restored ties;
  canonical choice points remain total.
- The no-entry4 breakdown is correct: 4,944 no-action roots plus 4 loops,
  converting 97.1753%.
- Quarter final `qrule` attribution sums once to 175,168, while `QFIRES`
  consultations sum to 175,224; close-in is 3,744 versus 3,800 respectively.
- The quarter 8-rule, 2-universal-constraint, 1-conditional count is now stated
  consistently, and the independent no-stalemate and confinement-line
  ablations reproduce 120 and 56 changed actions.
- Cage creation's shipped difference is 5,956 under the strict paired
  ablation; conversion is 7.3529% with 162,288 loops. The old 5,948 value is
  correctly confined to the paired-versus-loose comparison.
- The Rust sampler now excludes uniform picks from the stress half.
  Quarter-board, half-board, and quarter-board under `QSETUP=40` all emit 400
  distinct canonical starts in real runs.
- `krk_validate.py` rejects reduced populations, exact duplicate strings,
  empty or ordinary truncated streams, known failed configurations, and
  over-budget configurations. `krk_pgn.py` rejects noncanonical input and
  positive-result `NOMOVE` records.

The strong result remains the same: both concrete controllers are legal,
complete, cycle-free, and within the fifty-move budget under independent
all-defense verification. The response should preserve that result while
retracting the mixed-configuration measurements and closing the remaining
provenance and validation-contract gaps above.
