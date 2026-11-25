#!/usr/bin/env python3
"""
Verification of:
1. All 34 worked examples and inline prose examples in /work/method.md.
2. All 9 annotated games in /work/companion/games/*.pgn.
3. All 42 SVG diagrams in /work/companion/images/*.svg (pieces in <desc><pre>
   and <use>, arrows, shaded cage squares, check highlight squares, and green
   target circles).
4. Factual claims in /work/companion/companion.md and PGN comments.
"""

from __future__ import annotations

import os
import re
import sys
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Set, Tuple

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
if WORK_DIR not in sys.path:
    sys.path.insert(0, WORK_DIR)

import chess
import chess.pgn

from krk_method import (
    MethodState,
    file_cage_depth,
    get_krk_squares,
    get_permitted_moves,
    in_opposition,
    is_corner,
    is_on_king_free_edge_line,
    king_approach_square_file,
    king_approach_square_rank,
    rank_cage_depth,
)


def parse_method_examples(method_path: str) -> List[Dict]:
    """Parse all worked '**Example — ...**' blocks from /work/method.md."""
    with open(method_path, "r", encoding="utf-8") as f:
        text = f.read()

    pattern = re.compile(
        r"\*\*Example — ([^*]+)\*\*\n\n"
        r"(.*?)\n\n"
        r"(?:Following \*\*(rank|file) instructions\*\*\.\s*)?"
        r"White king ([A-H][1-8]), White rook ([A-H][1-8]), Black king ([A-H][1-8])\.\n\n"
        r'\[FEN "([^"]+)"\]\.\n\n'
        r"White (?:plays|may play) ([^\n]+)\.",
        re.DOTALL,
    )
    examples = []
    for m in pattern.finditer(text):
        title = m.group(1).strip()
        desc = m.group(2).strip()
        axis = m.group(3)
        wk_str, wr_str, bk_str = m.group(4), m.group(5), m.group(6)
        fen = m.group(7).strip()
        moves_raw = m.group(8)
        moves_san = re.findall(r"\*\*([^*]+)\*\*", moves_raw)
        rule_prefix = title.split(":")[0].strip()
        examples.append(
            {
                "title": title,
                "rule": rule_prefix,
                "desc": desc,
                "axis": axis,
                "wk": wk_str.lower(),
                "wr": wr_str.lower(),
                "bk": bk_str.lower(),
                "fen": fen,
                "expected_san": moves_san,
            }
        )
    return examples


def verify_method_examples(method_path: str) -> List[str]:
    """Verify all 34 worked examples and inline prose examples in /work/method.md."""
    examples = parse_method_examples(method_path)
    issues: List[str] = []
    print(f"Found {len(examples)} worked examples in method.md.")
    for ex in examples:
        board = chess.Board(ex["fen"])
        wk, wr, bk = get_krk_squares(board)
        if chess.square_name(wk) != ex["wk"]:
            issues.append(f"{ex['title']}: FEN wk {chess.square_name(wk)} != {ex['wk']}")
        if chess.square_name(wr) != ex["wr"]:
            issues.append(f"{ex['title']}: FEN wr {chess.square_name(wr)} != {ex['wr']}")
        if chess.square_name(bk) != ex["bk"]:
            issues.append(f"{ex['title']}: FEN bk {chess.square_name(bk)} != {ex['bk']}")

        if ex["axis"] == "rank":
            state = MethodState(pointer="2.R1", direction="rank")
        elif ex["axis"] == "file":
            state = MethodState(pointer="2.F1", direction="file")
        else:
            state = MethodState(pointer="START", direction=None)

        res = get_permitted_moves(board, state)
        if res.gaps:
            issues.append(f"{ex['title']}: unexpected gap {res.gaps}")
            continue
        actual_san = sorted(board.san(sm.move) for sm in res.moves)
        expected_san = sorted(ex["expected_san"])
        actual_rules = set(sm.rule for sm in res.moves)
        if actual_san != expected_san:
            issues.append(
                f"{ex['title']}: expected moves {expected_san}, got {actual_san}"
            )
        if actual_rules != {ex["rule"]}:
            issues.append(
                f"{ex['title']}: expected rule {ex['rule']}, got {actual_rules}"
            )

    inline_cases = [
        ("8/8/8/2R5/2K5/8/1k6/8 w - - 0 1", "START", None, ["Ra5", "Rc8", "Rh5"], "1.2"),
        ("8/8/8/8/8/8/5R2/k1K5 w - - 0 1", "START", None, ["Rf3"], "0.2"),
        ("8/8/8/1R6/8/K7/8/k7 w - - 0 1", "START", None, ["Rc5"], "0.1"),
        ("8/8/8/8/8/4k3/1R6/K7 w - - 0 1", "START", None, ["Kb1", "Rc2"], "2.R6/2.F1"),
        ("8/8/8/8/8/2k5/R7/2K5 w - - 0 1", "2.R1", "rank", ["Ra3+"], "2.R4"),
        ("8/8/8/8/1k6/R7/8/2K5 w - - 0 1", "2.R1", "rank", ["Rh3"], "2.R3"),
        ("8/8/8/8/8/K1k5/8/1R6 w - - 0 1", "2.F1", "file", ["Rc1+"], "2.F4"),
        ("8/8/8/8/8/K7/3k4/2R5 w - - 0 1", "2.F1", "file", ["Rc8"], "2.F3"),
    ]
    for fen, ptr, direction, exp_moves, desc_rule in inline_cases:
        b = chess.Board(fen)
        st = MethodState(pointer=ptr, direction=direction)
        r = get_permitted_moves(b, st)
        got = sorted(b.san(m.move) for m in r.moves)
        if got != sorted(exp_moves):
            issues.append(
                f"Inline prose ({desc_rule} {fen}): expected {exp_moves}, got {got}"
            )

    return issues


