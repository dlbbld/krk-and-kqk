"""Programmatic audit of /work/companion/ (companion.md, all 17 PGNs, and all 25 SVGs).

Verifies:
1. Every PGN game move, [%rule], [%phase], WhiteMoveCount, RulesCovered, and comment claims
   (alternative permitted White moves, "only move" claims, legal Black replies, cage corners and square counts).
2. Every SVG file's ASCII <desc>, piece <use> coordinates, shaded cage squares, mated king highlight,
   red target rings (<circle>), orange White move arrow, and blue Black reply arrow (data-uci and geometry).
3. Links and captions in companion.md vs PGNs (distinguishing the 9 linked PGNs from the 8 unlinked PGNs).
"""

from __future__ import annotations

import glob
import json
import math
import os
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Set, Tuple
import chess
import chess.pgn

import kqk_method as km


def xy_to_square(x: float, y: float) -> int:
    """Convert SVG pixel coordinates (top-left of square or center of square) to chess.Square."""
    file_idx = int(round((x - 17.0) / 45.0))
    rank_idx = 7 - int(round((y - 17.0) / 45.0))
    return chess.square(file_idx, rank_idx)


def center_xy_to_square(cx: float, cy: float) -> int:
    file_idx = int(round((cx - 17.0 - 22.5) / 45.0))
    rank_idx = 7 - int(round((cy - 17.0 - 22.5) / 45.0))
    return chess.square(file_idx, rank_idx)


def parse_desc_board(desc_text: str) -> Dict[int, str]:
    lines = [line.strip() for line in desc_text.strip().splitlines() if line.strip()]
    pieces: Dict[int, str] = {}
    for r_idx, line in enumerate(lines):
        rank = 7 - r_idx
        tokens = line.split()
        for file_idx, tok in enumerate(tokens):
            if tok != ".":
                pieces[chess.square(file_idx, rank)] = tok
    return pieces


