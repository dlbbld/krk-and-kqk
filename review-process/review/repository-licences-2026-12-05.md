# Repository licence review

Reviewed commit `4a9014080d31cf4dfc9461f89c980600b1f801fa`. Chess runtime source identity `443117dacc17f82e`, reproduced from the 17 source files. This review covers the licensing commits `b2cb4b6e` and `4a901408`.

## L1. Make the artwork notice travel with standalone downloads

`LICENSE`, lines 48–51, credits Colin M. L. Burnett, names python-chess as the source, and excludes the pieces from the project's CC BY grant. The three HTML books and the paper also credit him. They name GFDL, BSD and GPL but give readers no direct artwork licence notice. A reader distributing a standalone PDF under the BSD option needs the copyright notice, conditions and disclaimer. The project's GPL text and the CC BY link for the prose do not supply that BSD notice. [python-chess artwork credit](https://python-chess.readthedocs.io/en/stable/svg.html) · [Original king artwork and licence options](https://commons.wikimedia.org/wiki/File:Chess_klt45.svg#Licensing)

Choose and document the artwork licence option used for redistribution. A practical choice is the upstream three-clause BSD option. Include its attribution, conditions and disclaimer with the source distribution and with each independently distributed book or paper, for example in the credits. Preserve the existing distinction between the pieces and the author's diagrams and text.

## Verified

- The top-level licence notice and README assign GPL-3.0-only to the software and CC BY 4.0 to the written work. The software scope explicitly includes the checkers, tests and Lean proofs. Cargo declares GPL-3.0-only, and the bundled GPL text matches the licence body in Ashlar Chess.
- All three HTML books identify Daniel Bächli, link to CC BY 4.0 and distinguish the artwork. The compiled paper credits Burnett on PDF page 11 and states the project licence split and artwork exception on PDF page 12.
- The project decision records both licences for a repository deposit and CC BY 4.0 for a paper-only deposit. Zenodo supports mixed-licence records. The deposit metadata and the final three book PDFs remain to be checked when those artifacts exist. [Zenodo licensing guidance](https://help.zenodo.org/docs/deposit/describe-records/licenses/)
