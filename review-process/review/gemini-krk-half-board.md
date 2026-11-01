# Gemini/AGY KRK half-board independent review

Candidate commit: `6255fe187a0732a7cf51142f736231f7d09d9383`.
Associated author runtime source identity: `c3c95484962c1848`.

**Development review in progress — no final correctness, equivalence or
publication-readiness verdict.** Date: 2026-11-01. Core method only; optional
optimization excluded. This report is the coordinator's account of the external
Gemini review, not another independent AI opinion.

The permanent [review record](../../decisions/gemini-krk-half-review-2026-11-01.md)
retains candidate/input identities, isolated workspace and model transport,
frozen artifacts, sanitized tool traces, original hashes and limitations.

## Independent reading, derivation and games

The qualifying initial reading used a fresh Gemini/AGY profile, context and
filesystem namespace, with only the instruction excerpt and generic review
prompt as method inputs. Author code, tests, history, prior reviews and
measurements were not mounted. Argon High was unavailable through quota;
Gemini 3.8 Flash High was the standing-policy fallback. This is one review,
not two independent reviewers.

The prose reading, selector, five games and player-obligation account are
frozen before measurement. The selector's raw SHA-256 is
`88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4`.
Ordinary python-chess replay verifies legal starts, moves, replies and terminal
mates in all five games (10, 11, 7, 3 and 6 White moves). This sample replay
does not establish universal success or instruction equivalence.

## Findings and current dispositions

- **G1 — initial stalemate allegation: withdrawn by the reviewer.** Gemini
  initially said White Kb6 with Rh7 against Ka8 stalemates. During its own
  implementation it corrected the chess error: b8 is legal, and after Kb8,
  Rh8 is mate. The original account and separate erratum remain retained.
- **G2 — optional-rule references in the core-only excerpt: unresolved
  presentation finding.** The numbering note mentions 2.R0/2.F0, which the
  deliberately core-only excerpt excludes. This is not demonstrated failure
  of a core playing rule.
- **G3 — king-approach definition boundary: unvalidated allegation.** Gemini
  questioned its adjacent-rank/file condition. Whether that boundary leaves
  any reachable application undefined remains for complete measurement and
  subsequent comparison; the prose concern alone does not establish a gap.
- **G4 — rook-only phase one: design question, not a demonstrated failure.**
  Gemini notes that phase one moves only the rook. Complete coverage is still
  needed to assess its consequence; the observation alone is not a gap.
- **G5 — capture risk after the opposition check: unvalidated allegation.**
  Gemini asks whether 2.R4 needs a safety clause. No reachable capture witness
  has been demonstrated. Existing priorities and every Black reply must be
  checked before proposing an additional obligation.
- **G6 — tie wording and player burden: presentation recommendations only.**
  Gemini suggests reinforcing the separate minima in 1.1, the approach-square
  boundary and the numbering note. Its per-phase inventory covers checking
  priorities, hypothetical rook moves, choosing and remembering direction,
  recalculating the approach square and following named continuations.
- **T1 — measurement harness acceptance: open infrastructure work.** The first
  harness has a placeholder full command. The second passed its 15 controls
  after edits but can retain a successful witness for a failed root,
  and has incomplete resumed aggregation/output. The third version's 18
  controls pass, but a further committed ordinary-chess control demonstrates
  an invalid cached audit witness after re-rooting. All versions are frozen;
  a focused fourth version passes 23 isolated controls and the additional cache
  test. These are defects in review
  instrumentation, not evidence of a playing-rule defect. The permanent record
  also corrects a coordinator objection based on an in-progress v2 file.
- **T2 — original independent implementation permits rook capture.** With
  White Ka1/Ra2 against Black Kd1, Gemini's selector permits Rc2 Kxc2. Its
  rule-1.1 guard test counts any White attack before moving, including the rook
  itself. The prose explicitly says our king guards the square. The two retained
  partial runs examine 696 and 667 starts and report 56 and 51 failures; their
  prefixes overlap and their totals must not be combined. All selected failing
  witnesses lose the rook. Gemini confirms the coding error against its own
  reading. A separate revision changes only the king-guard test, passes 24
  isolated controls and the additional cache test. Its complete measurement
  succeeds from all 175,168 starts, maximum 47 White moves, exact longest-line
  sum 3,851,008 and mean 21.984654731457802, with no reported audit violations.
  Results and integrity checks were committed before author-code exposure.
  Original source and failures remain
  preserved. This changes no adopted method or production controller.
- **T3 — reviewer narrative errors require source-based triage.** Gemini's
  revision report invented a rank/file priority and exception text and supplied
  a wrong reading hash. Its separate erratum retracts these. The measured code
  contains no such priority. Coordinator-verified source bytes and literal text
  govern this review; unsupported line/provenance claims and the addendum's
  inaccurate network-isolation claim are not accepted. The provider stream
  interrupted after saving both addenda; that ERROR remains recorded.

## Scope still pending

The original failed prefixes and a slower revised partial run are retained;
their all-start maximum and mean remain undefined. The separately revised full
run is complete. The subsequent code-aware comparison is in preparation, using
only the pinned author archive. No complete-equivalence verdict is possible
before paired-state candidate, reply and successor-memory comparison with its
machine-readable coverage. Initial prose findings and measurement failures
must remain visible through that stage.

The player-burden account is an AI prediction. Practical usability has not
been tested. No adopted playing instruction or production controller has
changed during this review.
