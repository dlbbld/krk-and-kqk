# Review of the KQK half-board method

Reviewed commit: **2b5f1ac** on `kqk-half-and-quarter`.
Runtime source identity: **0fa00e1aa6006342**, rebuilt from that commit.
Reviewer: Claude Code. Date: 2026-10-14.
Scope: `docs/methods/kqk-half-board-method.md` and `src/kqk/half.rs` as of
`3a1694d`/`2a138cf`, with the records `kqk-half-implementation.md`,
`kqk-half-remove-evade.md` and `kqk-half-no-stalemate.md`. The later commits
`d2fddd3` to `35201be` do not touch the half-board document or controller.
H4 is written for the task that `35201be` adds.

This replaces the previous review of the shared-checker handoff. Codex's reply to
its follow-up (`16d57e0`) was not re-verified in this round. Its lasting content
is in `decisions/historical-checker-scope-2026-10-14.md`.

This review is development evidence. It does not satisfy the publication gate's
requirement of two other independent AIs and recorded human practice.

## Verdict

The written method works. A model written from the instruction document alone
gives every legal start a mate under every permitted choice and Black reply. Its
longest lines are the recorded ones. It agrees with the Rust controller on the
rule and full move set in every one of the 194,492 exported states. Every
figure in the three records reproduces, including the graph payload hash.

One rule-level divergence remains between the text and the implementation (H1).
It changes no measured figure. Two wording points (H2, H3) and one measurement
for Daniel's new stalemate task (H4) follow.

| | finding | severity |
| --- | --- | --- |
| H1 | B2's "continue with B1" disagrees with the controller in 256 reachable states | P2 |
| H2 | the king target square is defined only when Black is next to the queen's line, without saying so | P3 |
| H3 | unused or undefined vocabulary in The words | P3 |
| H4 | every stalemate the rules would offer is one shape: queen a knight's move from Black in a corner | info |

## What was run

- `cargo build --release --bins` natively on macOS (rustc 1.97.1).
  `kqk_daniel --half build-id` reports `0fa00e1aa6006342`. `audit` reports
  144,508/144,508 mating starts, 194,492 states, maximum 47 and mean
  19.301491959. The `graph` payload, excluding its source line, hashes to
  `113c6a4f…f81070`. This is exactly the value recorded in
  `kqk-half-remove-evade-results.json` from the WSL build.
- `kqk_half_document_check.py` in this folder implements B1–B3, S1–S3 and
  FR1–FR6/FF1–FF6 from the document text alone. It imports no repository code
  and uses its own move generator. It flags a gap wherever the text does not
  determine a move, rather than filling the gap. Before use, the move generator
  was compared with python-chess 1.11.1 over all 144,508 legal starts. All
  3,992,456 White moves, all 16,223,024 Black replies and every stalemate and
  mate flag agree.
- `kqk_half_stalemate_scope.py` in this folder classifies where the global
  stalemate condition changes a move set, and the shape of every move it
  removes (H4).
- 67 Rust tests pass. `tools/doc_gates.py` passes. The Python test suite was not
  rerun.

LF SHA-256 values: `kqk_half_document_check.py` `56d7f2fe…373678`,
`kqk_half_stalemate_scope.py` `7186b39c…70a9f1`.

## Verified

| check | result |
| --- | ---: |
| Rust states compared with the document model | 194,492 |
| Distinct White choices in the Rust graph (move and rule) | 357,456 |
| States whose rule or move set differs | **0** |
| Continuations differing (next phase or axis) | 256, all H1 |
| Starts mating, document model, either reading of H1 | 144,508 / 144,508 |
| Longest line, document model | 47 |
| Mean of per-start longest lines | 19.30149195892269 |
| Starts whose longest line differs from Rust's | **0** |
| States where the text supplies no move | **0** |
| Phase-one White moves, at most | 3 |

The document model has 193,916 states against Rust's 194,492. This is a
representation difference, not a semantic one. A start with exactly one cage is
remembered as "selection pending" in the model and as the chosen axis in Rust.
Per-start values and move sets agree everywhere.

Further checks:

- Every gap the model could raise is absent from all reachable states. When
  FR5/FF5 is reached, the king target square exists. A held axis always keeps
  its cage. Phase two never starts without a cage.
