"""Independent audit of the B2 repair (Claude Code, 2026-12-01).

Runs the two review programs from the command line and prints one JSON
object of observations. The base of every case is Grok's frozen KRK
quarter-board program behind the pilot adapter, used as it is archived; the
auditor's wrappers add one fault at one place. Two real starts are used:

    MATE   8/8/8/8/8/1R6/8/k1K5 w - - 0 1    mate in one, Ra3
    LONG   8/8/8/8/8/8/4R3/3K2k1 w - - 0 1   Kd2, then Black has Kh1 or Kf1; mate in six

    python audit.py REPOSITORY_ROOT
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
ADAPTERS = ROOT / 'decisions/evidence/shared-review-checker-2026-12-01/adapters'
EARLIER = ROOT / 'decisions/evidence'
sys.path[:0] = [str(TOOLS), str(ADAPTERS)]
import chess  # noqa: E402
import review_checker as checker  # noqa: E402

MATE = '8/8/8/8/8/1R6/8/k1K5 w - - 0 1'
LONG = '8/8/8/8/8/8/4R3/3K2k1 w - - 0 1'
AFTER_H1 = '8/8/8/8/8/8/3KR3/7k w - - 0 1'   # LONG after 1. Kd2 Kh1
AFTER_F1 = '8/8/8/8/8/8/3KR3/5k2 w - - 0 1'  # LONG after 1. Kd2 Kf1
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join([str(TOOLS), str(ADAPTERS)]))
WRAPPER = """
import chess
import grok_krk_quarter as base

FAULT = 'NAME'
LONG = '8/8/8/8/8/8/4R3/3K2k1'
AFTER_H1 = '8/8/8/8/8/8/3KR3/7k'
BAD = dict(move='zz99', rule='T', step=None, one_move=False, expect='reply', token=None)


class Box:
    '''An ordinary object: Python hashes it by identity, so two equal memories never meet.'''
    def __init__(self, value):
        self.value = value


def start_memory(board):
    memory = base.start_memory(board)
    if FAULT == 'start' and board.board_fen() == LONG:
        return [memory]
    return Box(memory) if FAULT == 'identity' else memory


def decide(board, memory):
    options = base.decide(board, memory.value if FAULT == 'identity' else memory)
    here = board.board_fen()
    if FAULT == 'option' and here == LONG:
        return options + [BAD]
    if FAULT == 'option first' and here == LONG:
        return [BAD] + options
    if FAULT == 'number' and here == AFTER_H1:
        return 7
    if FAULT == 'notes' and here == AFTER_H1:
        return {'options': options, 'notes': 7}
    if FAULT == 'step' and here == AFTER_H1:
        return [dict(option, step=[1]) for option in options]
    if FAULT == 'mark is None' and here == AFTER_H1:
        return [dict(option, one_move=None) for option in options]
    if FAULT == 'mark is 1' and here == AFTER_H1:
        return [dict(option, one_move=1) for option in options]
    if FAULT == 'mark is left out' and here == AFTER_H1:
        return [{key: value for key, value in option.items() if key != 'one_move'} for option in options]
    if FAULT == 'rule is a float' and here == AFTER_H1:
        return [dict(option, rule=3.2) for option in options]
    return options


def after_reply(board, token):
    memory = base.after_reply(board, token)
    if FAULT == 'reply' and board.board_fen() == AFTER_H1:
        return [memory]
    return Box(memory) if FAULT == 'identity' else memory
