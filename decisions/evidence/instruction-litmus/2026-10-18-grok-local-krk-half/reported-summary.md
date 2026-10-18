# User-supplied Grok response

Transcribed from Daniel's message on 2026-10-18. This is the submitted report,
not a coordinator verification.

The KRK half-board rules are implemented in krk_half.py, with the reading in reading.md and the access record in access.md.

python krk_half.py "5K1k/R7/8/8/8/8/8/8 w - - 0 1"
python krk_half.py "FEN" --state q1:2

Each candidate is labeled with the rule that produced it. The line also gives the state to store after Black replies (q1:2, rank, rank:FR3, file, and so on). Tied moves are all returned, including both cages in B1 and both plays when S3 applies.

The opening position above is Q1. The prescribed line is a7a6, then a6b6, then b6h6, and that third move is checkmate. Across the 28 legal Q1 roots and the 28 legal Q2 roots, every branch ends in the prescribed mate. From the opening state, all 175,168 legal king-rook-king positions produce a move. That census is a check of the rules on legal positions. It is not a claim that a person can run the method over the board, and full defences beyond the corner trees were not played out.
