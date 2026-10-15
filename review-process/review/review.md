# Review of the KQK half-board method with the local corner finish

Reviewed commit: **7a85d78** on `kqk-half-and-quarter`.
Runtime source identity: **728a1a4437cf3515**, rebuilt natively on macOS.
Reviewer: Claude Code. Date: 2026-10-15.
Scope: `docs/methods/kqk-half-board-method.md` and `src/kqk/half.rs` as of
`c7b50e6`/`18d3a65`: phase zero Z1–Z6, B1's corner exclusion and phase-zero
exit, B2's explicit exit, the FR1/FF1 corner exclusion and the FR4/FF4
diagonal check. The records checked are `kqk-half-local-corner-finish.md` and
`kqk-half-corner-condition.md`.

I have seen the project's code, so this is not the isolated instruction-only
review that the publication gate requires.

## Verdict

The playing rules are sound and faithfully implemented. A model written from
the document alone agrees with the controller on every rule, move set and
continuation, in every one of the 202,964 controller states. It applies **no**
stalemate filter, yet it finds no stalemate, no lost queen, no failed Z6 and no
position where the text leaves the move undetermined. Every start mates, with
the recorded bounds.

Four findings remain. All concern explanations, examples and names, not the
rules.

| | finding | severity |
| --- | --- | --- |
| K1 | the explanation's Ka1/Qd7 v Ka8 corner finish never occurs in play | P3 |
| K2 | the Ka1/Qb6 v Ka8 FR2 example is a phase-zero position at startup | P3 |
| K3 | the corner table's "King target" collides with phase three's "King target square" | P3 |
| K4 | development history and the open H2/H3 points remain in the learner text | P3 |

## What was run

- `kqk_half_review_check.py`, in this folder, implements Z1–Z6, B1–B3, S1–S3
  and FR1–FR6/FF1–FF6 from the document text alone.
  - It imports no repository code and parses the corner-finish table from the
    document's markdown.
  - Its move generator matched python-chess on all 144,508 legal starts in the
    previous round: every White move, every Black reply, and every stalemate
    and mate flag.
  - It flags gaps instead of filling them. Among them: Z2's finishing post when
    the queen is not at knight distance, Z3–Z4 moves that are illegal or not
    diagonal, Z5 with no available square, and Z6 without mate.
  - LF SHA-256: `67c2c34999abe337d419062124f66b1c8520e9ac60f2b1a325d8d3c1ba33ad2e`.
- `cargo build --release --bins`; `kqk_daniel --half build-id` reports
  `728a1a4437cf3515`. The graph export has 202,964 states.
- The repository's 71 Rust tests and 61 Python tests pass.
  `explicit_continuations_check.py` passes for all four methods, and the
  document gate passes.

```
python3 review-process/review/kqk_half_review_check.py docs/methods/kqk-half-board-method.md GRAPH.tsv --json OUT.json
```

Here GRAPH.tsv is `kqk_daniel --half graph` output. A run takes about 40
seconds.

## Verified

| check | result |
| --- | ---: |
| Controller states compared | 202,964 |
| States whose rule or move set differs | **0** |
| Continuation edges differing | **0** |
| Starts mating, document model | 144,508 / 144,508 |
| Longest line / mean of per-start longest lines | 47 / 19.26395770 |
| Starts whose longest line differs from the controller's | **0** |
| Gaps, stalemates, captures, Z6 without mate | **0** |
| Phase-zero starts: Z1 / Z2 / Z3, longest line | 376 in 1 / 448 in 9 / 8 in 4 |

The model has 246,212 states. It keeps B1's and B2's pending continuations as
separate memories, which the controller resolves on the next turn. The
difference is one of representation: move sets, continuations and per-start
values agree everywhere.

Further checks:

- **Z1.** Every one of the 376 opposition starts has a mate, so Z2 is never
  reached without the queen at knight distance. Z4 has no condition of its own.
  It is reached only through Z3's continuation, because Z1–Z3 always supply a
  move on entry.
- **Blocked shift.** From Kd7/Qc7 v Ka8 there are exactly three lines, and each
  is Qc6+, Qb5, Kc7, Qb7 mate, as the explanation says.
- **Other examples.** Kd8/Qc6 v Kb8 gives FF4 Qb5+. Ka3/Qc2 v Ka1 gives four
  Z1 mates, including Qc1. Ka1/Qc5 v Ka8 gives FR1 Qe7. Kc4/Qg4 v Ka4 gives
  seven B2 choices, including Qh4.
- **Earlier findings.** H2 still holds: FR5/FF5 are reached only where the king
  target square exists. Every rule is used.

## K1 — P3: the explanation's corner finish starts from a position play never reaches

Location: phase-zero explanation, "With Ka1/Qd7 against Ka8, the king goes to
b6 and the queen mates on b7."

After Z2's Qd7 against a8, Black must reply Kb8. So Ka1/Qd7 v Ka8 never occurs
inside phase zero. Taken as written, as a start or in ordinary play, the method
plays FR5 Kb2 there, not the corner finish. The example section already gives
the right line: "With White Ka1/Qc7 against Ka8 at startup, Z2 supplies Qd7".

Suggested fix: "From Ka1/Qc7 against Ka8, Z2 plays Qd7; our king then walks to
b6 and the queen mates on b7." Or delete the sentence, since the example
section already has this line.

## K2 — P3: the FR2 example needs its context

Location: examples, phase three, "With White Ka1/Qb6 against Ka8, the only
unattacked tightening Qc7 leaves the forbidden corner pattern. FR2 supplies
Qh6."

The queen on b6 is at knight distance from the cornered king, so as a start
this is phase zero: Z2 plays Qb5. The FR2 reading is correct only during rank
play, and that position is reachable: Ka1/Qa5 v Kb8, FR1 Qb6+, then Ka8. The
neighbouring examples say "at startup" when they mean it; this one does not say
that it means the middle of play.

Suggested fix: "During rank play, after Ka1/Qa5 against Kb8, FR1 Qb6+ and Ka8,
the only unattacked tightening Qc7 …".

## K3 — P3: two different "king targets"

The corner table heads its columns "Queen post" and "King target". The rules
call the same squares "finishing post" (Z2, Z4) and "finishing target" (Z5).
Meanwhile "King target square" is a separate definition used by FR5/FF5 in
phase three. A reader who meets "King target" in the table can easily take it
for the phase-three term.

Suggested fix: head the columns "Finishing post", "Finishing target" and
"Mating square", matching the rules. Also replace "The two queen posts for a
corner are called the **other post** of each other" with "Each corner has two
finishing posts; Z4 moves the queen from one side to the **other post**".

## K4 — P3: carried-over wording points

- H2 from the previous round is still open in TASKS.md and still accurate: the
  king target square is defined only when Black is next to the queen's line.
- H3 is now partly resolved. "King distance" is used by Z5, and TASKS.md
  already reflects that. "Final cage" is still only in a heading, and "queen
  boundary" is still undefined.
- The phase-three explanation still carries development history: "FR3 and FF3
  have been removed; the remaining rule numbers are preserved", the
  globally-filtered baseline, and the FR3-retained implementation. This
  belongs in the decision records before the text goes to readers.

## Not covered

- Human playability, and the instruction-only reviews by two other independent
  AIs that the publication gate requires.
- Codex's model `tools/checks/kqk_half_corner_model.py`, which this review
  deliberately did not read or use.
- Native Windows execution.
