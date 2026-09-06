# Review 2: `the-hard-work-claude-krvk`

Date: 2026-08-17

Reviewed commit: `9dd0966541d8cc46032a0aa06d03e6684b272f4c`

## Verdict

Request changes.

The executable quarter-board and half-board policies pass fresh independent
exhaustive verification. The remaining blockers concern the published human
methods, causal ablations, and evidence tooling described as fail-closed.

## Findings

### P1 - The published quarter method can stalemate

The “8 rules + 1 constraint” description names rook safety as the sole
constraint at
[`docs/krk-quarter-method-audit.md:530`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/docs/krk-quarter-method-audit.md#L530-L568),
but the implementation also rejects stalemate candidates throughout setup and
all later rules, including at
[`src/bin/krk_daniel.rs:2014`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L2014),
[`src/bin/krk_daniel.rs:2318`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L2318-L2366),
and
[`src/bin/krk_daniel.rs:2612`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L2612-L2696).

A scratch build neutralizing only those quarter-family filters, while retaining
the evaluator's real stalemate detection, changed 120/175,168 moves and fell to
6,740/175,168 conversions. It produced 120 immediate stalemates and 168,308
downstream loops.

Concrete legal counterexample:

```text
8/8/8/8/8/8/8/k1KR4 w - - 0 1
```

The shipped controller avoids stalemate. The literal published rules permit an
immediate-stalemate rook move. The executable method therefore needs an
explicit “never stalemate” constraint.

The controller also applies `off_his_line` as a cross-cutting condition in both
confinement and close-in at
[`src/bin/krk_daniel.rs:2486`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L2486-L2561).
Neutralizing only that predicate changes 56 moves. If setup and its L-route
remain grouped, the exact controller has at least eight top-level rules plus
three operational constraints: rook safety, no stalemate, and the conditional
confinement-line ban.

### P1 - The half-board “every choice is unique” claim is still false

[`corner_cage()`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L3837-L3856)
minimizes only cage size and retains the first generated rook move when equal
cages exist. The selection therefore depends on rook-ray generator ordering.
[`corner_to_corner()`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L3701-L3724)
likewise selects the first reachable corner from a hard-coded ordering.

Neither live setup choice appears in the
[six-choice audit](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/docs/krk-daniel-method-audit.md#L1044-L1058),
has a counter, or has an explicit Daniel tie-break.

An exhaustive rank/file-transposition check restricted to the relevant setup
states found 780 mismatching starts, including 50 self-transpose starts with
equal alternatives. One such position is:

```text
7K/8/5k2/8/8/8/8/R7 w - - 0 1
```

The recently added entry, orientation, and fence tie-breaks work at their named
sites, but they do not establish the broader “every choice” claim.

### P1 - The validator still passes configurations known exhaustively to fail

Rust `validate()` includes failures in its population, but its second sample
half sorts by `-val`. Since `FAIL == -2`, failures sort behind every successful
game and can occur only through the 200-position fixed stride. See
[`src/bin/krk_daniel.rs:3477`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L3477-L3509).

The exact sanity check requested by the review brief therefore passes a broken
method:

```text
QCREATE=0 --quarter full
    171,916/175,168 mated; 3,252 loop failures

QCREATE=0 tools/krk_validate.py --quarter
    failures in sample: 0; 400/400 verified; exit 0
```

The Python side checks only emitted games. It never asserts 400 records, 400
distinct starts, an empty unfinished record, or 400 verified results at
[`tools/krk_validate.py:39`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/tools/krk_validate.py#L39-L86).
A controlled exit-0 empty stream is reported as “0 games, 0 verified” and exits
successfully.

It also records and prints the halfmove clock without rejecting a value of 100
or greater. The exact half-board configuration with both herding and tightening
disabled remains complete but has 18,336 over-fifty roots and worst 68. Its
validator exits successfully while reporting a halfmove clock of 135.

The validator must require complete records and reject exhaustive failures and
fifty-move violations before it can support a fail-closed claim.

### P1 - The cage-creation ablation does not isolate cage creation

Rule 5 says shrink applies only “with a cage,” but its strict cage precondition
is disabled by default at
[`src/bin/krk_daniel.rs:2391`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L2391-L2403).
When `QCREATE=0`, loose shrink silently takes over no-cage positions:

```text
QCREATE=0
    171,916/175,168 = 98.1435%; 3,252 loops

QCREATE=0 QCAGE=strict
    12,880/175,168 = 7.3529%; 162,288 loops
```

The two ablated variants differ in 5,948 moves. `QCAGE=strict` alone changes no
shipped move, so it is a valid control that preserves the baseline while
enforcing the documented shrink precondition.

At `8/8/8/8/8/2k5/8/RK6 w - - 0 1`, disabling cage creation merely relabels
the shipped decision as shrink under the loose default; the strict gate selects
a different rule. The conclusion at
[`docs/krk-quarter-method-audit.md:607`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/docs/krk-quarter-method-audit.md#L607-L632)
that cage creation carries only 3,252 positions substantially understates its
semantic contribution.

### P1 - PGN validation remains fail-open and rewrites its input position

At
[`tools/krk_pgn.py:77`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/tools/krk_pgn.py#L77-L89),
`NOMOVE` is accepted before the `--allow-nomate` gate. A failing legal root can
therefore produce a “DOES NOT MATE” PGN and exit successfully without
`--allow-nomate`.

Separately,
[`parse_fen()`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L6232)
reads only piece placement. `game_mode()` then
[re-emits the position](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L3148-L3156)
as White-to-move with clock/fullmove `0 1`, and the wrapper trusts that
reconstructed FEN. Inputs with Black to move or a nonzero halfmove clock are
therefore validated as a different starting position. Side-to-move and
fifty-move-budget claims for arbitrary FEN input are unsound.

### P1 - Half-board rule attribution is still unavailable

[`qrule_mode()`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L5105-L5124)
unconditionally calls `quarter()`, and its dispatch receives no method
configuration. `--daniel qrule` consequently reports the quarter method's move
and rule rather than the half-board decision.

Legacy trace output now warns that some labels are obsolete, but it still uses
the legacy cage/controller classifier. For quarter positions it can disagree
with final `qrule` attribution, while some generic stale labels receive no
warning. There is currently no accurate half-board rule-attribution tool, so
the review brief's claim that the tooling shows which rule decided each
position is true only for quarter `qrule`.

### P1 - The designated current half-board document remains internally stale

The document marks everything above line 665 as historical, but material below
that boundary still describes mutually incompatible current policies:

- The
  [“as shipped” table](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/docs/krk-daniel-method-audit.md#L685-L699)
  gives mean 19.858 and worst 41 instead of the current mean 16.381 and worst
  33.
- `entry4` is alternately described as enabled, dropped, and dead, although the
  shipped configuration enables it.
- The current flag-audit counts differ from direct `allmoves` comparisons.
- The Manhattan section reports 558 Chebyshev no-move positions; current output
  has 128 no-moves plus 206 loops, or 334 failures total.
- The provenance table calls rook safety unresolved shortly before recording
  Daniel's ratification.

The designated human-method document therefore still cannot serve as the
single current executable description.

### P2 - Full-audit counters are consultations, not final decisions

Default quarter `QFIRES` counters total 175,224, which is 56 more than the
175,168-position population. Close-in is counted 3,800 times, although only
3,744 positions are finally attributed to it.

[`qbest()`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L1434-L1464)
increments when a candidate exists. In 56 forcing states, close-in is consulted
but execution continues and waiting ultimately decides. Exhaustive `qrule`
final attribution is correct and sums to 175,168; the defect is the underlying
counter and the `full` report's “chosen” wording.

### P2 - Presets and ablations remain argument-order dependent

The old immediate-mode ordering defect is fixed: `allmoves --quarter` and
`--quarter allmoves` are identical. However, `--daniel` resets the complete
configuration at
[`src/bin/krk_daniel.rs:6359`](https://github.com/dlbbld/kbnk/blob/9dd0966541d8cc46032a0aa06d03e6684b272f4c/src/bin/krk_daniel.rs#L6359-L6360).

Consequently, `--no-manhattan --daniel` silently restores Manhattan and remains
complete, whereas `--daniel --no-manhattan` produces 334 failures. This
contradicts the broader nearby statement that results never depend on argument
order.

## Independent verification from scratch

A fresh release build and independent Python-chess reconstruction found:

- exactly 175,168 legal three-piece White-to-move roots;
- no missing or extra policy roots;
- no illegal selected moves or invalid successors;
- no failures or cycles under independently generated legal Black replies;
- quarter: 869,344 reply edges, mean 21.185376, worst 32 across 2,940
  worst-case roots;
- half-board: 660,148 reply edges, mean 16.381120, worst 33 across 28
  worst-case roots.

This does not use Rust's Black-defense generator and independently clears the
shared-generator concern, the live-state scope, and the 32-versus-33 result.

The shipped Python-chess replay samples also pass for the current configurations:

- quarter: 400/400, longest 32, maximum halfmove clock 63;
- half-board: 400/400, longest 33, maximum halfmove clock 65.

## Fresh interaction checks

All 15 pairs of the six active half-board switches were tested. No pair can be
removed while retaining both universal conversion and the fifty-move bound.
The important budget interaction is:

```text
--no-herd                    100%; over50 0;      worst 43
--no-tighten                 100%; over50 0;      worst 47
--no-herd --no-tighten       100%; over50 18,336; worst 68
```

Herding and tightening are therefore jointly budget-critical despite neither
being individually budget-critical. Manhattan is a strict subrule of `entry4`:
adding `--no-manhattan` after `--no-entry4` changes zero moves. Restoring the
two dropped rules showed no masking: `corner-first` changes 592 moves,
`distant-opp` changes 3,360, both change 3,952, and their overlap is zero.

For the quarter method:

- independent enumeration found 103,880 legal cages and zero disagreements
  between `box_area_k` and `cage_size` where a cage exists;
- `QSHRINK=cage`, `QWTIE=cage`, and `QCAGE=strict` individually change zero
  shipped moves;
- `QSETUP=40` remains complete with mean 19.634 and worst 32;
- all shipped quarter tie counters are zero;
- reversing raw equal-side L-route insertion order changes zero of 72,640
  route decisions.

## Review 1 disposition

The following Review 1 findings are fixed:

- Daniel explicitly ratified Manhattan distance and the rook-safety condition.
- The dead quarter setup fallbacks were removed.
- The obsolete `LAST_RULE`/`cagecheck` machinery was removed; quarter `qrule`
  final attribution works.
- `krk_pgn.py` now requires and propagates an explicit method.
- Dominated `corner-first` and `distant-opp` were dropped from the half-board
  policy.
- `--no-entry4` now reaches the live call.
- Raw entry-index, orientation-index, and fence-generation ties were resolved at
  their named sites.
- Immediate mode dispatch no longer changes with `allmoves` argument position.
- Unsupported black-rook UCI input is now documented honestly.

The following are only partially fixed or remain open:

- Manhattan authorship is resolved, but its supporting 558-position
  measurement is stale.
- Quarter final attribution works, but the underlying `full` counters overcount.
- Legacy trace has a disclaimer, but no correct half-board attribution replaced
  it.
- Explicit PGN method selection is fixed, but `NOMOVE` and input-FEN handling
  still fail open.
- Named tie sites were fixed, but live setup choices remain omitted.
- The designated current half-board document remains stale.
- Validation still admits incomplete output, failed methods, and fifty-move
  violations.
