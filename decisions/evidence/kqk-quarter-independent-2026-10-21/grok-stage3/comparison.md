# Comparison: KQK quarter-board

Date: 2026-10-21.

This stage compares the frozen independent selector with the author's committed controller, `src/kqk/quarter.rs`, reached through `kqk_daniel --quarter`. It is a code-aware comparison. It is not a new blind reading, and it is not evidence about human learners.

The independent measurement stands as recorded. The author's audit is quoted beside it. Neither implementation was changed.

## Held fixed

Before `03-author-source.zip` was opened, the stage-1 and stage-2 artifacts were copied to `C:\temp\grok-kqk-quarter-snapshot-2026-10-21` and hashed. Those snapshot bytes are unchanged. `kqk.py` is still SHA-256 `CE97AD5B379CF8304B9D819F7480D4A0FCAE35BE77F9CE3D0EF244B3C632CA50`. `measurement.md` is still SHA-256 `29C1E7DE27412612AC438200DA54921C0AA310035B2047A97AC927F426AF2260`.

The author archive was extracted to `C:\temp\kqk-quarter-author-2026-10-21`. Its build id, from `kqk_daniel --quarter build-id` and from the graph header, is `cb118d80c3a47924`.

## How equivalent states were compared

The author's `Next` value was mapped onto the frozen state and passed to `select`. The layouts were not required to match.

| Author memory | Frozen state |
| --- | --- |
| `Proceed(0)` | fresh scan, `next` null |
| `Proceed(n)` for n ≥ 1 | scan from phase n |
| `Z4 { corner }` | continue at Z4, with that corner remembered |
| `B1`, `R1`, `L1` | continue at that rule |
| `M` | continue at M1, which may fall through to M2 |
| `AfterB2`, `AfterR1` | the same deferred tests |
| `Done` | no reached node uses this |

A mating white move is a terminal edge on both sides. The successor memory below is the memory stored for Black's reply.

The harness streamed all 293,128 author nodes. For each node it compared the set of white UCI moves, the rule code on each move, the black-reply set, and the successor memory. It then walked every state the frozen selector reaches from the 144,508 legal starts, including states that still carry `original_corner`.

Command: `py -3 C:\temp\grok-kqk-quarter\compare_harness.py`. Elapsed 280.86 seconds. Report: `compare-report.json`.

## Agreements

On all 293,128 author states the white moves, rule codes, black replies, and successor memories match the frozen selector. The count of mismatches is zero for move sets, rule labels, replies, successor memory, illegal moves, exceptions, and nodes with no edges. Author failed nodes: 0. Author `Done` nodes: 0. Non-root `Proceed(0)` nodes: 0.

| | Independent measurement | Author audit / graph |
| --- | --- | --- |
| Legal starts | 144,508 | 144,508 |
| Starts that mate on every candidate and reply | 144,508 | 144,508 |
| Failing starts | 0 | 0 |
| Longest line L(s) | 37 | 37 |
| Sum of L(s) | 2,244,404 | 2,244,404 |
| Mean L(s) | 561101/36127 = 15.53134774545354 | printed 15.531347745 |
| Histogram of L(s) | identical on every length from 1 through 37 | identical |
| Reachable states | 294,072 raw memory records | 293,128 normalized records |

The histograms are the same multiset. The roots are the same 144,508 fresh positions, and every edge out of every normalized state agrees, so each starting FEN has the same L(s). Both of these length-37 starts are 37 in the author graph:

- `1Q5K/8/8/2k5/8/8/8/8 w - - 0 1` (the independent lexicographic choice)
- `8/8/8/8/4k3/8/8/K5Q1 w - - 0 1` (the start the author audit prints)

The author's printed mean keeps nine decimal places. 15.53134774545354 rounds to 15.531347745 at that width. The sums are the same integer.

Normalized choice counts match the stage-2 rule tally on every rule except the duplicate-memory effect under M1 and M2, which is counted in the next section. Mating choices in the normalized graph: 1,112 on both controllers. Z1 contributes 784 and M2 contributes 56; the other 272 mating choices carry an earlier rule's label, and the label matches on every such move.

Final cages were compared on every legal white-to-move placement, 144,508 positions. The frozen `final_info` names a final cage on 896 positions. The author's `final_squares` names a final cage on those same 896 positions, with the same lock, support, and mate squares. All 896 placements occur in the reached graph. The other 143,612 placements are final on neither reading.

The two R3 distance filters were also compared on the 61,824 legal positions that have two shrink targets. One filter reduces distance to a nearest target. The other accepts any outside king step that reduces the minimum over both targets. The resulting move sets are the same on every one of those positions, and the reached graph has no R3 or R4 disagreement.

## Representation differences

### Remembered corner

Phase 0 stores the corner so that Z4 can play back to the original corner. The frozen state keeps `original_corner` on later phases. The author stores the corner only inside `Next::Z4` (32 such nodes) and drops it when Z2 or Z4 continues with `Proceed(5)`.

