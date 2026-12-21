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
    ('direct', '8/8/8/8/8/8/8/K1k1B2B w - - 0 1'),
    ('longest', None),
]

# Preserve the specific defence leading to 28.Bd7. With both sides
# prolonging the game the same starting position gives a different line.
DIRECT = """
h1b7 c1d1 e1h4 d1c2 a1a2 c2c3 a2a3 c3c4 a3a4 c4c5
b7a6 c5b6 a6f1 b6c5 f1e2 c5d4 a4b4 d4e3 e2a6 e3e4
b4c4 e4e5 h4f2 e5d6 f2d4 d6c6 a6b5 c6d6 b5a4 d6c7
c4c5 c7b7 a4c6 b7a6 c6d5 a6a7 c5c4 a7b8 d5e4 b8c7
d4c5 c7d7 e4d5 d7c7 c4b5 c7b8 c5b6 b8c8 d5c6 c8b8
b5a6 b8c8 b6a5 c8b8 c6d7 b8a8 a5b4 a8b8 b4d6 b8a8
d7c6
""".split()


def direct_game(binary, fen):
    """Check every ply against the controller and extract its labels."""
    rows = ['fen\tmove\trule\tname']
    for ply, token in enumerate(DIRECT):
        choices = replay.run(binary, 'play', fen, *DIRECT[:ply]).splitlines()[1:]
        matches = [row for row in choices if row.split('\t')[1] == token]
        if len(matches) != 1:
            raise ValueError(f'direct game diverges at ply {ply + 1}: {token}')
        rows.append(matches[0])
    game = replay.build_game('\n'.join(rows), fen)
    game.headers['Source'] = replay.source_digest()
    return game


def score(game, slug, labels, mating_rules):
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
        reply = next(nodes, None)
        black = ''
        if reply:
            black = board.san(reply.move)
            board.push(reply.move)
        else:
            mating_rules.add(rule)
        rows.append(f'| {number} | {white} | {rule} {name} | {black} |')
    rows += ['', f'[Annotated PGN](examples/kbbk/{slug}.pgn)']
    return '\n'.join(rows)


def check_trainer(executable, positions):
    """Check the UCI process as a GUI would, retaining the complete move list."""
    with chess.engine.SimpleEngine.popen_uci(str(executable.resolve())) as engine:
        for slug, start, length in positions:
            for attacker in [chess.WHITE, chess.BLACK]:
                board = start.copy() if attacker else start.mirror()
                for ply in range(2 * length - 1):
                    # Only the defender can claim with an arbitrary intended
                    # move. An attacker must play a permitted continuation.
                    if board.is_game_over(claim_draw=board.turn != attacker) or board.is_repetition(3):
                        raise ValueError(f'premature end in {slug} at {board.fen()}')
                    # Follow the specified direct game by limiting the search
                    # to its next move. A later defence may still last longer.
                    roots = None
                    if slug == 'direct':
                        move = chess.Move.from_uci(DIRECT[ply])
                        if not attacker:
                            move = chess.Move(chess.square_mirror(move.from_square),
                                              chess.square_mirror(move.to_square))
                        roots = [move]
                    result = engine.play(board, chess.engine.Limit(depth=1), root_moves=roots,
                                         info=chess.engine.INFO_SCORE)
                    remaining = length - (ply + 1) // 2
                    mate = result.info['score'].pov(attacker).mate()
                    if (result.move not in board.legal_moves or mate is None or mate < remaining
                            or (roots is None and mate != remaining)
                            or (roots is not None and result.move not in roots)):
                        raise ValueError(f'bad UCI move or score in {slug} at {board.fen()}')
                    board.push(result.move)
                if not board.is_checkmate():
                    raise ValueError(f'missing UCI mate in {slug}')
    print(f'{2 * len(positions)} UCI games checked')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='refresh PGNs and the marked scores')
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
    mating_rules = set()
    updates = {}
    positions = []
    for slug, fen in GAMES:
        game = direct_game(binary, fen) if slug == 'direct' else replay.validate(binary, fen)
        length = int(game.headers['WhiteMoveCount'])
        positions.append((slug, game.board(), length))
        if slug == 'direct' and length != 31:
            raise ValueError('the direct game must mate on move 31')
        if slug == 'longest' and length != maximum:
            raise ValueError('the longest game does not reach the audited maximum')
        # The portable examples identify their source. Binary hashes depend
        # on the platform and belong in the development run record.
        game.headers.pop('BinarySHA256', None)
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
        table = score(game, slug, labels, mating_rules)
        doc = before + begin + '\n\n' + table + '\n\n' + end + after

    if mating_rules != {'5.6(2)', '5.7'}:
        raise ValueError('the examples must show mate in both 5.6 and 5.7')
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
