# Review of the repository restructuring

Reviewed commit: **ba540e1** on `further-grinding`.
Runtime source identity: **d71f789e195bdc0a**.
Reviewer: Codex. Date: 2026-10-14.
Feedback follow-up reviewed at **cbd8350**, with the same runtime identity;
see the follow-up assessment at the end.

## Verdict

The new layout follows Daniel's agreed direction. I found no regression in the
playing methods or loss of the retained historical evidence. Two supporting
tooling defects need correction: the manifest cannot be reproduced by its
documented command, and the new exchange-dependency gate misses ordinary ways
to express a dependency. Neither finding changes the measured mating bounds.

Deferring shared-library extraction is reasonable for this cleanup. The moved
checkers can be refactored separately, without expanding the scope of this move.

## R1 — P2: the manifest's reproduction instructions select the wrong tool version

Location: `decisions/evidence/restructure-2026-10-14-manifest.md:3`;
`tools/restructure_manifest.py:118–122`.

The saved manifest instructs the reader to check out `1015522` and run:

```text
python tools/restructure_manifest.py --folder review --expect 191/144
```

That revision contains an earlier classifier. Executing the stated command on
Linux produces **190 retained / 145 to go**, and reports drift. On Windows it
produces **107 / 228**: Markdown dependency candidates are converted with
`str(Path(...))`, producing backslashes, while the tracked-file set uses Git's
forward slashes. The comparisons consequently lose dependency edges.

I separately applied the **ba540e1 classifier to the 1015522 input tree** on
Linux. It produces **191 / 144**, and its 191 retained paths match the saved
manifest exactly. This confirms the selection; the documented reproducer is
the defect.

Requested correction: identify the classifier revision separately from the
input-tree revision and supply a command that actually runs that combination.
Normalize dependency paths to Git's separator convention, including on Windows.
Keep the original manifest as historical evidence; place the corrected
reproduction instructions in the permanent record if preserving it byte for
byte is the policy. Verify both platforms, or clearly restrict the tool's
supported platform rather than claiming an unrestricted command.

## R2 — P2: the exchange-dependency gate has false negatives

Location: `tools/doc_gates.py:34`, `:66–81`, `:102`;
`AGENTS.md`'s claim that the gate fails on any path naming an exchange file.

I called `check_exchange_dependencies()` with three small Python files. The
first dependency is detected; the equivalent next two are accepted:

```python
ROOT / "review-process/review/probe.md"             # detected
ROOT / "review-process" / "review" / "probe.md"    # missed
Path(r"review-process\review\probe.md")            # missed
```

Also, `searched_files()` does not include `src/` or root build configuration
such as `Cargo.toml`. A source or configuration dependency can therefore evade
the check regardless of how it is written.

Requested correction: cover the relevant source/configuration files and the
common path forms used by the project. Add negative-control checks for literal,
joined and Windows paths. If the gate intentionally checks only a limited
syntax, its description and the standing policy must state that limitation.
The rename tripwire remains useful but cannot substitute for this check: a
stale path fails only when execution reaches it.

I did not find an active dependency on the exchange folders in the current
tree. This finding concerns the new gate's claimed enforcement, not a currently
broken method or a demonstrated missing retained artifact.

## R3 — follow-up: the disclosed historical checker still presents itself as current

Location: `tools/checks/review07_check.py`; historical references in
`docs/implementation.md`.

Confirmed the disclosed failure against the current build. It exports source
`d71f789e195bdc0a`, with 193,772 states, then asserts at state 15:

```text
(0, 1, 30, 'ReachKnightDistance')
{'b1d3', 'b1f1', 'b1b3'} versus {'b1f1'}
```

This is pre-existing and not a restructuring regression. Its introductory
description still calls it a current-rule check, and it has no build guard.
Retain the historical model where needed, but label/pin its scope and direct
current validation to the appropriate current checker. The implementation
guide's citation is within historical discussion; do not describe that entire
section as a claim about today's method.

## R4 — wording: a move does not itself invalidate a content hash

Location: `AGENTS.md:70–71`; `decisions/restructure-2026-10-14.md:94–100`.

