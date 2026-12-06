# The same general checks for all three methods, 2026-12-05

Measured commit: **`41da5faa7ba6106894582cd5a09fc06f26621175`** on `codex/post-0.8.0`. Runtime source
identity: **`443117dacc17f82e`**. Git commits, runtime digests and raw file
hashes are distinct identities.

## Decision

On 2026-12-05 Daniel decided that a general check which one method has, the
other methods have too. A survey after the
[half-board instruction-model pairing](krk-half-instruction-model-pairing-2026-12-05.md)
found four more checks that did not cover KRK half-board, KRK quarter-board
and KQK Knight Follow alike. Daniel chose to close all four.

## What changed

| Check | Before | Now |
| --- | --- | --- |
| Rule priority, [skipped_condition_check.py](../tools/checks/skipped_condition_check.py) | Half-board without 2.R5/2.F5 and phase zero; quarter-board without phase five and the rare corner start mate; Knight Follow complete | Scans factual conditions in the rule-order groups for all three methods. For half-board it evaluates 2.R5/2.F5 when 2.R6 or 2.R7 is played and checks 0.1 before 0.2. For quarter-board it checks 5.R1/5.F1 before 5.R2/5.F2 and distinguishes direct corner mates from three-move manoeuvres. The model pairings cover move availability. |
| Lean kernel replay of a longest game | Half-board (37) and Knight Follow (31) | Also quarter-board: [QuarterWitness.lean](../proof/QuarterWitness.lean) replays the 36-move game from Kb1/Rh8 against Ke3, ending with 36.Rf8# |
| Only an instruction that announces mate may mate | Own check for Knight Follow; for the rook methods only inside their pairings | [mating_rules_check.py](../tools/checks/mating_rules_check.py) for all three methods. It reads from each method document which rules and steps announce mate |
| Tests of the method-book checks | Half-board and Knight Follow | Also quarter-board: [test_krk_quarter_method_book.py](../tests/test_krk_quarter_method_book.py) |

No method document, controller or existing proof changed.

## Results

- **Live checks:** 24 of 24 pass on a clean checkout of the measured commit.
  The three new ones are `mating-rules-krk-half`,
  `mating-rules-krk-quarter` and `mating-rules-kqk-knight-follow`.
- **Rule priority:** no rule is passed over while its condition holds.
  Half-board: 254,960 decisions; the condition of 2.R5 and of 2.F5 was
  evaluated at 25,960 decisions each where a later rule was played, and was
  false every time. Quarter-board: 175,168 decisions; 96 starts of the rare
  corner start mate take the three-move manoeuvre and 336 the direct mate,
  each as the rook's line requires. Knight Follow: 195,148 decisions.
- **Mating rules:** half-board mates only under 0.1(3), 0.2(3), 2.R4, 2.F4,
  2.R5(2) and 2.F5(2); quarter-board only under the mating steps of the rare
  corner start mate, 5.R1, 5.F1, 5.R2(2) and 5.F2(2); Knight Follow only
  under 0.1, 1.2 and 4.1. Every instruction that announces mate without
  condition mates at every choice.
- **Lean:** a clean `lake build` with Lean 4.36.0 passes, 86 jobs.
  `quarter_board_attains_36` depends on `propext`, `Classical.choice`
  and `Quot.sound` only, so it uses no compiled evaluation. With the last
  move changed to f6f7 the kernel rejects the replay.
- **Tests:** all 180 Python tests pass. The 15 new ones are rejection
  controls: a mate under a rule that announces none, an announced mate with a
  reply, a label that is no rule of the document, a king approach played
  where the mate trap applies, 0.2 played with the kings on one file, a
  waiting move with Black's king in the corner, the wrong branch of the rare
  corner start mate, a changed and a removed quotation in the quarter-board
  book, and a program with another rule name against that book.

The receipts and logs are in
[the evidence folder](evidence/checks-for-all-three-methods-2026-12-05/).

Claude Code wrote these code-aware checks. Codex reran the priority and
mating checks, the quarter-board book tests and the Lean witness on
5 December. The [audit and candidate recheck](codex-verification-checker-audit-2026-12-06.md)
give the results and the standalone priority check's limits.

## Rule priority tightened, 6 December

[Codex's audit](codex-verification-checker-audit-2026-12-06.md#limits-found-in-the-priority-checker)
found that the rule-priority check alone accepted three kinds of faulty
input. Daniel had them closed before the release. The check now fails when:

- the first move of the quarter-board rare corner start mate is a direct
  mate with the wrong direction in its title: the text prescribes **Rank
  mate** when the kings share a file (A) and **File mate** when they share a
  rank (B);
- an earlier rule's condition cannot be evaluated;
- a label is neither a scanned rule nor one of the later steps of a
  manoeuvre, which the check lists by name and does not scan.

Move-availability conditions stay with the model pairings, as before.
Three new rejection tests feed each faulty input; the check before this
change accepted all three. On the three graph exports of the 5 December
verification, byte for byte the files Codex audited, the results are
unchanged: no skipped rule, no undefined condition, no unknown label, and
all 432 rare corner starts carry the prescribed branch and direction (96
preparations, 168 rank mates, 168 file mates). All 191 Python tests pass.
The [reports](evidence/checks-for-all-three-methods-2026-12-05/priority-tightened-2026-12-06/)
are in the evidence folder.

Codex audited `30fa41dc59a64652d5b91e974c4afe7762135c35` on 6 December
against runtime identity `443117dacc17f82e`. All 13 focused tests passed.
I reran the checker on the three retained graphs after verifying their
SHA-256 values. All three JSON reports matched the committed reports.
The previous checker accepted the swapped mate title under both calling
rules on all eight board symmetries. The revised checker accepted the
correct title and rejected the swapped one in every case. It also rejected
an undefined earlier condition and an invented step alongside a valid
continuation. The three audit findings are closed.

## Not examined

The Notes of the method documents make claims such as "2.3 is played at most
once". A keyword search found no check of such a claim for any method. This
was not looked into further.
