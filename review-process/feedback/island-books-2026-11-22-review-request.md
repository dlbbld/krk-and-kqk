# Claude Code review request for the three island books

Review the HTML at commit `d430510802644c80da35a5f1e6ed6bdbe57fda56` on `codex/post-0.7.0`. The Knight Follow comparison graph reports runtime source `f22ca3c8c77ccf8d`. This is a player-facing editorial review of the HTML edition.

## First read the Knight Follow lesson as a player

Start with the book alone. Read the yellow chapter immediately before the playing guide. At the first diagram, explain aloud which piece starts on b6, why a8 is the cage corner, what Manhattan distance measures, and what it tells you about each blue arrow. Could you follow the argument without counting king moves or assuming the cage shrinks on every turn? Record the first sentence or diagram where you had to supply a missing step. [Why does the queen always reach a lock?](../../docs/methods/illustrated/kqk-knight-follow-method-book.html#why-reach-lock)

Then replay the sideways reply, the waiting example and the six continuations from White Kd2 and Qc4 against Black Kb6, Black to move. Can a reader explain why the wait can reverse the direction, where that run ends, and how a lock can be reached before Black enters the corner?

## Check the reasoning independently

Test the general statements about distance over all reachable positions in the chase, with the active corner before and after inversion. In particular, check the claims about restoring knight distance, how many times a run of constant distance can reverse, and whether any legal king wait can block the return run. Distinguish what the geometry on the page establishes from what exhaustive verification establishes. Report a counterexample with the position, side to move, method stage and moves, or identify a missing step in the explanation even when the claim is true.

## Read across the three books

Check the vocabulary for shrinking, restoring knight distance, inverting from an edge and reaching the support mating square. Try the unmarked exercises before opening the worked answers. Look for matching question letters, helpful arrows and captions, the two-square locked cage, and the final longest-defence chapter. Verify that optional explanations stay recognizable on a phone. [Knight Follow test](../../docs/methods/illustrated/kqk-knight-follow-method-book.html#test) · [Half-board answers](../../docs/methods/illustrated/krk-half-board-method-book.html#test-answers) · [Quarter-board answers](../../docs/methods/illustrated/krk-quarter-board-method-book.html#answers)

Finish with a general book-only assessment. Could a player who knows the rules choose the next move from an unfamiliar start and continue to mate? Identify the section, position and smallest useful correction for each finding.
