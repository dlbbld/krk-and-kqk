# Review of the KQK half-board corner finish procedure

Reviewed commit: **86fd797** on `kqk-half-and-quarter` (procedure `57ac473`,
record `ed5c5c3`). Runtime source identity **3dff09a0c66ff190**, built
natively on macOS. Reviewer: Claude Code. Date: 2026-10-23.

The model was updated from the revised document alone. As before, this is
not the isolated instruction-only review the publication gate requires.

## Verdict

The new corner finish is correct as written and matches the controller
exactly. It implements Daniel's recorded decision (PROJECT_DNA, 2026-10-23)
with nothing added. There is one small wording point (W1). No method
correction is proposed.

## What was checked

My KQK half-board model's old Z2–Z6 part was replaced by the new text:
- Z1 any mate in one;
- Z2 calls the procedure, which remembers Black's starting corner;
- the corner-finish final cage (corner rectangle, queen on that corner's
  lock square, Black inside and off the queen's lines, our king outside);
- P1 and P3 create it in one queen move;
- P2 moves the queen two diagonal steps inward;
- P4 makes the orthogonal king step and returns to P3;
- M1/M2 mate.

| Check | Result |
| --- | --- |
| Starts mating under every choice and reply | 144,508 / 144,508 |
| Maximum / mean L(s) | 47 / 19.258089518 (= 695737/36127, as recorded) |
| Controller nodes matched, both ways | 202,852 / 202,852, rule and move set |
| Gaps, stalemates, losses, cycles | none |
| Starred rules (P1–P4, M2, FR/FF) | one move in every reached state |
| Mating moves | Z1, M2, FR5/FF5, and B1 under its explicit ending only |
| Longest phase-zero start | 9 White moves, as recorded |
| P1/P3 moves | all create the final cage, none gives check |
| P4 | exactly one legal king step in all 16 reached states |
| Example games | both PGNs and all variations follow the labelled rules to mate |
| Explanation examples | Ka1/Qc7 P1 Qd7; Kd7 or Kd8 with Qc7 P2 Qc6+; Z1 before Qd7 stalemate |

All 40 checks in `kqk_half_document_examples.py` pass.

- **Shared sentence:** the location-neutral named-rule sentence is
  byte-identical in all five documents.
- **Other four methods:** rerunning their models against
  `3dff09a0c66ff190` gives unchanged play and the same agreement as before.
  For KRK quarter-board that means only the label-only phase-zero roots
  differ.
- **Regression checks:** `cargo test --release --all-targets` (103 tests)
  and `tools/doc_gates.py` pass.

## W1 — which support mating square (wording)

Each corner has two table rows. M1 depends on the support mating square in
the same row as the cage lock square the queen occupies, but the text never
says so. It says only "Use the cage lock squares and finishing squares for
that corner".

The choice matters. With the queen on d7 (corner a8), the row's support
square is b6. The other row's c7 lies inside that final cage, so "outside
the cage with the smallest king distance" could never reach it. Suggested
addition to the procedure's opening: "The support mating square is the one
in the row of the cage lock square our queen occupies." This is editorial;
the model and the controller already use that row.

## Reproduce

```text
cargo build --release --bins
python3 -X utf8 review-process/review/kqk_half_document_model.py
python3 -X utf8 review-process/review/kqk_half_document_examples.py
```
