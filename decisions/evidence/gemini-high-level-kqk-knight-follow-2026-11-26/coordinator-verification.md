# Coordinator verification

Candidate `cd5a4965c298db770d35e1e5af50b940f49f0143`
Runtime source `c2ae5cb5aed561e8`

The coordinator verified the packet hashes against the mounted read-only
inputs, the source hashes against the pre-run Git objects, and the two
uncompressed TSV hashes after archiving. The author comparison was run
outside the reviewer boundary. The author graph and comparison results
stayed in the coordinator workspace.

## Independent checks of Gemini's output

- The [coordinator cross-check](coordinator-check.py) used only Gemini's
  frozen selector to generate moves. It split each turn into separate
  White and Black graph nodes and used the candidate's generic DAG
  repetition library with the identity in [reproduction.json](measurement/reproduction.json).
  It found no third board visit on either turn and matched Gemini's move
  sets and lengths. [Coordinator summary](measurement/coordinator-summary.json)
- The [negative and boundary controls](measurement/coordinator-controls.py)
  passed with the frozen Gemini harness. They exercised a failing choice
  despite an immediate mate alternative, audit propagation from a shared
  descendant, reversal of graph order, third visits restricted to White
  or Black, a second occurrence without a third, and the 50/51 boundary.
- The [longest-line replay](measurement/verify-longest.py) checked each
  recorded White rule and each Black reply, through checkmate. It also
  confirmed that this particular line has no repeated placement with the
  same side to move.
- The [companion example verification](measurement/verify-companion-details.py)
  checked the direct-after-Black branch of 2.2 and its absence from all
  supplied PGNs, a reachable mid-game position eligible for 0.1 at
  startup, and a real 3.2 priority comparison.

## Draft example corrections

The raw first companion report is retained as a frozen draft. Three
specific illustrations in that draft required verification.

- The draft used White Kc6 and Qd6 against Black Ka8 as a supposed
  startup mate that would later be handled by 3.1. The queen cannot
  move from d6 to b7 in chess. The proposed predecessor also has
  adjacent kings. A verified contrast uses White Kc1 and Qe5 against
  Black Ka2, then `1. Qb5 Ka1`. This reaches a position whose startup
  decision is `Qb2#` under 0.1 and whose actual continuation uses 2.2.
  This illustrates why the caption should explicitly refer to its
  specific target-cage example.
- In the draft's 2.2 illustration, White Kc1 starts inside the relevant
  block, and the claimed `Qb3` is a 1.1 build. With the king on f1,
  `1. Qb3` is a 2.2 move. Black can reply either `Ka5` or `Ka7`, so
  this one position demonstrates both branches.
- The edge-rank PGN's starting queen on d1 cannot play the draft's
  claimed hypothetical `Qe4`. The recorded `Qd3` inversion is correct.
  A checked priority example starts with White Ka1 and Qb1 against
  Black Kc3. Rule 3.2 plays `Qb5`. The 3.4 candidate `Qa2` would
  preserve the old corner if that later rule were reached.

The final raw companion report also notes that its supplied 'Printable PDF'
label is plain text. The candidate's companion has a valid PDF link.
The packet builder intentionally turns links to material outside the packet
into plain labels, so this observation concerns the isolated packet.
