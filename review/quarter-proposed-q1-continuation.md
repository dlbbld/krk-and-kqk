# Historical corner-continuation proposals

Daniel chose a limited opposition check first in B and then C: only Black
in a corner with our king two squares away along either edge. Startup Quick
is now split into Q1/Q2/Q3; neither broader proposal below was adopted.
See the [complete current-source verification](provisional-verification.md).

Both alternatives below eliminate the 1,392 failures in separate reviewer
counterfactuals. Neither has been applied to the playing instructions or
production selector.

## Narrow ordinary corner instruction before C or B

Keep Q1 startup-only. Add this instruction before executing C or B:

> **Corner mating task.** If the position has one of the king-post shapes
> listed in Q1, complete its shortest forced mate, in at most three White
> moves, instead of connecting the pieces or building the cage. Keep every
> equally shortest White choice and every legal Black reply. Complete the
> whole mating task before consulting another instruction.

This exception applies only when the next ordinary instruction would be C
or B. It leaves R, P, F and F's prescribed post-wait continuation in place.
Measured counterfactual: 175,168/175,168 starts mate, mean 23.827205882 White
moves, maximum 33. This is the narrower repair if the P/F finish should remain
an active part of the method.

## Extend Q1 to all positions reached during play

Replace the current startup-only Q1 instruction with:

> Before selecting an ordinary phase for a White move, check Q1. If the
> position matches, complete its shortest forced mating task. Otherwise
> select C, B, R, P or F as usual. Once Q1 begins, complete the whole task
> without consulting the ordinary phases. Keep every equally shortest White
> choice and every legal Black reply.

This replaces both “Check Q1 once, before the first move” and “Do not check Q1
again during play.” It does not turn Q1 into a check after every move within its
own mating task; that task keeps ownership until mate, including when a
continuation leaves the entry geometry.

The current code has not adopted this change. A reviewer counterfactual
measured it by resolving every Q1 board as its independently verified complete
mating task, then measuring all ordinary moves and all Black replies up to
those task entries. Result: 175,168/175,168 starts mate, mean 23.826018451 White
moves, maximum 33. Full production implementation and evidence replay would
follow adoption.

This broader alternative takes priority over the ordinary P/F finish too:
the standard finishing positions already match Q1's king-post shapes.

If neither proposal is adopted, ordinary instructions must instead supply
other corner continuations demonstrated in the verified counterexamples.
Removing stalemating choices from the selected rule's set, without adding
fallback instructions, leaves 1,392 starts without a prescribed continuation.