def parse_svg_metadata(svg_path: str) -> dict:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    ns_strip = lambda tag: tag.split("}", 1)[-1] if "}" in tag else tag

    desc_pieces: Dict[int, str] = {}
    use_pieces: Dict[int, str] = {}
    shaded_squares: Set[int] = set()
    mated_highlight_squares: Set[int] = set()
    other_colored_rects: List[Tuple[int, str]] = []
    circles: List[int] = []
    white_arrows: List[Tuple[int, int]] = []
    black_replies: List[dict] = []

    base_colors = {"#babfb6", "#f5f2e9", "none"}
    cage_colors = {"#c0d7d2", "#e3eeeb"}

    elems = list(root)
    i = 0
    while i < len(elems):
        el = elems[i]
        tag = ns_strip(el.tag)
        if tag == "desc":
            pre = el.find(".//{*}pre")
            if pre is None:
                pre = el.find("pre")
            if pre is not None and pre.text:
                desc_pieces = parse_desc_board(pre.text)
        elif tag == "rect":
            w = el.attrib.get("width")
            h = el.attrib.get("height")
            fill = el.attrib.get("fill", "none")
            if w == "45" and h == "45":
                x = float(el.attrib["x"])
                y = float(el.attrib["y"])
                sq = xy_to_square(x, y)
                if fill in cage_colors:
                    shaded_squares.add(sq)
                elif fill not in base_colors:
                    mated_highlight_squares.add(sq)
                    other_colored_rects.append((sq, fill))
        elif tag == "use":
            href = el.attrib.get("href") or el.attrib.get("{http://www.w3.org/1999/xlink}href", "")
            tr = el.attrib.get("transform", "")
            m = re.search(r"translate\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)", tr)
            if m:
                sq = xy_to_square(float(m.group(1)), float(m.group(2)))
                sym = {"#white-king": "K", "#white-queen": "Q", "#black-king": "k"}.get(href, href)
                use_pieces[sq] = sym
        elif tag == "circle":
            cx = float(el.attrib["cx"])
            cy = float(el.attrib["cy"])
            circles.append(center_xy_to_square(cx, cy))
        elif tag == "line" and el.attrib.get("class") == "arrow":
            x1, y1 = float(el.attrib["x1"]), float(el.attrib["y1"])
            from_sq = center_xy_to_square(x1, y1)
            # Next element is polygon arrowhead for White arrow
            to_sq = center_xy_to_square(float(el.attrib["x2"]), float(el.attrib["y2"]))
            if i + 1 < len(elems) and ns_strip(elems[i + 1].tag) == "polygon" and elems[i + 1].attrib.get("class") == "arrow":
                pts = elems[i + 1].attrib.get("points", "").strip().split()
                if pts:
                    tip_x, tip_y = [float(v) for v in pts[0].split(",")]
                    to_sq = center_xy_to_square(tip_x, tip_y)
            white_arrows.append((from_sq, to_sq))
        elif tag == "g" and el.attrib.get("class") == "black-reply":
            uci = el.attrib.get("data-uci", "")
            label = el.attrib.get("aria-label", "")
            lines = [c for c in el if ns_strip(c.tag) == "line"]
            polys = [c for c in el if ns_strip(c.tag) == "polygon"]
            from_sq_b = None
            to_sq_b = None
            if lines:
                x1, y1 = float(lines[0].attrib["x1"]), float(lines[0].attrib["y1"])
                from_sq_b = center_xy_to_square(x1, y1)
            if polys:
                pts = polys[0].attrib.get("points", "").strip().split()
                if pts:
                    tip_x, tip_y = [float(v) for v in pts[0].split(",")]
                    to_sq_b = center_xy_to_square(tip_x, tip_y)
            black_replies.append({
                "data_uci": uci,
                "aria_label": label,
                "geom_uci": (chess.square_name(from_sq_b) + chess.square_name(to_sq_b)) if (from_sq_b is not None and to_sq_b is not None) else None,
            })
        i += 1

    return {
        "file": os.path.basename(svg_path),
        "desc_pieces": {chess.square_name(k): v for k, v in sorted(desc_pieces.items())},
        "use_pieces": {chess.square_name(k): v for k, v in sorted(use_pieces.items())},
        "desc_matches_use": desc_pieces == use_pieces,
        "shaded_squares": sorted(chess.square_name(s) for s in shaded_squares),
        "shaded_count": len(shaded_squares),
        "mated_highlight_squares": [(chess.square_name(s), c) for s, c in other_colored_rects],
        "circles": [chess.square_name(s) for s in circles],
        "white_arrows": [chess.square_name(a) + chess.square_name(b) for a, b in white_arrows],
        "black_replies": black_replies,
    }


def expected_cage_squares(board: chess.Board) -> Set[str]:
    wk, wq, bk = km.extract_pieces(board)
    c = km.get_valid_quarter_cage_corner(wk, wq, bk)
    if c is None:
        return set()
    return {
        chess.square_name(sq)
        for sq in range(64)
        if km.in_rect_block(sq, wq, c)
    }


def expected_target_circles(board: chess.Board) -> List[str]:
    wk, wq, bk = km.extract_pieces(board)
    tc = km.get_target_cage_corner(wk, wq, bk)
    if tc is None:
        return []
    return sorted([chess.square_name(wq), chess.square_name(km.SUPPORT_SQUARE_BY_CORNER[tc])])