def verify_companion_games(games_dir: str) -> Tuple[List[str], Dict[str, List[Dict]]]:
    """
    Replay all 9 PGN games in /work/companion/games/ and record ply-by-ply
    states for SVG diagram verification.
    """
    issues: List[str] = []
    game_records: Dict[str, List[Dict]] = {}
    pgn_files = sorted(f for f in os.listdir(games_dir) if f.endswith(".pgn"))
    print(f"Found {len(pgn_files)} PGN games in {games_dir}.")

    for fname in pgn_files:
        fpath = os.path.join(games_dir, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            game = chess.pgn.read_game(f)
        if game is None:
            issues.append(f"{fname}: failed to read PGN game")
            continue

        board = game.board()
        state = MethodState(pointer="START", direction=None)
        node = game
        move_steps: List[Dict] = []
        white_move_no = 0

        while node.variations:
            next_node = node.variation(0)
            mv = next_node.move
            comment = next_node.comment or ""

            if board.turn == chess.WHITE:
                white_move_no += 1
                board_before_white = board.copy()
                state_before_white = state
                res = get_permitted_moves(board, state)
                if res.gaps:
                    issues.append(
                        f"{fname} move {white_move_no}: instruction gap {res.gaps}"
                    )
                matching = [sm for sm in res.moves if sm.move == mv]
                if not matching:
                    permitted_san = [board.san(sm.move) for sm in res.moves]
                    issues.append(
                        f"{fname} move {white_move_no}: played {board.san(mv)}, "
                        f"not in permitted moves {permitted_san} (state={state})"
                    )
                    break

                rule_m = re.search(r"\[%rule\s+([^\]]+)\]", comment)
                phase_m = re.search(r"\[%phase\s+([^\]]+)\]", comment)
                pgn_rule = rule_m.group(1).strip() if rule_m else None
                pgn_phase = int(phase_m.group(1).strip()) if phase_m else None

                sm = matching[0]
                for cand in matching:
                    if cand.companion_rule == pgn_rule:
                        sm = cand
                        break

                if pgn_rule != sm.companion_rule:
                    issues.append(
                        f"{fname} move {white_move_no} ({board.san(mv)}): "
                        f"PGN [%rule {pgn_rule}] != implementation {sm.companion_rule}"
                    )
                if pgn_phase != sm.phase:
                    issues.append(
                        f"{fname} move {white_move_no} ({board.san(mv)}): "
                        f"PGN [%phase {pgn_phase}] != implementation {sm.phase}"
                    )

                clean_comment = re.sub(r"\[%[^\]]+\]\s*", "", comment).strip()
                san_white = board.san(mv)
                board.push(mv)
                state = sm.next_state

                step_info = {
                    "move_no": white_move_no,
                    "board_before_white": board_before_white,
                    "board_after_white": board.copy(),
                    "board_after_black": None,
                    "white_move": mv,
                    "white_san": san_white,
                    "black_move": None,
                    "black_san": None,
                    "rule": sm.rule,
                    "companion_rule": sm.companion_rule,
                    "phase": sm.phase,
                    "state_before": state_before_white,
                    "state_after_white": state,
                    "comment": clean_comment,
                    "all_permitted_moves": [m.move for m in res.moves],
                    "all_selected": list(res.moves),
                }
                move_steps.append(step_info)
            else:
                if mv not in board.legal_moves:
                    issues.append(
                        f"{fname} move {white_move_no}...: illegal Black move {mv}"
                    )
                    break
                move_steps[-1]["black_move"] = mv
                move_steps[-1]["black_san"] = board.san(mv)
                board.push(mv)
                move_steps[-1]["board_after_black"] = board.copy()

            node = next_node

        for st_info in move_steps:
            _check_comment_claims(fname, st_info, issues)

        if not board.is_checkmate():
            issues.append(f"{fname}: game did not end in checkmate (FEN={board.fen()})")
        if game.headers.get("Result") != "1-0":
            issues.append(
                f"{fname}: Result header is {game.headers.get('Result')}, expected 1-0"
            )

        game_records[fname[:-4]] = move_steps

    return issues, game_records


def _check_comment_claims(
    fname: str,
    step_info: Dict,
    issues: List[str],
) -> None:
    """Verify factual claims inside a PGN comment (depths, targets, uniqueness)."""
    move_no = step_info["move_no"]
    comment = step_info["comment"]
    board: chess.Board = step_info["board_before_white"]
    board_after_w: chess.Board = step_info["board_after_white"]
    board_after_b: Optional[chess.Board] = step_info["board_after_black"]

    wk, wr, bk = get_krk_squares(board)
    wk_w, wr_w, bk_w = get_krk_squares(board_after_w)
    depths_valid = {
        rank_cage_depth(wk, wr, bk),
        file_cage_depth(wk, wr, bk),
        rank_cage_depth(wk_w, wr_w, bk_w),
        file_cage_depth(wk_w, wr_w, bk_w),
    }
    if board_after_b is not None:
        wk_b, wr_b, bk_b = get_krk_squares(board_after_b)
        depths_valid.add(rank_cage_depth(wk_b, wr_b, bk_b))
        depths_valid.add(file_cage_depth(wk_b, wr_b, bk_b))

    word_to_int = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
    }
    for m in re.finditer(
        r"depth[- ](one|two|three|four|five|six|seven|\d+)", comment, re.I
    ):
        val_str = m.group(1).lower()
        claimed_depth = word_to_int.get(val_str) or int(val_str)
        if claimed_depth not in depths_valid:
            issues.append(
                f"{fname} move {move_no}: comment claims depth {claimed_depth} "
                f"('{comment}'), but valid depths are {depths_valid}"
            )

    kas_r = king_approach_square_rank(wr, bk)
    kas_f = king_approach_square_file(wr, bk)
    for m in re.finditer(
        r"king approach square(?:[^.:]*?)(?:is|:)\s*([a-h][1-8])", comment, re.I
    ):
        claimed_sq = chess.parse_square(m.group(1).lower())
        expected_kas = kas_r if step_info["rule"].startswith("2.R") else kas_f
        if claimed_sq != expected_kas:
            issues.append(
                f"{fname} move {move_no}: comment claims king approach square "
                f"{m.group(1)}, but computed "
                f"{chess.square_name(expected_kas) if expected_kas is not None else None}"
            )


