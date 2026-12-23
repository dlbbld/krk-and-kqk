# Checklist after an adopted method change

When Daniel adopts a change to the playing instructions of an article method
(KRK half-board, KRK quarter-board, KQK Knight Follow), everything below
follows. Many files hold their own copy of method facts. A copy that is not
updated either fails or, worse, keeps passing against the old rule.

## Commit order

Pinned example games need a real commit of the source they name, so commit in
three steps:

1. Source (`src/`), method instructions (`docs/methods/`), glossary, tests,
   checkers and the paper's appendix: run
   `python3 paper/tools/instructions_to_tex.py` after any instruction change.
   Run `cargo fmt --all` before this commit, because formatting changes the
   runtime source identity.
2. Re-pin the example games to commit 1: set `[Source "<identity>"]` and
   `[SourceCommit "<commit>"]` in every game under `docs/methods/examples/`
   whose `Source` is the old identity. `source_digest()` in
   `tools/method_tools.py` gives the identity. Games of every method need it,
   because the identity covers all source files.
3. The adoption record under `decisions/` with its evidence under
   `decisions/evidence/`, then the method book, whose links must name commits
   that already exist.

Settle every source change, including listing order, before pinning. A later
one-line change repeats the pin, the approved-file pair and the full checks.
Leave a source file untouched when only a comment is stale. A rename of a rule
label alone also changes the identity.

## Files that hold their own copy of method facts

- `tools/checks/illustrated_guides_check.py`: `EXPECTED` rule sets,
  `step_renames`, and an `APPROVED_FILES` hash pair for every changed source
  file and every earlier pinned version of it, so games of other methods keep
  their pins. To find the pairs, record failed lookups, add the last recorded
  pair for the file named in the assertion, and repeat until it passes;
  ignore lookups from negative controls.
- `tools/rule_labels.py` (`MAPS`), for any renumbering.
- `tools/checks/explicit_continuations_check.py` (`TEXT`, manoeuvre texts,
  `mirrored` pairs, `EXPECTED_PREVIOUS` control counts).
- `tools/checks/kqk_knight_document_model.py` (table),
  `tools/checks/kqk_final_cage_table_check.py`,
  `tools/checks/kqk_terminal_choices_check.py` (`explicit_mating_rules`).
- `tools/checks/skipped_condition_check.py` (`METHODS` scan order and predicates),
  `tools/checks/exit_state_check.py` (`RESULTS`, `OR_MATE`, phase letters),
  `tools/checks/rule_form_check.py` (`FINAL_CONDITIONALS`),
  `tools/checks/move_choice_counts.py` (section headings, marker counts),
  `tools/checks/unused_definition_check.py` (usage forms),
  `tools/checks/method_surface_check.py` (step sections; the listing order
  follows `RULES` in the source).
- Glossary: `docs/glossary.md`, `tools/glossary_inventory.json` and
  `tools/glossary_gate.py`. Drop a method from a term it no longer uses, or
  the unused-definitions check fails.
- `docs/rule-numbering.md`, `docs/implementation.md`.
- Rule examples in `tests/kqk_instructions.rs` and the other Rust tests.
- Feature checks of single games, which assert that the main games carry the
  current identity: `companion_walkthrough_features.py`,
  `half_companion_complete_games.py`, `quarter_companion_construction.py`,
  `knight_follow_complete_game.py` (all in `tools/checks/`).

## Figures and documents to update

README, CHANGELOG, TASKS, publication-readiness (reviews cover the earlier
text), `paper/paper.tex`, the method book and `docs/methods/examples/README.md`.
Keep the paper PDF and the method-book PDFs as they are; they are rebuilt only
for a release.

## Checks to run

- The full `tools/live_checks.py` needs a clean, committed tree. Run it in a
  separate `git worktree` of the new commit, so records can be edited
  meanwhile, and do not edit files it reads while it runs.
- The example-game checks are not part of the live checks. Run the whole list
  in [Check the examples against the current methods](method-books/README.md#check-the-examples-against-the-current-methods)
  after every change under `src/`.
- Run the Python tests after pinning.
- Verify a rewritten program against the Lean method first with
  `proof/compare_reachable.py`; it needs only the exported graph.
- Push the commits only after the checks pass. If another assistant has
  pushed meanwhile, merge `origin` rather than rebase, so pinned commits stay
  valid.
