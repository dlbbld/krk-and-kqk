# Quarter-board: guarded king-distance reduction with unchanged-distance fallback

Research requested by Daniel on 2026-10-13, at commit **`3a06eab`**, source
**`2fc49d89230d477f`**. Daniel clarified his proposal: when R1 cannot shrink,
move our king to reduce its distance to Black if possible; otherwise keep that
distance unchanged. In both cases keep the rook guarded. King distance retains
its Chebyshev definition; every legal move meeting the deciding condition is
permitted. The video itself was not supplied; this checks the stated proposal.

## Result

The fallback fills the missing-move cases from the strict-distance proposal,
but permits cycles. **Only 8,944 of 175,168 legal starts retain a guarantee of
mate under every permitted White choice and Black reply.** The remaining
**166,224 starts** admit non-terminating lines. There is no finite overall
longest-line bound for this proposal.

| Graph result | Count |
| --- | ---: |
| Legal starts | 175,168 |
| Starts guaranteed to mate under every continuation | 8,944 |
| Starts admitting a cycle | 166,224 |
| Reachable states | 183,948 |
| Permitted White choices | 533,096 |
| Black-reply and terminal edges | 2,621,192 |
| Direct move gaps, stalemates or rook captures | 0 |
| Lost-cage restoration states, each with one move | 1,392 |

The issue is progress, not move availability or rook safety. For the 8,944
guaranteed starts alone, the maximum is 15 White moves and the mean longest
line is 8.781753131. Those are a restricted population's results, not bounds
for the proposed method. Their bounds are unchanged from the current method.

## Two-move cycle

White **Ka3/Rb3**, Black **Kc4**, White to move:

```text
8/8/8/8/2k5/KR6/8/8 w - - 0 1
1. Ka2 Kc5 2. Ka3 Kc4
```

- R1 cannot shrink at either White turn.
- Before Ka2, king distance is two. No legal king move can reduce it;
  Ka2 keeps it at two and keeps the rook guarded.
- After Kc5, king distance is three. Ka3 reduces it to two while guarding
  the rook.
- Kc4 restores the original board. The two-move sequence can repeat.

The [short cycle PGN](evidence/krk-quarter-king-distance-fallback-cycle.pgn) shows
two repetitions. Each move was verified with python-chess and the proposed
instruction model; after the second and fourth White moves the exact remembered
method state is identical as well as the board.

The current method instead selects **Ka4 (R4)** in the starting position,
moving around the blocked shrink target. The distance condition alone also
permits Ka2, which goes back the other way. This demonstrates the missing
direction requirement; it does not prove that retaining target terminology
is the only possible way to express progress.

The [complete counterexample PGN](evidence/krk-quarter-king-distance-fallback-counterexample.pgn)
also reaches this cycle from the legal start White Ka1/Rb1, Black Kc2, so it
is a full-method failure rather than an unreachable local pattern.

## Exact experiment and verification

Adopted R1 remains the smallest non-crossing shrink. R2 still restores a lost
cage before ordinary play resumes. The proposed single king rule replaces
R3–R5: choose every guarded reducing king move if any exists, otherwise every
guarded unchanged-distance king move. No extra minimum, tie-break, target
preference, cage-preservation filter or mate override is added.

Every phase-three king move records a continuation. After Black replies, a
lost cage calls R2; if the cage remains, ordinary phase selection resumes.
This preserves the required restoration while removing target-based selection.
The candidate rook restoration remains unique in all cases where needed.

The [checker](../tools/checks/krk_quarter_king_distance_fallback_check.py) first independently
verifies every current production choice, Black reply, remembered successor
and longest-line value. It derives the proposal's graph afresh from every
legal root, including all newly allowed king moves, and solves the universal
maximum fixpoint. Unresolved cycles are not treated as mates or pruned away.

A separate isolated Rust variant, source **`3c2a1aecdf132419`**, implements the
same rule and conditional restoration. Its complete graph agrees with the
independent model on every state, root, White choice, Black reply, successor,
failure flag and solved/unresolved value. This confirmation ran under Ubuntu/WSL.
Production source and playing instructions remain unchanged.

The [retained results](evidence/krk-quarter-king-distance-fallback-results.json) record
source, checker/model hashes, experimental executable identity and the cycle
witness. After exporting the current production graph to
`target/quarter-noncrossing-adoption/graph.tsv`, reproduce with:

```text
python ../tools/checks/krk_quarter_king_distance_fallback_check.py
```

The script builds only ignored experimental source and artifacts. It uses
Ubuntu/WSL on Windows, preserving Windows security settings. Different choices
among unchanged-distance steps would be a new proposal requiring verification;
this result concerns unrestricted choice as stated.
