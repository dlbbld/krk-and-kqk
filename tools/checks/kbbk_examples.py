"""Rebuild or check the KBBK development scores and annotated PGNs."""
import argparse
from pathlib import Path
import re
import sys

import chess.engine
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import kbbk_validate as replay

METHOD = ROOT / 'docs/methods/kbbk-central-pair-method.md'
EXAMPLES = METHOD.parent / 'examples/kbbk'

# Use a fixed position for each lesson. The final game is computed from
# the complete graph so it remains an actual maximum after a rule change.
GAMES = [
    ('corner', '8/7k/8/4BK2/4B3/8/8/8 w - - 0 1'),
    ('setup', '8/8/8/8/3k4/8/8/2K1B2B w - - 0 1'),
    ('switch', '8/8/8/4BK2/4B3/8/k7/8 w - - 0 1'),
    ('b1', '8/8/8/3B4/2KB4/8/8/1k6 w - - 0 1'),
    ('longest', None),
]


def score(game, slug, labels, mating_orders):
    board = game.board()
    rows = [f'`{board.fen()}`', '', '| Move | White | Rule | Black |',
            '| --- | --- | --- | --- |']
    nodes = iter(game.mainline())
    for node in nodes:
        number = board.fullmove_number
        white = board.san(node.move)
        board.push(node.move)
        tag = re.fullmatch(r'\[%rule (\S+)\] (.+)\.', node.comment)
        if not tag:
            raise ValueError(f'missing move label in {slug}, move {number}')
        rule, name = tag.groups()
        labels.add((rule, name))
        # Both orders have the same rule labels. Black receives the
        # first check in the corner or one square along the edge.
        if rule == '5.3(1)':
            mating_orders.add(board.king(chess.BLACK) in chess.SquareSet(chess.BB_CORNERS))
        reply = next(nodes, None)
        black = ''
        if reply:
            black = board.san(reply.move)
            board.push(reply.move)
        rows.append(f'| {number} | {white} | {rule} {name} | {black} |')
    rows += ['', f'[Annotated PGN](examples/kbbk/{slug}.pgn)']
    return '\n'.join(rows)


def check_trainer(executable, positions):
    """Check the UCI process as a GUI would, retaining the complete move list."""
    with chess.engine.SimpleEngine.popen_uci(str(executable.resolve())) as engine:
        for slug, start, maximum in positions:
            for attacker in [chess.WHITE, chess.BLACK]:
                board = start.copy() if attacker else start.mirror()
                for ply in range(2 * maximum - 1):
                    # Only the defender can claim with an arbitrary intended
                    # move. An attacker must play a permitted continuation.
                    if board.is_game_over(claim_draw=board.turn != attacker) or board.is_repetition(3):
                        raise ValueError(f'premature end in {slug} at {board.fen()}')
                    result = engine.play(board, chess.engine.Limit(depth=1), info=chess.engine.INFO_SCORE)
                    remaining = maximum - (ply + 1) // 2
                    if (result.move not in board.legal_moves
                            or result.info['score'].pov(attacker).mate() != remaining):
                        raise ValueError(f'bad UCI move or score in {slug} at {board.fen()}')
                    board.push(result.move)
                if not board.is_checkmate():
                    raise ValueError(f'missing UCI mate in {slug}')
    print(f'{2 * len(positions)} UCI games checked')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='refresh PGNs and the five marked scores')
    parser.add_argument('--binary', type=Path, default=replay.BINARY)
    parser.add_argument('--engine', type=Path, help='also check the KBBK training engine')
    args = parser.parse_args()
    binary = args.binary.resolve()
    audit = replay.run(binary, 'audit').splitlines()
    if audit[0] != f'source\t{replay.source_digest()}':
        raise ValueError('rebuild the KBBK binary before checking examples')
    inventory = {(number, name) for _, number, count, name in
                 (row.split('\t') for row in audit if row.startswith('rule\t'))
                 if int(count) > 0}
    maximum = int(next(row.split('\t')[1] for row in audit if row.startswith('maximum\t')))
    doc = METHOD.read_text(encoding='utf-8')
    labels = set()
    mating_orders = set()
    updates = {}
    positions = []
    for slug, fen in GAMES:
        game = replay.validate(binary, fen)
        positions.append((slug, game.board(), int(game.headers['WhiteMoveCount'])))
        if slug == 'longest' and int(game.headers['WhiteMoveCount']) != maximum:
            raise ValueError('the longest game does not reach the audited maximum')
        # The portable examples identify their source. Binary hashes depend
        # on the platform and belong in the development run record.
        del game.headers['BinarySHA256']
        game.headers['Event'] = f'KBBK Central Pair development ({slug})'
        output = game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True))
        path = EXAMPLES / f'{slug}.pgn'
        updates[path] = output + '\n'
        begin = f'<!-- kbbk {slug} -->'
        end = f'<!-- /kbbk {slug} -->'
        if doc.count(begin) != 1 or doc.count(end) != 1:
            raise ValueError(f'missing or duplicate score markers for {slug}')
        before, rest = doc.split(begin)
        _, after = rest.split(end)
        table = score(game, slug, labels, mating_orders)
        doc = before + begin + '\n\n' + table + '\n\n' + end + after

    if len(mating_orders) != 2:
        raise ValueError('the examples must show both orders of the final checks')
    formal = doc.split('## Playing instructions\n')[1].split('## Explanations\n')[0]
    headings = set(re.findall(r'\*\*(\d+\.\d+) ([^*]+?)\.\*\*', formal))
    if inventory != headings:
        raise ValueError(f'controller and rule headings differ: {inventory ^ headings}')
    if {number for number, _ in headings} != {rule.split('(')[0] for rule, _ in labels}:
        raise ValueError('games and instruction headings cover different rules')
    for rule, name in labels:
        if f'**{rule} {name}.**' not in formal:
            raise ValueError(f'missing rule or step in instructions: {rule} {name}')
    steps = set(re.findall(r'\*\*(\d+\.\d+\(\d+\)) ([^*]+?)\.\*\*', formal))
    if not steps.issubset(labels):
        raise ValueError(f'missing steps in games: {steps - labels}')
    if args.engine:
        check_trainer(args.engine, positions)
    updates[METHOD] = doc
    for path, content in updates.items():
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
        elif path.read_text(encoding='utf-8') != content:
            raise ValueError(f'stale game or score: {path.name}')
    print(f'{len(GAMES)} games, {len(headings)} rules, {len(labels)} move labels')


if __name__ == '__main__':
    main()