The statement that a checker hashing itself cannot be moved is too strong.
Moving byte-identical content preserves its SHA-256. Editing root calculations,
input paths or output paths changes the bytes and therefore the hash.

Preserving the original evidence rather than restamping it was correct. Explain
the distinction precisely: historical records retain the identity of the
original checker and build; a changed checker has a new identity. Git history
can supply the original checker for historical reproduction. Hashes do not
prohibit future relocation or library extraction.

## Independently verified

- The Rust implementation changes from `f2005dc` to the reviewed commit only
  update the method-document paths in source comments; the playing logic is
  unchanged.
- Fresh WSL release builds and all **18 half-board/quarter-board rule tests**
  pass. This is Linux/WSL validation, not native Windows execution validation.
- Fresh audits reproduce all four bounds, with zero failing starts:

| method | mating starts | maximum White moves | mean longest line |
| --- | ---: | ---: | ---: |
| half-board | 175,168 / 175,168 | 47 | 21.982188528 |
| half-board, optimized | 175,168 / 175,168 | 31 | 16.770574534 |
| quarter-board | 175,168 / 175,168 | 36 | 24.956658750 |
| cage-knight queen | 144,508 / 144,508 | 32 | 14.722672793 |

- The current documentation gate passes over **58 governing documents**.
  R2 describes separately tested false negatives in that gate.
- `docs/methods/` contains the three method documents and 40 example PGNs.
- All **112 retained historical evidence files** match their pre-cleanup Git
  contents byte for byte, including the four renamed H4 evidence files. The
  newly created restructuring manifest is not part of this comparison.
- The latest classifier, applied to the old snapshot on Linux, reproduces the
  saved manifest's complete retained set, not merely its count.

Claude reports a successful full harness run. I did not repeat that entire
harness; the checks above are the independent verification performed here.

No method, production code or historical evidence was edited for this review.
Only this report is being published through the agreed review exchange.

## Feedback follow-up at cbd8350

The fixes address the original reproductions. No production Rust implementation
or build configuration changed. I independently checked:

- All ten new gate tests pass on native Windows, and the gate passes over 58
  governing documents.
- Copying the corrected classifier into the `1015522` input checkout and running
  the documented classification **on native Windows** produces
  `matches --expect 191/144`. The old checkout was restored afterwards.
- The historical checker refuses the current WSL binary with the documented
  source-identity message. Loading its functions through the shared helper's
  AST extraction still succeeds; the new driver guard does not block that use.
- The hash policy now correctly distinguishes moving unchanged bytes from
  editing a checker. Keeping library extraction separate is reasonable for
  scope, although it also improves dependency structure, not merely naming.

Two small follow-ups remain before saying all descriptions are consistent:

### R2a — state the same-line limitation, or support multiline literal joins

The new gate catches the three original probes. It still operates one line at a
time. This ordinary literal join is not detected:

```python
x = (ROOT / "review-process"
     / "review"
     / "probe.md")
```

`AGENTS.md` currently claims coverage for segments joined by `/`, with only
variable assembly mentioned as a limitation. Either add multiline coverage and
a negative control, or state explicitly that literal joins must be on one line
for this gate to detect them. This is a remaining scope mismatch in the gate,
not evidence of a present exchange dependency in production files.

### R3a — update the permanent record's obsolete ending

The final section of `decisions/restructure-2026-10-14.md` still says
`review07_check.py` carries no pin and needs one. That now contradicts the actual
fix and the corrections table above it. Rewrite that paragraph as a description
of the defect found at `ba540e1` and its resolution at `cbd8350`.

The old 173,468-state count describes an older method. There is no requirement
to reproduce that same count for today's changed method; current verification
has its own graph and scope. A new independent current instruction model could
be useful, but is a separate decision, not an unresolved consequence of pinning
this historical checker.

I did not repeat the full harness or four exhaustive audits for these tooling
and documentation fixes. Their production implementation is unchanged, and the
focused checks above are appropriate. This follow-up is published through the
agreed review exchange, following Daniel's standing instruction to push reviews.
