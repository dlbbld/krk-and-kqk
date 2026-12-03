"""The complete games in the explanations of the KRK half-board method document.

The three tables show the rank-play teaching game, the rare corner start and the
maximum-length game. The reflected teaching game has its own annotated PGN. Check
both teaching games for coverage and compare all printed moves with their scores.

usage: krk_half_explanation_games.py           print the section
       krk_half_explanation_games.py --check   compare the method document with the files
"""
from pathlib import Path
import re
import sys

from method_game_tables import EXAMPLES, RULE, game_table, longest_counts, read_game, rows

ROOT = Path(__file__).resolve().parents[1]
DOCUMENT = ROOT / 'docs/methods/krk-half-board-method.md'
GAMES = (
    ('krk-half-explanation-rank.pgn', 'Rank play: every rule of phase one and of the rank instructions'),
    ('krk-half-illustrated-trap.pgn', 'Rare corner start'),
    ('krk-half-illustrated-longest.pgn', 'A longest defense'),
)
REQUIRED = {
    'krk-half-explanation-rank.pgn': ['1.1', '1.2', '1.3', '1.4'] + [f'2.R{n}' for n in range(1, 8)],
    'krk-half-explanation-file.pgn': ['1.1', '1.2', '1.3', '1.4'] + [f'2.F{n}' for n in range(1, 8)],
}
MIRROR = 'krk-half-explanation-file.pgn'
TITLE = re.compile(r'^- \*\*(\d\.[RF]?\d) ([^*]+?)\.\*\*', re.MULTILINE)


def rule_titles(document):
    """{'1.2': 'Reach the edge', ...} from the playing instructions."""
    instructions = document[document.index('## Playing instructions'):document.index('## Explanations')]
    titles = dict(TITLE.findall(instructions))
    corner = instructions.split('- **0.1 Kings sharing a file.**', 1)[1].split('- **0.2', 1)[0]
    for number, title in re.findall(r'^  (\d+)\. \*\*([^*]+?)\.\*\*', corner, re.MULTILINE):
        titles[f'0.1({number})'] = title
    return titles


def game(name):
    board, lines = rows(EXAMPLES / name)
    used = [rule for _, _, rule, _ in lines]
    for rule in REQUIRED.get(name, ()):
        assert rule in used, (name, 'rule does not occur', rule)
    if name in REQUIRED:
        assert set(used) == set(REQUIRED[name]), (name, 'another rule occurs', set(used) - set(REQUIRED[name]))
        check = used[-1]
        assert check.endswith('4') and check in used[:-1], (name, 'no check in king opposition before the mating one')
    return board, lines


def trap_variations(name, tag):
    """Show the branch that completes the trap at every main-line trap check."""
    moves = []
    for check in read_game(EXAMPLES / name).mainline():
        rule = RULE.search(check.comment)
        if not rule or rule[1] != tag:
            continue
        board = check.parent.board()
        after_check = check.board()
        assert after_check.is_check() and len(check.variations) == 2, (name, check.ply())
        main_reply, trap_reply = check.variations
        branch = [trap_reply, *trap_reply.mainline()]
        assert len(branch) == 4 and branch[-1].board().is_checkmate(), (name, check.ply())
        assert branch[1].board().legal_moves.count() == 1, (name, 'the reply after the waiting move is forced')
        assert [RULE.search(node.comment)[1] for node in branch[1::2]] == [f'{tag}(1)', f'{tag}(2)'], name
        line = board.variation_san([check.move, *(node.move for node in branch)])
        moves.append((f'{board.fullmove_number}...{after_check.san(main_reply.move)}',
                      re.sub(r'(\d+)\. ', r'\1.', line)))
    assert moves, (name, 'no check with mate trap')
    return moves


def section(document):
    titles = rule_titles(document)
    parts = []
    for name, heading in GAMES:
        board, lines = game(name)
        parts.append(game_table(heading, name, board, lines, titles))
        if name == 'krk-half-explanation-rank.pgn':
            game(MIRROR)
            parts.append(f'[Annotated PGN of the same game reflected into file play](examples/{MIRROR})')
            variations = ['**When Black goes into the mate trap**', '',
                          'In the main games Black retreats and the half cage shrinks. If Black comes forward,',
                          'the rook waits, Black has one reply and the rook gives mate.', '',
                          '| Direction | Reply in the main game | Check and variation to mate |',
                          '| --- | --- | --- |']
            for direction, score, tag in [('Rank play', name, '2.R5'), ('File play', MIRROR, '2.F5')]:
                for reply, line in trap_variations(score, tag):
                    variations.append(f'| {direction} | {reply} | {line} |')
            parts.append('\n'.join(variations))
    parts.append(longest_counts('krk-half'))
    return '\n\n'.join(parts)


def check(document=None):
    document = DOCUMENT.read_text(encoding='utf-8') if document is None else document
    explanations = document.split('### Complete games\n', 1)[1].split('### The rules in detail', 1)[0]
    if section(document) not in explanations:
        raise SystemExit('The half-board game tables or the link to the reflected game differ from their sources')
    return len(GAMES)


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        print(f'{check()} complete games in the explanations agree with their game files')
    else:
        print(section(DOCUMENT.read_text(encoding='utf-8')))