def _xy_to_square(x: float, y: float) -> int:
    """Convert SVG square top-left (17 + file*45, 17 + (7-rank)*45) to chess.Square."""
    file_idx = int(round((x - 17.0) / 45.0))
    rank_idx = 7 - int(round((y - 17.0) / 45.0))
    return chess.square(file_idx, rank_idx)


def _center_to_square(cx: float, cy: float) -> int:
    """Convert SVG square center (39.5 + file*45, 39.5 + (7-rank)*45) to chess.Square."""
    file_idx = int(round((cx - 39.5) / 45.0))
    rank_idx = 7 - int(round((cy - 39.5) / 45.0))
    return chess.square(file_idx, rank_idx)


def _parse_desc_pre(pre_text: str) -> Dict[str, int]:
    """Parse 8x8 ASCII board in <desc><pre> and return {'K': sq, 'R': sq, 'k': sq}."""
    lines = [ln.strip() for ln in pre_text.strip().splitlines() if ln.strip()]
    pieces: Dict[str, int] = {}
    for row_idx, ln in enumerate(lines):
        cells = ln.split()
        rank_idx = 7 - row_idx
        for file_idx, ch in enumerate(cells):
            if ch in ("K", "R", "k"):
                pieces[ch] = chess.square(file_idx, rank_idx)
    return pieces


