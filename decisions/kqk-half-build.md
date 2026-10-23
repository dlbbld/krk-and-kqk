# KQK half-board: the full cage-building procedure

Development research, 2026-10-14. This checks the proposed first phase only.
It does not adopt or verify a complete queen half-board mating method.

After the [first-move investigation](kqk-half-startup.md), Daniel specified that
B1 must exclude stalemate-producing cages and requested a check of the rook's
complete B1--B3 procedure with a queen. He also asked whether B3 is necessary,
giving White Kc4/Qg4 against Ka4 as an example.

## Exact proposal checked

Use the half-board separating-rank/file definitions, with depth excluding the
queen's line. Start with White to move. Skip phase one if either geometric cage
already exists. Otherwise, use the first rule that supplies a move:

- **B1:** Consider legal queen moves creating a rank or file cage, with no queen
  capture available and no stalemate. Exclude those failures **before** finding
  the smallest available depth for each axis. Keep all tied smallest rank-cage
  moves and all tied smallest file-cage moves; either axis is free.
- **B2:** If B1 supplies no move and the queen is neither on an empty edge line
  nor in a corner, move the queen to any square on an empty board-edge rank or
  file where Black does not attack it. An empty edge line contains neither king.
- **B3:** If B1 supplies no move and the queen is on an empty edge line or in a
  corner, move it to any free corner where Black does not attack it.

All ordinary queen moves, including diagonals, are available when they meet a
rule. B1 permits an attacked but guarded queen, matching the rook's capture-safety
condition. B2 and B3 require an unattacked destination. No king moves, general
mate override or implicit stalemate filter for B2/B3 is added.

After B2 or B3, retry B1 after Black replies unless a cage has been reached.
After B1, phase one is complete; Black's reply preserves the cage's separating
axis. Checkmate ends the game wherever a permitted move happens to deliver it.

## Exhaustive result

Every legal White-to-move position is covered, and every permitted queen choice
and every legal Black reply is retained. The graph is solved under universal
termination: a state succeeds only if **all** successors succeed. A cycle, move
gap, queen capture or stalemate prevents that guarantee.

| Outcome | Starts |
| --- | ---: |
| All legal starts | 144,508 |
| Already have a cage; skip phase one | 70,448 |
| Enter phase one | 74,060 |
| Immediate B1 | 73,612 |
| Immediate B2 | 176 |
| Immediate B3 | 272 |
| Guaranteed cage or checkmate within one White move | 73,612 |
| Longest allowed continuation takes two White moves | 408 |
| Longest allowed continuation takes three White moves | 40 |
| Failed or unresolved phase-one starts | **0** |

Thus the full procedure always establishes a safe cage or finishes with
checkmate, within **three White moves**, allowing all instructed choices and
all intervening Black replies. No selected B2 or B3 move permits capture or
stalemate. No phase-one exception for corner opposition or another starting
shape is needed.

This does not yet decide whether a complete method can omit phase zero:
70,448 already-caged starts skip this phase, and play after reaching a cage is
outside the present graph.

## Why retain B3

Deleting B3 literally, while leaving B2's entry condition intact, leaves **272**
uncaged positions with no move immediately. Another **40** starts can reach
one of those gaps after B2 and Black's reply: **312** starts lose the universal
phase-one guarantee.

A broader alternative also fails: remove the restriction that B2 is used only
when the queen is not already on an empty edge line, and repeatedly allow any
unattacked move to an empty edge line instead of B3. Under that variant **104**
uncaged starts lose the guarantee. Its permitted moves include 16 stalemate
edges and this repetition:

**White Ka1/Qh3, Black Kc2:**

1. Qc8 Kb3
2. Qh3 Kc2

The original position and the phase-one state repeat. Both queen destinations
are on empty edge lines and unattacked; neither repeated position has a B1 move.
This cycle remains a counterexample even if a stalemate filter were added to
the repeated-edge variant. B3 supplies progress that unrestricted repeated
edge-line moves do not. This does not rule out a different constrained
replacement for B3; none is specified or adopted here.

## Daniel's example

**White Kc4/Qg4, Black Ka4, White to move:** B1 has no move and B2 applies.
Qh4 is allowed, among seven B2 choices.

After either **Qh4 Ka3** or **Qh4 Ka5**, B1 still has no move. The kings occupy
neighbouring ranks, so only the b-file can separate them. Qb4 is blocked by our
king on c4, and neither queen diagonal from h4 reaches another b-file square.

B3 now permits **Qh1** or **Qh8**. For either corner choice and every legal
Black reply, B1 then forms a safe non-stalemating cage or mates. Both of these
positions have a two-White-move remaining bound. There is no king-step
preparation in the tested half-board procedure.

## Reproduction and identity

The complete checker and its imported helpers are retained at commit
`bb86f575f0b42ffcb3c1ecfcb98d24f641d243d1`.
The contextual runtime source identity is still `4034ef255d2957b4`; no Rust
method source changed, and no Rust build was executed for this investigation.
The measured model is the separate Python phase-one checker.

Run `python tools/checks/kqk_half_build_check.py` with python-chess `1.11.2`.
The default result is ignored `target/kqk-half-build.json`. The retained output
is [kqk-half-build-results.json](evidence/kqk-half-build-results.json).
The checker verifies its own source, imported local helpers and all runtime
source files against the named Git snapshot before recording results.

SHA-256 of the checker with UTF-8 bytes and LF line endings:
`569c3c66d7f64c4e0594d38ac0e0ab2815e1fc1065d8e364cb51a453fd98144d`.
The JSON records the LF hashes of both imported local helper files as well.
These hashes identify file contents, not Git commits or runtime identities.

The independent negative controls in `tests/test_kqk_half_build.py` check that
stalemate is excluded before minimization, Daniel's corner continuations are
retained, both moves of the edge-only cycle are offered, and a successful
alternative cannot conceal a cycle or a failing Black reply in the universal
solver. All four controls pass.
