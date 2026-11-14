# Quick review of the three article methods

Reviewed commit `8fc10c8` on `codex/krk-half-magic`.
Runtime source identity `ec2f249b4d53e004` from a fresh WSL build.

Scope covers the November 13–14 instruction and companion changes for KRK
half-board, KRK quarter-board and KQK Knight Follow. This is a code-aware
spot review. The findings below ask for editorial or example changes.

## Fix first

**Q1 · KRK quarter-board 3.2 — distinguish the pending move from the
direction.** The explanation says “nothing has to be remembered across
Black's reply.” Only the direction of the rook step is read from the board.
The player still has to remember that step 2 of 3.2 is pending. Game 1's
`3.Kb3 Kd2 4.Rc4` already demonstrates that obligation. Make the distinction
in the explanation and on the first king-step card, where the reader is
learning what to retain. [Instructions](../../docs/methods/krk-quarter-board-method.md#phase-three-reduce-the-quarter-cage-to-one-line-1) · [Companion](../../docs/methods/illustrated/krk-quarter-board.md#game-1-move-3-kb3)

**N1 · Knight Follow — qualify “a final cage already present.”** The phase-two
explanation leaves the timing implicit, and the companion overview makes the
king walk sound automatic whenever the queen is on a lock square. From White
Kb6/Qd7 against Black Ka8, the board already contains the final cage, yet
phase two applies first and the controller gives `1.Qb7#` under 2.1. State
that the final cage skips phase three *after phase two has been played or
skipped*, and show this immediate mate as a short companion entry. This
teaches a phase priority missing from the walkthroughs. [Instructions](../../docs/methods/kqk-knight-follow-method.md#phase-two-shrink-the-quarter-cage-as-much-as-possible-1) · [Companion overview](../../docs/methods/illustrated/kqk-knight-follow.md#see-the-plan)

**H1 · KRK half-board — illustrate the phase-zero priority over an existing
half cage.** Both new trap diagrams start with both kings on the same side
of the rook's boundary, so neither illustrates the consequential November
12 expansion. Add or replace the rank case with White Kc1/Rb2 against Black
Ka1. A file cage already exists, but 0.1 comes first. The current controller
plays `1.Rb3 Ka2 2.Rh3 Ka1 3.Ra3#`; `Rb3` is its sole initial candidate.
Label the starting file cage and explain why phase two waits out the whole
game. [Phase zero](../../docs/methods/krk-half-board-method.md#phase-zero-stalemate-trap) · [Companion entry cases](../../docs/methods/illustrated/krk-half-board.md#short-entry-cases)

## Small follow-ups

- **Q2 · KRK quarter-board.** The phase-one explanation says either piece
  may move in the 1.1 mating task. Both versions prescribe rook moves
  throughout. Change this to “the rook performs the mating task.”
  [Phase-one explanation](../../docs/methods/krk-quarter-board-method.md#phase-one-connect-king-and-rook-1)
- **H2 · KRK half-board.** The explanation still says the mate-trap
  integration “is being checked” and cites only the earlier experiment.
  Point that paragraph to the November 12 phase-zero measurement already
  reported lower in the same document. Keep the 0.6.0 and experiment
  comparisons as dated history.
  [Explanation](../../docs/methods/krk-half-board-method.md#shrinking-and-mating) · [Measurement](../../decisions/krk-half-phase-zero-2026-11-12.md)
- **C1 · All three companions.** The repeated generated “Resume according
  to the selected rule's continuation” gives no navigation help. Keep the
  Black reply and use explicit continuation text on the few cards where it
  matters, such as after the first move of 3.2, either reply to Check with
  mate trap, and a Knight Follow move that establishes the final cage.
  Put those notes in the annotated PGNs and regenerate Markdown and PDF
  together. Several captions already give the correct instruction, so
  simply omit the generic sentence there. [Guide builder](../../tools/build_illustrated_guides.py#L467)

## Checks

The 62 focused Rust tests passed in WSL. The existing all-companion replay
passed 28 games and 198 White choices, including the three reviewed guides,
with its false-label control rejected. Current controller graph exports
report 175,168/175,168 winning starts and a 37-move maximum for half-board,
175,168/175,168 and 36 for quarter-board, and 144,508/144,508 and 32 for
Knight Follow. The review checked selected captions and prose against concrete
boards and the controller. It did not repeat an exhaustive instruction
derivation, review PDF layout, or test practical usability.
