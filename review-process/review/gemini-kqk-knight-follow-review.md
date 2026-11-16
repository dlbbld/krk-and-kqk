# Independent Gemini review of KQK Knight Follow

Candidate commit `7cba5bc267711c0c1aee5c89335c87f7e58fe1a8`

Pinned author runtime source identity `ef5e18d5bdc1abd0`

Reviewer Google Gemini 4 Argon (High) through Antigravity CLI 1.5.6

The review covers the improved king walk and fixed two-square finish. Gemini
first received only the pinned plan, definitions and playing instructions with
a neutral prompt in a restricted WSL workspace. The coordinator froze the
reading, source, games and full independent results before supplying author
material. All five independently generated examples replay legally to mate.

- **Chess outcomes.** All 144,508 legal White-to-move starts mate under every
  candidate and reply of the independently derived selector. The longest
  line is 32 White moves. The mean of per-start longest lines is
  2,127,892 / 144,508, about 14.7251 White moves. No reached line stalemated,
  lost the queen or reached a repetition or fifty-move draw.
- **Instruction compliance.** Zero reached DEEP RED continuation mismatches,
  starred-rule violations or instruction gaps. The two suggested corner
  counterexamples are reached at the initial selection, under rules 2.1 and
  1.1 respectively. Neither is reached at rule 3.1.
- **Author comparison.** All 296,776 independent White states paired to the
  full author graph. All 618,272 candidate contexts and 1,993,560 Black
  replies and successor memories matched under the documented phase mapping.
  All per-root longest values matched. The 34 instruction tests passed in WSL.
- **Audit limitation.** The synthetic cyclic-root control exposed missing
  witness and clock detail on cyclic graphs. The pinned candidate graph is
  acyclic. Original artifacts and the separate dispositions remain in evidence.

See the [permanent review record](../../decisions/gemini-kqk-knight-follow-review-2026-11-11.md)
for the hashes, access records, controls, PGNs and reproducible comparison.
This is one diagnostic review. Practical usability is untested. The review
changes no playing instruction or production code.