def _expected_cage_squares(
    wk: int, wr: int, bk: int, direction: Optional[str]
) -> Set[int]:
    """Return the set of squares in the active half cage (if any)."""
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)
    wr_f, wr_r = chess.square_file(wr), chess.square_rank(wr)
    bk_f, bk_r = chess.square_file(bk), chess.square_rank(bk)

    squares: Set[int] = set()
    if direction == "rank" or (direction is None and rank_cage_depth(wk, wr, bk) is not None and file_cage_depth(wk, wr, bk) is None):
        if wk_r < wr_r < bk_r:
            for r in range(wr_r, 8):
                for f in range(8):
                    squares.add(chess.square(f, r))
        elif bk_r < wr_r < wk_r:
            for r in range(0, wr_r + 1):
                for f in range(8):
                    squares.add(chess.square(f, r))
    elif direction == "file" or (direction is None and file_cage_depth(wk, wr, bk) is not None and rank_cage_depth(wk, wr, bk) is None):
        if wk_f < wr_f < bk_f:
            for f in range(wr_f, 8):
                for r in range(8):
                    squares.add(chess.square(f, r))
        elif bk_f < wr_f < wk_f:
            for f in range(0, wr_f + 1):
                for r in range(8):
                    squares.add(chess.square(f, r))
    return squares


