# KRK half-board edge-push experiment — 2026-11-01

**Experiments only; adopted instructions and production source are unchanged.**
Daniel asked to check his two matching checking threats and their effect on
longest permitted games. The unrestricted priority version lowers the core
maximum from 47 to 38 White moves. A separate refinement retaining current
play in depth-one cages lowers it to 37, with no core starting bound increased.

## The two patterns

The [supplied game](evidence/krk-half-edge-push-2026-11-01/user-example.pgn)
replays legally: all 120 supplied plies, including variations; its main line
ends in mate after 47 White moves.

- Kf1/Ra2 versus Kg3: **Ra3+** allows ...Kf4, ...Kg4, ...Kh4 or ...Kh2.
  Refusal **...Kh2 Rb3 Kh1 Rh3#** is the first fixed finish.
- Kc3/Rh4 versus Ka5: **Rh5+** allows ...Ka4, ...Ka6 or ...Kb6.
  Refusal **...Ka4 Rg5 Ka3 Ra5#** is its structural counterpart.

The refusal branch takes three White moves including the check. Other replies
retreat across the new rook line, leaving a half cage one rank smaller. Resume
ordinary play in the same direction. Refusal temporarily puts both kings on
the same side of the rook's rank: its explicit wait-and-mate routine is part
of the tested variant, rather than an attempted ordinary cage continuation.

Precise experimental family, with Black north of our king: our king is on c
with Black on a/b, or on f with Black on g/h. Black is two ranks ahead; the
rook is on the intervening rank. Existing tightening, evasion and opposition
check priorities precede the new check, which replaces king approach/wait.
An attacked rook is therefore handled by the existing evasion rule first.
Move the rook along its file onto Black's rank to check.

On refusal, Black is on the side edge one rank ahead of our king. Keep our
king fixed. Move the rook along its checking rank to the edge farthest from
Black; if already there, move one square inward. Black is forced onto our
king's rank. Move the rook along its rank onto Black's file: mate.
Reverse north/south and transpose rank/file for the other directions.

Ordinary-chess probes cover all **528** matching safe-rook shapes across four
orientations and both flanks, all **1,080** retreat replies and all **528**
refusals. Every waiting move forces the required unique reply and every finish
is mate. No general mate search, tablebase or global safety filter supplies moves.

## Complete measurements

Each of the eight graphs includes all **175,168** legal White-to-move starts,
every allowed White choice and every legal Black reply. All starts universally
mate in every graph. Independent python-chess replay checks moves, complete
reply sets, target boards, terminal mates and the all-successor longest-line
fixpoint. Both-turn board-history checks find no third occurrence on a path.
All maxima are at most 48 White moves, within the zero starting halfmove-clock
assumption. “Mean” averages each start's longest permitted line.

| Policy | Core max | Core mean | Existing axis-switch max | Axis-switch mean |
| --- | ---: | ---: | ---: | ---: |
| Current method | 47 | 21.984655 | 31 | 16.773041 |
| New check as priority | 38 | 19.140368 | 32 | 17.752261 |
| New check freely optional alongside current moves | 48 | 22.981047 | 32 | 17.770757 |
| Priority check only while cage depth exceeds one | **37** | **18.146077** | **31** | **16.757969** |

The last row is a **separate coordinator experiment**, adding an explicit
condition that is not adopted. In rank play it preserves current play when
Black is already on the target back rank; file play uses the corresponding
outer file. This matters at Kc6/Rh7 versus Ka8: current **Kb6 Kb8 Rh8#** takes
two White moves; the unrestricted **Rh8+ Ka7 Rg8 Ka6 Ra8#** takes three.
Adding the unrestricted check freely also retains all old long games.

| Comparison to current method | Shorter | Equal | Longer | Largest saving | Largest increase |
| --- | ---: | ---: | ---: | ---: | ---: |
| Priority, core | 136,124 | 1,676 | 37,368 | 13 | 1 |
| Priority, axis-switch | 736 | 1,872 | 172,560 | 6 | 2 |
| Freely optional, core | 0 | 632 | 174,536 | 0 | 1 |
| Freely optional, axis-switch | 0 | 632 | 174,536 | 0 | 2 |
| Depth-greater-than-one priority, core | **136,848** | **38,320** | **0** | **14** | **0** |
| Depth-greater-than-one priority, axis-switch | 1,656 | 173,280 | 232 | 3 | 1 |