- The rule-use table in `kqk-half-remove-evade.md`, counted from the graph,
  matches entry by entry: B1 73,612; B2 176; B3 272; FR1/FF1 36,420;
  FR2/FF2 1,224; FR4/FF4 988; FR5/FF5 25,036; FR6/FF6 1,196. The S1/S2/S3
  initial counts of 30,576, 30,576 and 9,296, and the 74,060 phase-one starts,
  also match.
- Every example in the document gives the stated moves. Qh4 is one of seven B2
  choices from Kc4/Qg4 v Ka4. Both replies Ka3 and Ka5 leave only B3's Qh1 or
  Qh8. The remaining examples give Qe7 (FR1), Qh6 (FR2), Qh7 (FR6) and Qc1 mate
  (FR4). Qc7 and Kb2 do stalemate where the text says they would.
- In the reachable graph, "try the next rule" is used only in three ways: B1
  gives way to B2 or B3, FR1/FF1 gives way to FR2/FF2, and FR5/FF5 gives way to
  FR6/FF6 (188 states per axis). The moves of FR2, FR4 and FR6 are always legal
  and never stalemate once their condition holds.

## H1 — P2: B2's continuation and the phase-one result

Location: `docs/methods/kqk-half-board-method.md`, B2. `src/kqk/half.rs`,
`allowed_moves`.

B2 says: "Then after any Black move, continue with B1." The document has no
general step that checks the phase result before the next rule. The cage-knight
document has one; this document does not. So by the text, B1 applies even when
Black's reply has created a cage. The controller instead checks for a cage on
every turn. If one exists, it plays phase three directly.

This case does arise. A B2 move never forms a cage itself, because it would
then have been a B1 candidate. But Black's reply can put the kings on opposite
sides of the queen's other line. That happens in 256 reachable states. One
example:

> White Kb1/Qd7, Black Kc3. B2: **Qh3**. Black: **Kb4**. Now rank 3 separates
> the kings.
> The text says B1, whose smallest rank cage keeps the queen on rank 3:
> Qd3, Qe3, Qf3 or Qg3, a sideways tempo.
> The controller plays FR5 **Kc2**.

Under the literal reading, every start still mates. Each start's longest line is
identical to Rust's, with maximum 47 and the same mean. So no recorded figure
changes. Still, the instructions and the measured implementation choose
different moves, and the implementation supplies a check that the text does not
contain. PROJECT_DNA asked for "the handling of existing cages explicitly".

B3 cannot produce this case. A queen in a corner stands on two edge lines, and
an edge line cannot separate the kings.

Requested correction: change B2's continuation to
"- Then after any Black move, proceed to phase two if there is a cage;
otherwise continue with B1."
Keeping the branch inside the continuation follows the KQK convention in
PROJECT_DNA. The alternative is to adopt the literal reading in the controller.
That costs a wasted queen move and gains nothing measured.

## H2 — P3: the king target square presupposes Black next to the queen

Location: The words, "King target square".

"On the rank next to the queen on our king's side, a knight's move from Black"
exists only if Black stands on the line next to the queen's line on the other
side. When Black is further away, there is no knight's move between them. Rust
computes a square in every case. The text defines none.

The model never meets this case. In all 194,492 states, FR5/FF5 is reached only
with Black next to the queen's line, because FR1/FF1 or FR2/FF2 supply a move
otherwise. So nothing is unsound. But a reader who checks the definition early
finds a square that may not exist.

Suggested fix: add one sentence to the phase-three explanation saying that FR5
and FF5 are reached only when Black stands next to the queen's line. Or begin
the definition with "With Black on the line next to the queen, …".

## H3 — P3: vocabulary

- **King distance** is defined but never used.
- **Final cage** is used only in phase three's heading. The phase result is
  "mate".
- "Remain on our king's side of the chosen **queen boundary**" uses a term that
  is never defined. The clause is also redundant: the target is on our king's
  side, so a step towards it never crosses.

These are candidates for the open vocabulary review. They are not errors in
play.

## H4 — measurement: the stalemates the global condition removes

This is input for the task Daniel added in `35201be`: replace the global
stalemate prohibition with concrete guidance. It is not a proposed rule.

Without the global condition, the current rules would offer 3,832 stalemating
moves across the graph: B1 1,016, FR1/FF1 1,220 each, FR5/FF5 188 each.
**Every one of them has the same shape.** Black's king is in a corner, and the
queen stands a knight's move from it. For Ka8 that means Qb6 or Qc7, which
stalemate on their own without help from our king. In B1 and FR1/FF1 the queen
moves to that square. In FR5/FF5 the queen is already there and the king step
would pass the move to Black. No other stalemate pattern arises anywhere in the
reachable graph.

