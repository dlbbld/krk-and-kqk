"""Build phase-by-phase prose and explanatory PGNs for the three fastest forced games."""

# Historical driver for runtime source c8f7fee9c367a45f; it refuses other checkouts.

from historical_scope import require_checkout_source

import ast
from functools import lru_cache
from pathlib import Path
import re

import chess
import chess.pgn


def main():
    require_checkout_source('c8f7fee9c367a45f', 'fastest-game explanation', commit='0c86e9f')
    root = Path(__file__).resolve().parents[2]
    folder = root / 'decisions/evidence/kqk-fastest-examples'
    tree = ast.parse((root / 'tools/checks/review07_check.py').read_text())
    definitions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 'lru_cache': lru_cache, 're': re}
    exec(compile(definitions, 'independent_kqk_instructions', 'exec'), independent)
    knight, band = independent['knight'], independent['band']
    cage, same_side = independent['cage'], independent['same_side']
    phase_titles = {1: 'build a valid cage', 2: 'bring the queen to knight distance',
                    3: 'reach the final cage', 4: 'reach the target band', 5: 'mate'}
    combined = []
    for number in (1, 2, 3):
        with (folder / f'best-defence-{number}.pgn').open() as stream:
            game = chess.pgn.read_game(stream)
        assert game is not None and not game.errors
        board, game_node = game.board(), game
        original_fen = board.fen()
        king, queen, black = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                              board.king(False))
        phase = independent['initial'](king, queen, black)
        assert phase == 'BuildCage'
        rows, phase_rows = [], {phase: [] for phase in range(1, 6)}
        game.comment = ('White chooses the fastest permitted moves against best defence. '
                        'Z1 does not apply because Black is not in a corner. Enter phase one: no valid cage.')
        while game_node.variations:
            white_node = game_node.variation(0)
            move = white_node.move
            king, queen, black = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                                  board.king(False))
            label, choices = independent['expected'](king, queen, black, phase)
            assert move.uci() in choices
            turn, san = board.fullmove_number, board.san(move)
            after = board.copy(stack=False)
            after.push(move)
            nk, nq = after.king(True), next(iter(after.pieces(chess.QUEEN, True)))
            following = choices[move.uci()]
            group = {'C': 1, 'L': 2, 'H': 3, 'F': 4, 'M': 5}[label[0]]
            note, extra = '', ''
            if label == 'C3':
                location = ('on an empty edge line' if number == 1 else 'already in a corner')
                note = (f'C1 cannot yet build a valid cage. The queen is {location}, so C2 '
                        f'does not apply. C3 permits {san}, reaching a safe corner. '
                        'We remain in phase one: a valid cage has not yet been built.')
            elif label == 'C2':
                note = (f'C1 cannot yet build a valid cage. The queen is on the first rank, '
                        f'which also contains our king, so it is not an empty edge line. '
                        f'C2 permits {san}, a diagonal move to the empty h-file. '
                        'We remain in phase one.')
            elif label == 'C1':
                assert cage(nk, nq, black) is not None and not knight(nq, black) and band(nk, nq, black) is None
                rect = independent['rectangle'](nq, black)
                wall = (f"files {chess.FILE_NAMES[rect[0][0]]}-{chess.FILE_NAMES[rect[0][1]]}, "
                        f'ranks {rect[1][0]+1}-{rect[1][1]+1}')
                note = (f'C1 now supplies a move and takes priority over further preparation. '
                        f'{san} builds a valid cage ({wall}): Black is inside and our king '
                        'is outside. The phase-one goal is reached, so leave phase one. '
                        'There is no final cage and the queen is not at knight distance: phase two is next.')
            elif label == 'K1':
                assert knight(nq, black) and same_side(queen, nq, black)
                note = (f'K1 permits {san}: the queen reaches knight distance from Black on '
                        f'{chess.square_name(black)} without crossing his rank or file. '
                        'K2 is unnecessary. The phase-two goal is reached immediately after '
                        'our queen move; leave phase two and enter phase three before Black replies.')
            elif label == 'F3':
                already = knight(queen, black)
                action = ('moves to the other knight-distance square' if already
                          else 'restores knight distance')
                note = (f'F1 cannot yet make the final cage. F2 does not apply. F3 permits '
                        f'{san}, which {action}, keeping the cage valid and crossing '
                        "neither Black's rank nor his file. Our king stays where it is.")
                if independent['edge'](queen):
                    assert not already
                    extra = (f'The queen is on an edge before {turn}.{san}, but Black is not at '
                             'knight distance. Therefore this is Follow (F3), not Invert (F2).')
            elif label == 'F4':
                candidates = [candidate for candidate in board.legal_moves
                              if candidate.from_square == queen
                              and knight(candidate.to_square, black)
                              and same_side(queen, candidate.to_square, black)]
                assert len(candidates) == 1
                candidate = candidates[0]
                rect = independent['rectangle'](candidate.to_square, black)
                assert independent['inside'](king, rect)
                assert cage(king, candidate.to_square, black) is None
                assert independent['taxidist'](nk, black) > independent['taxidist'](king, black)
                assert independent['kingdist'](nk, black) == independent['kingdist'](king, black) == 2
                note = (f'F1 and F2 do not apply. The alternative knight-distance move '
                        f'{board.san(candidate)} would put our king inside the queen\'s rectangle, '
                        'so it does not keep a valid cage and F3 supplies no move. '
                        f'F4 requires {san}. No legal step outside the cage reduces Manhattan '
                        'distance, so we use the fallback: king distance stays two. '
                        'Manhattan distance actually rises from two to three. Remain in phase three.')
            elif label == 'F1':
                assert band(nk, nq, black) is not None
                note = (f'F1 now applies and takes priority: {san} builds the final cage. '
                        'Black is confined to h1 and h2. Stop following with the queen. '
                        'The phase-three goal is reached; leave phase three. Our king is not '
                        'yet on the target band f1/f2/f3, so enter phase four.')
            elif label in ('T1', 'T2'):
                target = band(king, queen, black)
                assert target and set(target) == {chess.F1, chess.F2, chess.F3}
                before_distance = min(independent['kingdist'](king, square) for square in target)
                after_distance = min(independent['kingdist'](nk, square) for square in target)
                if label == 'T2':
                    assert after_distance < before_distance
                    note = (f'Keep the queen on g4. T1 cannot reach the band in one step yet. '
                            f'T2 permits {san}, staying outside the cage and reducing target '
                            f'band distance from {before_distance} '
                            f'to {after_distance}. Remain in phase four.')
                else:
                    assert nk == chess.F1 and after_distance == 0
                    note = (f'T1 permits {san}, stepping onto f1, a square of the target band. '
                            'The phase-four goal is reached; leave phase four and enter phase five. '
                            'The queen has stayed on g4 throughout the king march.')
            elif label == 'M1':
                assert after.is_checkmate()
                note = (f'The final cage is present and our king is on f1 in the target band. '
                        f'M1 permits {san}: our king protects the queen, which gives check '
                        'and covers the remaining escapes. Checkmate ends phase five.')
            else:
                raise AssertionError(label)
            black_node = white_node.variation(0) if white_node.variations else None
            reply = None
            if black_node:
                reply = after.san(black_node.move)
                after.push(black_node.move)
                if label == 'K1':
                    assert not knight(nq, after.king(False))
                    note += (f' Black replies {turn}...{reply}, leaving knight distance. '
                             'We remain in phase three; we do not return to phase two.')
                elif label in ('C2', 'C3'):
                    note += (f' Black replies {turn}...{reply}. On our next turn, '
                             'check C1 again before considering another preparation move.')
                elif label == 'C1':
                    assert not knight(nq, after.king(False))
                    note += (f' After {turn}...{reply}, the queen is still not at knight distance, '
                             'so our next move belongs to phase two.')
            white_node.comment = f'Phase {group}. {note}' + (f' {extra}' if extra else '')
            entry = {'turn': turn, 'san': san, 'label': label, 'note': note, 'extra': extra,
                     'black_before': chess.square_name(black), 'queen_before': chess.square_name(queen),
                     'already_knight': knight(queen, black), 'reply': reply}
            rows.append(entry)
            phase_rows[group].append(entry)
            board, phase = after, following
            game_node = black_node if black_node else white_node
        assert board.is_checkmate() and all(phase_rows.values())
        assert len(rows) in (21, 20, 15)
        game.headers['Event'] = f'KQK phase walkthrough {number}: fastest permitted play against best defence'
        rendered = game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True)) + '\n'
        (folder / f'walkthrough-{number}.pgn').write_text(rendered, encoding='utf-8')
        combined.append(rendered)
        initial = game.board()
        intro = (f"White **K{chess.square_name(initial.king(True))}, "
                 f"Q{chess.square_name(next(iter(initial.pieces(chess.QUEEN, True))))}**; "
                 f"Black **K{chess.square_name(initial.king(False))}**. White to move.")
        doc = [f'# Game {number}: mate in {len(rows)}, explained by phase', '', intro, '',
               'White chooses the fastest moves permitted by the instructions; Black resists as long as possible. '
               'When the method permits a choice, the move shown is one optimizing choice, not an extra rule to memorize.', '',
               'Quick check Z1 does not apply: Black is not in a corner.', '',
               '| Phase | White moves |', '| --- | --- |']
        for group, entries in phase_rows.items():
            span = str(entries[0]['turn']) if len(entries) == 1 else f"{entries[0]['turn']}-{entries[-1]['turn']}"
            doc.append(f'| {group}: {phase_titles[group]} | {span} |')
        for group, entries in phase_rows.items():
            doc.extend(['', f'## Phase {group}: {phase_titles[group]}', ''])
            if group == 1:
                doc.append('**Enter:** there is no valid cage.')
            elif group == 2:
                doc.append('**Enter:** we have a valid cage, no final cage, and the queen is not at knight distance.')
            elif group == 3:
                doc.extend(['**Enter:** phase two reached knight distance on our previous queen move. '
                            'Black has since stepped out of it, but we remember completing phase two.', '',
                            'On each turn check the rules in order: build the final cage (F1), invert if '
                            'its conditions hold (F2), follow (F3), otherwise move the king (F4). '
                            'Every move must keep the cage valid.', '',
                            '| Black on | Queen before our move | Our move | Decision |',
                            '| --- | --- | --- | --- |'])
                for entry in entries:
                    action = (('Move to the other knight-distance square' if entry['already_knight']
                               else 'Restore knight distance') if entry['label'] == 'F3'
                              else 'No valid queen follow; keep king distance' if entry['label'] == 'F4'
                              else 'Build the final cage; leave phase three')
                    doc.append(f"| {entry['black_before']} | {entry['queen_before']} | "
                               f"{entry['turn']}.{entry['san']} | {entry['label']}: {action} |")
                for entry in entries:
                    if entry['label'] in ('F4', 'F1') or entry['extra']:
                        detail = entry['extra'] or entry['note']
                        doc.extend(['', f"**{entry['turn']}.{entry['san']}.** {detail}"])
                doc.extend(['', 'Notice that F3 can move the queen even when she is already at '
                            'knight distance. A king move is used only when the earlier queen rules '
                            'supply no move. All Follow moves in this line keep a valid cage and '
                            "cross neither Black's rank nor his file."])
                continue
            elif group == 4:
                doc.append('**Enter:** the final cage is ready, but our king is outside its target band. '
                           'Keep the queen on g4; Black alternates between h1 and h2. '
                           'The target band is f1/f2/f3.')
            else:
                doc.append('**Enter:** the final cage is ready and our king has reached f1 in the target band.')
            for entry in entries:
                doc.extend(['', f"**{entry['turn']}.{entry['san']}.** {entry['note']}"])
        plain = game.accept(chess.pgn.StringExporter(headers=False, variations=False, comments=False))
        doc.extend(['', '## Complete game', '', '```pgn', '[SetUp "1"]', f'[FEN "{original_fen}"]',
                    '[Result "1-0"]', '', plain, '```', '',
                    f'[PGN with the explanations in move comments](walkthrough-{number}.pgn).', '',
                    'The phase decisions, cage validity, distances, legal moves and final mate '
                    'were checked against the independent instruction functions.'])
        (folder / f'walkthrough-{number}.md').write_text('\n'.join(doc) + '\n', encoding='utf-8')
        print(f'Game {number}: checked {len(rows)} White moves, all five phases, entries and exits.')
    (folder / 'phase-walkthroughs.pgn').write_text('\n'.join(combined), encoding='utf-8')


if __name__ == '__main__':
    main()
