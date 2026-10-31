# KQK quarter-board: stepping onto a queen shrink target - 2026-10-31

**Development adoption approved on 2026-10-31.** Daniel first asked for isolated
measurements, then replaced the proposed corner-pattern exception with his
edge-opposition condition, and explicitly requested implementation and
publication by commit and push. The experiments below retain their original
unadopted status and identities. Their production baseline was
`ddcd7f85b92efd5b7b0421c85d3352c9c9f3f10b`; no production source was changed
during those measurements. The adopted implementation is described below.

Independent full-graph replay, outcome and longest-line recomputation confirm
all four measurements. The corrected experiment also passes the both-turn
board-history check, with no path having a third visit to the same board.

## Exact experiment

Keep phase one, phase two, the existing queen rules 3.1 and 3.2, all finishing
rules, priorities and ordinary continuations. After 3.1 and 3.2 supply no move,
before the existing king approach/support rules:

1. If our king can legally step onto a queen shrink target, do so. Keep every
   permitted target step. This temporarily loses the quarter cage.
2. After Black's reply, complete a remembered queen step. Determine the corner
   from Black's side of the queen's current rank and file. Move the queen to a
   square guarded by our king that restores a valid quarter cage at that corner.
   Keep every eligible destination; add no minimum-size choice or failure filter.
3. If the restoring queen move creates a one-line quarter cage, proceed to phase
   four after Black replies (with the existing phase-entry scan); otherwise
   continue with 3.1 after Black replies.

Where no king target step is available, retain the existing 3.3/3.4 instructions.
The manoeuvre does not return to phase one or re-enter phase three while its
queen step is pending. No general stalemate test, mate search, new early-mate
exception or fallback restoration is supplied.

Two restoration readings were tested separately:

- **Orthogonal:** the queen restores along its rank or file, like the rook.
- **Queen:** diagonal restoring queen moves are also eligible.

This states the measured interpretation of "as in KRK". Merely permitting the
king step and then restarting the existing phase-three rules is not this
experiment: those rules require the cage that the king step temporarily removes.

## The unrestricted king step fails

Both restoration readings lose universal mate from **27,776 of 144,508 starts**.
There are 72 local failing method states, all ending immediately in stalemate
on the king move. The queen has not yet had its restoring turn, so permitting
diagonal restoration cannot rescue these failures.

Concrete example: **Kd1/Qc1 against Ka2**, White to move. The queen shrink target
is c2. **Kc2 is stalemate.** The queen controls a1, b1, b2 and a3; our king also
controls b1, b2 and b3. Black is not checked and has no legal move.

With a rook on c1 instead, Kc2 leaves **...Ka3** available: the rook does not
control a3 diagonally. The obstruction comes from the queen's extra control,
not a lack of queen moves after Black replies.

- [Counterexample PGN](evidence/kqk-quarter-king-target-2026-10-31/unrestricted-stalemate.pgn)
- [Independent chess-position check](evidence/kqk-quarter-king-target-2026-10-31/counterexample.json)

The unrestricted orthogonal and queen variants have 279,368 and 279,392
reachable method states respectively. Their 116,732 universally mating starts
have a maximum of 27 White moves and mean longest line 11.54977212760854. These
are **successful-subset figures only**, not bounds or averages for a complete
method, and must not be presented as an improvement over the adopted method.

## Separate proposed correction: keep supporting in the corner trap

**Method correction proposed!!!!!!** This exclusion is an additional playing
instruction discovered during the check. It is not adopted, and Daniel's
explicit agreement is required before changing the playing instructions or
production controller.

For the **orthogonal-restoration variant only**, do not use the king-target
manoeuvre when the queen is two squares from a corner along a board edge and
Black is one square from that corner on its other edge. Use the existing
3.3/3.4 king instructions instead. Thus Kd1/Qc1 against Ka2 keeps the old king
support move instead of playing Kc2. Reflect this geometric pattern at all four
corners and exchange rank and file.

This is a local geometric exclusion checked before selecting the king-target
manoeuvre. It is not a request for the player to calculate every Black reply
or detect stalemate generally. It changes neither queen-shrink priorities nor
restoration choices. The diagonal-restoration variant with this exclusion has
not been measured.

