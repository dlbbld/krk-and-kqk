# Consistent manoeuvre step names

Daniel approved the following table and requested implementation and publication
on 2026-11-17. This updates the earlier step names adopted the same day.

| Manoeuvre | Step 1 | Step 2 | Step 3 |
| --- | --- | --- | --- |
| KRK half-board 0.1; quarter-board corner task A | Prepare rook waiting move | Rook waiting move | Rank mate |
| KRK half-board 0.2; quarter-board corner task B | Prepare rook waiting move | Rook waiting move | File mate |
| KRK half-board 2.R5, after refusal | Rook waiting move | File mate | |
| KRK half-board 2.F5, after refusal | Rook waiting move | Rank mate | |
| KRK quarter-board 3.2 | King to shrink target | Shrink with rook | |
| KRK quarter-board 5.R2 | Rook waiting move | Rank mate | |
| KRK quarter-board 5.F2 | Rook waiting move | File mate | |

The single-move corner task retains Rank mate or File mate. Rank/file describes
the line on which the rook gives mate. No playing instruction changes.

## Implementation

Update the step headings, program labels, companion builder and generated
companions, paper appendices, printing copy, rule-numbering guide and current
label/continuation checks. Preserve original review evidence, historical checkers
and PGN source pins. Exact quoted-label normalization in the companion checker
permits only these approved renames before its existing source comparison.

The first moves of quarter-board 3.2, 5.R2 and 5.F2 retain their existing
shorthand numbers and now print their step names. Their parent rule headings
remain Shrink with king and rook and Wait and mate. No rule or step is renumbered.
The surface checker reads the first-step name from the document for those three
labels and checks explicitly numbered step names against their headings.

## Verification

The implemented source was committed as `ef81c0c` before the final surface and
companion checks. Runtime source identity: `f22ca3c8c77ccf8d`.

- Compared with `44f4c06`, the four changed Rust files differ only in quoted
  label strings (8 in half.rs, 14 in quarter.rs and one in each quarter-board
  experimental wrapper). All other source text is identical. In both method
  documents only the numbered-step headings changed.
- Rust formatting and all 141 Rust tests pass under Ubuntu/WSL. The release
  binaries build successfully in the separate target/wsl-tests directory.
- All 132 Python tests pass across the suite run and focused rerun. The first
  Windows run used the older native binaries and failed two expected-label
  checks; all three half-board example tests pass against the rebuilt WSL
  binaries. This is Linux/WSL validation, not a fresh native Windows run.
- The method surface check passes for all six methods, including names,
  continuation text, instruction exports, generated appendices and its negative
  controls. Additional checks reject a swapped half-board File mate/Rank mate
  label and the obsolete quarter-board King step label.
- The existing illustrated-game checker passes all 44 games and 326 White
  choices against the current controller, including legality, mate endings,
  draw history, original source pins and the false-rule negative control.
  The first attempt detected an older linked debug library; explicitly building
  the library and relinking the checker resolved that identity mismatch.
- Article document checks and the document/link dependency gate pass. Both KRK
  companion PDFs, the three-method printing copy and the paper PDF were rebuilt;
  the affected pages were rendered and inspected.

This is an editorial development change, not a new exhaustive measurement or
independent review. Original review artifacts and source pins remain intact.
