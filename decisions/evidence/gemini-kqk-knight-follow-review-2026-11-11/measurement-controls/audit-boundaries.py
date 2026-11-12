"""Check whether Gemini's measurement-audit concerns occur in the frozen graph."""
from collections import Counter
import json
from pathlib import Path
import sys

import chess

from core import get_final_cage, get_finishing_row_for_final_cage

CANDIDATES = {
    "3.1 two lock squares": "k7/8/8/5Q2/8/8/8/7K w - - 0 1",
    "3.1 king inside resulting block": "k7/2K5/8/5Q2/8/8/8/8 w - - 0 1",
    "4.1 diagonal in cage": "8/k7/8/1Q6/K7/8/8/8 w - - 0 1",
}


def main(graph):
    observed = {name: [] for name in CANDIDATES}
    cases = {fen: name for name, fen in CANDIDATES.items()}
    terminal = Counter()
    queen_losses = 0
    unsupported_mates = []
    for line in graph.open(encoding="utf-8"):
        row = json.loads(line)
        name = cases.get(row["fen"])
        if name:
            observed[name].append({
                "memory": row["memory"],
                "moves": [(c["rule"], c["move"]) for c in row["candidates"]],
            })
        for candidate in row["candidates"]:
            if candidate.get("terminal"):
                terminal[candidate["rule"], candidate["terminal"]] += 1
            queen_losses += sum(target is None for _, target in candidate["replies"])
            if candidate["rule"] == "4.2":
                board = chess.Board(row["fen"])
                cage = get_final_cage(board)
                if cage is None or get_finishing_row_for_final_cage(cage).support_mating_square != board.king(chess.WHITE):
                    unsupported_mates.append(row["fen"])
    assert not queen_losses
    assert not unsupported_mates
    assert all(outcome == "mate" and rule in ("1.1", "2.1", "4.2")
               for rule, outcome in terminal)
    for name, rows in observed.items():
        assert rows, name
        if name.startswith("3.1"):
            assert all(rule != "3.1" for row in rows for rule, _ in row["moves"])
        else:
            start, = [row for row in rows if row["memory"]["mode"] == "start"]
            assert start["moves"] == [("4.1", "a4b4")]
    example = {
        square: chess.square_distance(chess.parse_square(square), chess.E6)
        for square in ("d7", "d4")
    }
    report = {
        "terminal_choice_contexts": [
            {"rule": rule, "chess_outcome": outcome, "count": count}
            for (rule, outcome), count in sorted(terminal.items())
        ],
        "queen_losses": queen_losses,
        "rule_4_2_without_support": unsupported_mates,
        "reviewer_control_fens": {name: {"fen": CANDIDATES[name], "reached": rows} for name, rows in observed.items()},
        "inversion_example": "With Black Ke6, d7 differs by (1, 1) and is not at knight distance; d4 differs by (1, 2).",
    }
    assert example == {"d7": 1, "d4": 2}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