## Complete-domain comparison

Each mean weights every legal start once and uses its longest permitted line,
including all permitted White choices and all legal Black replies.

| Variant | Universally mating starts | Maximum White moves | Mean per-start longest |
| --- | ---: | ---: | ---: |
| Adopted baseline | 144,508 / 144,508 | 37 | 15.555540177706424 |
| Unrestricted king step, either restoration reading | 116,732 / 144,508 | Not a complete method | Not a complete method |
| Orthogonal restoration plus proposed corner exclusion | 144,508 / 144,508 | 30 | 13.694660503224735 |

For the corrected experiment, **74,808 starts have a shorter longest line**,
69,700 are unchanged and none is longer. The largest reduction for an individual
start is seven White moves. The graph has 279,368 reachable method states.

The reduced maximum does not establish easier human play: the experiment adds
a remembered two-move manoeuvre and the corner exception. Practical usability
has not been tested. It does not establish optimality or publication readiness.

Every selected experimental king step has one destination. With orthogonal
restoration, each reached pending queen step also has exactly one destination.
In the unrestricted diagonal-restoration variant, 184 pending states have two
queen choices and 200 have one; all choices were retained in the measurement.
There are no missing restoring moves and no new-rule premature mating moves.
The unrestricted graphs are acyclic: the failures come from the stated
stalemates rather than a repetition loop.

The corrected receipt's `corner_exclusion_source_states` counts all reached
3.3/3.4 source states matching the geometric pattern, including states where
our king has not yet reached a neighbouring square. It is not a count of
rejected king moves.

- [Corrected longest game, 30 White moves](evidence/kqk-quarter-king-target-2026-10-31/corrected-longest.pgn)
- [A complete game beginning with the new king step](evidence/kqk-quarter-king-target-2026-10-31/corrected-king-step.pgn)

## Reproducibility

The source is a retained base commit plus one permanent patch per variant:

- [Orthogonal restoration](evidence/kqk-quarter-king-target-2026-10-31/orthogonal.patch)
- [Diagonal restoration also allowed](evidence/kqk-quarter-king-target-2026-10-31/queen.patch)
- [Orthogonal restoration with proposed exclusion](evidence/kqk-quarter-king-target-2026-10-31/orthogonal-exclusion.patch)

The [checker](../tools/checks/kqk_quarter_king_target_experiment.py) reconstructs
the base plus patch into a second fresh directory before accepting results,
requires every runtime file to match the measured tree, and checks the binary
and graph identities against the reconstructed source. It also requires every
production runtime file to remain identical to the base.

The retained base's independent Python-chess verifier replays every White move,
the full set of Black replies, all terminal outcomes and every successor board;
it recomputes the all-successor longest-line values. A separate geometry model
checks every reached new king-target choice and guarded restoration choice,
including mandatory continuation memory and all tied diagonal restorations.
New-rule terminal mates are counted separately as instruction mismatches because
the experimental continuation has no new early-mate exception.

The baseline receipt uses the exact retained
[baseline checker snapshot](evidence/kqk-quarter-king-target-2026-10-31/baseline-checker.py).
The later variants use the exact retained
[experiment checker snapshot](evidence/kqk-quarter-king-target-2026-10-31/experiment-checker.py).
These preserve the actual checker bytes before and after adding the separate
correction experiment. Their root derivation expects the canonical
`tools/checks/kqk_quarter_king_target_experiment.py` location; restore a snapshot
there in an isolated reproduction checkout when reproducing its exact receipt.
The receipts distinguish LF-normalized checker/patch SHA-256, graph SHA-256,
binary SHA-256, runtime source identity and the retained Git base commit.

| Measurement | Runtime source identity | Receipt |
| --- | --- | --- |
| Baseline | `ea507fbdc6f5f47d` | [Baseline results](evidence/kqk-quarter-king-target-2026-10-31/baseline-results.json) |
| Orthogonal restoration | `35572b054f438384` | [Unrestricted results](evidence/kqk-quarter-king-target-2026-10-31/orthogonal-results.json) |
| Diagonal restoration also allowed | `137747500520dad9` | [Queen-restoration results](evidence/kqk-quarter-king-target-2026-10-31/queen-results.json) |
| Orthogonal restoration plus proposed exclusion | `6d0ecb2556821006` | [Corrected experiment results](evidence/kqk-quarter-king-target-2026-10-31/orthogonal-exclusion-results.json) |

