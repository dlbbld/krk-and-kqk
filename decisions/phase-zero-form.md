# Common phase-zero entry and result form

Adopted by Daniel on 2026-10-23 for all five methods.
Exact instruction/test commit: `ce2f8181fdd5393b4bfc96e5564f4cdcf29e77ae`.
Continuation-checker maintenance and verification commit:
`0f3e6ad9748d0aaee040a38a8d6b35667ea0e38c`.
Runtime source identity: `834c26417cb870e3` at both commits.

## Adopted presentation

Every phase zero is headed "check for an early finish", states its entry
condition and actual result, and then gives its ordered rules. Shared
conditions move into phase entry where appropriate. Failing entry skips to
phase one under the existing common convention; the final rule needs no
separate "otherwise proceed to phase one" sentence.

KRK quarter-board Q1 keeps its full condition because C1 and B1 still
address Q1 directly. Its mating task keeps the same whole-task allowance
of three White moves. KRK half-board keeps both prescribed three-move
sequences and their stationary king. Knight approach keeps Z1 before Z2.
Queen half-board retains Z1–Z6 and mate as its phase-zero result. Queen
quarter-board retains Z1–Z4; its result is "mate, or the final cage followed
by phase five", reflecting its actual continuations.

In both queen half-board and quarter-board, Z3 now says to remember Black's
corner for Z4, and Z4's example identifies Black's original corner. This
places the existing requirement beside the manoeuvre. The two documents'
different blocked-square conditions and later finishing continuations remain
unchanged. No new later phase-zero calls, automatic rescans or task restarts
are adopted. The approved discussion draft has been absorbed into the
method documents and removed; unresolved later-reference choices remain in
[development tasks](../TASKS.md).

All five "How to perform the instructions" sections are identical. They say:

> On entering a phase, check its rules in order and use the first one that
> supplies a candidate. If it supplies several candidates, any may be chosen.

The common note now begins:

> The instructions are designed so that, whenever you enter a phase,
> one pass through its rules provides a move.

Named-rule continuations still bypass phase entry, and explicit continuations
retain their existing meaning.

## Verification

The [exhaustive entry test](../tests/phase_zero_entries.rs) derives the new
entry paragraphs as coordinate conditions independently of the controllers'
corner/orientation helpers. It compares every legal starting placement with
each controller's entry or selected startup rule. There are zero disagreements:

| Method | Legal starts | Phase-zero starts |
| --- | ---: | ---: |
| KRK half-board | 175168 | 56 |
| KRK quarter-board | 175168 | 1824 |
| KQK knight approach | 144508 | 392 |
| KQK half-board | 144508 | 832 |
| KQK quarter-board | 144508 | 832 |

All runtime source blobs are byte-identical to baseline commit
`0939099807e0fab33d80807b95f4edbf5151fd31`. Both release binaries report the
recorded runtime source identity. No controller changes were needed.

The [continuation checker](../tools/checks/explicit_continuations_check.py)
now classifies KRK half-board Q2 and KRK quarter-board Q3 as completing their
stated sequences/tasks, and knight approach Z2 as ending in mate, instead of
expecting the removed phase-zero fallback sentences. Its R3 text expectation
is updated to the already approved wording without "only". On Windows it
uses an available native executable; its existing WSL route remains available
when no native executable is present. The first invocation attempted a missing
Linux binary and produced no measurement. The retained result is from the
committed maintenance version above, using native Windows binaries.

Across all five complete graphs, 8721312 nonterminal continuation edges were
checked with no current gaps, wording errors, ending-rule errors or manoeuvre
errors. Deliberately inverted conditions and historical defective wording
were detected by the controls. All 101 Rust tests passed natively on Windows,
including the exhaustive entry test and existing mating-task/sequence tests;
all 59 Python tests passed. Formatting, document links and review-exchange
dependency gates passed. Instruction-only review extraction passed for all
five methods. Smart App Control remained enabled.

These are regression and instruction-alignment checks, not a fresh independent
AI derivation or evidence of human usability. The publication gate is unchanged.

## Retained receipts and reproduction

| Receipt | Raw byte form | Raw SHA-256 |
| --- | --- | --- |
| [Entries and identities](evidence/phase-zero-form/entries.json) | UTF-8 LF | `26762eae7417f8fbc4893e11237f36e7c487e6e1d7374417a49eb8b89c5b1459` |
| [Continuation result](evidence/phase-zero-form/continuations.json) | UTF-8 CRLF | `1ebd70204e7bbe3b00ca5a1b9dba959957b573684cd7664723f87d3d5c4366c5` |

Local Git attributes preserve both receipts' bytes. The entry receipt records
the exact dependency hashes with LF-normalized source, the compared domains
and entry counts. The test's LF SHA-256 is
`17b770434e678707dd379b10b4f1d8fd66548b3a7bb6ed3ab6a03a4e605bb721`.
The continuation checker at the recorded commit has LF SHA-256
`c39910819a5303caaea9cd3139a34a14a15865815bf0d82f2a27e1b7f0e815f4`.

To reproduce, check out the verification commit without rewriting it, build
the release binaries, run `cargo test --lib --tests`, and run
`python tools/checks/explicit_continuations_check.py --output` with a new
output path. Compare the recorded source/checker identities and receipt
fields; do not relax old checker pins or overwrite historical results.
