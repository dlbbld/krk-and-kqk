# Review of the Lean KRK half-board proof of concept

Reviewed commit `63c1ec4ed76072c04f9ac2e9890ef8b542019ba8`. The theorem was introduced in `b5650824f7c24f949668cf1ad53806d9c3dff7be`. The rebuilt Rust program identified its runtime source as `b803a5c998ab9804`.

**Verdict.** I reproduced the compiler-trusted 37-White-move theorem and the exact graph figures. I found one coverage defect in the comparison script. Checking its omitted cases separately confirmed agreement throughout the reachable graph. The proof covers the core KRK half-board method in this revision. This review is of the development experiment.

## L1. The comparer skips a reachable Lean state for 70,496 Rust nodes

At line 81 of `proof/compare_with_graph.py`, `start_code.get(node, later_code.get(node))` picks the Lean startup state whenever the Rust node is a legal start. Some of those Rust nodes also have an incoming edge. Lean uses a different state number when the same board is reached during play. The comparer checks that number as an edge *destination*, then skips its count and outgoing edges as a *source*.

For example, White Ka1/Rb1 against Black Kc4 has a file cage. Rust node 14 corresponds to Lean state 5760 when starting there and 2102912 when arriving there in file play. Both give 33. In one disposable copy of the table I changed only byte 2102912 from 33 to 32. In a separate test with the original counts I removed just the edge `2102912 0 8 26 18 2102408` from the Lean dump. Claude's script exited successfully with zero differences in both cases. The [supplemental check](krk-lean-dual-use.py) rejected each at node 14.

On the original outputs I compared the two source states for every Rust start with an incoming edge. All **70,496** pairs gave the same value and exactly the same sets of White moves, Black replies and next Lean states, over **301,328** outgoing edges. Together with the shipped comparison this covers every reachable case. The 301,328 are part of the 1,100,296 Rust edges. I recommend checking both source states in the experiment's comparer and retaining node 14 as a negative control. The theorem imports no Rust graph or Python comparer.

## The written procedure and the theorem

I read the formal playing instructions at `9eaaf80b` against `Chess.lean`, `Method.lean` and `Game.lean`. I found no change in the moves available to a player on a reachable board.

- The phase-zero test includes the corner, opposition and neighbouring rook line. Its memory preserves the three prescribed moves across Black's replies. In phase one, rule 1.1 minimizes depth separately for each direction, including the guarded destination the black king attacks. Rule 1.2 tests each outer line for both kings. The combined implementation of 1.3 and 1.4 gives the same destinations because a legal rook move must leave its current square.
- Direction selection permits either existing cage and preserves that choice. Rank tightening stops strictly between rook and black king. The next two rules distinguish an attacked tightening square from an attacked rook. Opposition checks, both branches after the mate-trap check, the approach-square calculation and the inward exception to the rook wait correspond to their written instructions.
- I also compared the **written file rules**, including the file approach-square definition and both parts of the mate trap, with the transposition used in Lean. For instance, king on file c against a/b becomes king on rank 3 against 1/2. Interchanging rank and file in 0.1 gives all three steps of 0.2. The theorem therefore runs file play as well as rank play. Agreement between the separately printed prose and that transposition is a reader's check.
- The prose says to resume at 1.1 without rechecking the phase entry. Lean's `.one` returns an empty list if a cage is present on resumption. Since `wins` requires at least one move, a reachable violation would fail the theorem. A similar guard requires a cage in the chosen direction for ordinary reduction. Neither guard introduces a player obligation.
- `wins 0` is false. At positive depth it requires a permitted move and checks **all** permitted moves. After a nonmating move it requires safety of the rook and at least one legal Black reply, then checks every such reply. A move marked as necessarily mating can pass only by checkmating. The certificate checks that every successor decodes back to the same board and memory and has a strictly smaller number. The kernel-checked induction converts those local facts to the bound. The compiled calculation enters the theorem through one `native_decide` axiom.

**L2. State the castling assumption precisely.** The header of `Chess.lean` says castling cannot occur. The project's measurement domain explicitly starts with **no castling rights**, and the proof encodes board squares only. KRK material alone would allow castling, for example White Ke1/Rh1 against Black Ke8 with kingside rights. This is a documentation qualification. I found no missing method move in the stated domain.

## Reproduction and scope

| Check | Result on Daniel's notebook |
| --- | --- |
| Clean default `lake build`, Lean 4.36.0, Ubuntu through WSL | Passed in 44.27 s elapsed. Theorem target reported 36 s. |
| Clean default `lake build`, official native Windows Lean 4.36.0 | Passed in 72.00 s elapsed with `precompileModules = true`. Theorem target reported 38 s. |
| Clean fallback `lake build Theorem`, Ubuntu through WSL | Passed with the same axioms after removing only the `precompileModules` line. Elapsed 28 min 10 s. Peak resident memory 596,832 KiB (0.61 GB). |
| Axioms printed on both platforms | `propext`, `Quot.sound`, `table_certified._native.native_decide.ax_1_1` |
| Lean `Stats` in WSL | 175,168 legal starts, zero failing, maximum 37, sum 3,178,180, mean 18.143610705. There are 555,360 numbered states in all. |
| Lean `Dump` vs freshly built Rust `--half graph` | 242,840 nodes, 1,100,296 edges, zero value or edge-set differences, including the supplemental check above. |
| Project's independent python-chess replay and longest-path calculation | All 175,168 starts reached mate, maximum 37. It replayed legal moves, checked full Black reply sets, terminal mates and successor boards, and recomputed the values. |

The theorem quantifies over every in-bounds placement satisfying `Chess.lean`'s `wtmLegal`. The number 175,168 comes from enumerating that predicate in `Stats`. The separate `count_native` and `count_kernel` theorems concern the earlier `Probe.lean` predicate. The experiment supplies no formal lemma equating the two legality predicates.

The theorem gives an upper bound. The graph and diagnostics also establish that it is attained. White Ka1/Rc1 against Black Kb3 is Rust node 54, with longest line 37. There are 60 starts at the maximum. As a negative control, I changed the certificate bound and theorem statement to 36 in a disposable source copy. The build failed at `table_certified` because `native_decide` evaluated the certificate to false. The mean weights each legal start once and uses its *longest* permitted game.

The zero initial halfmove clock suffices for the fifty-move claim. Lean has no repetition history. I ran the project's separate `graph_history` check on the rebuilt graph. It found zero groups with a third visit on one game path on either player's turn. That conclusion comes from the graph check.

The author's first-run result, the order in which sources were consulted, and the cloud timings are historical reports. Git records the resulting Lean source and a later README-only commit. I did not repeat the kernel-only count because its reported 13.2 GB peak exceeds this WSL instance's 7.2 GiB RAM plus 2 GiB swap. The cost of the count supports the choice of proof route. Other kernel-only designs remain an open question.

At the reviewed commit `python3 tools/doc_gates.py` reported differences for `invalid_queen_quarter`, `valid_queen_quarter` and the method list for `queen_size`. The two reviewed commits change only files in `proof/`.

To reproduce L1 from the reviewed source, build `Stats` and `Dump` in `proof/`, export `krk_daniel --half graph` from the same source, and run the shipped comparer first. From `proof/`, set `PYTHONPATH=.` and run the supplemental Python script with the same graph, `table.bin` and `edges.txt` in that order. For the chess replay I used `tools/method_graph.py`'s `verify(stream, 'half')` and python-chess 1.11.2. For the history check I used `tools/checks/acyclic_board_history.py`'s `graph_history(path)`.
