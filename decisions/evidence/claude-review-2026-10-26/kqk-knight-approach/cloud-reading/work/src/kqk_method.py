"""Literal implementation of instructions.md ("KQK knight approach").

Every rule returns ALL candidates its wording allows. Selection among rules
follows "How to perform the instructions". Nothing here adds a safety filter,
fallback or automatic phase change that the text does not state. Where the text
leaves the candidates undetermined, an InstructionGap naming the rule is raised.

Reading choices are labelled R-xx and listed in reading.md (Inferences).
"""

from dataclasses import dataclass, field
from typing import List, Optional

import kqk_mechanics as M
from kqk_mechanics import sq, name, cheb, adjacent, knight_rel, CORNERS

PHASES = ["ZA", "ZB", "P1", "P2", "P3", "P4"]
PHASE_TITLE = {
    "ZA": "Phase zero A: corner opposition",
    "ZB": "Phase zero B: guarded corner mate",
    "P1": "Phase one: build a queen quarter cage",
    "P2": "Phase two: bring the queen to knight distance",
    "P3": "Phase three: reach the final cage",
    "P4": "Phase four: mate",
}
PHASE_RULES = {
    "ZA": ["ZA1"], "ZB": ["ZB1"], "P1": ["C1", "C2", "C3"],
    "P2": ["K1", "K2", "K3"], "P3": ["F1", "F2", "F3", "F4"], "P4": ["M1", "M2"],
}
RULE_PHASE = {r: ph for ph, rs in PHASE_RULES.items() for r in rs}
STAR_RULES = {"ZB1", "K3", "F1", "F2", "M2"}  # rules marked (*) in the text
MATE_RULES = {"ZA1", "ZB1", "M2"}             # rules whose result is mate, no continuation

# Table in instructions.md: corner -> [(cage lock square, support mating square)], mating square
LOCK_TABLE = {
    sq("a8"): [(sq("d7"), sq("b6")), (sq("b5"), sq("c7"))],
    sq("h8"): [(sq("e7"), sq("g6")), (sq("g5"), sq("f7"))],
    sq("a1"): [(sq("d2"), sq("b3")), (sq("b4"), sq("c2"))],
    sq("h1"): [(sq("e2"), sq("g3")), (sq("g4"), sq("f2"))],
}
MATING_SQUARE = {sq("a8"): sq("b7"), sq("h8"): sq("g7"), sq("a1"): sq("b2"), sq("h1"): sq("g2")}


class InstructionGap(Exception):
    def __init__(self, rule, reason, fen):
        super().__init__(f"INSTRUCTION-GAP [{rule}] {reason} (FEN {fen})")
        self.rule, self.reason, self.fen = rule, reason, fen


# ---------------------------------------------------------------- definitions

def in_block(s, q, c):
    return (min(q[0], c[0]) <= s[0] <= max(q[0], c[0])
            and min(q[1], c[1]) <= s[1] <= max(q[1], c[1]))


def block_squares(q, c):
    return [(f, r) for f in range(min(q[0], c[0]), max(q[0], c[0]) + 1)
            for r in range(min(q[1], c[1]), max(q[1], c[1]) + 1)]


def cage_corners(p):
    """Corners c for which the block (queen square, c) is a queen quarter cage."""
    q = p.wq
    if q is None:
        return []
    out = []
    for c in CORNERS:
        if not in_block(p.bk, q, c):
            continue
        if p.bk[0] == q[0] or p.bk[1] == q[1]:
            continue  # Black's king must be on a block square off the queen's rank and file
        if in_block(p.wk, q, c):
            continue  # our king outside the whole block
        if knight_rel(q, c):
            continue  # queen not a knight's move from the block's corner
        out.append(c)
    return out


def the_cage(p, rule):
    """'the queen quarter cage' — the unique cage, or None. Several would be a gap."""
    cs = cage_corners(p)
    if len(cs) > 1:
        raise InstructionGap(rule, f"several queen quarter cages {[name(c) for c in cs]}; "
                             "'the queen quarter cage' is not unique", p.fen())
    return cs[0] if cs else None


