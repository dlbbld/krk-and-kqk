# Rule numbering

Adopted on 2026-10-30 for all six methods. A rule number identifies its phase,
then its position within that phase: **1.2** means phase one, rule two.
**R** and **F** identify rank/file branches: **3.R1**, **3.F1**.

KRK half-board **2.R0** and **2.F0** were the optional rank/file switches.
They were dropped from the instructions on 2026-11-12 and now label only the
experimental switching variant of the controller. KRK half-board **0.1** and
**0.2** are the rules of phase zero, stalemate prevention with the kings sharing
a file or a rank (order revised on 2026-11-16; split on 2026-11-14; named Stalemate prevention on 2026-11-16); phase zero replaced **1.0** on 2026-11-12.
Since 2026-11-29 the phase is named **rare corner start** and the rules are
**0.1 Kings sharing a file** and **0.2 Kings sharing a rank**; the step names
and numbers are unchanged.

KRK quarter-board **3.2(2)** means **rule 3.2, step 2**, the committed rook
continuation. It is not a new independently selected rule.

Since 2026-11-17 each manoeuvre step of KRK quarter-board and KRK half-board
begins with a bold name in the instructions, and the program prints that name
after the step number. The moves of the quarter-board corner mating task are
**1.1(1)**-**1.1(3)** and **2.1(1)**-**2.1(3)**, after the rule that started
the task: **Prepare rook waiting move**, **Rook waiting move**, then **Rank mate** or
**File mate**. The task's single mating move is step 1 of its own list,
**1.1(1) Rank mate** or **1.1(1) File mate**. Rules 1.1 and 2.1 label no move
themselves. Until then the program labelled the first move **1.1** or **2.1
Stalemate prevention** and the later moves **Quick mating task**; checkers
written before keep **C1**, **B1** and **Quick** as internal identifiers.
Since 2026-11-29 rules 1.1 and 2.1 are named **Rare corner start** and the
task is the **rare corner start mate**; the step labels are unchanged.

Quarter-board **3.2**, **5.R2** and **5.F2** retain the existing shorthand
number for their first move. Their move labels now name step 1: **King to
shrink target**, **Rook waiting move** and **Rook waiting move**, respectively.
The parent rule headings remain **Shrink with king and rook** and **Wait and
mate**. The second moves retain **3.2(2)**, **5.R2(2)** and **5.F2(2)**.

Descriptive rule titles, phase numbers, move choices, order, continuations and
method memory are unchanged. Shared numbers in different methods do not imply
identical instructions. Always give the method when a cross-method reference
could be ambiguous.

The six instruction documents, current example annotations, illustrated
companions and CLI output use the numeric scheme. Stable Rust enum variants
and independent checker-model identifiers retain their former names internally.
Checker input adapters translate the public numbers explicitly by method.

Historical decisions, frozen review inputs, evidence, source pins and game
filenames retain their original labels and identities. The table below translates
those references. Original PGN source headers remain provenance for the games;
renumbering does not turn them into fresh exhaustive measurements. The focused
checker verifies that the current source differs from that committed provenance
only in the declared label/help strings before replaying the illustrated games.

## Label lookup

### krk-half

| Former identifier | Current number |
| --- | --- |
| B1 | 1.1 |
| B2 | 1.2 |
| B3 | 1.3 |
| B4 | 1.4 |
| FR0 | 2.R0 |
| FR1 | 2.R1 |
| FR2 | 2.R2 |
| FR3 | 2.R3 |
| FR4 | 2.R4 |
| FR5 | 2.R6 |
| FR6 | 2.R7 |
| FF0 | 2.F0 |
| FF1 | 2.F1 |
| FF2 | 2.F2 |
| FF3 | 2.F3 |
| FF4 | 2.F4 |
| FF5 | 2.F6 |
| FF6 | 2.F7 |

The 2026-11-01 edge-push integration inserts 2.R5/2.F5 before king
approach and wait. Their rule has model identifier FR7/FF7. Since 2026-11-14
the check is the rule's own move, labelled 2.R5 / 2.F5 (FR7 / FF7 in checkers,
PushR / PushF in Rust), and the two moves of its manoeuvre are 2.R5(1), 2.R5(2)
/ 2.F5(1), 2.F5(2) (FR7.2, FR7.3 / FF7.2, FF7.3; WaitR, MateR / WaitF, MateF).
Until then the three moves were steps 2.R5(1)–2.R5(3) / 2.F5(1)–2.F5(3)
(FR7.1–FR7.3 / FF7.1–FF7.3). Historical evidence retains its old labels.
On 2026-11-12 the rule title changed from Mate trap check to **Check with mate
trap**; the numbers are unchanged. Since 2026-11-30 the two moves stand in
their own section of the instructions, the **trap mate**, after phase two. The
program still labels them 2.R5(1), 2.R5(2) / 2.F5(1), 2.F5(2), after the rule
that leads to them, as it labels the moves of the quarter-board rare corner
start mate after 1.1 or 2.1.

