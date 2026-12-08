"""KRK half-board selector.

The chess library is used for legal moves and for checkmate and stalemate.
It does not choose moves. Rule order, cages, and manoeuvres follow instructions.md.

Memory is a tuple, or None before White's first move. A token is a tuple handed
back to after_reply.
"""

from __future__ import annotations

import chess

# Memories
#   None                         start: phase zero, else phase one, else phase two
#   ("p1", "1.1")                resume phase one at 1.1
#   ("p2",)                      enter phase two and select a direction
#   ("p2", "rank", "2.R1")       rank play, resume at that rule
#   ("p2", "file", "2.F1")       file play, resume at that rule
#   ("man", "0.1", 2)            play this step of a manoeuvre
#   ("man", "2.R5", 1)           trap-mate manoeuvre
#   ("r5-branch",)               after 2.R5, keep the rank cage or start the trap
#   ("f5-branch",)               after 2.F5, keep the file cage or start the trap
#   ("unspecified", rule, ...)   continuation text does not say what to do
#   ("over",)                    previous move was the stated mate

RANK_RULES = ["2.R1", "2.R2", "2.R3", "2.R4", "2.R5", "2.R6", "2.R7"]
FILE_RULES = ["2.F1", "2.F2", "2.F3", "2.F4", "2.F5", "2.F6", "2.F7"]
PHASE1_RULES = ["1.1", "1.2", "1.3", "1.4"]


def start_memory(board):
    """Nothing is remembered before White's first move."""
    return None


def decide(board, memory):
    """Every White move the instructions permit in this position with this memory."""
    if board.turn != chess.WHITE:
        return {
            "gap": "turn",
            "reason": "decide was called when it was not White to move.",
        }
    pieces = _pieces(board)
    if pieces is None:
        return {
            "gap": "material",
            "reason": (
                "The instructions are for White's king and rook against Black's king. "
                f"This position is {board.fen()}."
            ),
        }
    if memory in (None, ("start",)):
        return _decide_start(board, pieces)
    if not isinstance(memory, tuple) or not memory:
        return {
            "gap": "memory",
            "reason": f"Unrecognized memory {memory!r}.",
        }
    tag = memory[0]
    if tag == "over":
        return {
            "options": [],
            "notes": ["The previous instruction already ended the game."],
        }
    if tag == "unspecified":
        return {
            "gap": memory[1] if len(memory) > 1 else "unspecified",
            "reason": " ".join(str(part) for part in memory[1:]),
        }
    if tag == "p1":
        return _phase1_from(board, pieces, memory[1])
    if tag == "p2" and len(memory) == 1:
        return _phase2_entry(board, pieces)
    if tag == "p2" and len(memory) == 3:
        return _phase2_from(board, pieces, memory[1], memory[2])
    if tag == "man" and len(memory) == 3:
        return _manoeuvre(board, pieces, memory[1], memory[2])
    return {"gap": "memory", "reason": f"Unrecognized memory {memory!r}."}


def after_reply(board, token):
    """Memory once Black has replied. `board` is the position after that reply."""
    if token == ("r5-branch",):
        pieces = _pieces(board)
        if pieces is not None and _rank_depth(*pieces) is not None:
            return ("p2", "rank", "2.R1")
        return ("man", "2.R5", 1)
    if token == ("f5-branch",):
        pieces = _pieces(board)
        if pieces is not None and _file_depth(*pieces) is not None:
            return ("p2", "file", "2.F1")
        return ("man", "2.F5", 1)
    if token == ("mate",):
        return ("over",)
    return token


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------

def _pieces(board):
    white_king = board.king(chess.WHITE)
    black_king = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if white_king is None or black_king is None or len(rooks) != 1:
        return None
    return white_king, next(iter(rooks)), black_king


def _file(square):
    return chess.square_file(square)


def _rank(square):
    return chess.square_rank(square)


def _on(file, rank):
    return chess.square(file, rank)


def _edge(square):
    return _file(square) in (0, 7) or _rank(square) in (0, 7)