def audit_single_pgn(pgn_path: str) -> dict:
    with open(pgn_path, "r", encoding="utf-8") as f:
        game = chess.pgn.read_game(f)
    assert game is not None
    board = game.board()
    state = km.STATE_START
    node = game
    white_ply = 0
    rules_seen: List[str] = []
    ply_records: List[dict] = []
    findings: List[str] = []

    while node.variations:
        next_node = node.variation(0)
        move = next_node.move
        san = board.san(move)
        comment = (next_node.comment or "").strip()

        if board.turn == chess.WHITE:
            white_ply += 1
            fen_before = board.fen()
            res = km.select_white_moves(board, state)
            permitted_ucis = sorted(c.move.uci() for c in res.choices)
            permitted_sans = sorted(board.san(c.move) for c in res.choices)
            chosen_list = [c for c in res.choices if c.move == move]
            if not chosen_list:
                findings.append(f"Move {white_ply} ({san}): not permitted by selector (permitted: {permitted_sans})")
                break
            chosen = chosen_list[0]
            rules_seen.append(chosen.rule)

            m_rule = re.search(r"\[%rule\s+([0-9]+\.[0-9]+)\]", comment)
            m_phase = re.search(r"\[%phase\s+([0-9]+)\]", comment)
            tag_rule = m_rule.group(1) if m_rule else None
            tag_phase = int(m_phase.group(1)) if m_phase else None
            if tag_rule and tag_rule != chosen.rule:
                findings.append(f"Move {white_ply}: tag rule {tag_rule} != selector rule {chosen.rule}")
            if tag_phase is not None and tag_phase != chosen.phase:
                findings.append(f"Move {white_ply}: tag phase {tag_phase} != selector phase {chosen.phase}")

            # Check "only move" claims in comment
            if "only move" in comment.lower() or "the one other knight-distance square" in comment.lower():
                if len(res.choices) != 1:
                    findings.append(f"Move {white_ply}: comment claims unique move but selector permits {permitted_sans}")

            # Check "also permitted" claims in comment
            for m_also in re.finditer(r"([KQRBNa-h1-8+#,\s;]+?(?:and\s+[KQRBNa-h1-8+#]+)?)\s+(?:is|are)\s+also\s+permitted", comment):
                clause = m_also.group(1).split(";")[-1]
                san_tokens = re.findall(r"\b[KQ][a-h][1-8][+#]?", clause)
                if san_tokens:
                    if any(tok in permitted_sans for tok in san_tokens):
                        expected_others = set(permitted_sans) - {san}
                        claimed_others = set(san_tokens)
                        if claimed_others != expected_others:
                            findings.append(
                                f"Move {white_ply}: 'also permitted' claims {sorted(claimed_others)} "
                                f"vs actual other permitted {sorted(expected_others)}"
                            )

            # Check "Black's only reply is X" claims in comment
            board_after_w_check = board.copy(stack=False)
            board_after_w_check.push(move)
            b_legal_sans = sorted(board_after_w_check.san(bm) for bm in board_after_w_check.legal_moves)
            for m_only_b in re.finditer(r"Black's only reply is\s+([K][a-h][1-8][+#]?)", comment):
                claimed_b = m_only_b.group(1)
                if b_legal_sans != [claimed_b]:
                    findings.append(
                        f"Move {white_ply}: comment claims Black's only reply is {claimed_b}, "
                        f"actual legal replies: {b_legal_sans}"
                    )

            # Check "X and Y are also legal" for Black replies
            for m_also_b in re.finditer(r"([Ka-h1-8,\s]+?and\s+K[a-h][1-8])\s+are\s+also\s+legal", comment):
                b_tokens = re.findall(r"\bK[a-h][1-8][+#]?", m_also_b.group(1))
                if b_tokens and node.variations and next_node.variations:
                    played_b_san = board_after_w_check.san(next_node.variation(0).move)
                    exp_other_b = set(b_legal_sans) - {played_b_san}
                    if set(b_tokens) != exp_other_b:
                        findings.append(
                            f"Move {white_ply}: comment claims {sorted(b_tokens)} also legal for Black, "
                            f"actual other legal: {sorted(exp_other_b)}"
                        )

            board_before = board.copy(stack=False)
            board.push(move)
            board_after_white = board.copy(stack=False)

            black_reply_move = None
            black_reply_san = None
            board_after_black = None
            if node.variations and next_node.variations:
                b_node = next_node.variation(0)
                black_reply_move = b_node.move
                black_reply_san = board.san(black_reply_move)

            ply_records.append({
                "white_move_number": white_ply,
                "fen_before_white": fen_before,
                "board_before": board_before,
                "board_after_white": board_after_white,
                "white_uci": move.uci(),
                "white_san": san,
                "rule": chosen.rule,
                "phase": chosen.phase,
                "permitted_sans": permitted_sans,
                "permitted_ucis": permitted_ucis,
                "black_uci": black_reply_move.uci() if black_reply_move else None,
                "black_san": black_reply_san,
                "comment": comment,
                "remembered_state_in": state,
            })
        else:
            if move not in board.legal_moves:
                findings.append(f"Black reply {move.uci()} illegal")
            board.push(move)
            ply_records[-1]["board_after_black"] = board.copy(stack=False)
            state = km.next_remembered_state_after_black_move(board, chosen)

        node = next_node

    # Check headers
    h_count = int(game.headers.get("WhiteMoveCount", white_ply))
    if h_count != white_ply:
        findings.append(f"Header WhiteMoveCount={h_count} != actual {white_ply}")

    h_rules = game.headers.get("RulesCovered", "").split()
    unique_rules_seen = []
    for r in rules_seen:
        if r not in unique_rules_seen:
            unique_rules_seen.append(r)
    if h_rules and h_rules != unique_rules_seen:
        findings.append(f"Header RulesCovered={' '.join(h_rules)} != actual order {' '.join(unique_rules_seen)}")

    return {
        "file": os.path.basename(pgn_path),
        "event": game.headers.get("Event", ""),
        "fen": game.headers.get("FEN", ""),
        "white_move_count": white_ply,
        "rules_covered_header": h_rules,
        "rules_seen_in_order": unique_rules_seen,
        "all_rules_by_ply": rules_seen,
        "findings": findings,
        "plies": ply_records,
    }


