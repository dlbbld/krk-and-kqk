# KRK half-board mate trap check: development integration — 2026-11-01

Daniel explicitly requested integrating the already measured improvement now,
so he can read and refine the instructions without waiting for another long
measurement. He confirmed retaining the existing depth-one edge finish, named
2.R4/2.F4 **Check in king opposition**, and named 2.R5/2.F5 **Mate trap check**.
This authorizes the development integration before renewed independent review;
it does not authorize additional playing instructions or clear publication.

The [current instructions](../docs/methods/krk-half-board-method.md) and
controller are committed in **`e37aa56e5f77d91a712c5bd12cdb05abc1fe1b55`**, with
runtime source identity **`8a90e6efb33f1388`**. This is a runtime digest, not
the Git commit. The preceding frozen draft and its evidence remain unchanged.

## What was integrated

- The measured 37-move core policy: after the existing first four rules,
  before king approach/wait, check in the specified c/f-file shapes and their
  rank/file reflections, only when the active half cage has depth greater
  than one.
- After a retreat across the rook's checking line, resume the same direction
  at rule 1. On refusal, complete the remembered rook wait and mate directly.
  There is temporarily no active half cage in that finishing branch.
- Keep depth-one play and its existing edge-rank/file mating finish.
- Keep the existing optional axis-switch variant's playing choices: that
  variant skips the new mate trap check. The separately measured combination
  of edge pushing and axis switching has not been adopted. Its reported 232
  individual increases concern that combination, not this preserved variant.
- Do not add the separate b/g-file edge knight-distance check or an error
  recovery fallback. Stable approach/wait enum identifiers remain, with public
  rules renumbered to 6 and 7. The new routine has public step labels (1)–(3).

## Focused checks and evidence reuse

The [integration checker](../tools/checks/krk_half_edge_push_integration_check.py)
was committed with the source before its result was recorded. It reconstructs
the retained 37-move source from base
`e17384b026dc40841afead8103995a4635c69dd0` and the exact committed experiment
generators, requiring reference runtime identity `8a6b430200e3cfdc`. It compares
the entire integrated half-board controller, allowing only the declared label
and assertion-message changes, formatting/comments, an unused `mut` removal,
and the explicit preservation of the previous axis-switch branch. That branch
calls the unchanged old rule scan instead of acquiring the new core check.
All other runtime source files are unchanged except the CLI label-list display
function; the checker verifies this boundary and the actual built identity.

The checker then validates the current text's continuations and terminal
wording against all **261,160 states and 1,198,648 reply edges** in the retained
core graph. The graph's raw SHA-256 must equal
`9653592ea3100e145a19ef49cbe8d1d0ae7c6410fbd8892647a01c68f9fd0b46`.
Reversing the new continuation condition rejects all **3,040** checking-reply
edges, a negative control for the retreat/refusal distinction. Current rank/file
wording symmetry and CLI labels also pass.

This is reuse of the complete [experimental evidence](krk-half-edge-push-2026-11-01.md)
through source equivalence and current-text continuation checks. **No new
graph search, fresh full chess replay or fresh whole-method measurement was
performed.** The retained experiment's core maximum is 37, mean longest line
18.146076909, with no starting bound increased against the released core.
The original measured source and the new integration's identities remain
distinct in the [integration receipt](evidence/krk-half-mate-trap-integration-2026-11-01/results.json).

Focused verification also passed:

- All eight KRK half-board Rust instruction tests, including the refusal wait,
  forced reply and mate across all eight board symmetries, retreat resumption,
  depth-one exclusion, and preservation of the existing switch policy.
- Fourteen Python tests covering rule-label translation, continuation-condition
  handling and instruction-only review-packet isolation.
- The six-method rule-form check with historical negative controls, the document
  link/glossary/dependency gates, and Rust formatting.

Compiled execution used Linux/WSL, locked offline Cargo and the separate
`target/wsl-tests` build directory. Windows security settings were preserved;
no new native Windows executable validation is claimed.

Reproduce the focused integration check from the committed inputs with:

```sh
cargo test --release --locked --offline --target-dir target/wsl-tests --test half_instructions
cargo build --release --locked --offline --target-dir target/wsl-tests --bin krk_daniel
python3 tools/checks/krk_half_edge_push_integration_check.py \
  --binary target/wsl-tests/release/krk_daniel \
  --output target/krk-mate-trap-integration-fresh/results.json
```

The retained experiment directories/graphs must exist or be reconstructed with
the earlier pinned checkers. Use a fresh result path and preserve cited commits.

## Requested longest games and remaining work

Daniel requested three longest games under the revised core. The
[combined PGN](evidence/krk-half-mate-trap-integration-2026-11-01/three-longest-games.pgn)
and separate [game 1](evidence/krk-half-mate-trap-integration-2026-11-01/longest-1.pgn),
[game 2](evidence/krk-half-mate-trap-integration-2026-11-01/longest-2.pgn) and
[game 3](evidence/krk-half-mate-trap-integration-2026-11-01/longest-3.pgn)
are selected from the retained measured graph. Each follows a longest successor
at every turn, replays legally and mates on White move 37. The three starts
are in different board-symmetry classes. Comments use the new rule names;
these particular longest lines do not trigger the mate trap check.
Their original measured identity is retained in each PGN. The
[collection manifest](evidence/krk-half-mate-trap-integration-2026-11-01/collection.json)
protects the exact receipt and PGN bytes.

The current instructions are ready for Daniel's wording work. The illustrated
companion and older detailed examples are explicitly labelled as 0.6.0 material
pending refresh. Complete final-candidate verification and fresh isolated
instruction-first reviews remain pending in [TASKS.md](../TASKS.md). Earlier AI
reviews do not cover this revision. Error-recovery experiments remain separate;
practical usability has not been tested. Release 0.6.0 is unchanged.