def _corner(square):
    return _file(square) in (0, 7) and _rank(square) in (0, 7)


def _next_to(a, b):
    return a != b and chess.square_distance(a, b) == 1


def _opposition(white_king, black_king):
    file_gap = abs(_file(white_king) - _file(black_king))
    rank_gap = abs(_rank(white_king) - _rank(black_king))
    return (file_gap == 0 and rank_gap == 2) or (rank_gap == 0 and file_gap == 2)


def _rank_depth(white_king, rook, black_king):
    """Depth of the rank cage, or None if there is none."""
    white_rank = _rank(white_king)
    rook_rank = _rank(rook)
    black_rank = _rank(black_king)
    if (white_rank - rook_rank) * (black_rank - rook_rank) >= 0:
        return None
    if black_rank > rook_rank:
        return 7 - rook_rank + 1
    return rook_rank + 1


def _file_depth(white_king, rook, black_king):
    """Depth of the file cage, or None if there is none."""
    white_file = _file(white_king)
    rook_file = _file(rook)
    black_file = _file(black_king)
    if (white_file - rook_file) * (black_file - rook_file) >= 0:
        return None
    if black_file > rook_file:
        return 7 - rook_file + 1
    return rook_file + 1


def _depth_on(white_king, rook_square, black_king, kind):
    if kind == "rank":
        return _rank_depth(white_king, rook_square, black_king)
    return _file_depth(white_king, rook_square, black_king)


def _farthest_edge(coord):
    """0 or 7, whichever is farther. Eight squares, so the two distances differ."""
    if coord <= 3:
        return 7
    return 0


def _neighbour_file(file):
    if file == 0:
        return 1
    if file == 7:
        return 6
    return None


def _neighbour_rank(rank):
    if rank == 0:
        return 1
    if rank == 7:
        return 6
    return None


def _rook_moves(board, rook):
    return [move for move in board.legal_moves if move.from_square == rook]


def _legal(board, source, dest):
    if dest is None or not (0 <= dest <= 63) or source == dest:
        return None
    move = chess.Move(source, dest)
    if move in board.legal_moves:
        return move
    return None


def _outcome(board, move):
    board.push(move)
    try:
        if board.is_checkmate():
            return "checkmate"
        if board.is_stalemate():
            return "stalemate"
        if board.is_check():
            return "check"
        return "quiet"
    finally:
        board.pop()


def _step_towards(source, dest):
    """One king step toward dest: along a shared rank or file, else diagonally."""
    if source == dest:
        return None
    source_file, source_rank = _file(source), _rank(source)
    dest_file, dest_rank = _file(dest), _rank(dest)
    file_step = 0 if source_file == dest_file else (1 if dest_file > source_file else -1)
    rank_step = 0 if source_rank == dest_rank else (1 if dest_rank > source_rank else -1)
    return _on(source_file + file_step, source_rank + rank_step)


def _approach_rank(rook, black_king):
    """King approach square in rank play, or None if the procedure does not locate one."""
    rook_rank = _rank(rook)
    black_rank = _rank(black_king)
    black_file = _file(black_king)
    if abs(black_rank - rook_rank) != 1:
        return None
    opposite = rook_rank + (rook_rank - black_rank)
    if not 0 <= opposite <= 7:
        return None
    # a-d count toward h; e-h count toward a.
    approach_file = black_file + 1 if black_file <= 3 else black_file - 1
    if not 0 <= approach_file <= 7:
        return None
    return _on(approach_file, opposite)


def _approach_file(rook, black_king):
    """King approach square in file play, or None if the procedure does not locate one."""
    rook_file = _file(rook)
    black_file = _file(black_king)
    black_rank = _rank(black_king)
    if abs(black_file - rook_file) != 1:
        return None
    opposite = rook_file + (rook_file - black_file)
    if not 0 <= opposite <= 7:
        return None
    approach_rank = black_rank + 1 if black_rank <= 3 else black_rank - 1
    if not 0 <= approach_rank <= 7:
        return None
    return _on(opposite, approach_rank)


