# Full-domain KRK quarter-board proofs in Lean, 2026-11-25

Lean source `b2720ccf1a01ec2f357905fb92cf2a4bebdac655`. The comparison used a fresh Rust build from `9c0945cde9aed3669a752bd7415d86b1d32abd33`, runtime source identity `c2ae5cb5aed561e8`. The Rust source identity is the same at both commits.

## Result

For every legal White-to-move placement of the two kings and the white rook with no castling rights, `quarter_board_mates` proves that every game following the written method mates within 36 White moves. `quarter_board_no_threefold` proves that no three occurrences along such a game share both the piece placement and the side to move. History begins at the supplied start. Both statements cover all five phases, the corner mating task and every legal Black reply.

The [proof](../proof/QuarterFullTheorem.lean) uses the existing KRK chess definitions and phase-five finishing moves. A separate bound counts the White moves left. For repetition, the certificate assigns two heights to each placement and side to move. The method's corner-wait and prescribed final-mate continuations select one height and the other continuations select the other. The certificate checks a strict decrease on every half-move. Three occurrences of the same position would reuse a height. Method memory selects the height but plays no part in deciding whether two chess positions are equal.

Lean 4.36.0's kernel checks the deductions from the certificate. Both theorems use one compiled `native_decide` axiom for the finite check. A clean native Windows build passed. In a disposable checkout, making the height selector constantly false caused `lake build QuarterCertificate` to reject the certificate.

## Comparison with the implementation

All 175,168 roots, 176,672 Rust nodes and 2,611,664 Rust edges were covered. Some Rust nodes correspond to multiple Lean continuations. Following each move and reply from matching starts produced 289,888 pairs and 3,410,808 edge comparisons, with no difference in permitted moves, legal replies, next boards or remaining maximum lengths. The longest start had value 36 and the sum of the start values was 4,363,236. The Lean theorem states an upper bound. Attainment here is an exhaustive graph result.

An independent replay using `tools/method_graph.py` and python-chess returned `(175168, 175168, 36)` for starts, converted starts and longest line. It checked the chess legality of the Rust graph, including every Black reply. Repeating the Lean comparison with the additional input checks at `aaf7492f` produced identical output.

## Reproduction

Use Lean 4.36.0 as pinned in `proof/lean-toolchain`. From the root of the Lean source checkout, run the following in a POSIX shell. Use byte-preserving redirection for the Rust graph. The four controls in the comparison alter a start count, a later count and an edge at each of those two states.

```sh
(cd proof && lake build && lake build QuarterDump)
cargo run --locked --release --bin krk_daniel -- --quarter graph > quarter.txt
python proof/compare_reachable.py quarter.txt proof/quarter-table.bin proof/quarter-edges.txt
```

The [recorded output and file hashes](evidence/krk-quarter-lean-full-2026-11-25/verification.txt) identify the inputs. Rust was built in Ubuntu under WSL and Lean ran natively on Windows. The graph and edge hashes cover LF bytes. For the comparison with additional checks for duplicate actions and complete starting-board agreement, use the comparison script at `aaf7492ff72348a85bf78fdd6e9e11e071f21855` with the same three inputs.
