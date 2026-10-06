# Re-review of review01's response — afc40e0

Reviewed 28 September 2026, after reading all three files in `review-process/` and pulling the branch to **afc40e0**. Scope: the KRK half-board method, the response to review01, and the corrected optional hints. No quarter-board or KQK method review was undertaken.

**Subsequent resolution:** Daniel requested the remaining corrections and a rank-first/file-second Q1 rewrite. These were implemented and verified; see [review02-response.md](../review-process/review02-response.md). The verdict below describes the reviewed revision, before those corrections.

## Verdict

**Review01 findings 1–4 are closed. Finding 5 is only partially closed.**

The functional correction to the two-line hint is sound, Q1's revised instructions identify the intended moves, and the corrected switch and state-count measurements reproduce. The ordinary rules still agree with the independent coordinate-based interpretation on every compared state. I found no remaining functional defect in those rules or the two corrected hint policies.

The remaining issue is documentary: despite the response saying that all stale summaries were corrected, the prose-versus-program document still presents superseded interpretations as current. This does not invalidate the method's measured guarantee, but it prevents the claim that every part of review01 has been fully addressed.

## Remaining finding

### R2-1 — [P2] The current interpretation summary still contradicts the method

`docs/krk-half-board-prose-vs-program.md`, lines 464–483, introduces its table as describing where the document is **currently** held up by an interpretation. Two rows are no longer true of the current method:

- Line 481 says that “make” means bringing a cage into being, so there is no switch when the other axis already has a cage. The actual CR1/CF1 rule permits tightening that existing other-axis cage, subject to the two strict comparisons. This row also attaches the corrected 9,144 count to the obsolete interpretation, even though the earlier discussion correctly distinguishes the policies.
- Line 483 says the document's P3 walks into stalemate while the program silently excludes it. That describes the pre-Q1 failure, not the current P-and-C domain. Q1 now handles all 48 relevant starting positions separately, and ordinary play has zero transitions into that shape.

Related stale summaries remain:

- Lines 11–16 still use “What is machine-checked today” for the old 175,168-position / 21.393 result, followed by a claim that document correspondence is not checked. The document has an original writing date, but its later updates and this present-tense summary make the current status unnecessarily ambiguous.
- Lines 523–526 still describe auditing every tie in the removed farthest-travel clause and adding the proposed clause from Finding 7. The current method instead removed the farthest-travel clause and adopted Q1, not that proposed cage-definition repair.

These are not objections to preserving historical findings or retractions. Preserve them, but explicitly delimit the historical text and give the current summary the current rules. In particular, update the two table rows to describe improving an existing cross-axis cage and the Q1 exclusion/no-entry proof.

The closure claims in `review-process/review01-response.md` at lines 107–115 and 140 are therefore premature for finding 5. The main method document's former closing discussion, preparation count, and “only mate” statement have been corrected.

## Re-derived verification, rather than accepting the response's figures

### Finding 1: the optional hint

Read the actual changes in `src/bin/krk_multi.rs`:

- The incorrect stateless `narrow` branch and `axis-narrow` command are removed.
- `audit-stateful` now recognizes `AXIS=narrow`.
- The new `moves_holding` branch chooses a switch from the already constructed base action set; it does not independently introduce an extra candidate. It requires the currently held cage to be deeper than two and the resulting other-axis cage to have depth two.

I then added [review02_hint_check.py](review02_hint_check.py) to test this property exhaustively. It creates a temporary diagnostic from the current source without editing production files. The expected hint restriction is calculated separately from the base action sets using direct-coordinate cage depths. Both held-axis cases and the free initial axis choice are checked.

Results, **275,472 states per hint**:

- Zero mismatches between the expected restriction and the actual hint.
- Zero moves added outside the base policy.
- Zero empty action sets.
- The narrow hint restricts choices in **9,984** comparison states.
- The fast hint restricts choices in **27,744** comparison states.

The nonzero change counts also establish that neither hint is silently ignored. These are counts over the broad action-comparison domain, not the smaller reachable-state totals of the game audit.

Fresh stateful results:

| Policy | States mating / total | Mean White moves | Maximum White moves |
| --- | ---: | ---: | ---: |
| Ordinary method | 190,520 / 190,520 | 21.817 | 47 |
| Two-line offered-switch hint | 189,968 / 189,968 | 19.249 | 39 |
| Always take an offered switch | 188,776 / 188,776 | 16.648 | 31 |

### Finding 2: Q1

