# KQK Knight Follow experiment: reach any unattacked edge square

This experiment tests removing the king-free line condition from phase one. Rule 1.1 keeps priority. In the trial, 1.2 applies if the queen is off the edge and permits any legal queen move to an edge square that Black's king does not attack, including a corner. Its original continuation is retained after a Black reply. If the queen is already on the edge and no direct build is available, 1.3 moves her to any unattacked free corner. When starting in a corner this necessarily means another corner. The experiment does not adopt a change.

## Complete games

Each start is a legal White-to-move KQK position with a fresh halfmove clock. For each start we take the longest line over all permitted White moves and every legal Black reply, then average those bounds with equal weight.

| Measure | Published rule | Trial |
| --- | ---: | ---: |
| Starts guaranteed to mate | 144,508 / 144,508 | 144,508 / 144,508 |
| Longest game, White moves | 31 | 31 |
| Starts attaining 31 | 64 | 56 |
| Sum of longest games | 2,078,428 | 2,078,284 |
| Mean, White moves | 14.382788496 | 14.381792012 |
| Longest phase one, White moves | 3 | 3 |
| Phase-one mating moves | 0 | 8 |

The bound fell at 32 starts: eight each by two, four, five and seven White moves. All other starts kept their bound. The trial graph contains no path with a third occurrence of a position on either player's turn.

The independent [graph replay](../tools/method_graph.py) checked White move legality, every legal Black reply, successor boards and terminal checkmates, then recomputed the longest lines. It confirmed 144,508 mating starts and the maximum of 31.

## What happens at the edge

With White Kg1 and Qe7 against Black Kf3, 1.1 cannot build a cage. The trial adds **1.Qe1** to the seven existing 1.2 choices. The queen can reach e1, Black's king does not attack it, and White's king stands on the same edge. This is the starting position of two of Daniel's practice games.

The trial also allows **1.Qa5#** with White Kc2 and Qd2 against Black Ka3 (`8/8/8/8/8/k7/2KQ4/8 w - - 0 1`). The queen gives mate along the a-file. Black's king stands on that file, so there is no quarter cage. Eight positions admit such a mating move under 1.2. Every nonterminal exit from phase one has a valid quarter cage. The adopted text's phase-one exit would therefore need to include checkmate if this variant were chosen.

Rule 1.3 is reached with the queen already in a corner in 24 states under both versions. With White Kb1 and Qa1 against Black Kd2, 1.3 permits **1.Qa8** or **1.Qh8**. The latter goes directly along the diagonal.

## Why rule 1.3 can be used only once

The [KRK quarter-board instructions](../docs/methods/krk-quarter-board-method.md) give a short note after 2.3 explaining what happens after Black replies. For Knight Follow the next move is determined more precisely. The checker followed every permitted 1.3 move and every legal Black reply: 2,288 move–reply pairs in the published graph and 2,464 in the trial. In every resulting position, 1.1 supplies at least one direct cage build. Every permitted choice builds a valid quarter cage and leaves phase one after Black replies. The three-move phase bound alone would not establish this.

In both graphs there are 9,396 legal starts with the queen in a corner. In 9,372, rule 1.1 builds the cage on White's first move. In the remaining 24, rule 1.3 changes corners and 1.1 builds the cage on White's second move.

Suggested note after 1.3, valid for either version:

> **Note:** 1.3 is played at most once. After any Black reply, 1.1 builds a valid quarter cage on our next move.

## Reproduction

The baseline commit is `2079f09153aa07f75b837e4ba619b936601bc3e4`, runtime identity `e12c53eb938e0188`. Applying the [retained patch](evidence/knight-follow-reach-edge-2026-11-28/reach-edge.patch) to that source gives the measured trial identity `e7638758ba9a61e1`. The patch's SHA-256 with LF line endings is `f5565065d9feee1c27048e52c02e93b6d251ea282f57bf6913fe58801503aa47`.

In each copy, build `cargo build --release --bin kqk_daniel`. Run the analysis executable with `--knight-follow build-id`, `--knight-follow audit` and `--knight-follow graph`. Save each graph, then pass the baseline and trial graph paths in that order to the [comparison checker](../tools/checks/knight_follow_reach_edge.py). It checks every permitted phase-one move against a separate board-based reading of the trial, verifies the eight mates and checks the geometry of every nonterminal phase-one exit. The [counts](evidence/knight-follow-reach-edge-2026-11-28/comparison.json) and [board-history results](evidence/knight-follow-reach-edge-2026-11-28/history.json) give the detailed outcomes.