def one_line_kind(p, c):
    """Return set of {'rank','file'}: interior lines are block lines except the queen's (R-03)."""
    kinds = set()
    if abs(p.wq[1] - c[1]) == 1:
        kinds.add("rank")
    if abs(p.wq[0] - c[0]) == 1:
        kinds.add("file")
    return kinds


def one_line_lock_squares(p, c):
    """'Cage lock square of a one-line cage' (second definition)."""
    kinds = one_line_kind(p, c)
    out = []
    for lock, _sup in LOCK_TABLE[c]:
        if "rank" in kinds and lock[1] == p.wq[1]:
            out.append(lock)
        if "file" in kinds and lock[0] == p.wq[0]:
            out.append(lock)
    return sorted(set(out))


def final_cage(p, rule="final-cage"):
    """Return (corner, lock, support, mating) if a final cage exists, else None."""
    c = the_cage(p, rule)
    if c is None:
        return None
    for lock, sup in LOCK_TABLE[c]:
        if p.wq == lock:
            return (c, lock, sup, MATING_SQUARE[c])
    return None


def at_knight_distance(q, bk):
    return q is not None and knight_rel(q, bk)


def bk_attacks(p, s):          # "attacked by the black king" (R-05)
    return adjacent(s, p.bk)


def wk_guards(p, s):           # "Square guarded by our king"
    return adjacent(s, p.wk)


def edge_lines():
    return {"rank 1": lambda s: s[1] == 0, "rank 8": lambda s: s[1] == 7,
            "a-file": lambda s: s[0] == 0, "h-file": lambda s: s[0] == 7}


def empty_edge_lines(p):
    return [n for n, on in edge_lines().items() if not on(p.wk) and not on(p.bk)]


def on_empty_edge_line(p, s):
    lines = edge_lines()
    return any(lines[n](s) for n in empty_edge_lines(p))


def corner_of(s):
    return s if s in CORNERS else None


def queen_moves(p, pred):
    return [M.Move("Q", p.wq, s) for s in sorted(M.queen_destinations(p), key=name) if pred(s)]


def after_q(p, s):
    return M.Pos(p.wk, s, p.bk, True, p.halfmove, p.fullmove)  # evaluate result of a queen move


# --------------------------------------------------------------------- rules
# Each rule returns (condition_held: bool, candidates: list[Move], note: str).

def rule_ZA1(p):
    cands = []
    for m in M.white_moves(p):
        if M.black_status(M.apply_white(p, m)) == "mate":
            cands.append(m)
    return True, sorted(cands, key=str), "any mate in one"


def rule_ZB1(p):
    c = corner_of(p.bk)
    target = MATING_SQUARE[c]
    return True, queen_moves(p, lambda s: s == target), f"queen to {name(target)}"


def rule_C1(p):
    def ok(s):
        if not (wk_guards(p, s) or not bk_attacks(p, s)):
            return False
        return len(cage_corners(after_q(p, s))) > 0  # R-07: 'build' = a cage exists after the move
    return True, queen_moves(p, ok), ""


def rule_C2(p):
    cond = p.wq not in CORNERS and not on_empty_edge_line(p, p.wq)
    if not cond:
        return False, [], "queen is in a corner or on an empty edge line"
    return True, queen_moves(p, lambda s: on_empty_edge_line(p, s) and not bk_attacks(p, s)), \
        f"empty edge lines: {', '.join(empty_edge_lines(p)) or 'none'}"


def rule_C3(p):
    occupied = {p.wk, p.wq, p.bk}
    free = [c for c in CORNERS if c not in occupied]
    return True, queen_moves(p, lambda s: s in free and not bk_attacks(p, s)), \
        f"free corners: {', '.join(name(c) for c in free)}"


def rule_K1(p):
    c = the_cage(p, "K1")
    if c is None:
        raise InstructionGap("K1", "no current queen quarter cage, so 'the same corner' is undefined", p.fen())

    def ok(s):
        return at_knight_distance(s, p.bk) and c in cage_corners(after_q(p, s))
    already = " — queen ALREADY at knight distance (R-13)" if at_knight_distance(p.wq, p.bk) else ""
    return True, queen_moves(p, ok), f"cage corner {name(c)}{already}"