The [recording manifest](evidence/kqk-quarter-king-target-2026-10-31/verification-manifest.json)
checks the retained checker snapshots and dependency identities, reconstructs
every measured source again at recording time, and confirms that all tracked
production files are unchanged. These are local development research artifacts;
the new checker, patches and results have not yet been committed or pushed.

Reproduce in a fresh checkout in Ubuntu/WSL with Rust and Python-chess installed.
Run the following for `baseline`, then `orthogonal`, `queen` and
`orthogonal-exclusion`, replacing `VARIANT` each time:

```sh
python3 tools/checks/kqk_quarter_king_target_experiment.py --variant VARIANT --prepare
cargo build --release --bin kqk_daniel --manifest-path target/kqk-quarter-king-target-2026-10-31/VARIANT/source/Cargo.toml --target-dir target/kqk-quarter-king-target-2026-10-31/VARIANT/build
python3 tools/checks/kqk_quarter_king_target_experiment.py --variant VARIANT
```

Preparation refuses to overwrite a reconstruction. `--reuse` reuses an exported
graph but still independently replays it. Graphs and binaries are regenerable
ignored artifacts. Validation uses Ubuntu/WSL, with separate builds; native
Windows execution is not claimed.

## Daniel's follow-up: avoid edge opposition instead of the corner pattern

Daniel rejected the proposed corner-pattern exception as too complicated to
memorize and asked whether this condition would work instead: when Black is
on an edge, our king must not move onto the queen shrink target into opposition;
it should instead remain at king distance one from that same target.

The isolated **orthogonal-edge-opposition** variant replaces the experimental
corner-pattern test completely with this destination condition:

> With Black's king on an edge, do not step onto a queen shrink target if
> that move would put the kings in opposition. Instead, move our king outside
> the quarter cage while remaining at king distance one from that same target.

Opposition here means the kings share a rank or file with exactly one square
between them. Test the proposed king destination, before Black replies. If a
permitted target step remains, use the same remembered orthogonal queen
restoration as above. If none remains because of this condition, use the existing
3.4 supporting move. When our king is farther away, the existing 3.3 approach
instruction is unchanged. The queen rules 3.1 and 3.2 still have priority.

**Result: the complete exported graph is identical to the corner-exclusion
experiment except for its source-identity header.** This includes every starting
position, method-memory state, White choice, Black reply, continuation, terminal
outcome and longest-line value. Consequently all 144,508 starts still mate,
maximum 30 White moves, mean per-start longest 13.694660503224735. Compared
with the adopted baseline, 74,808 starts are shorter, 69,700 unchanged and none
longer. This equivalence is for the method's reached decisions under its
priorities; it is not a claim that the two geometric conditions are equivalent
in arbitrary positions.

For Kd1/Qc1 against Ka2, Kc2 would create opposition with Black on the edge,
so the experiment retains **Kd2**, staying next to the same target c2. The new
check rejects the 72 king-target steps excluded in the earlier experiment.
Every corresponding fallback source state uses 3.4, and every permitted
fallback king move remains at distance one from that same target. No additional
corner exception, stalemate test, target preference or supporting-move filter
has been added. All eight board reflections reject the original trap; a
non-edge opposition control (Ka1/Qb1 against Kd2, Kb2) remains permitted.

This follow-up originally checked Daniel's replacement proposal without
adopting it. His later implementation request authorizes the adoption below.
No new human-memory or practical-usability claim is made.

### Follow-up verification and identity

- Retained base: `ddcd7f85b92efd5b7b0421c85d3352c9c9f3f10b`.
- New runtime source identity: `d0506d81a75c35dd`.
- Reference runtime source identity: `6d0ecb2556821006`.
- Complete graph payload SHA-256, excluding only the first source header:
  `f2a0c4b92b68d7f8163aaa44c0047ae229185ed3c450c0e62f8bda4ac1b28983`.