def _three_consecutive(middle, other_a, other_b):
    values = (middle, other_a, other_b)
    if len(set(values)) != 3:
        return False
    if max(values) - min(values) != 2:
        return False
    return middle == (other_a + other_b) // 2


def _waiting_square(rook, black_king, along):
    """Edge-waiting square. `along` is 'file' (rank play) or 'rank' (file play)."""
    rook_file, rook_rank = _file(rook), _rank(rook)
    if along == "file":
        target = _farthest_edge(_file(black_king))
        if rook_file != target:
            return _on(target, rook_rank)
        inward = 1 if target == 0 else -1
        return _on(rook_file + inward, rook_rank)
    target = _farthest_edge(_rank(black_king))
    if rook_rank != target:
        return _on(rook_file, target)
    inward = 1 if target == 0 else -1
    return _on(rook_file, rook_rank + inward)


def _farther_axis(current, reference):
    """Coordinates for the one-square waiting step along one axis."""
    if current != reference:
        delta = 1 if current > reference else -1
        primary = current + delta
        if 0 <= primary <= 7:
            return [primary]
        other = current - delta
        return [other] if 0 <= other <= 7 else []
    found = []
    for delta in (1, -1):
        nxt = current + delta
        if 0 <= nxt <= 7:
            found.append(nxt)
    return found


def _entry(move, rule, step, one_move, expect, token):
    return {
        "move": move.uci(),
        "rule": rule,
        "step": step,
        "one_move": one_move,
        "expect": expect,
        "token": token,
    }


def _present(board, rule, entries, notes=None):
    """List of entries, or an options/notes report. Empty entries do not fall through."""
    notes = list(notes or [])
    if not entries:
        if not any(rule in note for note in notes):
            notes.insert(0, f"{rule} applies but supplies no legal move on {board.fen()}.")
        return {"options": [], "notes": notes}
    for item in entries:
        outcome = _outcome(board, chess.Move.from_uci(item["move"]))
        if item["expect"] == "reply" and outcome in ("checkmate", "stalemate"):
            notes.append(
                "DEEP RED continuation mismatch: "
                f"rule {item['rule']} step {item['step']} move {item['move']} "
                f"from {board.fen()} ends the game by {outcome}, "
                "but the instruction expects a Black reply."
            )
        if item["expect"] == "mate" and outcome != "checkmate":
            notes.append(
                "Stated mate is not checkmate: "
                f"rule {item['rule']} step {item['step']} move {item['move']} "
                f"from {board.fen()} results in {outcome}."
            )
    starred = [item for item in entries if item["one_move"]]
    if len(starred) > 1:
        moves = ", ".join(item["move"] for item in starred)
        notes.append(
            f"{rule} is marked (*) but supplies {len(starred)} moves ({moves}) "
            f"from {board.fen()}."
        )
    if notes:
        return {"options": entries, "notes": notes}
    return entries


def _combine(results):
    """Merge permitted alternatives, such as the two phase-two directions."""
    options = []
    notes = []
    gaps = []
    for result in results:
        if isinstance(result, dict) and "gap" in result and "options" not in result:
            gaps.append(result)
            continue
        if isinstance(result, dict) and "options" in result:
            options.extend(result["options"])
            notes.extend(result.get("notes") or [])
        elif isinstance(result, list):
            options.extend(result)
        else:
            gaps.append({"gap": "combine", "reason": f"Unrecognized result {result!r}."})
    if gaps and not options:
        if len(gaps) == 1:
            return gaps[0]
        reason = " | ".join(gap["reason"] for gap in gaps)
        return {"gap": gaps[0]["gap"], "reason": reason}
    for gap in gaps:
        notes.append(f"Gap in one permitted choice ({gap['gap']}): {gap['reason']}")
    if notes:
        return {"options": options, "notes": notes}
    return options


# ---------------------------------------------------------------------------
# Phase dispatch
# ---------------------------------------------------------------------------