def rule_K2(p):
    q = p.wq
    if abs(p.bk[1] - q[1]) == 1 or abs(p.bk[0] - q[0]) == 1:
        return False, [], "Black's king is adjacent to the queen's rank or file"
    c = the_cage(p, "K2")
    if c is None:
        raise InstructionGap("K2", "no current queen quarter cage, so 'the same corner' is undefined", p.fen())

    def ok(s):
        if not (wk_guards(p, s) or not bk_attacks(p, s)):
            return False
        if c not in cage_corners(after_q(p, s)):
            return False
        return abs(p.bk[1] - s[1]) == 1 or abs(p.bk[0] - s[0]) == 1
    return True, queen_moves(p, ok), f"cage corner {name(c)}"


def rule_K3(p):
    c = the_cage(p, "K3")
    if c is None or not one_line_kind(p, c):
        return False, [], "there is no one-line cage"  # leads to a phase-two gap (R-10)
    locks = one_line_lock_squares(p, c)
    return True, queen_moves(p, lambda s: s in locks), \
        f"{'/'.join(sorted(one_line_kind(p, c)))} cage, corner {name(c)}, lock {', '.join(map(name, locks))}"


def rule_F1(p):
    c = corner_of(p.bk)
    if c is None:
        return False, [], "Black's king is not in a corner"
    locks = [l for l, _ in LOCK_TABLE[c]]
    return True, queen_moves(p, lambda s: s in locks), f"corner {name(c)}"


def rule_F2(p):
    q = p.wq
    on_edges = []
    if q[1] == 0: on_edges.append((0, 1))
    if q[1] == 7: on_edges.append((0, -1))
    if q[0] == 0: on_edges.append((1, 0))
    if q[0] == 7: on_edges.append((-1, 0))
    if not on_edges or not at_knight_distance(q, p.bk):
        return False, [], "queen not on an edge or Black's king not at knight distance"
    dests = set(M.queen_destinations(p))
    targets = []
    for d in on_edges:  # inward = perpendicular to the edge the queen stands on (R-12)
        s = (q[0] + d[0], q[1] + d[1])
        while M.on_board(s) and s in dests:
            if at_knight_distance(s, p.bk):
                targets.append(s)
            s = (s[0] + d[0], s[1] + d[1])
    return True, [M.Move("Q", q, s) for s in sorted(set(targets), key=name)], ""


def rule_F3(p):
    c = the_cage(p, "F3")
    if c is None:
        raise InstructionGap("F3", "no current queen quarter cage, so 'the same corner' is undefined", p.fen())

    def ok(s):
        return s != p.wq and at_knight_distance(s, p.bk) and c in cage_corners(after_q(p, s))
    return True, queen_moves(p, ok), f"cage corner {name(c)}"


def rule_F4(p):
    c = the_cage(p, "F4")
    if c is None:
        raise InstructionGap("F4", "'the queen quarter cage' does not exist", p.fen())
    cands = [M.Move("K", p.wk, s) for s in sorted(M.white_king_destinations(p), key=name)
             if not in_block(s, p.wq, c)]
    return True, cands, f"cage corner {name(c)}"


def rule_M1(p):
    fc = final_cage(p, "M1")
    if fc is None:
        raise InstructionGap("M1", "no final cage, so the support mating square is undefined", p.fen())
    c, lock, sup, mate = fc
    if p.wk == sup:
        return False, [], f"king already on support mating square {name(sup)}"
    avail = [s for s in M.white_king_destinations(p) if not in_block(s, p.wq, c)]
    if not avail:
        return True, [], "no available square outside the cage"
    best = min(cheb(s, sup) for s in avail)
    return True, [M.Move("K", p.wk, s) for s in sorted(avail, key=name) if cheb(s, sup) == best], \
        f"support {name(sup)}, smallest king distance {best} (now {cheb(p.wk, sup)})"


