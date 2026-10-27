"""Harness controls (they test the harness, not the method).

  PYTHONPATH=/mechanics python3 /work/stage2/controls/run_controls.py

Toy selectors on real chess positions exercise: success; a failing tied
choice; a cycle of method memory; repetition across *distinct* memories on
White's and on Black's turn; twofold vs claimable threefold; the fifty-move
limit (50 vs 51 White moves); a labelled gap on one branch; DEEP RED (mate by
a rule that requires a continuation); a false terminal claim; a starred rule
with several moves; an illegal candidate; loss of material.  Each control
states its expected harness result; the brute-force path enumerator
(brute.py, full history per path) is compared with the graph analysis.

A final group checks that the KRK adapter's observation hook does not change
the frozen selector's output (wrapped vs unwrapped candidates on a fixed set
of start positions, first White move only).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'harness'))
sys.path.insert(0, HERE)

import chess  # noqa: E402

import exhaust_core as core  # noqa: E402
import brute  # noqa: E402
import krk_exhaust  # noqa: E402


class ToyGap(Exception):
    def __init__(self, rule):
        self.rule = rule
        super().__init__(f'toy gap [{rule}]')


class Cand:
    def __init__(self, move, rule, cont, state):
        self.move, self.rule, self.cont, self.state = move, rule, cont, state


class Toy(core.Adapter):
    gap_exceptions = (ToyGap,)

    def __init__(self, policy, pieces=3, authorized=('MATE',), starred=('S',)):
        self.policy, self.pieces = policy, pieces
        self.auth, self.star = set(authorized), set(starred)

    def initial_state(self):
        return 0

    def candidates(self, board, state):
        out = []
        for uci, rule, ns in self.policy(board, state):
            cont = ('end',) if rule == 'MATE' else ('toy',)
            out.append(Cand(chess.Move.from_uci(uci), rule, cont, ns))
        return out

    def after_black(self, board, cand):
        return cand.state

    def material_lost(self, board):
        return len(board.piece_map()) < self.pieces

    def terminal_authorized(self, cand):
        return cand.rule in self.auth

    def claims_terminal(self, cand):
        return cand.rule == 'MATE'

    def starred(self, rule):
        return rule in self.star


def rook_sq(board):
    return chess.square_name(min(board.pieces(chess.ROOK, chess.WHITE)))


def bk(board):
    return chess.square_name(board.king(chess.BLACK))


START_C = 'k7/8/1K6/8/8/8/8/2R5 w - - 0 1'      # wk b6, R c1, bk a8 (shuffle a8<->b8)
START_D = '1k6/8/1K6/8/8/8/8/3R4 w - - 0 1'      # wk b6, R d1, bk b8 (b8 -> a8 | c8)


def p_success(b, k):
    return [('c1c8', 'MATE', k + 1)]


def p_fail_choice(b, k):
    return [('h7h8', 'MATE', k + 1), ('h7b7', 'T', k + 1)]      # Rb7 stalemates


def p_cycle(b, k):
    r = rook_sq(b)
    return [('c1c2' if r == 'c1' else 'c2c1', 'T', 0)]          # memory never changes


def schedule(seq):
    def p(b, k):
        return [(seq[k], 'MATE' if seq[k].endswith('8') else 'T', k + 1)]
    return p


def p_black3(b, k, gap=False):
    sched = {0: 'd1d2', 1: 'd2d3', 2: 'd3d2', 3: 'd2d4', 4: 'd4d2'}
    if k in sched:
        return [(sched[k], 'T', k + 1)]
    if k == 5:
        if bk(b) == 'a8':
            return [('d2d8', 'MATE', k + 1)]
        if gap:
            raise ToyGap('G')
        return [('d2d3', 'T', k + 1)]
    if k == 6:
        return [('d3d8', 'MATE', k + 1)]
    raise RuntimeError('unexpected state')


TOUR = []
for _r, _rng in zip('12345', [range(2, 8), range(7, 1, -1), range(2, 8), range(7, 1, -1), range(2, 8)]):
    TOUR += [chess.square_name(chess.square(f, int(_r) - 1)) for f in _rng]


def wk_at(k):
    return TOUR[k] if k <= 29 else TOUR[58 - k]


def p_tour(mate_at):
    def p(b, k):
        if k == mate_at:
            return [('h6a6', 'MATE', k + 1)]
        return [(wk_at(k) + wk_at(k + 1), 'T', k + 1)]
    return p


def p_deep_red(b, k):
    return [('c1c8', 'X', k + 1)]          # mates, but rule X requires a reply


def p_false_claim(b, k):
    if k == 0:
        return [('c1c2', 'MATE', k + 1)]   # claims mate, is not
    raise RuntimeError('no instruction after a move stated to be mate')


def p_starred_multi(b, k):
    if k == 0:
        return [('c1c2', 'S', 1), ('c1c3', 'S', 1)]
    if k == 1:
        return [(rook_sq(b) + 'c1', 'T', 2)]
    return [('c1c8', 'MATE', 3)]


def p_illegal(b, k):
    return [('c1a3', 'T', 1)]


def p_material(b, k):
    return [('c1c8', 'X', 1)]


TOUR_START_A = '8/k7/7R/8/8/8/8/1RK5 w - - 0 1'    # bk a7: mate on White move 50
TOUR_START_B = 'k7/8/7R/8/8/8/8/1RK5 w - - 0 1'    # bk a8: mate on White move 51

F = core
CONTROLS = [
    # name, fen, adapter, expected: dict(success, hW, set flags, unset flags)
    ('success', START_C, Toy(p_success),
     dict(success=True, hW=1, on={F.MATE}, off={F.REP2, F.DEEP_RED, F.FAIL_CYCLE})),
    ('failing_tied_choice', 'k7/7R/1K6/8/8/8/8/8 w - - 0 1', Toy(p_fail_choice),
     dict(success=False, hW=1, on={F.MATE, F.FAIL_STALEMATE, F.DEEP_RED}, off={F.FAIL_CYCLE})),
    ('cycle_constant_memory', START_C, Toy(p_cycle),
     dict(success=False, hW=None, on={F.FAIL_CYCLE, F.REP3_W, F.REP3_B}, off={F.MATE})),
    ('twofold_white_distinct_memory', START_C, Toy(schedule(['c1c2', 'c2c1', 'c1c8'])),
     dict(success=True, hW=3, on={F.REP2, F.REP2_W}, off={F.REP2_B, F.REP3, F.FAIL_CYCLE})),
    ('threefold_white_distinct_memory', START_C,
     Toy(schedule(['c1c2', 'c2c1', 'c1c2', 'c2c1', 'c1c8'])),
     dict(success=False, hW=5, on={F.REP3, F.REP3_W, F.REP2_B}, off={F.REP3_B, F.FAIL_CYCLE})),
    ('threefold_black_distinct_memory', START_D, Toy(p_black3),
     dict(success=False, hW=7, on={F.REP3, F.REP3_B, F.MATE}, off={F.FAIL_CYCLE}, first3=['B'])),
    ('gap_on_one_branch', START_D, Toy(lambda b, k: p_black3(b, k, gap=True)),
     dict(success=False, hW=6, on={F.FAIL_GAP, F.MATE, F.REP3_B}, off={F.FAIL_CYCLE})),
    ('fifty_ok_50_white_moves', TOUR_START_A, Toy(p_tour(49), pieces=4),
     dict(success=True, hW=50, on={F.REP2_W, F.REP2_B}, off={F.REP3, F.FAIL_CYCLE})),
    ('fifty_fail_51_white_moves', TOUR_START_B, Toy(p_tour(50), pieces=4),
     dict(success=False, hW=51, on={F.REP2_W}, off={F.REP3, F.FAIL_CYCLE})),
    ('deep_red_mate_by_continuing_rule', START_C, Toy(p_deep_red),
     dict(success=True, hW=1, on={F.DEEP_RED, F.MATE}, off={F.FAIL_STALEMATE})),
    ('false_terminal_claim', START_C, Toy(p_false_claim),
     dict(success=False, hW=1, on={F.TERM_CLAIM, F.FAIL_ERROR}, off={F.MATE})),
    ('starred_rule_several_moves', START_C, Toy(p_starred_multi),
     dict(success=True, hW=3, on={F.ONE_MULTI, F.REP2_W}, off={F.REP3})),
    ('illegal_candidate', START_C, Toy(p_illegal),
     dict(success=False, hW=0, on={F.FAIL_ILLEGAL}, off={F.MATE})),
    ('material_lost', '1k6/8/1K6/8/8/8/8/2R5 w - - 0 1', Toy(p_material),
     dict(success=False, hW=1, on={F.FAIL_MATERIAL}, off={F.MATE, F.DEEP_RED})),
]


def run_one(name, fen, ad, exp):
    g = core.Graph(ad)
    r = g.root(fen)
    g.explore([r])
    g.analyse()
    f = g.flags[r]
    h = None if g.h[r] >= core.INF else g.h[r]
    fifty = h is None or h > core.FIFTY_WHITE_MOVES
    success = (f & core.CHESS_FAILURES) == 0 and not fifty and bool(f & core.MATE)
    problems = []
    if success != exp['success']:
        problems.append(f'success {success} != {exp["success"]}')
    if h != exp['hW']:
        problems.append(f'hW {h} != {exp["hW"]}')
    for bit in exp['on']:
        if not f & bit:
            problems.append('missing ' + core.FLAG_NAMES[bit])
    for bit in exp['off']:
        if f & bit:
            problems.append('unexpected ' + core.FLAG_NAMES[bit])
    out = dict(control=name, fen=fen, success=success, hW=h, fifty=fifty, flags=core.flag_list(f),
               labels=sorted(g.labels_of(g.dflags[r])), nodes=len(g.keys))
    # witnesses render without error
    for bit, times in ((core.REP2, 2), (core.REP3, 3), (core.REP2_W, 2), (core.REP2_B, 2),
                       (core.REP3_W, 3), (core.REP3_B, 3)):
        if f & bit:
            p = krk_exhaust._rep_witness(g, r, times, bit)
            if p is None:
                problems.append(f'no witness for {times}-fold')
            else:
                rows, pgn, end = core.line_to_text(g, p, fen)
                out[f'witness_{core.FLAG_NAMES[bit]}'] = pgn
                if not (f & core.FAIL_CYCLE):
                    k = g.keys[p[-1]]
                    pk = core.pos_key(k[1], k[0] == 'W')
                    cnt = sum(1 for v in p if core.pos_key(g.keys[v][1], g.keys[v][0] == 'W') == pk)
                    if cnt != times:
                        problems.append(f'{times}-fold witness has {cnt} occurrences')
    if not (f & core.FAIL_CYCLE):
        bf = brute.enumerate_paths(ad, fen)
        out['brute'] = {k: v for k, v in bf.items()}
        bf_success = (bf['all_mate'] and not bf['fifty'] and not bf['rep3_W'] and not bf['rep3_B']
                      and not bf['cutoff'])
        if bf_success != success:
            problems.append(f'brute success {bf_success} != graph {success}')
        if bf['max_white'] != h:
            problems.append(f'brute max_white {bf["max_white"]} != graph {h}')
        for side, b2, b3 in (('W', core.REP2_W, core.REP3_W), ('B', core.REP2_B, core.REP3_B)):
            if bf['rep2_' + side] != bool(f & b2):
                problems.append(f'brute rep2_{side} {bf["rep2_" + side]} != graph')
            if bf['rep3_' + side] != bool(f & b3):
                problems.append(f'brute rep3_{side} {bf["rep3_" + side]} != graph')
        if 'first3' in exp and bf['first3_sides'] != exp['first3']:
            problems.append(f'first threefold sides {bf["first3_sides"]} != {exp["first3"]}')
    out['problems'] = problems
    out['pass'] = not problems
    return out


def hook_identity():
    """Wrapped vs unwrapped frozen selector output at the method start."""
    import krk_adapter as ka
    fens = ['8/8/8/3k4/8/8/8/K6R w - - 0 1', '8/8/8/8/1k2KR2/8/8/8 w - - 0 1',
            'k7/8/1K6/8/8/8/8/7R w - - 0 1', '8/8/8/8/8/2k5/8/K6R w - - 0 1',
            '7k/8/5K2/8/8/8/8/R7 w - - 0 1', '8/8/4k3/8/8/8/1K6/2R5 w - - 0 1']
    res = []
    for fen in fens:
        b = chess.Board(fen)
        outs = []
        for hooked in (False, True):
            if hooked:
                ka.install_hook()
            else:
                ka.remove_hook()
            try:
                cs = ka.km.candidates(b, ka.km.State())
                outs.append(sorted((c.move.uci(), c.rule, c.cont, repr(c.state)) for c in cs))
            except ka.km.InstructionGap as g:
                outs.append(('gap', g.rule, g.detail))
        ka.remove_hook()
        res.append(dict(fen=fen, identical=outs[0] == outs[1]))
    return res


def main():
    results = [run_one(*c[:3], c[3]) for c in CONTROLS]
    hid = hook_identity()
    for r in results:
        print(('PASS ' if r['pass'] else 'FAIL ') + r['control'], r['hW'], r['flags'],
              r.get('brute', {}).get('first3_sides', ''), r['problems'])
    for h in hid:
        print(('PASS ' if h['identical'] else 'FAIL ') + 'hook identity ' + h['fen'])
    ok = all(r['pass'] for r in results) and all(h['identical'] for h in hid)
    print('ALL CONTROLS PASS' if ok else 'SOME CONTROLS FAILED')
    with open(os.path.join(HERE, 'controls_result.json'), 'w') as f:
        json.dump(dict(controls=results, hook_identity=hid, all_pass=ok), f, indent=1, default=str)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