def _decide_start(board, pieces):
    kind = _phase0_kind(*pieces)
    if kind == "0.1":
        return _manoeuvre(board, pieces, "0.1", 1)
    if kind == "0.2":
        return _manoeuvre(board, pieces, "0.2", 1)
    if _rank_depth(*pieces) is None and _file_depth(*pieces) is None:
        return _phase1_from(board, pieces, "1.1")
    return _phase2_entry(board, pieces)


def _phase0_kind(white_king, rook, black_king):
    if not _corner(black_king) or not _opposition(white_king, black_king):
        return None
    if _file(white_king) == _file(black_king):
        neighbour = _neighbour_file(_file(black_king))
        if _file(rook) == neighbour:
            return "0.1"
    if _rank(white_king) == _rank(black_king):
        neighbour = _neighbour_rank(_rank(black_king))
        if _rank(rook) == neighbour:
            return "0.2"
    return None


def _phase1_from(board, pieces, start):
    for rule in PHASE1_RULES[PHASE1_RULES.index(start):]:
        result = _PHASE1[rule](board, pieces)
        if result is None:
            continue
        entries, notes = result
        return _present(board, rule, entries, notes)
    return {
        "gap": start,
        "reason": f"No phase-one rule from {start} onward supplied a move on {board.fen()}.",
    }


def _phase2_entry(board, pieces):
    has_rank = _rank_depth(*pieces) is not None
    has_file = _file_depth(*pieces) is not None
    if has_rank and not has_file:
        return _phase2_from(board, pieces, "rank", "2.R1")
    if has_file and not has_rank:
        return _phase2_from(board, pieces, "file", "2.F1")
    if has_rank and has_file:
        return _combine(
            [
                _phase2_from(board, pieces, "rank", "2.R1"),
                _phase2_from(board, pieces, "file", "2.F1"),
            ]
        )
    return {
        "gap": "Select rank or file",
        "reason": (
            "Before the first move of phase two the playing direction is selected from the "
            "half cages. Neither a rank cage nor a file cage exists on "
            f"{board.fen()}. The otherwise-clause says both half cages exist and does not "
            "say which direction to use when neither exists."
        ),
    }


def _phase2_from(board, pieces, direction, start):
    order = RANK_RULES if direction == "rank" else FILE_RULES
    for rule in order[order.index(start):]:
        result = _PHASE2[rule](board, pieces)
        if result is None:
            continue
        entries, notes = result
        return _present(board, rule, entries, notes)
    return {
        "gap": start,
        "reason": (
            f"No {direction}-play rule from {start} onward supplied a move on {board.fen()}."
        ),
    }


# ---------------------------------------------------------------------------
# Phase one
# ---------------------------------------------------------------------------

def _safe_cage_square(dest, black_king, white_king):
    """1.1 safety: not attacked by Black, or guarded by our king."""
    return (not _next_to(black_king, dest)) or _next_to(white_king, dest)


def _rule_11(board, pieces):
    white_king, rook, black_king = pieces
    rank_moves = []
    file_moves = []
    for move in _rook_moves(board, rook):
        dest = move.to_square
        if not _safe_cage_square(dest, black_king, white_king):
            continue
        # A rook changes only one coordinate. Preserving the old line does not
        # make that cage; the move makes the cage whose line it changes.
        if _rank(dest) != _rank(rook):
            depth = _rank_depth(white_king, dest, black_king)
            if depth is not None:
                rank_moves.append((depth, move))
        if _file(dest) != _file(rook):
            depth = _file_depth(white_king, dest, black_king)
            if depth is not None:
                file_moves.append((depth, move))
    chosen = []
    if rank_moves:
        best = min(depth for depth, _move in rank_moves)
        chosen.extend(move for depth, move in rank_moves if depth == best)
    if file_moves:
        best = min(depth for depth, _move in file_moves)
        chosen.extend(move for depth, move in file_moves if depth == best)
    if not chosen:
        return None
    chosen.sort(key=lambda move: move.uci())
    entries = [
        _entry(move, "1.1", None, False, "reply", ("p2",))
        for move in chosen
    ]
    return entries, []


