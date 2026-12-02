"""Replay the knight-follow companion against the frozen selector.

Checks every White move in companion/games, the printed rule, Black's
replies, and the SVG diagrams (position, arrows, shading, rings).
Also checks the position claims in the explanations and the companion.
Does not enumerate starting positions and does not score the method.

Usage:
    python3 replay_companion.py /tmp/kqk-written/companion
"""

import os
import re
import sys

import chess
import chess.pgn

import selector

GAMES = "games"
IMAGES = "images"
ORIGIN = 17
CELL = 45
SHADE = {"#e3eeeb", "#c0d7d2"}
ORANGE = "#efc6ae"
WHITE_ARROW = "#bc6525"
BLACK_ARROW = "#326aa8"
RING = "#be6b76"
SNAP_LIMIT = 22.0


def cage_squares(board):
    corner = selector.quarter_cage_corner(board)
    if corner is None:
        return set(), None
    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    squares = set()
    for file in range(min(qf, cf), max(qf, cf) + 1):
        for rank in range(min(qr, cr), max(qr, cr) + 1):
            squares.add(chess.square(file, rank))
    return squares, corner


def sq_name(sq):
    return chess.square_name(sq) if sq is not None else "-"


def corner_name(board):
    corner = selector.quarter_cage_corner(board)
    return sq_name(corner) if corner is not None else None


def target_name(board):
    corner = selector.target_cage_corner(board)
    return sq_name(corner) if corner is not None else None


def pieces_of(board):
    found = {}
    for sq, piece in board.piece_map().items():
        found[sq] = piece.symbol()
    return found


def fen_of(wk, wq, bk, turn=chess.WHITE):
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece.from_symbol("K"))
    board.set_piece_at(wq, chess.Piece.from_symbol("Q"))
    board.set_piece_at(bk, chess.Piece.from_symbol("k"))
    board.turn = turn
    board.castling_rights = 0
    return board


def place(wk, wq, bk, turn=chess.WHITE):
    return fen_of(chess.parse_square(wk), chess.parse_square(wq), chess.parse_square(bk), turn)


def decide_list(board, memory):
    result = selector.decide(board, memory)
    if isinstance(result, dict) and "gap" in result:
        return [], [], result
    if isinstance(result, dict) and "options" in result:
        return list(result["options"]), list(result.get("notes") or []), None
    return list(result), [], None


def san_list(board, ucis):
    out = []
    for uci in ucis:
        move = chess.Move.from_uci(uci)
        out.append(board.san(move))
    return out


def black_freedom(board):
    """Squares Black's king can occupy, including its own, if it were to move."""
    probe = board.copy()
    if probe.turn == chess.WHITE:
        probe.push(chess.Move.null())
    squares = {probe.king(chess.BLACK)}
    moves = list(probe.legal_moves)
    for move in moves:
        squares.add(move.to_square)
    sans = [probe.san(move) for move in moves]
    return squares, sans


