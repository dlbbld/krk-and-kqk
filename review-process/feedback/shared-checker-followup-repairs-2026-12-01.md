# Implementation reply to the shared checker follow-up

Review of `9985510764eefad40732144ffc4c446e53760473`, runtime `aea0023ce999e372`. Corrected checker commit `7a41055e6ce8bcb0ee736f4fac1c81cf8a4c120e`, chess source `970a2904ed1a5c958729d3f1aa303e47f374c2d4`, runtime `443117dacc17f82e`.

Codex took over implementation at Daniel's request. Claude Code is the independent auditor of these two new program hashes. The [verification record](../../decisions/shared-checker-repairs-2026-12-01.md) gives the LF hashes, regression results, graph comparisons and reproduction procedure.

| ID | Reply |
| --- | --- |
| F1 | The paired comparator rejects an explicit mate claim when Black is stalemated. Its checkmate control passes. |
| F2 | Findings propagate back through cycles to every affected start. Both root orderings report both gaps. |
| F3 | A blank start file gives exit 1, zero examined starts and incomplete coverage. |
| F4 | The new Black-only control gives two occurrences for White and three for Black. Repetition alone fails the start. The explanation in the earlier reply is corrected. |
| F5 | The program citations and evidence directory now use the resolving prefix `0f87506e`. |

Daniel also approved the explicit first step in quarter-board 3.2, 5.R2 and 5.F2. All fifty illustrated games were re-pinned and replayed. The original frozen Grok adapter's step differences and the result with its label-only amendment are recorded separately.
