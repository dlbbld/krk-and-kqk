# KRK half-board: B0 Stalemate trap adopted — 2026-10-28

Daniel requested implementation after the isolated feasibility comparison.
His final instructions name the rule **B0 Stalemate trap**, keep B1–B4
numbered as they are, and continue with **B1 after B0 and after B2–B4**.

Phase zero A/B and their three-move sequences are removed. Phase one's entry
remains no rook half cage. B0 moves the rook straight away from the kings'
shared edge to the opposite empty edge line. For Ka3/Rb5 against Ka1, this
is Rh5; after Black replies, B1 builds the cage. No local stalemate guards
or other playing changes are added.

Implementation/checker commit: `c43aed2ea3f814d7cd63860d0ce3a800a2a84758`.
Runtime source identity: `4cb427e21b3f250c`.
The source was committed before recording its adoption check.
After pairing, one explanation occurrence of "the cage" was qualified as
"the rook half cage" for the glossary gate; playing instructions and runtime
source remain identical to that checked commit.

## Verification

The [adoption receipt](evidence/krk-half-b0-adopted-2026-10-28.json) pairs all
reachable production play with the already independently replayed B0
experiment, runtime `6e1e1efc01ec8f03`, retained in
[the feasibility comparison](krk-half-phase-one-options-2026-10-28.md).
This reuses those full chess and repetition checks instead of repeating a
broad measurement. Every candidate, Black reply, successor and mating value
agrees, despite the different continuation memory.

| Check | Core | Optional optimization |
| --- | --- | --- |
| Legal starts mating under every choice/reply | 175,168 | 175,168 |
| Maximum White moves | 47 | 31 |
| Mean per-start longest White-move length | 21.984654731457802 | 16.773040738034343 |
| Paired states | 260,200 | 259,400 |
| B0 states, each followed by B1 | 48 | 48 |

The explicit-continuation check agrees with the final written B0/B1
continuations. Production memory resumes directly at B1 after B0 and
B2–B4; it does not repeat B0 or phase entry. The eight focused Rust tests
pass, including all 48 B0 starts in the eight board frames and entry checks
over every legal start. All 40 instruction examples are regenerated and
checked; the two obsolete startup games are replaced by B0 rank/file games.
Formatting and Clippy with warnings denied pass. Rule-form and definition
checks pass; the rule-form checker now recognizes that conditional B0
precedes the directly named B1 restart point.

The averages weight each legal start's longest permitted continuation once;
they are not human-play averages. The previous experimental board-history
checks remain applicable through complete play pairing. No independent AI
review or human usability result is implied.

## Quarter-board wording requested at the same time

Quarter-board C1 and B1 are both titled **Stalemate trap** in prose and
displayed controller labels. The glossary and quarter-board definition and
note use **two times two squares** for the same excluded block. Its cage
predicate and playing choices are unchanged. The rejected quarter-board
feasibility proposal is not implemented.
Its negative outcome is retained in the
[targeted counterexamples](evidence/krk-quarter-local-stalemate-feasibility-2026-10-28.json),
without further investigation or a proposed replacement.

## Reproduction

The [adoption checker](../tools/checks/krk_half_b0_adoption_check.py) verifies
committed source/checker/document hashes and the executable's identity, then
pairs every state from every legal root with the retained experimental
graphs. Reference graph hashes must match the earlier permanent receipt.
The earlier committed experiment checker reconstructs those graphs from its
retained base and patch if the ignored working graphs are no longer present.

Validation uses Ubuntu/WSL and the separate `target/wsl-tests` build directory.
Native Windows Rust execution is not claimed; Windows security settings and
native artifacts are preserved. Receipt dependency hashes normalize CRLF to LF.