def on_edge(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return f in (0, 7) or r in (0, 7)


def is_two_edge_confinement(squares):
    if len(squares) != 2:
        return False
    a, b = list(squares)
    if not (on_edge(a) and on_edge(b)):
        return False
    return chess.square_distance(a, b) == 1


def parse_rule(comment):
    match = re.search(r"\[%rule\s+([0-9]+\.[0-9]+)\]", comment or "")
    if match:
        return match.group(1)
    match = re.search(r"\{\s*([0-9]+\.[0-9]+)\s*\}", comment or "")
    return match.group(1) if match else None


def parse_phase(comment):
    match = re.search(r"\[%phase\s+([0-9]+)\]", comment or "")
    return int(match.group(1)) if match else None


def replay_game(path):
    with open(path, encoding="utf-8") as handle:
        game = chess.pgn.read_game(handle)
    records = []
    problems = []
    board = game.board()
    if not board.is_valid() or board.is_check():
        problems.append("start is not a legal White-to-move position: %s" % board.fen())
    memory = selector.start_memory(board)
    node = game
    ply = 0
    while node.variations:
        if len(node.variations) > 1:
            problems.append("sideline at ply %s ignored" % ply)
        node = node.variation(0)
        move = node.move
        comment = node.comment or ""
        if board.turn != chess.WHITE:
            problems.append("expected a White move at ply %s, found %s" % (ply, move))
            break
        ply += 1
        fen_before = board.fen()
        entries, notes, gap = decide_list(board, memory)
        uci = move.uci()
        matched = [entry for entry in entries if entry["move"] == uci]
        printed = parse_rule(comment)
        phase = parse_phase(comment)
        rec = {
            "ply": ply,
            "san": board.san(move),
            "uci": uci,
            "comment": comment,
            "fen_before": fen_before,
            "memory": memory,
            "entries": entries,
            "notes": notes,
            "gap": gap,
            "printed_rule": printed,
            "printed_phase": phase,
            "matched": matched[0] if matched else None,
            "permitted": [entry["move"] for entry in entries],
            "permitted_san": san_list(board, [entry["move"] for entry in entries]),
            "cage_before": corner_name(board),
            "target_before": target_name(board),
            "knight_before": selector.queen_at_knight_distance(board),
            "cage_size_before": len(cage_squares(board)[0]),
        }
        if gap is not None:
            problems.append("ply %s %s: selector gap %s" % (ply, rec["san"], gap))
        elif not matched:
            problems.append(
                "ply %s %s (%s) is not permitted from %s; permitted %s"
                % (ply, rec["san"], uci, memory, rec["permitted_san"])
            )
        else:
            if printed is None:
                problems.append("ply %s %s: no printed rule" % (ply, rec["san"]))
            elif printed != matched[0]["rule"]:
                problems.append(
                    "ply %s %s: printed rule %s, selector rule %s"
                    % (ply, rec["san"], printed, matched[0]["rule"])
                )
            if phase is None:
                problems.append("ply %s %s: no printed phase" % (ply, rec["san"]))
            elif printed and phase != int(printed.split(".")[0]):
                problems.append(
                    "ply %s %s: printed phase %s does not match printed rule %s"
                    % (ply, rec["san"], phase, printed)
                )
        if notes:
            problems.append("ply %s %s: selector notes %s" % (ply, rec["san"], notes))
        token = matched[0]["token"] if matched else None
        rec["token"] = token
        board.push(move)
        rec["fen_after_white"] = board.fen()
        rec["cage_after"] = corner_name(board)
        rec["target_after"] = target_name(board)
        rec["knight_after"] = selector.queen_at_knight_distance(board)
        rec["cage_size_after"] = len(cage_squares(board)[0])
        rec["checkmate"] = board.is_checkmate()
        rec["stalemate"] = board.is_stalemate()
        if board.is_checkmate() or board.is_stalemate():
            if node.variations:
                problems.append("ply %s ends the game but has a reply" % ply)
            rec["black_san"] = None
            rec["black_legal"] = []
            rec["next_memory"] = token
            records.append(rec)
            break
        if not node.variations:
            problems.append("ply %s %s does not end the game and has no Black reply" % (ply, rec["san"]))
            rec["black_san"] = None
            rec["black_legal"] = [board.san(m) for m in board.legal_moves]
            rec["next_memory"] = None
            records.append(rec)
            break
        if len(node.variations) > 1:
            problems.append("sideline after ply %s ignored" % ply)
        reply_node = node.variation(0)
        reply = reply_node.move
        legal = list(board.legal_moves)
        rec["black_legal"] = [board.san(m) for m in legal]
        rec["black_san"] = board.san(reply) if reply in legal else reply.uci()
        if reply not in legal:
            problems.append("ply %s Black reply %s is illegal" % (ply, reply))
            records.append(rec)
            break
        board.push(reply)
        rec["fen_after_black"] = board.fen()
        rec["next_memory"] = selector.after_reply(board, token) if token is not None else None
        memory = rec["next_memory"]
        records.append(rec)
        node = reply_node
        if board.is_checkmate() or board.is_stalemate():
            problems.append("position is terminal after Black's reply at ply %s" % ply)
            break
    result = game.headers.get("Result", "")
    if result != "1-0":
        problems.append("header result is %r" % result)
    if not records or not records[-1]["checkmate"]:
        problems.append("game does not end in checkmate; final fen %s" % board.fen())
    stated = game.headers.get("WhiteMoveCount")
    if stated is not None and int(stated) != len(records):
        problems.append("WhiteMoveCount %s but played %s" % (stated, len(records)))
    covered = game.headers.get("RulesCovered")
    played_rules = []
    for rec in records:
        if rec["matched"]:
            played_rules.append(rec["matched"]["rule"])
    if covered is not None:
        # The header lists each rule once, in the order it first appears.
        seen = []
        for rule in played_rules:
            if rule not in seen:
                seen.append(rule)
        stated_rules = covered.split()
        if stated_rules != seen:
            problems.append("RulesCovered %s vs first-seen %s" % (stated_rules, seen))
    return {
        "path": path,
        "name": os.path.basename(path),
        "headers": dict(game.headers),
        "root_comment": game.comment or "",
        "records": records,
        "problems": problems,
        "rules": played_rules,
    }


def line_of(game):
    parts = []
    for rec in game["records"]:
        text = "%s. %s" % (rec["ply"], rec["san"])
        if rec.get("black_san"):
            text += " " + rec["black_san"]
        parts.append(text)
    return " ".join(parts)


def load_games(root):
    folder = os.path.join(root, GAMES)
    games = []
    for name in sorted(os.listdir(folder)):
        if name.endswith(".pgn"):
            games.append(replay_game(os.path.join(folder, name)))
    return games


def find_game(games, slug):
    needle = slug + ".pgn"
    for game in games:
        if game["name"].endswith(needle):
            return game
    raise KeyError(slug)


def sq_from_origin(x, y):
    file = int(round((x - ORIGIN) / CELL))
    rank_from_top = int(round((y - ORIGIN) / CELL))
    rank = 7 - rank_from_top
    if not (0 <= file <= 7 and 0 <= rank <= 7):
        return None
    return chess.square(file, rank)


def center(sq):
    file, rank = chess.square_file(sq), chess.square_rank(sq)
    return (ORIGIN + file * CELL + CELL / 2, ORIGIN + (7 - rank) * CELL + CELL / 2)


def nearest_square(x, y):
    best, best_d = None, None
    for sq in chess.SQUARES:
        cx, cy = center(sq)
        dist = ((cx - x) ** 2 + (cy - y) ** 2) ** 0.5
        if best_d is None or dist < best_d:
            best, best_d = sq, dist
    return best, best_d


def local(tag):
    if tag.startswith("{") or tag[0] != "Q":
        return tag
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_svg(path):
    text = open(path, encoding="utf-8").read()
    desc_match = re.search(r"<desc><pre>(.*?)</pre></desc>", text, re.S)
    desc = desc_match.group(1).strip("\n") if desc_match else ""
    body = text.split("</defs>", 1)[-1]
    pieces = {}
    for use in re.finditer(r"<use\b[^>]*>", body):
        tag = use.group(0)
        href = re.search(r'href="#([^"]+)"', tag)
        trans = re.search(r"translate\(\s*([0-9.]+)[,\s]+([0-9.]+)\s*\)", tag)
        if not href or not trans:
            continue
        kind = href.group(1)
        sq = sq_from_origin(float(trans.group(1)), float(trans.group(2)))
        symbol = {"white-king": "K", "white-queen": "Q", "black-king": "k"}.get(kind)
        if sq is not None and symbol:
            pieces[sq] = symbol
    shade = set()
    orange = set()
    for rect in re.finditer(r"<rect\b[^>]*/?>", body):
        tag = rect.group(0)
        fill = re.search(r'fill="(#[0-9A-Fa-f]+)"', tag)
        xy = re.search(r'\bx="([0-9.]+)"\s+y="([0-9.]+)"', tag)
        width = re.search(r'\bwidth="([0-9.]+)"', tag)
        if not fill or not xy or not width:
            continue
        if abs(float(width.group(1)) - CELL) > 0.1:
            continue
        sq = sq_from_origin(float(xy.group(1)), float(xy.group(2)))
        if sq is None:
            continue
        color = fill.group(1).lower()
        if color in SHADE:
            shade.add(sq)
        elif color == ORANGE:
            orange.add(sq)
    arrows = []
    for line in re.finditer(r"<line\b[^>]*/?>", body):
        tag = line.group(0)
        stroke = re.search(r'stroke="(#[0-9A-Fa-f]+)"', tag)
        if not stroke or stroke.group(1).lower() not in (WHITE_ARROW, BLACK_ARROW):
            continue
        nums = [float(v) for v in re.findall(r"[xy][12]=\"([0-9.]+)\"", tag)]
        # x1 y1 x2 y2 from the attribute order in these files
        x1 = float(re.search(r'\bx1="([0-9.]+)"', tag).group(1))
        y1 = float(re.search(r'\by1="([0-9.]+)"', tag).group(1))
        x2 = float(re.search(r'\bx2="([0-9.]+)"', tag).group(1))
        y2 = float(re.search(r'\by2="([0-9.]+)"', tag).group(1))
        arrows.append({"color": stroke.group(1).lower(), "x1": x1, "y1": y1, "x2": x2, "y2": y2, "tip": None})
    for poly in re.finditer(r"<polygon\b[^>]*>", body):
        tag = poly.group(0)
        fill = re.search(r'fill="(#[0-9A-Fa-f]+)"', tag)
        if not fill or fill.group(1).lower() not in (WHITE_ARROW, BLACK_ARROW):
            continue
        points = []
        raw = re.search(r'points="([^"]+)"', tag).group(1)
        nums = [float(v) for v in re.findall(r"[0-9.]+", raw)]
        for i in range(0, len(nums), 2):
            points.append((nums[i], nums[i + 1]))
        color = fill.group(1).lower()
        # Attach the tip to the nearest unfinished arrow of the same color.
        for arrow in arrows:
            if arrow["color"] == color and arrow["tip"] is None:
                base = (arrow["x2"], arrow["y2"])
                tip = max(points, key=lambda p: (p[0] - base[0]) ** 2 + (p[1] - base[1]) ** 2)
                arrow["tip"] = tip
                break
    rings = set()
    ring_problems = []
    for circle in re.finditer(r"<circle\b[^>]*/?>", body):
        tag = circle.group(0)
        stroke = re.search(r'stroke="(#[0-9A-Fa-f]+)"', tag)
        if not stroke or stroke.group(1).lower() != RING:
            continue
        cx = float(re.search(r'\bcx="([0-9.]+)"', tag).group(1))
        cy = float(re.search(r'\bcy="([0-9.]+)"', tag).group(1))
        sq, dist = nearest_square(cx, cy)
        if dist > SNAP_LIMIT:
            ring_problems.append("ring at (%.1f, %.1f) is %.1f px from %s" % (cx, cy, dist, sq_name(sq)))
        rings.add(sq)
    desc_pieces = {}
    if desc:
        ranks = [line for line in desc.splitlines() if line.strip()]
        for index, line in enumerate(ranks):
            tokens = line.split()
            rank = 7 - index
            for file, token in enumerate(tokens):
                if token != ".":
                    desc_pieces[chess.square(file, rank)] = token
    return {
        "path": path,
        "name": os.path.basename(path),
        "pieces": pieces,
        "desc_pieces": desc_pieces,
        "shade": shade,
        "orange": orange,
        "arrows": arrows,
        "rings": rings,
        "ring_problems": ring_problems,
        "desc": desc,
    }


def arrow_move(arrow):
    start, d1 = nearest_square(arrow["x1"], arrow["y1"])
    if arrow["tip"] is None:
        return None, "arrow has no head"
    end, d2 = nearest_square(arrow["tip"][0], arrow["tip"][1])
    problems = []
    if d1 > SNAP_LIMIT:
        problems.append("tail %.1f px from %s" % (d1, sq_name(start)))
    if d2 > SNAP_LIMIT:
        problems.append("head %.1f px from %s" % (d2, sq_name(end)))
    if problems:
        return (start, end), "; ".join(problems)
    return (start, end), None


def game_positions(game):
    """Every distinct picture in the game: before White, after White, after Black."""
    positions = []
    for rec in game["records"]:
        before = chess.Board(rec["fen_before"])
        positions.append(("before-%s" % rec["ply"], before, rec))
        after = chess.Board(rec["fen_after_white"])
        positions.append(("after-white-%s" % rec["ply"], after, rec))
        if rec.get("fen_after_black"):
            positions.append(("after-black-%s" % rec["ply"], chess.Board(rec["fen_after_black"]), rec))
    return positions


def match_position(pieces, games):
    hits = []
    for game in games:
        for label, board, rec in game_positions(game):
            if pieces_of(board) == {sq: pieces[sq] for sq in pieces} and set(pieces) == set(board.piece_map()):
                hits.append((game, label, board, rec))
    return hits


def expected_rings(board, mating_diagram):
    if mating_diagram:
        return set()
    corner = selector.target_cage_corner(board)
    if corner is None:
        return set()
    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    support = selector.CORNER_TABLE[corner]["support"]
    return {queen, support}


def check_diagram(diagram, games):
    problems = []
    if diagram["pieces"] != diagram["desc_pieces"]:
        problems.append("desc board does not match drawn pieces")
    hits = match_position(diagram["pieces"], games)
    if not hits:
        problems.append("drawn position matches no position in the companion games")
        return problems, None
    # Prefer the game named by the file.
    named = [hit for hit in hits if hit[0]["name"].replace(".pgn", "") in diagram["name"] or diagram["name"].startswith("overview")]
    chosen = named[0] if named else hits[0]
    if len({(hit[0]["name"], hit[1]) for hit in hits}) > 1 and not diagram["name"].startswith("overview"):
        # Same position can be before a move and equal an earlier after-reply. Keep the filename's move number.
        number = re.search(r"-(\d+)\.svg$", diagram["name"])
        if number:
            want = "before-%s" % int(number.group(1))
            preferred = [hit for hit in hits if hit[1] == want and hit[0]["name"].replace(".pgn", "") in diagram["name"]]
            if preferred:
                chosen = preferred[0]
            else:
                problems.append(
                    "filename move does not match a before-move picture; using %s %s"
                    % (chosen[0]["name"], chosen[1])
                )
    game, label, board, rec = chosen
    shade_expected, _ = cage_squares(board)
    if diagram["shade"] != shade_expected:
        missing = sorted(sq_name(sq) for sq in shade_expected - diagram["shade"])
        extra = sorted(sq_name(sq) for sq in diagram["shade"] - shade_expected)
        problems.append("shade mismatch missing %s extra %s" % (missing, extra))
    mating = board.is_checkmate() or (label.startswith("before-") and rec["checkmate"] and label == "before-%s" % rec["ply"])
    # A diagram of the mating move is either the position before that move or the mated position.
    if label.startswith("after-white-") and rec["checkmate"]:
        mating = True
    if label.startswith("before-") and rec["checkmate"] and label == "before-%s" % rec["ply"]:
        mating = True
    rings_expected = expected_rings(board, mating)
    if diagram["rings"] != rings_expected:
        problems.append(
            "rings %s expected %s (mating diagram: %s)"
            % (
                sorted(sq_name(sq) for sq in diagram["rings"]),
                sorted(sq_name(sq) for sq in rings_expected),
                mating,
            )
        )
    problems.extend(diagram["ring_problems"])
    if board.is_checkmate():
        bk = {board.king(chess.BLACK)}
        if diagram["orange"] != bk:
            problems.append(
                "orange %s expected mated king %s"
                % (sorted(sq_name(sq) for sq in diagram["orange"]), sorted(sq_name(sq) for sq in bk))
            )
    elif diagram["orange"]:
        problems.append("orange squares on a non-mate position: %s" % sorted(sq_name(sq) for sq in diagram["orange"]))
    moves = []
    for arrow in diagram["arrows"]:
        endpoints, trouble = arrow_move(arrow)
        kind = "white" if arrow["color"] == WHITE_ARROW else "black"
        if trouble:
            problems.append("%s arrow: %s" % (kind, trouble))
        if endpoints:
            moves.append((kind, chess.Move(endpoints[0], endpoints[1])))
    white_arrows = [move for kind, move in moves if kind == "white"]
    black_arrows = [move for kind, move in moves if kind == "black"]
    if label.startswith("before-"):
        expect_white = chess.Move.from_uci(rec["uci"])
        if white_arrows != [expect_white]:
            problems.append(
                "white arrow %s expected %s"
                % ([m.uci() for m in white_arrows], expect_white.uci())
            )
        if rec["checkmate"]:
            if black_arrows:
                problems.append("mating diagram has a black reply arrow")
        else:
            expect_black = None
            if rec.get("fen_after_black"):
                after = chess.Board(rec["fen_after_white"])
                # The reply was the move from after-white to after-black.
                played = [m for m in after.legal_moves if rec["black_san"] and after.san(m) == rec["black_san"]]
                if played:
                    expect_black = played[0]
            if expect_black is None or black_arrows != [expect_black]:
                problems.append(
                    "black arrow %s expected %s"
                    % ([m.uci() for m in black_arrows], expect_black.uci() if expect_black else None)
                )
    else:
        if white_arrows or black_arrows:
            problems.append(
                "checkpoint %s has arrows %s"
                % (label, [m.uci() for _, m in moves])
            )
    return problems, (game["name"], label, board.fen())


def check_diagrams(root, games):
    folder = os.path.join(root, IMAGES)
    reports = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".svg"):
            continue
        diagram = parse_svg(os.path.join(folder, name))
        problems, where = check_diagram(diagram, games)
        reports.append((name, problems, where, diagram))
    return reports


