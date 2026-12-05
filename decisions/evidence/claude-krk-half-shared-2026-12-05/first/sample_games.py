"""Sample-game driver for games.md (first stage; not a measuring program).

Run offline from the workspace directory:
    python sample_games.py            # prints Markdown to stdout and writes sample_games_output.md

It plays a handful of fixed games with selector.py.  White's move is always
one entry returned by selector.decide(); the driver never invents a move.
When decide() returns several entries, the game's WHITE_PICK setting decides
which one is played ('first' or 'last' entry); all permitted moves are listed.

Black's replies are chosen by a fixed, documented policy per game (no engine,
no tablebase):
  * every policy captures the rook if Black legally can;
  * 'centre'   : move closest to the board centre (sum of |2f-7|+|2r-7|);
  * 'edge'     : move farthest from the centre (drifts to edges/corners);
  * 'rook'     : move closest (Chebyshev) to the rook, to provoke 2.x2/2.x3
                 and evasions; ties by 'centre';
  * 'mobility' : move that leaves Black's king the most legal king moves in
                 the resulting position (counted as if Black were to move);
                 ties by 'centre'.
Remaining ties are broken by UCI string order.

Stops on: checkmate, stalemate, rook loss, gap, empty option list, illegal
move, third occurrence of a position (same board, same side to move), or
more than MAX_WHITE White moves.  It flags (does not hide):
  * a game that ends after a White move whose expect is 'reply'  (DEEP RED);
  * a move with expect 'mate' that is not mate;
  * a (*) rule that returned several moves; every selector note.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import chess          # noqa: E402
import selector       # noqa: E402

MAX_WHITE = 60

GAMES = [
    # (title, FEN, Black policy, White pick, purpose)
    ('Game 1 - phase zero, kings sharing a rank (0.2)',
     '5K1k/R7/8/8/8/8/8/8 w - - 0 1', 'edge', 'first',
     'corner start; 0.2 step 2 "would leave the board" branch'),
    ('Game 2 - phase one without an immediate cage (1.3 then 1.1)',
     '8/8/8/7R/4k3/2K5/8/8 w - - 0 1', 'centre', 'first',
     'no safe half-cage move at the start; tied corner choice in 1.3; long central defence'),
    ('Game 3 - both half cages at the start, file play chosen',
     '8/8/8/8/3k4/8/1R6/K7 w - - 0 1', 'mobility', 'last',
     'direction choice (last entry = file play if offered); defence maximising mobility'),
    ('Game 4 - rank play from a deep cage, Black runs to the edge',
     '2k5/8/8/8/8/8/3R4/3K4 w - - 0 1', 'edge', 'first',
     'long rank play; edge and corner approach; trap-mate / opposition checks'),
    ('Game 5 - phase one, Black harasses the rook',
     '8/8/8/4k3/8/8/8/R3K3 w - - 0 1', 'rook', 'first',
     'rook attacked repeatedly; evasions 2.x2 / 2.x3; stalemate risk near the end'),
]


def centre_score(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return abs(2 * f - 7) + abs(2 * r - 7)


def black_reply(board, policy):
    moves = list(board.legal_moves)
    if not moves:
        return None
    caps = [m for m in moves if board.is_capture(m)]
    if caps:
        return sorted(caps, key=lambda m: m.uci())[0]
    rook_sqs = list(board.pieces(chess.ROOK, chess.WHITE))
    rook = rook_sqs[0] if rook_sqs else None

    def mobility(m):
        b = board.copy(stack=False)
        b.push(m)
        b.turn = chess.BLACK
        return sum(1 for _ in b.legal_moves)

    if policy == 'centre':
        key = lambda m: (centre_score(m.to_square), m.uci())
    elif policy == 'edge':
        key = lambda m: (-centre_score(m.to_square), m.uci())
    elif policy == 'rook':
        key = lambda m: (chess.square_distance(m.to_square, rook) if rook is not None else 0,
                         centre_score(m.to_square), m.uci())
    elif policy == 'mobility':
        key = lambda m: (-mobility(m), centre_score(m.to_square), m.uci())
    else:
        raise ValueError(policy)
    return sorted(moves, key=key)[0]


def fmt_entries(entries):
    return ', '.join('%s (%s%s)' % (e['move'], e['rule'],
                                     '' if e.get('step') is None else ' s%s' % e['step'])
                     for e in entries)


def play(title, fen, policy, pick, purpose, out):
    board = chess.Board(fen)
    memory = selector.start_memory(board)
    seen = {}
    flags = []
    out.append('## %s\n' % title)
    out.append('Start FEN: `%s`  \nPurpose: %s  \nBlack policy: `%s`; White pick among several entries: `%s`\n'
               % (fen, purpose, policy, pick))
    out.append('| # | FEN before White move | memory before | permitted (rule) | played | SAN | rule | step | one_move | expect | Black reply | memory after reply |')
    out.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
    result = None
    n = 0
    while True:
        key = (board.board_fen(), board.turn)
        seen[key] = seen.get(key, 0) + 1
        if seen[key] >= 3:
            result = 'third occurrence of position %s (White to move)' % board.board_fen()
            break
        if n >= MAX_WHITE:
            result = 'stopped: more than %d White moves' % MAX_WHITE
            break
        n += 1
        res = selector.decide(board, memory)
        notes = []
        if isinstance(res, dict) and 'gap' in res:
            out.append('| %d | `%s` | `%r` | GAP | - | - | %s | - | - | - | - | - |'
                       % (n, board.fen(), memory, res['gap']))
            result = 'INSTRUCTION GAP at rule %s: %s' % (res['gap'], res['reason'])
            break
        if isinstance(res, dict):
            entries = res.get('options', [])
            notes = res.get('notes', [])
        else:
            entries = res
        for t in notes:
            flags.append('move %d, FEN `%s`: NOTE: %s' % (n, board.fen(), t))
        if not entries:
            result = 'NO MOVE supplied (memory %r)' % (memory,)
            break
        e = entries[0] if pick == 'first' else entries[-1]
        mv = chess.Move.from_uci(e['move'])
        fen_before = board.fen()
        if mv not in board.legal_moves:
            result = 'ILLEGAL MOVE %s returned by %s' % (e['move'], e['rule'])
            break
        san = board.san(mv)
        board.push(mv)
        row = ['%d' % n, '`%s`' % fen_before, '`%r`' % (memory,), fmt_entries(entries),
               e['move'], san, e['rule'], str(e.get('step')), str(e.get('one_move')), e['expect']]
        if board.is_checkmate():
            if e['expect'] == 'reply':
                flags.append('**DEEP RED** move %d (%s by %s): checkmate, but the instruction '
                             'continues after a Black reply (expect=reply)' % (n, san, e['rule']))
            result = 'checkmate'
            out.append('| ' + ' | '.join(row + ['-', '-']) + ' |')
            break
        if e['expect'] == 'mate':
            flags.append('move %d (%s by %s): stated mate is not mate' % (n, san, e['rule']))
        if board.is_stalemate():
            flags.append('move %d (%s by %s): STALEMATE (expect=%s)' % (n, san, e['rule'], e['expect']))
            result = 'stalemate'
            out.append('| ' + ' | '.join(row + ['-', '-']) + ' |')
            break
        reply = black_reply(board, policy)
        bsan = board.san(reply)
        board.push(reply)
        if not board.pieces(chess.ROOK, chess.WHITE):
            out.append('| ' + ' | '.join(row + [bsan, '-']) + ' |')
            result = 'ROOK LOST'
            break
        memory = selector.after_reply(board, e['token'])
        out.append('| ' + ' | '.join(row + [bsan, '`%r`' % (memory,)]) + ' |')
    out.append('\n**Result:** %s after %d White move(s). Final FEN: `%s`\n' % (result, n, board.fen()))
    if flags:
        out.append('**Flags and notes:**\n')
        for fl in flags:
            out.append('- ' + fl)
        out.append('')
    return result


def main():
    out = ['# Sample games (generated by sample_games.py)\n']
    summary = []
    for g in GAMES:
        summary.append((g[0], play(*g, out=out)))
    out.append('## Summary\n')
    for t, r in summary:
        out.append('- %s: %s' % (t, r))
    text = '\n'.join(out) + '\n'
    with open(os.path.join(HERE, 'sample_games_output.md'), 'w', encoding='utf-8') as fh:
        fh.write(text)
    print(text)


if __name__ == '__main__':
    main()
