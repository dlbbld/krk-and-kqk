# KRK quarter-board: startup escape proposal — 2026-10-30

Reviewed base: `00fc69e`.
Production runtime source identity: `3fa5bf58e15d524e`; production unchanged.
Scope: targeted feasibility of Daniel's proposal, not an adopted correction.

## Proposal checked

Add a one-time phase zero for the corner/opposition trap, move the rook to
the opposite empty edge and continue with ordinary phase-one play. Remove
the current mate-within-three entry rules 1.1 and 2.1, retaining all other
rules, candidate choices and continuations. Phase zero is checked before
initial phase entry; the existing forward-only phase convention remains.

## Result: no, a one-time phase zero is insufficient

The trap can first appear after a later Black reply. Neither witness starts
with Black in a corner, so the proposed phase zero is skipped regardless of
how the rook-adjacency part of its condition is interpreted.

### Witness 1: phase-one preparation reaches the trap

White **Ka3, Rc5**, Black **Kb1**.
FEN: `8/8/8/2R5/8/K7/8/1k6 w - - 0 1`.

1. **Rb5+** is permitted by 1.4, Prepare the connection.
2. Black replies **Ka1**.
3. With 1.1 removed, no guarded cage-building move is available under 1.2.
   Rule 1.3, Connect, permits **Rb2**. This is **stalemate**.

The rook is guarded and its move is legal. The missing requirement is not
ordinary chess legality; the corner trap arose after phase zero was skipped.

### Witness 2: phase-two preparation reaches the trap

White **Kc1, Rd1**, Black **Ka2**.
FEN: `8/8/8/8/8/8/k7/2KR4 w - - 0 1`.

1. Connected pieces and no cage enter phase two. Rule 2.4 permits **Rd2+**.
2. Black replies **Ka1**.
3. With 2.1 removed, neither guarded rook construction nor guarded king
   construction supplies a cage. The final rule 2.4 cannot apply either:
   our king c1 and rook d2 now share neither rank nor file.

There is no permitted continuation. In the adopted method 2.1 handles this
position before that final rule is reached.

## Interpretation and opinion

Moving the exceptional handling ahead of the connection invariant is a
reasonable design direction. These witnesses establish that handling only
starting traps cannot replace both later trap entries. They do not establish
that a more broadly triggered escape rule would work; no such repair was
searched for, specified or adopted here. No full-domain experiment is needed
to answer this proposal negatively.

## Reproduction

Run `python tools/checks/krk_quarter_startup_escape_check.py` with python-chess.
The experiment uses the retained base and the exact checker in this review's
commit. It checks the two model/mechanics modules against that base, then
removes exactly the two mating-task entry blocks in memory. Every other
predicate and continuation remains unchanged. The initial corner condition
is false for both witnesses. python-chess independently checks the moves
and the first witness's stalemate. The checker prints its patched-function
SHA-256, distinct from the unchanged production runtime identity above.

No playing instruction, production controller or manuscript was edited.
