"""EXPERIMENT tooling: replay Daniel's PGN against a rule set; extract a longest game."""
import sys, chess, chess.pgn, io
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import krk_king_pursuit_all_starts as k

LINES = "/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn"

def state_of(board, push):
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    return board.king(chess.WHITE), rook, board.king(chess.BLACK), push

def replay(rule_moves, path=LINES, verbose=True):
    game = chess.pgn.read_game(open(path))
    res = []  # (path_san, san, ok, label)
    def walk(node, push, trail):
        board = node.board()
        for child in node.variations:
            mv = child.move
            san = board.san(mv)
            if board.turn == chess.WHITE:
                king, rook, black, _ = state_of(board, push)
                after = (mv.to_square, rook) if mv.from_square == king else (king, mv.to_square)
                lab, perm = rule_moves(king, rook, black, push)
                ways = [p for kk, r, p in perm if (kk, r) == after]
                ok = bool(ways)
                allowed = []
                for kk, r, p in perm:
                    m = chess.Move(king, kk) if kk != king else chess.Move(rook, r)
                    allowed.append(board.san(m))
                res.append((trail, f"{board.fullmove_number}.{san}", ok, lab, sorted(set(allowed)), push))
                npush = ways[0] if ok else None
            else:
                npush = push
            walk(child, npush, trail + [san])
    walk(game, None, [])
    n = sum(1 for r in res if r[2])
    if verbose:
        for trail, san, ok, lab, allowed, push in res:
            if not ok:
                print(f"  NOT {san:8} after {' '.join(trail[-4:])}: rule {lab}, push {push}, permitted {allowed}")
    print(f"Daniel's White moves permitted: {n} of {len(res)}")
    return n, len(res), res

def longest_game(R, rule_moves):
    L = R["length"]
    s = max(R["starts"], key=lambda s: (L.get(s, -1)))
    board = k.position(*s[:3]); board.turn = chess.WHITE
    fen = board.fen()
    game = chess.pgn.Game(); game.setup(board); node = game
    while True:
        lab, perm = rule_moves(*s)
        av = k.moves(*s[:3])
        best = None
        for kk, r, p in perm:
            rep = av[kk, r]
            if rep == []:
                cand = (0, kk, r, p, None)
            else:
                x = max(rep, key=lambda x: L[(kk, r, x, p)])
                cand = (L[(kk, r, x, p)], kk, r, p, x)
            if best is None or cand[0] > best[0]:
                best = cand
        _, kk, r, p, x = best
        mv = chess.Move(s[0], kk) if kk != s[0] else chess.Move(s[1], r)
        node = node.add_variation(mv, comment=lab)
        if x is None:
            break
        bmv = chess.Move(s[2], x)
        node = node.add_variation(bmv)
        s = (kk, r, x, p)
    game.headers["Event"] = "longest game (EXPERIMENT)"
    game.headers["Result"] = "1-0"
    return L[max(R["starts"], key=lambda s: L.get(s, -1))], str(game)