def rule_M2(p):
    fc = final_cage(p, "M2")
    if fc is None:
        raise InstructionGap("M2", "no final cage, so the mating square is undefined", p.fen())
    c, lock, sup, mate = fc
    return True, queen_moves(p, lambda s: s == mate), f"mating square {name(mate)}"


RULES = {n: globals()[f"rule_{n}"] for n in RULE_PHASE}


# ------------------------------------------------------------- phase entries

def entry(phase, p):
    if phase == "ZA":
        c = corner_of(p.bk)
        if c is None:
            return False
        bordering = [lambda s: s[1] == c[1], lambda s: s[0] == c[0]]
        on_border = any(f(p.wk) for f in bordering)
        one_between = (p.wk[0] == p.bk[0] and abs(p.wk[1] - p.bk[1]) == 2) or \
                      (p.wk[1] == p.bk[1] and abs(p.wk[0] - p.bk[0]) == 2)
        return on_border and one_between
    if phase == "ZB":
        c = corner_of(p.bk)
        return c is not None and at_knight_distance(p.wq, p.bk) and wk_guards(p, MATING_SQUARE[c])
    if phase == "P1":
        return not cage_corners(p)
    if phase == "P2":
        return final_cage(p, "P2-entry") is None and not at_knight_distance(p.wq, p.bk)
    if phase == "P3":
        return final_cage(p, "P3-entry") is None
    if phase == "P4":
        return final_cage(p, "P4-entry") is not None
    raise ValueError(phase)


def exit_state_ok(phase, p_after_black, last_white_move, p_after_white):
    """Check a phase's stated exit state (the text says it adds no check: we test it)."""
    if phase == "P1":
        return bool(cage_corners(p_after_black)), "a queen quarter cage"
    if phase == "P2":
        fc = final_cage(p_after_black, "P2-exit") is not None
        kd = (bool(cage_corners(p_after_black)) and last_white_move is not None
              and last_white_move.piece == "Q" and at_knight_distance(last_white_move.to, p_after_white.bk))
        return fc or kd, "the final cage, or a cage in which our last move put the queen at knight distance"
    if phase == "P3":
        return final_cage(p_after_black, "P3-exit") is not None, "the final cage"
    return True, ""


# ------------------------------------------------------------- continuations

def continuation(rule, p_after_white):
    """What the rule says happens after Black's reply. Evaluated after White's move."""
    if rule in MATE_RULES:
        return ("end",)
    if rule == "C1":
        return ("proceed", "P2")
    if rule == "C2":
        return ("if-cage-after-black", ("proceed", "P2"), ("rule", "C1"))
    if rule == "C3":
        return ("rule", "C1")
    if rule == "K1":
        return ("proceed", "P3")
    if rule in ("K2", "F3"):
        has_final = final_cage(p_after_white, rule) is not None
        return ("rule", "M1") if has_final else ("rule", "K1" if rule == "K2" else "F1")
    if rule in ("K3", "F1"):
        return ("rule", "M1")
    if rule in ("F2", "F4"):
        return ("rule", "F1")
    if rule == "M1":
        return ("rule", "M1")
    raise ValueError(rule)


def describe_mode(mode):
    if mode[0] == "start":
        return "start of method"
    if mode[0] == "proceed":
        return f"proceed to {mode[1]} (entry check)"
    if mode[0] == "rule":
        return f"continue with {mode[1]} (no entry check)"
    if mode[0] == "if-cage-after-black":
        return "after Black's move: cage -> proceed to P2, else continue with C1"
    if mode[0] == "end":
        return "game should be over (mate claimed)"
    return str(mode)


# ------------------------------------------------------------------- engine

@dataclass
class Decision:
    phase: str
    rule: str
    candidates: List[M.Move]
    trace: List[str]
    star_findings: List[str] = field(default_factory=list)
    memory_before: str = ""


