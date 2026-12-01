import grok_krk_quarter as original

def start_memory(board):
    return original.start_memory(board), (board.board_fen(),)

def decide(board, memory):
    base, trail = memory
    return [dict(o, token=(o['token'], trail + (o['move'],))) for o in original.decide(board,base)]

def after_reply(board, token):
    base, trail = token
    return original.after_reply(board,base), trail + (board.king(False),)
