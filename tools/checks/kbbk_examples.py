"""Rebuild or check the KBBK development scores and annotated PGNs."""
import argparse
from pathlib import Path
import re
import sys

import chess.engine
import chess.pgn
import chess.svg

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import kbbk_validate as replay

METHOD = ROOT / 'docs/methods/kbbk-central-pair-method.md'
EXAMPLES = METHOD.parent / 'examples/kbbk'

# In the c2 start both replies to 3.Bd5+ are possible. The move
# 4.Kb3 is the same, but the order of the two checks changes.
C2 = '8/8/8/8/K7/8/kBB5/8 w - - 0 1'
PHASE_ZERO = {
    'save': 'Ba3 Ka1 Bd5 Kb1 Kb3 Ka1 Bb2+ Kb1 Be4#',
    'c2-b1': 'Ba3 Ka1 Be4 Ka2 Bd5+ Kb1 Kb3 Ka1 Bb2+ Kb1 Be4#',
    'c2-a1': 'Ba3 Ka1 Be4 Ka2 Bd5+ Ka1 Kb3 Kb1 Be4+ Ka1 Bb2#',
}

# All three mates in the supplied game follow Jerry's line through 15.Bb6+.
JERRY = '8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1'
SHARED = ('Bg2+ Ke5 Bb2+ Kf5 Bd4 Ke6 Be4 Ke7 Kf2 Ke6 Kf3 Kd6 Kf4 Ke6 '
          'Kg5 Ke7 Kf5 Kd6 Kf6 Kd7 Bc5 Kd8 Bd5 Kd7 Ke5 Ke8 Ke6 Kd8 Bb6+')
ESCAPE = SHARED + ' Ke8 Bc6+ Kf8 Kf6 Kg8 Kg6'
LINES = {
    'corner': SHARED + ' Kc8 Bc6 Kb8 Kd6 Kc8 Kc5 Kb8 Kb5 Kc8 Ka6 Kb8 Bd7 Ka8 Bc5 Kb8 Bd6+ Ka8 Bc6#',
    'f8': ESCAPE + ' Kf8 Bc5+ Kg8 Bd5+ Kh8 Bd4#',
    'h8': ESCAPE + ' Kh8 Bc5 Kg8 Bd5+ Kh8 Bd4#',
    **PHASE_ZERO,
}

# Outside the six fixed lines, both sides prolong play at every choice.
# Obtain the final start from the complete graph.
GAMES = [
    ('corner', JERRY, 24),
    ('f8', JERRY, 21),
    ('h8', JERRY, 21),
    ('mate', '8/8/8/8/8/k7/8/K2B2B1 w - - 0 1', 1),
    ('diagonals', '8/8/8/8/8/4k3/2B4B/K7 w - - 0 1', 28),
    ('save', '8/8/8/8/K3B3/8/kB6/8 w - - 0 1', 5),
    ('c2-b1', C2, 6),
    ('c2-a1', C2, 6),
    ('defended', '8/8/8/8/4B3/2K5/kB6/8 w - - 0 1', 24),
    ('check', '1k1K4/8/2B5/8/3B4/8/8/8 w - - 0 1', 23),
    ('switch', 'B4Bk1/8/5K2/8/8/8/8/8 w - - 0 1', 27),
    ('direct', '8/8/8/8/8/8/8/K1k1B2B w - - 0 1', 26),
    ('ba6', '8/8/8/8/8/4k3/4B3/K3B3 w - - 0 1', 29),
    ('bc5', '8/8/8/8/4k3/1B6/8/K5B1 w - - 0 1', 30),
    ('bd6', '8/8/8/8/4k3/1B6/7B/7K w - - 0 1', 30),
    ('six', '8/8/8/8/6k1/8/1K5B/1B6 w - - 0 1', 20),
    ('turn', '8/5k2/8/4B3/4B3/8/1K6/8 w - - 0 1', 22),
    ('longest', None, 32),
]

