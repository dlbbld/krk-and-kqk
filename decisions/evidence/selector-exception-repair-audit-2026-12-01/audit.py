"""Independent audit of the B1 repair (Claude Code, 2026-12-01).

Runs the two review programs from the command line on small selector files
written here, and prints one JSON object of observations. The selectors are
the auditor's own; they belong to no mating method.

    python audit_b1.py REPOSITORY_ROOT
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(sys.argv[1]).resolve()
TOOLS = ROOT / 'tools'
sys.path[:0] = [str(TOOLS)]
import chess  # noqa: E402
import review_checker as checker  # noqa: E402

CORNER = '7k/8/7K/8/8/8/8/R7 w - - 0 1'     # Kh6 Ra1 against Kh8: Ra8 mates
SHUTTLE = '7k/8/6K1/8/8/8/8/5R2 w - - 0 1'  # Kg6 Rf1 against Kh8: Black only has h8-g8-h8
ENV = dict(os.environ, PYTHONPATH=str(TOOLS))
HEAD = """
import chess
def opt(move, rule='T', expect='reply', token=None, one_move=False, step=None):
    return dict(move=move, rule=rule, step=step, one_move=one_move, expect=expect, token=token)
def rook_of(board):
    return board.pieces(chess.ROOK, chess.WHITE).pop()
"""
# From the corner start: Ra8 mate. From the shuttle start: Rf2, Rf1, Rf8 mate, counting its moves.
BASE = """
FAULT = 'NAME'
def start_memory(board):
    if FAULT == 'start' and rook_of(board) == chess.F1:
        raise ValueError('cannot classify this start')
    return WRAP(0)
def after_reply(board, token):
    if FAULT == 'reply' and token == 2:
        raise IndexError('reply table too short')
    return WRAP(token)
def decide(board, memory):
    memory = UNWRAP(memory)
    rook = rook_of(board)
    if rook == chess.A1:
        return [opt('a1a8', 'T.mate', 'mate')]
    if FAULT == 'decide' and memory == 2:
        raise KeyError('no entry for this position')
    if memory >= 2:
        return RESULT([opt(chess.Move(rook, chess.F8).uci(), 'T.mate', 'mate')])
    return [opt('f1f2' if rook == chess.F1 else 'f2f1', 'T.wait', token=memory + 1, step=STEP)]
"""
# From the shuttle start the same move under the same rule twice, continued with count 1 and with count 3;
# the game ends with Rf8 mate once the count is 4.
BRANCH = """
FAULT = 'NAME'
def start_memory(board):
    return 'start'
def after_reply(board, token):
    if FAULT == 'reply' and token == 2:
        raise IndexError('reply table too short')
    return token
def decide(board, memory):
    rook = rook_of(board)
    if memory == 'start':
        return [opt('f1f2', 'T.wait', token=1), opt('f1f2', 'T.wait', token=3)]
    if FAULT == 'decide' and memory == 2:
        raise KeyError('no entry for this position')
    if board.king(chess.BLACK) == chess.H8 and memory >= 4:
        return [opt(chess.Move(rook, chess.F8).uci(), 'T.mate', 'mate')]
    return [opt('f1f2' if rook == chess.F1 else 'f2f1', 'T.wait', token=memory + 1)]
"""


def source(template, fault='none', wrap='', unwrap='', result='', step='None'):
    return (HEAD + template.replace('NAME', fault).replace('UNWRAP', unwrap).replace('WRAP', wrap)
            .replace('RESULT', result).replace('STEP', step))


def write_case(folder, name, text, fens):
    case = folder / name
    case.mkdir()
    (case / 'selector.py').write_text(text)
    (case / 'starts').write_text(''.join(fen + '\n' for fen in fens))
    return case


def blind(case, *extra):
    process = subprocess.run([sys.executable, str(TOOLS / 'review_checker.py'), '--selector', str(case / 'selector.py'),
                              '--piece', 'R', '--starts', str(case / 'starts'), '--output', str(case / 'out'), *extra],
                             env=ENV, capture_output=True, text=True)
    result = {'exit': process.returncode}
    if 'Traceback' in process.stderr:
        result['aborted'] = process.stderr.splitlines()[-1]
        result['result written'] = (case / 'out/summary.json').exists()
        return result
    if not (case / 'out/summary.json').exists():
        result['ended without a result'] = True
        return result
    summary = json.loads((case / 'out/summary.json').read_text())
    result.update({
        'mating starts': summary['starts that mate under every option and reply'], 'maximum': summary['maximum'],
        'failures': {k: v for k, v in summary['starts affected, by failure'].items() if v},
        'per-start.tsv': (case / 'out/per-start.tsv').read_text(),
        'findings': [{key: record[key] for key in ('finding', 'board', 'memory', 'detail', 'line')}
                     for record in map(json.loads, (case / 'out/findings.jsonl').read_text().splitlines())]})
    return result


def pair(case, graph, output, *extra):
    files = {name: output.parent / f'{output.name}-{name}' for name in ('result.json', 'states.jsonl', 'differences.jsonl')}
    process = subprocess.run(
        [sys.executable, str(TOOLS / 'review_paired_compare.py'), '--selector', str(case / 'selector.py'),
         '--piece', 'R', '--graph', str(graph), '--starts', str(case / 'starts'), '--output', str(files['result.json']),
         '--states', str(files['states.jsonl']), '--differences', str(files['differences.jsonl']), *extra],
        env=ENV, capture_output=True, text=True)
    result = {'exit': process.returncode}
    if 'Traceback' in process.stderr:
        result['aborted'] = process.stderr.splitlines()[-1]
        result['result written'] = files['result.json'].exists()
        return result
    if not files['result.json'].exists():
        result['ended without a result'] = True
        return result
    data = json.loads(files['result.json'].read_text())
    for key in ('comparison complete', 'reason', 'complete equivalence on every paired state', 'paired states',
                'author nodes not reached by pairing'):
        if key in data:
            result[key] = data[key]
    result['differences'] = {k: v for k, v in data.get('differences', {}).items() if v}
    result['exception witnesses'] = [{key: item[key] for key in ('board', 'selector memory', 'detail')}
                                     for item in data.get('examples', {}).get('selector exception', [])]
    rows = [json.loads(line) for line in files['states.jsonl'].read_text().splitlines()]
    result['state rows'] = len(rows)
    result['state rows with moves on both sides'] = sum('selector moves' in row for row in rows)
    result['records in the difference file'] = len(files['differences.jsonl'].read_text().splitlines())
    return result


def author_graph(case, path):
    """The play of a selector file from its starts, in the format of the author's exported graph."""
    selector = checker.load_selector(case / 'selector.py')
    walk = checker.Walk(selector, chess.ROOK)
    walk.run([checker.squares(chess.Board(fen), chess.ROOK) for fen in (case / 'starts').read_text().split('\n') if fen])
    lengths, _ = walk.lengths()
    lines = ['source\ttoy', 'method\ttoy']
    for number, (wk, wp, bk, memory) in enumerate(walk.key):
        board = checker.make_board(wk, wp, bk, chess.ROOK).fen()
        lines.append(f'node\t{number}\t{int(number in walk.roots)}\t0\t{lengths[number]}\t{board}\t{memory!r}')
    for number, edges in enumerate(walk.edges):
        for choice, (uci, rule, step, kind, children, _) in enumerate(edges):
            label = rule if step is None else f'{rule}({step})'
            if kind == 'mate':
                lines.append(f'edge\t{number}\t{choice}\t{uci}\t-\t-\t{label} toy')
            for child in children:
                reply = chess.Move(walk.key[number][2], walk.key[child][2]).uci()
                lines.append(f'edge\t{number}\t{choice}\t{uci}\t{reply}\t{child}\t{label} toy')
    path.write_text('\n'.join(lines) + '\n')
    return path


