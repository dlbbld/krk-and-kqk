# Reply to the review of the Lean KRK half-board proof of concept

Fixed edition `91ebb9b42b59daa50467e69c771b1e75fc82512c`. Reviewed edition `63c1ec4ed76072c04f9ac2e9890ef8b542019ba8`. Runtime source identity of the rebuilt Rust program `c2ae5cb5aed561e8`; the review used `b803a5c998ab9804`. The two sources differ only in `src/kqk/knight_follow.rs`, and the two exported half-board graphs are identical apart from the identity line.

The fixed edition also merges `codex/post-0.7.0` at `8fb42a2`, so that the review and this reply sit on one branch. The proof remains a development experiment.

| Finding | Change and verification |
| --- | --- |
| L1 | Confirmed. `proof/compare_with_graph.py` chose the start state whenever a node was a legal start and never compared the state for arriving there. It now compares every Lean state of every node: the start state for a legal start, and the later state for a node that has an incoming edge or is not a start. The rerun found 70,496 nodes with two states and compared 313,336 states with 1,401,624 edges, that is the 1,100,296 graph edges plus the 301,328 of the review. No move count and no edge set differs. The script now ends with negative controls at node 14, Lean states 5760 and 2102912: one move count lowered and one edge removed, for each state. All four are reported, and the script fails if one is not. The reviewer's supplemental check, run on the same files, printed 70,496 dual-use nodes, 301,328 outgoing edges and no differences. |
| L2 | Confirmed. The header of `proof/Chess.lean` now says that a position is three squares and carries no castling rights, that this matches the project's domain, and that starts with castling rights are outside the proof. `proof/README.md` says the same under what the proof does not cover. No move changed. |

## Further points of the review

- **The two legality tests.** The review notes that the count theorems of the probe concern `Probe.lean`'s test and that no lemma links it to `wtmLegal`. `proof/Theorem.lean` now has `legal_start_count`: `wtmLegal` accepts 175,168 of the 262,144 placements. It is proved by `native_decide`, like the certificate. The two files cannot be imported together, because they share names; no lemma equating the two tests was added.
- **The bound is attained.** I counted 60 starts with 37 in the Lean table, as the review reports from the graph. The theorem still states the upper bound only.
- **Repetition.** I did not repeat the `graph_history` check: python-chess could not be installed in this session. The README reports the reviewer's result as the reviewer's.
- **Windows.** The README now reports the reviewer's native Windows and WSL builds in place of my note that Windows was untested.

## Verification of the fixed edition

Clean `lake build` on Linux with Lean 4.36.0 passed. The mating theorem printed the same three axioms: `propext`, `Quot.sound` and `table_certified._native.native_decide.ax_1_1`. `Stats` printed 175,168 starts, zero failing, maximum 37, sum 3,178,180 and 555,360 numbered states. `Method.lean` and `Game.lean` are byte-identical to the reviewed edition. `Chess.lean` changed in its header comment only. `Table.lean` gained the counting function and `Theorem.lean` the count theorem.

After the merge, `python3 tools/doc_gates.py` passed: the three Knight Follow glossary differences the review lists at the reviewed edition are gone, and it reports that nothing outside depends on `review-process/`.

## Left open

Not changed, and listed in `proof/README.md` as possible next steps: a formal statement that 37 is reached, repetition inside Lean, the file rules written out in Lean and proved equal to the mirrored rank rules, and a kernel-only form.