The 2026-11-12 phase zero removes B0, formerly **1.0**. Since 2026-11-14 it has
two rules, each a three-move manoeuvre. On 2026-11-16 Daniel put the file case
first: **0.1** with the kings sharing a file (model identifier Z2, moves
Z2.1-Z2.3, TrapStepF/TrapWaitF/TrapMateF in Rust, public labels 0.1(1)-0.1(3)),
then **0.2** with the kings sharing a rank (Z1, Z1.1-Z1.3,
TrapStep/TrapWait/TrapMate, 0.2(1)-0.2(3)). Earlier evidence keeps its original
numbering. Before the split, one rule 0.1 covered both cases.

### krk-quarter

| Former identifier | Current number |
| --- | --- |
| C1 | 1.1 |
| C2 | 1.2 |
| C3 | 1.3 |
| C4 | 1.4 |
| B1 | 2.1 |
| B2 | 2.2 |
| B3 | removed on 2026-11-16 (was 2.3 Build with the king) |
| B4 | 2.3 (2.4 until 2026-11-16) |
| R1 | 3.1 |
| R2 | 3.2 |
| R3 | 3.4 (3.3 until 2026-11-29) |
| R4 | 3.3 (3.4 until 2026-11-29) |
| R2.2 | 3.2(2) |
| C1.1, C1.2, C1.3 | 1.1(1), 1.1(2), 1.1(3) |
| B1.1, B1.2, B1.3 | 2.1(1), 2.1(2), 2.1(3) |
| FR1, FR2 | 4.R1 |
| FR3 | 4.R2 |
| FR4 | 4.R3 |
| FR5 | 4.R4 |
| FF1, FF2 | 4.F1 |
| FF3 | 4.F2 |
| FF4 | 4.F3 |
| FF5 | 4.F4 |
| MR1 | 5.R1 |
| MR2 | 5.R2 |
| MR2.2 | 5.R2(2) |
| MF1 | 5.F1 |
| MF2 | 5.F2 |
| MF2.2 | 5.F2(2) |

On 2026-11-14 phase four's two rook rules became one shrink rule, 4.R1 / 4.F1,
worded like 3.1. The controller keeps the variants FR1 and FR2 (FF1 and FF2);
both carry the label 4.R1 (4.F1), and checkers read it as FR1 (FF1). The
former 4.R3–4.R5 / 4.F3–4.F5 are now 4.R2–4.R4 / 4.F2–4.F4. Historical
evidence retains the earlier numbers.

On 2026-11-29 the two king rules of phase three changed places in the
instructions: **3.3 Approach** (R4) is checked first, with its own condition,
and **3.4 King waiting move** (R3) follows, worded by the opposition. The
program followed on 2026-11-30; no move changed.

### kqk-half

| Former identifier | Current number |
| --- | --- |
| B1 | 1.1 |
| B2 | 1.2 |
| B3 | 1.3 |
| B4 | 1.4 |
| FR1 | 2.R1 |
| FR2 | 2.R2 |
| FR3 | 2.R3 |
| FR4 | 2.R4 |
| FR5 | 2.R5 |
| FR6 | 2.R6 |
| FF1 | 2.F1 |
| FF2 | 2.F2 |
| FF3 | 2.F3 |
| FF4 | 2.F4 |
| FF5 | 2.F5 |
| FF6 | 2.F6 |

### kqk-quarter

| Former identifier | Current number |
| --- | --- |
| B1 | 1.1 |
| B2 | 1.2 |
| B3 | 1.3 |
| B4 | 1.4 |
| A1 | 2.1 |
| R1 | 3.1 |
| R2 | 3.2 |
| R5 | 3.3 |
| R5.2 | 3.3(2) |
| R3 | 3.4 |
| R4 | 3.5 |
| L1 | 4.1 |
| L2 | 4.2 |
| L3 | 4.3 |
| L4 | 4.4 |
| M1 | 5.1 |
| M2 | 5.2 |

