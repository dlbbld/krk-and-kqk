"""Independent audit of the preflight repairs A1-A4 (Claude Code, 2026-12-01).

Runs the two review programs from the command line on small selector files
written here, and prints one JSON object of observations. The selectors are
the auditor's own; they belong to no mating method. Helpers for toy author
graphs come from tests/test_review_checker.py.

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
sys.path[:0] = [str(TOOLS), str(ROOT / 'tests')]
import chess  # noqa: E402
import review_checker as checker  # noqa: E402
import high_level_review_compare as by_board  # noqa: E402
import test_review_checker as toys  # noqa: E402

CORNER = '7k/8/7K/8/8/8/8/R7 w - - 0 1'     # Kh6 Ra1 against Kh8: Ra8 mates, Rg1 stalemates
SHUTTLE = '7k/8/6K1/8/8/8/8/5R2 w - - 0 1'  # Kg6 Rf1 against Kh8: Black only has h8-g8-h8
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / 'tests'), str(TOOLS)]))
HEAD = """
import chess
def opt(move, rule='T', expect='reply', token=None, one_move=False, step=None):
    return dict(move=move, rule=rule, step=step, one_move=one_move, expect=expect, token=token)
"""
PLAIN = """
def start_memory(board): return None
def after_reply(board, token): return None
"""
LOOKAHEAD = PLAIN + """
def decide(board, memory):
    before = [move.uci() for move in board.legal_moves
              if board.piece_at(move.from_square).piece_type == chess.ROOK and chess.square_rank(move.to_square) == 7]
    for uci in ('a1a2', 'h8g8', 'a2a3', 'g8h8'):    # looks ahead and never takes the moves back
        board.push_uci(uci)
    rook = board.pieces(chess.ROOK, chess.WHITE).pop()
    return [opt(RETURN, expect='mate')]
"""
WRECK = """
from test_review_checker import shuttle
inner = shuttle(2)
def spoil(board):
    board.clear()
    board.set_piece_at(chess.A1, chess.Piece(chess.KING, chess.WHITE))
    board.turn = chess.BLACK
def start_memory(board):
    memory = inner.start_memory(board); SPOIL(board); return memory
def decide(board, memory):
    result = inner.decide(board, memory); SPOIL(board); return result
def after_reply(board, token):
    memory = inner.after_reply(board, token); SPOIL(board); return memory
"""
MARKS = """
def start_memory(board): return 0
def after_reply(board, token): return token
def decide(board, memory):
    if memory == 0:
        return [FIRST, SECOND]
    if memory == 1:
        return [opt('f2f1', 'S', token=2)]
    return [opt('f1f8', 'M', 'mate')]
"""
GAP_LATER = """
def start_memory(board): return 0
def after_reply(board, token): return token
def decide(board, memory):
    if memory == 0:
        return [opt('f1f2', token=1)]
    return {'gap': 'T.2', 'reason': 'no instruction'}
"""
RING = PLAIN + """
def decide(board, memory):
    rook = board.pieces(chess.ROOK, chess.WHITE).pop()
    if chess.square_file(rook) != 5:
        return {'gap': 'T.gap', 'reason': 'rook has left the f-file'}
    nxt = {chess.F1: chess.F2, chess.F2: chess.F3, chess.F3: chess.F1}[rook]
    options = [opt(chess.Move(rook, nxt).uci())]
    if rook == chess.F1 and board.king(chess.BLACK) == chess.H8:
        options.append(opt('f1e1', 'T.leave'))
    return options
"""
RAISING = """
from test_review_checker import shuttle
inner = shuttle(2)
start_memory, after_reply = inner.start_memory, inner.after_reply
def decide(board, memory):
    if memory == 2:
        raise KeyError('phase table has no entry for this position')
    return inner.decide(board, memory)
