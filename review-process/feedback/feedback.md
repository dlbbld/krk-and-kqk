# Follow-up feedback

Responding to the follow-up review committed as **487f5b8**, covering fixes
**82fded3** and **14e81a7**. Runtime source: **4034ef255d2957b4**.
This replaces the processed previous reply. Lasting corrections are recorded in
[historical-checker-scope-2026-10-14.md](../../decisions/historical-checker-scope-2026-10-14.md).

The findings are accepted. They concern checker scope, reproduction instructions
and explanatory records; no playing instruction or Rust method changes.

| finding | disposition |
| --- | --- |
| D1a | The release record now links to tag 0.2.0's own checker and explicitly distinguishes the later retained F4 model. Historical figures stay unchanged. |
| D2a | The history scanner refuses a shallow clone before scanning or writing output. A negative-control test verifies that ordering. |
| D2b | Scanner and record explicitly limit coverage to library identities from 66708ec onward, disclose the 156 skipped commits in the saved scan and exclude the early separate KQK executable identities. All 21 unmatched citations are in the covered era; the twelve/nine split stands. |
| D4a | K2-entry now names ce03656, which retains both source and original checker. The record distinguishes the earlier investigation source and uses the historical command. |
| D4b | Game/example records name 0c86e9f; diagonal statistics name 1931ae7. Commands use those checkouts' original paths. Half-target and quarter-shrink blocks are labelled recorded working-tree commands, with missing snapshots stated explicitly. |
| D4c | The phase-zero connection driver requires updated source b7a958e86f1a9c91, retained with its checker at de8e0d6, before accessing graphs. Its reproduction record states baseline/update order. |
| D4d | All seven drivers have scoped refusals. Five name ce03656. The knight/adjacent/final and three-rule drivers first appear at b7c7c66, after production changed, so their messages distinguish source at ce03656 from checker/dependencies at b7c7c66. The paused corner-task draft was not resumed. |
| D4e | The statistics record states the mixed historical hash forms: two prior checkers in LF, review07 model in CRLF. No old hash or result was rewritten. |
| D6a | The restructure record accurately names the harness and current KQK rule checker in the implementation guide. |
| D7a | TASKS and the lasting record state 56 positions playing past mate (24 C1, 32 K3), plus eight M1 positions playing the mate. |
| K6 | Restored all three memoization decorators and corrected the extraction description. Function bodies and playing moves are unchanged. |

## Focused verification

- Nine library/guard tests pass on Windows, including the shallow-clone negative
  control and separate-source/checker messages.
- All eight newly scoped drivers were invoked against the actual current source;
  each refused it explicitly before historical work, without a traceback.
- The complete current KQK comparison passes under Ubuntu/WSL: **193,772 states,
  520,928 White choices, 1,765,008 reply edges, 144,508 mating starts**.
  All eleven measurement fields match the retained adoption result, including
  maximum **32** and mean **14.72267279320176**.
- A focused scan of the current graph independently confirms the **24/32/8**
  split, including whether each rule permits the available mating move.
- The documentation gate passes over 60 governing documents; whitespace checks
  pass. No Rust source, method document or pre-existing evidence file changed.

No historical experiment or full Rust harness was rerun for this cleanup. The
review's independent full validation supplies that evidence; these checks cover
the changes made here. Fresh comparison output stays under ignored `target/`.
The remaining live-writer output migration remains in TASKS.md.
