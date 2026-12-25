"""The King-Pursuit instructions, their checker and python-chess against each other.

Every example, game table, figure and (*) mark in the instructions must agree with the checker. The lines
Daniel approved must be permitted in all eight orientations. The check of every start is the checker itself.
"""
from pathlib import Path
import re
import sys
import unittest

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/checks"))
import krk_king_pursuit_method as method

TEXT = (ROOT / "docs/methods/krk-king-pursuit-method.md").read_text(encoding="utf-8")
RULES = TEXT[TEXT.index("## Playing instructions"):TEXT.index("## Explanations")]
FEN = r'\[FEN "([^"]+)"\]\.'

# Daniel's lines from the decision log and the drafts of December 2026, with the start of each.
LINES = {
    "Ka1 Rd1 Kb3": [
        "Rc1 Ka4 Ka2 Kb4 Rc2 Ka4 Rb2 Ka5 Ka3 Ka6 Ka4 Ka7 Ka5 Ka8 Kb6 Kb8 Rc2 Ka8 Rc8#"],
    "Ka1 Rd1 Kc2": [
        "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 Kd3 Kb2 Kd2 Rh3 Ke2 Kc1 Ke1 Rh2 Kf1 Kd1 Kg1 Ra2 Kf1 Rb2 Kg1 Ke1 Kh1 "
        "Kf2 Kh2 Rb3 Kh1 Rh3#",
        "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 Kb3 Kd2 Kb2 Rh3",
        "Rh1 Kc3 Rh4 Kb3 Kb1 Kc3 Kc1 Kd3 Kb2 Kd2 Rh3 Kd1 Rh2 Ke1 Kc1"],
    "Kb1 Rf8 Kb3": [
        "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 Kb8 Kb5 Ka8 Ka6 Kb8 Rc2 Ka8 Rc8#",
        "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 Kb8 Kb5 Ka8 Kb6",
        "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 Kb8 Kb5 Kb7 Rc2",
        "Rc8 Kb4 Kb2 Kb5 Kb3 Kb6 Kb4 Kb7 Rc1 Kb8 Kb5 Ka7 Ka5",
        "Rc8 Ka3 Ka1 Kb3 Rc1 Ka4 Ka2 Kb4 Rc2 Ka5 Rb2"],
    "Ka1 Rd1 Ke2": [
        "Rd4 Ke3 Ra4 Kd2 Ra3 Kc2 Rh3 Kd2 Kb1 Ke2 Kc1 Ke1 Rh2 Kf1 Ra2 Ke1 Rb2 Kf1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 "
        "Rb3 Kh1 Rh3#",
        "Rd4 Ke3 Ra4 Kd2 Ra3 Kc2 Rh3 Kc1 Rh2 Kd1 Kb1"],
    "Kb1 Ra1 Kc4": [
        "Kc2 Kb4 Rd1 Kc4 Rd2 Kb4 Kb2 Kc4 Rd1 Kb4 Rc1",
        "Kc2 Kb5 Rd1"],
    "Ka1 Rg1 Kf2": [
        "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke1 Ra2 Kd1 Rb2 Ke1 Kc1 Kf1 Kd1 Kg1 Ke1 Kh1 "
        "Kf2 Kh2 Rb3 Kh1 Rh3#",
        "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1 Kf1 Ra2 Ke1 Rb2 Kf1 Kd1 Kg1 Ke1 Kh1 "
        "Kf2 Kh2 Rb3 Kh1 Rh3#",
        "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1 Kf2 Kd1 Kg2 Ke1 Kg1 Ra2 Kh1 Kf2 Kh2 "
        "Ra3 Kh1 Rh3#",
        "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1 Kf2 Kd1 Kg2 Ke1 Kh1 Kf2 Kh2 Rb3 Kh1 "
        "Rh3#",
        "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1 Kf2 Kd1 Kg2 Ke1 Kh2 Kf2 Kh1 Rh3#",
        "Rg4 Kf3 Ra4 Kg3 Kb2 Kf3 Kc2 Ke3 Rb4 Kf2 Rb3 Ke2 Ra3 Ke1 Kc1 Ke2 Rb3 Kf1 Kd1 Kf2 Ra3 Kg1 Ke1 Kg2 "
        "Rb3 Kg1 Rb2 Kh1 Kf2 Kh2 Rb3 Kh1 Rh3#",
        "Rg4 Kf3 Ra4 Ke3 Kb2 Kd3 Rb4 Ke3 Kc2",
        "Rg4 Kf3 Ra4 Ke3 Kb2 Ke2 Ra3 Kd2 Rb3 Kd1 Kb1 Kd2 Ra3 Ke2 Kc1 Ke1 Ra2",
        "Rg4 Kf1 Rg3"],
    "Kc1 Ra4 Kb5": ["Rd4 Kc5 Rd1", "Rd4 Kb6 Kb2"],
    "Kb1 Re3 Kd4": [
        "Re8 Kd3 Kc1 Kd4 Kc2 Kd5 Kc3 Kd6 Kc4 Kd7 Re1 Kd6 Re2 Kd7 Kc5 Kc7 Rd2 Kc8 Kb6 Kb8 Rd8#",
        "Re8 Kd3 Kc1 Kd4 Kc2 Kd5 Kc3 Kd6 Kc4 Kd7 Re1 Kd6 Re2 Kd7 Kc5 Kc7 Rd2 Kb7",
        "Re8 Kd3 Kc1 Kc3 Rd8", "Re8 Kd3 Kc1 Kc4 Rd8"],
    "Ka1 Rd2 Ke1": [
        "Ra2 Kd1 Kb1 Ke1 Kc1 Kf1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#",
        "Ra2 Kf1 Kb1 Kg1 Kc1 Kh1 Kd1 Kg1 Ke1 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#"],
    # Where one rule ends and the next begins.
    "Kb1 Rc4 Ka3": ["Kc2 Ka2 Ra4#"],
    "Kd2 Ra4 Kg1": ["Ke1 Kg2 Ra3 Kg1 Ra2 Kh1 Kf2 Kh2 Ra3 Kh1 Rh3#"],
    "Ka1 Rb2 Kc1": ["Ka2"],
    "Ka1 Rd2 Kc3": ["Rh2"],
    "Ka1 Rd2 Kc1": ["Ra2"],
    "Kb1 Re2 Kf1": ["Ra2"],
    "Kc1 Re3 Kd4": ["Kd2"],
    "Kb1 Re4 Kd5": ["Re8"], "Kb1 Re5 Kd6": ["Re8"], "Kc1 Re4 Kd5": ["Re8"], "Kc1 Re5 Kd6": ["Re8"],
    "Kf2 Rb8 Ke4": ["Rd8"],
}
# The longest game after each Black reply to White's only first move, counted from the start.
LONGEST_BY_REPLY = {
    "Ka1 Rd1 Kb3": ("Rc1", {"Ka3": 9, "Ka4": 13, "Kb4": 10}),
    "Ka1 Rd2 Ke1": ("Ra2", {"Kd1": 8, "Kf1": 8}),
    "Ka1 Rg1 Kf2": ("Rg4", {"Kf3": 17, "Ke3": 17, "Ke2": 13, "Kf1": 13, "Ke1": 11}),
    "Kc1 Ra4 Kb5": ("Rd4", {"Kc5": 17, "Ka5": 17, "Ka6": 17, "Kb6": 17, "Kc6": 17}),
    "Kb1 Re3 Kd4": ("Re8", {"Kc3": 16, "Kc4": 18, "Kc5": 17, "Kd3": 20, "Kd5": 19}),
    "Kb1 Ra1 Kc4": ("Kc2", {"Kb4": 18, "Kb5": 18, "Kc5": 18, "Kd4": 18, "Kd5": 19}),
    "Kb1 Rc4 Ka3": ("Kc2", {"Ka2": 2}),
}