Read the revised Q1 itself, rather than only its description in the response. The first two rook moves now explicitly specify rank travel when the kings share a file, and file travel when they share a rank. The last step explicitly selects the black king's edge line that the kings do not share. This closes the ambiguity found in review01 on a reasonable human reading.

Ran both the response's `review-process/q1_edge_line_check.py` and the original independent reviewer checker:

- 48 distinct legal starting positions.
- 96 forced Black replies across the first two moves.
- All 48 intended third moves mate.
- The old alternate edge-line reading is legal but not mate in 40, illegal in eight.

Also reran `corner-series` and `stale-entry`: all 48 roots mate in exactly three; zero ordinary-method transitions enter the excluded shape. Thus the separate Q1 proof and ordinary-rule proof still fit together correctly.

### Findings 3 and 4: corrected counts

Fresh comparison results:

| Comparison | Differences |
| --- | ---: |
| Current program vs current prose | 0 / 275,472 |
| `SWITCH=loose` vs current prose | 9,144 |
| `SWITCH=loose` vs `PROSE=create` | 13,728 |

Fresh stateful totals:

| Switch policy | Q1 enabled | Total states | Mating states |
| --- | --- | ---: | ---: |
| Loose | No | 190,636 | 190,596 |
| Loose | Yes | 190,588 | 190,588 |
| Current | No | 190,568 | 190,528 |
| Current | Yes | 190,520 | 190,520 |

This independently reproduces the response's decomposition: 48 Q1 roots plus 68 axis-history states, rather than attributing the entire stateful reduction to Q1.

## Ordinary-rule regression checks

Reran `review/review_b22be3c.py` against the newly built current program. Its direct-coordinate ordinary-rule interpretation remains unchanged from review01:

- 175,120 no-history positions, 50,176 held-rank positions, and 50,176 held-file positions.
- **275,472 comparisons, zero differences** in complete allowed action sets and resulting axis labels.
- All target-existence, legal-step, confinement, and move-availability assertions passed.
- Preparation-rule counts: P1 2,864 plus P2 2,044 = **4,908**.

Additional commands rerun:

| Check | Result |
| --- | --- |
| `prose-solve` | 190,520/190,520; mean 21.817; maximum 47 |
| `audit` (stateless cross-check only) | 175,120/175,120; mean 21.409; maximum 47 |
| `prose-fail` | Zero failing states; zero permitted stalemates |
| `stalemate-census` | Zero of 68 Black-to-move stalemates producible |
| `cage-time-free` | At most four White moves; zero failures |
| `cage-kept` | Zero cage losses among 112,896 cage states |
| `switch-unique` | One offered switch in 13,872 held-axis states; none in 86,480; never multiple |
| `tighten-cmp` | 56,000 relevant axis states; zero differing depths or attacked-but-defended same-axis destinations |
| `choice-census` | Updated 4,908 preparation scope; no obsolete corner-proviso tie claim printed |

Preparation histogram reproduced: 0 moves: 87,808; 1: 82,404; 2: 2,964; 3: 1,520; 4: 424. Thus 170,212/175,120, about 97.20%, already have a cage or make one within one White move. Q1's roots are separately mated rather than included in this histogram.

## Clarity and limits

The short ordinary instruction lists remain reasonably clear, and Q1 is now materially clearer. I found no new hidden tie-break, extra permissible move, or safety exception needed to make a reasonable reading agree with the implementation. The hinted policies are verified restrictions of that same method.

The whole guarantee still depends on following the ordered rules, remembering the chosen axis, and treating Q1 as a startup sequence rather than three recurring positional rules. Those requirements are explicit in the current instructions.

The reported means are over each audit's reachable position-plus-axis states, not a common distribution of random starting boards, and are not a claim that switching shortens every individual game.

The build succeeded with existing unused/dead-code warnings. `krk_daniel selftest` passed. I did not rerun the response's claimed 98-case `evidence_harness.py` suite: it tests the wider shipped evidence wrappers, and its runner assumes a Unix-style `.venv/bin/python` and executable paths. This review independently reran the method-specific checks above; it does not newly certify that separate 98/98 claim.

One minor diagnostic-label issue remains: the stateless `audit` banner still says “mate in one optional” and “any first cage.” Those are not the current `THE_METHOD` settings. The data were checked against the implementation and independent script; the stale banner is not evidence of a policy change.

No production method, response, or rule code was changed for this re-review. The new artifacts are this report and the hint-restriction checker; the original review and original checker remain intact.
