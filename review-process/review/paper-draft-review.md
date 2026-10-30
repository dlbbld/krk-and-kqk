# Review of the first manuscript draft — 2026-10-30

Reviewed commit: `0f0ffac` (manuscript, generated appendix and compiled draft).
Runtime source identity: `3fa5bf58e15d524e`, unchanged from `95ee73d`.
Reviewer: Codex, code-aware development review; not an independent
instruction-first publication review.

Daniel requested hard feedback on the manuscript and rejected relying on a
mate-within-three solving task for the intended basic-method presentation.
His later message confirms that Claude's companion feedback is still pending.
This review covers the manuscript only. No playing instruction, controller or
manuscript is changed by this review.

## Verdict

The draft supplies a useful structure: three procedures, their complete texts,
a finite-state verification account, limitations and reproducibility. The
20-page PDF is legible and its generated appendices match the current excerpts.
The main deficiencies are the delegated tactical task, the comparison with
prior work, and claims that exceed the specifically identified evidence.
These require substantive revision before treating the paper as a candidate.

## P1 — M1: Replace the delegated tactical-solving task

Locations: `paper/main.tex:227–232`, the limitations and Appendix B's Mating
task. KRK quarter-board rules 1.1 and 2.1 delegate to that task. It permits
any forced mate within three White moves, including longer solutions when
a shorter solution exists.

This is a mathematically meaningful finite-search specification; the controller
implements its decreasing whole-task budget. The existing computational result
is not invalid merely because this primitive is present. However, the reader
must discover and verify a tactical plan against all Black replies. This is
substantially different from checking geometric conditions and applying the
other explicit move instructions. Calling the search short does not establish
that finding its solution is easy. Changing three to two retains the same
kind of delegated obligation.

Daniel's design criterion is reasonable without a usability claim: supply
the exceptional play rather than assume tactical solving skill. Replace the
primitive with explicit moves and continuations covering its complete
entry-condition family. A short case table may be appropriate; two cooperative
PGNs are not such a specification. This is an acceptance criterion, not an
adopted replacement.

Do not simply delete the trap rules. With White Ka3/Rb5 and Black Ka1,
FEN `8/8/8/1R6/8/K7/8/k7 w - - 0 1`, removing 1.1 lets connection rule 1.3
admit **1.Rb2**, which stalemates. The move is legal and the rook is guarded;
ordinary legal-move filtering does not prevent the draw. This board and its
stalemate were checked with python-chess. No replacement search was run.

A replacement changes the permitted-game relation. It needs focused boundary
checks and then the required verification of the affected method. Do not
automatically carry over the 36-move bound. The other two methods need no new
full-domain search merely because this task is replaced.

## P1 — M2: Rewrite the contribution against the actual prior literature

Locations: `paper/main.tex:35–38`, `:69–81`, `:126–139`.
The abstract's assertion that nobody checks teaching methods over every start
is unsupported. The introduction characterises prior verified strategies too
narrowly. A program following prose “without interpretation” also overstates
the bridge that the project's text models and reviews are intended to assess.

