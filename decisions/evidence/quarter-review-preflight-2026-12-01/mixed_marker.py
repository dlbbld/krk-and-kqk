def start_memory(board): return 0
def after_reply(board, token): return token
def decide(board, memory):
    def opt(move, rule, star, ending, token):
        return dict(move=move, rule=rule, step=None, one_move=star, expect=ending, token=token)
    if memory == 0:
        return [opt('f1f8','T',True,'mate',3),opt('f1f2','T',False,'reply',1)]
    if memory == 1:
        return [opt('f2f1','S',True,'reply',2)]
    return [opt('f1f8','M',True,'mate',3)]