"""
BRANCHING = """
from test_review_checker import branching
toy = branching(1, 3)
start_memory, decide, after_reply = toy.start_memory, toy.decide, toy.after_reply
"""


def blind(folder, name, source, fens, *extra):
    case = folder / name
    case.mkdir()
    (case / 'selector.py').write_text(HEAD + source)
    (case / 'starts').write_text(''.join(fen + '\n' for fen in fens))
    process = subprocess.run([sys.executable, str(TOOLS / 'review_checker.py'), '--selector', str(case / 'selector.py'),
                              '--piece', 'R', '--starts', str(case / 'starts'), '--output', str(case / 'out'), *extra],
                             env=ENV, capture_output=True, text=True)
    result = {'exit': process.returncode}
    if 'Traceback' in process.stderr:
        result['crashed'] = process.stderr.splitlines()[-1]
        result['output folder written'] = (case / 'out/summary.json').exists()
    elif (case / 'out/summary.json').exists():
        summary = json.loads((case / 'out/summary.json').read_text())
        result.update({
            'mating starts': summary['starts that mate under every option and reply'],
            'maximum': summary['maximum'], 'exploration complete': summary['exploration complete'],
            'failures': {k: v for k, v in summary['starts affected, by failure'].items() if v},
            'audit findings': {k: v for k, v in summary['starts affected, by audit finding'].items() if v},
            'per-start.tsv': (case / 'out/per-start.tsv').read_text(),
            'reached.tsv': (case / 'out/reached.tsv').read_text(),
            'findings': [json.loads(line)['finding'] + ': ' + json.loads(line)['detail']
                         for line in (case / 'out/findings.jsonl').read_text().splitlines()][:8]})
    return result, case


def pair(case, graph, *extra, output='paired'):
    files = {name: case / f'{output}-{name}' for name in ('result.json', 'states.jsonl', 'differences.jsonl')}
    process = subprocess.run(
        [sys.executable, str(TOOLS / 'review_paired_compare.py'), '--selector', str(case / 'selector.py'),
         '--piece', 'R', '--graph', str(graph), '--starts', str(case / 'starts'), '--output', str(files['result.json']),
         '--states', str(files['states.jsonl']), '--differences', str(files['differences.jsonl']), *extra],
        env=ENV, capture_output=True, text=True)
    result = {'exit': process.returncode}
    if 'Traceback' in process.stderr:
        result['crashed'] = process.stderr.splitlines()[-1]
        result['result file written'] = files['result.json'].exists()
        return result
    data = json.loads(files['result.json'].read_text())
    for key in ('comparison complete', 'reason', 'complete equivalence on every paired state', 'paired states',
                'author nodes not reached by pairing'):
        if key in data:
            result[key] = data[key]
    result['differences'] = {k: v for k, v in data.get('differences', {}).items() if v}
    result['state rows'] = len(files['states.jsonl'].read_text().splitlines())
    return result


def graph_of(selector, fen, folder, name):
    return toys.author_graph(selector, fen, folder).rename(folder / name)


def pick(result, *keys):
    return {key: result[key] for key in keys if key in result}


def run(folder):
    seen = {'programs': {name: hashlib.sha256((TOOLS / name).read_bytes()).hexdigest()
                         for name in ('review_checker.py', 'review_paired_compare.py')}}
    two = graph_of(toys.shuttle(2), SHUTTLE, folder, 'two.tsv')

    # ---- A1: a selector that changes the board it was given
    a1 = seen['A1'] = {}
    a1['lookahead, returns a move from the changed board (a3a8)'], _ = blind(
        folder, 'a1-illegal', LOOKAHEAD.replace('RETURN', 'chess.Move(rook, chess.A8).uci()'), [CORNER])
    a1['the same lookahead, returns the move found before it (a1a8)'], _ = blind(
        folder, 'a1-legal', LOOKAHEAD.replace('RETURN', 'before[0]'), [CORNER])
    clean, clean_case = blind(folder, 'a1-clean', WRECK.replace('SPOIL', '(lambda board: None)'), [SHUTTLE])
    spoiled, spoiled_case = blind(folder, 'a1-spoiled', WRECK.replace('SPOIL', 'spoil'), [SHUTTLE])
    a1['all three functions wreck their board: blind result equals that of the clean selector'] = {
        'equal': clean == spoiled, **pick(spoiled, 'exit', 'maximum', 'failures', 'per-start.tsv')}
    a1['all three functions wreck their board: paired comparison'] = pair(spoiled_case, two)
    a1['clean selector: paired comparison'] = pair(clean_case, two)

    # ---- A3: one-move marks within one rule and step
    a3 = seen['A3'] = {}
    mate, wait = "opt('f1f8', 'T', 'mate'%s)", "opt('f1f2', 'T', token=1%s)"
    for name, first, second in (
            ('mark on the mate only', mate % ', one_move=True', wait % ''),
            ('mark on the other move only', mate % '', wait % ', one_move=True'),
            ('both marked', mate % ', one_move=True', wait % ', one_move=True'),
            ('neither marked', mate % '', wait % ''),
            ('marked, different steps', mate % ', one_move=True, step=1', wait % ', step=2'),
            ('marked, different rules', mate % ', one_move=True', wait.replace("'T'", "'U'") % ''),
            ('one move twice, marked once', wait % ', one_move=True', wait % '')):
        result, _ = blind(folder, 'a3-' + name.replace(' ', '-').replace(',', ''),
                          MARKS.replace('FIRST', first).replace('SECOND', second), [SHUTTLE])
        a3[name] = pick(result, 'exit', 'maximum', 'audit findings', 'failures', 'per-start.tsv')

    # ---- A4: boards without a move in the reached table
    a4 = seen['A4'] = {}
    gap, _ = blind(folder, 'a4-gap-at-start', PLAIN + "def decide(board, memory): return {'gap': 'T', 'reason': 'none'}\n",
                   [CORNER])
    a4['gap at the start'] = pick(gap, 'exit', 'failures', 'per-start.tsv', 'reached.tsv')
    later, later_case = blind(folder, 'a4-gap-later', GAP_LATER, [SHUTTLE])
    a4['gap after one move'] = pick(later, 'exit', 'failures', 'per-start.tsv', 'reached.tsv')
    empty, _ = blind(folder, 'a4-no-move', PLAIN + 'def decide(board, memory): return []\n', [CORNER])
    a4['no move and no gap'] = pick(empty, 'exit', 'failures', 'reached.tsv')
    with open(later_case / 'out/reached.tsv') as stream:
        table = by_board.read_reached(stream)
    a4['the board comparison reads the table as'] = sorted((board, sorted(moves)) for board, moves in table.items())
    board_result = folder / 'by-board.json'
    process = subprocess.run([sys.executable, str(TOOLS / 'high_level_review_compare.py'), '--graph', str(two),
                              '--per-start', str(later_case / 'out/per-start.tsv'),
                              '--reached', str(later_case / 'out/reached.tsv'), '--output', str(board_result)],
                             env=ENV, capture_output=True, text=True)
    a4['board comparison of the gap selector with an author graph that plays on'] = {
        'exit': process.returncode,
        'report': json.loads(board_result.read_text()) if board_result.exists() else process.stderr.splitlines()[-1:]}

    # ---- A2: resource limits
    a2 = seen['A2'] = {}
    stopped, stopped_case = blind(folder, 'a2-stopped', toys.SHUTTLE_SELECTOR.replace('shuttle(4)', 'shuttle(30)'),
                                  [SHUTTLE], '--max-states', '10')
    a2['blind run stopped at a state limit of 10'] = pick(stopped, 'exit', 'exploration complete', 'failures')
    long_graph = graph_of(toys.shuttle(30), SHUTTLE, folder, 'long.tsv')
    summary = str(stopped_case / 'out/summary.json')
    a2['pairing with that summary'] = pair(stopped_case, long_graph, '--blind-summary', summary)
    a2['pairing with that summary and a graph file that does not exist'] = pair(
        stopped_case, folder / 'missing.tsv', '--blind-summary', summary)
    a2['pairing without the summary (the option is not required)'] = pair(stopped_case, long_graph, output='free')
    a2['pairing with the summary of another selector'] = pair(
        spoiled_case, two, '--blind-summary', str(clean_case / 'out/summary.json'), output='other')
    a2['pairing with the complete summary of the same selector'] = pair(
        clean_case, two, '--blind-summary', str(clean_case / 'out/summary.json'), output='same')
    other_piece = json.loads((clean_case / 'out/summary.json').read_text())
    other_piece['piece'] = 'Q'
    (clean_case / 'queen-summary.json').write_text(json.dumps(other_piece))
    a2['pairing with a summary for the other piece'] = pair(
        clean_case, two, '--blind-summary', str(clean_case / 'queen-summary.json'), output='queen')
    for limit in (2, 3):  # shuttle(2): one start and two successors
        a2[f'forward pairing of 3 pairs with --max-work {limit}'] = pair(
            clean_case, two, '--max-work', str(limit), output=f'work-{limit}')
    _, branch_case = blind(folder, 'a2-branching', BRANCHING, [SHUTTLE])
    branch_graph = graph_of(toys.branching(1, 3), SHUTTLE, folder, 'branch.tsv')
    enough = next(limit for limit in range(1, 60) if pair(
        branch_case, branch_graph, '--max-work', str(limit), output=f'try-{limit}')['exit'] == 0)
    a2['two continuations on each side: smallest --max-work that completes'] = enough
    a2['two continuations on each side: enough work'] = pair(branch_case, branch_graph, '--max-work', str(enough))
    # The next run writes into the same three files as the complete run before it.
    a2['two continuations on each side: one unit less, into the same output files'] = pair(
        branch_case, branch_graph, '--max-work', str(enough - 1))
    left = json.loads((branch_case / 'paired-result.json').read_text())
    a2['result file after that inconclusive run'] = {key: left.get(key) for key in (
        'comparison complete', 'reason', 'complete equivalence on every paired state', 'paired states')}
    a2['exits for every --max-work below enough'] = sorted({pair(
        branch_case, branch_graph, '--max-work', str(limit), output=f'low-{limit}')['exit'] for limit in range(1, enough)})

    # ---- Earlier controls, with the auditor's own cases
    earlier = seen['earlier controls'] = {}
    boards = [checker.make_board(chess.G6, rook, king, chess.ROOK).fen()
              for rook, king in ((chess.F1, chess.H8), (chess.F2, chess.G8), (chess.F3, chess.H8),
                                 (chess.F1, chess.G8), (chess.F2, chess.H8), (chess.F3, chess.G8))]
    orders = [boards[i:] + boards[:i] for i in range(6)] + [boards[::-1], boards[::2] + boards[1::2],
                                                           boards[1::2] + boards[::2], boards[3:] + boards[:3][::-1]]
    outcomes = set()
    for number, order in enumerate(orders):
        result, _ = blind(folder, f'ring-{number}', RING, order)
        outcomes.add(json.dumps(pick(result, 'exit', 'mating starts', 'failures'), sort_keys=True))
    earlier['F2: six starts on one cycle of boards, a gap behind one of them, ten orders of the starts'] = [
        json.loads(item) for item in sorted(outcomes)]
    none, _ = blind(folder, 'no-starts', RING, [])
    earlier['F3: empty start file'] = pick(none, 'exit', 'mating starts', 'maximum', 'exploration complete')
    _, stalemate_case = blind(folder, 'f1-stalemate',
                              PLAIN + "def decide(board, memory): return [opt('a1g1', expect='mate')]\n", [CORNER])
    # The method programs export a stalemate as a failed node with an edge that has no reply.
    stalemate_graph = folder / 'stalemate.tsv'
    stalemate_graph.write_text(f'source\ttoy\nmethod\ttoy\nnode\t0\t1\t1\t-\t{CORNER}\tNone\nedge\t0\t0\ta1g1\t-\t-\tT toy\n')
    earlier['F1: selector states mate where its move stalemates'] = pair(stalemate_case, stalemate_graph)
    _, either_case = blind(folder, 'f1-either',
                           PLAIN + "def decide(board, memory): return [opt('a1g1', expect='either')]\n", [CORNER])
    earlier['F1: selector allows either ending where its move stalemates (the blind check fails it)'] = pair(
        either_case, stalemate_graph)
    _, mate_case = blind(folder, 'f1-mate', PLAIN + "def decide(board, memory): return [opt('a1a8', expect='mate')]\n",
                         [CORNER])
    mate_graph = graph_of(toys.toy(lambda b, m: [toys.option('a1a8', expect='mate')]), CORNER, folder, 'mate.tsv')
    earlier['F1: selector states mate where its move mates'] = pair(mate_case, mate_graph)
    third, _ = blind(folder, 'c1-third', toys.SHUTTLE_SELECTOR, [SHUTTLE])
    earlier['C1: third occurrence of a board'] = pick(third, 'exit', 'mating starts', 'maximum', 'failures', 'per-start.tsv')
    rows = [line.split('\t') for line in two.read_text().splitlines()]
    (folder / 'no-roots.tsv').write_text(''.join(
        '\t'.join(row[:2] + ['0'] + row[3:] if row[0] == 'node' else row) + '\n' for row in rows))
    earlier['C4: author graph without starts'] = pair(clean_case, folder / 'no-roots.tsv', output='no-roots')

    # ---- Outside A1-A4: a selector that raises, and a missing input file
    other = seen['outside A1-A4'] = {}
    other['selector raises at one reachable state: blind check'], raising_case = blind(folder, 'raising', RAISING, [SHUTTLE])
    other['selector raises at one reachable state: pairing'] = pair(raising_case, two)
    other['pairing with a graph file that does not exist'] = pair(clean_case, folder / 'missing.tsv', output='missing')
    return seen


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        print(json.dumps(run(Path(folder)), indent=2))
