"""Negative controls for the received Gemini KRK quarter measurement harness.

Pinned to the raw harness hash below. Extract its actual graph-analysis body
without importing the selector or launching the exhaustive run. Synthetic
graphs test the analyzer, not the chess method. Exit zero means the audit ran;
the returned harness_accepted field is the verdict on the received analyzer.
"""
import argparse
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path

HARNESS_SHA256 = '7b6fc3dc828ce7e3ceac130b81101865b373175f401d83ba8b34088437d118b6'


def analyzer(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == HARNESS_SHA256, 'Different harness; this audit is pinned.'
    tree = ast.parse(raw.decode('utf-8-sig'))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')

    def assignment(node, name):
        return isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets)

    start = next(i for i, n in enumerate(main.body) if assignment(n, 'VISITING'))
    end = next(i for i, n in enumerate(main.body) if assignment(n, 'mean_L'))
    body = main.body[start:end + 1]
    # Leave analysis unchanged; omit only the unnecessary process-wide recursion setting.
    body = [n for n in body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
            and ast.unparse(n.value.func) == 'sys.setrecursionlimit')]
    result = ast.parse('''return {
        'missing_roots': sum(u in missing_or_illegal for u in initial_nodes),
        'rook_lost_roots': sum(u in rook_lost_nodes for u in initial_nodes),
        'cycle_roots': sum(u in cycle_nodes for u in initial_nodes),
        'twofold_roots': start_2fold_any,
        'threefold_roots': threefold_starts,
        'all_start_maximum': max_L,
        'all_start_mean': mean_L,
    }''').body[0]
    wrapper = ast.parse('def analyze(graph, initial_nodes):\n    pass\n').body[0]
    wrapper.body = body + [result]
    module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), wrapper], type_ignores=[])
    namespace = {}
    exec(compile(ast.fix_missing_locations(module), str(path) + ':extracted-analysis', 'exec'), namespace)
    return namespace['analyze']


def transition(source, target):
    return (target[0], target[1], 'toy-white', target[3], [(target[2], 0, 'toy-black')])


def terminal(node, code=1):
    return (7, node[1], 'toy-terminal', node[3], [(node[2], code, '')])


def check(path):
    analyze = analyzer(path)

    def run(graph, root):
        with contextlib.redirect_stdout(io.StringIO()):
            return analyze(graph, [root])

    root = (0, 1, 2, 'start')
    baseline = run({root: ('Toy', 0, [terminal(root)])}, root)
    assert baseline['all_start_maximum'] == 1 and baseline['threefold_roots'] == 0

    # A -> B -> A -> C -> A is acyclic in method memory, but repeats A thrice.
    nodes = [root, (3, 1, 4, 'b'), (0, 1, 2, 'a2'), (5, 1, 6, 'c'), (0, 1, 2, 'a3')]
    graph = {u: ('Toy', 0, [transition(u, v)]) for u, v in zip(nodes, nodes[1:])}
    graph[nodes[-1]] = ('Toy', 0, [terminal(nodes[-1])])
    repeated = run(graph, root)
    assert repeated['twofold_roots'] == 1
    assert repeated['threefold_roots'] == 0, 'Expected to reproduce the pinned harness defect.'

    # One losing choice disqualifies an all-choice success despite another mate.
    failed = run({root: ('Toy', 0, [terminal(root), terminal(root, code=3)])}, root)
    assert failed['rook_lost_roots'] == 1
    assert failed['all_start_maximum'] == failed['all_start_mean'] == 1

    # The analyzer excludes cyclic roots from max_moves, then indexes them anyway.
    cycle = {root: ('Toy', 0, [transition(root, root)])}
    try:
        run(cycle, root)
    except KeyError:
        cycle_error = 'KeyError'
    else:
        raise AssertionError('Expected the pinned harness to fail reporting a cyclic root.')

    return {
        'harness_sha256_raw': HARNESS_SHA256,
        'checker_sha256_lf': hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'scope': 'Synthetic analyzer controls only; no independent selector or exhaustive chess run executed.',
        'harness_accepted': False,
        'baseline': baseline,
        'threefold_control': {'expected_threefold_roots': 1, 'observed': repeated},
        'failure_statistics_control': {'expected_all_start_statistics': None, 'observed': failed},
        'cycle_reporting_control': {'expected': 'Report failing cyclic root without indexing a missing mating value', 'observed': cycle_error},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--harness', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.harness)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