def attack_set(board, square):
    return set(board.attacks(square))


def show_position(title, board, memory=None):
    if memory is None:
        memory = selector.start_memory(board)
    entries, notes, gap = decide_list(board, memory)
    freedom, sans = black_freedom(board) if board.turn == chess.WHITE or True else (set(), [])
    lines = [
        title,
        "  fen %s" % board.fen(),
        "  valid %s check %s mate %s stale %s" % (board.is_valid(), board.is_check(), board.is_checkmate(), board.is_stalemate()),
        "  cage %s size %s target %s knight %s" % (corner_name(board), len(cage_squares(board)[0]), target_name(board), selector.queen_at_knight_distance(board)),
        "  memory %s" % (memory,),
        "  gap %s notes %s" % (gap, notes),
        "  moves %s" % ", ".join("%s/%s" % (san_list(board, [e["move"]])[0], e["rule"]) for e in entries),
    ]
    if board.turn == chess.BLACK:
        lines.append("  black legal %s" % [board.san(m) for m in board.legal_moves])
    else:
        squares, reply_sans = black_freedom(board)
        lines.append(
            "  confined %s two-edge %s squares %s"
            % (reply_sans, is_two_edge_confinement(squares), sorted(sq_name(sq) for sq in squares))
        )
    return "\n".join(lines)