- [Permanent patch](evidence/kqk-quarter-king-target-2026-10-31/orthogonal-edge-opposition.patch).
- [Results](evidence/kqk-quarter-king-target-2026-10-31/orthogonal-edge-opposition-results.json).
- [Exact source-generator snapshot](evidence/kqk-quarter-king-target-2026-10-31/edge-opposition-checker.py).
- [Exact focused-verifier snapshot](evidence/kqk-quarter-king-target-2026-10-31/edge-opposition-verifier.py).
- [Focused verifier](../tools/checks/kqk_quarter_edge_opposition_check.py).

The full independent Python-chess replay was not repeated: the verifier checks
the entire reference graph against its retained receipt's SHA-256 and compares
the new graph payload byte for byte with that already independently replayed
graph. It separately checks the new opposition condition and eligible target
choices on the complete graph, all 72 same-target supporting fallbacks, mandatory
queen restoration and continuation memory, and reruns both-turn board-history
checks with 250 toy-DAG controls. It reconstructs the new base-plus-patch source
again at recording time, checks its identity against the binary and graph, and
requires all production runtime files to remain equal to the retained base.

To reproduce this follow-up after building/reproducing the reference above:

```sh
python3 tools/checks/kqk_quarter_king_target_experiment.py --variant orthogonal-edge-opposition --prepare
cargo build --release --bin kqk_daniel --manifest-path target/kqk-quarter-king-target-2026-10-31/orthogonal-edge-opposition/source/Cargo.toml --target-dir target/kqk-quarter-king-target-2026-10-31/orthogonal-edge-opposition/build
python3 tools/checks/kqk_quarter_edge_opposition_check.py
```

The focused verifier refuses a payload difference; in that case run the full
experiment driver's independent replay rather than inferring equivalent play.
The prior receipts and checker snapshots remain unchanged. This follow-up used
Ubuntu/WSL and was local development research when measured.

## Adopted implementation

Rule **3.3 Shrink with king and queen** now performs the two-move manoeuvre.
Its compulsory queen step is labelled **3.3(2)**. The existing approach and
same-target supporting instructions become **3.4** and **3.5**. Their stable
internal rule identifiers remain R3/R4; the new manoeuvre uses R5/R5Queen.
The new step first tries the king destination after queen rules 3.1 and 3.2,
and excludes opposition only when Black is on an edge. It adds no corner-pattern
or general stalemate check. The queen restoration is guarded, along a rank or
file, and uses the current-board corner lookup from the measured version.

The new written rules, opposition definition, implementation guide, number
lookup, document model and continuation/uniqueness checkers are updated together.
Both individual manoeuvre steps carry the unique-move marker. The document model
independently explores and solves every legal start and compares both complete
move sets and actual continuation memory with the controller. Regression tests
cover the compulsory queen step after every Black reply in all eight frames,
the opposition fallback, non-edge opposition and the earlier target-switching
cycle witnesses.

The adopted graph has runtime source identity `fec095d1e64333dd`, from source
commit `0bb2693da5fcaad0465ec118a87b306b77a06cbb`.
All 144,508 starts mate within 30 White moves; mean per-start longest is
13.694660503224735. The complete graph equals the edge-opposition experiment
after exactly four public rule-title/number translations. The new
[adoption checker](../tools/checks/kqk_quarter_king_target_adoption_check.py)
enforces that equality, the current instruction/CLI number inventory, unchanged
finishing source and unchanged runtime files of all other methods. The source
was committed before these adopted measurements were recorded as permanent
evidence. The [adoption receipt](evidence/kqk-quarter-king-target-2026-10-31/adoption.json)
checks every runtime file against that real commit; the
[recording manifest](evidence/kqk-quarter-king-target-2026-10-31/adoption-verification.json)
rechecks the source and exact instruction excerpt when retaining the results.

The illustrated guides do not call this method's phase three. Their provenance
gate accepts only the exact LF whole-file pair for the historical KQK
quarter-board source (after public-label translation) and this adopted file:
`35193815082490dee3ed2358d34736c80792a562b67acfe92dc3d6946a7df55b`
to `21b3df6ad4886bcbaa0ac4267c1cee7ab6574ddae5e9751cd6f6a587a40ab9a1`.
Their current linked-controller replay and negative controls pass. This does
not permit arbitrary changes to the quarter-board controller or weaken any
historical source pin.

