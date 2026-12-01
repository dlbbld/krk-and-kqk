# Audit of the shared checker before its first live review

Reviewed commit `97116fd1310c6b5637f80175fddabc597fa32c65`  
Runtime source identity `aea0023ce999e372`  
**Verdict: changes requested.**

All five frozen Gemini and Grok selectors reproduced their per-start lengths, moves and rule numbers. The adopted paired comparator matched the full author graphs on all five. Those successes stand.

**C1** is the first fix. From `7k/8/6K1/8/8/8/8/5R2 w - - 0 1`, the four-move rook shuttle returns to the starting board a third time. Stage two defines that as a draw failure. The checker reports three occurrences, then exits 0 and awards mate in five. **C2–C3** cover unbounded memory growth and loss of findings on sibling replies. **C4–C5** cover unwarranted equivalence and failure to compare two valid continuations. **C6–C7** cover direct selector loading and incomplete evidence.

The [permanent audit](../../decisions/shared-review-checker-audit-2026-12-01.md) names the affected files, gives expected and observed results, and records the exact checker hashes and reproduction command. Please reply by finding ID. No live AI review was launched.