def prose_line_checks(games):
    expected = {
        "corner-mate": "1. Qb7#",
        "edge-mate": "1. Qa5#",
        "guarded-build": "1. Qd7+ Kb8 2. Qb7#",
        "edge-line-cage": "1. Qh3+ Kb4 2. Qd3 Ka5 3. Qb3 Ka6 4. Qb4 Ka7 5. Qb5 Ka8 6. Kc2 Ka7 7. Kc3 Ka8 8. Kc4 Ka7 9. Kc5 Ka8 10. Kc6 Ka7 11. Qb7#",
        "edge-line-no-cage": "1. Qh3+ Kd2 2. Qc8 Ke1 3. Qc2 Kf1 4. Qd2 Kg1 5. Qe2 Kh1 6. Kc2 Kg1 7. Kd3 Kh1 8. Ke3 Kg1 9. Kf3 Kh1 10. Qg2#",
        "another-corner": "1. Qa8 Kd1 2. Qa2 Kc1 3. Qe2 Kb1 4. Qd2 Ka1 5. Qb2#",
        "adjacent-line": "1. Qf3 Kh8 2. Qg4 Kh7 3. Qg5 Kh8 4. Kb2 Kh7 5. Kc3 Kh8 6. Kd4 Kh7 7. Ke5 Kh8 8. Kf6 Kh7 9. Qg7#",
        "along-neighbouring-file": "1. Qg5 Kh7 2. Kb2 Kh8 3. Kc3 Kh7 4. Kd4 Kh8 5. Ke5 Kh7 6. Kf6 Kh8 7. Qg7#",
        "corner-finish": "1. Qf4 Kh1 2. Qg4 Kh2 3. Kf3 Kh1 4. Qg2#",
        "edge-file": "1. Qc4 Ka7 2. Qb5 Ka8 3. Kc4 Ka7 4. Kc5 Ka8 5. Kc6 Ka7 6. Qb7#",
        "follow-enlarges": "1. Qd5 Ka7 2. Qb5 Ka8 3. Kd7 Ka7 4. Kc6 Ka8 5. Qb7#",
        "king-detour": "1. Ke7 Kb8 2. Kd6 Ka8 3. Kc6 Kb8 4. Qb7#",
    }
    problems = []
    for slug, text in expected.items():
        game = find_game(games, "kqk-knight-follow-illustrated-" + slug)
        played = line_of(game)
        # Normalise check and capture marks for the comparison of the move sequence.
        def norm(s):
            s = s.replace("+", "").replace("#", "")
            s = re.sub(r"\s+", " ", s).strip()
            return s
        if norm(played) != norm(text):
            problems.append("%s prose line differs\n  prose %s\n  pgn   %s" % (slug, text, played))
    return problems


