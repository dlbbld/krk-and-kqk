# Response to review05

`review05.md` reviews 7c707ae. This response reads the current instruction
document, `src/quarter/instructions.rs`, Quick helpers and the production
all-choice measurement path. The historical review is preserved unchanged.
No harnesses, measurements or replay commands were run.

| Finding | Current disposition |
| --- | --- |
| R5-1: startup check absent from audit | Resolved in the current path: `QuarterPlay::new` recognises Quick once; `quarter-free` assigns Quick root values separately from its ordinary graph. C/B Q1 tasks are resolved completely by `solve_quarter_acts_worst`. The older `krk_daniel full` remains a representative, board-only diagnostic and does not verify the complete current method. |
| R5-2: shrink compares box area | Resolved: R1 requires `cage_after` to return a strictly smaller cage. No `box_area_k` comparison participates in the current ordinary instructions. |
| R5-3: undocumented keys narrow free choices | Resolved: C1 retains all smallest cages (or all protected destinations if none cages); B1 retains every protected rook cage; R1 retains every protected shrink. Results are deduplicated without imposing a choice key. `quarter-free` requires every allowed White choice and every Black reply, taking their longest line. |
| R5-4: incompatible cage definitions | Resolved for current play: C/B/R/P all use `cage_after`. The instruction definition includes the walls and rook square when excluding our king, while size excludes the walls. The draft is explicitly marked historical. The separate `cage_size` helper is retained only for diagnostic selectors and is labelled accordingly. |
| R5-5: unstated non-reducing king fallback | Resolved: the old rule 7 fallback is absent from current instruction selection. R2 and PR2/PF2 explicitly permit nearest legal steps; a named rule with no move returns an empty set rather than a later fallback. |
| R5-6: incomplete finishing shape | Resolved: connection precedes ordinary finishing. FR/FF require the king target and recognise the post-wait continuation. Both rank and file cages are specified, and all eight geometric orientations are implemented. |
| R5-7: unstated furthest push and phase decline | Resolved: PR1/PF1 explicitly say as far as possible while leaving at least two squares. PR2/PF2 follow when no shrink exists. P does not fall through into a different ordinary phase. |
| R5-8: loose waiting selector | Resolved: current FR2/FF2 supply the prescribed one-square waiting move, followed by the finishing mate. The loose old rule 9 selector is confined to `quarter_legacy`. |
| R5-9: counts do not close | Resolved: the current method document does not present the old nine-row count table or its incorrect sum. Its results are identified as prior measurements. No replacement counts have been invented. |
| R5-10: stale/history source comments | Confirmed and fixed here: removed the stacked obsolete rule/header/F commentary and development narrative from `quarter.rs`; condensed comments in `half.rs` and the extracted KQK code. Kept only concise technical documentation and links to the current instructions. |

Findings R5-1 through R5-9 concern code or text replaced before this response.
Their current disposition is established by inspection, not a fresh exhaustive
run. Diagnostic implementations are retained without presenting their old
rules as current instructions.

The review's proposed measurements M-1 through M-3 concern its reviewed
revision. The current method has different instructions and a different
measurement path. Fresh results would require the current all-choice audit;
the user's prohibition on harness execution remains in force.

The KQK module extraction and its compilation/source-comparison evidence are
described in [kqk-module-extraction.md](kqk-module-extraction.md).
