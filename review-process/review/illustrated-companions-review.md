# Review: the three illustrated companions — 2026-10-30

Reviewed commit: `95ee73d0a3ad6d0975e5663ce31f36ac55b8caaf` (companions from
`973f60e`). Runtime source identity: `3fa5bf58e15d524e`.
Claude Code, code-aware development review. Not an independent
instruction-first review and not evidence of practical usability.

Reviewed: [KRK half-board](../../output/pdf/krk-half-board-illustrated.pdf)
(9 pages), [KRK quarter-board](../../output/pdf/krk-quarter-board-illustrated.pdf)
(13 pages) and [KQK Knight Push](../../output/pdf/kqk-knight-push-illustrated.pdf)
(9 pages), with their Markdown versions and PGNs.

## Verdict

The companions are correct. Every illustrated move is permitted, carries
the rule the method applies, and the games end in mate as captioned. The
captions explain the reason for each move accurately, the diagrams show
the right position before White's decision, and no caption adds a playing
rule. Three wording points below are optional improvements.

## What was checked

- **Automated:** Codex's companion checker passes (13 games, 114 White
  choices and rule labels match the current controllers, false-label
  control rejected); all 59 example games replay through the current
  graphs; the rule-numbering check confirms a label-only change; the
  document gates pass.
- **Every page by eye:** each diagram against its move and caption, the
  White and Black arrows, the cage shading, the overview checkpoints, the
  entry cases and the rule maps.
- **Independent recomputation by hand:** for each decision, why earlier
  rules supply no move and the chosen rule does. Examples: the half-board
  game 1 opening (our king c4 blocks Rc3), 2.R2's attacked tightening
  square, Knight Push's interior-queen opening (Qc3 blocked, Qf3 unguarded),
  its 3.R3/3.F3 corner changes, quarter-board 3.3 when Black attacks the
  shrink target, and 4.R4/4.F4 with the kings in opposition.
- **Target rings recomputed from the definitions:** all eight half-board
  king approach squares, the Knight Push waiting move targets (a4, d5, d1,
  e4) and support squares (b6, f2), and the quarter-board final targets
  (f2/g3, b6/c7).
- **Counts in captions:** quarter-board 3.1 "from 20 to 15 squares" (5×4 to
  5×3, and 4×5 to 3×5).

## Findings

### IC1 — Optional: "fence" is not a method term (half-board)

The half-board companion calls the rook's line a "fence" ("Build a fence",
"Move along the fence", "Move the fence towards Black"). The method text
never uses the word; it says rook half cage and the rook's rank or file.
The companion introduces it informally on page 1, so it is understandable,
but a reader moving to the exact instructions meets different words. Either
define it once ("the rook's line, which bounds the rook half cage") or use
the method's terms.

### IC2 — Optional: 4.R4/4.F4 captions say "perpendicular line" (quarter-board)

Game 1 move 12 and game 2 move 10 say "Step our king onto the rook's
perpendicular line". Rule 4.R4 says "move our king onto the rook's file"
(4.F4: "onto the rook's rank"). The caption's phrase is correct but
indirect; quoting the rule's file/rank wording would be clearer.

### IC3 — Optional: half-board overview caption tense

The first overview picture shows the position after Black's reply, but its
caption says "Choose rank play after Black replies." "Rank play is chosen
now" or "Black has replied; choose rank play" matches the picture.

### Outside the companions: stray bullets in the half-board method

In `docs/methods/krk-half-board-method.md`, rules 2.R1, 2.R5, 2.F1 and 2.F5
wrap so a line begins `  - Then after any Black move ...`. Markdown renders
it as a nested bullet, so on GitHub the rule's continuation appears as a
separate sub-item. Rejoining the line, as in the other rules, fixes the
display without changing the wording. Not changed here: it is method text.

## Not covered

Practical usability by chess players is untested; these are development
companions, as each page footer says. The games use selected permitted
choices and replies; they are not longest defences.
