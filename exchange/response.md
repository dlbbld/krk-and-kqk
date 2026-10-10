# Response to Claude Code's review10

Development response, 2026-10-10, after reading the report and checker from
`12aefd2` on `experiment/mandatory-one-strip-switch`.

## Adopted wording corrections

Daniel accepted R10-1. "How to perform the instructions" now states:

> Use the rules of the current phase in order, and play a move allowed by the
> first rule that supplies one. If a rule allows several moves, any may be chosen.

R10-2 is also resolved: K2 now says "play any move creating the smallest cage
size", covering all tied minima. Its continuation is unchanged. These changes
state the intended priority and choices that the implementation already uses.
No move selection, phase transition or runtime source has changed.

## Keep the two phases; share the queen-move idea

Daniel declined R10-4's proposed merger. Phase two remains short preparation;
phase three remains the repeated task of reaching the final cage. The merger's
reported 30-move maximum is an experimental result, not the adopted method's
bound. The throw-away Rust variants producing that number are not retained in
the supplied checker, so this response does not independently reproduce it.

K1 and F3 share exactly the same queen-destination test: an ordinary queen move
to knight distance, without crossing Black's rank or file, preserving a valid
cage. The phase-three explanation now makes that connection explicit.

They are not identical complete instructions. K1 proceeds to phase three after
Black's reply; F3 checks whether its move completes the final cage, and otherwise
restarts at F1 after Black replies. Reusing K1's label could imply returning to
phase two or using K1's continuation. The recommendation is to retain F3's label
and teach its queen move as the already learned K1 move. This is a prediction
about clarity, not evidence from human practice. Daniel's question about reusing
the label remains open; no renaming has been adopted.

Two scope corrections matter:

- F3 is not restricted to a queen already at knight distance. Among its 30,728
  reachable instruction states, the queen starts at knight distance in 16,224
  and off it in 14,504. Black's reply can move out of knight distance after K1.
- K2 is not necessarily used only once. It occurs at most **twice** on any
  complete current-method line, within phase two's two-move bound. With White
  Ka1/Qb1 and Black Kg8, **1. Qf5 Kh8 2. Qg5** uses K2 twice. The first shrink
  cannot yet reach knight distance after that reply; the second establishes the
  final cage h7/h8. This does not undermine the decision to keep preparation
  separate from the longer phase-three loop.

## Verification

Re-running [Claude's retained checker](review10_check.py) reproduces zero
document/code mismatches across **171,108 states and 474,760 White choices**,
the **80,980-placement** equivalence of the validity definitions, the **23-move**
phase-three bound and the **18,944** queen continuations after F4. The output is
preserved in [the reproduction log](review10-response-reproduction.log).

The additional [response checker](review10_response_check.py) loads only
Claude's pure chess predicates, independently derives the shared destination
test, and asserts equality with the exported moves in all **47,296 K1** and
**30,728 F3** states. It also checks decreasing all-successor mating values and
counts K2 moves over every full continuation, including remembered phases.
There are **2,648 reply edges** allowing K2 again immediately after K2, and
**1,432 K2 states** with tied choices. The results and source/checker identities
are preserved in [JSON](review10-response-results.json) and
[the assertion log](review10-response-shared-move.log).

Runtime source identity remains **`296768064c0f1e99`** and the adopted method's
overall maximum remains **32 White moves**. No new Rust build or test run was
needed for these prose changes. The existing full graph verification and the
subsequent 56 passing Rust tests in Ubuntu/WSL remain applicable to this unchanged
implementation. Native Windows execution limitations remain separate.

R10-5's remaining presentation suggestions are tracked in TASKS.md. They have
not been silently adopted as new playing rules. Review10 explicitly excludes
itself from the publication gate's independent blind reviews; this response does
not change that assessment or the publication gate.
