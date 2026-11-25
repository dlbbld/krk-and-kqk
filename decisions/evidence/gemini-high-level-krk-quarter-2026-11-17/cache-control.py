import verify_krk as v
import chess
bt=v.board_to_tuple(chess.Board("8/8/8/8/8/8/8/1k1KR3 w - - 0 1"))
e=v.VerificationEngine()
a=e.evaluate_state(bt,v.MemoryState(),{},{},48,())
b=e.evaluate_state(bt,v.MemoryState(),{},{},0,())
f=v.VerificationEngine().evaluate_state(bt,v.MemoryState(),{},{},0,())
print("deep-prefix result",a)
print("same board as fresh start, reused cache",b)
print("same board as fresh start, fresh cache",f)
print("cache agrees",b.success==f.success and b.max_white_moves==f.max_white_moves)
