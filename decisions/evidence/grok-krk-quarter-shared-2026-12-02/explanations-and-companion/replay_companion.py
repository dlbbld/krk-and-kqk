"""Replay the illustrated companion against the frozen selector.

Run from this folder:

    python3 replay_companion.py

The written material is read from /tmp/krk-written if present, otherwise from
a zip extraction beside this file. The script does not search every legal start.
"""

import os
import re
import zipfile
from pathlib import Path

import chess
import chess.pgn

import selector

ROOT = Path(__file__).resolve().parent
MATERIAL = Path("/tmp/krk-written")
if not (MATERIAL / "companion" / "games").is_dir():
    MATERIAL = ROOT / "written-material"
    if not (MATERIAL / "companion" / "games").is_dir():
        zip_path = ROOT / "04-written-material.zip"
        MATERIAL = Path("/tmp/krk-written")
        with zipfile.ZipFile(zip_path) as archive:
            archive.extractall(MATERIAL)

GAMES = MATERIAL / "companion" / "games"
IMAGES = MATERIAL / "companion" / "images"

SHADE = {"#c0d7d2", "#e3eeeb"}
MATE_TINT = "#efc6ae"
GREEN = "#256d68"
RED = "#be6b76"


def opts(board, memory):
    result = selector.decide(board, memory)
    if isinstance(result, dict) and "gap" in result:
        return None, result
    if isinstance(result, dict):
        return result["options"], result.get("notes") or []
    return result, []


def parse_rule(text):
    match = re.fullmatch(r"(.+?)\((\d+)\)", text.strip())
    if match:
        return match.group(1), int(match.group(2))
    return text.strip(), None


def rule_tag(comment):
    found = re.search(r"\[%rule\s+([^\]]+)\]", comment or "")
    phase = re.search(r"\[%phase\s+(\d+)\]", comment or "")
    if not found:
        return None, None, None
    rule, step = parse_rule(found.group(1))
    return rule, step, int(phase.group(1)) if phase else None


def xy_to_square(x, y):
    file = int(round((x - 39.5) / 45))
    rank_from_top = int(round((y - 39.5) / 45))
    rank = 7 - rank_from_top
    if not (0 <= file <= 7 and 0 <= rank <= 7):
        return None
    return chess.square(file, rank)


def rect_to_square(x, y):
    return xy_to_square(x + 22.5, y + 22.5)


def cage_squares(board, valid_only=True):
    cage = selector.quarter_cage(board, valid_only=valid_only)
    if cage is None:
        return None, set()
    squares = {square for square in chess.SQUARES if cage.contains(square)}
    return cage, squares


def piece_map_from_desc(text):
    pre = re.search(r"<pre>(.*?)</pre>", text, re.S)
    if not pre:
        return None
    rows = [line.strip() for line in pre.group(1).strip().splitlines() if line.strip()]
    pieces = {}
    for rank_index, row in enumerate(rows):
        cells = row.split()
        if len(cells) != 8:
            return None
        rank = 7 - rank_index
        for file, cell in enumerate(cells):
            if cell != ".":
                pieces[chess.square(file, rank)] = cell
    return pieces


def board_pieces(board):
    pieces = {}
    for square, piece in board.piece_map().items():
        if piece.piece_type == chess.KING and piece.color == chess.WHITE:
            pieces[square] = "K"
        elif piece.piece_type == chess.ROOK and piece.color == chess.WHITE:
            pieces[square] = "R"
        elif piece.piece_type == chess.KING and piece.color == chess.BLACK:
            pieces[square] = "k"
        else:
            pieces[square] = piece.symbol()
    return pieces