def _rule_12(board, pieces):
    _white_king, rook, black_king = pieces
    if _edge(rook):
        return None
    moves = [
        move
        for move in _rook_moves(board, rook)
        if _edge(move.to_square) and not _next_to(black_king, move.to_square)
    ]
    moves.sort(key=lambda move: move.uci())
    entries = [
        _entry(move, "1.2", None, False, "reply", ("p1", "1.1"))
        for move in moves
    ]
    return entries, []


def _rule_13(board, pieces):
    _white_king, rook, black_king = pieces
    if _corner(rook):
        return None
    moves = [
        move
        for move in _rook_moves(board, rook)
        if _corner(move.to_square) and not _next_to(black_king, move.to_square)
    ]
    moves.sort(key=lambda move: move.uci())
    entries = [
        _entry(move, "1.3", None, False, "reply", ("p1", "1.1"))
        for move in moves
    ]
    return entries, []


def _rule_14(board, pieces):
    _white_king, rook, black_king = pieces
    moves = [
        move
        for move in _rook_moves(board, rook)
        if _corner(move.to_square)
        and move.to_square != rook
        and not _next_to(black_king, move.to_square)
    ]
    moves.sort(key=lambda move: move.uci())
    entries = [
        _entry(move, "1.4", None, False, "reply", ("p1", "1.1"))
        for move in moves
    ]
    return entries, []


_PHASE1 = {
    "1.1": _rule_11,
    "1.2": _rule_12,
    "1.3": _rule_13,
    "1.4": _rule_14,
}


# ---------------------------------------------------------------------------
# Phase two
# ---------------------------------------------------------------------------

def _tighten(board, pieces, kind):
    white_king, rook, black_king = pieces
    current = _depth_on(white_king, rook, black_king, kind)
    if current is None:
        return None
    found = []
    for move in _rook_moves(board, rook):
        dest = move.to_square
        if _next_to(black_king, dest):
            continue
        if kind == "rank" and _rank(dest) == _rank(rook):
            continue
        if kind == "file" and _file(dest) == _file(rook):
            continue
        depth = _depth_on(white_king, dest, black_king, kind)
        if depth is not None and depth < current:
            found.append((depth, move))
    if not found:
        return None
    best = min(depth for depth, _move in found)
    moves = [move for depth, move in found if depth == best]
    moves.sort(key=lambda move: move.uci())
    return moves


def _onto_black_rank(rook, black_king):
    if _rank(rook) == _rank(black_king):
        return None
    return _on(_file(rook), _rank(black_king))


def _onto_black_file(rook, black_king):
    if _file(rook) == _file(black_king):
        return None
    return _on(_file(black_king), _rank(rook))


def _rule_r1(board, pieces):
    moves = _tighten(board, pieces, "rank")
    if moves is None:
        return None
    entries = [
        _entry(move, "2.R1", None, True, "reply", ("p2", "rank", "2.R1"))
        for move in moves
    ]
    return entries, []


def _rule_f1(board, pieces):
    moves = _tighten(board, pieces, "file")
    if moves is None:
        return None
    entries = [
        _entry(move, "2.F1", None, True, "reply", ("p2", "file", "2.F1"))
        for move in moves
    ]
    return entries, []


def _knight_rank_between(rook, black_king):
    file_gap = abs(_file(rook) - _file(black_king))
    rank_gap = abs(_rank(rook) - _rank(black_king))
    return rank_gap == 2 and file_gap == 1


def _knight_file_between(rook, black_king):
    file_gap = abs(_file(rook) - _file(black_king))
    rank_gap = abs(_rank(rook) - _rank(black_king))
    return file_gap == 2 and rank_gap == 1


def _one_rook_command(board, pieces, rule, dest, expect, token, condition_note):
    _white_king, rook, _black_king = pieces
    move = _legal(board, rook, dest)
    if move is None:
        where = chess.square_name(dest) if dest is not None else "no square"
        return [], [f"{rule} applies ({condition_note}) but {where} is not a legal rook move on {board.fen()}."]
    return [_entry(move, rule, None, True, expect, token)], []


