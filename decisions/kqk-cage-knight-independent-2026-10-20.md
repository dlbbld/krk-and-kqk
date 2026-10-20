# Fresh KQK cage-knight independent-review packet

Prepared 2026-10-20 at Daniel's request as the next method for independent
Gemini and Grok reviews. Both readings, measurements and comparisons are pending.
No reviewer was contacted or AI run started by this preparation.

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
