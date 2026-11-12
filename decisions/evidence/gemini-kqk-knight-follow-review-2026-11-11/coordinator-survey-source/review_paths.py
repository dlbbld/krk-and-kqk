"""Analyze finite, explicit turn-by-turn chess policy graphs.

Board keys include the side to move and exclude controller memory and clocks.
Each graph edge is one legal ply. Ordinary terminal states have no edges.
The caller supplies chess facts and the complete policy graph.
"""
from collections import defaultdict, deque
from dataclasses import dataclass


def reverse_topological(children):
    parents = [[] for _ in children]
    remaining = [len(targets) for targets in children]
    ready = deque(i for i, n in enumerate(remaining) if n == 0)
    for parent, targets in enumerate(children):
        for child in targets:
            parents[child].append(parent)
    order = []
    while ready:
        child = ready.popleft()
        order.append(child)
        for parent in parents[child]:
            remaining[parent] -= 1
            if remaining[parent] == 0:
                ready.append(parent)
    reaches_cycle = {i for i, n in enumerate(remaining) if n}
    return order, parents, reaches_cycle


def path_between(children, source, target):
    parent = {source: None}
    pending = [source]
    while pending and target not in parent:
        origin = pending.pop()
        for child in children[origin]:
            if child not in parent:
                pending.append(child)
                parent[child] = origin
    if target not in parent:
        raise ValueError(f"No path from {source} to {target}")
    path = [target]
    while path[-1] != source:
        path.append(parent[path[-1]])
    return path[::-1]


def repetition(children, boards, topological):
    groups = defaultdict(list)
    rank = [None] * len(children)
    for i, node in enumerate(topological):
        rank[node] = i
        groups[boards[node]].append(node)
    seen = [0] * len(children)
    stamp = 0
    repeated = set()
    witness = None
    eligible = 0
    for nodes in groups.values():
        if len(nodes) < 3:
            continue
        eligible += 1
        node_indices = {node: index for index, node in enumerate(nodes)}
        last_rank = rank[nodes[-1]]
        lengths = [1] * len(nodes)
        following = [None] * len(nodes)
        for index in range(len(nodes) - 2, -1, -1):
            source = nodes[index]
            stamp += 1
            pending = list(children[source])
            for child in pending:
                seen[child] = stamp
            while pending:
                node = pending.pop()
                if rank[node] > last_rank:
                    continue
                same_board = node_indices.get(node)
                if same_board is not None:
                    length = 1 + lengths[same_board]
                    if length > lengths[index]:
                        lengths[index] = length
                        following[index] = same_board
                    continue
                for child in children[node]:
                    if seen[child] != stamp and rank[child] <= last_rank:
                        seen[child] = stamp
                        pending.append(child)
            if lengths[index] >= 3:
                repeated.add(source)
                if witness is None:
                    second = following[index]
                    third = following[second]
                    witness = path_between(children, source, nodes[second])
                    witness.extend(path_between(children, nodes[second], nodes[third])[1:])
    return repeated, witness, eligible


def backwards(parents, starting):
    affected = set(starting)
    queue = deque(affected)
    while queue:
        for parent in parents[queue.popleft()]:
            if parent not in affected:
                affected.add(parent)
                queue.append(parent)
    return affected


@dataclass
class Analysis:
    lengths: list
    clock_distance: list
    repeats: set
    repetition_witness: list | None
    repetition_eligible_boards: int
    reaches_cycle: set
    parents: list

    def success(self, root):
        return (self.lengths[root] is not None and root not in self.repeats
                and self.clock_distance[root] < 100)


def analyze(children, boards, white_to_move, is_mate, is_live):
    """Compute universal mate, possible threefold, and zero-clock fifty-move failures.

    For acyclic prefixes the latest live state determines the fifty-move check.
    Cyclic prefixes already fail from possible repetition. Clock distances are
    left undefined for those prefixes to avoid extrapolation beyond a draw.
    """
    order, parents, reaches_cycle = reverse_topological(children)
    repeated, witness, eligible = repetition(children, boards, order[::-1])
    repeats = backwards(parents, repeated) | reaches_cycle
    lengths = [None] * len(children)
    clock_distance = [None] * len(children)
    for node in order:
        targets = children[node]
        if is_mate[node]:
            lengths[node] = 0
        elif targets and all(lengths[child] is not None for child in targets):
            lengths[node] = max(lengths[child] for child in targets) + white_to_move[node]
        lengths_to_live = [clock_distance[child] + 1 for child in targets
                           if clock_distance[child] >= 0]
        if is_live[node]:
            lengths_to_live.append(0)
        clock_distance[node] = max(lengths_to_live, default=-1)
    return Analysis(lengths, clock_distance, repeats, witness, eligible, reaches_cycle, parents)
