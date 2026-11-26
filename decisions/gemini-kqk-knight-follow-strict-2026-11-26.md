# Gemini instruction-only review of KQK Knight Follow, 2026-11-26

Candidate commit `a9ccdb84779222d86f982b91f2cdb988f308e7df`

Candidate runtime source `c2ae5cb5aed561e8`

Gemini 4 Argon High (`gemini-4-argon-high`, explicit high effort) independently
derived the method from the written playing instructions. The exhaustive
blind measurement and the later paired comparison support the candidate.
No playing-rule defect was found within the stated starting domain.

## Initial review

The first stage received the packet's starting domain, definitions,
reading guidance and playing instructions, and the review request.
Python-chess 1.11.2 supplied ordinary chess mechanics. The fresh
Antigravity 1.5.18 profile and WSL workspace isolated the reviewer from
the author checkout, explanations, examples, measurements and earlier
reviews. The initial packet and profile contents were checked before
launch. The author materials and graph were supplied only in stage three,
after both blind stages were frozen in Git.

The initial snapshot at `f71689d52f1599da490687bcf2af834065c556ba` includes
the rule account, terms and inferences, independent selector, five
rule-labelled games, and an audit of player checks, calculations,
memory and plausible mistakes. The coordinator replayed each game
through checkmate. The session was resumed in its original isolated
context after one stalled request and a lengthy exploratory turn.

## Blind exhaustive measurement

| Measure | Result |
| --- | ---: |
| Legal White-to-move starts at half-move clock zero | 144,508 |
| Starts mating under every permitted White choice and legal Black reply | 144,508 |
| Maximum longest line in White moves | 31 |
| Sum of per-start longest lines | 2,078,428 |
| Mean per-start longest line | 14.382788496 |
| Reached White position and remembered-state combinations in Gemini's harness | 288,744 |

The method state graph was acyclic. There was no third occurrence on
either turn and no possible fifty-move draw from the stated zero clock.
The runs found no failed starts, instruction gaps, one-move claims
violated, early checkmates under a continuation rule, or phase exit
mismatches. The 31-move witness was replayed with the named rules and all
Black replies.

Gemini revised its measurement harness after a bounded witness export
raised a lookup error. The frozen full-run harness and selector are in
`95e2756d8f8e281cb1b2b0d7319209116497bd63`. The coordinator ran both
Gemini's revised harness and a separate graph check of the frozen
selector offline. Gemini's run passed nine synthetic controls. The
separate check audited phase exits after Black's replies and tested
both-turn repetition through distinct remembered states. The two blind
runs agreed on the permitted starting moves and longest lines at every
start. The blind assessment and its access addendum were frozen at
`106a59cb2036f8dca6a620d188385280d5d649ca`.

## Code-aware comparison

The walk matched all 144,508 legal roots and their longest lines,
299,216 paired White states, 685,360 post-White pairs (including
256 terminal choices), and 2,114,200 Black replies and paired successors.
It covered all 195,172 author states. There were zero mismatches.
The paired count retains Gemini's last-rule field for labels. Its blind
measurement merges states when they differ only in that field.

The coordinator's paired walker started at every legal position and
followed each shared move and reply into the paired successor. It used
each implementation's own remembered state. The author graph came from
the exact committed Rust candidate and its runtime header was checked.
Gemini audited the walker and the result in its code-aware assessment.

## Findings for the playing text

- **ZF-01. Phase two can finish construction.** Gemini verified a
  legitimate route from 2.2 straight to phase four when Black's reply
  establishes knight distance and a target cage is already present.
  Rules 2.1 and 2.2 also permit the direct skip in other legal lines.
- **ZF-02. Remember when the condition is evaluated.** The player checks
  after Black's reply in 1.2 and 2.2. In 3.4 the player checks for a
  target cage immediately after White's move, then remembers which
  rule to resume after Black's reply. The phrase “continue with”
  resumes a rule, while “proceed to” checks phase entry.
- **ZF-03. Clarify the 2.2 destination in an example if useful.** The
  literal reading permits a new square on the same adjacent line. For
  example, with White Ka1 and Qg1 against Black Kh8, 2.2 allows
  Qg5, Qg4, Qg3 and Qg2, all on the adjacent g-file.
- **ZF-04. The fixed support square can cost a move compared with a
  legal mate.** The first reading's proposed predecessor for one
  such case was invalid. The legal start White Kb6 and Qf7 against
  Black Kb8 reaches the intended board with `1. Qd7 Ka8` under 2.1.
  White can give mate with Qb7 under chess rules, while the method
  correctly requires Kc6 under 4.1. This illustrates the scope of the
  stated support-square procedure.
- **ZF-05. One-move claims depend on the reached state.** Gemini's
  exploratory illegal Black reply and artificial 3.1 continuations
  are preserved in the first-reading history. The full run checked
  the one-move claims on reachable states, including zero candidates
  where an explicit condition holds, and found no violation. The coordinator also checked the 3.1 corner
  geometry, the 4.1 detour geometry and 1.2 before any 1.3 choice.

The usability report treats load, likely mistakes and possible wording
improvements as predictions. The checked findings support continuing
with the candidate.

## Evidence

- [Packet manifest](evidence/gemini-kqk-knight-follow-strict-2026-11-26/manifest.json)
  and [isolation record](evidence/gemini-kqk-knight-follow-strict-2026-11-26/environment.json).
- [Frozen first reading](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage1/reading.md),
  [games](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage1/games.md)
  and [player-obligation audit](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage1/usability.md).
- [Blind assessment](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage2-result/measurement.md)
  and [full run](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage2-gemini-execution/summary.json).
- [Machine-readable comparison](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage3-execution/comparison-summary.json)
  and [Gemini's code-aware assessment](evidence/gemini-kqk-knight-follow-strict-2026-11-26/stage3-result/comparison.md).
