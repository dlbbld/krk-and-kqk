# Round two summary: independent AI reviews of all five methods

Coordinator: Claude Code (Opus 5.5), 2026-10-23 to 2026-10-24, on the iMac. Method text
frozen at `5601f5c`. Packets were built from `97b67fa` (KRK half-board) and `9518a6d` (the
rest), with identical stage-one and measurement inputs. Author build: `6eb2a791663519e1`.
Per-method detail is in the intakes:
[KRK half-board](round-two-krk-half-intake.md),
[KRK quarter-board](round-two-krk-quarter-intake.md),
[KQK knight approach](round-two-kqk-knight-approach-intake.md),
[KQK half-board](round-two-kqk-half-intake.md),
[KQK quarter-board](round-two-kqk-quarter-intake.md).

## Reviewers and isolation

- **Gemini 3.8 Flash (High)** through AGY 1.4.6, effort high. Daniel chose Flash because the
  Gemini 4 Argon quota was exhausted.
- **Grok 4.7**, Grok CLI 1.0.67, effort high.
- Both ran as a separate macOS user `reviewer`, which cannot read the repository or the
  coordinator files. Each had a fresh workspace and session per method, with tool memory
  cleared between methods and web/X search disabled. Grok ran in a kernel sandbox; AGY
  had a terminal sandbox plus deny rules. The sandboxes were tested so that neither
  reviewer can read the other's workspace.
- Every stage was frozen with SHA-256 lists before the next prompt. Each stage got one
  recorded line of instruction. The only other input was one recovery message after a
  sign-in failure (KRK quarter-board).

## Results

| Method | Starts | Max / mean L(s), author | Grok frozen vs author | Gemini frozen vs author |
| --- | --- | --- | --- | --- |
| KRK half-board | 175,168 | 47 / 21.982189 | 0 of 314,640 states differ | 19,308 differ (B1 coding error); corrected run 0 |
| KRK quarter-board | 175,168 | 36 / 24.956933 | 0 of 296,384 | 584 differ (re-checks phase zero mid-game) |
| KQK knight approach | 144,508 | 33 / 15.516567 | 0 of 288,832 | 0 of 288,832 |
| KQK half-board | 144,508 | 47 / 19.258090 | 0 of 249,552 | 0 of 249,552 |
| KQK quarter-board | 144,508 | 37 / 15.537493 | 0 of 293,896 | 488 differ (B2 conditional continuation) |

"States differ" means mismatching White candidate sets in the coordinator's joint walk
of the frozen selector and the author's graph. Black replies and successors were also
compared.

## What this shows

- **For every method, an AI working only from the text derived a selector that behaves
  exactly like the author's controller.** Grok did so for all five, Gemini for two, and
  Gemini a third after correcting its own coding error.
- **Every Gemini difference traces to Gemini, not to the wording.** In each case the text
  is explicit (B1's "our king guards", the phase-entry convention, B2's conditional
  continuation), and Grok's reading of the same text matches the author.
- **No DEEP RED mismatch, gap or one-move-claim violation occurs in play from a legal
  start, in any method, for either reviewer.**
- **Off-tree findings exist only under imposed memories**, for example KRK half-board
  FR4/FF4 mate sentences and the KQK half-board ZB4–ZB6 cases. The `(*)` note limits its
  claim to "positions reached by following the method", so these do not contradict the
  text. No method correction is proposed.

## Code-versus-text finding

- **K1 (KRK half-board).** After a non-edge FR4/FF4 check, `src/krk/half.rs` restarts at
  FR1/FF1, where the text says "continue with FR3/FF3". This changes no move on the reached
  tree. Correcting code to the approved text is ordinary implementation work, deferred
  because the round was frozen.

## Usability predictions worth testing with people

These are AI predictions, not observations of learners:

- Grok, in all KQK methods: the main burden is remembering whether the last instruction
  was "proceed to phase N" or "continue with rule R", especially after conditional
  continuations (C1, B2, F2, F4).
- Gemini's two reading errors, re-checking phase zero mid-game and following "continue
  with B1" after B2 made a cage, are plausible human mistakes of the same kind.

## Process lessons

- The machine-readable comparison record (adopted during the round, `9518a6d`) fixed
  unsupported equivalence verdicts. Gemini went from "complete equivalence" from lengths
  only, on KRK half-board, to correct verdicts on every later method.
- AGY's terminal sandbox cannot write into its workspace, so Gemini works in `/tmp`, which
  Grok's sandbox can read. The coordinator staggered stage three and cleared Gemini's
  `/tmp` scratch during Grok's blind stages. Audits show neither reviewer read the other's
  files.
- Grok's sandbox initially blocked its sign-in token refresh. This is fixed in the
  `review` profile.
- xAI returned HTTP 500 errors twice overnight; Grok recovered by itself.
- Grok takes about 2–3 times as long as Gemini per stage; the round took about 13 hours.

## Open

- Decide which of the 3.6 GB of raw evidence goes into `decisions/evidence/`, with a dated
  record under `decisions/`.
- Fix K1 in `src/krk/half.rs` once the round is closed, if Daniel agrees.
- The publication gate still needs actual human practice and Daniel's readiness decision.
  These AI reviews do not establish human usability.
