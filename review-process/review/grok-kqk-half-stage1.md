# Grok KQK half-board first-stage receipt

Received reading/source/tests/access snapshot commit:
`92bf8d47039585201ab2daf1a540fa8f51f79e46`.
Candidate instruction/source commit: `0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Candidate and current runtime source identity: `cb118d80c3a47924`.
Independent selector raw SHA-256:
`c77129a7e317573827ecea71d06b94ce9dbb817feacaf57030b06cfaf668bc1b`.
Codex, 2026-10-20. Receipt, source spot-checks and geometric assessment only.
No patched build, selector execution or exhaustive mating measurement is claimed.

## XH1–XH3 — Keep three declared readings distinct

- XH1: the approach square must satisfy the written knight geometry; if no
  square does, FR6/FF6 supplies nothing and the existing wait rule is scanned.
  The report does not demonstrate that the distinction is reached by a full
  ordinary method line after earlier priorities have been applied.
- XH2: FR1/FF1 considers every legal unattacked queen move to a smaller cage,
  filters corner-knight destinations before minimization and retains every
  minimum-depth choice. The code does not restrict this to an orthogonal slide.
- XH3: a scanned Z6 requires the queen on a cage lock, while an explicit Z6
  continuation tries the table mating square even off the lock. This scan-only
  guard is an interpretation not stated in Z6's own sentence. Z5's already-on-
  support case redirects in the same turn and is labelled Z5->Z6. No complete
  reachable witness establishes an actual difference yet; preserve it for
  measurement instead of silently correcting it or assuming equivalence.

Grok stores continuation, direction and the original corner. The blocked lock
is recovered from our king's unchanged square after Z3, rather than stored in
another field. B1's independent minima, S3's two directions and B2's deferred
cage check agree with its declared reading in the inspected code.

## XH4 — The B1 hypothetical does not establish a missing playing rule

Grok reports zero B1 replies losing the cage in its own local census. A safe
rank cage cannot be lost to a legal Black king step: our king is off the
queen's rank, the queen controls that entire boundary, Black cannot step
across it, and B1's destination condition prevents capture of the queen on
that reply. Reflect for a file cage. Thus the proposed no-cage PHASE2 case
is not established as reachable and does not justify adding a fallback.
No adopted instruction or production controller was changed.

## Access, checks and next stage

Four original artifacts and both inputs are retained byte-for-byte. The
reported input files match the frozen initial ZIP. Source and test syntax
parse without execution. The receiver did not run the reported 26 tests or
placement/reply census, or play games. Those received counts establish no
full-game mating result or human-usability claim.

The access record discloses model/version uncertainty, unknown prior-session
history, empty memory indexes, skill metadata and same-session compaction.
The complete tool trace and compaction segment were not supplied. Access
history remains self-reported. Permanent artifacts, identities, detailed
findings and next steps are in `decisions/kqk-half-independent-2026-10-20.md`.
Give only the existing measurement prompt next, preserve the selector and
reading, and freeze results and draw checks before author-code comparison.