def claim_checks(games):
    """Position claims from method.md explanations and companion.md."""
    out = []

    def add(ok, text):
        out.append(("OK" if ok else "FAIL", text))

    # 0.1 priority over an existing target.
    board = place("c6", "d7", "a8")
    entries, notes, gap = decide_list(board, selector.start_memory(board))
    add(
        target_name(board) == "a8" and [e["rule"] for e in entries] == ["0.1"] and entries[0]["move"] == "d7b7" and board.is_checkmate() is False and chess.Board(board.fen()).is_check() is False,
        "Kc6 Qd7 ka8 is a target and phase zero plays only d7b7. target=%s moves=%s mate-after=%s"
        % (target_name(board), [e["move"] for e in entries], None),
    )
    after = board.copy()
    after.push(chess.Move.from_uci("d7b7"))
    add(after.is_checkmate(), "d7b7 from Kc6 Qd7 ka8 is checkmate: %s" % after.is_checkmate())
    forced = decide_list(board, ("rule", "4.1"))[0]
    add(
        len(forced) == 1 and forced[0]["rule"] == "4.1" and forced[0]["move"] == "d7b7",
        "same board at rule 4.1 plays %s" % [(e["move"], e["rule"]) for e in forced],
    )

    # Invalid 2x3 cage, Kh8 Qc2.
    stale = place("h8", "c2", "a1", chess.BLACK)
    live = place("h8", "c2", "b1", chess.BLACK)
    add(stale.is_stalemate(), "Kh8 Qc2 ka1 Black to move is stalemate: %s legal %s" % (stale.is_stalemate(), list(stale.legal_moves)))
    live_sans = [live.san(m) for m in live.legal_moves]
    add(
        live.is_check() and set(live_sans) == {"Ka1", "Kxc2"},
        "Kh8 Qc2 kb1 is check with replies %s" % live_sans,
    )
    add(
        attack_set(stale, chess.C2) == attack_set(live, chess.C2),
        "queen on c2 attacks %s squares with ka1 and %s with kb1"
        % (len(attack_set(stale, chess.C2)), len(attack_set(live, chess.C2))),
    )

    # 1.2 reply completes a cage: Kb1 Qd7 kc3, Qh3.
    board = place("b1", "d7", "c3")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    ucis = [e["move"] for e in entries]
    named = ["h3", "a4", "a7", "c8", "d1", "d8", "e8", "h7"]
    named_uci = []
    for san in ["Qh3+", "Qa4", "Qa7", "Qc8+", "Qd1", "Qd8", "Qe8", "Qh7"]:
        named_uci.append(board.parse_san(san).uci())
    add(
        entries and entries[0]["rule"] == "1.2" and set(ucis) == set(named_uci),
        "Kb1 Qd7 kc3 1.2 set %s" % san_list(board, ucis),
    )
    for reply, expect_cage in (("b4", True), ("d2", False)):
        probe = board.copy()
        probe.push(chess.Move.from_uci("d7h3"))
        probe.push(chess.Move.from_uci("c3" + reply))
        memory = selector.after_reply(probe, ("after", "1.2"))
        add(
            (corner_name(probe) is not None) == expect_cage and memory == (("phase", 2) if expect_cage else ("rule", "1.1")),
            "after Qh3 K%s cage %s memory %s" % (reply, corner_name(probe), memory),
        )

    # Qg6 stalemate and the five 2.2 moves. Ka1 Qg1 kh8.
    board = place("a1", "g1", "h8")
    trial = board.copy()
    trial.push(chess.Move.from_uci("g1g6"))
    add(trial.is_stalemate(), "Qg6 from Ka1 Qg1 kh8 is stalemate: %s" % trial.is_stalemate())
    entries, _, _ = decide_list(board, selector.start_memory(board))
    got = [e["move"] for e in entries]
    want = [board.parse_san(san).uci() for san in ["Qg2", "Qg3", "Qg4", "Qg5", "Qa7"]]
    add(
        [e["rule"] for e in entries] == ["2.2"] * 5 and set(got) == set(want),
        "Ka1 Qg1 kh8 moves %s rules %s" % (san_list(board, got), sorted({e["rule"] for e in entries})),
    )
    built = board.copy()
    built.push(chess.Move.from_uci("g1g5"))
    add(target_name(built) == "h8", "Qg5 builds target %s cage %s knight %s" % (target_name(built), corner_name(built), selector.queen_at_knight_distance(built)))

    # Kf1 Qa2 kc3: Qe2 by 3.3; Qd5 also knight distance.
    board = place("f1", "a2", "c3")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    qe2 = chess.Move.from_uci("a2e2")
    qd5 = chess.Move.from_uci("a2d5")
    add(qe2 in board.legal_moves and qd5 in board.legal_moves, "Qe2 legal %s Qd5 legal %s" % (qe2 in board.legal_moves, qd5 in board.legal_moves))
    add(selector._knight_leap(chess.E2, chess.C3) and selector._knight_leap(chess.D5, chess.C3), "both destinations are knight distance from c3")
    add(
        len(entries) == 1 and entries[0]["move"] == "a2e2" and entries[0]["rule"] == "3.3",
        "Kf1 Qa2 kc3 selector %s cage %s knight %s" % ([(e["move"], e["rule"]) for e in entries], corner_name(board), selector.queen_at_knight_distance(board)),
    )

    # Two king placements for Qa4 kb6.
    for king, label in (("a1", "method Ka1"), ("d3", "companion Kd3")):
        board = place(king, "a4", "b6")
        entries, _, _ = decide_list(board, selector.start_memory(board))
        add(
            len(entries) == 1 and entries[0]["move"] == "a4c4" and entries[0]["rule"] == "3.3",
            "%s Qa4 kb6 plays %s" % (label, [(e["move"], e["rule"]) for e in entries]),
        )
        board.push(chess.Move.from_uci("a4c4"))
        board.push(chess.Move.from_uci("b6a7"))
        memory = selector.after_reply(board, ("rule", "3.1"))
        entries, _, _ = decide_list(board, memory)
        described = []
        for entry in entries:
            after = board.copy()
            after.push(chess.Move.from_uci(entry["move"]))
            described.append((entry["move"], entry["rule"], entry["token"], target_name(after)))
        add(
            memory == ("rule", "3.1") and {(d[0], d[3]) for d in described} >= {("c4b5", "a8")} or any(d[0] == "c4b5" and d[3] == "a8" for d in described),
            "%s after Qc4 Ka7 memory %s moves %s" % (label, memory, described),
        )

    # 4.3 and 4.4 examples.
    board = place("e8", "d7", "a8")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    add(
        len(entries) == 1 and entries[0]["move"] == "e8e7" and entries[0]["rule"] == "4.3" and target_name(board) == "a8",
        "Ke8 Qd7 ka8 plays %s target %s" % ([(e["move"], e["rule"]) for e in entries], target_name(board)),
    )
    board = place("h5", "e7", "h8")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    add(
        len(entries) == 1 and entries[0]["move"] == "h5g6" and entries[0]["rule"] == "4.4" and target_name(board) == "h8",
        "Kh5 Qe7 kh8 plays %s target %s phase0 %s" % ([(e["move"], e["rule"]) for e in entries], target_name(board), selector._phase_entry(board, 0)),
    )

    # Positions to compare.
    board = place("c2", "d2", "a3")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    qa5 = [e for e in entries if e["move"] == board.parse_san("Qa5").uci()]
    after = board.copy()
    after.push(chess.Move.from_uci(qa5[0]["move"])) if qa5 else None
    add(
        bool(qa5) and qa5[0]["rule"] == "1.2" and after.is_checkmate(),
        "Kc2 Qd2 ka3 Qa5 rule %s mate %s; all %s" % (qa5[0]["rule"] if qa5 else None, after.is_checkmate() if qa5 else None, san_list(board, [e["move"] for e in entries])),
    )
    # Covers b2, b3, queen covers b4 after Qa5.
    if qa5:
        add(
            after.is_attacked_by(chess.WHITE, chess.B2) and after.is_attacked_by(chess.WHITE, chess.B3) and after.is_attacked_by(chess.WHITE, chess.B4),
            "after Qa5 white attacks b2 %s b3 %s b4 %s" % (
                after.is_attacked_by(chess.WHITE, chess.B2),
                after.is_attacked_by(chess.WHITE, chess.B3),
                after.is_attacked_by(chess.WHITE, chess.B4),
            ),
        )

    board = place("a1", "b1", "g4")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    qd3 = [e for e in entries if e["move"] == "b1d3"]
    add(bool(qd3) and qd3[0]["rule"] == "2.2", "Ka1 Qb1 kg4 Qd3 in %s" % [(e["move"], e["rule"]) for e in entries])
    if qd3:
        board.push(chess.Move.from_uci("b1d3"))
        board.push(chess.Move.from_uci("g4f4"))
        memory = selector.after_reply(board, qd3[0]["token"])
        entries, _, _ = decide_list(board, memory)
        qe2 = [e for e in entries if e["move"] == "d3e2"]
        add(
            selector.queen_at_knight_distance(board) and memory[0] == "phase" and bool(qe2) and qe2[0]["rule"] == "3.4",
            "after Qd3 Kf4 knight %s memory %s Qe2 %s" % (selector.queen_at_knight_distance(board), memory, [(e["move"], e["rule"]) for e in entries]),
        )

    board = place("c3", "g3", "a2")
    entries, _, _ = decide_list(board, selector.start_memory(board))
    qb8 = [e for e in entries if e["move"] == "g3b8"]
    add(bool(qb8), "Kc3 Qg3 ka2 Qb8 rule %s among %s" % (qb8[0]["rule"] if qb8 else None, san_list(board, [e["move"] for e in entries])))
    if qb8:
        board.push(chess.Move.from_uci("g3b8"))
        board.push(chess.Move.from_uci("a2a1"))
        memory = selector.after_reply(board, qb8[0]["token"])
        entries, _, gap = decide_list(board, memory)
        got = set(san_list(board, [e["move"] for e in entries]))
        add(
            got == {"Qb4", "Qb5", "Qb6", "Qb7", "Qh2"} and {e["rule"] for e in entries} == {"2.2"},
            "after Qb8 Ka1 memory %s moves %s gap %s" % (memory, sorted(got), gap),
        )
    fresh = place("c3", "b8", "a1")
    entries, _, _ = decide_list(fresh, selector.start_memory(fresh))
    add(
        len(entries) == 1 and entries[0]["move"] == "b8b2" and entries[0]["rule"] == "0.1",
        "fresh Kc3 Qb8 ka1 plays %s" % [(e["move"], e["rule"]) for e in entries],
    )
    blocked = place("c6", "c1", "a8")
    entries, _, _ = decide_list(blocked, selector.start_memory(blocked))
    guards = selector._king_guards(selector._Pos(blocked), chess.B7) if False else chess.square_distance(chess.C6, chess.B7) == 1
    can = chess.Move(chess.C1, chess.B7) in blocked.legal_moves
    add(
        guards and not can and (not entries or entries[0]["rule"] != "0.1"),
        "Kc6 Qc1 ka8 guards b7 %s queen-can-reach %s selector %s" % (guards, can, [(e["move"], e["rule"]) for e in entries]),
    )

    # Cage sizes and only-move claims that the replay games can answer.
    complete = find_game(games, "kqk-knight-follow-illustrated-complete")
    move2 = complete["records"][1]
    after = chess.Board(move2["fen_after_white"])
    add(move2["cage_size_after"] == 56 and move2["cage_after"] == "a8", "after Qh2 cage %s size %s" % (move2["cage_after"], move2["cage_size_after"]))
    add(set(move2["permitted_san"]) >= {"Qh2", "Qg2"}, "move 2 permits %s" % move2["permitted_san"])
    move1 = complete["records"][0]
    add(move1["permitted_san"] == ["Qh1"] and move1["matched"]["rule"] == "1.3", "move 1 only %s" % move1["permitted_san"])
    move6 = complete["records"][5]
    add(set(move6["permitted_san"]) >= {"Kf2", "Kg1", "Kg2"}, "move 6 permits %s king outside before=%s" % (move6["permitted_san"], move6["cage_before"]))
    move8 = complete["records"][7]
    after = chess.Board(move8["fen_after_white"])
    squares, sans = black_freedom(after)
    add(
        move8["target_after"] == "a1" and is_two_edge_confinement(squares) and squares == {chess.A1, chess.B1},
        "after Qd2 target %s black freedom %s sans %s" % (move8["target_after"], sorted(sq_name(s) for s in squares), sans),
    )
    # Qc3 is also permitted and does not make the target.
    qc3 = [uci for uci, san in zip(move8["permitted"], move8["permitted_san"]) if san == "Qc3"]
    if qc3:
        probe = chess.Board(move8["fen_before"])
        probe.push(chess.Move.from_uci(qc3[0]))
        add(target_name(probe) is None, "Qc3 target %s cage %s" % (target_name(probe), corner_name(probe)))
    else:
        add(False, "Qc3 not in move 8 set %s" % move8["permitted_san"])

    enlarges = find_game(games, "kqk-knight-follow-illustrated-follow-enlarges")
    first = enlarges["records"][0]
    add(first["cage_size_before"] == 15 and first["cage_size_after"] == 16, "follow-enlarges sizes %s -> %s" % (first["cage_size_before"], first["cage_size_after"]))
    after = chess.Board(first["fen_after_white"])
    replies = sorted(after.san(m) for m in after.legal_moves)
    add(set(replies) >= {"Ka7", "Ka6", "Kc7"}, "follow-enlarges replies %s" % replies)

    guarded = find_game(games, "kqk-knight-follow-illustrated-guarded-build")
    g1 = guarded["records"][0]
    add(g1["permitted_san"] == ["Qd7+"] and g1["matched"]["rule"] == "1.1", "guarded build only %s" % g1["permitted_san"])
    after = chess.Board(g1["fen_after_white"])
    replies = sorted(after.san(m) for m in after.legal_moves)
    add(replies == ["Kb8"] and target_name(after) == "a8" and g1["cage_size_after"] == 8, "after Qd7 replies %s target %s size %s" % (replies, target_name(after), g1["cage_size_after"]))

    no_cage = find_game(games, "kqk-knight-follow-illustrated-edge-line-no-cage")
    second = no_cage["records"][1]
    add(second["permitted_san"] == ["Qc8"] and second["matched"]["rule"] == "1.1", "no-cage second move %s memory %s" % (second["permitted_san"], second["memory"]))
    add(second["cage_after"] == "h1" and second["cage_size_after"] == 48, "Qc8 cage %s size %s" % (second["cage_after"], second["cage_size_after"]))

    finish = find_game(games, "kqk-knight-follow-illustrated-corner-finish")
    # Position after 1.Qf4 Kh1, White to move.
    rec = finish["records"][1]
    board = chess.Board(rec["fen_before"])
    for uci in ("f4f2", "f4g3"):
        probe = board.copy()
        if chess.Move.from_uci(uci) not in probe.legal_moves:
            add(False, "%s is not legal from the corner-finish position" % uci)
            continue
        probe.push(chess.Move.from_uci(uci))
        add(probe.is_stalemate(), "%s from f4/kh1 is stalemate: %s cage %s" % (uci, probe.is_stalemate(), corner_name(probe)))
    add(rec["permitted"] == ["f4g4"] and rec["matched"]["rule"] == "3.1", "corner finish move 2 %s" % [(s, rec["matched"]["rule"]) for s in rec["permitted_san"]])
    after = chess.Board(rec["fen_after_white"])
    add(sorted(after.san(m) for m in after.legal_moves) == ["Kh2"] and target_name(after) is not None, "after Qg4 replies %s target %s" % ([after.san(m) for m in after.legal_moves], target_name(after)))

    # Longest start alternatives.
    longest = find_game(games, "kqk-knight-follow-illustrated-longest")
    start = longest["records"][0]
    add(set(start["permitted_san"]) == {"Qh1", "Qh8"} and start["matched"]["rule"] == "1.3", "longest start %s" % start["permitted_san"])
    add(len(longest["records"]) == 31 and longest["records"][-1]["checkmate"], "longest length %s mate %s" % (len(longest["records"]), longest["records"][-1]["checkmate"]))

    # Phase lengths inside the companion games.
    for game in games:
        run = []
        runs = []
        rule22 = 0
        phase2_moves = 0
        for rec in game["records"]:
            phase = int(rec["matched"]["rule"].split(".")[0]) if rec["matched"] else None
            if phase == 1:
                run.append(rec["matched"]["rule"])
            else:
                if run:
                    runs.append(run)
                run = []
            if phase == 2:
                phase2_moves += 1
                if rec["matched"]["rule"] == "2.2":
                    rule22 += 1
        if run:
            runs.append(run)
        for item in runs:
            add(len(item) <= 3, "%s phase-one run %s" % (game["name"], item))
        add(phase2_moves <= 3 and rule22 <= 2, "%s phase-two moves %s of which 2.2 %s" % (game["name"], phase2_moves, rule22))

    # Every 3.5 in the companion: is the queen already at knight distance?
    for game in games:
        for rec in game["records"]:
            if rec["matched"] and rec["matched"]["rule"] == "3.5":
                squares, _ = black_freedom(chess.Board(rec["fen_before"]))
                wk = chess.Board(rec["fen_before"]).king(chess.WHITE)
                inside = False
                cage, _ = cage_squares(chess.Board(rec["fen_before"]))
                if wk in cage:
                    inside = True
                add(
                    True,
                    "3.5 %s ply %s knight_before %s king_inside_cage %s cage %s size %s moves %s"
                    % (game["name"], rec["ply"], rec["knight_before"], inside, rec["cage_before"], rec["cage_size_before"], rec["permitted_san"]),
                )

    # Target versus two-square confinement on every White-to-move position in the games.
    mismatches = []
    for game in games:
        for rec in game["records"]:
            for label, fen in (("before", rec["fen_before"]), ("after-white", rec["fen_after_white"])):
                board = chess.Board(fen)
                squares, _ = black_freedom(board)
                confined = is_two_edge_confinement(squares)
                target = selector.target_cage_corner(board) is not None
                if confined != target:
                    mismatches.append("%s ply %s %s target %s confined %s squares %s" % (
                        game["name"], rec["ply"], label, target, confined, sorted(sq_name(s) for s in squares)
                    ))
    add(True, "companion positions where target and two-edge confinement disagree: %s" % (mismatches or "none"))
    return out