def svg_facts(path):
    text = path.read_text()
    pieces = piece_map_from_desc(text)
    shaded = set()
    mate_squares = set()
    for match in re.finditer(r'<rect x="([\d.]+)" y="([\d.]+)"[^>]*fill="(#[0-9a-fA-F]+)"', text):
        square = rect_to_square(float(match.group(1)), float(match.group(2)))
        if square is None:
            continue
        fill = match.group(3).lower()
        if fill in SHADE:
            shaded.add(square)
        if fill == MATE_TINT:
            mate_squares.add(square)
    rings = []
    for match in re.finditer(
        r'<circle cx="([\d.]+)" cy="([\d.]+)"[^>]*stroke="(#[0-9a-fA-F]+)"', text
    ):
        square = xy_to_square(float(match.group(1)), float(match.group(2)))
        rings.append((match.group(3).lower(), square))
    white_move = None
    arrow = re.search(
        r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" stroke="#bc6525"',
        text,
    )
    tip = re.search(r'<polygon points="([\d.]+),([\d.]+) [^"]*" fill="#bc6525"', text)
    if arrow and tip:
        origin = xy_to_square(float(arrow.group(1)), float(arrow.group(2)))
        dest = xy_to_square(float(tip.group(1)), float(tip.group(2)))
        if origin is not None and dest is not None:
            white_move = chess.Move(origin, dest).uci()
    black = re.search(r'data-uci="([a-h][1-8][a-h][1-8])"', text)
    return {
        "pieces": pieces,
        "shaded": shaded,
        "mate_squares": mate_squares,
        "rings": rings,
        "white_move": white_move,
        "black_reply": black.group(1) if black else None,
        "has_orange_arrow": arrow is not None,
    }


def replay_game(path, problems):
    with path.open() as handle:
        game = chess.pgn.read_game(handle)
    starts = []

    def walk(node, board, memory):
        if not node.variations:
            if not board.is_checkmate():
                problems.append(f"{path.name}: end is not checkmate at {board.fen()}")
            elif game.headers.get("Result") not in (None, "1-0"):
                problems.append(f"{path.name}: result header {game.headers.get('Result')}")
            return
        for child in node.variations:
            move = child.move
            comment = child.comment or ""
            if board.turn != chess.WHITE:
                problems.append(f"{path.name}: expected White to move at {board.fen()}")
                continue
            options, _notes = opts(board, memory)
            uci = move.uci()
            rule, step, phase = rule_tag(comment)
            if options is None:
                problems.append(f"{path.name}: gap before {uci} at {board.fen()} memory {memory}")
                continue
            matched = [
                item
                for item in options
                if item["move"] == uci and item["rule"] == rule and item.get("step") == step
            ]
            if rule is None:
                problems.append(f"{path.name}: {uci} has no %rule")
            elif not matched:
                have = [(item["move"], item["rule"], item.get("step")) for item in options]
                problems.append(
                    f"{path.name}: {uci} labelled {rule} step {step}; selector has {have}"
                )
            if uci not in {item["move"] for item in options}:
                continue
            if phase is not None and not str(rule).startswith(str(phase)):
                problems.append(f"{path.name}: phase {phase} does not match rule {rule}")
            token = next(item["token"] for item in options if item["move"] == uci)
            starts.append((path.name, uci, rule, step, len(options), comment))
            branch = board.copy()
            branch.push(move)
            if not child.variations:
                if not branch.is_checkmate():
                    problems.append(f"{path.name}: {uci} does not mate at {branch.fen()}")
                continue
            for reply_node in child.variations:
                reply = reply_node.move
                if reply not in branch.legal_moves:
                    problems.append(f"{path.name}: illegal black {reply.uci()} after {uci}")
                    continue
                after = branch.copy()
                after.push(reply)
                walk(reply_node, after, selector.after_reply(after, token))

    board = game.board()
    walk(game, board, selector.start_memory(board))
    header_count = game.headers.get("WhiteMoveCount")
    main_white = sum(1 for _ in game.mainline_moves()) 
    # mainline_moves includes both colors
    white_plies = (main_white + 1) // 2 if False else sum(
        1 for node in game.mainline() if node.move and node.board().turn == chess.BLACK
    )
    # After a white move, turn is black. Count those nodes.
    if header_count and int(header_count) != white_plies:
        problems.append(
            f"{path.name}: WhiteMoveCount {header_count} but main line has {white_plies} white moves"
        )
    return starts


