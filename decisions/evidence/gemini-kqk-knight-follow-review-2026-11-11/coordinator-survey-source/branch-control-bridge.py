import chess

from core import Continuation, ContinuationKind, SelectionResult, _build_candidate


def choose(board, memory):
    del memory
    assert board.board_fen() == "k7/2Q5/2K5/8/8/8/8/8"
    choices = []
    for uci in ("c7b7", "c7b6"):
        move = chess.Move.from_uci(uci)
        continuation = Continuation(ContinuationKind.FINISHED_MATE,
                                    requires_black_move=False)
        choices.append(_build_candidate(board, move, 1, "synthetic", continuation, "Synthetic control"))
    return SelectionResult(board.fen(), True, 1, "synthetic", False, tuple(choices))


def advance(*args):
    raise AssertionError("This synthetic control has no Black reply")


def local_audit(*args):
    return ()


def after_reply_audit(*args):
    return ()
