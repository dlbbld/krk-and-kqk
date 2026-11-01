# Knight Push: use the cage of the chosen direction

Daniel requested these changes on 2026-10-28:

- Name phase three **create the final cage**.
- FR1 makes a **queen one-rank quarter cage**, using that term in its title,
  its absence condition and the cage it creates.
- FF1 makes a **queen one-file quarter cage**, with the reflected wording.

The corresponding definitions already existed in the glossary. The document
and controller labels now use them directly. The generic queen one-line
quarter cage definition remains needed by the shared finishing-square
definitions; the unused-definition gate passes.

## Playing effect

This is a requested restriction of the first rules, not merely a rename.
Previously FR1/FF1 could make either one-line orientation, regardless of the
held direction. For example, rank play with Ka1/Qc2 against Ka3 could use Qb2
to make a queen one-file quarter cage. The new FR1 requires the one-rank
cage instead; in this position the existing waiting approach supplies Kb1.
The regression test covers this case and its file-play reflection.

The first rule's minimum-size choice, one-square queen move, guarding or
unattacked-destination test, priorities and continuations are retained.
The absence condition and resulting cage now both use the chosen direction's
orientation. No extra fallback, exclusion, target or continuation was adopted.

## Verification

| Check | Result |
| --- | --- |
| Legal starts mating under every choice and reply | 144,508 / 144,508 |
| Maximum White moves | 30 |
| Mean per-start longest game, White moves | 12.989869073 |
| Reached position-and-method states | 213,252 |
| Document-model pairs | 288,352 |
| Document-model gaps or mismatches | 0 |
| FR1 unique White choices checked to make a one-rank cage | 4,116 |
| FF1 unique White choices checked to make a one-file cage | 4,116 |
| Third board occurrence on one path, either turn | 0 |

The former mean was 12.937498270 at runtime identity `e20cabe8110ac1d4`.
Historical measurements keep their original identities and numbers. The new
average still weights every legal start equally and takes its longest
permitted continuation; it is not an average over random human games.

The document model uses python-chess to derive the rules independently of the
Rust controller. Both retained one-move markers FR1/FF1, the inversion markers
FR3/FF3 and M2 agree with complete reached move counts. The board-history
library's 250 controls pass, with no third visit on a single path. Twenty-four
Knight Push instruction tests and two CLI tests pass, along with formatting,
Clippy with warnings denied, local links, rule forms and unused definitions.
This is implementation evidence, not a blinded AI review or human practice.

## Exact sources and reproduction

Adopted source and document/model commit:
`b1aa17fe69a38449d10eb4cda67ed30ac339dd80`.
Runtime source identity: `1785c5ee1ee72bd7`.
Orientation/history checker commit:
`5327919fc1ef9d6ad65cbea43432366ed4676e8e`.
The adopted source was committed before its measurements were recorded.

- [Lengths and raw audits](evidence/knight-push-specific-orientation-2026-10-28-lengths.json).
- [Document-model receipt](evidence/knight-push-specific-orientation-2026-10-28-model.json).
- [Orientation, marker and board-history receipt](evidence/knight-push-specific-orientation-2026-10-28-check.json).
- [Reusable orientation/history checker](../tools/checks/knight_push_orientation_check.py).

An isolated trial used retained base
`5bc770c33106bd3741acff105456804bcb97b1bc` plus the
[retained source patch](evidence/knight-push-specific-orientation-2026-10-28.patch).
Its runtime identity is `25dd8e8b2a061248`. The orientation checker reconstructs
all runtime source files from that base, applies the retained patch in an
isolated temporary folder, and requires the reconstructed identity to match
the measured trial identity. The adopted source removes the trial's unused
generic helper and updates its comment, so its runtime identity is different.

The receipts retain SHA-256 hashes of the exact checking dependencies and
document, the executable and the graph. Source hashes normalize CRLF to LF.
All current runtime and checking files are required to match their committed
blobs before acceptance, and are checked again at recording. Preserve the
cited commits and their reachability.

From the checker commit, in Ubuntu/WSL:

```text
cargo build --release --bin kqk_daniel --target-dir target/wsl-tests
python3 tools/checks/kqk_length_summary.py --binary-dir target/wsl-tests/release --output target/orientation-lengths.json
python3 tools/checks/kqk_knight_push_document_model.py --binary-dir target/wsl-tests/release --output target/orientation-model.json
python3 tools/checks/knight_push_orientation_check.py --binary-dir target/wsl-tests/release --model target/orientation-model.json --lengths target/orientation-lengths.json --output target/orientation-check.json
```

Execution used the approved WSL fallback and separate ignored
`target/wsl-tests` build directory. Native Windows execution is not claimed;
Windows security settings and native build artifacts were preserved.