def verify_svg_diagrams(
    images_dir: str, game_records: Dict[str, List[Dict]]
) -> List[str]:
    """
    Parse all 42 SVG files in /work/companion/images/ and verify:
    1. <desc><pre> ASCII board matches <use> piece placements.
    2. For the 39 game diagrams:
       - Non-mating diagrams show the position before White's move, orange arrow
         for White's move, blue arrow for Black's reply, pale shading for the
         current cage, and green circle on 2.R6/2.R7/2.F6/2.F7.
       - Mating diagrams show the position AFTER White's mating move, orange
         arrow for White's mating move, no blue reply arrow, and check highlight
         on Black's king's square.
    3. For the 3 overview diagrams, verify against companion.md descriptions.
    """
    issues: List[str] = []
    svg_files = sorted(f for f in os.listdir(images_dir) if f.endswith(".svg"))
    print(f"Found {len(svg_files)} SVG diagrams in {images_dir}.")

    for fname in svg_files:
        fpath = os.path.join(images_dir, fname)
        tree = ET.parse(fpath)
        root = tree.getroot()
        ns = {"svg": "http://www.w3.org/2000/svg"}

        pre_el = root.find("svg:desc/svg:pre", ns)
        if pre_el is None or not pre_el.text:
            issues.append(f"{fname}: missing <desc><pre> board")
            continue
        desc_pieces = _parse_desc_pre(pre_el.text)

        use_pieces: Dict[str, int] = {}
        for use_el in root.findall("svg:use", ns):
            href = use_el.attrib.get("href") or use_el.attrib.get(
                "{http://www.w3.org/1999/xlink}href", ""
            )
            tr = use_el.attrib.get("transform", "")
            m_tr = re.match(r"translate\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)", tr)
            if m_tr:
                sq = _xy_to_square(float(m_tr.group(1)), float(m_tr.group(2)))
                if href == "#white-king":
                    use_pieces["K"] = sq
                elif href == "#white-rook":
                    use_pieces["R"] = sq
                elif href == "#black-king":
                    use_pieces["k"] = sq

        if desc_pieces != use_pieces:
            issues.append(
                f"{fname}: <desc><pre> pieces {desc_pieces} != <use> pieces {use_pieces}"
            )

        # Extract shaded cage squares (#c0d7d2 on dark, #e3eeeb on light)
        shaded_squares: Set[int] = set()
        check_squares: Set[int] = set()
        for r_el in root.findall("svg:rect", ns):
            fill = r_el.attrib.get("fill", "")
            if fill in ("#c0d7d2", "#e3eeeb"):
                sq = _xy_to_square(float(r_el.attrib["x"]), float(r_el.attrib["y"]))
                shaded_squares.add(sq)
            elif fill in ("#efc6ae", "#f4d4c2"):
                sq = _xy_to_square(float(r_el.attrib["x"]), float(r_el.attrib["y"]))
                check_squares.add(sq)

        # Extract green target circles (<circle ... class="circle" />)
        circles: List[int] = []
        for c_el in root.findall("svg:circle", ns):
            cx = float(c_el.attrib["cx"])
            cy = float(c_el.attrib["cy"])
            circles.append(_center_to_square(cx, cy))

        # Extract White orange arrows (<line ... stroke="#bc6525" class="arrow" />)
        orange_arrows = _extract_white_arrows(root)

        # Extract Black reply arrows (<g class="black-reply" data-uci="...">)
        blue_arrows: List[Tuple[int, int]] = []
        for g_el in root.findall("svg:g", ns):
            if g_el.attrib.get("class") == "black-reply":
                uci = g_el.attrib.get("data-uci", "")
                if len(uci) == 4:
                    blue_arrows.append(
                        (chess.parse_square(uci[:2]), chess.parse_square(uci[2:]))
                    )

        m_game = re.match(r"^(krk-half-illustrated-.+)-(\d+)\.svg$", fname)
        if not m_game:
            _verify_overview_svg(
                fname,
                desc_pieces,
                shaded_squares,
                check_squares,
                circles,
                orange_arrows,
                blue_arrows,
                issues,
            )
            continue

        game_key = m_game.group(1)
        step_idx = int(m_game.group(2)) - 1
        steps = game_records.get(game_key, [])
        if step_idx >= len(steps):
            issues.append(
                f"{fname}: step index {step_idx+1} out of range for {game_key}"
            )
            continue

        step = steps[step_idx]
        is_mating_step = step["black_move"] is None

        # Per companion.md line 20:
        # "Each walkthrough diagram is before White's decision... A mating
        # diagram shows the result after White's move, with no reply arrow."
        expected_board: chess.Board = (
            step["board_after_white"] if is_mating_step else step["board_before_white"]
        )
        wk, wr, bk = get_krk_squares(expected_board)
        expected_pieces = {"K": wk, "R": wr, "k": bk}
        if desc_pieces != expected_pieces:
            issues.append(
                f"{fname}: board mismatch with {game_key} move {step['move_no']}: "
                f"SVG={desc_pieces} vs expected={expected_pieces}"
            )

        # Check White orange arrow and Black blue reply arrow
        if not is_mating_step:
            expected_w_arrow = (
                step["white_move"].from_square,
                step["white_move"].to_square,
            )
            if orange_arrows != [expected_w_arrow]:
                issues.append(
                    f"{fname}: orange arrow {orange_arrows} != expected White move {expected_w_arrow}"
                )
            expected_b_arrow = (
                step["black_move"].from_square,
                step["black_move"].to_square,
            )
            if blue_arrows != [expected_b_arrow]:
                issues.append(
                    f"{fname}: blue arrow {blue_arrows} != expected Black move {expected_b_arrow}"
                )
        else:
            if orange_arrows or blue_arrows:
                issues.append(
                    f"{fname}: unexpected arrows ({orange_arrows}, {blue_arrows}) on mating diagram"
                )
            if check_squares != {bk}:
                issues.append(
                    f"{fname}: expected check square {{bk}} on mating diagram, got {check_squares}"
                )

        # Check green target ring:
        # "A green ring marks the approach or waiting target only when that rule uses it."
        wk_before, wr_before, bk_before = get_krk_squares(step["board_before_white"])
        if step["rule"] in ("2.R6", "2.R7"):
            expected_kas = king_approach_square_rank(wr_before, bk_before)
            if circles != [expected_kas]:
                issues.append(
                    f"{fname}: {step['rule']} green circle {circles} != expected KAS {[expected_kas]}"
                )
        elif step["rule"] in ("2.F6", "2.F7"):
            expected_kas = king_approach_square_file(wr_before, bk_before)
            if circles != [expected_kas]:
                issues.append(
                    f"{fname}: {step['rule']} green circle {circles} != expected KAS {[expected_kas]}"
                )
        else:
            if circles:
                issues.append(
                    f"{fname}: unexpected green circle {circles} on rule {step['companion_rule']}"
                )

        # Check pale shading for active half cage
        direction = (
            "rank"
            if step["rule"].startswith("2.R")
            else ("file" if step["rule"].startswith("2.F") else None)
        )
        if not is_mating_step:
            expected_shaded = _expected_cage_squares(wk, wr, bk, direction)
        else:
            # On 2.R4 / 2.F4 mating diagrams, the edge rank/file is shaded except for bk's check square
            if step["rule"] == "2.R4":
                expected_shaded = {
                    chess.square(f, chess.square_rank(bk)) for f in range(8)
                } - {bk}
            elif step["rule"] == "2.F4":
                expected_shaded = {
                    chess.square(chess.square_file(bk), r) for r in range(8)
                } - {bk}
            else:
                expected_shaded = set()
        if shaded_squares != expected_shaded:
            issues.append(
                f"{fname}: shaded cage squares count {len(shaded_squares)} != expected {len(expected_shaded)} (rule={step['companion_rule']})"
            )

    return issues