The cited [Marić–Janičić–Maliković paper (2015)](https://poincare.matf.bg.ac.rs/~janicic/papers/2015-cade-krk.pdf)
already addresses understandable KRK strategies. It defines a relation allowing
multiple White moves, proves correctness for strategy plays, and encodes ordered
move categories; its executable refinement selects moves deterministically.
Understandable strategies, permitted choices and priority-aware correctness
cannot individually distinguish our paper. Compare the particular procedures
and explicit prose/continuation checking process. The earlier paper discusses
a mate-in-two stage; that does not settle our design choice. Relevant sections
are 1–4, especially PDF pages 1, 5, 8–11.

Centre the contribution on these specified procedures, the evidence for all
permitted play and the auditable interpretation checks. Compare verification
architectures before asserting novelty. A precise foundation for the particular
procedures remains a defensible objective. This targeted literature check does
not determine originality of the exact methods.

Suggested replacement for the problematic introduction sentence:
“Implementations are derived from the written instructions, and their permitted
moves and continuations are compared over the stated domain.”

## P1 — M3: Trace each result to its actual measured source

Locations: `paper/main.tex:420–454`, particularly the table caption.
The table attaches all figures to `95ee73d` / `3fa5bf58e15d524e`, while retained
measurements originate at several earlier versions. Numeric renaming preserved
playing logic; it did not create a new measurement at the new identity.

The displayed rows agree at their stated precision with retained evidence:

| Procedure | Retained evidence | Checked values |
| --- | --- | --- |
| KRK half-board | `decisions/evidence/krk-half-b0-adopted-2026-10-28.json` | 260160 production states; maximum 47; mean 21.984654731457802 |
| KRK quarter-board | `decisions/krk-quarter-no-phase-zero-2026-10-27.md` and release 0.5.0 evidence | 177480 states; maximum 36; mean 25.041605773 |
| Knight Push | Overall/specific-orientation evidence and the reported `3c01db4` follow-up | maximum 30; mean 12.989869072992498; 216992 states reported after the continuation representation change |

This is a provenance finding, not a claim that the rounded rows are wrong.
The retained 288352 Knight Push model pairs and 289348 KRK quarter pairs are
recorded under `1785c5ee1ee72bd7`. The paper attributes them to `3c01db4` without
identifying its corresponding receipt. The later Knight Push controller has
a different remembered-state count. Distinguish measured values, reported
values and values transported through an explicit equivalence check. Retain
a final-candidate manifest tying each claim to source, checker and receipt.

## P1 — M4: Separate completed reviews, pending reviews and the protocol

Locations: abstract, contribution 4, `paper/main.tex:384–406`, AI disclosure.
General present-tense statements imply that every procedure has completed
qualifying instruction-first review for its current text. A later TODO says
reviews are pending. Distinguish a completed review of an earlier candidate
from the planned final round throughout the paper.

The Grok account should retain the two useful controller findings: C3's direct
continuation and the after-Black timing of FR1/FF1. These were aligned in
`3c01db4`. The original comparison reported agreement of reached moves while
refusing full continuation equivalence. Describing only three boundary wording
points omits what was found and repaired, and misses a concrete demonstration
of why instruction compliance matters.

The local summary describes isolation and frozen stages; its raw comparison
and access records remain on the other machine. The earlier follow-up states
that those records were not audited here. Preserve that qualification when
reporting independently established facts. This code-aware review does not
fill the missing independent-review requirement.

## P2 — M5: State the mathematical contract and trusted interpretation clearly

Locations: `paper/main.tex:149–151`, `:294–328`, limitations and Appendix C.
The fixed-point explanation is sound at overview level. Strengthen it with
a short proposition and the recurrence for longest remaining White-move count:
mating actions cost one; a nonterminal state has value one plus the maximum
successor value, provided all actions/replies are covered and succeed. Account
for states mixing immediate mates with nonterminal choices. A finite decreasing
value excludes cycles; the separate board-history check handles repeated boards
with different memory.

The essential premise is that exported action sets match the written text.
Chess replay proves legality of supplied moves, not this premise. Keep the
trust assumptions and per-method coverage explicit. Do not let the term
instruction-aware imply automatic proof of natural-language meaning. Distinguish
the stated player condition, supplied candidates and continuation semantics.

The claim that every rule term is defined is premature while Knight Push's
rank/file-span definitions remain deferred in TASKS.md. Resolve that wording
before the final packet. Replace “without widening the cage” in the overview
with the exact selected-rank/file-span condition; it should not imply that both
dimensions or area must decrease. Replace “a small amount of memory” with
the actual remembered items; small is an unmeasured assessment.

## P2 — M6: Expose the difficulties in the figures; correct small inaccuracies

Locations: `paper/main.tex:227`, `:460–466`, Figure 4 and the method overviews.
“In two corner positions” should describe two entry rules covering families
of corner/opposition configurations. Figure 4 selects moves 6, 7, 8 and 12;
these are not four consecutive decisions. Its last board is after mate and
the earlier ones before White; keep the caption's distinction.

The overviews are useful but mostly show smooth progress. Include one explained
obstruction or boundary case demonstrating the work required to turn a plan
into complete instructions. The interior-queen edge/corner preparation is
a candidate. Keep remaining full games in the companions. Four boards across
one row produce small diagrams and very small reply arrows; consider two by
two for the explanatory sequence. The PDF is legible overall; no clipped pages
were observed.

## P2 — M7: Finish bibliography and the reproducible paper artifact

The bibliography explicitly says its entries were drafted from memory. Check
every item against its original. One error: Ströhlein is labelled a master's
thesis / Diplomarbeit, while the 1970 title page identifies a doctoral
dissertation. That title-page text is indexed with the
[original scan](https://centaur.reading.ac.uk/90000/17/Untersuchungen%20uber%20kombinatorische%20Spiele.pdf);
the host denied a later full-PDF fetch here. The Marić institutional record
confirms DOI `10.1007/978-3-319-21401-6_17`.

Preserve the companion's Burnett chess-artwork attribution in redistributed
paper figures. The manuscript presently credits python-chess without that
artwork credit. This is a missing-attribution finding, not a full licence audit.
Provide a source for the optimal-mate maxima, currently left as a TODO.

The figure rebuild script is explicitly macOS-only. A portable path would
improve reproduction on Windows/WSL. Record exact artifact versions and figure
sources and verify that the final PDF and appendix come from them. A hash in
a generated-file comment records intended input identity; conversion and
rendered output still need checking.

## Checks and limits

- Read manuscript source, bibliography, appendices, README, figure script,
  converter and relevant retained evidence.
- Extracted the 20-page PDF and inspected all pages as a contact sheet, with
  larger method-figure and verification-page views.
- Regenerated all three appendices in memory: stored fragments and excerpt
  checksums match current sources and the converter.
- Checked the specific stalemate witness with python-chess.
- Consulted the original 2015 paper and its institutional record, the Bratko
  publisher record and available Ströhlein title-page text. This is a targeted
  check, not a completed prior-art survey or bibliography audit.
- No controller edits, replacement-method search, complete graph exports,
  full-domain measurements or new independent AI reviews were performed.

## Suggested order

1. Specify an explicit replacement for the delegated mating task and obtain
   agreement on its actual playing instructions.
2. Verify the affected method and update its evidence and examples.
3. Rewrite the contribution/related-work argument and evidence provenance.
4. Complete definitions, exact-candidate independent review and final artifacts.

Retain the LaTeX structure. Substantive revision takes priority over further
typographical polishing.
