# KRK half-board: move startup handling into phase one

Reviewed base commit: `c65ce4dac2c7c1405ae5d0000c984951100cc3c0`.
Production runtime source identity: `1785c5ee1ee72bd7`.
Experimental checker commit: `53c674d0eb8a7ec6e0c27d0ac2295a30f661388b`.
Code-aware assessment, 2026-10-28; no playing change adopted.

## Verdict

Both proposals are sufficient. Prefer the clarified B0 move to the opposite
empty edge line, followed by ordinary B1. No additional playing correction
was needed in either experiment.

| Proposal | All legal starts mate | Core maximum | Optional-optimization maximum |
| --- | --- | --- | --- |
| B1/B2 stalemate exclusions | 175,168 / 175,168 | 47 | 31 |
| B0 empty-edge preparation | 175,168 / 175,168 | 47 | 31 |

Deleting phase zero alone fails in 48 starts. The exclusions must remove
stalemating candidates before B1 minimizes depth and before B2's availability
is determined. B3/B4 require no added exclusions. All successful experiments
pass complete independent chess replay and both-turn repetition checks; mate
occurs only under the existing FR4/FF4 endings.

## Daniel's clarified B0

Use the existing special-position geometry inside phase one, whose entry
remains "there is no rook half cage". With Ka3/Rb5 against Ka1, play Rh5,
not the old sequence's Rc5. After the forced ...Kb1, B1 can make the cage
with Rh2. Reflect the move for the other edges and rank/file orientation.

B0 continues directly with B1; B2/B3/B4 restart at B0. Every reached B0
has a unique legal Black reply and the next White rule is B1. There are
48 such reached states in each variant, and B0 occurs at most once on any
path. No extra memory flag or guard is needed.

The two-exclusion alternative also works. From Ka3/Rb5/Ka1, Rb2 stalemates
under unguarded B1; after rejecting it, B2 must reject Rb8 as well. Rh5
remains available. The adopted method has not acquired either filter.

## Opinion about playing

B0 is the clearer organization: a single positive preparation followed by
ordinary cage-building, with no three-move startup sequence and no extra
stalemate rejection in two searches. The geometric condition still needs to
be recognized. Its practical advantage is limiting that recognition to the
cage-building phase; it is no longer a separate startup obligation.
This is a prediction, not evidence from actual human practice.

On adoption, provisional B0 would become B1 and old B1–B4 would become
B2–B5. The new preparation continues with new B2; new B3–B5 restart at
new B1. The current documents and production controller remain unchanged
pending Daniel's choice.

The [permanent research record](../../decisions/krk-half-phase-one-options-2026-10-28.md)
retains full scope, exact experimental identities, reconstruction evidence,
raw results and logs. No independent AI review or publication readiness is
implied by these implementation experiments.