The refined core sum is 3,178,612 versus 3,851,008. The refined axis-switch
sum is 2,935,460 versus 2,938,100: slightly better mean, unchanged maximum 31,
and 232 individual bounds one move higher. Core non-increase must not be
generalized to the existing axis-switch version.

From Daniel's initial FEN the refined core longest line is **37**, versus 47.
The [37-move witness](evidence/krk-half-edge-push-2026-11-01/interior/half-user-start.pgn)
and [rule/memory trace](evidence/krk-half-edge-push-2026-11-01/interior/half-user-start-trace.json)
include other permitted initial White choices, as required for a whole-method
guarantee. From the two positions immediately before the proposed checks,
remaining core bounds improve **38 to 25** and **23 to 15** respectively.
A longest reply is ...Kf4 in the first and ...Ka6 in the second; full local
witnesses/traces are retained as `half-pattern-one` and `half-pattern-two`.

## Reproduction and source identity

Base commit: **`e17384b026dc40841afead8103995a4635c69dd0`**. All variants were
built in isolated ignored directories; adopted Rust source was never edited.
This base includes unrelated development since the earlier Gemini candidate,
so its actual identity is stated rather than reusing that review's identity.

| Variant | Runtime source identity |
| --- | --- |
| Exact baseline | `584796f78a4b951f` |
| Unrestricted priority | `943f54ccbe1edf96` |
| Freely optional | `e468b80bfa1f25d6` |
| Depth-greater-than-one priority | `8a6b430200e3cfdc` |

The [primary checker](../tools/checks/krk_half_edge_push_experiment.py) was
committed in `20f7239` before execution; the [refinement checker](../tools/checks/krk_half_edge_push_interior_experiment.py)
in `53cbe15` before its execution. The latter uses the unchanged primary
generator and adds only the labelled final-line exclusion. Exact LF checker
and dependency hashes, source commits, binary/graph SHA-256, complete counts,
labels and history checks are in [primary results](evidence/krk-half-edge-push-2026-11-01/primary/results.json)
and [refinement results](evidence/krk-half-edge-push-2026-11-01/interior/results.json).

The [collection manifest](evidence/krk-half-edge-push-2026-11-01/collection.json)
records 95 original outputs and all eight complete root vectors, stored
losslessly compressed. The [collector](../tools/checks/krk_half_edge_push_evidence.py),
committed in `cbbec1b`, verifies hashes, vector totals and all per-start
improvement/regression counts. At recording time it reapplies each retained
patch to the base and requires the reconstructed runtime identity to equal
the measured identity, checking all 22 source files and the actual binaries.
Full graphs remain ignored and reproducible; their raw hashes are retained.

Actual compiler commands, timestamps, exit zero and original logs are retained.
All compiled execution used Linux/WSL with Rust 1.96.0, locked offline Cargo
builds and separate build directories. The unused-mut compiler warning in
priority builds is retained. No new native Windows validation is claimed.

In a checkout without the ignored experiment directories, reproduce with:

```sh
python3 tools/checks/krk_half_edge_push_experiment.py --prepare
for v in baseline priority optional; do
  cargo build --release --bin krk_daniel --locked --offline \
    --manifest-path target/krk-half-edge-push-2026-11-01/$v/Cargo.toml \
    --target-dir target/krk-half-edge-push-2026-11-01/$v/build
done
python3 tools/checks/krk_half_edge_push_experiment.py
python3 tools/checks/krk_half_edge_push_interior_experiment.py --prepare
cargo build --release --bin krk_daniel --locked --offline \
  --manifest-path target/krk-half-edge-push-interior-2026-11-01/Cargo.toml \
  --target-dir target/krk-half-edge-push-interior-2026-11-01/build
python3 tools/checks/krk_half_edge_push_interior_experiment.py
```

Keep cited commits reachable. These are measured experimental policies, not a
new independent AI review, adopted method revision or human-usability evidence.
Any decision to change the written method remains Daniel's.
