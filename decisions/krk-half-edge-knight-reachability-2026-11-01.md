# KRK half-board: the edge knight-distance check can occur in early play

2026-11-01. **Read-only investigation; no playing instruction is adopted.**
Daniel supplied White **Kb3/Re4 against Ka5**, in rank play, and asked whether
**Re5+** is an optimization occurring mostly at startup rather than during play.

## Geometry and reachability

Ordinary chess replay confirms that **Re5+** allows exactly **...Ka6** and
**...Kb6**. Both retreat onto rank 6, leaving the rank cage at depth three
instead of four. Our king on b3 guards a4 and b4, preventing any forward escape.
This differs from the previously studied c-file king against an a/b-file king:
here Black has no refusal branch. It is outside the proposed edge-push rule's
c/f-file entry condition. No revised whole-method bound has been measured here.

The exact supplied board is reachable through the existing king-approach rule:
with **Ka3/Re4 against Kb5**, the target is c3, so **Kb3 Ka5** reaches it.
The currently prescribed move from the supplied board is the ordinary **Rh4**
wait, not the proposed Re5+.

The [checker](../tools/checks/krk_half_edge_knight_reachability.py) examines the
complete retained graphs for both the released 47-move core and the unadopted
37-move core experiment. For the rank-play family, Black is on a/h, our king
on b/g respectively, the kings' ranks differ by two, the rook's rank is between
them, and the rook is not attacked. Both north/south directions are included.
The family includes depth-one cases where the checking move is already mate;
it therefore also bounds reachability of the nonmating shrinking cases Daniel
asked about. File-play counterparts and the optional axis-switch extension
are outside this check.

Results are identical for both graphs:

| Question | Result |
| --- | ---: |
| Distinct physical boards in the family | 144 |
| Graph states in the family, retaining distinct method memory | 288 |
| Family states with at least one incoming permitted reply edge | 264 |
| Incoming permitted reply edges into the family | 1,800 |
| Legal starts with some positive-length permitted route to the family | 9,040 of 175,168 (5.16%) |
| Maximum completed White-move/Black-reply pairs before the exact supplied board | 4 |
| Maximum completed pairs before any board in the family | 6 |

The 1,800 incoming edges follow 1.1 cage construction (1,144), king approach
(440), rook evasion (96), and the attacked-tightening-square preparation (120).
The exact board has ten incoming reply edges across its remembered states.
Thus the shape is not confined to initial positions or cage construction.

The complete graph contains every legal board as a starting position. To
avoid mistaking that fact for in-play reachability, the checker explicitly
requires at least one White move and Black reply before reaching a target.
It walks parents backwards for existential reachability and propagates the
longest compliant prefix forwards in the acyclic graph. The four/six limits
apply to all permitted prefixes from all legal starts in these two cores.
They do not apply to other methods, mistakes or an added new checking policy.

**Interpretation:** Daniel's early-play intuition is supported, but
"only at startup" is false. The 5.16% figure is a set of starts from which
some permitted choices and replies can reach the family. It is not an observed
frequency, a probability of encountering it, or a claim that every line from
those starts encounters it.

## Replayed witnesses

The [four-move prefix to the exact board](evidence/krk-half-edge-knight-reachability-2026-11-01/baseline/exact-longest-prefix.pgn)
starts with **Ka2/Re4 against Kc3**:

**1.Re8 Kb4 2.Re3 Ka5 3.Re4 Kb5 4.Kb3 Ka5**, reaching Daniel's position.
The White moves follow 1.2, 1.1, 2.R1 and 2.R5 respectively.

From Daniel's earlier **Ka1/Rc1 against Kb3** start, the
[short route to the family](evidence/krk-half-edge-knight-reachability-2026-11-01/baseline/user-start-to-family.pgn)
is **1.Rh1 Ka3 2.Rh2 Kb3 3.Kb1 Ka3**. Now the same checking geometry would
permit **Rh3+**, forcing ...Ka4 or ...Kb4. Those checking moves are suggestions
outside the adopted rule set, not moves inserted into these graph witnesses.

The [six-move family prefix](evidence/krk-half-edge-knight-reachability-2026-11-01/baseline/family-longest-prefix.pgn)
ends at **Kg6/Ra7 against Kh8**, a depth-one member of the family where the
check would already mate. All retained prefix witnesses were replayed with
python-chess and checked against their exact final boards.

## Reproduction and identity

The checker was committed before execution in `f04cc44`; the full identifier
and its LF-normalized SHA-256 are retained in the
[results](evidence/krk-half-edge-knight-reachability-2026-11-01/results.json).
The earlier [edge-push record](krk-half-edge-push-2026-11-01.md) supplies source
reconstruction, complete graph verification and the graph-generation commands.
This check verifies both raw graph hashes before analysing their actual edges:

- Baseline runtime identity `584796f78a4b951f`, graph raw SHA-256
  `2f89ef3a73d780e2d271fb504a09e8c27500bd91296cfbabe92aca9a09ce6374`.
- Refined runtime identity `8a6b430200e3cfdc`, graph raw SHA-256
  `9653592ea3100e145a19ef49cbe8d1d0ae7c6410fbd8892647a01c68f9fd0b46`.

These are the retained experimental builds based on
`e17384b026dc40841afead8103995a4635c69dd0`; no new Rust build or controller
variant is introduced. Analysis used Python on Windows and the retained graphs
produced under Linux/WSL. It is not new native Windows Rust validation.
The [collection receipt](evidence/krk-half-edge-knight-reachability-2026-11-01/collection.json)
protects the original result and witness bytes; Git attributes disable text
conversion in that evidence folder.

After recreating the retained graphs if necessary, run from the repository:

```sh
python tools/checks/krk_half_edge_knight_reachability.py \
  --output target/krk-half-edge-knight-reachability-fresh
```

Use a fresh output directory. Preserve the cited commits. This investigation
does not change the adopted method, the draft or publication readiness.
