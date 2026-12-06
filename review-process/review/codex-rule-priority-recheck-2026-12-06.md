# Codex recheck of the rule-priority checker

Reviewed commit `30fa41dc59a64652d5b91e974c4afe7762135c35`.
Chess runtime source identity `443117dacc17f82e`.

**Approved.** The three findings from the verification checker audit are
closed. The revised checker rejects a wrong direction in a direct
quarter-board corner mate, an undefined earlier predicate and an
unrecognized rule or step ID. It still recognizes the listed continuations.

All 13 focused tests passed. The three graph reports matched the committed
reports over 625,276 decisions. All 432 quarter-board corner entries had the
expected branch and direction. Separate old-versus-new controls covered
eight legal symmetries under both calling rules, an undefined predicate,
and a valid continuation mixed with a fabricated step. The checker and
regression tests are the only executable files changed by this repair.
The [permanent record](../../decisions/checks-for-all-three-methods-2026-12-05.md#rule-priority-tightened-6-december)
has the verification details.