def mainline_positions(path):
    """White-to-move positions before each mainline white move, plus the final board."""
    with path.open() as handle:
        game = chess.pgn.read_game(handle)
    board = game.board()
    memory = selector.start_memory(board)
    positions = []
    node = game
    while node.variations:
        child = node.variations[0]
        move = child.move
        if board.turn == chess.WHITE:
            positions.append((board.copy(), memory, move.uci(), child.comment or ""))
            options, _notes = opts(board, memory)
            token = next(item["token"] for item in options if item["move"] == move.uci())
            board.push(move)
            if not child.variations:
                positions.append((board.copy(), memory, None, "AFTER"))
                break
            reply = child.variations[0]
            if reply.move not in board.legal_moves:
                break
            board.push(reply.move)
            memory = selector.after_reply(board, token)
            node = reply
        else:
            break
    return positions


def check_diagram(name, expected_board, expected_white, expected_black, problems):
    path = IMAGES / name
    if not path.exists():
        problems.append(f"missing diagram {name}")
        return
    facts = svg_facts(path)
    if facts["pieces"] != board_pieces(expected_board):
        problems.append(
            f"{name}: diagram pieces {facts['pieces']} != position {expected_board.fen()}"
        )
    if expected_white is None:
        if facts["has_orange_arrow"]:
            problems.append(f"{name}: mating diagram still has an orange arrow {facts['white_move']}")
        black_square = expected_board.king(chess.BLACK)
        if facts["mate_squares"] != {black_square}:
            problems.append(
                f"{name}: mate tint {sorted(chess.square_name(s) for s in facts['mate_squares'])} "
                f"!= {chess.square_name(black_square)}"
            )
    else:
        if facts["white_move"] != expected_white:
            problems.append(f"{name}: orange arrow {facts['white_move']} != {expected_white}")
        if expected_black and facts["black_reply"] != expected_black:
            problems.append(f"{name}: blue arrow {facts['black_reply']} != {expected_black}")
    # Pale shading marks the current quarter cage, including an invalid 2×2.
    _cage, squares = cage_squares(expected_board, valid_only=False)
    if facts["shaded"] != squares:
        problems.append(
            f"{name}: shaded {[chess.square_name(s) for s in sorted(facts['shaded'])]} "
            f"!= cage {[chess.square_name(s) for s in sorted(squares)]}"
        )
    cage, _valid_squares = cage_squares(expected_board, valid_only=True)
    if cage is not None and selector._is_oneline_position(expected_board):
        locks = selector._locks_from_cage(cage)
        red = {square for color, square in facts["rings"] if color == RED}
        if locks and red and red != {locks[0], locks[1]}:
            problems.append(
                f"{name}: red rings {[chess.square_name(s) for s in sorted(red)]} "
                f"!= locks {selector._name(locks[0])} {selector._name(locks[1])}"
            )
    targets = set()
    current = selector.quarter_cage(expected_board, valid_only=True)
    if current is not None:
        targets = set(selector._shrink_targets(current, selector._rook(expected_board)))
    green = [square for color, square in facts["rings"] if color == GREEN]
    for square in green:
        if square not in targets:
            problems.append(
                f"{name}: green ring {chess.square_name(square)} is not a shrink target "
                f"{[chess.square_name(s) for s in targets]}"
            )


def check_numbered_game(stem, pgn_name, problems, mate_last=True):
    positions = mainline_positions(GAMES / pgn_name)
    before = [item for item in positions if item[2] is not None]
    shown = before[:-1] if mate_last else before
    for index, (board, _memory, uci, _comment) in enumerate(shown, start=1):
        name = f"{stem}-{index:02d}.svg"
        check_diagram(name, board, uci, black_of(pgn_name, index), problems)
    if mate_last:
        final = positions[-1][0]
        check_diagram(f"{stem}-{len(before):02d}.svg", final, None, None, problems)