1,008 frozen states still hold a corner while the continuation is not Z4. Selecting again with that corner produces the same candidates as selecting without it. Folding those states together leaves 293,128 keys. That set is exactly the author's node set: every author key is reached, and every frozen state maps onto an author key.

The raw walk has 294,072 states, which is the stage-2 node count. The extra 944 records are additional copies of normalized states. Their candidate edges are only:

| Rule | Edges on the 944 extra records | Stage-2 tally | Author / normalized tally |
| --- | --- | --- | --- |
| M1 | 2,040 | 12,848 | 10,808 |
| M2 | 16 | 72 | 56 |
| Every other rule | 0 | same number on both tallies | same number |

Stage-2 therefore counts 640,656 white candidate edges. The normalized graph counts 638,600. The same 16 extra M2 edges are the difference between 1,128 mate edges in the stage-2 graph and 1,112 mating choices in the normalized graph. They are a second copy of a mating move already present on the merged state.

### Where the longest start is printed

There are 144 starts with L(s) = 37. The independent report prints the lexicographically smallest FEN. The author audit prints the first root that reaches 37 in position-index order. Both FENs are length 37. The lines differ because the tie break differs. The length does not.

### Terminal memory

Z1 and M2 in the frozen selector set `next` to null. The author sets `Next::Done`. `Done` returns no moves on a later call. A null frozen state, if `select` were called again, would scan from phase 0. No graph node has memory `Done`, and a mating edge has no child on either side. Checkmate has already ended the line. The 1,112 mating choices match, including the rule label.

## Controller differences outside the reached graph

### Continue-at-L1 on a cage that is already final

`8/8/8/8/8/8/4Q3/K5k1 w - - 0 1` is Ka1, Qe2, kh1. Both final-cage procedures name lock e2, support g3, mate g2.

Asked to continue at L1, the frozen selector does not recheck the phase entry. L1 has no queen move onto the lock, and L3 supplies `a1b1` and `a1b2`. A fresh scan, a scan from phase 5, and a continue-at-M1 all supply those same two squares under M1.

The author's `phase_four_moves` returns no move when `phase_five_entry` is already true, including when the memory is `Next::L1`. The candidate list is empty.

This pair is absent from both reached graphs. Every reached L1 node matched move for move, and the frozen walk did not produce an author-key miss. Play from the legal starts never stores "continue at L1" on this final cage. The divergence is the L1 continuation's treatment of a cage that already satisfies phase five. It does not change either measurement.

### Phase 3 when the queen's line is blocked

`8/8/8/8/k1K1Q3/8/8/8 w - - 0 1` is ka4, Kc4, Qe4. The king blocks the queen, so Black is not in check, and there is no cage.

A frozen scan from phase 3 enters phase 3 because the entry used here is "there is no one-line cage", which is also true when there is no cage. R1 through R4 supply nothing, and the selector stops.

The author's phase-3 entry requires a cage with both interior dimensions at least 2. The scan skips phase 3, then phase 4 and phase 5, and also returns no move.

The candidate lists are both empty. The traces differ. Across the reached graph this predicate gap never produced a different move, a different rule, or a different reply set.

## Readings

The three wording points in the frozen `reading.md` line up with the controllers as follows.

1. Proceed-to-phase-n starts a skip-forward scan, and an entered phase with no move stops. Both controllers do this. The other reading, "test only the named phase and stop if its entry fails", is not what either controller does. The phase-3 example above is the nearby case: the author's entry fails and the scan continues, while the frozen entry succeeds and then stops. Both give an empty candidate list.

2. Shrink-target distance is a geometric king route outside the cage. Both controllers do this, and the two ways of combining the two targets agree on all 61,824 legal two-target positions. The other reading, counting only squares the king could legally stand on, is not what either controller does.

3. Final-cage confinement is where the source text differs in procedure. The frozen selector counts queen-unattacked interior squares and does not remove squares merely because the white king attacks them. The author requires a valid cage and then a corner pair among Black's legal replies, so a flight denied by the white king can create or refuse the final cage. On this domain the procedures name the same 896 positions and the same three squares on each. There is no legal white-to-move FEN at which they separate.

No reached line is a measurement mismatch: the shared normalized graph has the same candidates, the same replies, the same lengths, and the same sum 2,244,404. The independent raw graph is that graph plus 944 duplicate memory records.

## Author audit, as printed

```
KQK quarter-board development draft: 144508/144508 legal starting positions mate under every allowed choice and reply
reachable position-and-method states: 293128
mean longest line over mating starts: 15.531347745 White moves
longest line: 37 White moves; failing starts: 0
longest start: 8/8/8/8/4k3/8/8/K5Q1 w - - 0 1
```

The independent result remains 144,508 starts, maximum 37, sum 2,244,404, mean 561101/36127.