# Each key is a ply, counting from the start of the example. Check the
# move as well so regenerating a different line cannot silently reuse a note.
C2_NOTES = {
    1: ('Ba3', 'The bishop on c2 must leave b3 free for our king.', 'Gb3'),
    3: ('Be4', 'Keep b1 covered and prepare to step to d5.', 'Ge4b1 Be4d5'),
    5: ('Bd5+', 'Black can go to a1 or b1. Play Kb3 against either reply.',
        'Ra1 Rb1 Ba4b3'),
}
OPENINGS = {
    'diagonals': {
        1: ('Be5', 'The king on a1 blocks no route to the centre.', 'Ga1h8 Gc2e4'),
        2: ('Kf3', 'Black guards e4. Aim for d5 on the same long diagonal.', 'Re4 Gd5 Ba8h1'),
        3: ('Bb3', 'From b3 the bishop already controls d5.', 'Gb3d5'),
        4: ('Ke4', 'Black guards d5 and attacks the bishop on e5.', 'Re4e5 Re4d5'),
        5: ('Bh8', 'The bishops cover d4, d5 and e5. Every reply allows Bd5.',
            'Gh8d4 Gb3d5 Gd4 Gd5 Ge5'),
        7: ('Bd5', "Black's next move decides where the dark bishop belongs.", 'Bd4 Be5'),
        9: ('Be5', 'Black is below the centre. The bishops take the fifth rank.', 'Gd5 Ge5'),
    },
    'save': {
        1: ('Ba3', 'Our king protects a3. The bishop still covers b2.', 'Ga4a3 Ga3b2'),
        3: ('Bd5', 'Cover a2 and let Black go to b1.', 'Gd5a2 Gb1'),
        5: ('Kb3', 'Our king takes over a2 and c2.', 'Gb3a2 Gb3c2'),
        9: ('Be4#', 'Both bishops are back on their starting squares.', 'Gb2 Ge4'),
    },
    'c2-b1': {
        **C2_NOTES,
        8: ('Ka1', 'Check on b2 first, then mate on e4.', 'Ba3b2 Bd5e4'),
    },
    'c2-a1': {
        **C2_NOTES,
        8: ('Kb1', 'Check on e4 first, then mate on b2.', 'Bd5e4 Ba3b2'),
    },
    'defended': {
        1: ('Bc1', 'The king on c3 protects b2 but cannot protect a3.', 'Gc3b2 Ra3'),
        3: ('Kd3', 'The king can now leave the long diagonal safely.', 'Ga1h8'),
        5: ('Bf4', 'Aim for e5 to return to the long diagonal.', 'Gf4e5'),
    },
    'check': {
        1: ('Be5+', 'Be4 would stalemate. Check from the other long diagonal.', 'Ge5b8'),
        3: ('Be4', 'Black is now on the left. The targets are e4 and e5.', 'Ge4 Ge5'),
    },
    'switch': {
        1: ('Ke7', 'Clear f6 on the long diagonal.', 'Gf6'),
        5: ('Be7', 'Black guards g7. Approach the centre by another route.', 'Rg7 Be7f6'),
        7: ('Ke6', 'From e6 our king will protect the bishop on f6.', 'Ge6f6'),
        9: ('Bf6', 'Both long diagonals are covered.', 'Ga1h8 Ga8h1'),
        12: ('Kg8', 'Black changed triangles. The pair belongs on d4 and e4.', 'Gd4 Ge4'),
    },
    'direct': {
        1: ('Bc3', 'The bishop on h1 already controls its long diagonal.', 'Ga1h8 Ga8h1'),
    },
    'ba6': {
        1: ('Ba6', 'The entry square b7 is four king steps from e3. Every reply allows Bb7.',
            'Ga6b7 Gb7d5'),
        4: ('Kd3', 'Black guards c3, the direct entry for our other bishop.', 'Rd3c3'),
        5: ('Bh4', 'Aim at f6, three king steps from d3. Every reply allows Bf6.', 'Gh4f6'),
        7: ('Bf6', 'Both bishops can now reach the fifth rank.', 'Gb7d5 Gf6e5'),
        11: ('Bd5', 'The central pair is ready. Our king can leave a1.', 'Gd5 Ge5'),
    },
    'bc5': {
        1: ('Bc5', 'Play the bishop from g1. Our king stays on a1.', 'Gc5 Ga1'),
        3: ('Ba3', 'Black guards d5. Aim at b2, three king steps from e5.', 'Rd5 Ga3b2'),
        5: ('Bb2+', 'The first bishop takes the a1-h8 diagonal.', 'Gb2h8'),
        7: ('Bd1', 'Black still guards d5. The other bishop can enter on f3.', 'Rd5 Gd1f3'),
        9: ('Bf3', 'Both bishops can reach the fifth rank.', 'Gb2e5 Gf3d5'),
        13: ('Bd5', 'The pair is in place. The king can start its walk.', 'Gd5 Ge5'),
    },
    'bd6': {
        1: ('Bd6', 'From h2 the bishop can reach d6. Our king stays on h1.', 'Gd6 Gh1'),
        3: ('Bf8', 'Aim at g7, three king steps from d4.', 'Gf8g7'),
        5: ('Bd5', 'Black has left d4. The bishop on b3 can now take d5.', 'Gd5'),
        7: ('Ba8', 'Save the attacked bishop and keep control of d5.', 'Ga8d5'),
        9: ('Bg7+', 'Both bishops can now reach the fifth rank.', 'Gg7e5 Ga8d5'),
        13: ('Bd5', 'Black is below the pair. Our king can leave h1.', 'Gd5 Ge5'),
    },
    'six': {
        1: ('Be4', 'Cover f3 first. Reversing the order allows 1.Be5 Kf3 2.Be4 Kxe4.',
            'Ge4f3 Bh2e5'),
        3: ('Be5', 'The bishops confine Black to six squares. Our king is still on b2.',
            'Ge4 Ge5 Rg4 Rg5 Rh3 Rh4 Rh5 Rh6'),
        5: ('Kc3', 'Walk towards e3. The bishops stay on e4 and e5.', 'Gc3e3'),
        10: ('Kg4', 'Black guards f3. Wait on e2 before taking the lead.', 'Rg4f3 Be3e2'),
        15: ('Kg3', 'Our king now covers h4. The bishops can advance to f6 and f5.',
             'Gg3h4 Be5f6 Be4f5'),
        19: ('Bf5', 'Black has only h5 and h6 left.', 'Rh5 Rh6'),
    },
    'turn': {
        1: ('Bd4', 'Close the twelve before moving our king. Bd5+ would let Black escape with Kg6.',
            'Ge5d4 Gd4 Ge4 Rf7g6'),
    },
    'longest': {
        1: ('Kc2', 'Clear b2 on the long diagonal.', 'Ga1h8'),
        3: ('Ba2', 'Aim at d5, two king steps from f5.', 'Ga2d5'),
        5: ('Kd2', 'Black guards both d5 and e5. Our king approaches the centre.', 'Re4d5 Re4e5'),
        7: ('Bf4', 'The bishop from h2 tries another route.', 'Gf4'),
        9: ('Bh6', 'Aim at g7, three king steps from e4.', 'Gh6g7'),
        13: ('Bh1', 'Save the bishop on d5 and keep control of e4.', 'Gh1e4'),
        15: ('Be3', 'Black guards g7. Aim at d4 instead.', 'Rf6g7 Ge3d4'),
        17: ('Bg1', 'Stay on the diagonal to d4 while Black guards it.', 'Re5d4 Gg1d4'),
        19: ('Bd4', 'Black has moved away from d4.', 'Gd4'),
        21: ('Be4', 'The bishops now confine Black to the upper triangle.', 'Gd4 Ge4'),
    },
}