def black_of(pgn_name, white_index):
    with (GAMES / pgn_name).open() as handle:
        game = chess.pgn.read_game(handle)
    node = game
    seen = 0
    while node.variations:
        child = node.variations[0]
        if child.board().turn == chess.BLACK:
            seen += 1
            if seen == white_index:
                if child.variations:
                    return child.variations[0].move.uci()
                return None
        node = child
    return None


def place(white_king, rook, black_king):
    board = chess.Board(None)
    board.set_piece_at(chess.parse_square(white_king), chess.Piece.from_symbol("K"))
    board.set_piece_at(chess.parse_square(rook), chess.Piece.from_symbol("R"))
    board.set_piece_at(chess.parse_square(black_king), chess.Piece.from_symbol("k"))
    board.turn = chess.WHITE
    return board


def explain(problems):
    cases = []

    def play(white_king, rook, black_king):
        board = place(white_king, rook, black_king)
        memory = selector.start_memory(board)
        options, notes = opts(board, memory)
        return board, memory, options, notes

    # Explanations: 1.4 then corner, and the stalemate connect.
    board, memory, options, _notes = play("c1", "e3", "a2")
    cases.append(("phase1 start", board.fen(), board.is_valid(), [(o["move"], o["rule"]) for o in options]))
    token = next(o["token"] for o in options if o["move"] == "e3e2")
    board.push_uci("e3e2")
    board.push_uci("a2a1")
    memory = selector.after_reply(board, token)
    options, _notes = opts(board, memory)
    cases.append(("after Re2 Ka1", board.fen(), [(o["move"], o["rule"], o.get("step")) for o in options]))
    stale = board.copy()
    stale.push_uci("e2b2")
    cases.append(("Rb2 stalemate", stale.is_stalemate(), stale.fen()))

    board, memory, options, _notes = play("c1", "d1", "a2")
    cases.append(("2.3 start", board.is_valid(), [(o["move"], o["rule"]) for o in options]))
    token = next(o["token"] for o in options if o["move"] == "d1d2")
    board.push_uci("d1d2")
    board.push_uci("a2a1")
    memory = selector.after_reply(board, token)
    options, _notes = opts(board, memory)
    cases.append(("after Rd2 Ka1", [(o["move"], o["rule"], o.get("step")) for o in options]))

    for label, squares in (
        ("3.4 e5", ("e5", "d4", "e3")),
        ("3.4 d5", ("d5", "d4", "e3")),
        ("4.R3", ("c3", "d2", "c1")),
        ("5.R1", ("b3", "c2", "a1")),
        ("5.R2", ("b3", "c2", "b1")),
        ("3.1 two squares", ("b1", "a2", "d3")),
        ("4.R1 pass b2", ("b3", "a2", "d1")),
        ("connect target", ("c2", "e3", "a1")),
        ("phase4 from a1", ("d1", "c2", "a1")),
    ):
        _b, _m, options, _n = play(*squares)
        cage, cage_set = cage_squares(_b)
        cases.append(
            (
                label,
                _b.is_valid(),
                None if cage is None else (cage.width, cage.height, cage.size),
                [(o["move"], o["rule"], o.get("step")) for o in options],
            )
        )

    return cases


