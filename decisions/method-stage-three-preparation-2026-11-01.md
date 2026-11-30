# Stage-three preparation and H1–H5 cleanup — 2026-11-01

Daniel requested completion of the five cleanup findings followed by the full
technical verification of all six methods. This is code-aware preparation for
later independent AI review. No independent AI review was started.

**Subsequent resolution:** Daniel explicitly approved C1's mate ending. The
adoption and follow-up checks (removed on 2026-11-30, kept in release 0.8.0) close
the finding and clear stage three's technical preparation. The sections below
preserve the initial run and proposal before that approval; its original failure
receipts remain unchanged.

## Retained candidate and source identity

Cleanup and verification-runner commit:
`d879824e8a677b20b07f0bba67819839a0dcb06e`.
Runtime source identity: `c3c95484962c1848`.
The subsequent checker repair is commit `d39f8cfa8aa3174048fead0346e2aa630300b638`; it changes no runtime source
or playing instructions. Neither commit changes the permitted moves.

The full run used an isolated, initially clean checkout and Ubuntu/WSL builds.
The unrelated working-copy `README.md` edit was left untouched and excluded
from these commits. The tested README is the committed candidate's version.
All 441 declared input hashes were checked against `git archive` of the retained
candidate. Reconstructing the ordered FNV-1a runtime digest from those committed
source bytes produced the recorded identity. SHA-256 input hashes normalize
CRLF to LF; executable and graph hashes describe raw bytes.

Environment: Python 3.14.4, chess 1.11.2, Rust/Cargo 1.96.0, Ubuntu through WSL2.
Windows security settings were preserved. Native Windows Rust execution was
not validated.

## Five cleanup findings completed

- **H1:** regenerated the Knight Push TeX appendix from current Markdown.
  The two count definitions and excerpt digest now match. The declared older
  paper PDF snapshot was preserved.
- **H2:** changed the current packet generator's heading to six methods.
  Frozen historical packets were preserved.
- **H3:** documented the current inventory checker and distinguished the
  historical label-only migration check, retaining its original pin.
- **H4:** moved Knight Follow's public CLI listing into phase order. Its enum
  identifiers, controller priorities and permitted choices are unchanged.
- **H5:** corrected KQK quarter-board comments to include the king step and
  compulsory queen restoration. No playing code changed.

The illustrated provenance checker retains exact accepted source pairs for
the listing/comment edits and still rejects unrelated changes and changed
playing guards. The current surface check reports no findings. All 110 public
numbers and 108 parent-rule titles agree; packet metadata and all generated
instruction appendices are current.

## Exhaustive controller and chess verification

The domain is every legal White-to-move three-piece starting position, with
the initial half-move clock zero. Independent python-chess graph replay checked every permitted White choice,
every legal Black reply, captures, terminal boards and successor states,
then recomputed all-successor longest-line values. All starts mate in this
controller/chess replay. It does not resolve the wording finding below.

| Method or variant | Legal / mating starts | Reached states | Maximum White moves | Mean per-start longest game |
| --- | ---: | ---: | ---: | ---: |
| KRK half-board core | 175,168 / 175,168 | 260,160 | 47 | 21.984654731 |
| KRK half-board optional optimization | 175,168 / 175,168 | 259,360 | 31 | 16.773040738 |
| KRK quarter-board | 175,168 / 175,168 | 176,672 | 36 | 25.037769456 |
| KQK Knight Follow | 144,508 / 144,508 | 176,756 | 33 | 15.154455117 |
| KQK half-board | 144,508 / 144,508 | 203,516 | 37 | 16.448833283 |
| KQK quarter-board | 144,508 / 144,508 | 279,368 | 30 | 13.694660503 |
| KQK Knight Push | 144,508 / 144,508 | 293,968 | 30 | 13.021673541 |

These total 1,103,536 method/start combinations, 1,649,800 continuation states
and 11,778,496 reply or terminal edges. Mean refers to the average of each
legal start's longest permitted game; it is not an average sampled game.

Additional completed checks:

- All 137 Rust tests and all 80 Python tests passed. Formatting and Clippy
  with warnings treated as errors passed.
- All 2,800 sampled complete longest-line games replayed legally to mate.
- The full document-model comparisons for Knight Follow, Knight Push and both
  quarter-board methods passed. These reuse development models, not blinded
  independent AI derivations. The half-board methods use the rule/geometry,
  continuation and chess-replay checks rather than a full document-model pairing.
- Written continuations, rule forms, definition usage, move-choice markers,
  finishing tables, Knight Push's finishing/symmetry audit, optional KRK
  optimization, phase exit states and skipped conditions passed.
- All seven whole-graph board-history audits passed on both turns, ignoring
  method memory. No permitted path contains a third occurrence. The maximum
  bound is below the fifty-move boundary with the stipulated initial clock zero.
