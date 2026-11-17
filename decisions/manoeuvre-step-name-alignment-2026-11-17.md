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

Validation is pending the committed source snapshot. This is an editorial
development change, not a new exhaustive measurement or independent review.
