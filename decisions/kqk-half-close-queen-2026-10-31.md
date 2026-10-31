# KQK half-board: closer queen moves — 2026-10-31

**Experimental feasibility result: the candidate is not complete. No adopted
playing instructions or production controller have changed.**

Scope clarification: this first diagnostic applied the ordinary closer wait
unconditionally. Daniel's original proposal limited it to our king being
between queen and Black along the relocation line. The
[edge-mating follow-up](kqk-half-close-queen-edge-mate-2026-10-31.md) restores
that condition and measures it separately. The first diagnostic's numbers
below are not presented as a measurement of that narrower candidate.

Daniel supplied a PGN with nearer queen destinations, extending the earlier
42-move experimental opposition-check candidate. He confirmed changing both
the blocked-tightening relocation (2.R2/2.F2) and the waiting move (2.R6/2.F6),
including checking waits. He also approved the quarter-area tie-break described
below for the experiment.

## Exact interpretation measured

Keep phase one, direction selection, priorities and continuations. Keep the
earlier opposite-side, two-square checking pattern before ordinary waiting.
The main checkout remains untouched; changes exist only in reconstructed trees.

1. **Tightening, 2.R1/2.F1:** first make the smallest available held half cage
   using the existing eligible moves. Among tied smallest cages, choose the
   queen destination nearest Black's king by king distance. Keep every tie.
   There is no new absolute edge prohibition: an edge square remains eligible
   when no equally small cage has a closer eligible destination.
2. **Blocked-tightening relocation and ordinary waiting:** move the queen along
   the held line. Require it to be off Black's other line, so the resulting
   board has a quarter rectangle containing Black and with our king outside.
   Choose the destination nearest our king by king distance. Checks are allowed.
3. **Approved experimental tie-break:** among those equally close destinations,
   choose the smallest quarter rectangle by area, keeping every remaining tie.

The quarter rectangle is recomputed for this move selection only. Its corner
is not remembered; it is not maintained as another phase or playing invariant.
The existing half-board rank/file direction stays fixed. No general mate search,
queen-capture exclusion or stalemate filter was added to these new relocations.

The first version without the area tie-break exposed a simple ambiguity:
with Kc2/Qb4 against Ka1, Qb2# and Qb3 stalemate are both at king distance one
from our king. The area tie-break selects Qb2, and also prefers Qb6 in Daniel's
move-eight example. The untiebroken patch is retained as a preliminary
diagnostic, without a claimed independent whole-domain measurement here.

## Verified result with the tie-break

| Check | Result |
| --- | ---: |
| Legal starts | 144,508 |
| Starts with mate under every permitted choice and reply | 36,024 |
| Starts without that guarantee | 108,484 |
| Reachable position-and-method states | 203,556 |
| Local failing states | 8 |

There is **no valid new whole-method maximum or average**. The 11-move maximum
and mean 7.127470575 reported for the successful subset exclude the failing
starts and must not be presented as an improvement over 42. The original
supplied starting position also lacks a universal-mate guarantee in this
candidate, despite its attractive illustrative variations.

All **13 supplied-position tests pass**: the first alternative move at each of
the twelve annotated mainline positions is permitted, and the earlier Qd7
diagonal-shrink example remains permitted. This checks those positions, not a
claim that every later move in every illustrative variation is prescribed by
the changed rules or that those Black replies provide strongest resistance.

## Remaining corner trap

White **Kc3/Qd2**, Black **Kb1**, rank play:

```pgn
[SetUp "1"]
[FEN "8/8/8/8/8/2K5/3Q4/1k6 w - - 0 1"]
[Result "1/2-1/2"]

1. Qc2+ Ka1 2. Kb3 1/2-1/2
```

The new waiting selection uniquely chooses Qc2. Black may legally enter a1,
where the queen stands at knight distance from the corner. The existing 2.R5
approach then plays Kb3 and stalemates. The eight local failures are the board
symmetries of this final trap. All earlier starts that can be led into such a
failure lose the universal guarantee, explaining the much larger failing-start
count.

The [counterexample PGN](evidence/kqk-half-close-queen-2026-10-31/corner-trap.pgn)
records the deciding rules. Python-chess separately confirms the full sequence
is legal and its final position is stalemate. The independent graph replay
also verifies the failing edge; this is not an assertion inferred merely from
the missing mating values.

A proposed exclusion of invalid quarter cages was **rejected by Daniel**. He
instead requested an experimental priority edge-mating instruction: use the
protected adjacent queen mate with our king in opposition or at knight
distance, plus the corner pattern with our king diagonally two squares from
the corner. This would replace the failing Kb3 continuation by Qb2# in the
example. That extension is a separate candidate, not part of the measured
failure above. The previously closed 2026-10-25 close-wait variants remain
separate, unadopted research.

## Identity, verification and reproduction

The results receipt gives the full base and checker commits, runtime identity,
binary and graph SHA-256, and LF-normalized hashes of each retained input.
The base is `22e6600`, after the merge of Claude's wording and label corrections.
The measured patch is `smallest-quarter.patch`. No historical checker pin was
changed. The earlier 42-move experiment retains its own base and identity.

Before recording, the driver reconstructs the experiment again from the base
and permanent patch. Every runtime file must equal the measured source, and the
computed identity must equal the executable and graph identities. Main-checkout
runtime files must still match the base. The checker and its inputs must match
their committed snapshot.

The existing independent Python-chess graph verifier replays every White move,
all Black replies, captures, terminal mates/stalemates and successor boards,
then recomputes the all-successor mating values. A separate geometric model
checks the complete move sets of every reached 2.R1/2.F1, 2.R2/2.F2 and
2.R6/2.F6 choice, including tied alternatives and separate direction memories.
Because the candidate fails, no whole-method repetition/fifty-move clearance
is claimed. Validation used Ubuntu/WSL and separate ignored build directories,
not native Windows executable validation.

- [Measured results](evidence/kqk-half-close-queen-2026-10-31/results.json)
- [Supplied PGN](evidence/kqk-half-close-queen-2026-10-31/request.pgn)
- [Position tests](evidence/kqk-half-close-queen-2026-10-31/cases.json)
- [Untiebroken diagnostic patch](evidence/kqk-half-close-queen-2026-10-31/variant.patch)
- [Measured patch with the tie-break](evidence/kqk-half-close-queen-2026-10-31/smallest-quarter.patch)
- [Reconstruction and verification driver](../tools/checks/kqk_half_close_queen_experiment.py)

From the repository root in Ubuntu/WSL, using the exact checker/input snapshot
and base runtime files, with Python-chess installed:

```sh
python3 tools/checks/kqk_half_close_queen_experiment.py --variant smallest --prepare
cargo build --release --bin kqk_daniel --manifest-path target/kqk-half-close-queen-2026-10-31/smallest/source/Cargo.toml --target-dir target/kqk-half-close-queen-2026-10-31/smallest/build
python3 tools/checks/kqk_half_close_queen_experiment.py --variant smallest --output target/kqk-half-close-queen-2026-10-31/smallest/reproduced.json
```

Preparation refuses to overwrite a reconstruction. `--reuse` reuses the working
graph but still independently replays it and checks the model. Graphs and
binaries are regenerable working artifacts under `target/`; no retained graph
snapshot is claimed. These are development diagnostics, not an adopted method
or publication-readiness evidence.