"""
NO_REPLY_FUNCTION = "from grok_krk_quarter import start_memory, decide\n"


def write_case(folder, name, text, fens=(MATE, LONG)):
    case = folder / name
    case.mkdir()
    (case / 'selector.py').write_text(text)
    (case / 'starts').write_text(''.join(fen + '\n' for fen in fens))
    return case


def blind(case, selector=None, starts=None, *extra):
    selector, starts = selector or case / 'selector.py', starts or case / 'starts'
    process = subprocess.run([sys.executable, str(TOOLS / 'review_checker.py'), '--selector', str(selector),
                              '--piece', 'R', '--starts', str(starts), '--output', str(case / 'out'), *extra],
                             env=ENV, capture_output=True, text=True)
    result = {'exit': process.returncode}
    if 'Traceback' in process.stderr:
        result['aborted'] = process.stderr.splitlines()[-1]
    if not (case / 'out/summary.json').exists():
        result['result written'] = False
        return result
    summary = json.loads((case / 'out/summary.json').read_text())
    reached = (case / 'out/reached.tsv').read_text().splitlines()
    result.update({
        'mating starts': summary['starts that mate under every option and reply'], 'maximum': summary['maximum'],
        'exploration complete': summary['exploration complete'],
        'states': summary['states (board with memory, White to move)'],
        'failures': {k: v for k, v in summary['starts affected, by failure'].items() if v},
        'per-start.tsv': (case / 'out/per-start.tsv').read_text(),
        'boards in reached.tsv': len(reached),
        'reached row after Kd2 Kf1': next((row for row in reached if row.startswith(AFTER_F1)), None),
        'findings': [{key: record[key] for key in ('finding', 'board', 'detail', 'line')}
                     for record in map(json.loads, (case / 'out/findings.jsonl').read_text().splitlines())]})
    return result


def pair(case, graph, output=None):
    output = output or case / 'paired'
    files = {name: output.parent / f'{output.name}-{name}' for name in ('result.json', 'states.jsonl', 'differences.jsonl')}
    process = subprocess.run(
        [sys.executable, str(TOOLS / 'review_paired_compare.py'), '--selector', str(case / 'selector.py'),
         '--piece', 'R', '--graph', str(graph), '--starts', str(case / 'starts'), '--output', str(files['result.json']),
         '--states', str(files['states.jsonl']), '--differences', str(files['differences.jsonl'])],
        env=ENV, capture_output=True, text=True)
    result = {'exit': process.returncode}
    if 'Traceback' in process.stderr:
        result['aborted'] = process.stderr.splitlines()[-1]
    if not files['result.json'].exists():
        result['result written'] = False
        return result
    data = json.loads(files['result.json'].read_text())
    for key in ('comparison complete', 'complete equivalence on every paired state', 'paired states',
                'author nodes not reached by pairing'):
        result[key] = data.get(key)
    result['differences'] = {k: v for k, v in data.get('differences', {}).items() if v}
    result['witnesses'] = [{'kind': kind, 'board': item['board'], 'detail': item['detail']}
                           for kind in ('selector exception', 'selector result that cannot be read')
                           for item in data.get('examples', {}).get(kind, [])]
    rows = [json.loads(line) for line in files['states.jsonl'].read_text().splitlines()]
    result['state rows'] = len(rows)
    result['state rows with selector moves'] = sum('selector moves' in row for row in rows)
    sibling = [row for row in rows if row['board'] == AFTER_F1]
    result['trace row after Kd2 Kf1'] = (
        {key: sibling[0].get(key) for key in ('author moves', 'selector moves')} if sibling else None)
    faulty = [row for row in rows if row['board'] == LONG]
    result['trace row at the long start'] = (
        {key: faulty[0][key] for key in faulty[0] if key.startswith('selector ') and key != 'selector memory'}
        if faulty else None)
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
    clean = write_case(folder, 'clean', WRAPPER.replace('NAME', 'none'))
    seen['no fault'] = {'blind check': blind(clean)}
    graph = author_graph(clean, folder / 'clean.tsv')
    seen['no fault']['paired comparison'] = pair(clean, graph)

    # ---- The fixtures of the earlier audits
    fixtures = seen['fixtures of the earlier audits'] = {}
    starts = EARLIER / 'quarter-review-preflight-audit-2026-12-01/raising_starts.txt'
    for name, path in (('B2: memory is an ordinary dataclass',
                        EARLIER / 'selector-exception-repair-audit-2026-12-01/unhashable_memory_selector.py'),
                       ('B1: decide raises at one state',
                        EARLIER / 'quarter-review-preflight-audit-2026-12-01/raising_selector.py')):
        case = folder / ('fixture-' + str(len(fixtures)))
        case.mkdir()
        fixtures[name] = blind(case, path, starts)

    # ---- B2: one fault at one place; the mate-in-one start must keep its result
    faults = seen['B2: one unusable return at one place'] = {}
    for fault, label in (('start', 'start_memory returns a list for the long start only'),
                         ('reply', 'after_reply returns a list after one of the two Black replies (Kh1)'),
                         ('option', 'decide adds an unreadable option to its good ones at the long start'),
                         ('option first', 'the same with the unreadable option first'),
                         ('number', 'decide returns a number after Kd2 Kh1'),
                         ('notes', 'decide returns notes that are a number after Kd2 Kh1'),
                         ('step', 'decide gives a list as step after Kd2 Kh1')):
        case = write_case(folder, 'fault-' + fault.replace(' ', '-'), WRAPPER.replace('NAME', fault))
        faults[label] = {'blind check': blind(case), 'paired comparison': pair(case, graph)}
        # Over the files of the complete and equivalent comparison of the selector without a fault.
        over = pair(case, graph, clean / 'paired')
        faults[label]['paired comparison over an earlier success'] = {
            key: over.get(key) for key in ('exit', 'comparison complete', 'complete equivalence on every paired state')}
        pair(clean, graph)
    missing = write_case(folder, 'no-reply-function', NO_REPLY_FUNCTION)
    faults['the file has no after_reply function'] = {'blind check': blind(missing), 'paired comparison': pair(missing, graph)}

    # ---- Stricter reading of the options, and memory hashed by identity
    more = seen['related behaviour'] = {}
    for fault, label in (('mark is None', 'one_move is None after Kd2 Kh1'),
                         ('mark is 1', 'one_move is the number 1 after Kd2 Kh1'),
                         ('mark is left out', 'one_move is left out after Kd2 Kh1'),
                         ('rule is a float', 'the rule is the number 3.2 instead of text after Kd2 Kh1'),
                         ('identity', 'memory is an ordinary object, hashed by identity')):
        case = write_case(folder, 'more-' + str(len(more)), WRAPPER.replace('NAME', fault))
        result = {'blind check': blind(case), 'paired comparison': pair(case, graph)}
        result['blind check']['findings'] = result['blind check'].get('findings', [])[:2]
        result['paired comparison']['witnesses'] = result['paired comparison'].get('witnesses', [])[:2]
        more[label] = result
    # Memory hashed by identity on a start with long lines: equal memories never meet, so the states multiply.
    deep = '8/8/5k2/8/8/2R5/8/K7 w - - 0 1'
    plain = write_case(folder, 'deep-plain', WRAPPER.replace('NAME', 'none'), [deep])
    boxed = write_case(folder, 'deep-identity', WRAPPER.replace('NAME', 'identity'), [deep])
    keys = ('exit', 'mating starts', 'maximum', 'exploration complete', 'states', 'failures')
    more['one start with long lines, memory as the adapter gives it'] = {
        key: value for key, value in blind(plain).items() if key in keys}
    more['the same start, memory hashed by identity, state limit 20000'] = {
        key: value for key, value in blind(boxed, None, None, '--max-states', '20000').items() if key in keys}
    return seen


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        print(json.dumps(run(Path(folder)), indent=2))