def mark_opening(game, slug):
    notes = OPENINGS.get(slug, {})
    nodes = list(game.mainline())
    for ply, (san, note, cues) in notes.items():
        if ply > len(nodes) or nodes[ply - 1].san() != san:
            raise ValueError(f'check the note for {slug}, ply {ply} ({san})')
        node = nodes[ply - 1]
        node.comment = f'{node.comment} {note}'.strip()
        node.set_arrows(chess.svg.Arrow.from_pgn(a) for a in cues.split())


def supplied_game(binary, fen, slug):
    """Check every ply against the controller and extract its labels."""
    rows = ['fen\tmove\trule\tname']
    board = replay.position(fen)
    history = []
    moves = LINES[slug].split()
    for ply, san in enumerate(moves, 1):
        move = board.parse_san(san)
        if slug in PHASE_ZERO and board.turn == chess.BLACK:
            replies = {'Ka1', 'Kb1'} if fen == C2 and ply == 6 else {san}
            if {board.san(reply) for reply in board.legal_moves} != replies:
                raise ValueError(f'unexpected defence in {slug} at ply {ply}')
        elif slug in PHASE_ZERO and ply >= len(moves) - 2:
            if [m for m in board.legal_moves if board.gives_check(m)] != [move]:
                raise ValueError(f'expected a unique check in {slug} at ply {ply}')
        choices = replay.run(binary, 'play', fen, *history).splitlines()[1:]
        matches = [row for row in choices if row.split('\t')[1] == move.uci()]
        if len(matches) != 1 or board.san(move) != san:
            raise ValueError(f'{slug} diverges at ply {ply}: {san}')
        rows.append(matches[0])
        history.append(move.uci())
        board.push(move)
    game = replay.build_game('\n'.join(rows), fen)
    game.headers['Source'] = replay.source_digest()
    return game