def _verify_overview_svg(
    fname: str,
    desc_pieces: Dict[str, int],
    shaded_squares: Set[int],
    check_squares: Set[int],
    circles: List[int],
    orange_arrows: List[Tuple[int, int]],
    blue_arrows: List[Tuple[int, int]],
    issues: List[str],
) -> None:
    """
    Verify overview-1.svg, overview-2.svg, overview-3.svg against companion.md:
    "The overview pictures are checkpoints after Black's reply (or at mate)."
    """
    wk, wr, bk = desc_pieces["K"], desc_pieces["R"], desc_pieces["k"]
    if fname == "overview-1.svg":
        # After Game 1 move 3... Ke2: Kc4, Rh3, ke2; rank cage depth 3 (ranks 1-3)
        if (wk, wr, bk) != (chess.C4, chess.H3, chess.E2):
            issues.append(f"{fname}: unexpected pieces {desc_pieces}")
        if shaded_squares != _expected_cage_squares(wk, wr, bk, "rank"):
            issues.append(f"{fname}: shaded squares mismatch for rank cage")
        if orange_arrows or blue_arrows or circles:
            issues.append(f"{fname}: unexpected arrows/circles on overview checkpoint")
    elif fname == "overview-2.svg":
        # After Game 1 move 8... Kd1: Ke4, Rb2, kd1; rank cage depth 2 (ranks 1-2)
        if (wk, wr, bk) != (chess.E4, chess.B2, chess.D1):
            issues.append(f"{fname}: unexpected pieces {desc_pieces}")
        if shaded_squares != _expected_cage_squares(wk, wr, bk, "rank"):
            issues.append(f"{fname}: shaded squares mismatch for rank cage")
        if orange_arrows or blue_arrows or circles:
            issues.append(f"{fname}: unexpected arrows/circles on overview checkpoint")
    elif fname == "overview-3.svg":
        # After Game 1 move 12 Rg1#: Ke3, Rg1, ke1; checkmate
        if (wk, wr, bk) != (chess.E3, chess.G1, chess.E1):
            issues.append(f"{fname}: unexpected pieces {desc_pieces}")
        if check_squares != {chess.E1}:
            issues.append(f"{fname}: expected check square e1, got {check_squares}")


def _extract_white_arrows(root: ET.Element) -> List[Tuple[int, int]]:
    children = list(root)
    arrows: List[Tuple[int, int]] = []
    for i, el in enumerate(children):
        if el.tag.endswith("line") and el.attrib.get("stroke") == "#bc6525":
            x1 = float(el.attrib["x1"])
            y1 = float(el.attrib["y1"])
            from_sq = _center_to_square(x1, y1)
            if i + 1 < len(children) and children[i + 1].tag.endswith("polygon"):
                pts = children[i + 1].attrib.get("points", "").strip().split()
                if pts:
                    tx, ty = map(float, pts[0].split(","))
                    to_sq = _center_to_square(tx, ty)
                    arrows.append((from_sq, to_sq))
    return arrows