class Method:
    """Holds the only memory the method needs: current phase and where to continue."""

    def __init__(self, strict_star=False):
        self.phase: Optional[str] = None
        self.mode = ("start",)
        self.pending = None
        self.strict_star = strict_star
        self.findings: List[str] = []

    def memory(self):
        ph = self.phase or "-"
        return f"phase={ph}; next={describe_mode(self.mode)}"

    def choose(self, p) -> Decision:
        if not M.is_legal_white_to_move(p):
            raise ValueError(f"illegal position for White to move: {p.fen()}")
        trace, mem = [], self.memory()
        mode = self.mode
        if mode[0] == "end":
            raise InstructionGap(self.last_rule, "rule claimed mate but the game continues; "
                                 "no instruction for this position", p.fen())
        if mode[0] in ("start", "proceed"):
            start = 0 if mode[0] == "start" else PHASES.index(mode[1])
            if self.phase is not None and start < PHASES.index(self.phase):
                raise InstructionGap(mode[1], "told to proceed to an earlier phase", p.fen())
            chosen = None
            for ph in PHASES[start:]:
                if entry(ph, p):
                    chosen = ph
                    trace.append(f"enter {ph}")
                    break
                trace.append(f"skip {ph} (entry condition false)")
            if chosen is None:
                raise InstructionGap(mode[1] if mode[0] == "proceed" else "start",
                                     "no remaining phase's entry condition holds", p.fen())
            self.phase = chosen
            rules = PHASE_RULES[chosen]
        else:
            r = mode[1]
            ph = RULE_PHASE[r]
            if self.phase is not None and PHASES.index(ph) < PHASES.index(self.phase):
                raise InstructionGap(r, "continuation names a rule of an earlier phase", p.fen())
            if ph != self.phase:
                trace.append(f"move to {ph} at {r} without entry check")
            self.phase = ph
            rules = PHASE_RULES[ph][PHASE_RULES[ph].index(r):]

        star = []
        for r in rules:
            cond, cands, note = RULES[r](p)
            trace.append(f"{r}: {'condition holds' if cond else 'not applicable'}; "
                         f"{len(cands)} candidate(s){' — ' + note if note else ''}")
            if r in STAR_RULES and cond and len(cands) != 1:
                msg = (f"(*) rule {r} supplies {len(cands)} moves "
                       f"({', '.join(map(str, cands)) or 'none'}) in {p.fen()}")
                star.append(msg)
                self.findings.append(msg)
                if self.strict_star and not cands:
                    raise InstructionGap(r, "(*) rule applies but allows no move (strict reading)", p.fen())
            if cands:
                self.last_rule = r
                return Decision(self.phase, r, cands, trace, star, mem)
        raise InstructionGap(rules[0] + ".." + rules[-1],
                             f"no rule of {self.phase} supplied a candidate", p.fen())

    def after_white(self, dec, move, p_before, p_after):
        """Record the continuation and test terminal results against it."""
        notes = []
        cont = continuation(dec.rule, p_after)
        status = M.black_status(p_after)
        self.pending = cont
        self.last_move, self.last_after_white = move, p_after
        if cont[0] == "end":
            if status != "mate":
                notes.append(f"FINDING: {dec.rule} states mate but result is '{status}'")
        elif status != "play":
            notes.append(f"DEEP RED: {dec.rule} continuation '{describe_mode(cont)}' needs a Black move, "
                         f"but White's move ended the game by {status}")
        return notes

    def after_black(self, p):
        notes = []
        cont = self.pending
        if cont[0] == "if-cage-after-black":
            cont = cont[1] if cage_corners(p) else cont[2]
        old = self.phase
        self.mode = cont
        # Determine the phase we will be in, to test the old phase's exit state.
        new_phase = None
        if cont[0] == "rule":
            new_phase = RULE_PHASE[cont[1]]
        elif cont[0] == "proceed":
            for ph in PHASES[PHASES.index(cont[1]):]:
                if entry(ph, p):
                    new_phase = ph
                    break
        if new_phase != old and old is not None:
            ok, text = exit_state_ok(old, p, self.last_move, self.last_after_white)
            if not ok:
                notes.append(f"FINDING: left {old} without its exit state ('{text}')")
        return notes