def extra(problems):
    print("--- extra ---")
    board, _memory, options, _notes = place("c2", "d2", "a1"), None, None, None
    board = place("c2", "d2", "a1")
    options, _notes = opts(board, selector.start_memory(board))
    print("b3 options", [(o["move"], o["rule"]) for o in options])

    board = place("a1", "c2", "d1")
    print("a1/c2 vs d1 valid", board.is_valid(), board.fen())
    options, _notes = opts(board, selector.start_memory(board))
    print("a1/c2 options", [(o["move"], o["rule"], o.get("step")) for o in options])

    # 3.1 guarded squares and their cage sizes, including moves the selector does not return.
    for label, squares in (
        ("shrink compare", ("b1", "a2", "d3")),
        ("rank shrink compare", ("b3", "a2", "d1")),
    ):
        board = place(*squares)
        rook = selector._rook(board)
        king = selector._king_white(board)
        current = selector.quarter_cage(board)
        print(label, "current", None if current is None else current.size, "corner", None if current is None else current.corner)
        for move in board.legal_moves:
            if move.from_square != rook:
                continue
            if selector._dist(move.to_square, king) != 1:
                continue
            after = board.copy()
            after.push(move)
            cage = selector.quarter_cage(after)
            print(
                " ",
                move.uci(),
                "guarded",
                None if cage is None else (cage.size, cage.corner),
            )

    # Companion continuation: Re2+ Ka1 then the stated mate.
    board = place("c1", "e3", "a2")
    memory = selector.start_memory(board)
    pairs = [("e3e2", "a2a1"), ("e2e3", "a1a2"), ("e3f3", "a2a1"), ("f3a3", None)]
    print("re2 explicit")
    for white, black in pairs:
        options, _notes = opts(board, memory)
        hit = next(o for o in options if o["move"] == white)
        print(" ", white, hit["rule"], hit.get("step"))
        board.push_uci(white)
        if black is None:
            print("  mate", board.is_checkmate())
            break
        board.push_uci(black)
        memory = selector.after_reply(board, hit["token"])

    board = place("c2", "e3", "a1")
    memory = selector.start_memory(board)
    options, _notes = opts(board, memory)
    print("connect target", [(o["move"], o["rule"]) for o in options])
    hit = next(o for o in options if o["move"] == "e3b3")
    board.push_uci("e3b3")
    print(" after Rb3 cage", end=" ")
    cage = selector.quarter_cage(board)
    print(None if cage is None else (cage.size, cage.one_line(), cage.corner))
    locks = selector._locks_from_cage(cage) if cage else None
    print(" locks", None if not locks else (selector._name(locks[0]), selector._name(locks[1]), locks[2]))
    print(" king on lock", selector._name(selector._king_white(board)), "rook", selector._name(selector._rook(board)))
    board.push_uci("a1a2")
    memory = selector.after_reply(board, hit["token"])
    options, _notes = opts(board, memory)
    print(" after Ka2", memory, [(o["move"], o["rule"], o.get("step")) for o in options])

    print("overviews")
    for name in ("overview-1.svg", "overview-2.svg", "overview-3.svg"):
        facts = svg_facts(IMAGES / name)
        print(name, "pieces", {chess.square_name(s): p for s, p in facts["pieces"].items()}, "shaded", len(facts["shaded"]), "arrows", facts["white_move"], facts["black_reply"])

    # Comment phrases.
    print("comment flags")
    for path in sorted(GAMES.glob("*.pgn")):
        text = path.read_text()
        for needle in ("also", "only", "phase three", "phase four", "stalemate", "smallest", "24", "20", "15", "35"):
            if needle in text:
                pass
        for match in re.finditer(r"\{[^}]*\}", text):
            comment = match.group(0)
            if any(word in comment for word in ("also", "only", "phase three", "Skip", "skipped", "smallest")):
                print(path.name, comment[:240].replace("\n", " "))


def _names(squares):
    return sorted(chess.square_name(square) for square in squares)


def _cage_text(board):
    cage = selector.quarter_cage(board, valid_only=False)
    if cage is None:
        return "none"
    kind = "invalid" if cage.width == 2 and cage.height == 2 else "valid"
    cf, cr = cage.corner
    return (
        f"{kind} {cage.width}x{cage.height}={cage.size} corner "
        f"{chess.square_name(chess.square(cf, cr))} line {cage.one_line()}"
    )