Rule 3.3 is the king/queen manoeuvre added on 2026-10-31. Its second step is
3.3(2). The approach and supporting rules retain internal identifiers R3/R4
while their current public numbers are 3.4/3.5.

### kqk-knight-follow

Since 2026-11-25 Z1 is the corner mate of phase zero, and phase two has the
two rules A1 and A2 in place of the one shrink rule. Since 2026-11-28 phase
one has **1.2 Reach the edge**, **1.3 Go to a corner** and **1.4 Go to another
corner** (C2, C3 and the new C4), and phase four has **4.1 Mate** (M2) and the
king's walk **4.2 Approach along a rank or file**, **4.3 Walk around the
queen** and **4.4 Approach diagonally** (M1 and the new M3 and M4). Rule 3.5
is named **Keep the queen in place**. The program followed on 2026-11-30.

| Former identifier | Current number |
| --- | --- |
| Z1 | 0.1 |
| C1 | 1.1 |
| C2 | 1.2 |
| C3 | 1.3 |
| C4 | 1.4 |
| A1 | 2.1 |
| A2 | 2.2 |
| F1 | 3.1 |
| F2 | 3.2 |
| F3 | 3.3 |
| F4 | 3.4 |
| F5 | 3.5 |
| M2 | 4.1 (4.2 until 2026-11-28) |
| M1 | 4.2 (4.1 until 2026-11-28) |
| M3 | 4.3 |
| M4 | 4.4 |

### kqk-knight-push

| Former identifier | Current number |
| --- | --- |
| C1 | 1.1 |
| C2 | 1.2 |
| C3 | 1.3 |
| A1 | 2.1 |
| FR1 | 3.R1 |
| FR2 | 3.R2 |
| FR3 | 3.R3 |
| FR4 | 3.R4 |
| FR5 | 3.R5 |
| FF1 | 3.F1 |
| FF2 | 3.F2 |
| FF3 | 3.F3 |
| FF4 | 3.F4 |
| FF5 | 3.F5 |
| L1 | 4.1 |
| L2 | 4.2 |
| L3 | 4.3 |
| L4 | 4.4 |
| M1 | 5.1 |
| M2 | 5.2 |

Knight Push gained phase four on 2026-10-30; its mate rules M1/M2,
numbered 4.1/4.2 at the renumbering, are now 5.1/5.2.

## Current inventory verification

Build the current binaries, then check all six documents and CLI inventories:

```text
python tools/checks/method_surface_check.py --binary-dir target/wsl-tests/release
```

This checks current numbers and parent-rule titles. A step label such as
3.2(2) or 0.1(2) is the numbered step inside its rule: the documents number
the steps there and do not print the label, and the check requires the
numbered steps of each rule to match its step labels. KRK half-board 0.1 and
0.2 consist of steps only, so the program lists 0.1(1)-0.1(3) and no 0.1.
So do KRK quarter-board 1.1 and 2.1, whose steps are written in the section
on the corner mating task; a step number with several names is listed once
for each name. KRK quarter-board lists 4.R1 and 4.F1 twice, once for each of
the two internal rules that share the label. It also checks static continuation text, example rule tags,
instruction-packet metadata and generated instruction appendices. It does not
verify playing equivalence or replace the full technical checks. Use the
binary directory appropriate to the build being checked.

## Historical label-only migration verification

The retained migration checker compares every runtime source file with the pre-renaming
commit, allowing only the six display-label tables and one CLI-help substitution.
It checks the number inventory against all six documents and all six CLI label
lists. Its optional pre-edit input also checks that the complete documents and
PGNs changed only by the declared substitutions and the numbering note.
Its default base is `c97619c33acdf39d0e474543db8fa062bee50ed3`.
That source-equivalence contract applies to the original label-only migration,
before subsequent playing changes and the KQK 3.3(2) continuation. Its historical
inventory handles only the original KRK compulsory step. Preserve this checker
and its pin; do not use it as a current-candidate acceptance test or relax its
assertions to accommodate later changes.

```text
python tools/checks/rule_numbering_check.py --binary-dir target/wsl-tests/debug
```

The original full-domain evidence is preserved under its original source identity.
Renaming changes the runtime digest even though it changes no playing behavior.
Use the focused migration result to explain that distinction; do not attach old
measurements to the new digest as if they had been rerun.
