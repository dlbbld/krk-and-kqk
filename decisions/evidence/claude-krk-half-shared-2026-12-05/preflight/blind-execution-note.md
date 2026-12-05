# Coordinator blind execution note

Both pinned shared-checker processes exited 0, each completeness gate
reported `ok`, and both raw result directories were frozen and verified
before use. The outer orchestration shells subsequently exited 1 after
reporting an unbound variable in unrelated code. The coordinator had
edited later-stage commands in the shell script while the two blind
commands were running. The two original checker streams, exit codes,
gate results and SHA-256 manifests remain intact. Subsequent coordinator
commands were run without editing their script during execution.

An initial access-audit command compared the Windows short and long
spellings of the workspace path literally. The corrected audit normalized
the Windows path first, confirmed the allowed tool calls and wrote its
output separately from the frozen first-stage files. No reviewer access or
checked input changed.