def cited_positions():
    """Re-check the positions cited in the stage-four reviews. Not a survey of starts."""
    lines = []
    lines.append(show_position("Neighbour-file start, confined, not a target", place("a1", "g1", "h8")))
    # Longest-game move 3: 3.5 while other knight moves keep a valid cage of another corner.
    board = chess.Board("8/8/8/8/8/4k3/6Q1/K7 w - - 4 3")
    lines.append(show_position("Longest game before move 3", board, ("phase", 2)))
    for uci in ("g2d5", "g2c2", "g2g4", "g2f1"):
        probe = board.copy()
        probe.push(chess.Move.from_uci(uci))
        lines.append(
            "  %s -> cage %s target %s king-outside-block %s"
            % (uci, corner_name(probe), target_name(probe), _king_outside_block(probe))
        )
    return "\n".join(lines)


def _king_outside_block(board):
    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    black = board.king(chess.BLACK)
    white = board.king(chess.WHITE)
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    bf, br = chess.square_file(black), chess.square_rank(black)
    if bf == qf or br == qr:
        return False
    cf = 0 if bf < qf else 7
    cr = 0 if br < qr else 7
    wf, wr = chess.square_file(white), chess.square_rank(white)
    inside = min(qf, cf) <= wf <= max(qf, cf) and min(qr, cr) <= wr <= max(qr, cr)
    return not inside


