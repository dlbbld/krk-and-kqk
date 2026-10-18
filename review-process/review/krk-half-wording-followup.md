# KRK half-board wording follow-up

Reviewed documentation commit: `1b8f66743d8ebd8e3764db37e94ee1395a081a2b`.
Runtime source identity: `5aea58a16fad4193` (unchanged).
Reviewer: Codex. Date: 2026-10-19. Editorial follow-up to Claude Code's W1–W3.

- **W1 — Accepted and stated in The words.** The king target is defined only
  when Black is on the rank immediately next to the rook's rank in rank play,
  or the file immediately next to the rook's file in file play. Its existing
  location is unchanged. This clarifies the definition's domain, without
  adding an entry test or changing rule priority. Claude's recorded reachable
  state check concerned the earlier reviewed source; it is not rerun here.
- **W2 — Antecedent made explicit.** The current FR5/FF5 still said "both
  differences". They now name the rank and file differences to the target,
  with the order transposed between rank and file play. No king step changes.
- **W3 — Physical-distance terminology aligned.** Use farthest for the most
  distant endpoint in FR2/FR3/FR6 and FF2/FF3/FF6, including the corresponding
  waiting explanations. Farthest and furthest are both valid; farthest makes
  the physical-distance meaning explicit. Comparative one-rank/one-file
  farther movements in Q1/Q2 remain unchanged. The previously tracked FF2
  annotation is outside this wording change and remains.
- **Validation.** Written continuations and rank/file mirroring pass, with
  only the already tracked FR2/FF2 annotation asymmetry. All six instruction
  export tests, documentation links/dependencies and whitespace checks pass.
  Runtime source is unchanged; no new graph measurement is claimed.

The lasting clarification is recorded in PROJECT_DNA.md and the method document.
Historical review/model artifacts and frozen input packets are unchanged.
