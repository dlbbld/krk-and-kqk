from review_paths import analyze

# 1. Cross-boundary 3-fold board repetition + 100-ply clock branch masked by a sibling cycle:
# Node 0 (White, board "B0") branches to:
#   - Cycle: 1 ("C_B") <-> 2 ("C_W")
#   - Acyclic 3-fold repetition of "B0" across distinct memories: 0 -> 3 -> 4 ("B0") -> 5 -> 6 ("B0") -> 7 (mate)
#   - Acyclic 100-ply live path ending in mate at node 108
children = [[1, 3, 8], [2], [1], [4], [5], [6], [7], []] + [[i + 1] for i in range(8, 108)] + [[]]
boards = ["B0", "C_B", "C_W", "B1", "B0", "B1", "B0", "MATE"] + [f"P{i}" for i in range(8, 109)]
white = [True, False, True, False, True, False, True, False] + [i % 2 == 0 for i in range(8, 109)]
mate = [False] * 7 + [True] + [False] * 100 + [True]
live = [True] * 7 + [False] + [True] * 100 + [False]

res = analyze(children, boards, white, mate, live)
assert res.repetition_witness is None          # GAP: 0 -> 4 -> 6 3-fold repetition of "B0" has no witness
assert res.repetition_eligible_boards == 0     # GAP: "B0" omitted because node 0 is in reaches_cycle
assert res.clock_distance[0] is None           # GAP: 100-ply 50-move failure on branch 8..108 is masked

print('Gemini synthetic control reproduced the cyclic-root reporting limits')
