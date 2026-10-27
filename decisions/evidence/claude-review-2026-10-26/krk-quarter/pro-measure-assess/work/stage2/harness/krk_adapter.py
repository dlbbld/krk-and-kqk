"""Adapter connecting the generic harness to the frozen stage-one selector
/work/src/krk_method.py (loaded read-only by path; the file is not changed).

Observation hook: `krk_method.rule_cands` is replaced *in memory* by a wrapper
that records (rule, number of candidates) for every rule the selector consults
and then returns the identical result (or re-raises the identical exception).
The selector's own dispatch is unchanged; the record is used only for the
starred-rule audit.  A control (`controls/run_controls.py`, wrapper identity)
compares wrapped and unwrapped selector output.

Harness interpretations (audits only; they never change the candidate set):
  * terminal authorised: mating-task moves (Z1/C1/B1 and its continuation,
    "play it through to checkmate") and MR1/MF1 ("That is mate").  In the
    frozen code these are exactly the candidates whose continuation is
    ('task', n) or ('end',).
  * terminal claimed: ('end',) (MR1/MF1 "That is mate") and the last allowed
    mating-task move ('task', 0).
  * starred rules: R1, R2 step 1 (label 'R2'), R2 step 2, R3, FR1-FR5,
    FF1-FF5, MR1, MR2, MF1, MF2 (instructions.md, "(*)").
  * a starred rule "applies but supplies no move" when it was consulted, gave
    no candidate, and its stated condition is independent of the move and
    holds: R3 (king distance one from a shrink target that Black attacks),
    FR4/FF4 (kings share a file/rank with one square between), FR5/FF5 (no
    condition), MR1/MF1 (black king in the target corner), MR2/MF2 (black king
    on the other target-cage square).  Rules whose condition is "if ... can
    move ..." (R1, R2, FR1-FR3, FF1-FF3) cannot apply without a move.  A
    labelled gap raised by R2 step 2 or by "play MR1/MF1" counts as well.
  * exit states (instructions.md "Exit state"): 0 mate; 1 connected or
    checkmate; 2 a rook quarter cage or checkmate; 3 a one-line cage; 4 the
    target cage (frozen is_target_cage with the remembered finishing squares);
    5 checkmate.  Checked when the phase of the selecting rule changes (at the
    position after Black's reply) and at mate.
"""
import importlib.util
import os

import exhaust_core as core

SRC = os.environ.get('KRK_METHOD_PATH', '/work/src/krk_method.py')

_spec = importlib.util.spec_from_file_location('krk_method', SRC)
km = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(km)

_ORIG_RULE_CANDS = km.rule_cands
_LOG = []


def _recording_rule_cands(board, rule, st):
    try:
        out = _ORIG_RULE_CANDS(board, rule, st)
    except BaseException:
        _LOG.append((rule, None))
        raise
    _LOG.append((rule, len(out)))
    return out


def install_hook():
    km.rule_cands = _recording_rule_cands


def remove_hook():
    km.rule_cands = _ORIG_RULE_CANDS


STARRED = {'R1', 'R2', 'R2 step 2', 'R2b', 'R3', 'FR1', 'FR2', 'FR3', 'FR4', 'FR5',
           'FF1', 'FF2', 'FF3', 'FF4', 'FF5', 'MR1', 'MR2', 'MF1', 'MF2'}


class KRKAdapter(core.Adapter):
    gap_exceptions = (km.InstructionGap,)

    def __init__(self, hook=True):
        if hook:
            install_hook()
        self.hook = hook

    def initial_state(self):
        return km.State()

    def candidates(self, board, state):
        del _LOG[:]
        return km.candidates(board, state)

    def after_black(self, board, cand):
        return km.after_black(board, cand)

    def gap_rule(self, exc):
        return exc.rule

    def material_lost(self, board):
        return len(board.piece_map()) < 3

    def terminal_authorized(self, cand):
        return cand.cont[0] in ('task', 'end')

    def claims_terminal(self, cand):
        return cand.cont == ('end',) or cand.cont == ('task', 0)

    def starred(self, rule):
        return rule in STARRED

    def phase_of_state(self, state):
        return getattr(state, 'phase', None)

    def phase_of_cand(self, cand):
        return getattr(cand.state, 'phase', None)

    def exit_state_ok(self, phase, board, state, mate):
        if phase is None:
            return True
        if phase in (0, 5):
            return mate
        if phase == 1:
            return mate or km.connected(board)
        if phase == 2:
            return mate or km.the_cage(board) is not None
        if phase == 3:
            cg = km.the_cage(board)
            return cg is not None and bool(cg.kinds())
        if phase == 4:
            fin = getattr(state, 'fin', None)
            return fin is not None and km.is_target_cage(board, fin)
        return True

    def describe_state(self, state):
        if isinstance(state, km.State):
            d = state.describe()
            if state.phase is not None:
                d += f', last-rule phase={state.phase}'
            return d
        return repr(state)

    # -- audits --------------------------------------------------------------
    def _applies_without_move(self, board, rule, st):
        wk, rook, bk = km.men(board)
        if rule == 'R3':
            for t in km.shrink_targets(rook, bk):
                if t is not None and km.kdist(wk, t) == 1 and km.kdist(bk, t) == 1:
                    return True
            return False
        fin = getattr(st, 'fin', None)
        if rule in ('FR4', 'FF4'):
            if rule == 'FR4':
                return km.F(wk) == km.F(bk) and abs(km.R(wk) - km.R(bk)) == 2
            return km.R(wk) == km.R(bk) and abs(km.F(wk) - km.F(bk)) == 2
        if rule in ('FR5', 'FF5'):
            return True
        if rule in ('MR1', 'MF1'):
            return fin is not None and bk == fin.corner
        if rule in ('MR2', 'MF2'):
            return fin is not None and bk == fin.other
        return False

    def white_audit(self, board, state, cands, gap):
        out = []
        nxt = getattr(state, 'next', None)
        if nxt is not None and nxt[0] == 'task' and nxt[1] < 1:
            out.append((core.TASK_LIMIT, 'mating task',
                        f'mating task asked for a move with {nxt[1]} of 3 White moves left'))
        if gap is not None and gap.rule in ('R2 step 2', 'MR1', 'MF1') and \
                nxt is not None and nxt[0] in ('r2step2', 'only'):
            out.append((core.ONE_NONE, gap.rule, 'starred rule required and supplied no move: ' + str(gap)))
        if self.hook:
            for rule, n in list(_LOG):
                if n == 0 and rule in STARRED and self._applies_without_move(board, rule, state):
                    out.append((core.ONE_NONE, rule,
                                f'{rule} applies (condition holds) but supplies no move; selector moved on'))
        return out


def adapter():
    return KRKAdapter()
