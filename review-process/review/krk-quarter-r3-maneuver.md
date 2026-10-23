# KRK quarter-board: accepted R3 two-move manoeuvre

Reviewed instruction/controller commit: `c0054b68d65d974de3816772775a48009030566d`.
Runtime source identity: `01a53fb57392c40c`.
Baseline commit: `a91bdca77ffb6279874d88dd9f269ef081852f67`;
baseline runtime source identity: `5aea58a16fad4193`.
Codex, 2026-10-20. Results describe the committed build, not a patched variant.

## R3-1 — Implemented as accepted

R3 now contains the king move to a shrink target and, after Black's reply,
the compulsory guarded rook move that re-establishes the cage. The former
standalone R2 is removed. The rook step is labelled R3.2 in game output;
the remaining rule numbers stay unchanged. Its former conditional continuation
now belongs to the completed manoeuvre.

The controller explicitly remembers the pending rook step. It does not
re-enter phase three or test historical cage existence between the two moves.
The original independent-review packets and implementations remain frozen.

## R3-2 — Verification

The complete graphs before and after adoption agree after only the accepted
rule-label and memory-field renames. The independent chess-library replay and
the all-five-method continuation audit are recorded permanently in
`decisions/krk-quarter-r3-maneuver.md` with exact source and checker identities.
The graphs have 180,048 nodes and 2,603,496 reply edges, with zero differences
after mapping. All 175,168 legal starts still mate under every permitted
choice and reply; the maximum remains 36 White moves. The continuation audit
checks 5,280 R3 and 6,632 R3.2 reply edges with no manoeuvre errors.

All 18 relevant Rust tests pass under Ubuntu/WSL, including every Black reply
for five R3 witnesses in all eight orientations. One witness is Grok's failing
restoration position. Three continuation negative-control tests and six
instruction-litmus tests pass. Native Windows executable validation was not
performed because of the existing Smart App Control limitation.

These checks establish implementation consistency and unchanged permitted play.
They do not replace a fresh blind reading of the revised instructions or human
practice evidence. The next independent packet is tracked in TASKS.md.
