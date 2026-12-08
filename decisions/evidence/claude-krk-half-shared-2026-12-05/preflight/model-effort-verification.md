# Reviewer model and effort verified before stage one

On 5 December 2026 the signed-in Claude Code 2.1.330 CLI reported the
first-party Anthropic provider. The empty-workspace probe used
`--model claude-opus-5-5 --effort high`. Its successful one-word response
reported `modelUsage["claude-opus-5-5"].canonicalModel = "claude-opus-5-5"`
and `provider = "firstParty"`. The interactive CLI launched with the same
model and effort flags displayed “Opus 5.5 with high effort” and “high · /effort”.
Neither probe had any project material. The review uses the same explicit
model and effort flags each time, with no fallback model.

The authenticated executable's SHA-256 is
`fa797c1bc7d4a3511da42622bae53a2b7f1276ae328c668f2bfeff44635301caa`.
The stage-one initialization event identified CLI 2.1.330 and the same model.

The independent configuration probe listed exactly Edit, Glob, Grep, Read
and Write, and no MCP servers. Read and Write succeeded inside the test
workspace. Read of a synthetic external file failed because restricted
mode confines file tools to the working directory. The review uses this
tool list and restricted and safe modes, strict MCP configuration, Chrome
disabled, slash commands disabled and automatic memory disabled. The fresh
review session uses the staged packet directory outside the repository.
These are reviewer tool restrictions. The CLI still connects to Anthropic.
The CLI listed built-in plugins and agent names in its initialization event.
There was no agent tool, skill, MCP server, additional directory or inherited
AGENTS.md or CLAUDE.md on the reviewer's workspace path.
