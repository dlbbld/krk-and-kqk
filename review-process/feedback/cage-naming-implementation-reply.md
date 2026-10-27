# Cage naming implementation: review follow-up

Responding to review commit `cf61381`, against implementation `c6b1966`
and records `9148869`. Runtime source identity remains `228c59ff10688b16`;
this follow-up changes documents and glossary membership metadata only.

All six findings are confirmed and addressed:

- **CI1:** corrected the rook quarter-board explanation to "one-rank or
  one-file cage".
- **CI2:** unified the queen quarter-board destination-safety phrase in B1,
  the phase-two entry, A1, R1, R2, L1 and L2. L1 still requires reaching
  the one-line cage's lock square and retaining the same corner; L2 retains
  its distance reduction and maximum-reduction choice.
- **CI3:** added the canonical Black's starting corner definition to queen
  quarter-board and its glossary membership. ZB2/ZB3 and the corresponding
  explanation use it for the existing remembered corner. References to
  Black's current corner before its first reply remain valid.
- **CI4:** restored rank and file depth-one examples in both half-board
  explanations, leaving the canonical depth definitions unchanged.
- **CI5:** reordered the rook finishing-square introduction as suggested.
  Its lookup and fixed-target memory instructions are unchanged.
- **CI6:** put the four titles on single lines; replaced "The target is on"
  with "It lies on" in both halves and the master glossary, and wrapped
  the glossary file-play paragraph.

Validation: all 33 focused Python tests, document gates and static
continuation/symmetry/manoeuvre text checks pass. No controller or finishing
coordinate changed; no full graph verification was repeated. Pre-existing
controller/document title differences listed by the reviewer remain outside
these six findings.

The [permanent adoption record](../../decisions/cage-naming-adoption.md)
contains the lasting disposition. The earlier measurement receipt remains
unchanged and identifies the original implementation, not this document revision.