def _rule_r2(board, pieces):
    _white_king, rook, black_king = pieces
    if not _knight_rank_between(rook, black_king):
        return None
    dest = _waiting_square(rook, black_king, "file")
    return _one_rook_command(
        board,
        pieces,
        "2.R2",
        dest,
        "reply",
        ("p2", "rank", "2.R1"),
        "Black's king is a knight's move from the rook with one rank between them",
    )


def _rule_f2(board, pieces):
    _white_king, rook, black_king = pieces
    if not _knight_file_between(rook, black_king):
        return None
    dest = _waiting_square(rook, black_king, "rank")
    return _one_rook_command(
        board,
        pieces,
        "2.F2",
        dest,
        "reply",
        ("p2", "file", "2.F1"),
        "Black's king is a knight's move from the rook with one file between them",
    )


def _rule_r3(board, pieces):
    _white_king, rook, black_king = pieces
    if not _next_to(black_king, rook):
        return None
    dest = _waiting_square(rook, black_king, "file")
    return _one_rook_command(
        board,
        pieces,
        "2.R3",
        dest,
        "reply",
        ("p2", "rank", "2.R1"),
        "Black's king attacks the rook",
    )


def _rule_f3(board, pieces):
    _white_king, rook, black_king = pieces
    if not _next_to(black_king, rook):
        return None
    dest = _waiting_square(rook, black_king, "rank")
    return _one_rook_command(
        board,
        pieces,
        "2.F3",
        dest,
        "reply",
        ("p2", "file", "2.F1"),
        "Black's king attacks the rook",
    )


def _check_on_line(board, pieces, rule, dest, edge_ranks, continue_token):
    """2.R4 / 2.F4: move onto Black's line to check."""
    white_king, rook, black_king = pieces
    if not _opposition(white_king, black_king):
        return None
    if dest is None:
        return [], [
            f"{rule} applies because the kings stand in opposition, but the rook is already "
            f"on Black's line on {board.fen()}."
        ]
    move = _legal(board, rook, dest)
    if move is None:
        return [], [
            f"{rule} applies because the kings stand in opposition, but "
            f"{chess.square_name(rook)}{chess.square_name(dest)} is not a legal move "
            f"on {board.fen()}."
        ]
    outcome = _outcome(board, move)
    on_edge = (_rank(dest) in (0, 7)) if edge_ranks else (_file(dest) in (0, 7))
    notes = []
    if outcome == "check":
        if on_edge:
            expect, token = "mate", ("mate",)
        else:
            expect, token = "reply", continue_token
    elif outcome == "checkmate":
        # A mating check. Edge checks are the stated mates; any other mate still
        # ends the game, and the reply clause does not apply.
        if on_edge:
            expect, token = "mate", ("mate",)
        else:
            expect, token = "reply", continue_token
            notes.append(
                f"{rule} move {move.uci()} checks and checkmates on a line the text does "
                "not call mate. The reply continuation cannot be played."
            )
    else:
        expect, token = "reply", ("unspecified", rule,
                                   f"{rule} move {move.uci()} does not give check, so neither "
                                   "the mate sentence nor the continue-after-a-check sentence applies.")
        notes.append(token[2])
    return [_entry(move, rule, None, True, expect, token)], notes


def _rule_r4(board, pieces):
    _white_king, rook, black_king = pieces
    return _check_on_line(
        board,
        pieces,
        "2.R4",
        _onto_black_rank(rook, black_king),
        True,
        ("p2", "rank", "2.R1"),
    )


def _rule_f4(board, pieces):
    _white_king, rook, black_king = pieces
    return _check_on_line(
        board,
        pieces,
        "2.F4",
        _onto_black_file(rook, black_king),
        False,
        ("p2", "file", "2.F1"),
    )


