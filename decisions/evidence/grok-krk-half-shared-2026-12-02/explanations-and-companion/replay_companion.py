"""Replay the companion games and the method examples with selector.py.

Does not search every legal start and does not change the selector.
Run from this directory:

    python3 replay_companion.py
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import chess
import chess.pgn

import selector

ROOT = Path(__file__).resolve().parent
WRITTEN = Path("/tmp/krk-written")
GAMES = WRITTEN / "companion" / "games"
IMAGES = WRITTEN / "companion" / "images"
METHOD = WRITTEN / "method.md"
OUT = Path("/tmp/stage4-report.txt")

DEPTH_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
}


def unwrap(result):
    if isinstance(result, dict) and "gap" in result and "options" not in result:
        return [], result.get("notes") or [], result
    if isinstance(result, dict) and "options" in result:
        return list(result["options"]), list(result.get("notes") or []), None
    if isinstance(result, list):
        return result, [], None
    return [], [], {"gap": "shape", "reason": repr(result)}


def label(opt):
    step = opt.get("step")
    if step is None:
        return opt["rule"]
    return f"{opt['rule']}({step})"


def sq_name(square):
    if square is None:
        return None
    return chess.square_name(square)


def pieces_of(board):
    found = selector._pieces(board)
    if found is None:
        return None
    return found


def depths(board):
    found = pieces_of(board)
    if found is None:
        return None, None
    return selector._rank_depth(*found), selector._file_depth(*found)


def approach(board, direction):
    found = pieces_of(board)
    if found is None:
        return None
    _wk, rook, bk = found
    if direction == "rank":
        return selector._approach_rank(rook, bk)
    if direction == "file":
        return selector._approach_file(rook, bk)
    return None


def direction_of(rule, memory):
    if rule.startswith("2.R") or rule.startswith("0.1"):
        return "rank"
    if rule.startswith("2.F") or rule.startswith("0.2"):
        return "file"
    if isinstance(memory, tuple) and len(memory) >= 2 and memory[0] == "p2":
        return memory[1]
    if isinstance(memory, tuple) and memory[0] == "man":
        if memory[1] in ("0.1", "2.R5"):
            return "rank"
        if memory[1] in ("0.2", "2.F5"):
            return "file"
    return None


def cage_squares(board):
    found = pieces_of(board)
    if found is None:
        return set()
    wk, rook, bk = found
    squares = set()
    if selector._rank_depth(wk, rook, bk) is not None:
        rook_rank = chess.square_rank(rook)
        black_rank = chess.square_rank(bk)
        edge = 7 if black_rank > rook_rank else 0
        lo, hi = sorted((rook_rank, edge))
        for rank in range(lo, hi + 1):
            for file in range(8):
                squares.add(chess.square(file, rank))
    if selector._file_depth(wk, rook, bk) is not None:
        rook_file = chess.square_file(rook)
        black_file = chess.square_file(bk)
        edge = 7 if black_file > rook_file else 0
        lo, hi = sorted((rook_file, edge))
        for file in range(lo, hi + 1):
            for rank in range(8):
                squares.add(chess.square(file, rank))
    return squares


def mating_line(board):
    found = pieces_of(board)
    if found is None:
        return set()
    _wk, rook, bk = found
    squares = set()
    if chess.square_rank(rook) == chess.square_rank(bk):
        rank = chess.square_rank(rook)
        squares = {chess.square(file, rank) for file in range(8)}
    elif chess.square_file(rook) == chess.square_file(bk):
        file = chess.square_file(rook)
        squares = {chess.square(file, rank) for rank in range(8)}
    return squares


def load_games():
    games = []
    for path in sorted(GAMES.glob("*.pgn")):
        text = path.read_text()
        game = chess.pgn.read_game(io.StringIO(text))
        games.append((path, game, text))
    return games


def replay_game(path, game):
    issues = []
    records = []
    headers = dict(game.headers)
    printed_rules = []

    def walk(node, memory, branch):
        board = node.board()
        if board.turn != chess.WHITE:
            issues.append(f"{path.name} {branch}: expected White to move at ply {board.ply()}")
            return
        if not node.variations:
            return
        for index, white in enumerate(node.variations):
            branch_name = branch if index == 0 else f"{branch}/W{index}"
            move = white.move
            comment = white.comment or ""
            printed = None
            match = re.search(r"\[%rule ([^\]]+)\]", comment)
            if match:
                printed = match.group(1).strip()
                printed_rules.append(printed)
            result = selector.decide(board, memory)
            options, notes, gap = unwrap(result)
            uci = move.uci()
            matches = [opt for opt in options if opt["move"] == uci]
            fullmove = board.fullmove_number
            san = board.san(move)
            if gap is not None:
                issues.append(
                    f"{path.name} {branch_name} {fullmove}.{san}: selector gap {gap} "
                    f"printed {printed} memory {memory!r}"
                )
            elif not matches:
                got = ", ".join(f"{opt['move']}/{label(opt)}" for opt in options) or "(none)"
                issues.append(
                    f"{path.name} {branch_name} {fullmove}.{san} ({uci}): not permitted. "
                    f"printed {printed}. selector [{got}]. memory {memory!r}. notes {notes}"
                )
            else:
                labels = sorted({label(opt) for opt in matches})
                if printed is None:
                    issues.append(
                        f"{path.name} {branch_name} {fullmove}.{san}: no [%rule] comment"
                    )
                elif printed not in labels:
                    issues.append(
                        f"{path.name} {branch_name} {fullmove}.{san}: printed {printed} "
                        f"but this move is selected by {labels}. other options "
                        + ", ".join(f"{opt['move']}/{label(opt)}" for opt in options)
                    )
            token = matches[0]["token"] if matches else None
            rule = matches[0]["rule"] if matches else (printed or "")
            after_white = white.board()
            if not white.variations:
                if not after_white.is_checkmate():
                    issues.append(
                        f"{path.name} {branch_name} {fullmove}.{san}: line ends but "
                        f"not checkmate ({after_white.result(claim_draw=False) if False else 'no mate'}) "
                        f"fen {after_white.fen()}"
                    )
                if matches and matches[0]["expect"] != "mate":
                    issues.append(
                        f"{path.name} {branch_name} {fullmove}.{san}: mates with expect "
                        f"{matches[0]['expect']}"
                    )
            records.append(
                {
                    "file": path.name,
                    "branch": branch_name,
                    "fullmove": fullmove,
                    "san": san,
                    "uci": uci,
                    "printed": printed,
                    "before": board.copy(),
                    "after": after_white.copy(),
                    "memory": memory,
                    "options": options,
                    "notes": notes,
                    "matches": matches,
                    "comment": comment,
                    "terminal": not white.variations,
                    "main": index == 0 and branch == "main",
                }
            )
            check_comment(path.name, branch_name, fullmove, san, board, after_white, white, matches, issues)
            if token is None:
                continue
            for b_index, black in enumerate(white.variations):
                b_branch = branch_name if b_index == 0 else f"{branch_name}/B{b_index}"
                reply_board = white.board()
                if black.move not in reply_board.legal_moves:
                    issues.append(
                        f"{path.name} {b_branch}: illegal black reply {black.move.uci()}"
                    )
                    continue
                black_after = black.board()
                new_memory = selector.after_reply(black_after, token)
                if b_index > 0 or branch != "main":
                    pass
                walk(black, new_memory, b_branch)

    walk(game, selector.start_memory(game.board()), "main")

    main_records = [rec for rec in records if rec["branch"] == "main"]
    claimed_count = headers.get("WhiteMoveCount")
    if claimed_count is not None and str(len(main_records)) != claimed_count:
        issues.append(
            f"{path.name}: WhiteMoveCount header {claimed_count} "
            f"but main line has {len(main_records)} white moves"
        )
    result = headers.get("Result")
    if main_records:
        terminal = main_records[-1]["after"]
        if result == "1-0" and not terminal.is_checkmate():
            issues.append(f"{path.name}: Result 1-0 but main line is not checkmate")
        if result not in ("1-0",) :
            issues.append(f"{path.name}: unexpected Result {result}")
    covered = headers.get("RulesCovered", "")
    covered_set = set(covered.split())
    printed_set = set(printed_rules)
    if covered_set != printed_set:
        issues.append(
            f"{path.name}: RulesCovered {sorted(covered_set)} vs printed {sorted(printed_set)}"
        )
    axis = headers.get("StartingAxis")
    if axis and records:
        first = records[0]
        first_rules = {label(opt) for opt in first["options"]}
        issues.append(
            f"INFO {path.name}: StartingAxis {axis}; first options {sorted(first_rules)}; "
            f"played {first['printed']}"
        )
    return issues, records, headers


def sentence_squares(text):
    return re.findall(r"\b([a-h][1-8])\b", text)


def san_tokens(text):
    return re.findall(r"\b([KQRBN]?[a-h][1-8]|[KQRBN][a-h]x[a-h][1-8]|[a-h]x[a-h][1-8])([+#])?", text)


def check_comment(name, branch, fullmove, san, before, after, white_node, matches, issues):
    comment = white_node.comment or ""
    body = re.sub(r"\[%[^\]]+\]", "", comment)
    prefix = f"{name} {branch} {fullmove}.{san}"
    found = pieces_of(before)
    if found is None:
        return
    wk, rook, bk = found
    rank_before, file_before = depths(before)

    if re.search(r"no half cage", body, re.I):
        if rank_before is not None or file_before is not None:
            issues.append(f"{prefix}: says no half cage but depths {rank_before},{file_before}")

    if re.search(r"only a rank cage|only the rank cage", body, re.I):
        # May refer to the position after Black's reply. Checked when that reply is unique enough below.
        if "after" not in body.lower() and (rank_before is None or file_before is not None):
            issues.append(
                f"{prefix}: says only a rank cage before the move but depths {rank_before},{file_before}"
            )

    numbers = []
    for match in re.finditer(r"depth(?:\s+|-)?(one|two|three|four|five|six|seven|eight|\d+)", body, re.I):
        word = match.group(1).lower()
        numbers.append(int(word) if word.isdigit() else DEPTH_WORDS[word])
    if numbers and white_node.variations:
        rank_white, file_white = depths(after)
        pool = {rank_before, file_before, rank_white, file_white}
        reply_depths = []
        for black in white_node.variations:
            rank_reply, file_reply = depths(black.board())
            reply_depths.append((rank_reply, file_reply))
            pool.add(rank_reply)
            pool.add(file_reply)
        pool.discard(None)
        for number in numbers:
            if number not in pool:
                issues.append(
                    f"{prefix}: depth {number} not among before {rank_before}/{file_before}, "
                    f"after white {rank_white}/{file_white}, replies {reply_depths}"
                )

    for match in re.finditer(
        r"approach square(?: is|:) ([a-h][1-8])|approach square ([a-h][1-8])|square is now ([a-h][1-8])|it is now ([a-h][1-8])",
        body,
        re.I,
    ):
        named = next(group for group in match.groups() if group)
        direction = None
        if matches:
            direction = direction_of(matches[0]["rule"], None)
        square = approach(before, direction) if direction else None
        if sq_name(square) != named:
            issues.append(
                f"{prefix}: approach text {named}, computed {sq_name(square)} direction {direction}"
            )

    if re.search(r"already (?:stands|there)|already on (?:its|the) approach", body, re.I):
        direction = direction_of(matches[0]["rule"], None) if matches else None
        square = approach(before, direction) if direction else None
        if square is None or square != wk:
            issues.append(
                f"{prefix}: says king already on approach, king {sq_name(wk)} approach {sq_name(square)}"
            )

    if re.search(r"has only|one reply|can only reply|black has one", body, re.I):
        legal = list(after.legal_moves)
        if len(legal) != 1:
            names = [after.san(item) for item in legal]
            issues.append(f"{prefix}: uniqueness claim but legal replies {names}")

    if re.search(r"must retreat", body, re.I):
        legal = list(after.legal_moves)
        if not legal:
            issues.append(f"{prefix}: must-retreat claim but no legal reply")
        else:
            rank_white, file_white = depths(after)
            # During the check the cage is usually gone. Judge the cage after each reply.
            shrunk = []
            for item in legal:
                probe = after.copy()
                probe.push(item)
                rank_n, file_n = depths(probe)
                shrunk.append((probe.san(item) if False else after.san(item), rank_n, file_n))
            # "must retreat" in these captions means every legal king move leaves the checked line
            # toward the edge side. Flag if any reply does not reduce the relevant cage that
            # exists after the reply relative to the cage before the check.
            relevant = "rank" if matches and matches[0]["rule"].startswith("2.R") else "file"
            before_depth = rank_before if relevant == "rank" else file_before
            bad = []
            for san_b, rank_n, file_n in shrunk:
                depth_n = rank_n if relevant == "rank" else file_n
                if before_depth is None or depth_n is None or depth_n >= before_depth:
                    bad.append(f"{san_b}:{depth_n}")
            if bad:
                issues.append(
                    f"{prefix}: must-retreat / smaller cage fails for {bad}; "
                    f"before {relevant} {before_depth}; all {[ (a,r,f) for a,r,f in shrunk ]}"
                )

    # Squares the comment says our king covers or guards, ignoring the rook itself.
    for match in re.finditer(r"(covers|guards) ([^.]+)", body, re.I):
        verb = match.group(1).lower()
        chunk = match.group(2)
        if "rook" in chunk and not re.search(r"\b[a-h][1-8]\b", chunk):
            if not selector._next_to(wk, rook):
                issues.append(f"{prefix}: says king {verb} the rook, but {sq_name(wk)} is not next to {sq_name(rook)}")
            continue
        for square_name in sentence_squares(chunk):
            square = chess.parse_square(square_name)
            if not selector._next_to(wk, square):
                issues.append(f"{prefix}: says king {verb} {square_name}, king is {sq_name(wk)}")

    for match in re.finditer(r"attacks? (?:the )?(?:tightening )?square ([a-h][1-8])", body, re.I):
        square = chess.parse_square(match.group(1))
        if not selector._next_to(bk, square):
            issues.append(f"{prefix}: says black attacks {match.group(1)}, black is {sq_name(bk)}")
    if re.search(r"attacks the rook", body, re.I):
        if not selector._next_to(bk, rook):
            issues.append(f"{prefix}: says black attacks the rook; black {sq_name(bk)} rook {sq_name(rook)}")

    # Listed alternatives are checked from the stored options in check_listed_moves.


def check_listed_moves(records, issues):
    for rec in records:
        body = re.sub(r"\[%[^\]]+\]", "", rec["comment"])
        if not re.search(r"also permitted|reach the edge|reaches a safe corner|are also", body, re.I):
            continue
        mentioned = []
        for token, _suffix in san_tokens(body):
            try:
                parsed = rec["before"].parse_san(token)
            except ValueError:
                continue
            if parsed in rec["before"].legal_moves:
                mentioned.append(parsed.uci())
        mentioned_set = set(mentioned)
        permitted = {opt["move"] for opt in rec["options"]}
        missing = sorted(permitted - mentioned_set)
        extra = sorted(mentioned_set - permitted)
        prefix = f"{rec['file']} {rec['branch']} {rec['fullmove']}.{rec['san']}"
        if extra:
            issues.append(f"{prefix}: named moves not permitted {extra}; permitted {sorted(permitted)}")
        if missing:
            issues.append(
                f"{prefix}: permitted moves not named in the caption {missing}; "
                f"named {sorted(mentioned_set)}"
            )


def check_examples(issues):
    text = METHOD.read_text()
    blocks = re.split(r"\*\*Example — ", text)
    for block in blocks[1:]:
        title = block.split("**", 1)[0].strip()
        fen_match = re.search(r'\[FEN "([^"]+)"\]', block)
        if not fen_match:
            issues.append(f"example {title}: no FEN")
            continue
        board = chess.Board(fen_match.group(1))
        if "Following **rank instructions**" in block or title.startswith("2.R"):
            memory = ("p2", "rank", "2.R1")
        elif "Following **file instructions**" in block or title.startswith("2.F"):
            memory = ("p2", "file", "2.F1")
        else:
            memory = selector.start_memory(board)
        claimed = re.findall(r"\*\*([KQRBN]?[a-h][1-8][+#]?)\*\*", block.split("[FEN", 1)[-1])
        # The title line was split off. Moves are in the remainder. Also catch the first paragraph.
        claimed = re.findall(r"\*\*([KQRBN]?[a-h][1-8])(?:[+#])?\*\*", block)
        claimed_uci = []
        bad_san = []
        for san in claimed:
            try:
                claimed_uci.append(board.parse_san(san).uci())
            except ValueError:
                bad_san.append(san)
        result = selector.decide(board, memory)
        options, notes, gap = unwrap(result)
        permitted = sorted({opt["move"] for opt in options})
        claimed_set = sorted(set(claimed_uci))
        if gap is not None or claimed_set != permitted or bad_san:
            issues.append(
                f"EXAMPLE {title}: memory {memory!r} claimed {claimed_set} bad {bad_san} "
                f"permitted {permitted} labels {[label(o) for o in options]} gap {gap} notes {notes}"
            )
        else:
            issues.append(
                f"OK example {title}: {claimed_set} as {[label(o) for o in options]}"
            )
        # Headings that say the king guards the rook.
        if "guards the rook" in title.lower():
            found = pieces_of(board)
            wk, rook, bk = found
            issues.append(
                f"EXAMPLE guard geometry {title}: king {sq_name(wk)} rook {sq_name(rook)} "
                f"adjacent {selector._next_to(wk, rook)}; black attacks rook {selector._next_to(bk, rook)}"
            )


def check_prose_positions(issues):
    specs = [
        ("1.1 both", "8/8/k7/8/2K5/8/8/3R4 w - - 0 1", None, {"d1b1", "d1d5"}),
        ("both cages", "8/k7/8/2R5/8/4K3/8/8 w - - 0 1", None, {"c5c6", "c5b5"}),
        ("guarded 1.1", "8/8/8/8/8/8/3k4/1K5R w - - 0 1", None, {"h1c1"}),
        ("guarded 2.R3", "8/k7/1R6/2K5/8/8/8/8 w - - 0 1", ("p2", "rank", "2.R1"), {"b6h6"}),
        ("phase0 back", "1R6/8/8/8/8/K7/8/k7 w - - 0 1", None, {"b8c8"}),
        ("2.R1 three", "8/k7/8/8/8/2R5/1K6/8 w - - 0 1", ("p2", "rank", "2.R1"), {"c3c6"}),
        ("2.R7 wait", "8/8/8/8/8/4k3/1R6/3K4 w - - 0 1", ("p2", "rank", "2.R1"), {"b2a2"}),
        ("prep start", "8/8/8/2R5/2K5/8/1k6/8 w - - 0 1", None, None),
        ("longest start", "8/8/8/8/8/1k6/8/K1R5 w - - 0 1", None, None),
        ("2.R3 example", "8/8/8/8/8/2k5/1R6/K7 w - - 0 1", ("p2", "rank", "2.R1"), {"b2h2"}),
        ("2.F3 example", "8/8/8/8/8/2k5/1R6/K7 w - - 0 1", ("p2", "file", "2.F1"), {"b2b8"}),
        ("2.R3/2.F3 start", "8/8/8/8/8/2k5/1R6/K7 w - - 0 1", None, None),
    ]
    for name, fen, memory, expected in specs:
        board = chess.Board(fen)
        mem = selector.start_memory(board) if memory is None else memory
        options, notes, gap = unwrap(selector.decide(board, mem))
        got = sorted({opt["move"] for opt in options})
        labels = [f"{opt['move']}/{label(opt)}" for opt in options]
        found = pieces_of(board)
        extra = ""
        if found:
            wk, rook, bk = found
            extra = (
                f" depths {selector._rank_depth(*found)}/{selector._file_depth(*found)}"
                f" king-rook adj {selector._next_to(wk, rook)} black-rook adj {selector._next_to(bk, rook)}"
            )
        if expected is not None and set(got) != expected:
            issues.append(f"PROSE {name}: expected {sorted(expected)} got {labels} gap {gap}{extra} notes {notes}")
        else:
            issues.append(f"OK prose {name}: {labels}{extra}")

    # Preparation line from the explanation, move by move.
    board = chess.Board("8/8/8/2R5/2K5/8/1k6/8 w - - 0 1")
    memory = selector.start_memory(board)
    line = ["c5c8", "b2c1", "c8h8", "c1d2", "h8h3"]
    for uci in line:
        if board.turn == chess.WHITE:
            options, notes, gap = unwrap(selector.decide(board, memory))
            hit = [opt for opt in options if opt["move"] == uci]
            issues.append(
                f"PREP {board.san(chess.Move.from_uci(uci)) if hit or uci in [o['move'] for o in options] else uci}: "
                f"memory {memory!r} hit {[label(o) for o in hit]} "
                f"all {[opt['move']+'/'+label(opt) for opt in options]} gap {gap}"
            )
            if not hit:
                break
            token = hit[0]["token"]
            board.push_uci(uci)
        else:
            if chess.Move.from_uci(uci) not in board.legal_moves:
                issues.append(f"PREP illegal black {uci}")
                break
            board.push_uci(uci)
            memory = selector.after_reply(board, token)

    # Does any legal move stalemate in the file-cage corner where phase zero is played?
    board = chess.Board("8/8/8/8/8/8/1R6/k1K5 w - - 0 1")
    stales = []
    mates = []
    for move in board.legal_moves:
        probe = board.copy()
        probe.push(move)
        if probe.is_stalemate():
            stales.append(move.uci())
        if probe.is_checkmate():
            mates.append(move.uci())
    issues.append(f"TRAP-RANK legal stalemates {stales}; legal mates {mates}")

    # Phase-zero entry positions: does step 2 ever offer two squares?
    corners = {
        "a1": (chess.A1, [chess.A3], [chess.C1]),
        "a8": (chess.A8, [chess.A6], [chess.C8]),
        "h1": (chess.H1, [chess.H3], [chess.F1]),
        "h8": (chess.H8, [chess.H6], [chess.F8]),
    }
    ties = []
    checked = 0
    for corner, (black, file_kings, rank_kings) in corners.items():
        for white in file_kings:
            for rank in range(8):
                rook = chess.square(1 if chess.square_file(black) == 0 else 6, rank)
                checked += report_phase0(corner, white, black, rook, ties)
        for white in rank_kings:
            for file in range(8):
                rook = chess.square(file, 1 if chess.square_rank(black) == 0 else 6)
                checked += report_phase0(corner, white, black, rook, ties)
    issues.append(f"PHASE0 entry positions checked {checked}; step-2 ties {ties}")


def report_phase0(corner, white, black, rook, ties):
    if len({white, black, rook}) < 3:
        return 0
    board = chess.Board(None)
    board.set_piece_at(white, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
    board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
    board.turn = chess.WHITE
    if not board.is_valid():
        return 0
    options, _notes, gap = unwrap(selector.decide(board, None))
    if gap is not None or not options:
        return 1
    if not any(opt["rule"] in ("0.1", "0.2") for opt in options):
        return 1
    for opt in options:
        if opt["rule"] not in ("0.1", "0.2") or opt.get("step") != 1:
            continue
        after = board.copy()
        after.push_uci(opt["move"])
        token = opt["token"]
        for reply in list(after.legal_moves):
            replied = after.copy()
            replied.push(reply)
            memory = selector.after_reply(replied, token)
            step2, _n, gap2 = unwrap(selector.decide(replied, memory))
            if gap2 is not None or len(step2) != 1:
                ties.append(
                    f"{corner} {board.fen()} {opt['move']} {reply.uci()} -> "
                    f"{[s['move'] for s in step2]} gap {gap2}"
                )
    return 1


def xy_square(x, y):
    file = int(round((float(x) - 39.5) / 45))
    rank_from_top = int(round((float(y) - 39.5) / 45))
    rank = 7 - rank_from_top
    if not (0 <= file <= 7 and 0 <= rank <= 7):
        return None
    return chess.square(file, rank)


def parse_svg(path):
    text = path.read_text()
    desc = re.search(r"<desc><pre>(.*?)</pre>", text, re.S)
    rows = []
    if desc:
        rows = [line.split() for line in desc.group(1).strip().splitlines()]
    body = text.split("</defs>", 1)[-1]
    pieces = []
    for match in re.finditer(
        r'href="#(white-king|white-rook|black-king)"[^>]*transform="translate\(([0-9.]+),\s*([0-9.]+)\)"',
        body,
    ):
        square = xy_square(float(match.group(2)) + 22.5, float(match.group(3)) + 22.5)
        pieces.append((match.group(1), square))
    arrow = None
    line = re.search(
        r'<line x1="([^"]+)" y1="([^"]+)" x2="([^"]+)" y2="([^"]+)"[^>]*class="arrow"',
        body,
    )
    poly = re.search(r'<polygon points="([^"]+)"[^>]*class="arrow"', body)
    if line and poly:
        source = xy_square(line.group(1), line.group(2))
        tip = poly.group(1).split()[0].split(",")
        dest = xy_square(tip[0], tip[1])
        if source is not None and dest is not None:
            arrow = chess.Move(source, dest).uci()
    reply = re.search(r'data-uci="([^"]+)"', body)
    ring = None
    circle = re.search(r'<circle[^>]*cx="([^"]+)"[^>]*cy="([^"]+)"', body)
    if circle:
        ring = xy_square(circle.group(1), circle.group(2))
    shaded = set()
    orange = set()
    for match in re.finditer(r'<rect x="([^"]+)" y="([^"]+)"[^>]*fill="(#[0-9a-fA-F]+)"', body):
        color = match.group(3).lower()
        if color not in ("#e3eeeb", "#c0d7d2", "#efc6ae"):
            continue
        square = xy_square(float(match.group(1)) + 22.5, float(match.group(2)) + 22.5)
        if square is None:
            continue
        if color == "#efc6ae":
            orange.add(square)
        else:
            shaded.add(square)
    return {
        "rows": rows,
        "pieces": pieces,
        "arrow": arrow,
        "reply": reply.group(1) if reply else None,
        "ring": ring,
        "shaded": shaded,
        "orange": orange,
    }


def board_pieces(board):
    found = []
    for square, piece in board.piece_map().items():
        if piece.piece_type == chess.KING and piece.color == chess.WHITE:
            found.append(("white-king", square))
        elif piece.piece_type == chess.ROOK and piece.color == chess.WHITE:
            found.append(("white-rook", square))
        elif piece.piece_type == chess.KING and piece.color == chess.BLACK:
            found.append(("black-king", square))
    return sorted(found)


def ascii_pieces(rows):
    found = []
    if len(rows) != 8:
        return None
    for rank_from_top, row in enumerate(rows):
        if len(row) != 8:
            return None
        for file, cell in enumerate(row):
            square = chess.square(file, 7 - rank_from_top)
            if cell == "K":
                found.append(("white-king", square))
            elif cell == "R":
                found.append(("white-rook", square))
            elif cell == "k":
                found.append(("black-king", square))
            elif cell != ".":
                return None
    return sorted(found)


def check_diagrams(records, issues):
    by_file = {}
    for rec in records:
        by_file.setdefault(rec["file"], []).append(rec)
    name_to_pgn = {
        "trap": "krk-half-illustrated-trap.pgn",
        "phase-zero-file": "krk-half-illustrated-phase-zero-file.pgn",
        "complete-rank": "krk-half-illustrated-complete-rank.pgn",
        "complete-file": "krk-half-illustrated-complete-file.pgn",
        "corner": "krk-half-illustrated-corner.pgn",
        "longest": "krk-half-illustrated-longest.pgn",
    }
    for path in sorted(IMAGES.glob("*.svg")):
        parsed = parse_svg(path)
        ascii_found = ascii_pieces(parsed["rows"])
        if ascii_found is None:
            issues.append(f"SVG {path.name}: desc board is not 8x8")
        elif ascii_found != sorted(parsed["pieces"]):
            issues.append(
                f"SVG {path.name}: desc {ascii_found} != pieces {sorted(parsed['pieces'])}"
            )
        stem = path.stem
        if stem.startswith("overview-"):
            check_overview(stem, parsed, by_file.get("krk-half-illustrated-complete-rank.pgn", []), issues)
            continue
        kind = None
        for key in name_to_pgn:
            marker = f"krk-half-illustrated-{key}"
            if stem.startswith(marker):
                kind = key
                rest = stem[len(marker):]
                break
        if kind is None:
            issues.append(f"SVG {path.name}: no game mapping")
            continue
        game_records = by_file.get(name_to_pgn[kind], [])
        variation = "variation" in rest
        number_match = re.search(r"(\d+)$", rest)
        number = int(number_match.group(1)) if number_match else None
        pool = [
            rec for rec in game_records
            if rec["fullmove"] == number and (("B" in rec["branch"]) == variation or (variation and rec["branch"] != "main"))
        ]
        if variation:
            pool = [rec for rec in game_records if rec["fullmove"] == number and rec["branch"] != "main"]
        else:
            pool = [rec for rec in game_records if rec["fullmove"] == number and rec["branch"] == "main"]
        if len(pool) != 1:
            issues.append(f"SVG {path.name}: matched {len(pool)} records")
            continue
        rec = pool[0]
        diagram_pieces = sorted(parsed["pieces"])
        before = board_pieces(rec["before"])
        after = board_pieces(rec["after"])
        if rec["terminal"]:
            expect = after
            moment = "after mate"
            shade_board = rec["after"]
        else:
            expect = before
            moment = "before move"
            shade_board = rec["before"]
        if diagram_pieces != expect:
            issues.append(
                f"SVG {path.name}: pieces {diagram_pieces} != {moment} {expect}"
            )
        if rec["terminal"]:
            if parsed["arrow"] or parsed["reply"]:
                issues.append(f"SVG {path.name}: mating diagram has arrow {parsed['arrow']} reply {parsed['reply']}")
        else:
            if parsed["arrow"] != rec["uci"]:
                issues.append(f"SVG {path.name}: arrow {parsed['arrow']} != move {rec['uci']}")
            replies = []
            # The blue arrow is the main continuation stored as the first black variation.
            # Recover it from the next record on the same branch when present.
            if parsed["reply"] is None:
                issues.append(f"SVG {path.name}: missing black reply arrow")
            else:
                probe = rec["after"].copy()
                try:
                    expected_reply = chess.Move.from_uci(parsed["reply"])
                except ValueError:
                    expected_reply = None
                if expected_reply not in probe.legal_moves:
                    issues.append(f"SVG {path.name}: reply {parsed['reply']} is illegal")
                else:
                    # The game's black reply on this branch is the next record's predecessor.
                    next_recs = [
                        other for other in game_records
                        if other["branch"] == rec["branch"] and other["fullmove"] == rec["fullmove"] + 1
                    ]
                    if next_recs:
                        played = None
                        # Reconstruct the black move by diffing after-white and next-before.
                        played = move_between(rec["after"], next_recs[0]["before"])
                        if played != parsed["reply"]:
                            issues.append(
                                f"SVG {path.name}: reply arrow {parsed['reply']} != game reply {played}"
                            )
                    elif variation and number == rec["fullmove"]:
                        # Variation mating is terminal on the next move; this move should have a reply
                        # if it is not itself terminal. next record may share a longer branch name.
                        next_recs = [
                            other for other in game_records
                            if other["branch"].startswith(rec["branch"]) and other["fullmove"] == rec["fullmove"] + 1
                        ]
                        if next_recs:
                            played = move_between(rec["after"], next_recs[0]["before"])
                            if played != parsed["reply"]:
                                issues.append(
                                    f"SVG {path.name}: reply arrow {parsed['reply']} != game reply {played}"
                                )
                        else:
                            issues.append(f"SVG {path.name}: no next white move to check reply {parsed['reply']}")
        check_shade_and_ring(path.name, parsed, shade_board, rec, issues)
    # Diagrams that exist for games without a picture are reported by absence, not as errors.


def move_between(before, after):
    for move in before.legal_moves:
        probe = before.copy()
        probe.push(move)
        if probe.piece_map() == after.piece_map():
            return move.uci()
    return None


def check_shade_and_ring(name, parsed, board, rec, issues):
    cage = cage_squares(board)
    marked = set(parsed["shaded"]) | set(parsed["orange"])
    if cage:
        if marked != cage:
            issues.append(
                f"SVG {name}: shaded {len(marked)} squares != cage {len(cage)} "
                f"missing {sorted(chess.square_name(s) for s in cage - marked)[:8]} "
                f"extra {sorted(chess.square_name(s) for s in marked - cage)[:8]}"
            )
        if parsed["orange"]:
            issues.append(
                f"SVG {name}: orange square while a cage exists "
                f"{[chess.square_name(s) for s in parsed['orange']]}"
            )
    elif rec.get("terminal"):
        line = mating_line(board)
        bk = board.king(chess.BLACK)
        if marked == line and parsed["orange"] == {bk}:
            issues.append(f"OK SVG {name}: full mating line, black king orange")
        elif marked == {bk} and parsed["orange"] == {bk}:
            issues.append(
                f"SVG {name}: mating diagram marks only {sq_name(bk)}, not the line "
                f"{sorted(chess.square_name(s) for s in line)}"
            )
        else:
            issues.append(
                f"SVG {name}: mating marks {sorted(chess.square_name(s) for s in marked)} "
                f"line {sorted(chess.square_name(s) for s in line)}"
            )
    elif marked:
        issues.append(f"SVG {name}: shading without a cage")
    direction = direction_of(rec["printed"] or "", rec["memory"])
    square = approach(board, direction) if direction else None
    rule = rec["printed"] or ""
    expects_ring = square is not None and (
        rule.startswith("2.R6") or rule.startswith("2.R7") or rule.startswith("2.F6") or rule.startswith("2.F7")
    )
    if parsed["ring"] is not None:
        if sq_name(parsed["ring"]) != sq_name(square):
            issues.append(
                f"SVG {name}: ring {sq_name(parsed['ring'])} != approach {sq_name(square)} ({direction})"
            )
    elif expects_ring:
        issues.append(f"SVG {name}: no ring but approach is {sq_name(square)} on {rule}")


def check_overview(stem, parsed, records, issues):
    diagram = sorted(parsed["pieces"])
    hits = []
    for rec in records:
        if board_pieces(rec["before"]) == diagram:
            hits.append(f"before {rec['fullmove']}.{rec['san']} {rec['branch']}")
        if board_pieces(rec["after"]) == diagram:
            hits.append(f"after {rec['fullmove']}.{rec['san']} {rec['branch']}")
    issues.append(f"OVERVIEW {stem}: matches {hits}")
    if parsed["arrow"] or parsed["reply"]:
        issues.append(f"OVERVIEW {stem}: unexpected arrow {parsed['arrow']} reply {parsed['reply']}")
    # Shade against the matched before-position when unique.
    befores = [rec for rec in records if board_pieces(rec["before"]) == diagram]
    if len(befores) == 1:
        fake = dict(befores[0])
        fake["printed"] = ""
        check_shade_and_ring(stem, parsed, befores[0]["before"], fake, issues)
    elif len(befores) == 0:
        afters = [rec for rec in records if board_pieces(rec["after"]) == diagram and rec["terminal"]]
        if len(afters) == 1:
            fake = dict(afters[0])
            fake["printed"] = ""
            check_shade_and_ring(stem, parsed, afters[0]["after"], fake, issues)


def compare_embedded_longest(issues):
    companion = (WRITTEN / "companion" / "companion.md").read_text()
    match = re.search(r"```pgn\n(.*?)```", companion, re.S)
    if not match:
        issues.append("companion.md has no embedded PGN")
        return
    embedded = chess.pgn.read_game(io.StringIO(match.group(1)))
    file_game = chess.pgn.read_game(io.StringIO((GAMES / "krk-half-illustrated-longest.pgn").read_text()))
    emb_moves = [node.san() for node in embedded.mainline()]
    file_moves = [node.san() for node in file_game.mainline()]
    if emb_moves != file_moves:
        issues.append(f"embedded longest moves differ from longest.pgn: {emb_moves} vs {file_moves}")
    else:
        issues.append(f"OK embedded longest PGN matches longest.pgn ({len(emb_moves)} plies)")
    if embedded.headers.get("FEN") != file_game.headers.get("FEN"):
        issues.append("embedded longest FEN differs from longest.pgn")


def main():
    if not GAMES.is_dir():
        import zipfile
        with zipfile.ZipFile(ROOT / "04-written-material.zip") as archive:
            archive.extractall(WRITTEN)
    lines = []
    all_records = []
    for path, game, _text in load_games():
        issues, records, _headers = replay_game(path, game)
        all_records.extend(records)
        fails = [item for item in issues if not item.startswith("INFO ") and not item.startswith("OK ")]
        infos = [item for item in issues if item.startswith("INFO ")]
        lines.append(f"GAME {path.name}: white-nodes {len(records)} fails {len(fails)}")
        lines.extend(fails)
        lines.extend(infos)
    lines.append("--- listed moves ---")
    listed = []
    check_listed_moves(all_records, listed)
    lines.extend(listed)
    lines.append("--- examples and prose ---")
    extra = []
    check_examples(extra)
    check_prose_positions(extra)
    compare_embedded_longest(extra)
    lines.extend(extra)
    lines.append("--- diagrams ---")
    diagrams = []
    check_diagrams(all_records, diagrams)
    lines.extend(diagrams)
    lines.append(f"TOTAL issue-lines {sum(1 for line in lines if not line.startswith(('GAME', 'OK', 'INFO', '---', 'TOTAL', 'OVERVIEW', 'PHASE0', 'TRAP')))}")
    OUT.write_text("\n".join(lines) + "\n")
    print(OUT.read_text())


if __name__ == "__main__":
    main()