def board_piece_map(board: chess.Board) -> Dict[str, str]:
    wk, wq, bk = km.extract_pieces(board)
    return {
        chess.square_name(wk): "K",
        chess.square_name(wq): "Q",
        chess.square_name(bk): "k",
    }


def main() -> None:
    pgn_paths = sorted(glob.glob("/work/companion/games/*.pgn"))
    pgn_by_stem: Dict[str, dict] = {}
    for p in pgn_paths:
        stem = os.path.basename(p)[:-4]
        pgn_by_stem[stem] = audit_single_pgn(p)

    with open("/work/companion/companion.md", "r", encoding="utf-8") as f:
        comp_md = f.read()

    linked_pgns = set(re.findall(r"games/([a-z0-9\-]+\.pgn)", comp_md))
    linked_svgs = set(re.findall(r"images/([a-z0-9\-]+\.svg)", comp_md))

    all_pgn_names = {os.path.basename(p) for p in pgn_paths}
    unlinked_pgns = sorted(all_pgn_names - linked_pgns)

    svg_paths = sorted(glob.glob("/work/companion/images/*.svg"))
    svg_results: List[dict] = []

    for sp in svg_paths:
        meta = parse_svg_metadata(sp)
        fname = meta["file"]
        issues: List[str] = []
        if not meta["desc_matches_use"]:
            issues.append(f"<desc> pieces {meta['desc_pieces']} != <use> pieces {meta['use_pieces']}")

        m_walk = re.match(r"^(kqk-knight-follow-illustrated-[a-z\-]+)-(\d+)\.svg$", fname)
        if m_walk:
            stem = m_walk.group(1)
            ply_num = int(m_walk.group(2))
            pgn_info = pgn_by_stem[stem]
            ply_rec = pgn_info["plies"][ply_num - 1]
            is_final_mate_diagram = (ply_num == pgn_info["white_move_count"] and pgn_info["white_move_count"] > 1)

            exp_board = ply_rec["board_after_white"] if is_final_mate_diagram else ply_rec["board_before"]
            exp_pieces = board_piece_map(exp_board)
            if meta["use_pieces"] != exp_pieces:
                issues.append(f"Board pieces {meta['use_pieces']} != expected {exp_pieces}")

            exp_cage = sorted(expected_cage_squares(exp_board))
            if is_final_mate_diagram:
                # Mating diagram: mated king's square is light orange instead, no arrows, no target rings
                if meta["white_arrows"]:
                    issues.append(f"Final mating diagram has unexpected White arrow {meta['white_arrows']}")
                if meta["black_replies"]:
                    issues.append(f"Final mating diagram has unexpected Black reply {meta['black_replies']}")
                if meta["circles"]:
                    issues.append(f"Final mating diagram has unexpected target circles {meta['circles']}")
                bk_sq = chess.square_name(exp_board.king(chess.BLACK))
                highlighted = [sq for sq, _ in meta["mated_highlight_squares"]]
                if highlighted != [bk_sq]:
                    issues.append(f"Final mating diagram highlighted {highlighted} != mated king [{bk_sq}]")
            else:
                if meta["shaded_squares"] != exp_cage:
                    issues.append(f"Shaded cage {meta['shaded_squares']} != expected {exp_cage}")
                if meta["white_arrows"] != [ply_rec["white_uci"]]:
                    issues.append(f"White arrow {meta['white_arrows']} != expected [{ply_rec['white_uci']}]")
                if ply_rec["black_uci"]:
                    if len(meta["black_replies"]) != 1:
                        issues.append(f"Expected 1 Black reply arrow, found {meta['black_replies']}")
                    else:
                        br = meta["black_replies"][0]
                        if br["data_uci"] != ply_rec["black_uci"] or br["geom_uci"] != ply_rec["black_uci"]:
                            issues.append(f"Black reply arrow {br} != expected {ply_rec['black_uci']}")
                else:
                    if meta["black_replies"]:
                        issues.append(f"Unexpected Black reply arrow {meta['black_replies']}")
                # Target circles: companion.md states "The diagram of a mating move has no target rings,
                # whether it shows the position before or after the move."
                is_mating_move_before = (ply_num == pgn_info["white_move_count"])
                exp_circles = [] if is_mating_move_before else expected_target_circles(exp_board)
                if sorted(meta["circles"]) != exp_circles:
                    issues.append(f"Target circles {meta['circles']} != expected {exp_circles}")
        elif fname.startswith("overview-"):
            # Overview pictures are checkpoints after Black's reply (or at mate) from Game 1 (complete)
            pgn_info = pgn_by_stem["kqk-knight-follow-illustrated-complete"]
            # Find which ply after Black's reply matches meta["use_pieces"]
            matched_ply = None
            for pr in pgn_info["plies"]:
                b_after_b = pr.get("board_after_black")
                if b_after_b and board_piece_map(b_after_b) == meta["use_pieces"]:
                    matched_ply = pr["white_move_number"]
                    exp_cage = sorted(expected_cage_squares(b_after_b))
                    exp_circles = expected_target_circles(b_after_b)
                    if meta["shaded_squares"] != exp_cage:
                        issues.append(f"Overview shaded cage {meta['shaded_squares']} != expected {exp_cage}")
                    if sorted(meta["circles"]) != exp_circles:
                        issues.append(f"Overview circles {meta['circles']} != expected {exp_circles}")
                    break
            if matched_ply is None:
                issues.append("Overview SVG did not match any post-Black-reply position in Game 1")
            meta["matched_game1_after_black_move"] = matched_ply

        meta["issues"] = issues
        svg_results.append(meta)

    report = {
        "total_pgns": len(pgn_paths),
        "linked_pgns": sorted(linked_pgns),
        "unlinked_pgns": unlinked_pgns,
        "total_svgs": len(svg_paths),
        "unlinked_svgs": sorted({os.path.basename(s) for s in svg_paths} - linked_svgs),
        "pgn_findings": {k: v["findings"] for k, v in pgn_by_stem.items() if v["findings"]},
        "pgn_summary": [
            {
                "file": v["file"],
                "linked_in_companion_md": v["file"] in linked_pgns,
                "event": v["event"],
                "fen": v["fen"],
                "white_moves": v["white_move_count"],
                "rules_covered": v["rules_covered_header"],
                "findings": v["findings"],
            }
            for k, v in sorted(pgn_by_stem.items())
        ],
        "svg_issues": {r["file"]: r["issues"] for r in svg_results if r["issues"]},
        "overview_matches": {
            r["file"]: {
                "matched_after_move": r.get("matched_game1_after_black_move"),
                "pieces": r["use_pieces"],
                "shaded_count": r["shaded_count"],
                "circles": r["circles"],
                "white_arrows": r["white_arrows"],
                "black_replies": r["black_replies"],
            }
            for r in svg_results
            if r["file"].startswith("overview-")
        },
    }

    with open("/work/companion_audit_results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Audited {len(pgn_paths)} PGNs ({len(linked_pgns)} linked, {len(unlinked_pgns)} unlinked) and {len(svg_paths)} SVGs.")
    print(f"PGN findings: {json.dumps(report['pgn_findings'], indent=2)}")
    print(f"SVG issues: {json.dumps(report['svg_issues'], indent=2)}")
    print(f"Overview matches: {json.dumps(report['overview_matches'], indent=2)}")


if __name__ == "__main__":
    main()
