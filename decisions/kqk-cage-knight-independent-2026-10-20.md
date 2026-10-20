# Fresh KQK cage-knight independent-review packet

Prepared 2026-10-20 at Daniel's request as the next method for independent
Gemini and Grok reviews. Status: Gemini's first reading and independent source
are received and frozen; Grok's first reading, measurements and comparisons
remain pending. No reviewer was contacted or AI run started by the preparer.

## Candidate and exact inputs

Instruction/source and builder commit:
`269baeaec63e8bda4b00f47995ec394b0c8ea486`.
Runtime source identity: `01a53fb57392c40c`, reconstructed from the committed
runtime files in hash order and matched against the checkout.
Source document: `docs/methods/kqk-cage-knight-method.md`.
Source-document SHA-256, UTF-8 LF:
`663352d10d94c3b8db85696c47cb5aa78634c86650b21c2be79508854aa32dee`.

The [initial ZIP](evidence/kqk-cage-knight-independent-2026-10-20/01-initial.zip)
contains only prompt.md and instructions.md. The excerpt runs from Plan of play
to immediately before Explanations: the overview, definitions, finishing-square
table and complete How to play section are retained verbatim. The only added
instruction-document text is the method-name H1 supplied by the exporter.
The development-status paragraph, explanations, example games, project code,
separate tests, history, prior reviews and measurements are not initial inputs.

Initial instructions SHA-256, UTF-8 LF:
`82b8ea6d6df616ab83e97eedf3a1f8a810569885e44a53a9b7e52cb788d934bb`.
Initial prompt SHA-256, UTF-8 LF:
`b48a2b9a9fbe33417e109fdea2c7a152aa708412e842fba28f0eb2987c19669a`.
The [manifest](evidence/kqk-cage-knight-independent-2026-10-20/manifest.json)
records all file/template/archive hashes, extraction boundaries and the exact
Git source files used for the later comparison archive.

## Delivery and isolation

The [coordinator guide](evidence/kqk-cage-knight-independent-2026-10-20/README.md)
states the staged order. Its local copy and the later inputs are at
`C:/temp/kqk-cage-knight-review-2026-10-20/`. Give only 01-initial.zip initially,
not the entire coordinator directory. Identical two-file initial workspaces:

- `C:/temp/agy-kqk-cage-knight/` for Gemini;
- `C:/temp/grok-kqk-cage-knight/` for Grok;
- `C:/temp/kqk-cage-knight-independent-2026-10-20/` as the common delivery copy.

The first two directories existed empty; no existing content was overwritten.
The [delivery receipt](evidence/kqk-cage-knight-independent-2026-10-20/delivery-receipt.json)
records their exact contents and matching hashes. These are prepared local
workspaces, not a claim that an agent's filesystem permissions were restricted.
Use fresh contexts outside the repository and restrict their project access to
the supplied files. If a reviewer retains project knowledge, disclose it and
use a fresh context; asking it to forget does not establish independence.

Ordinary chess knowledge and libraries for legal mechanics are allowed. The
first-stage prompt requires literal implementation, all tied candidates and
required memory; it forbids hidden safeguards or silent repairs. It asks for
the main actual wording uncertainties and player burden, including target
arrival, already occupying a target, phase/rule continuations and goals reached
by Black's reply. The access record must disclose model/version when known,
tools, inputs and automatically loaded context or skills. Unknown identities
or access history must not be invented. Keep the reviewers' findings separate.

## Later stages

First retain and hash each initial reading, selector, access record, games,
conversation/tool trace if available and every additional input. Only then send
the [measurement prompt](evidence/kqk-cage-knight-independent-2026-10-20/02-measure.md).
It requests independently derived legal starts, every White choice and Black
reply, complete memory, actual board-history draw checks on both turns and
per-start longest lines. It now explicitly requests the pre-run harness hash,
original logs, dates, exit status, machine result and a separate access addendum.
Harness controls do not replace the exhaustive run; revisions stay separate.

After freezing that stage, send the
[comparison prompt](evidence/kqk-cage-knight-independent-2026-10-20/03-compare.md)
and [author source archive](evidence/kqk-cage-knight-independent-2026-10-20/03-author-source.zip).
The latter contains exact Git blob bytes for Cargo.toml, Cargo.lock and src,
including modules needed to build the CLI. It excludes separate test/review
directories and result files. The relevant controller is src/kqk/cage_knight.rs;
the command is kqk_daniel. Preserve all initial findings and results during
comparison, distinguishing prose uncertainty, code error and representation.

## Reproduction and checks

Use the exact committed builder and dependencies identified above:

```text
python -X utf8 -B tools/prepare_independent_review.py --method kqk-cage-knight --ref 269baeaec63e8bda4b00f47995ec394b0c8ea486 --date 2026-10-20 --output NEW_DIRECTORY
python -X utf8 -B -m unittest discover -s tests -p test_instruction_litmus.py
```

The packet was rebuilt byte-for-byte, its two-file initial ZIP inspected,
extraction boundaries/table/final rule checked and comparison archive members
verified against the manifest's Git blob hashes. Every initial delivery copy
matches. All six existing isolation/reproducibility tests pass. No method
instructions, runtime source or permitted play were changed in preparing this
packet. Existing frozen packets remain unchanged. Review outcomes and actual
isolation evidence are pending; this preparation does not certify publication
readiness or human usability.

## Gemini first-stage receipt, 2026-10-20

The [reading](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/reading.md),
[independent source](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/kqk_cage_knight.py)
and [access log](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/access.md)
are retained as exact received bytes in commit
`c032f226cfeb0c2b9430d89c5a43809b55b9c760`. The
[receipt](evidence/kqk-cage-knight-independent-2026-10-20/gemini-stage1/receipt.json)
records raw hashes and exact supplied inputs. Selector raw SHA-256:
`e53e96aa0b32bab63f642703ed0e8c91b435434ebef00577a1c0ec9eaff7f97a`.
Both the workspace input copies and the reported input paths under the local
coordinator's extracted 01-initial directory match the frozen ZIP's two files.
The original reviewer workspace and selector were not changed.

The access log reports Antigravity/Google DeepMind with the harness setting
Gemini 4 Argon (High), while explicitly saying the exact underlying checkpoint
is unknown. It reports Python 3.12.10, python-chess 1.11.2, only the two input
files and a workspace directory listing, no clarifications, and no loaded
project rules or memories. It discloses standard environment context and two
skill metadata declarations that were not invoked or read. These are reported
identities and access facts, not independent verification of the provider or
host isolation. No complete conversation/tool trace was supplied.

### Initial reading and limited source checks

- **GC1 — Final-cage recognition and timing.** Gemini reports this as its one
  actual interpretive uncertainty. It requires a valid geometric cage, a
  corner/queen pair from the finishing table and Black on one of that row's
  two confined squares. Source inspection confirms those conditions in
  has_final_cage. The K2/F3 transition is resolved after White moves, while
  C2's conditional transition is resolved after Black replies.
- **GC2 — Queen walls.** Gemini says this was clear in context, listing the
  queen's rank/file and adjacency by a coordinate difference of one. It does
  not claim this was an uncertainty that needed author explanation.
- **GC3 — Reaching knight distance when already there.** Gemini says the
  named-rule convention makes this clear: continue at K1 without repeating
  phase entry and make another legal move to knight distance. It retains
  phase/continuation state instead of restarting the method each turn.

The reading groups Z1 and M2 under mating actions. These are operationally
different in its source: Z1 enumerates legal mates in one; M2 moves only to the
table's prescribed mating square, rather than searching for another mate.
M1 retains every tied minimum-distance king destination outside the cage.
These are source spot-checks of the declared reading, not an all-rule audit
or an author-code equivalence comparison.

One claimed consequence in GC1 needs a scope limit: Qd2 against Kc1 is already
check from the queen. It cannot be an admissible White-to-move starting position,
regardless of whether our king guards the queen. For example,
`7K/8/8/8/8/8/3Q4/2k5 w - - 0 1` fails python-chess validity with
STATUS_OPPOSITE_CHECK. The separate guarded checking construction with White
Ke1/Qd2 and Black Kc1, Black to move,
`8/8/8/8/8/8/3Q4/2k1K3 b - - 1 1`, is valid and has only Kb1 as a legal
reply. These elementary legality checks use python-chess 1.11.2 without
executing the independent selector. They do not demonstrate a failure of
Gemini's chosen interpretation or a required method correction.

The source parses successfully without execution. Its illustrative play_game
helper fixes choice indices and stops after 60 White moves or game-over; it is
not an exhaustive all-candidate measurement. No full games or full-domain result
were supplied in this receipt. The reported player burden includes remembering
continuation, geometric cage/area checks, safety, knight distance and minimum
distance to the finishing square. Calling the memory burden minimal remains
Gemini's judgment, not evidence from human practice.

### Next input

The initial reading, code and access record are now frozen. Supply only the
existing 02-measure.md next, retaining this selector and all interpretations.
The receiver's observations above have not been sent to Gemini; if later
provided, record them as additional inputs. Any corrected reading or code is
a separate version. Author code and previous results remain later inputs after
the independent measurement is frozen. Keep Grok's first reading separate.