def main(argv):
    root = argv[1] if len(argv) > 1 else "/tmp/kqk-written/companion"
    games = load_games(root)
    print("GAMES %s" % len(games))
    fail_games = 0
    for game in games:
        status = "OK" if not game["problems"] else "FAIL"
        if game["problems"]:
            fail_games += 1
        rules = " ".join(game["rules"])
        print("%s %s moves %s result %s" % (status, game["name"], len(game["records"]), game["headers"].get("Result")))
        print("  rules %s" % rules)
        if game["problems"]:
            for problem in game["problems"]:
                print("  PROBLEM %s" % problem)
        for rec in game["records"]:
            rule = rec["matched"]["rule"] if rec["matched"] else "-"
            print(
                "  %02d %-8s %-6s mem=%s next=%s cage %s->%s target %s->%s knight %s alts %s"
                % (
                    rec["ply"],
                    rec["san"],
                    rule,
                    rec["memory"],
                    rec["next_memory"],
                    rec["cage_before"],
                    rec["cage_after"],
                    rec["target_before"],
                    rec["target_after"],
                    rec["knight_before"],
                    rec["permitted_san"],
                )
            )
    print("GAME FAILURES %s" % fail_games)
    print("\nPROSE LINES")
    prose = prose_line_checks(games)
    if not prose:
        print("OK all listed complete lines match their PGNs")
    for item in prose:
        print("FAIL " + item)
    print("\nCLAIMS")
    for status, text in claim_checks(games):
        print(status, text)
    print("\nDIAGRAMS")
    diagram_fail = 0
    for name, problems, where, _diagram in check_diagrams(root, games):
        if problems:
            diagram_fail += 1
            print("FAIL %s at %s" % (name, where))
            for problem in problems:
                print("  %s" % problem)
        else:
            print("OK %s at %s" % (name, where))
    print("DIAGRAM FAILURES %s" % diagram_fail)
    print("\n" + cited_positions())
    # Comments that assert only / also, so the review can see the wording next to the set.
    print("\nONLY-OR-ALSO COMMENTS")
    for game in games:
        for rec in game["records"]:
            if re.search(r"\bonly\b|\balso permitted\b|\bare permitted\b|\ball five\b|\bboth\b", rec["comment"], re.I):
                sentence = re.sub(r"\s+", " ", rec["comment"]).strip()
                print("--- %s ply %s %s permits %s" % (game["name"], rec["ply"], rec["san"], rec["permitted_san"]))
                print(sentence[:500])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
