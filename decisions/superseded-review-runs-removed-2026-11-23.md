# Superseded review runs removed from the iMac - 2026-11-23

Daniel asked on 2026-11-23 to free disk space on the iMac by deleting the
raw results of earlier independent AI review runs, keeping only the latest.
He confirmed the list below before anything was deleted. The cleanup follows
the replacement rule in [publication-readiness.md](../publication-readiness.md)
("Iterative review and replacement"). It changes neither the review procedure
nor the publication gate, and no file in this repository was removed.

## Removed

Six folders in `/Users/claudecode/` on the iMac, outside the repository, about
10.7 GB together. They are deleted permanently.

| Folder | Run | Size | Report recorded in commit |
| --- | --- | ---: | --- |
| `review-round2` | Round two, 23-24 Oct 2026, Gemini and Grok, five methods | 3.6 GB | `3a6470ab`, `87bd8924` |
| `review-round3` | Round three, 26 Oct 2026, Codex and Grok, five methods | 3.7 GB | `25efdecf` |
| `review-knight-push` | Grok, KQK Knight Push, 28 Oct 2026 | 0.8 GB | `cb3506e9` |
| `review-knight-follow` | Grok, KQK Knight Follow, 1 Nov 2026 | 0.7 GB | `a9ec3969` |
| `review-krk-half` | Grok, KRK half-board, 11 Nov 2026 | 0.3 GB | `ffcb9cae` |
| `review-krk-quarter` | Grok, KRK quarter-board, 12 Nov 2026 | 1.9 GB | `c3b99d51` |

Lost with them: the complete frozen stage folders, the reviewers' session
streams and the large files of paired states. They cannot be recreated. The
reports and the files copied into the repository at the time are unchanged,
and the findings that led to changes remain in the decision records.

Round three and `review-knight-push` held the last instruction-first reviews
of the frozen methods KQK half-board, KQK quarter-board and KQK Knight Push.
Those runs reviewed earlier texts of these methods. They are not part of the
evidence for the three article methods.

## Kept

The current evidence is the six reviews recorded in the
[six-review reconciliation](two-independent-reviews-2026-11-19.md). Gemini's
three are in the repository. For Grok's three, the complete frozen folders
remain on the iMac in `/Users/claudecode/`:

- `review-krk-half-2026-11-18`
- `review-krk-quarter-2026-11-18`
- `review-knight-follow-2026-11-18`

The folder `review-high-level` with the high-level development runs also
remains.

## References that now point to removed folders

- `decisions/evidence/received-review-findings-2026-10-26/imac-round-three-summary.md`
  still names `review-round3` as the place of raw evidence. It is retained
  evidence and stays as received; read it with this record.
- The three earlier Grok reports in the review exchange (KQK Knight Follow of
  1 Nov, KRK half-board of 11 Nov, KRK quarter-board of 12 Nov) named
  `review-knight-follow`, `review-krk-half` and `review-krk-quarter`. Each now
  carries a dated note that its folder was removed.

The `SHA256SUMS` files of the removed runs can no longer be checked against
their folders.
