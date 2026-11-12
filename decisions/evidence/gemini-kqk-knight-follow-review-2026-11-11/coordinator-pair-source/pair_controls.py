"""Paired-graph comparison controls for omitted or inconsistent records."""
from copy import deepcopy
from io import StringIO

from pair_graphs import compare

START = "1k6/3Q4/8/1K6/8/8/8/8 w - - 0 1"
NEXT = "k7/3Q4/1K6/8/8/8/8/8 w - - 0 1"
PHASE4 = "Queen(Play { phase: Mate })"


def fixture():
    independent = {
        0: {"fen": START, "phase": 4,
            "memory": {"mode": "start", "target_phase": 1, "target_rule": None, "last_rule_id": None},
            "candidates": [{"move": "b5b6", "rule": "4.1", "terminal": None, "replies": [["b8a8", 1]]}]},
        1: {"fen": NEXT, "phase": 4,
            "memory": {"mode": "continue_rule", "target_phase": None, "target_rule": "4.1", "last_rule_id": "4.1"},
            "candidates": [{"move": "d7b7", "rule": "4.2", "terminal": "mate", "replies": []}]},
    }
    author = {
        10: {"fen": START, "memory": PHASE4,
             "candidates": [{"move": "b5b6", "rule": "4.1", "terminal": False, "replies": [("b8a8", 11)]}]},
        11: {"fen": NEXT, "memory": PHASE4,
             "candidates": [{"move": "d7b7", "rule": "4.2", "terminal": True, "replies": []}]},
    }
    return independent, author


def observed(mutate):
    independent, author = fixture()
    mutate(independent, author)
    stream = StringIO()
    count, author_coverage, independent_coverage, _ = compare(independent, author, [(0, 10)], stream, False)
    return count, author_coverage, independent_coverage, stream.getvalue()


count, author_coverage, independent_coverage, rows = observed(lambda *_: None)
assert author_coverage == {10, 11} and independent_coverage == {0, 1} and not rows
assert count["successor_memories_compared"] == 1
checks = [
    ("black_replies", lambda i, a: a[10]["candidates"][0]["replies"].clear()),
    ("candidate_contexts", lambda i, a: a[10]["candidates"].clear()),
    ("candidate_contexts", lambda i, a: a[10]["candidates"][0].update(rule="4.2")),
    ("successor_terminal", lambda i, a: a[10]["candidates"][0].update(replies=[("b8a8", None)])),
    ("successor_board", lambda i, a: a[11].update(fen=START)),
    ("successor_memory", lambda i, a: a[11].update(memory="Queen(Play { phase: BuildCage })")),
    ("white_memory", lambda i, a: a[10].update(memory="Unknown")),
    ("terminal_choice", lambda i, a: a[11]["candidates"][0].update(terminal=False)),
    ("unpaired_duplicate_context", lambda i, a: a[10]["candidates"].append(deepcopy(a[10]["candidates"][0]))),
]
for issue, mutate in checks:
    count, _, _, rows = observed(mutate)
    assert count[issue] and count["mismatching_white_records"] and issue in rows, issue
print(f"{1 + len(checks)} comparison controls passed")
