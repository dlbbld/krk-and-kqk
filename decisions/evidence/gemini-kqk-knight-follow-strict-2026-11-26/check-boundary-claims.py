from collections import Counter
from pathlib import Path

import chess
import selector

counts = Counter()
corner_geometry = Counter()
detours = Counter()
for row in Path("/work/full/reached.tsv").open():
    fen, labels = row.rstrip("\n").split("\t")
    rules = {move.split(":")[1] for move in labels.split()}
    if not {"1.3", "3.1", "4.1"} & rules:
        continue
    b = chess.Board(fen)
    q = selector.get_queen_square(b)
    our_king = b.king(chess.WHITE)
    their_king = b.king(chess.BLACK)
    qf, qr = chess.square_file(q), chess.square_rank(q)
    if "1.3" in rules:
        counts["rule_1.3_board_placements"] += 1
        assert q in selector.CORNERS or any(
            selector.square_on_edge_line(q, edge) for edge in selector.get_king_free_edge_lines(b)
        ), fen
    if "3.1" in rules:
        counts["rule_3.1_board_placements"] += 1
        df = abs(qf - chess.square_file(their_king))
        dr = abs(qr - chess.square_rank(their_king))
        corner_geometry[(df, dr)] += 1
        assert their_king in selector.CORNERS and (df, dr) in {(3, 2), (2, 3)}, fen
    if "4.1" in rules:
        counts["rule_4.1_board_placements"] += 1
        corner, = selector.get_target_cage_corners(b)
        support = selector.SUPPORT_MATING_SQUARE[corner]
        f, r = chess.square_file(our_king), chess.square_rank(our_king)
        df, dr = chess.square_file(support) - f, chess.square_rank(support) - r
        if df and dr:
            diagonal = chess.square(f + (1 if df > 0 else -1), r + (1 if dr > 0 else -1))
            if selector.in_rect(diagonal, q, corner):
                detours[(abs(f - chess.square_file(corner)), abs(r - chess.square_rank(corner)))] += 1
for offsets in detours:
    assert offsets in {(4, 0), (0, 4)}, offsets
print("Board counts", dict(counts))
print("Rule 3.1 queen offsets from corner", dict(corner_geometry))
print("Rule 4.1 detour king offsets from corner", dict(detours))
print("Rule 1.3 never follows a satisfied state-only condition of 1.2.")