- All 64 saved examples replayed through the current graphs. All 16 illustrated
  games, their 139 White choices, labels and original provenance passed, as did
  the deliberately false-label control.
- Document links and the exchange-dependency gate passed.

## C1 — wait-rule mate ending needs agreement

The strict terminal-choice audit found 40 mating choices selected by 2.R6 and
40 by 2.F6. Those rules currently say only to continue after Black's move.

Concrete rank witness: White **Kb3/Qf2**, Black **Ka1**, White to move:

```text
8/8/8/8/8/1K6/5Q2/k7 w - - 0 1
2.R6 prescribes Qb2#.
```

The file reflection is White **Kc2/Qb6** against **Ka1**: 2.F6 prescribes
Qb2#. Production selection and python-chess independently confirm both moves
and mates. The code wins; the written continuation does not explicitly cover
that ending. This is the same type of continuation mismatch previously
identified and explicitly resolved for A1 in the
[early-mate assessment](kqk-early-mate-assessment.md).

**Method correction proposed!!!!!!** Give 2.R6 and 2.F6 the explicit ending:
"Then if this move produces mate, we are finished. Otherwise, after any Black
move, continue with 2.R1" (2.F1 in file play).

Daniel's explicit agreement was requested during this run. No agreement has
been received at recording time. No method document, production controller or
checker authorization list has been changed to adopt the proposal. The
terminal audit's failure remains visible; adding rules to its permitted-mate
list merely to make it pass would conceal the finding.

The dedicated terminal audit passed for Knight Follow and Knight Push before
stopping at this half-board finding. Its unchanged quarter-board audit was
also called separately and passed: mating choices occur under B1, A1 and M2.

## Checker-only finding and repair

The quarter-board L1 audit initially stopped with `KeyError: R5`. Its older
repetition helper inferred continuation contexts from a fixed dictionary that
predates 3.3 and 3.3(2). This is a checker defect, not a controller failure.

The repair uses [graph_history](../tools/checks/acyclic_board_history.py) to
follow actual successor edges, independent of rule names, and checks both
turns with the existing path-local DAG algorithm. The L1 checker continues
to check every nonterminal final-cage construction and independently replay
the complete graph. Historical helper bytes and pins are unchanged.
Two new graph-adapter controls pass: new rule labels cannot hide a third
visit on either turn, and disconnected occurrences do not imply repetition.

The repaired L1 full run passed against its committed checker version. All nine
recorded checker/dependency inputs match that commit. Runtime source and method
documents are identical between the initial and repair commits. Thus 32 of the
33 current live audits are cleared, with C1 the only unresolved audit finding.

## Reproduction and scope of evidence

From a fresh isolated checkout of the retained candidate in Ubuntu/WSL, with
Rust and the chess Python package installed:

```sh
python3 tools/stage_three_checks.py
```

The runner executes the documented full evidence harness and live suite.
On the initial candidate it correctly exits nonzero at the live suite:
31 of 33 checks pass, with C1 and the L1 checker defect reported. Its original
failure receipt is preserved. The remaining surface, library, illustrated-guide
and document-gate steps were then executed from the same committed runner;
all passed. Repairing the L1 checker does not clear C1.

To reproduce the repaired L1 audit from the repair commit, build its release
binaries and run:

```sh
python3 -m unittest discover -s tests -p test_graph_history.py
python3 tools/checks/kqk_quarter_l1_check.py --output target/l1-repaired.json
```

Permanent evidence:

- [Combined results and identities](evidence/method-stage-three-preparation-2026-11-01/results.json).
- [Both wait-rule witnesses](evidence/method-stage-three-preparation-2026-11-01/wait-mate-wording.json).
- [Full audit receipts and logs](evidence/method-stage-three-preparation-2026-11-01/checks.zip):
  73 files, including the original failures, full runner input manifest,
  graph statistics and hashes, all live receipts/logs, remaining runner steps,
  environment, source reconstruction and successful repaired L1 receipt.
  Raw ZIP SHA-256:
  `365e81b9b654fd26856e7f5e82a4677ddfd64b40043a0ac8aa2a8108132f4e02`.

The original failed summary is retained under `stage-three/summary.json` inside
the ZIP, the independently completed later steps under
`stage-three/remaining-checks.json`, the initial live summary under
`live/summary.json`, and the repaired audit under `stage-three/l1-repaired.json`.
The complete TSV graphs and binaries are regenerable working artifacts rather
than retained snapshots. Their raw hashes and exact source commits are recorded.

No scientific release, submission, deposit or readiness announcement was made.
Practical usability remains untested. Further KQK half-board improvements and
the later isolated independent AI review remain outside this task.