def mark_cages(game, slug):
    """Reconstruct selected visual cues from Jerry's demonstration."""
    game.headers['Site'] = 'https://youtu.be/uimbIq9h_7A'
    # Keys count plies from the supplied starting position. Keep the
    # chosen direction in the game, leaving alternative plans to the text.
    cues = {
        3: 'Rd4 Re4 Rd5 Re5',
        7: 'Rd6 Re6 Rc7 Rd7 Re7 Rf7 Rb8 Rc8 Rd8 Re8 Rf8 Rg8 Bd4a7 Bd4h8 Be4a8 Be4h7',
        8: 'Rf5 Bd4c5 Be4d5',
        23: 'Rc7 Rd7 Rb8 Rc8 Rd8 Re8 Bc5a7 Bc5f8 Bd5a8 Bd5g8',
        24: 'Re6 Bc5b6 Bd5c6',
        29: 'Ra8 Rh8 Bd8a8 Bd8h8',
    }
    if slug == 'corner':
        cues.update({31: 'Rb8 Rc8 Ga6 Bb6a7 Bb6d8 Bc6a8 Bc6e8', 41: 'Rc8 Bd7c8', 43: 'Gb8'})
    else:
        cues[35] = 'Rf8 Rh8 Bg8f8 Bg8h8'
    for node in game.mainline():
        if node.ply() in cues:
            node.set_arrows(chess.svg.Arrow.from_pgn(a) for a in cues[node.ply()].split())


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
        for slug, game, length in positions:
            for attacker in [chess.WHITE, chess.BLACK]:
                board = game.board() if attacker else game.board().mirror()
                for ply, move in enumerate(game.mainline_moves()):
                    # Only the defender can claim with an arbitrary intended
                    # move. An attacker must play a permitted continuation.
                    if board.is_game_over(claim_draw=board.turn != attacker) or board.is_repetition(3):
                        raise ValueError(f'premature end in {slug} at {board.fen()}')
                    # Follow each fixed line by limiting the search to its
                    # next move. Only Jerry's lines can end ahead of the score.
                    roots = None
                    if slug in LINES:
                        if not attacker:
                            move = chess.Move(chess.square_mirror(move.from_square),
                                              chess.square_mirror(move.to_square))
                        roots = [move]
                    result = engine.play(board, chess.engine.Limit(depth=1), root_moves=roots,
                                         info=chess.engine.INFO_SCORE)
                    remaining = length - (ply + 1) // 2
                    mate = result.info['score'].pov(attacker).mate()
                    if (result.move not in board.legal_moves or mate is None or mate < remaining
                            or ((roots is None or slug in PHASE_ZERO) and mate != remaining)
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
    for slug, fen, expected in GAMES:
        game = (supplied_game(binary, fen, slug) if slug in LINES
                else replay.validate(binary, fen))
        length = int(game.headers['WhiteMoveCount'])
        positions.append((slug, game, length))
        if length != expected:
            raise ValueError(f'{slug} must mate on move {expected}')
        if slug == 'longest' and length != maximum:
            raise ValueError('the longest game does not reach the audited maximum')
        # The portable examples identify their source. Binary hashes depend
        # on the platform and belong in the development run record.
        game.headers.pop('BinarySHA256', None)
        game.headers['Event'] = f'KBBK Central Pair development ({slug})'
        table = score(game, slug, labels, mating_rules)
        replay.flag_setup(game, slug)
        if fen == JERRY:
            mark_cages(game, slug)
        else:
            mark_opening(game, slug)
        output = game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True))
        path = EXAMPLES / f'{slug}.pgn'
        updates[path] = output + '\n'
        begin = f'<!-- kbbk {slug} -->'
        end = f'<!-- /kbbk {slug} -->'
        if doc.count(begin) != 1 or doc.count(end) != 1:
            raise ValueError(f'missing or duplicate score markers for {slug}')
        before, rest = doc.split(begin)
        _, after = rest.split(end)
        doc = before + begin + '\n\n' + table + '\n\n' + end + after

    if mating_rules != {'0.6', '1.1', '4.2(3)', '4.6(4)', '4.7(5)'}:
        raise ValueError('show phase zero, mate at once and each of the three corner finishes')
    formal = doc.split('## Playing instructions\n')[1].split('## Explanations\n')[0]
    headings = set(re.findall(r'\*\*(1\.1[abc]|1\.7a|\d+\.\d+) ([^*]+?)\.\*\*', formal))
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
