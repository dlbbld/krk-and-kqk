# Knight Push development baseline

Daniel requested this separate copy on 2026-10-27, after release 0.5.0 reached
main. It is a starting point to amend, not an adoption of new pushing rules.

Copied and checked commit: `f29ec820f09291713c3d248bff71f59fe3bd8ec7`.
Runtime source identity: `53d6f795a4f03cf9`.
The source commit exists before measurement; its runtime files were compared
with their committed blobs and rehashed to this identity at recording time.

## Separate files

| Knight Approach source | Knight Push copy |
| --- | --- |
| `src/kqk/knight_approach.rs` | `src/kqk/knight_push.rs` |
| `src/kqk/geometry.rs` | `src/kqk/knight_push/geometry.rs` |
| `src/kqk/position.rs` | `src/kqk/knight_push/position.rs` |
| `tests/kqk_instructions.rs` | `tests/kqk_knight_push_instructions.rs` |
| `docs/methods/kqk-knight-approach-method.md` | `docs/methods/kqk-knight-push-method.md` |
| `tools/checks/kqk_knight_document_model.py` | `tools/checks/kqk_knight_push_document_model.py` |

The instruction document differs only in the method name. The controller
differs only in its name and imports of its own copied helpers. The copied
instruction tests use the new module and helper paths, with formatter changes.
The geometry and legality helpers have their own files and types. The copied
model states its provenance; it is not another independent AI derivation.

The CLI selects `Method::QueenPush` and its own `Memory::QueenPush` via
`kqk_daniel --knight-push`. The board primitives, command-line framework,
measurement engine, glossary policy and generic checking machinery remain
common infrastructure. Method-specific state, rules and checker tables are
separate. The existing Knight Approach controller, tests, instruction document,
geometry and legality files remain unchanged from release 0.5.0.

## Verification

Ubuntu/WSL validation passed the two 35-test instruction suites, two new CLI
tests and five library tests: 77 tests. The release binary built, all targets
passed Clippy with warnings denied, and formatting passed. The glossary and
document gates, instruction-export tests, continuation-condition tests,
skipped-condition tests, rule forms and unused-definition checks passed.
Knight Push's complete graph also passed its own phase-exit and skipped-rule
condition checks. Rust and document-model execution used Ubuntu/WSL with the
separate `target/wsl-tests` build directory. The file/graph comparison and
document-only Python checks ran on Windows. Windows security settings and
native build artifacts were preserved; native Windows Rust execution is not
claimed.
Historical controls retain their original pins; a method introduced later
has no document at those old pins and is reported accordingly.

The [complete graph comparison](evidence/knight-push-baseline-2026-10-27.json)
found identical node records, moves, replies, successors, rule labels and stored
longest-line values: 171,044 nodes and 1,715,488 edges. It covers every legal
starting placement and reached method state in both exported graphs.
The [copied document model](evidence/knight-push-baseline-2026-10-27-document-model.json)
checked 144,508 starts and 288,216 paired states, with zero gaps or mismatches.
The model is a copied alignment check, not a new independent review.

To reproduce the graph comparison at the checked commit, build the binary,
export `--knight-approach graph` and `--knight-push graph`, and normalize only
the Push memory wrapper in its node records:

```python
with open('push.tsv', 'rb') as source, open('push-normalized.tsv', 'wb') as out:
    for line in source:
        out.write(line.replace(b'QueenPush(', b'Queen(')
                  if line.startswith(b'node\t') else line)
```

Then run the committed checker:

```text
python tools/checks/graph_relabel_check.py approach.tsv push-normalized.tsv
```

No rule-label mapping is allowed. The two graph headers identify different
methods; the checker compares every node and edge. The evidence records raw
graph SHA-256 values and the checker's SHA-256 with LF-normalized source bytes.
This is a one-time baseline comparison. Equality to Knight Approach is not
an ongoing Knight Push test or a restriction on Daniel's future amendments.
No full release suite or new independent AI review was requested or run here.
