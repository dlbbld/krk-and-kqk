# KQK Knight Follow instruction-only review by Gemini, 2026-11-26

Candidate commit `a9ccdb84779222d86f982b91f2cdb988f308e7df`

Runtime source `c2ae5cb5aed561e8`

Gemini 4 Argon High derived its selector in a fresh instruction-only
workspace. The first reading, selector, games and player-obligation
audit were frozen before measurement. The complete blind results were
frozen before the author graph and source were supplied.

All **144,508** legal starts mate under every permitted White choice
and legal Black reply. The maximum is **31 White moves** and the mean
of the longest line from each start is **14.382788496**. There were no
instruction gaps, one-move violations, continuation mismatches, or
threefold or fifty-move draws.

The later code-aware comparison matched **299,216 paired White
states**, **685,360 post-White pairs**, and **2,114,200 Black replies
and paired successors**. It also matched every start's longest line.

- **ZF-01.** The verified 2.2 route can reach the target cage and skip
  phase three when Black's reply establishes knight distance.
- **ZF-02.** The timing difference between the post-reply checks in
  1.2 and 2.2 and the pre-reply check in 3.4 is a player memory obligation.
- **ZF-03.** A new square on the same adjacent rank or file can satisfy
  2.2. The permanent record gives a checked example.
- **ZF-04.** The fixed support-square procedure can take an extra move
  where an earlier chess mate is available. A corrected witness is
  recorded.
- **ZF-05.** The one-move claims held on the reachable states. The
  out-of-domain probes are retained in the first-reading history.

The review supports continuing with this candidate. The [permanent review
record](../../decisions/gemini-kqk-knight-follow-strict-2026-11-26.md)
links the frozen artifacts and gives the details.