def _bullet(board, rule):
    if rule not in ("4.R4", "4.F4"):
        return ""
    cage = selector.quarter_cage(board, valid_only=True)
    if cage is None:
        return " bullet=no-cage"
    locks = selector._locks_from_cage(cage)
    if not locks:
        return " bullet=no-locks"
    king = selector._king_white(board)
    rook = selector._rook(board)
    king_lock = locks[1]
    kf, kr = chess.square_file(king), chess.square_rank(king)
    lf, lr = chess.square_file(king_lock), chess.square_rank(king_lock)
    rf, rr = chess.square_file(rook), chess.square_rank(rook)
    if rule == "4.R4":
        if kr == lr:
            return f" bullet=1 towards dist {abs(kf - lf)}"
        if kr == rr:
            return " bullet=2 diagonal"
        return f" bullet=3 onto dist {abs(kr - rr)}"
    if kf == lf:
        return f" bullet=1 towards dist {abs(kr - lr)}"
    if kf == rf:
        return " bullet=2 diagonal"
    return f" bullet=3 onto dist {abs(kf - rf)}"


def _san_tokens(sentence):
    return re.findall(
        r"\b([KQRBN]?[a-h]?[1-8]?x?[a-h][1-8](?:=[QRBN])?[+#]?)\b",
        sentence,
    )


