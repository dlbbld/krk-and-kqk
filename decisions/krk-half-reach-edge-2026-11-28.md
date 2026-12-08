# KRK half-board rule 1.2 experiment, 28 November 2026

Daniel requested a full-game comparison before deciding whether to adopt the following instruction.

> **1.2 Reach the edge.** If the rook is off the edge, move it to any edge square that Black’s king does not attack. After any Black move, continue with 1.1.

Rule 1.1 retains priority. A rook already on the edge skips the proposed rule. Rules 1.3 and 1.4 still prescribe corner moves. An attacked destination guarded by White's king does not qualify for rule 1.2. The experiment concerns the standard KRK half-board method.

## Results

The unit is one White move. For each legal White-to-move KRK starting position without castling rights and with a zero half-move clock, the measurement takes the longest game over all permitted White moves and all legal Black replies. Each starting position receives equal weight in the mean.

| Measure | Current rule | Proposed rule |
| --- | ---: | ---: |
| Starting positions guaranteed to mate | 175,168 of 175,168 | 175,168 of 175,168 |
| Longest game | 37 | 37 |
| Starts attaining 37 | 60 | 60 |
| Sum of per-start longest games | 3,178,180 | 3,178,180 |
| Mean | 18.143610705 | 18.143610705 |

Of the 175,168 starts, 175,064 retained the same bound. Eight became five moves shorter, eight became two moves shorter and 32 became one move shorter. Twenty-four became one move longer and 32 became two moves longer. The decreases and increases each totalled 88 moves.

Independent [graph replay](../tools/method_graph.py) checked legal White moves, every legal Black reply, successor boards, terminal checkmates and the full-game bounds for both builds. The [board-history check](../tools/live_checks.py) found zero paths with a third occurrence on either turn for either build. The phase-exit checker also confirmed a half cage after all 408,424 phase-one exit edges in the proposed graph.

From `8/8/2R5/8/8/1k6/8/K7 w - - 0 1`, the proposed rule permits **1.Ra6**, with a longest continuation of 37 White moves counting that move. The two previously permitted moves, **1.Rc8** and **1.Rh6**, give bounds of 37 and 36 respectively. The proposed rule also permits **1.Rc1**, with a bound of 37.

## Reproduction

The baseline is commit `9070c02e4e77ea4f2b1d25830c90052be8cb3426`, runtime source identity `c2ae5cb5aed561e8`. Applying the [experimental patch](evidence/krk-half-reach-edge-2026-11-28/reach-edge.patch) to a separate copy gives runtime source identity `cc5cd34aceb4d056`. Both reconstructed identities matched their measured executables. The SHA-256 of the patch with LF line endings is `f57507181fa8f5d88c725ed25434a4b8a2212e68368c63ea3123ddd91b044f11`.

Build each copy with `cargo build --release --bin krk_daniel`. Run its executable with `--half build-id`, `--half audit` and `--half graph`, saving the graph output in a separate file for each build. The [comparison checker](../tools/checks/krk_half_reach_edge.py) takes the current and proposed graph paths, in that order. It compares starting positions by FEN and independently derives the permitted rule and moves for all 87,312 reached phase-one states of the experiment. The [per-start comparison summary](evidence/krk-half-reach-edge-2026-11-28/comparison.json) records the exact totals.

## Adoption on 2026-11-28

Daniel adopted the proposed 1.2 after the full-game comparison. In the table above, “Current rule” identifies the pre-adoption baseline. The controller at commit `9bce7c7240712e8085ee9aecb0ba78ddd93506e5` has runtime identity `e12c53eb938e0188`. After the source-identity header, its graph and the experimental graph are byte-identical (LF-normalized SHA-256 `46f71840d381f3f8d1aea989d5c57c645919bdd0d6c03658816d63bb175a0b1a`). The adopted controller's audit again gives 175,168 mating starts, a maximum of 37 and a mean of 18.143610705.

The Lean model at commit `6e0260a6` implements the same rule. From `proof/`, build `lake build Theorem HistoryTheorem HalfWitness Dump`. Dump the tables as described in the [proof instructions](../proof/README.md), then compare them against the adopted controller's graph with `compare_with_graph.py`. The comparison covered 313,984 Lean states and 1,405,240 edges. It found zero differences in permitted moves, Black replies, successor states or lengths. All four negative controls detected their injected differences.