def square(name):
    return "abcdefgh".index(name[0]), int(name[1]) - 1


def pieces(text):
    """"Ka1 Rd1 Kb3" as (our king, rook, Black's king)."""
    return tuple(square(word[1:]) for word in text.split())


def picture(name):
    """The number of the picture called "file a, corner a8"."""
    for p, back in enumerate(method.BACK):
        edge, corner = method.name(back[7, 0]), method.name(back[7, 7])
        line = f"file {edge[0]}" if edge[0] == corner[0] else f"rank {edge[1]}"
        if name == f"{line}, corner {corner}":
            return p
    raise ValueError(name)


def turned(name, look):
    """A move such as "Kc2" or "Rh3#" after turning the board."""
    return name[0] + method.name(look[square(name[1:3])])


class KingPursuit(unittest.TestCase):
    def follow(self, start, line, look):
        """Play a line on a turned board. White must be permitted every move, whatever the player had to remember."""
        king, rook, black = (look[s] for s in pieces(start))
        memories = {None}
        for ply, token in enumerate(line.split()):
            there = look[square(token[1:3])]
            replies = method.permitted(king, rook, black)
            if ply % 2:
                self.assertIn(there, replies_after, (start, line, token))
                black = there
                continue
            after = (there, rook) if token[0] == "K" else (king, there)
            found = {move[2] for memory in memories for move in method.rule_moves(king, rook, black, memory)[1]
                     if move[:2] == after}
            self.assertTrue(found, (start, line, token, memories))
            (king, rook), replies_after, memories = after, replies[after], found
            self.assertEqual(token.endswith("#"), not replies_after, (start, line, token))

    def test_approved_lines_in_all_orientations(self):
        for start, lines in LINES.items():
            for line in lines:
                for look in method.TO:
                    self.follow(start, line, look)

    def test_longest_game_after_each_reply(self):
        for start, (first, expected) in LONGEST_BY_REPLY.items():
            state = (*pieces(start), None)
            length, graph = method.solve([state])
            (turn,), black = graph[state], pieces(start)[2]
            board = chess.Board(method.fen(state))
            self.assertEqual(board.san(method.white_move(state, turn)), first)
            self.assertEqual({"K" + method.name(reply[2]): 1 + length[reply] for reply in graph[turn]}, expected)

    def test_no_cut_across_an_edge(self):
        """Black's king stands on file a. Rh4 is safe, but it would cut towards rank 1."""
        king, rook, black = pieces("Kb1 Rh2 Ka3")
        moves = method.permitted(king, rook, black)
        self.assertIn((king, square("h4")), moves)
        self.assertEqual(method.cuts(king, rook, black, moves), [])

    def test_permitted_moves_against_python_chess(self):
        lost, stalemates, mates = 0, 0, 0
        for king, rook, black, _ in method.starts()[::61]:
            board, expected = chess.Board(method.fen((king, rook, black))), {}
            for move in board.legal_moves:
                board.push(move)
                answers = list(board.legal_moves)
                if board.is_stalemate():
                    stalemates += 1
                elif any(board.is_capture(answer) for answer in answers):
                    lost += 1
                else:
                    mates += board.is_checkmate()
                    expected[method.state_of(board)[:2]] = {divmod(a.to_square, 8)[::-1] for a in answers}
                board.pop()
            found = {move: set(answers) for move, answers in method.permitted(king, rook, black).items()}
            self.assertEqual(found, expected, board.fen())
        self.assertTrue(lost and stalemates and mates, (lost, stalemates, mates))

    def test_orientation_does_not_matter(self):
        for king, rook, black, _ in method.starts()[::61]:
            rule, moves = method.rule_moves(king, rook, black)
            for look in method.TO:
                other, turned_moves = method.rule_moves(look[king], look[rook], look[black])
                self.assertEqual((other, {move[:2] for move in turned_moves}),
                                 (rule, {(look[k], look[r]) for k, r, _ in moves}))


