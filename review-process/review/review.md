# Review of the updated KRK half-board instructions

Reviewed commit: **9eaa18d** (instruction change `94d00eb`, entry convention
`09d899e`), on `kqk-half-and-quarter`. Runtime source identity
**85c2b8f9c8206ca2**, built natively on macOS. Production source unchanged.
Reviewer: Claude Code. Date: 2026-10-18.

I have seen the project code in earlier sessions, so this is not the isolated
instruction-only review that the publication gate requires. The model below
was written from the document in this session without reading `src/`.

## Verdict

The updated instructions are correct as written and match the controller
exactly. The two changes are the phase-entry convention and the explicit
FR5/FF5 king steps. From all **175,168** legal starts, under every permitted
White choice and every legal Black reply, the method mates within **47**
White moves. The mean of the per-start longest lines is **21.982188528**
(sum 3,850,576). There are no stalemates, no lost rooks, no positions where
the rules give no move and no rule whose prescribed move is illegal. No board
repeats on an actual line, on either side's turn.

Four checks agree:

- `krk_half_document_model.py`, written from "The words" and "Instructions"
  alone (core rules; FR0/FF0 excluded). It reaches 314,640 White-to-move
  states. Every one has a controller node at the same position with the
  identical set of (move, rule, next axis), and every one of the controller's
  241,840 nodes is matched. Root longest-line values agree at all 175,168
  starts. The model has fewer distinct memories than its states: it
  distinguishes "start", "resume at B1", "proceed to phase two" and "resume
  at FR3/FF3", whereas the controller stores only the axis.
- The model's hand-written chess mechanics match python-chess on all
  3,383,416 White moves from every legal start, with every Black reply and
  check status.
- `krk_half_document_examples.py`: all 34 core examples in the document give
  exactly the listed moves under the model.
- `tools/krk_validate.py --half --graph`: 175,168/175,168 roots mate, longest
  47; 400 longest-line games replay legally.

## K1 — Explicit king steps (FR5/FF5): correct and all three cases are used

Every reachable FR5 move follows the written order. Of 35,904 FR5 candidate
edges, 7,380 step along the target rank, 4,080 along the target file and
24,444 diagonally. FF5 is the transpose. The straight step along the target
file (FF5: along the rank), which Daniel accepted after Codex's K2, occurs
in 4,080 reachable FR5 moves. Without it the diagonal instruction would have
had no move there. The prescribed step is never illegal, never adjacent to
Black and never onto or across the rook's line. The removed outside-cage
clause is therefore not needed.

## K2 — Entry convention: consistent with every continuation

The new paragraph matches every reachable continuation, and no move changes:

- all 18,416 states resumed at B1 (after B2–B4) have no cage, so skipping the
  entry check there is harmless;
- all 52,112 states after B1 and Black's reply have a cage, so "proceed to
  phase two" always enters it;
- in all 2,280 states resumed at FR3/FF3 after a non-mating check, starting
  at FR1/FF1 would give the same move.

The convention settles the reading Grok questioned without adding a check.

## W1 — Wording: the king target square exists only next to the rook line

The definition says "a knight's move from the black king" on the rank next to
the rook's rank on our king's side. Such a square exists only when Black
stands on the rank immediately beyond the rook. The definition does not say
so. FR5 is never reached otherwise: across all reachable states the model
found no FR5/FF5 turn with Black further away, because FR1 or FR2 supplies a
move first. This adds no rule. It is the same point TASKS already records
for the KQK half-board. Options: begin the definition with "With Black on
the rank (file) next to the rook's", or state the fact in the FR5 explanation.

## W2 — Wording: "both differences" has lost its antecedent

The diagonal bullet reads "take a diagonal step that reduces both
differences". The glossary paragraph that introduced the differences has been
removed. Suggested equivalent: "Otherwise, take a diagonal step towards the
target, reducing both its file and rank difference." This is editorial and
changes no move.

## W3 — Minor consistency

FR2/FR3 say "farther from the black king" while FR6/FF6 say "furthest from
the black king"; both mean the same edge. Already tracked and not repeated
here: FF2's "(never increases distance to mate)", the definition of
"tighten", and B1's "which of the two is free".

## Scope notes

- The KQK half-board document still uses a shared "Moving our king towards a
  square" glossary paragraph. It is unchanged and outside this request.
- The earlier Gemini and Grok readings concern the previous text. As TASKS
  says, a fresh instruction-only reading of this text needs a new packet.

## Reproduce

```text
cargo build --release --bins
python3 -X utf8 review-process/review/krk_half_document_model.py [--mechanics]
python3 -X utf8 review-process/review/krk_half_document_examples.py
python3 -X utf8 tools/krk_validate.py --half --graph
```

The model runs `krk_daniel --half graph` itself unless given a saved TSV. It
takes about four minutes, most of it for the actual-line repetition check;
`--mechanics` adds the python-chess comparison.