def _rule_r5(board, pieces):
    white_king, rook, black_king = pieces
    if not _three_consecutive(_rank(rook), _rank(white_king), _rank(black_king)):
        return None
    if _rank(black_king) in (0, 7):
        return None
    white_file = _file(white_king)
    black_file = _file(black_king)
    if not (
        (white_file == 2 and black_file in (0, 1))
        or (white_file == 5 and black_file in (6, 7))
    ):
        return None
    dest = _onto_black_rank(rook, black_king)
    entries, notes = _one_rook_command(
        board,
        pieces,
        "2.R5",
        dest,
        "reply",
        ("r5-branch",),
        "the mate-trap geometry holds",
    )
    if entries:
        outcome = _outcome(board, chess.Move.from_uci(entries[0]["move"]))
        if outcome not in ("check", "checkmate"):
            notes.append(
                f"2.R5 move {entries[0]['move']} does not give check on {board.fen()}."
            )
    return entries, notes


def _rule_f5(board, pieces):
    white_king, rook, black_king = pieces
    if not _three_consecutive(_file(rook), _file(white_king), _file(black_king)):
        return None
    if _file(black_king) in (0, 7):
        return None
    white_rank = _rank(white_king)
    black_rank = _rank(black_king)
    if not (
        (white_rank == 2 and black_rank in (0, 1))
        or (white_rank == 5 and black_rank in (6, 7))
    ):
        return None
    dest = _onto_black_file(rook, black_king)
    entries, notes = _one_rook_command(
        board,
        pieces,
        "2.F5",
        dest,
        "reply",
        ("f5-branch",),
        "the mate-trap geometry holds",
    )
    if entries:
        outcome = _outcome(board, chess.Move.from_uci(entries[0]["move"]))
        if outcome not in ("check", "checkmate"):
            notes.append(
                f"2.F5 move {entries[0]['move']} does not give check on {board.fen()}."
            )
    return entries, notes


def _king_approach(board, pieces, rule, square, token):
    white_king, _rook, _black_king = pieces
    if square is None:
        return None
    if white_king == square:
        return None
    dest = _step_towards(white_king, square)
    move = _legal(board, white_king, dest)
    if move is None:
        return [], [
            f"{rule} applies: the king approach square is {chess.square_name(square)} "
            f"and our king is elsewhere, but the step "
            f"{chess.square_name(white_king)}{chess.square_name(dest)} is not legal "
            f"on {board.fen()}."
        ]
    return [_entry(move, rule, None, True, "reply", token)], []


def _rule_r6(board, pieces):
    _white_king, rook, black_king = pieces
    return _king_approach(
        board,
        pieces,
        "2.R6",
        _approach_rank(rook, black_king),
        ("p2", "rank", "2.R1"),
    )


def _rule_f6(board, pieces):
    _white_king, rook, black_king = pieces
    return _king_approach(
        board,
        pieces,
        "2.F6",
        _approach_file(rook, black_king),
        ("p2", "file", "2.F1"),
    )


def _rule_r7(board, pieces):
    _white_king, rook, black_king = pieces
    dest = _waiting_square(rook, black_king, "file")
    return _one_rook_command(
        board,
        pieces,
        "2.R7",
        dest,
        "reply",
        ("p2", "rank", "2.R1"),
        "the rook waiting move",
    )


def _rule_f7(board, pieces):
    _white_king, rook, black_king = pieces
    dest = _waiting_square(rook, black_king, "rank")
    return _one_rook_command(
        board,
        pieces,
        "2.F7",
        dest,
        "reply",
        ("p2", "file", "2.F1"),
        "the rook waiting move",
    )


_PHASE2 = {
    "2.R1": _rule_r1,
    "2.R2": _rule_r2,
    "2.R3": _rule_r3,
    "2.R4": _rule_r4,
    "2.R5": _rule_r5,
    "2.R6": _rule_r6,
    "2.R7": _rule_r7,
    "2.F1": _rule_f1,
    "2.F2": _rule_f2,
    "2.F3": _rule_f3,
    "2.F4": _rule_f4,
    "2.F5": _rule_f5,
    "2.F6": _rule_f6,
    "2.F7": _rule_f7,
}


# ---------------------------------------------------------------------------
# Manoeuvres
# ---------------------------------------------------------------------------