def audit():
    print("--- audit ---")
    disconnects = []
    phase_runs = []
    bullets = []
    also_bad = []
    only_bad = []
    shrink_bad = []
    travel = []
    rule_seen = {}
    twothree = []
    next_phase_notes = []
    multi = []
    sizes = []
    only_lines = []
    manoeuvre_size = {}

    def walk(path, node, board, memory, ply):
        if not node.variations:
            return
        for child in node.variations:
            options, _notes = opts(board, memory)
            uci = child.move.uci()
            rule, step, _phase = rule_tag(child.comment or "")
            rule_seen.setdefault(rule, 0)
            rule_seen[rule] += 1
            before_conn = selector._connected(board)
            before_cage = selector.quarter_cage(board, valid_only=True)
            before_size = None if before_cage is None else before_cage.size
            rook = selector._rook(board)
            move = child.move
            if rule == "3.1" and move.from_square == rook:
                dist = max(
                    abs(chess.square_file(move.from_square) - chess.square_file(move.to_square)),
                    abs(chess.square_rank(move.from_square) - chess.square_rank(move.to_square)),
                )
                # Rook travel is orthogonal, so the larger component is the distance.
                dist = abs(chess.square_file(move.from_square) - chess.square_file(move.to_square))
                dist += abs(chess.square_rank(move.from_square) - chess.square_rank(move.to_square))
                if dist > 2:
                    travel.append(f"{path.name} {uci} travels {dist}")
            bullet = _bullet(board, rule)
            if bullet:
                bullets.append(f"{path.name} ply {ply} {uci} {rule}{bullet}")
            option_ucis = [item["move"] for item in options]
            if len(option_ucis) > 1:
                multi.append(f"{path.name} ply {ply} {uci} {rule} {option_ucis}")
            if path.name in {
                "krk-quarter-illustrated-complete-rank.pgn",
                "krk-quarter-illustrated-complete-file.pgn",
                "krk-quarter-illustrated-b4.pgn",
                "krk-quarter-illustrated-b3.pgn",
                "krk-quarter-illustrated-rank.pgn",
                "krk-quarter-illustrated-file.pgn",
                "krk-quarter-illustrated-longest.pgn",
            }:
                sizes.append(
                    f"{path.name} ply {ply} {uci} {rule} cage {_cage_text(board)} "
                    f"targets {_names(selector._shrink_targets(before_cage, rook)) if before_cage else []}"
                )

            comment = re.sub(r"\s+", " ", child.comment or "")
            for sentence in re.split(r"(?<=[.]) ", comment):
                if "also" in sentence or "permitted" in sentence:
                    for token in _san_tokens(sentence):
                        try:
                            parsed = board.parse_san(token)
                        except ValueError:
                            continue
                        if parsed.uci() not in option_ucis and parsed.uci() != uci:
                            also_bad.append(
                                f"{path.name} {uci}: {token} not permitted; options {option_ucis}; {sentence[:180]}"
                            )
            after = board.copy()
            after.push(move)
            after_conn = selector._connected(after)
            if before_conn and not after_conn:
                kind = "mate" if after.is_checkmate() else rule
                disconnects.append(
                    f"{path.name} ply {ply} {uci} {rule} step {step} disconnect ({kind})"
                )
            if not child.variations:
                continue
            for reply_node in child.variations:
                reply = reply_node.move
                legal = list(after.legal_moves)
                legal_ucis = sorted(item.uci() for item in legal)
                if "only" in comment:
                    only_lines.append(f"{path.name} {uci} legal {legal_ucis} | {comment[:200]}")
                nxt = after.copy()
                nxt.push(reply)
                if after_conn and not selector._connected(nxt) and not nxt.is_checkmate():
                    disconnects.append(
                        f"{path.name} after {uci} {reply.uci()} black disconnect, white was {rule}"
                    )
                token = next(item["token"] for item in options if item["move"] == uci)
                nxt_mem = selector.after_reply(nxt, token)
                nxt_opts, _n = opts(nxt, nxt_mem)
                nxt_rules = sorted({item["rule"] for item in nxt_opts}) if nxt_opts else ["GAP"]
                low = comment.lower()
                if "phase three" in low or "phase four" in low or "skip phase" in low:
                    next_phase_notes.append(
                        f"{path.name} {uci} {rule} -> {reply.uci()} next {nxt_rules} | {comment[:220]}"
                    )
                if rule == "3.2" and step == 1 and before_size is not None:
                    manoeuvre_size[id(reply_node)] = before_size
                if rule == "3.2" and step == 2:
                    restored = selector.quarter_cage(after, valid_only=True)
                    previous = manoeuvre_size.get(id(node))
                    if previous is not None and (restored is None or restored.size >= previous):
                        shrink_bad.append(
                            f"{path.name} {uci} cage {previous} -> "
                            f"{None if restored is None else restored.size}"
                        )
                walk(path, reply_node, nxt, nxt_mem, ply + 1)
            if rule == "2.3":
                twothree.append(path.name)

    for path in sorted(GAMES.glob("*.pgn")):
        with path.open() as handle:
            game = chess.pgn.read_game(handle)
        phases = []
        node = game
        board = game.board()
        memory = selector.start_memory(board)
        while node.variations:
            child = node.variations[0]
            rule, _step, _phase = rule_tag(child.comment or "")
            phases.append(rule)
            options, _notes = opts(board, memory)
            token = next(item["token"] for item in options if item["move"] == child.move.uci())
            board.push(child.move)
            if not child.variations:
                break
            reply = child.variations[0]
            board.push(reply.move)
            memory = selector.after_reply(board, token)
            node = reply
        phase_runs.append(f"{path.name}: {' '.join(phases)}")
        walk(path, game, game.board(), selector.start_memory(game.board()), 1)

    print("rules", dict(sorted(rule_seen.items())))
    print("phase runs")
    for item in phase_runs:
        print(" ", item)
    print("disconnects", len(disconnects))
    for item in disconnects:
        print(" ", item)
    print("bullets")
    for item in bullets:
        print(" ", item)
    print("multi")
    for item in multi:
        print(" ", item)
    print("sizes")
    for item in sizes:
        print(" ", item)
    print("only lines")
    for item in only_lines:
        print(" ", item)
    print("also bad", len(also_bad))
    for item in also_bad:
        print(" ", item)
    print("only bad", len(only_bad))
    for item in only_bad:
        print(" ", item)
    print("shrink bad", shrink_bad)
    print("travel", travel)
    print("2.3 files", twothree)
    print("phase comments")
    for item in next_phase_notes:
        print(" ", item)

    print("explicit lines")
    # Ka1/Rc2 vs Kd1, then Kc1, expecting phase four.
    board = place("a1", "c2", "d1")
    memory = selector.start_memory(board)
    options, _notes = opts(board, memory)
    hit = next(item for item in options if item["move"] == "c2b2")
    board.push_uci("c2b2")
    board.push_uci("d1c1")
    memory = selector.after_reply(board, hit["token"])
    options, _notes = opts(board, memory)
    cage = selector.quarter_cage(board, valid_only=True)
    locks = selector._locks_from_cage(cage) if cage else None
    print(
        " after Rb2 Kc1",
        memory,
        [(item["move"], item["rule"], item.get("step")) for item in options],
        "cage",
        None if cage is None else (cage.width, cage.height, cage.size),
        "locks",
        None if not locks else (selector._name(locks[0]), selector._name(locks[1]), locks[2]),
    )

    # Continue Ka2 if present, one more black reply, and the following white rule.
    if any(item["move"] == "a1a2" for item in options):
        hit = next(item for item in options if item["move"] == "a1a2")
        board.push_uci("a1a2")
        print(" Ka2 played", hit["rule"], "connected", selector._connected(board), "cage", _cage_text(board))

    print("rings")
    for path in sorted(IMAGES.glob("*.svg")):
        facts = svg_facts(path)
        green = _names(square for color, square in facts["rings"] if color == GREEN and square is not None)
        red = _names(square for color, square in facts["rings"] if color == RED and square is not None)
        if green or red or facts["mate_squares"] or path.name.startswith("overview"):
            print(
                f"  {path.name} green {green} red {red} "
                f"mate {_names(facts['mate_squares'])} arrow {facts['white_move']} "
                f"blue {facts['black_reply']} shaded {len(facts['shaded'])}"
            )


