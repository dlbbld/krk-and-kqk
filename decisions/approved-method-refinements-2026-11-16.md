# Approved refinements to the three article methods

Development adoption, authorized by Daniel on 2026-11-16 after the item-by-item
discussion: “implement everything including the 2.3”. This is not publication
clearance or an independent instruction-first review.

## Adopted instructions

- All three methods: **Definitions** replaces **The words**; the opening
  paragraph defines **Note:** as explanation outside the instructions.
  Geometric references name Black's king. Phase entry, rule referrals,
  manoeuvres, single-move markers and the two distinct move-availability
  guarantees are stated explicitly. The continuation phrase is “the rule
  you are referred to”. Forward-only phases are an explanatory consequence.
- KRK half-board and Knight Follow: **king-free edge line**, including both
  corners. A king elsewhere on the other edge through a corner does not
  affect the chosen line. Both 1.2 titles are **Reach a king-free edge line**.
- Half-board: the king approach square has a two-step definition in each
  direction. Phase zero is **Stalemate prevention**; its second rook move is
  now the prescribed one-square wait of the quarter-board corner mating task,
  with the same “if that would leave the board” fallback. All three moves
  are unique. Rank/file selection is declarative when only one direction
  exists. 2.R1/2.F1 tighten the named rank/file cage as much as possible;
  2.R5/2.F5 test whether that cage still exists after the reply; 2.R7/2.F7
  are **Rook waiting move**.
- Quarter-board: **Connected** uses the already defined guarded square.
  **Bordering edge** is removed; 1.1/2.1 **Stalemate prevention** test corner
  and king opposition, and invoke the **corner mating task**. The plan's
  mating-move exception explicitly refers to phase five. Invalid-cage and
  shrink-target notes name their scope. Corner references name the quarter
  cage corner.
- Quarter-board 3.3 uses the approved order: king on rook's file; otherwise
  kings sharing a file; otherwise king on rook's rank; otherwise the remaining
  case. The old requirement to calculate continued distance one is replaced
  by the explicit moves. Phase-four targets are retained without recalculation.
  4.R1/4.F1 are **Approach or reach the final rook target**; 4.R3/4.F3 are
  **King backward step to force shrinking**; 4.R4/4.F4 are **Approach the final
  king target**. The last pair retains guarded-square, outside-cage selection
  by king distance. The proposed rank/file-only shortcut was rejected in
  discussion and is not implemented. Redundant one-file and edge-line wording
  is removed where approved.
- Knight Follow: the knight-on-the-queen's-square analogy defines knight
  distance. The invalid-cage note explicitly assumes Black to move. The
  finishing table is retained; both line-specific cage-lock definitions are
  written in full. **Final cage** follows its prerequisites in **Finishing
  squares and cages**. The support-square observation is a note; 3.6 is
  **King waiting move**.
- As the final playing edit, remove quarter-board **Build with the king**,
  formerly 2.3. Former 2.4 becomes **2.3 Step the rook off the shared line**.
  Its internal identifier remains B4. No extra condition or replacement
  playing rule was added. Historical evidence keeps its original numbering.

The two changes to permitted play are the half-board phase-zero wait and
removal of quarter-board king building. The four-case 3.3 has the same moves
as its previous geometric formulation. The axis-switch experiment keeps its
previous waiting choices and skips the existing mate-trap checks as before.
The three frozen queen methods are unchanged. Their glossary wording is
retained through explicit method-specific master definitions.

## Source and verification

The exact adopted runtime is committed at
`93b68a6af78a703922cb299795ef6e9df37afca4`, with runtime source identity
`37070183f472de43`. The source was committed before the measurements were
recorded. Checker and wording follow-ups are retained in subsequent commits;
the [evidence manifest](evidence/approved-method-refinements-2026-11-16/manifest.json)
identifies exact checker versions, LF SHA-256 hashes, receipts and commands.
Runtime identities, Git commits and raw-file hashes are separate identifiers.

| Method | Legal starts mating under all choices/replies | Maximum White moves | Mean longest line |
| --- | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 37 | 18.143610705 |
| KRK quarter-board | 175,168 / 175,168 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 / 144,508 | 32 | 14.725080964 |

The [half-board replay](evidence/approved-method-refinements-2026-11-16/half-replay.json)
independently replays every graph move and reply with python-chess and
recomputes the all-successor longest-line values. The same replay passed for
[quarter-board](evidence/approved-method-refinements-2026-11-16/quarter-replay.log)
and [Knight Follow](evidence/approved-method-refinements-2026-11-16/knight-replay.log).
The half-board maximum and mean are unchanged. Quarter-board's previous
mean was approximately 25.04; its maximum remains 36. Removal can lengthen
individual games and is not a per-position speed improvement.

The [quarter-board pairing](evidence/approved-method-refinements-2026-11-16/quarter-pairing.json)
agrees on every move, rule and continuation over **289,888 paired states**
and **3,410,808 transition checks**. Its retained distance-based 3.3 is an
independent equivalence oracle for the controller's four explicit cases.
The checker also verifies that phase-four targets stay fixed across every
continuing phase-four move and reply. From all **8,504** legal connected
phase-two entry boards, all permitted lines reach a valid quarter cage or
mate within **four White moves**, through 10,612 phase-two states.

The [Knight Follow pairing](evidence/approved-method-refinements-2026-11-16/knight-pairing.json)
has no discrepancy over **270,736 paired states**. An initial live-run model
check used an older default binary directory; that result is not retained
as current-build evidence. The runner now forwards its selected directory,
the checker rejects a mismatched runtime identity, and the retained rerun
uses `37070183f472de43`.

All three methods pass phase-exit, skipped-condition and both-turn board
history checks: no permitted path reaches a third occurrence of a board.
The history algorithm's 250 controls pass. Move-choice markers, finishing
tables and continuations pass, including rejection controls. All 56 legal
half-board phase-zero starts mate in exactly three prescribed rook moves.
All 41 illustrated games replay legally with correct rule labels, including
the replacement for the former king-building example. The frozen methods'
games retain their original source pins.

Rust tests and executable checks ran under Ubuntu/WSL, with separate
`target/wsl-tests` build artifacts. Windows security settings were unchanged;
this is not native-Windows executable validation. The paper, instruction-only
print PDF and three active illustrated companions are regenerated from their
sources. Practical usability remains untested, and qualifying independent
reviews of this revised candidate remain pending.
