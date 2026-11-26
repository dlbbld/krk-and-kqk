"""Controls run by the coordinator against the frozen Gemini harness."""
import chess
import finish_measurement as finish
import kqk_method as method
import measure


def history_graph(moves, reverse=False):
    start = chess.Board("7k/8/8/8/8/8/3Q4/K7 w - - 0 1")
    snapshots = [(*method.extract_pieces(start), "snapshot-0")]
    for n, (white_uci, black_uci) in enumerate(moves, 1):
        for uci in (white_uci, black_uci):
            assert chess.Move.from_uci(uci) in start.legal_moves, start.fen()
            start.push_uci(uci)
        snapshots.append((*method.extract_pieces(start), f"snapshot-{n}"))
    graph = measure.MeasurementGraph()
    rows = []
    for i, (white_uci, black_uci) in enumerate(moves):
        edge = measure.EdgeOutcome(white_uci, "3.4", 3, black_replies=[
            (black_uci, snapshots[i + 1], None),
        ])
        rows.append((snapshots[i], measure.NodeData(3, "3.4", edges=[edge])))
    rows.append((snapshots[-1], measure.NodeData(4, "4.2", edges=[
        measure.EdgeOutcome("d2d8", "4.2", 4, immediate_mate=True),
    ])))
    graph.nodes.update(reversed(rows) if reverse else rows)
    cycles, topo = finish.compute_sccs_and_topo(graph)
    assert not cycles
    white, black, witnesses = finish.check_actual_history_repetitions(graph, cycles, topo)
    graph.solve_dp()
    finish.propagate_up_dag(graph, topo, white, black)
    return bool(white), bool(black), graph.nodes[snapshots[0]].success, witnesses


def failures_and_cached_audits(reverse=False):
    graph = measure.MeasurementGraph()
    one = (0, 11, 63, "root-1")
    two = (0, 11, 63, "root-2")
    shared = (8, 11, 55, "shared")
    descendant = (0, 11, 63, "descendant")
    good = measure.EdgeOutcome("d2d8", "4.2", 4, immediate_mate=True)
    extension = measure.EdgeOutcome("a1a2", "3.4", 3, black_replies=[("h8h7", shared, None)])
    bad = measure.EdgeOutcome("d2d8", "3.4", 3, immediate_failure="STALEMATE")
    child = measure.EdgeOutcome("a2a1", "3.4", 3, black_replies=[("h7h8", descendant, None)])
    rows = [
        (one, measure.NodeData(3, "3.4", edges=[good, extension])),
        (two, measure.NodeData(3, "3.4", edges=[extension, good])),
        (shared, measure.NodeData(3, "3.4", edges=[child])),
        (descendant, measure.NodeData(3, "3.4", edges=[bad], audit_flags={"MISMATCH_WHITE:3.4"})),
    ]
    graph.nodes.update(reversed(rows) if reverse else rows)
    graph.solve_dp()
    cycle, topo = finish.compute_sccs_and_topo(graph)
    assert not cycle
    finish.propagate_up_dag(graph, topo, set(), set())
    for root in (one, two):
        node = graph.nodes[root]
        assert not node.success and node.max_len == -1
        assert "STALEMATE" in node.fail_reasons and "MISMATCH_WHITE:3.4" in node.audit_flags


def fifty_move_boundary():
    graph = measure.MeasurementGraph()
    nodes = [(0, 11, 63, str(i)) for i in range(51)]
    final = measure.EdgeOutcome("d2d8", "4.2", 4, immediate_mate=True)
    graph.nodes[nodes[-1]] = measure.NodeData(4, "4.2", edges=[final])
    for before, after in zip(nodes[:-1], nodes[1:]):
        edge = measure.EdgeOutcome("a1a2", "3.4", 3, black_replies=[("h8h7", after, None)])
        graph.nodes[before] = measure.NodeData(3, "3.4", edges=[edge])
    graph.solve_dp()
    cycles, order = finish.compute_sccs_and_topo(graph)
    assert not cycles
    finish.propagate_up_dag(graph, order, set(), set())
    assert graph.nodes[nodes[1]].success and graph.nodes[nodes[1]].max_len == 50
    assert not graph.nodes[nodes[0]].success and "FIFTY_MOVE_LIMIT" in graph.nodes[nodes[0]].fail_reasons


def main():
    white_three = [("a1a2", "h8h7"), ("a2a1", "h7h8"),
                   ("a1b1", "h8h7"), ("b1a1", "h7h8")]
    black_three = [("a1a2", "h8h7"), ("a2b1", "h7h8"),
                   ("b1a2", "h8h7"), ("a2b2", "h7h8"), ("b2a2", "h8g8")]
    two_only = [("a1a2", "h8h7"), ("a2a1", "h7h8")]
    for reverse in (False, True):
        for path, expected in ((white_three, (True, False, False)),
                               (black_three, (False, True, False)),
                               (two_only, (False, False, True))):
            result = history_graph(path, reverse)
            assert result[:3] == expected, (path, result)
            assert bool(result[3]) == any(expected[:2]), result
        failures_and_cached_audits(reverse)
    fifty_move_boundary()
    print("PASS: White-only and Black-only third visits, a second-visit control, failure and audit propagation through a shared descendant, reverse order, and the fifty-move boundary.")


if __name__ == "__main__":
    main()
