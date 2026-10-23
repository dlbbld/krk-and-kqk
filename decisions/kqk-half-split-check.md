# KQK half-board: separate special and standard checks

2026-10-15. Daniel approved this change to both rank and file play.
This is development implementation verification, not an isolated publication
review or evidence of human usability.

## Adopted rules

FR4 Special check requires opposition, Black next to a corner on the board
edge, and the queen on that corner's diagonal. Move the queen one square
diagonally onto Black's rank, away from Black's file. FR5 Standard check
moves the queen one square straight along its file onto Black's rank.
FF4/FF5 exchange rank and file. The king approach and waiting rules become
FR6/FR7 and FF6/FF7. FR3/FF3 remain unused.

This narrows the preceding exception, which tested knight distance from
any corner, and makes the special move visible as its own rule. Ke4/Qg5
against Ke6 now uses FR5 Qg6+, not Qh6+. Kd8/Qc6 against Kb8 still uses
FF4 Qb5+. Kb6/Qd7 against Kb8 uses the standard Qd8 mate. Regression tests
cover these distinctions in all eight board orientations.

## Retained source and verification

Exact measured source, document model, tests and checkers commit:
`53da03976c150a89cf38ae38044dd70dd2070ced`.
Runtime source identity: `3ac48e7b59b4ac3d`.
The [recorded results](evidence/kqk-half-split-check-results.json) identify
the runtime source, graph payload, Python version and LF-normalized SHA-256
of each source and checker dependency. The
[adoption checker](../tools/checks/kqk_half_split_check_check.py) requires
those inputs to match their committed snapshots before measuring them.
At recording time the runtime identity was reconstructed from that commit,
and each recorded input hash was checked against its retained snapshot.

Every permitted move, rule label and nonterminal continuation matches the
Python document model. Independent python-chess replay verifies legal White
moves, complete Black replies, captures, terminal mates and every state's
all-successor termination bound.

| Check | Result |
| --- | ---: |
| Legal starts / starts mating under every choice and reply | 144,508 / 144,508 |
| Reachable position-and-method states | 202,964 |
| Move, rule or continuation mismatches | 0 |
| Maximum White moves | 47 |
| Mean longest line over legal starts | 19.263348742 |

Every one of the 21 playing rules occurs. The 47-move guarantee assumes
the half-move clock is zero in the starting position.
The other four methods' complete graph payloads and audits are unchanged,
including the queen quarter-board draft's known failures.

The [explicit-continuation results](evidence/kqk-half-split-check-continuations.json)
find no current-wording gaps across all four complete methods, including
1,140,456 queen half-board reply edges. Inverting its conditional exits
flags all 507,360 applicable queen half-board edges. The retained previous-B2
negative control still finds exactly 256 gaps, with approach/wait labels
renumbered to 6/7; its counts have not been relaxed.

Ubuntu/WSL validation passed 76 Rust tests, formatting, release builds and
Clippy with warnings denied. All 66 Python tests passed under Ubuntu/WSL.
This does not claim native Windows Rust execution.

## Direct continuation at the king approach

Daniel subsequently requested that FR4 and FR5 both continue with FR6,
and FF4 and FF5 both continue with FF6. The standard checks retain their
explicit mating case before that conditional continuation.

The complete measured graph contains 16 nonterminal reply edges after FR4,
2,016 after FR5, 16 after FF4 and 2,016 after FF5. Every one selects FR6 or
FF6 respectively. The skipped earlier rules supply no move; no controller
change, new state or altered move graph is needed.

The source and checker commit for these shorter continuations is
`b6f659d02046cbd4a4d7239fdd7838735e9e7314`. Runtime identity remains
`3ac48e7b59b4ac3d`. This commit also merges concurrent work on the continuation
checker, preserving both histories and all cited measurement snapshots.
The merged checker verifies the continuation text against the documents,
rank/file symmetry and the permitted successor rules. The
[final continuation evidence](evidence/kqk-half-split-check-approach-continuations.json)
retains its new identity separately from the earlier run above. All current
wording checks pass, and the four shortened queen-check continuations no
longer appear in the report of continuations that could start later.

## Reproduce

Check out the retained source commit and build its release binaries, then run:

```text
python tools/checks/kqk_half_split_check_check.py --binary-dir target/wsl-tests/release
python tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release
python tools/doc_gates.py
```

The recorded evidence preserves the source and checker snapshots that
produced it. Later checker edits require a new identity and new results.
