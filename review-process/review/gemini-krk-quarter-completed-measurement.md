# Gemini KRK quarter-board completed measurement

Received artifact commit: `bf249a38e1cbcfa887414776ac2d36ad4371eedb`.
Original instruction/source commit: `ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`;
candidate runtime source identity: `5aea58a16fad4193`.
Receiver checker commit: `c30d7c575aef3c9f5718b339b2080af816894b38`.
Current production runtime identity: `01a53fb57392c40c` (unchanged in this review).
Codex, 2026-10-20. Frozen independent artifacts, not a patched method build.

## GM1 — Successful reported measurement

Gemini reports all 175,168 legal starts mating under every permitted choice
and reply, maximum 36 White moves and mean 4,371,608/175,168. These match the
author controller's measured maximum and mean. The unchanged independent
selector and reading are frozen with the report. The reported state count is
294,296; differing method-memory encodings prevent comparing node counts as
if the implementations used the same state representation.

## GM2 — Revised analyzer checked; original run provenance still needed

The received harness raw hash is
`6b39a70772dcfaeeea7a930c0477a36cebe408bc9d1deeba4e7ba36cb4599f5d`,
different from the earlier harness. The new analyzer detects the old MH1
third-occurrence witness and agrees with independent exhaustive history
enumeration on 256 small DAGs for repetitions on both turns.

MH2 numeric statistics after a losing choice and MH3 cyclic-root reporting
KeyError still reproduce. Neither is a demonstrated defect in the reported
all-successful acyclic run. The earlier pinned checker/results stay unchanged.

The report supplies no run-harness hash, raw stdout, full machine result or
stage-two access addendum. Obtain these rather than certifying the original
run's exact provenance from the report alone. The earlier harness feedback
was prepared locally and was not sent by the receiving assistant. Daniel
explicitly confirmed on 2026-10-20 that he never provided the three-issue
feedback to Gemini either. The harness revision occurred without that feedback
from either participant. A complete stage-two access history remains outstanding.

## GM3 — Concrete lines independently replayed

The 36-move longest PGN and both twofold examples replay legally against the
frozen selector, with every White move accepted under its stated rule, and
end in mate. Gemini correctly remembers restoration after R3: Kb4/Rc3 against
Kb1 gives Kb3 Ka1, Rc2 Kb1, Rc3 Ka1, Rc1 mate. This avoids the temporal-memory
failure reproduced in Grok's original implementation.

Two board occurrences are not a chess draw. The report's strict no-twofold
cohort is supplementary, not a replacement for standard-chess success. Its
complete length-distribution arithmetic is consistent. Full-domain counts
and zero threefold draws have not been independently rerun by the receiver.

## Follow-up and scope

Permanent artifacts, identities, reproduction and limits are in
`decisions/krk-quarter-independent-2026-10-19.md`. On 2026-10-20 Daniel accepted
Gemini's feedback as confirming and closed this round. No further Gemini
follow-up is requested; its provenance-request and source-comparison tasks are
removed from the active work list. The prepared follow-up is retained as a
historical artifact. The missing provenance and unperformed comparison remain
documented limits, not newly completed checks.

No instruction or production controller changed. The original packet predates
the accepted R3 manoeuvre presentation and Q3 wording; a blind review of that
revised text remains separate. These checks do not establish human usability.
