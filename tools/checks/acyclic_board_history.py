"""Path-local third-occurrence checks for a finite acyclic game graph.

Each board group maps an occurrence's parent node to the nodes immediately
after that occurrence. White arrivals use ordinary children; a Black-turn
occurrence uses the replies to that particular White move. Graph memory is
not part of the board group. Only groups large enough for three visits need
searching; the returned maximum is explicitly restricted to those groups.
"""


def repetition_groups(children, groups, topological):
    rank = [0] * len(children)
    for i, node in enumerate(topological):
        rank[node] = i
    assert len(topological) == len(children)
    stamp = [0] * len(children)
    serial = 0
    eligible = violating = maximum = 0
    for occurrences in groups.values():
        if len(occurrences) < 3:
            continue
        eligible += 1
        nodes = sorted(occurrences, key=rank.__getitem__)
        last = rank[nodes[-1]]
        reach = [0] * len(nodes)
        for i, source in enumerate(nodes[:-1]):
            targets = {node: 1 << j for j, node in enumerate(nodes) if j > i}
            needed = sum(targets.values())
            serial += 1
            pending = list(occurrences[source])
            for child in pending:
                stamp[child] = serial
            found = 0
            while pending and found != needed:
                node = pending.pop()
                if rank[node] > last:
                    continue
                found |= targets.get(node, 0)
                for child in children[node]:
                    if stamp[child] != serial and rank[child] <= last:
                        stamp[child] = serial
                        pending.append(child)
            reach[i] = found
        longest = [1] * len(nodes)
        for i in range(len(nodes)-1, -1, -1):
            bits = reach[i]
            while bits:
                lowest = bits & -bits
                j = lowest.bit_length()-1
                bits ^= lowest
                longest[i] = max(longest[i], 1 + longest[j])
        chain = max(longest)
        maximum = max(maximum, chain)
        violating += chain >= 3
    return {'groups_with_at_least_three_occurrences': eligible,
            'maximum_chain_within_those_groups': maximum,
            'groups_with_a_third_visit_on_one_path': violating}


def controls():
    """Compare actual group analysis with complete-path counting on toy DAGs."""
    from collections import defaultdict
    import random
    rng = random.Random(20261021)
    for _ in range(250):
        n = rng.randrange(3, 10)
        children = [[j for j in range(i+1, n) if rng.random() < .4] for i in range(n)]
        white = [rng.randrange(3) for _ in range(n)]
        black = [rng.randrange(3) for _ in range(n)]
        wg = defaultdict(dict); bg = defaultdict(dict)
        for node in range(n):
            wg[white[node]][node] = children[node]
            if children[node]:
                bg[black[node]][node] = children[node]

        def oracle(node, wc, bc):
            wc = wc.copy(); wc[white[node]] = wc.get(white[node], 0)+1
            if wc[white[node]] >= 3:
                return True
            if children[node]:
                bc = bc.copy(); bc[black[node]] = bc.get(black[node], 0)+1
                if bc[black[node]] >= 3:
                    return True
            return any(oracle(child, wc, bc) for child in children[node])

        expected = any(oracle(node, {}, {}) for node in range(n))
        actual = any(repetition_groups(children, groups, list(range(n)))[
            'groups_with_a_third_visit_on_one_path'] for groups in [wg, bg])
        assert actual == expected
    return 250
