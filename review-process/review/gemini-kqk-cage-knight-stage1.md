# Gemini KQK cage-knight first-stage receipt

Received source/reading/access snapshot commit:
`c032f226cfeb0c2b9430d89c5a43809b55b9c760`.
Candidate instruction/source commit: `269baeaec63e8bda4b00f47995ec394b0c8ea486`.
Candidate runtime source identity: `01a53fb57392c40c`, unchanged in this review.
Independent selector raw SHA-256:
`e53e96aa0b32bab63f642703ed0e8c91b435434ebef00577a1c0ec9eaff7f97a`.
Codex, 2026-10-20. First-reading/source inspection only; no patched production
build, independent-selector execution or exhaustive measurement is described.

## GC1 — Actual uncertainty concerns final-cage recognition

Gemini requires a valid geometric cage, a finishing-table corner/queen pair
and Black on one of that row's two confined squares. Source spot-checks match
this declared reading. K2/F3's final-cage branch is selected after White's move;
C2's cage branch waits for Black's reply. The original reading remains frozen.

Its hypothetical initial Qd2 against Kc1 counterexample already checks Black,
so is not a legal White-to-move start. A valid Black-to-move guarded checking
construction is different and has the forced reply Kb1. Mechanical legality
checks do not establish a failure of the chosen reading or a method correction.

## GC2/GC3 — Points clear in context

Gemini identifies queen-wall adjacency and continuation at K1 when already at
knight distance as clear, rather than inventing three actual ambiguities.
The explicit phase-entry versus named-rule convention is reflected in its
remembered continuation modes. M2 uses the fixed table mating square; only
Z1 searches among legal mates in one. Tied M1 destinations are retained.

## Scope, access and next step

Inputs at both reported locations match the frozen packet. The access log
discloses environment metadata and explicitly leaves the exact checkpoint and
host isolation unverified. Model/tool identities remain self-reported, and no
complete conversation/tool trace was supplied. Source syntax parses without
execution. No full-domain success or human-usability conclusion is accepted.

Permanent received artifacts, hashes, legality FENs and findings are in
`decisions/kqk-cage-knight-independent-2026-10-20.md`. Next provide only the
existing measurement prompt. Keep the independent selector and initial reading
unchanged; later corrections or diagnostic feedback are separately recorded
inputs. Do not reveal author code/results until measurement is frozen, or give
Gemini's findings to Grok as part of Grok's independent first reading.
