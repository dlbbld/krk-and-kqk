"""Synthetic games for harness controls. They test the engine, not the method.

A game is {node: (side, board, flags, [(child, edge_flags), ...])}, where child
is another node name or "MATE" / "STALEMATE" / "QUEEN_LOST". `board` is the
repetition identity (pieces + side to move); different node names with the same
board model the same position reached with a different method memory.
"""
from engine import (Edge, Expansion, MATE, STALEMATE, QUEEN_LOST, F_GAP, F_STAR, F_DEEPRED,
                    F_STALEMATE, F_QUEEN_LOST, F_CYCLE, F_THREEFOLD, F_FIFTY, F_SECOND)

TERM = {"MATE": MATE, "STALEMATE": STALEMATE, "QUEEN_LOST": QUEEN_LOST}


class ToyAdapter:
    def __init__(self, game, starts):
        self.g, self.s = game, starts

    def starts(self):
        return list(self.s)

    def expand(self, k):
        side, board, flags, edges = self.g[k]
        return Expansion(side, rule="toy", flags=flags,
                         edges=[Edge(i, TERM.get(c, c), ef) for i, (c, ef) in enumerate(edges)])

    def board(self, k):
        return self.g[k][1]

    def describe(self, k, halfmove=0, fullmove=1):
        return {"fen": f"{self.g[k][1]} ({k})", "memory": k}

    def edge_text(self, k, label, halfmove=0):
        return f"e{label}"


def chain(n_white_moves):
    """Distinct boards, n White moves, last one mates."""
    g = {}
    for i in range(n_white_moves):
        last = i == n_white_moves - 1
        g[f"w{i}"] = ("W", f"W{i}", 0, [("MATE" if last else f"b{i}", 0)])
        if not last:
            g[f"b{i}"] = ("B", f"B{i}", 0, [(f"w{i+1}", 0)])
    return g


# name: (game, starts, expected {start: (fails, failure_flags_required, L or None, audit_flags_required)})
CONTROLS = {
    "success_with_ties": (
        {"a": ("W", "A", 0, [("b1", 0), ("b2", 0)]),
         "b1": ("B", "B1", 0, [("c", 0)]),
         "b2": ("B", "B2", 0, [("c", 0), ("d", 0)]),
         "c": ("W", "C", 0, [("MATE", 0)]),
         "d": ("W", "D", 0, [("e", 0)]),
         "e": ("B", "E", 0, [("c2", 0)]),
         "c2": ("W", "C2", 0, [("MATE", 0)])},
        ["a"], {"a": (False, 0, 3, 0)}),
    "failing_white_choice": (
        {"a": ("W", "A", 0, [("MATE", 0), ("x", 0)]),
         "x": ("B", "X", 0, [("y", 0)]),
         "y": ("W", "Y", 0, [("STALEMATE", 0)])},
        ["a"], {"a": (True, F_STALEMATE, None, 0)}),
    "failing_black_reply_gap": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("ok", 0), ("bad", 0)]),
         "ok": ("W", "OK", 0, [("MATE", 0)]),
         "bad": ("W", "BAD", F_GAP, [])},
        ["a"], {"a": (True, F_GAP, None, 0)}),
    "queen_lost": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("QUEEN_LOST", 0), ("c", 0)]),
         "c": ("W", "C", 0, [("MATE", 0)])},
        ["a"], {"a": (True, F_QUEEN_LOST, None, 0)}),
    "memory_cycle_with_exit": (
        {"a": ("W", "A", 0, [("MATE", 0), ("x", 0)]),
         "x": ("B", "X", 0, [("a", 0)])},
        ["a"], {"a": (True, F_CYCLE, None, 0)}),
    "second_occurrence_white_turn_distinct_memory": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("a2", 0)]),
         "a2": ("W", "A", 0, [("MATE", 0)])},
        ["a"], {"a": (False, 0, 2, F_SECOND)}),
    "third_occurrence_white_turn_distinct_memories": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("a2", 0)]),
         "a2": ("W", "A", 0, [("y", 0)]),
         "y": ("B", "Y", 0, [("a3", 0)]),
         "a3": ("W", "A", 0, [("MATE", 0)])},
        ["a"], {"a": (True, F_THREEFOLD, None, F_SECOND)}),
    "second_occurrence_black_turn_distinct_memory": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("b", 0)]),
         "b": ("W", "B", 0, [("x2", 0)]),
         "x2": ("B", "X", 0, [("c", 0)]),
         "c": ("W", "C", 0, [("MATE", 0)])},
        ["a"], {"a": (False, 0, 3, F_SECOND)}),
    "third_occurrence_black_turn_distinct_memories": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("b", 0)]),
         "b": ("W", "B", 0, [("x2", 0)]),
         "x2": ("B", "X", 0, [("c", 0)]),
         "c": ("W", "C", 0, [("x3", 0)]),
         "x3": ("B", "X", 0, [("d", 0)]),
         "d": ("W", "D", 0, [("MATE", 0)])},
        ["a"], {"a": (True, F_THREEFOLD, None, F_SECOND)}),
    "same_board_on_other_turn_is_not_repetition": (
        {"a": ("W", "P|w", 0, [("x", 0)]),
         "x": ("B", "P|b", 0, [("c", 0)]),
         "c": ("W", "C", 0, [("MATE", 0)])},
        ["a"], {"a": (False, 0, 2, 0)}),
    "fifty_ok_50_moves": (chain(50), ["w0"], {"w0": (False, 0, 50, 0)}),
    "fifty_fail_51_moves": (chain(51), ["w0"], {"w0": (True, F_FIFTY, None, 0)}),
    "deep_red_on_mate_is_audit_not_failure": (
        {"a": ("W", "A", 0, [("MATE", F_DEEPRED)])},
        ["a"], {"a": (False, 0, 1, F_DEEPRED)}),
    "star_flag_audit": (
        {"a": ("W", "A", F_STAR, [("MATE", 0)])},
        ["a"], {"a": (False, 0, 1, F_STAR)}),
    "shared_subtree_two_starts": (
        {"s1": ("W", "S1", 0, [("x", 0), ("bad", 0)]),
         "s2": ("W", "S2", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("c", 0)]),
         "c": ("W", "C", 0, [("MATE", 0)]),
         "bad": ("B", "BAD", 0, [("g", 0)]),
         "g": ("W", "G", F_GAP, [])},
        ["s1", "s2"], {"s1": (True, F_GAP, None, 0), "s2": (False, 0, 2, 0)}),
    "cycle_without_exit": (
        {"a": ("W", "A", 0, [("x", 0)]),
         "x": ("B", "X", 0, [("a", 0)])},
        ["a"], {"a": (True, F_CYCLE, None, 0)}),
}