The shared Python runner accepts `METHOD_BINARY_DIR` for checks using the
common executable selector, so Ubuntu/WSL validation can use
`target/wsl-tests/release` while preserving native Windows build artifacts.
The default executable location is unchanged.

### Adopted verification results

- `cargo test --all-targets`, Clippy with `-D warnings` and `cargo fmt --check`
  pass. Rust builds and execution used Ubuntu/WSL with `target/wsl-tests`.
- [Document model](evidence/kqk-quarter-king-target-2026-10-31/adopted-document-model.json):
  all 279,368 states agree in complete move sets and continuation memory;
  all 144,508 starts mate, maximum 30, no gaps or problems.
- [Explicit continuations](evidence/kqk-quarter-king-target-2026-10-31/adopted-continuations.json):
  every method passes, with the historical negative controls. KQK quarter-board
  checks 1,980,288 nonterminal reply edges with no mismatch, including the
  remembered queen step and its after-White continuation condition.
- [Move counts and markers](evidence/kqk-quarter-king-target-2026-10-31/adopted-move-choices.json):
  the king step has one move in all 1,600 reached source states; the restoring
  queen has one move in all 384 pending states. All methods' markers agree.
- [Exit states](evidence/kqk-quarter-king-target-2026-10-31/adopted-exit-state.json)
  and [skipped conditions](evidence/kqk-quarter-king-target-2026-10-31/adopted-skipped-conditions.json)
  pass on the complete adopted graph.
- [All 64 current example games](evidence/kqk-quarter-king-target-2026-10-31/adopted-examples.json)
  replay through the current controllers, including the two new annotated
  [king-target](../docs/methods/examples/kqk-quarter-king-target.pgn) and
  [edge-opposition](../docs/methods/examples/kqk-quarter-edge-opposition.pgn) games.
  The [adopted longest game](evidence/kqk-quarter-king-target-2026-10-31/adopted-longest.pgn)
  has 30 White moves and records the committed source and runtime identity.
- [The 16 illustrated games](evidence/kqk-quarter-king-target-2026-10-31/adopted-illustrated.json)
  replay all 139 White choices with the current remembered controller state;
  the deliberately false label and unapproved-source edits are rejected.
- [Rule forms](evidence/kqk-quarter-king-target-2026-10-31/adopted-rule-forms.json),
  [unused definitions](evidence/kqk-quarter-king-target-2026-10-31/adopted-unused-definitions.json)
  and the shared glossary/document gate pass. Existing Python tests pass:
  24 document-gate tests, five rule-number tests, nine method-tool tests and
  nine checker-library tests.

The independent replay of the experimental graph is inherited through exact
adopted graph equality after the four stated title translations; it was not
rerun and is not labelled as a new replay. Both-turn repetition checks are
likewise inherited from that identical graph, while the current document model
independently solves and compares the adopted method. These development checks
are not independent instruction-first publication reviews or tested human
usability.

The earlier experiment drivers remain pinned to their base and require
production runtime files equal to that base. To reproduce them after adoption,
use an isolated checkout of `ddcd7f8` and copy the retained checker/evidence
files into it, restoring the appropriate exact checker snapshot at its canonical
path. Do not relax their source checks in the adopted checkout. Then reproduce
the adopted check from `0bb2693` with the reference graph supplied via
`--reference-graph`:

```sh
cargo build --release --bins --target-dir target/wsl-tests
python3 tools/checks/kqk_quarter_king_target_adoption_check.py --source-commit 0bb2693 --reference-graph PATH_TO_REPRODUCED_EDGE_OPPOSITION_GRAPH
python3 tools/checks/kqk_quarter_document_model.py --binary-dir target/wsl-tests/release
python3 tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release
METHOD_BINARY_DIR=target/wsl-tests/release python3 tools/checks/move_choice_counts.py --output target/adopted-move-choices.json
```

The source commit is retained without rewriting it; the later recording commit
adds these receipts and examples without changing runtime source or playing
instructions.