def main():
    problems = []
    for path in sorted(GAMES.glob("*.pgn")):
        replay_game(path, problems)
    check_numbered_game("krk-quarter-illustrated-complete-rank", "krk-quarter-illustrated-complete-rank.pgn", problems)
    check_numbered_game("krk-quarter-illustrated-complete-file", "krk-quarter-illustrated-complete-file.pgn", problems)
    singles = {
        "krk-quarter-illustrated-c1-01.svg": "krk-quarter-illustrated-c1.pgn",
        "krk-quarter-illustrated-c1-mate-01.svg": "krk-quarter-illustrated-c1-mate.pgn",
        "krk-quarter-illustrated-b1-01.svg": "krk-quarter-illustrated-b1.pgn",
        "krk-quarter-illustrated-two-replies-01.svg": "krk-quarter-illustrated-two-replies.pgn",
        "krk-quarter-illustrated-rank-01.svg": "krk-quarter-illustrated-rank.pgn",
        "krk-quarter-illustrated-mr1-01.svg": "krk-quarter-illustrated-mr1.pgn",
        "krk-quarter-illustrated-mf1-01.svg": "krk-quarter-illustrated-mf1.pgn",
        "krk-quarter-illustrated-longest-01.svg": "krk-quarter-illustrated-longest.pgn",
    }
    for image, pgn in singles.items():
        positions = mainline_positions(GAMES / pgn)
        board, _memory, uci, _comment = positions[0]
        check_diagram(image, board, uci, black_of(pgn, 1), problems)
    # rank-02 is before the second white move of the rank game.
    rank_positions = mainline_positions(GAMES / "krk-quarter-illustrated-rank.pgn")
    board, _memory, uci, _comment = rank_positions[1]
    check_diagram(
        "krk-quarter-illustrated-rank-02.svg",
        board,
        uci,
        black_of("krk-quarter-illustrated-rank.pgn", 2),
        problems,
    )
    print(f"problems {len(problems)}")
    for item in problems:
        print(item)
    print("--- explanations ---")
    for item in explain(problems):
        print(item)
    extra(problems)
    audit()


if __name__ == "__main__":
    main()