def run(folder):
    seen = {'programs': {name: hashlib.sha256((TOOLS / name).read_bytes()).hexdigest()
                         for name in ('review_checker.py', 'review_paired_compare.py')}}
    both = [CORNER, SHUTTLE]

    # ---- B1: an exception in each of the three functions, with a second start that mates
    good = write_case(folder, 'good', source(BASE), both)
    seen['selector without a fault'] = blind(good)
    graph = author_graph(good, folder / 'good.tsv')
    seen['selector without a fault, paired with its own graph'] = pair(good, graph, folder / 'good-paired')
    b1 = seen['B1: exception in one function'] = {}
    for fault in ('start', 'decide', 'reply'):
        case = write_case(folder, 'raise-' + fault, source(BASE, fault), both)
        b1[fault + ': blind check'] = blind(case)
        b1[fault + ': paired comparison'] = pair(case, graph, folder / f'raise-{fault}-paired')
        # Into the files of the complete, equivalent comparison of the selector without a fault.
        b1[fault + ': paired comparison written over an earlier success'] = pair(case, graph, folder / 'good-paired')
        pair(good, graph, folder / 'good-paired')

    # ---- B1: an exception while several continuations of one move are matched
    twice = seen['B1: exception inside one of two continuations'] = {}
    branch = write_case(folder, 'branch', source(BRANCH), [SHUTTLE])
    twice['selector without a fault: blind check'] = blind(branch)
    branch_graph = author_graph(branch, folder / 'branch.tsv')
    twice['selector without a fault: paired comparison'] = pair(branch, branch_graph, folder / 'branch-paired')
    for fault in ('decide', 'reply'):
        case = write_case(folder, 'branch-' + fault, source(BRANCH, fault), [SHUTTLE])
        twice[fault + ': blind check'] = blind(case)
        twice[fault + ': paired comparison'] = pair(case, branch_graph, folder / f'branch-{fault}-paired')

    # ---- Other ways a selector's own fault reaches the programs
    other = seen['other selector faults'] = {}
    cases = {
        'memory is a dict (not hashable)': source(BASE, wrap="(lambda count: {'count': count})", unwrap="(lambda m: m['count'])"),
        'memory is an ordinary dataclass (not hashable)': (
            'from dataclasses import dataclass\n@dataclass\nclass Memory:\n    count: int\n'
            + source(BASE, wrap='Memory', unwrap='(lambda m: m.count)')),
        'memory is a frozen dataclass (hashable), for comparison': (
            'from dataclasses import dataclass\n@dataclass(frozen=True)\nclass Memory:\n    count: int\n'
            + source(BASE, wrap='Memory', unwrap='(lambda m: m.count)')),
        'decide returns a number at one state': source(BASE, result='(lambda options: 7)'),
        'decide returns options with notes that are a number': source(
            BASE, result="(lambda options: {'options': options, 'notes': 7})"),
        'an option has a list as its step': source(BASE, step='[1]'),
        'decide ends the program at one state (SystemExit)': source(BASE, result='(lambda options: exit(3))'),
    }
    for name, text in cases.items():
        case = write_case(folder, 'other-' + str(len(other)), text, both)
        other[name] = {'blind check': blind(case), 'paired comparison': pair(case, graph, folder / f'other-{len(other)}-paired')}
    return seen


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        print(json.dumps(run(Path(folder)), indent=2))
