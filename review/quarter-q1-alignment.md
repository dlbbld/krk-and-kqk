# Quarter-board Q1 alignment

This records the Q1 alignment before harness execution was authorised.
The subsequent executed checks are in
[quarter-verification.md](quarter-verification.md); all 1,824 Q1 starts pass.

Scope: Q1 only. The subsequent playing rules and the half-board and KQK
behaviour have not been changed in this step.

## Findings

The existing corner-mate recogniser matches the documented king posts at
every corner, with the rook anywhere legal. Before these edits, `check-entry`
reported a move in all 1,824 qualifying starts. `startup-check` reported
952 mates in one White move, 684 in two and 188 in three, with no unfinished
starts. Those commands ran before the instruction to stop running harnesses.

Two measurement gaps remained. `quarter_quick_root` returned `None` for
every position, so the main multi-valued measurement treated Q1 starts as
ordinary starts. The older corner-mate line counter chose one White move
and could reject a continuation with multiple Black replies.

## Alignment

- `corner_mate_shape` recognises legal Q1 starts independently of search
  success. An unsuccessful recognised task cannot silently fall through to C.
- `corner_mate_moves` returns all first moves attaining the shortest forced
  mate within three White moves. Stalemate and rook capture do not qualify.
- The Quick continuation evaluates every such White choice and every Black
  reply recursively, retaining the longest complete line. It fails if any
  branch cannot finish within the three-move limit.
- The measurement checks Q1 only at the start and completes its whole task.
  Ordinary-rule start counts exclude Q1; matching boards remain in the
  ordinary graph for use when reached during play.
- Longest-line output and example output use the same Q1 evaluator. Neither
  rechecks the entry condition on a Q1 continuation or on an ordinary line.

`krk_multi quarter-free`, `quarter-free-worst`, `quick-roots`, `startup-check`
and the ordinary-rule starting census now use the current Q1 entry set.
The older single-valued driver's board-only map remains the ordinary backend;
it does not model this startup task. Use the multi-valued measurement for the
current method.

## Verification status

Compilation of the binaries and test sources passed with `cargo check --bins
--tests`. This did not execute tests, audits, or harnesses. Formatting of the
patch passed `git diff --check`.

Prepared, unrun checks:

- `tests/quarter_quick.rs` constructs the documented entry set directly at
  all four corners, without the production symmetry transforms. It compares
  recognition over every placement and compares every allowed Q1 move with
  the independently computed retrograde distance-to-mate table, then follows
  all choices and defences through mate, including continuations outside the
  entry shape.
- The `krk_multi` Q1 test now checks the current 1,824-root population, the
  three mating-length groups, and the other 173,344 ordinary starts.

The expected figures are historical checks, not a new measurement of these
edits. Behavioural verification remains pending until Daniel authorises it.