def verify_companion_md_consistency(
    companion_md_path: str, game_records: Dict[str, List[Dict]]
) -> List[str]:
    """
    Verify that every move section in /work/companion/companion.md matches
    the PGN moves, rules, phases, and comments.
    """
    issues: List[str] = []
    with open(companion_md_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Map game number 1..9 in companion.md to PGN key
    game_map = {
        1: "krk-half-illustrated-rank",
        2: "krk-half-illustrated-file",
        3: "krk-half-illustrated-rank-retreat",
        4: "krk-half-illustrated-rank-refusal",
        5: "krk-half-illustrated-file-retreat",
        6: "krk-half-illustrated-file-refusal",
        7: "krk-half-illustrated-trap-rank",
        8: "krk-half-illustrated-trap",
        9: "krk-half-illustrated-corner",
    }

    pattern = re.compile(
        r"### Game (\d+), move (\d+): ([^\n]+)\n\n"
        r"\*\*Phase (\d+) - ([^:]+): ([^*]+)\*\*\n\n"
        r"!\[[^\]]*\]\(images/([^)]+)\)\n\n"
        r"([^\n]+)",
        re.MULTILINE,
    )
    matches = list(pattern.finditer(text))
    print(f"Found {len(matches)} walkthrough move sections in companion.md.")
    if len(matches) != 36:
        issues.append(f"Expected 36 walkthrough move sections in companion.md, found {len(matches)}")

    for m in matches:
        g_no = int(m.group(1))
        m_no = int(m.group(2))
        san_md = m.group(3).strip()
        phase_md = int(m.group(4))
        rule_md = m.group(5).strip()
        img_md = m.group(7).strip()
        caption_md = m.group(8).strip()

        g_key = game_map[g_no]
        step = game_records[g_key][m_no - 1]
        if san_md != step["white_san"]:
            issues.append(
                f"companion.md Game {g_no} move {m_no}: SAN {san_md} != PGN {step['white_san']}"
            )
        if phase_md != step["phase"]:
            issues.append(
                f"companion.md Game {g_no} move {m_no}: phase {phase_md} != PGN {step['phase']}"
            )
        if rule_md != step["companion_rule"]:
            issues.append(
                f"companion.md Game {g_no} move {m_no}: rule {rule_md} != PGN {step['companion_rule']}"
            )
        expected_img = f"{g_key}-{m_no:02d}.svg"
        if img_md != expected_img:
            issues.append(
                f"companion.md Game {g_no} move {m_no}: image {img_md} != {expected_img}"
            )
        if caption_md != step["comment"]:
            issues.append(
                f"companion.md Game {g_no} move {m_no}: caption '{caption_md}' != PGN comment '{step['comment']}'"
            )

    return issues


def main() -> int:
    method_path = os.path.join(WORK_DIR, "method.md")
    companion_md_path = os.path.join(WORK_DIR, "companion", "companion.md")
    games_dir = os.path.join(WORK_DIR, "companion", "games")
    images_dir = os.path.join(WORK_DIR, "companion", "images")

    ex_issues = verify_method_examples(method_path)
    print(f"Method worked examples issues: {len(ex_issues)}")
    for iss in ex_issues:
        print("  [METHOD EXAMPLE]", iss)

    game_issues, game_records = verify_companion_games(games_dir)
    print(f"Companion PGN games issues: {len(game_issues)}")
    for iss in game_issues:
        print("  [COMPANION PGN]", iss)

    svg_issues = verify_svg_diagrams(images_dir, game_records)
    print(f"Companion SVG diagrams issues: {len(svg_issues)}")
    for iss in svg_issues:
        print("  [COMPANION SVG]", iss)

    md_issues = verify_companion_md_consistency(companion_md_path, game_records)
    print(f"Companion markdown consistency issues: {len(md_issues)}")
    for iss in md_issues:
        print("  [COMPANION MD]", iss)

    return 1 if (ex_issues or game_issues or svg_issues or md_issues) else 0


if __name__ == "__main__":
    sys.exit(main())