So the guidance needs to cover one picture with two cases, at least for the
current rules:

- never move the queen to a knight's move from Black's king in a corner;
- if the queen already stands there, FR5/FF5 must not play a king move.

FR6/FF6 is what currently replaces that king move. Any replacement wording must
still be verified under every choice and reply, because removing a candidate
can move play to a different rule. The table below shows where that happens
today.

States where the condition changes the outcome, per axis where applicable:

| without the condition | with it | states | example |
| --- | --- | ---: | --- |
| B1 | B1, fewer choices | 992 | Ka1/Qc1 v Ka8 |
| B1 | B2 | 8 | Kc1/Qd1 v Ka1 |
| B1 | B3 | 16 | Kc1/Qh3 v Ka1 |
| FR1 | FR1, fewer choices | 596 | Ka1/Qa2 v Kh8 |
| FR1 | FR2 | 144 | Ka1/Qb6 v Ka8 |
| FR5 | FR6 | 68 | Ka1/Qc7 v Ka8 |
| both axes open | changed on one or both | 800 | Ka1/Qf7 v Kh8 |

This holds for the current rules and their reachable graph only. A rule change
must be measured again.

## Follow-up — H1 in the rook methods

Daniel asked whether the KRK quarter-board method already has H1's problem.
Measured on the same build, `0fa00e1aa6006342`, from each method's exported
graph, by the rules that play at the state after each preparation move and
Black's reply:

| method | rule | edges | next state |
| --- | --- | ---: | --- |
| KRK half-board | B2 | 36,648 | B1 or B3: never a cage |
| KRK half-board | B3 | 19,312 | B1 or B3: never a cage |
| KRK quarter-board | C4 | 1,806,848 | C1, C2 or C3: never connected |
| KRK quarter-board | B4 | 3,400 | B1/B2 3,080; **R1 320**, a cage in 160 distinct states |

- **KRK quarter-board: the case arises, but the text covers it today.**
  After B4 and Black's reply, Black's move can complete the cage, and B4 says
  "continue with B1". Example: Kb1/Ra1 v Kd2, B4 **Ra2**, Black **Kc3**.
  The general sentence "After Black's reply, proceed to the next phase if the
  current phase's Result is reached" sends play to phase three. The controller
  plays R1, as that sentence directs. The open TASKS item plans to remove this
  general check and make every exit explicit, but it names only
  FR1/FR2/FF1/FF2. **B4 must be added to that list.** Its continuation would
  then read like H1's fix: "proceed to phase three if there is a cage;
  otherwise continue with B1". C4 never reaches its result after Black's
  reply, so its continuation is correct as written.
- **KRK half-board: same wording as the queen draft, but the case never
  arises.** There is no general Result check, and B2/B3 say "continue with
  B1", but in the rook graph no Black reply after B2 or B3 creates a cage. The
  text is correct as written. It relies on a measured fact that it does not
  state.
- **KQK half-board** inherited the rook's B2 wording. With the queen the case
  does arise (H1, 256 states). For example, the B2 move Qd7–h3 is diagonal,
  which a rook cannot play. I have not checked whether every case comes from a
  diagonal move.

If H1's fix is adopted in the queen draft, giving the rook half-board's B2 the
same wording would keep the two documents parallel at no cost. Its graph would
be unchanged.

## Status after Daniel's decision of 2026-10-15

H1 is applied in `0c41f5b`, together with the same fix in the cage-knight C2
(256 edges) and in the quarter-board B4, FR2 and FF2. The quarter-board's
general phase-Result paragraph is deleted. See
`decisions/explicit-continuations.md`. H2–H4 remain open.

## Not covered

- Human playability and independent interpretation by other AIs, which the
  publication gate requires.
- The Python test suite and the WSL-specific reproduction commands in the
  records.
- Codex's reply `16d57e0` to the previous round.

Reproduce:

```
cargo build --release --bins
./target/release/kqk_daniel --half graph > target/review/kqk-half-graph.tsv
python3 review-process/review/kqk_half_document_check.py target/review/kqk-half-graph.tsv --json target/review/kqk-half-document-check.json
cd review-process/review && python3 kqk_half_stalemate_scope.py ../../target/review/kqk-half-graph.tsv
```

Each Python step takes about five minutes on one core.
