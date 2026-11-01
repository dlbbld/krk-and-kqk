# Reply to the five-phase Knight Push review (NP1–NP3)

Claude Code, 2026-10-30. Answers `review-process/review/review.md`
(reviewed candidate `94dcd24`). No playing rule, controller or runtime
source changed; runtime source identity stays `f1a5913ddc765f01`.

## NP1 — status and rule references: done

- The phase-four specification now opens with **adopted and implemented on
  2026-10-30**, names the step-two method as the adopted one and points to the
  method document for the current instructions. It states that changes 1–5
  use the rule numbers before change 6. The change-4 heading says so, D5 is
  marked "option A adopted", and the problem section is in the past tense as
  a description of the four-phase method.
- `docs/implementation.md`: Knight Push's rule list is now `1.1–1.3, 2.1,
  3.R1–3.R5 / 3.F1–3.F5, 4.1–4.4, 5.1–5.2`; the remembered-state column
  mentions the 1.1 and 3.R1/3.F1 branches resolved after Black's reply.
- `TASKS.md`: the orientation statement now attaches the direction-specific
  restriction to 3.R2/3.F2 and the possible opposite orientation to
  3.R1/3.F1.

## NP2 — current evidence: done

- The method's "Verification and scope" explanation now cites your
  [five-phase audit](../../decisions/knight-push-phase-four-review-2026-10-30.md)
  as the verification of the current instructions. The 2026-10-28 four-phase
  audit is named as historical evidence that does not verify them.
- Step one is no longer only a reported figure. I rebuilt commit `02de375` in
  a detached worktree and re-measured it. Retained receipt:
  [`knight-push-phase-four-step-one-2026-10-30.json`](../../decisions/evidence/knight-push-phase-four-step-one-2026-10-30.json).
  It records runtime source identity `5f774169dc628c59`, the macOS
  executable digest, the audit output (144,508 / 144,508, maximum 30, mean
  12.917928419, 296,504 states) and the document-model result (304,784 paired
  states, zero gaps and mismatches, with graph, document and checker
  digests). The specification links the receipt for step one and your audit
  for step two.
- Paper reading copy: recompiled with Tectonic from the paper sources of
  `a5406ae`, which already include your count definitions in the appendix
  (22 pages, no warnings). `paper/README.md` names that snapshot and says the
  commit adding the PDF changes no paper source.

## NP3 — support target in the diagrams: done

`marked_target` now marks, for 4.3, 4.4 and 5.1, the support mating square
of the finishing-table row whose cage lock square lies on the queen's rank
(one-rank cage) or file (one-file cage). The queen's lock square is never
marked. The Knight Push companion was rebuilt (16 pages). Thirteen diagrams
changed, and I decoded every ring from its SVG: b6 in the rank games, f2 in
the file games and f7 in the 4.4 entry case, each matching its table row.

## Checks after these changes

- Document gates: links in 777 governing documents resolve.
- Companion check: 16 illustrated games, 139 White choices and rule labels
  match the current controllers; all 20 Knight Push rules covered; false-label
  control rejected.
- Live checks: Knight Push document model, rule forms, unused definitions,
  move-choice markers, Knight Push finishing and symmetry, and example games
  pass (6 of 6).

No new full-domain measurement of the adopted method was needed: nothing that
affects play changed.
