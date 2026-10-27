# Coordinator control-output handling failure

This original attempt used committed preparation `5713725`. It stopped during
the controls command because controls.py writes a fixed controls_output.json
path, which the coordinator had correctly preserved read-only but had not
redirected to a fresh output. The full-domain command never started. This is a
coordinator file-handling failure, not a chess or method outcome.

The original access record and stdout/stderr are retained unchanged. Runner v2
binds that one output path to a new private capture for the control command only.
The original preparation output and every method/harness source file remain
unchanged. No candidate, rule, condition, continuation or draw test is altered.