def _manoeuvre(board, pieces, name, step):
    if name == "0.1":
        return _manoeuvre_axis(board, pieces, "0.1", step, along="rank")
    if name == "0.2":
        return _manoeuvre_axis(board, pieces, "0.2", step, along="file")
    if name == "2.R5":
        return _trap(board, pieces, "2.R5", step, along="file")
    if name == "2.F5":
        return _trap(board, pieces, "2.F5", step, along="rank")
    return {"gap": name, "reason": f"Unknown manoeuvre {name}."}


def _prepare_square(pieces, name):
    white_king, rook, black_king = pieces
    if name == "0.1":
        shared = _file(black_king)
        target = 2 if shared == 0 else 5
        return _on(target, _rank(rook))
    shared = _rank(black_king)
    target = 2 if shared == 0 else 5
    return _on(_file(rook), target)


def _manoeuvre_axis(board, pieces, name, step, along):
    """Phase zero. `along` is the axis of the waiting step, not of step 1."""
    white_king, rook, black_king = pieces
    notes = []
    if step == 1:
        dests = [_prepare_square(pieces, name)]
        expect, token = "reply", ("man", name, 2)
    elif step == 2:
        if along == "rank":
            dests = [
                _on(_file(rook), coord)
                for coord in _farther_axis(_rank(rook), _rank(black_king))
            ]
        else:
            dests = [
                _on(coord, _rank(rook))
                for coord in _farther_axis(_file(rook), _file(black_king))
            ]
        expect, token = "reply", ("man", name, 3)
    elif step == 3:
        if name == "0.1":
            dests = [_onto_black_rank(rook, black_king)]
        else:
            dests = [_onto_black_file(rook, black_king)]
        expect, token = "mate", ("mate",)
    else:
        return {"gap": name, "reason": f"{name} has no step {step}."}
    entries = []
    missing = []
    for dest in dests:
        if dest is None:
            missing.append("already on Black's line")
            continue
        move = _legal(board, rook, dest)
        if move is None:
            missing.append(chess.square_name(dest))
            continue
        entries.append(_entry(move, name, step, True, expect, token))
    if missing and not entries:
        notes.append(
            f"{name} step {step} applies but has no legal move ({', '.join(missing)}) "
            f"on {board.fen()}."
        )
    elif missing:
        notes.append(
            f"{name} step {step} also described {', '.join(missing)}, which is not legal "
            f"on {board.fen()}."
        )
    return _present(board, f"{name} step {step}", entries, notes)


def _trap(board, pieces, name, step, along):
    _white_king, rook, black_king = pieces
    notes = []
    if step == 1:
        dests = [_waiting_square(rook, black_king, along)]
        expect, token = "reply", ("man", name, 2)
    elif step == 2:
        if name == "2.R5":
            dests = [_onto_black_file(rook, black_king)]
        else:
            dests = [_onto_black_rank(rook, black_king)]
        expect, token = "mate", ("mate",)
    else:
        return {"gap": name, "reason": f"{name} trap has no step {step}."}
    entries = []
    missing = []
    for dest in dests:
        if dest is None:
            missing.append("already on Black's line")
            continue
        move = _legal(board, rook, dest)
        if move is None:
            missing.append(chess.square_name(dest) if isinstance(dest, int) else str(dest))
            continue
        entries.append(_entry(move, name, step, True, expect, token))
    if not entries:
        notes.append(
            f"{name} trap step {step} applies but has no legal move "
            f"({', '.join(missing)}) on {board.fen()}."
        )
    return _present(board, f"{name} step {step}", entries, notes)


def main(argv=None):
    import argparse
    import ast
    import pprint

    parser = argparse.ArgumentParser(description="Print permitted KRK half-board moves.")
    parser.add_argument("fen", help="Position FEN with White to move")
    parser.add_argument(
        "memory",
        nargs="?",
        help="Python literal for the memory. Omit it to use start_memory.",
    )
    args = parser.parse_args(argv)
    board = chess.Board(args.fen)
    if args.memory is None:
        memory = start_memory(board)
    else:
        memory = ast.literal_eval(args.memory)
    pprint.pp(decide(board, memory), width=100, sort_dicts=False)


if __name__ == "__main__":
    main()
