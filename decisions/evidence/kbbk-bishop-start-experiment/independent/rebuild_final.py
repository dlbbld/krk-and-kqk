"""Bishop-only start of king and two bishops against a lone king: measure two versions of the rules.

Written from the text FINAL.md alone. Lines marked "Text:" quote it.

usage: python rebuild_final.py a1 b1 ...      (squares of our king)
Prints one line of JSON per square and version ("any" = any legal bishop move). Only bishops move,
so every square of our king is a game of its own. Turned or reflected boards behave the same, so
the ten squares in COPIES, multiplied by their copies, give the count for all 64 squares.

A position is (dark, light, black): the squares 0..63 (a1=0, b1=1, h8=63) of the dark-squared
bishop, the light-squared bishop and Black's king. White is to move, except in an "after" position.
"""
import json
import sys

COPIES = dict(a1=4, b1=8, c1=8, d1=8, b2=4, c2=8, d2=8, c3=4, d3=8, d4=4)
ALL = range(64)
sq = lambda name: "abcdefgh".index(name[0]) + 8 * (int(name[1]) - 1)
squares = lambda names: frozenset(map(sq, names.split()))
name = lambda s: "abcdefgh"[s % 8] + str(s // 8 + 1)


def dist(a, b):
    """Text: "in a straight line from the middle of one square to the middle of the other" (squared)."""
    return (a % 8 - b % 8) ** 2 + (a // 8 - b // 8) ** 2


STEPS = [[t for t in ALL if 0 < dist(s, t) <= 2] for s in ALL]        # king steps
IS_DARK = [(s % 8 + s // 8) % 2 == 0 for s in ALL]
LONG = squares("a1 b2 c3 d4 e5 f6 g7 h8"), squares("a8 b7 c6 d5 e4 f3 g2 h1")     # dark, light
ENDS = (sq("a1"), sq("h8")), (sq("a8"), sq("h1"))
BESIDE = ((squares("a3 b4 c5 d6 e7 f8"), squares("c1 d2 e3 f4 g5 h6")),
          (squares("a6 b5 c4 d3 e2 f1"), squares("c8 d7 e6 f5 g4 h3")))
CENTRE = squares("d4 e4 d5 e5")

# Text: the table of triangles: far pair, near pair, the six squares.
TRIANGLES = [("d4 e4", "d5 e5", "d7 e7 c8 d8 e8 f8", lambda f, r: r > f and r > 7 - f),
             ("d4 d5", "e4 e5", "g4 g5 h3 h4 h5 h6", lambda f, r: f > r and f > 7 - r),
             ("d5 e5", "d4 e4", "d2 e2 c1 d1 e1 f1", lambda f, r: r < f and r < 7 - f),
             ("e4 e5", "d4 d5", "b4 b5 a3 a4 a5 a6", lambda f, r: f < r and f < 7 - r)]
CORRECT = [[] for _ in ALL]                 # correct pairs for each square of Black's king
for far, near, six, inside in TRIANGLES:
    for s in ALL:
        if inside(s % 8, s // 8):
            CORRECT[s].append(squares(far))
            if s in squares(six):
                CORRECT[s].append(squares(near))


def pair_stands(p):
    """Text: "with White to move, the two bishops stand on the correct central pair"."""
    return {p[0], p[1]} in CORRECT[p[2]]


def left_out():
    """Positions "turned and reflected in all ways": sets of (our king, {bishops}, black)."""
    def images(ours, black, bishop, others):
        for turn in range(8):
            def t(s):
                f, r = s % 8, s // 8
                f, r = (7 - f if turn & 1 else f), (7 - r if turn & 2 else r)
                return f * 8 + r if turn & 4 else r * 8 + f
            for o in others:
                yield t(ours), frozenset((t(bishop), t(o))), t(black)
    drawn, finish = set(), set()
    # Text: "Black a1, our king c1 or c2, one bishop a2, the other bishop on any legal square"
    for ours in squares("c1 c2"):
        drawn.update(images(ours, sq("a1"), sq("a2"), ALL))
    # Text: "Black b1, our king c3, d1 or d2, one bishop a1, the other on the diagonal b3-g8"
    for ours in squares("c3 d1 d2"):
        drawn.update(images(ours, sq("b1"), sq("a1"), squares("b3 c4 d5 e6 f7 g8")))
    # Text: "Black a2, our king a4 or b4, one bishop b2, the other on c2, d3, e4, f5, g6 or h7"
    for ours in squares("a4 b4"):
        finish.update(images(ours, sq("a2"), sq("b2"), squares("c2 d3 e4 f5 g6 h7")))
    return drawn, finish


class Game:
    """The chess rules and both versions of the rules for one square of our king."""

    def __init__(self, ours):
        self.ours = ours
        # Squares a bishop attacks when only our king stands in the way. The other bishop is never
        # in the way (other colour). Black's king is not either: with White to move no bishop
        # attacks it, and when it moves it leaves its square.
        self.sees = [self.rays(s) for s in ALL]
        self.near_ours = set(STEPS[ours]) | {ours}
        self.shut = [self.shut_in(s) for s in ALL]
        self.starts = [(d, l, k) for d in ALL if IS_DARK[d] and d != ours
                       for l in ALL if not IS_DARK[l] and l != ours
                       for k in ALL if k not in self.near_ours and k not in (d, l)
                       and k not in self.sees[d] and k not in self.sees[l]]
        self.replies = {}                   # after position -> positions Black can move to

    def rays(self, s):
        out = set()
        for df, dr in (1, 1), (1, -1), (-1, 1), (-1, -1):
            f, r = s % 8 + df, s // 8 + dr
            while 0 <= f < 8 and 0 <= r < 8:
                out.add(r * 8 + f)
                if r * 8 + f == self.ours:
                    break
                f, r = f + df, r + dr
        return out

    def shut_in(self, s):
        """Text: "it cannot get to any central square along that diagonal because our king stands in
        the way or on that square. A bishop in the centre is never shut in. Black's king does not
        matter here." """
        long = LONG[0] if IS_DARK[s] else LONG[1]
        return s in long and s not in CENTRE and not (self.sees[s] - {self.ours}) & CENTRE & long

    def safe(self, after):
        """Text: "after a safe move Black can take neither bishop and is not stalemated"."""
        if after not in self.replies:
            d, l, k = after
            attacked = self.sees[d] | self.sees[l]
            to = [t for t in STEPS[k] if t not in self.near_ours and t not in attacked]
            takes = d in to or l in to
            stalemate = not to and k not in attacked
            self.replies[after] = None if takes or stalemate else [(d, l, t) for t in to]
        return self.replies[after] is not None          # no replies left: checkmate

    def moves(self, p):
        """Safe moves of the dark and the light bishop: two dicts, target square -> after position."""
        d, l, k = p
        dark = {t: (t, l, k) for t in self.sees[d] if t != self.ours}
        light = {t: (d, t, k) for t in self.sees[l] if t != self.ours}
        return [{t: a for t, a in side.items() if self.safe(a)} for side in (dark, light)]

    # --- the rules: each returns the permitted after positions, empty if the rule gives no move ---

    def two_rules(self, p):
        moves = self.moves(p)
        return self.go_to_far_corner(p, moves) or self.occupy_centre(p, moves)

    def five_rules(self, p):
        moves = self.moves(p)
        return (self.free_shut_in(p, moves) or self.long_diagonal(p, moves) or
                self.beside_it(p, moves) or self.anywhere(p, moves) or self.occupy_centre(p, moves))

    def called(self, p):
        """Text: "a bishop that is off its long diagonal, or next to Black" (0 dark, 1 light)."""
        return [c for c in (0, 1) if p[c] not in LONG[c] or p[c] in STEPS[p[2]]]

    def nearest_far_corner(self, c, p, moves, targets):
        """Text: "The end of a bishop's long diagonal that is farther from Black. If both ends are
        equally far, both count: of the squares the bishop can choose from, take the one nearest to
        either end." """
        far = max(dist(e, p[2]) for e in ENDS[c])
        corners = [e for e in ENDS[c] if dist(e, p[2]) == far]
        away = {t: min(dist(t, e) for e in corners) for t in targets}
        return [moves[c][t] for t in away if away[t] == min(away.values())]

    def go_to_far_corner(self, p, moves):
        """Text: "Take a bishop that is off its long diagonal, or next to Black; if both are, either
        one. Move it as near to its far corner as possible: on its long diagonal if it can get
        there, otherwise on a diagonal beside it, otherwise anywhere." """
        out = []
        for c in self.called(p):
            targets = (moves[c].keys() & LONG[c] or moves[c].keys() & (BESIDE[c][0] | BESIDE[c][1])
                       or moves[c].keys())
            out += self.nearest_far_corner(c, p, moves, targets)
        return out

    def occupy_centre(self, p, moves):
        """Text: "Move a bishop to a central square: of all the central squares the two bishops can
        get to, the one farthest from Black." """
        central = {t: a for side in moves for t, a in side.items() if t in CENTRE}
        far = max((dist(t, p[2]) for t in central), default=0)
        return [a for t, a in central.items() if dist(t, p[2]) == far]

    def free_shut_in(self, p, moves):
        """Text: "Move a bishop that is shut in as near to the middle of the board as possible." """
        out = []
        for c in (0, 1):
            if self.shut[p[c]] and moves[c]:
                middle = lambda t: (2 * (t % 8) - 7) ** 2 + (2 * (t // 8) - 7) ** 2
                least = min(map(middle, moves[c]))
                out += [a for t, a in moves[c].items() if middle(t) == least]
        return out

    # Text, for the next three: "the bishop goes as near to its far corner as possible. If a rule
    # fits both bishops, either may go first."

    def long_diagonal(self, p, moves):
        """Text: "Move a bishop that is off its long diagonal, or next to Black, to its long
        diagonal, but not to a square where it is shut in." """
        return [a for c in self.called(p) for a in self.nearest_far_corner(
            c, p, moves, [t for t in moves[c] if t in LONG[c] and not self.shut[t]])]

    def beside_it(self, p, moves):
        """Text: "Move such a bishop to a diagonal beside its long diagonal, if our king does not
        stand on that diagonal and the bishop could go on from there to its long diagonal with its
        next move without being shut in there. (The square it would go on to must be empty. It does
        not matter whether Black guards it.)" """
        def fits(c, t):
            return (any(t in side and self.ours not in side for side in BESIDE[c]) and
                    any(s not in (self.ours, p[2]) and not self.shut[s]
                        for s in self.sees[t] & LONG[c]))
        return [a for c in self.called(p) for a in self.nearest_far_corner(
            c, p, moves, [t for t in moves[c] if fits(c, t)])]

    def anywhere(self, p, moves):
        """Text: "Move such a bishop to any square." """
        return [a for c in self.called(p) for a in self.nearest_far_corner(c, p, moves, moves[c])]

    # --- playing it out ---

    def solve(self, options, quantifier, mate_counts=True):
        """Positions from which the aim is reached, with the number of White moves it takes.

        Backward from the aim: in round n a position is added if one ("any") or every ("all") of its
        options leaves Black only replies added before. A position that can come back again and
        again is never added; nor is one without options. The number is the most moves for "all",
        the fewest White can force for "any"."""
        won = {p: 0 for p in self.starts if pair_stands(p)}
        open_after = {a for p, after in options.items() if p not in won for a in after}
        if not mate_counts:
            open_after = {a for a in open_after if self.replies[a]}
        open_p = [p for p in self.starts if p not in won and options[p]]
        done, n = set(), 0
        while True:
            n += 1
            new = {a for a in open_after if all(q in won for q in self.replies[a])}
            if not new:
                return won
            open_after -= new
            done |= new
            added = [p for p in open_p if quantifier(a in done for a in options[p])]
            won.update((p, n) for p in added)
            open_p = [p for p in open_p if p not in won]


def measure(square):
    game = Game(sq(square))
    drawn, finish = left_out()
    key = lambda p: (game.ours, frozenset(p[:2]), p[2])
    count = [p for p in game.starts if key(p) not in drawn and key(p) not in finish]
    amount = lambda won: sum(p in won for p in count)
    longest = lambda won: max(won[p] for p in count if p in won)

    every_move = {p: [a for side in game.moves(p) for a in side.values()] for p in game.starts}
    can = game.solve(every_move, any)           # an unsafe move never forces the aim
    yield dict(king=square, version="any", total_starts=len(count),
               drawn_excluded=sum(key(p) in drawn for p in game.starts),
               finish_excluded=sum(key(p) in finish for p in game.starts),
               already_paired=sum(map(pair_stands, count)),
               bishops_can=amount(can), longest=longest(can))

    for version, rules in ("two", game.two_rules), ("five", game.five_rules):
        options = {p: rules(p) for p in game.starts}
        every = game.solve(options, all)
        yield dict(king=square, version=version, every_choice=amount(every),
                   every_choice_without_early_mate=amount(game.solve(options, all, False)),
                   some_choice=amount(game.solve(options, any)), longest=longest(every),
                   starts_without_a_rule=sum(not options[p] and not pair_stands(p) for p in count),
                   missed=sum(p in can and p not in every for p in count))


if __name__ == "__main__":
    for square in sys.argv[1:]:
        for line in measure(square):
            print(json.dumps(line), flush=True)
