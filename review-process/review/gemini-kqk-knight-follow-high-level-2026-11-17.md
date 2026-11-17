# Gemini KQK Knight Follow high-level review checkpoint

Candidate: `4f07431`; runtime source identity: `f22ca3c8c77ccf8d`.

The fresh isolated Gemini 3.8 Flash High review is running, using the
standing-approved fallback because Argon's quota is exhausted. The packet
contains 47 frozen files and no previous review, author code or author graph.
The longest-defence disclosure follows Daniel's high-level allowance.

Initial reading and implementation are frozen in `f1b43b1`. The coordinator
found that the controls test a different engine from the proposed exhaustive
program, whose full-run/export entry point is incomplete. A direct control
also exposes an incorrect fifty-move-boundary result. A same-context
follow-up requests a complete corrected engine and controls of that engine,
preserving the initial chess selector. These are verifier issues, not a
method correction. Version two is frozen in `48b72f1`; a further verifier
follow-up addresses placeholder witnesses, non-exercising controls and
incomplete audit accounting/output. Version three is frozen in `0db315b`,
its controls passed coordinator replay with networking disabled, and exhaustive
execution reached the 5.5 GiB memory limit after 54,945 completed starts,
all successful. A same-context v4 correction bounds memoization while retaining
all branches and observations. The partial run is preserved and is not a
completed measurement. Version four is frozen in `454af6d`; its controls
passed coordinator replay and full execution is now complete: all 144,508
starts mate, maximum 32 White moves, mean 14.725080964, no failures or audit
anomalies. Every initial move set and longest line, all 439,976 reached
board/move pairs and all rule numbers agree with the author graph. Gemini is
writing its final assessment from frozen independent outputs only.
The [permanent record](../../decisions/gemini-high-level-kqk-knight-follow-2026-11-17.md)
retains the boundary, model, inputs and launch records. This is a high-level
development review, not an instruction-first publication verdict.