class Instructions(unittest.TestCase):
    def test_examples(self):
        pattern = (r"\*\*Example — ([\d.a-f]+): [^*]+\*\*\n\n(?:Picture ((?:file|rank) \w,\s+corner\s+\w\d)([^.]*?(?:1\.4)?)\.\s)?"
                   r"White\s+king\s+(\w\d),\s+White\s+rook\s+(\w\d),\s+Black\s+king\s+(\w\d)\.\n\n" + FEN + r"\n\n(.*?)(?=\n\n\*\*Example|\n\n###)")
        examples = re.findall(pattern, TEXT, re.S)
        self.assertEqual(len(examples), TEXT.count("**Example — "))
        for number, look, mark, king, rook, black, fen, remark in examples:
            memory = None
            if look:
                self.assertIn(" ".join(mark.split()), ("", ", tighten first", ", first move after 1.4"))
                memory = int(number[0]), picture(" ".join(look.split())), bool(mark)
            state = (*(square(s.lower()) for s in (king, rook, black)), memory)
            board = chess.Board(fen)
            self.assertEqual(method.fen(state), fen)
            rule, moves = method.rule_moves(*state)
            self.assertEqual(rule.split()[0], number, fen)
            if " " in rule and number != "4.5":
                self.assertIn(f"{rule.split()[1]} plays", remark)
            self.assertEqual(set(re.findall(r"\*\*(.+?)\*\*", remark)),
                             {board.san(method.white_move(state, move)) for move in moves}, (number, fen))
        self.assertEqual({example[0] for example in examples}, set(method.NAMES))

    def test_complete_games(self):
        games = re.findall(r"\*\*([^*\n]+)\*\*\n\nWhite king [^\n]+\n\n" + FEN + r"\n\n([^|]*?)\n\n(\| Move .*?)\n\n", TEXT, re.S)
        self.assertEqual(len(games), 4)
        for title, fen, remark, table in games:
            board, memories = chess.Board(fen), {None}
            length, graph = method.solve([method.state_of(board)])
            rows = [[cell.strip() for cell in row.split("|")[1:-1]] for row in table.splitlines()[2:]]
            for number, white, label, reply in rows:
                self.assertEqual(int(number), board.fullmove_number)
                after = set()
                for memory in memories:
                    state = method.state_of(board, memory)
                    rule, moves = method.rule_moves(*state)
                    after |= {move[2] for move in moves if board.san(method.white_move(state, move)) == white
                              and method.label(rule, state, move).split("; picture")[0] == label}
                self.assertTrue(after, (title, number, white, label))
                memories = after
                board.push_san(white)
                if reply:
                    board.push_san(reply)
            self.assertTrue(board.is_checkmate(), title)
            longest = length[method.state_of(chess.Board(fen))]
            told = re.search(r", (\d+) White moves", title)
            self.assertEqual(int(told.group(1)) if told else len(rows), len(rows))
            self.assertEqual(len(rows) == longest, "not always choose" not in remark, title)
            if "longest game" in title:
                self.assertEqual(len(rows), method.LONGEST)

    def test_marks(self):
        """Rules with (*) allow one move. Rule 2.4 hands over to 1.4, which carries the mark itself."""
        marked, number = set(), None
        for line in RULES.splitlines():
            rule = re.match(r"- \*\*(\d\.\d+) [^*]+\*\*(.*)", line)
            part = re.match(r"  - (?:\*\*([a-f])\.[^*]*\*\*)?(.*)", line)
            if rule:
                number, rest = rule.groups()
            elif part and number:
                rest = part.group(2)
            else:
                continue
            if rest.startswith(" * ") or rest.startswith("* "):
                marked.add(number + (part.group(1) or "" if part else ""))
        self.assertEqual(marked, method.ONE_MOVE - {"2.4"})

    def test_headings(self):
        """Every rule has the heading the checker prints."""
        headings = dict(re.findall(r"- \*\*(\d\.\d+) ([^*]+?)\.\*\*", RULES))
        for number, name in method.NAMES.items():
            letter = re.search(rf"  - \*\*{number[-1]}\. ([^*]+)\.\*\*", RULES) if number[-1] in "de" else None
            self.assertEqual(letter.group(1) if letter and number[0] == "1" else headings[number.rstrip("abcdef")], name)

    def test_figures(self):
        flat = " ".join(TEXT.split())
        first, *rest = method.PHASES.values()
        self.assertIn(f"This phase takes at most {first} White moves", flat)
        self.assertEqual([int(n) for n in re.findall(r"mate takes at most (\d+) more White moves", flat)], rest)
        self.assertIn(f"All **{method.STARTS:,}** legal White-to-move starting positions lead to mate", flat)
        self.assertIn(f"The longest permitted game is **{method.LONGEST} White moves**", flat)
        self.assertIn(f"a mean of **{method.TOTAL / method.STARTS:.9f} White moves**", flat)


if __name__ == "__main__":
    unittest.main()
