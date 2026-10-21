"""KQK quarter-board implementation (Revision 02).

Implements the endgame method literally from definitions and instructions in
instructions.md.

Revision 02 notes:
In Rule L1 ("without going past Black's rank or file"), reaching Black's
rank or file (landing on the cage lock square when Black occupies that
same file/rank) is permitted, as it does not go past Black's rank/file.
This corrects an earlier discrepancy where an extra reaching prohibition
was incorrectly applied to L1.
"""

from collections import deque
import sys
import chess

# Table of finishing squares (instructions.md lines 73-82)
# Corner, Cage lock square, Support mating square, Mating square
FINAL_TABLE = [
    (chess.A8, chess.D7, chess.B6, chess.B7),
    (chess.A8, chess.B5, chess.C7, chess.B7),
    (chess.H8, chess.E7, chess.G6, chess.G7),
    (chess.H8, chess.G5, chess.F7, chess.G7),
    (chess.A1, chess.D2, chess.B3, chess.B2),
    (chess.A1, chess.B4, chess.C2, chess.B2),
    (chess.H1, chess.E2, chess.G3, chess.G2),
    (chess.H1, chess.G4, chess.F2, chess.G2),
]

CORNERS = [chess.A1, chess.H1, chess.A8, chess.H8]

# Phase 0 geometry for Z2, Z3, Z4 keyed by (original_corner, initial_queen_sq):
# (lock_sq, edge_neighbor, z3_sq, other_lock_sq)
PHASE0_KNIGHT_GEOMETRY = {
    (chess.A8, chess.C7): (chess.D7, chess.D8, chess.C6, chess.B5),
    (chess.A8, chess.B6): (chess.B5, chess.A5, chess.C6, chess.D7),
    (chess.H8, chess.F7): (chess.E7, chess.E8, chess.F6, chess.G5),
    (chess.H8, chess.G6): (chess.G5, chess.H5, chess.F6, chess.E7),
    (chess.A1, chess.C2): (chess.D2, chess.D1, chess.C3, chess.B4),
    (chess.A1, chess.B3): (chess.B4, chess.A4, chess.C3, chess.D2),
    (chess.H1, chess.F2): (chess.E2, chess.E1, chess.F3, chess.G4),
    (chess.H1, chess.G3): (chess.G4, chess.H4, chess.F3, chess.E2),
}


# --- Distances & Basic Geometry ---


def king_distance(sq1: int, sq2: int) -> int:
  """King distance (Chebyshev distance): larger of file diff and rank diff."""
  return chess.square_distance(sq1, sq2)


def queen_knight_distance(wq: int, bk: int) -> bool:
  """Queen is at knight distance from Black king."""
  df = abs(chess.square_file(wq) - chess.square_file(bk))
  dr = abs(chess.square_rank(wq) - chess.square_rank(bk))
  return (df == 1 and dr == 2) or (df == 2 and dr == 1)


def kings_in_opposition(wk: int, bk: int) -> bool:
  """Opposition: share a rank or file with one square between them."""
  df = abs(chess.square_file(wk) - chess.square_file(bk))
  dr = abs(chess.square_rank(wk) - chess.square_rank(bk))
  return (df == 0 and dr == 2) or (dr == 0 and df == 2)


def in_block(sq: int, q: int, c: int) -> bool:
  """Whether square sq is inside rectangular block with corners q and c."""
  f, r = chess.square_file(sq), chess.square_rank(sq)
  qf, qr = chess.square_file(q), chess.square_rank(q)
  cf, cr = chess.square_file(c), chess.square_rank(c)
  return min(qf, cf) <= f <= max(qf, cf) and min(qr, cr) <= r <= max(qr, cr)


# --- Cages ---


def get_cage(wq: int, bk: int, wk: int):
  """Returns cage dict if block formed by wq and a corner is a cage; else None.

  Block is a cage when Black's king occupies a square of the block not on
  the queen's rank or file, and White's king is outside the whole block.
  """
  qf, qr = chess.square_file(wq), chess.square_rank(wq)
  bf, br = chess.square_file(bk), chess.square_rank(bk)
  if bf == qf or br == qr:
    return None

  for c in CORNERS:
    if in_block(bk, wq, c) and not in_block(wk, wq, c):
      cf, cr = chess.square_file(c), chess.square_rank(c)
      int_files = abs(qf - cf)
      int_ranks = abs(qr - cr)
      size = (int_files + 1) * (int_ranks + 1)
      int_size = int_files * int_ranks
      return {
          'corner': c,
          'queen': wq,
          'size': size,
          'int_size': int_size,
          'int_files': int_files,
          'int_ranks': int_ranks,
      }
  return None


def is_one_line_cage(cage) -> bool:
  """One-line cage: exactly one interior rank or exactly one interior file."""
  if cage is None:
    return False
  return cage['int_files'] == 1 or cage['int_ranks'] == 1


def is_final_cage(wq: int, bk: int, wk: int) -> bool:
  """Final cage: queen and board edges confine Black to two neighbouring

  edge squares, one a corner. Our king is outside the cage; the queen is
  unattacked or guarded, and interior has more than two squares.
  """
  cage = get_cage(wq, bk, wk)
  if cage is None:
    return False
  if cage['int_size'] <= 2:
    return False
  if not (king_distance(wq, bk) > 1 or king_distance(wq, wk) == 1):
    return False
  for c, lock, supp, mate in FINAL_TABLE:
    if cage['corner'] == c and wq == lock:
      return True
  return False


def get_shrink_targets(cage):
  """Queen shrink targets: next to queen towards Black reducing dimension > 1."""
  c = cage['corner']
  wq = cage['queen']
  qf, qr = chess.square_file(wq), chess.square_rank(wq)
  cf, cr = chess.square_file(c), chess.square_rank(c)
  df = 1 if cf > qf else -1
  dr = 1 if cr > qr else -1
  targets = []
  if cage['int_files'] > 1:
    targets.append(chess.square(qf + df, qr))
  if cage['int_ranks'] > 1:
    targets.append(chess.square(qf, qr + dr))
  return targets


def route_distance_to_shrink_target(
    start_sq: int, target_sq: int, wq: int, corner: int
) -> int:
  """King distance to queen shrink target: shortest king route whose

  intermediate squares are outside cage. Endpoint is target.
  """
  if in_block(start_sq, wq, corner):
    return 999
  q = deque([(start_sq, 0)])
  visited = {start_sq}
  while q:
    curr, d = q.popleft()
    if king_distance(curr, target_sq) == 1:
      return d + 1
    cf, cr = chess.square_file(curr), chess.square_rank(curr)
    for nf in (cf - 1, cf, cf + 1):
      for nr in (cr - 1, cr, cr + 1):
        if 0 <= nf <= 7 and 0 <= nr <= 7:
          nsq = chess.square(nf, nr)
          if nsq not in visited and not in_block(nsq, wq, corner):
            visited.add(nsq)
            q.append((nsq, d + 1))
  return 999


def is_safe_queen_square(q_dest: int, bk: int, wk: int) -> bool:
  """Guarded square or a square not attacked by Black."""
  return king_distance(q_dest, bk) > 1 or king_distance(q_dest, wk) == 1


def without_crossing_black(q_src: int, q_dest: int, bk: int) -> bool:
  """Does not cross Black's rank or file, and does not land on it.

  Used in A1 and R2 where making/shrinking a cage requires keeping Black
  in the cage interior (not on the queen's rank or file).
  """
  sf, sr = chess.square_file(q_src), chess.square_rank(q_src)
  df, dr = chess.square_file(q_dest), chess.square_rank(q_dest)
  bf, br = chess.square_file(bk), chess.square_rank(bk)
  if df == bf or dr == br:
    return False
  if (sf < bf and df > bf) or (sf > bf and df < bf):
    return False
  if (sr < br and dr > br) or (sr > br and dr < br):
    return False
  return True


def without_going_past_black(q_src: int, q_dest: int, bk: int) -> bool:
  """Does not go strictly past Black's rank or file.

  Landing on Black's rank or file (reaching it) is permitted;
  crossing strictly past it is forbidden. Used in L1.
  """
  sf, sr = chess.square_file(q_src), chess.square_rank(q_src)
  df, dr = chess.square_file(q_dest), chess.square_rank(q_dest)
  bf, br = chess.square_file(bk), chess.square_rank(bk)
  if (sf < bf and df > bf) or (sf > bf and df < bf):
    return False
  if (sr < br and dr > br) or (sr > br and dr < br):
    return False
  return True


def get_finishing_squares_for_one_line(cage):
  """Find (lock, support, mate) matching corner and line of one-line cage."""
  c = cage['corner']
  wq = cage['queen']
  qf, qr = chess.square_file(wq), chess.square_rank(wq)
  for tc, lock, supp, mate in FINAL_TABLE:
    if tc == c:
      lf, lr = chess.square_file(lock), chess.square_rank(lock)
      if cage['int_ranks'] == 1 and qr == lr:
        return (lock, supp, mate)
      if cage['int_files'] == 1 and qf == lf:
        return (lock, supp, mate)
  return None


def get_finishing_squares_for_final_cage(cage):
  """Find (lock, support, mate) matching corner and queen of final cage."""
  c = cage['corner']
  wq = cage['queen']
  for tc, lock, supp, mate in FINAL_TABLE:
    if tc == c and wq == lock:
      return (lock, supp, mate)
  return None


def get_empty_edge_line_squares(bk: int, wk: int):
  """Squares on board-edge ranks or files occupied by neither king."""
  bf, br = chess.square_file(bk), chess.square_rank(bk)
  wf, wr = chess.square_file(wk), chess.square_rank(wk)
  empty_files = {f for f in (0, 7) if bf != f and wf != f}
  empty_ranks = {r for r in (0, 7) if br != r and wr != r}
  sqs = set()
  for s in chess.SQUARES:
    if chess.square_file(s) in empty_files or chess.square_rank(s) in empty_ranks:
      sqs.add(s)
  return sqs


# --- Phase Entry Evaluation ---


def check_phase_entry(phase: int, board: chess.Board) -> bool:
  bk = board.king(chess.BLACK)
  wk = board.king(chess.WHITE)
  wq = list(board.pieces(chess.QUEEN, chess.WHITE))[0]
  cage = get_cage(wq, bk, wk)

  if phase == 0:
    return bk in CORNERS and (
        kings_in_opposition(wk, bk) or queen_knight_distance(wq, bk)
    )
  elif phase == 1:
    return cage is None
  elif phase == 2:
    if cage is None:
      return False
    for m in board.legal_moves:
      if m.from_square == wq:
        q2 = m.to_square
        if is_safe_queen_square(q2, bk, wk) and without_crossing_black(
            wq, q2, bk
        ):
          c2 = get_cage(q2, bk, wk)
          if c2 is not None and c2['size'] < cage['size'] and c2['size'] != 6:
            return True
    return False
  elif phase == 3:
    return not is_one_line_cage(cage)
  elif phase == 4:
    return is_one_line_cage(cage) and not is_final_cage(wq, bk, wk)
  elif phase == 5:
    return is_final_cage(wq, bk, wk)
  return False


# --- Rule Move Evaluators ---


def evaluate_rule(rule: str, board: chess.Board, state: dict):
  bk = board.king(chess.BLACK)
  wk = board.king(chess.WHITE)
  wq = list(board.pieces(chess.QUEEN, chess.WHITE))[0]
  cage = get_cage(wq, bk, wk)

  if rule == 'Z1':
    # Corner opposition mate: If kings in opposition, play any mate in one.
    if kings_in_opposition(wk, bk):
      cands = []
      for m in board.legal_moves:
        board.push(m)
        mate = board.is_checkmate()
        board.pop()
        if mate:
          cands.append(m)
      return cands
    return []

  elif rule == 'Z2':
    # Shift queen to cage lock square if lock and edge neighbour unoccupied.
    orig_c = state.get('original_corner')
    geom = PHASE0_KNIGHT_GEOMETRY.get((orig_c, wq))
    if geom:
      lock_sq, edge_nb, z3_sq, other_lock = geom
      if board.piece_at(lock_sq) is None and board.piece_at(edge_nb) is None:
        m = chess.Move(wq, lock_sq)
        if m in board.legal_moves:
          return [m]
    return []

  elif rule == 'Z3':
    # Leave blocked line: king occupies cage lock square or edge neighbour.
    orig_c = state.get('original_corner')
    geom = PHASE0_KNIGHT_GEOMETRY.get((orig_c, wq))
    if geom:
      lock_sq, edge_nb, z3_sq, other_lock = geom
      if wk in (lock_sq, edge_nb):
        m = chess.Move(wq, z3_sq)
        if m in board.legal_moves:
          return [m]
    return []

  elif rule == 'Z4':
    # Complete corner cage: move diagonally to other cage lock square.
    orig_c = state.get('original_corner')
    for (c, q_init), (
        lock_sq,
        edge_nb,
        z3_sq,
        other_lock,
    ) in PHASE0_KNIGHT_GEOMETRY.items():
      if c == orig_c and wq == z3_sq and wk in (lock_sq, edge_nb):
        m = chess.Move(wq, other_lock)
        if m in board.legal_moves:
          return [m]
    return []

  elif rule == 'B1':
    # Build with queen: guarded or unattacked, making cage, excluding size 6.
    cands = []
    for m in board.legal_moves:
      if m.from_square == wq:
        q2 = m.to_square
        if is_safe_queen_square(q2, bk, wk):
          c2 = get_cage(q2, bk, wk)
          if c2 is not None and c2['size'] != 6:
            cands.append(m)
    return cands

  elif rule == 'B2':
    # Enter empty edge line: if not on empty edge line nor corner.
    empty_sqs = get_empty_edge_line_squares(bk, wk)
    if wq not in empty_sqs and wq not in CORNERS:
      cands = []
      for m in board.legal_moves:
        if m.from_square == wq:
          q2 = m.to_square
          if q2 in empty_sqs and king_distance(q2, bk) > 1:
            cands.append(m)
      return cands
    return []

  elif rule == 'B3':
    # Go to unattacked corner.
    cands = []
    for m in board.legal_moves:
      if m.from_square == wq:
        q2 = m.to_square
        if q2 in CORNERS and king_distance(q2, bk) > 1:
          cands.append(m)
    return cands

  elif rule == 'A1':
    # Shrink as much as possible: smallest cage available without crossing Black.
    if cage is None:
      return []
    best_size = cage['size']
    cands = []
    for m in board.legal_moves:
      if m.from_square == wq:
        q2 = m.to_square
        if is_safe_queen_square(q2, bk, wk) and without_crossing_black(
            wq, q2, bk
        ):
          c2 = get_cage(q2, bk, wk)
          if c2 is not None and c2['size'] != 6 and c2['size'] < cage['size']:
            if c2['size'] < best_size:
              best_size = c2['size']
              cands = [m]
            elif c2['size'] == best_size:
              cands.append(m)
    return cands

  elif rule == 'R1':
    # Make one-line cage: queen moves 1 square along rank/file/diagonal.
    if cage is None:
      return []
    best_size = 999
    cands = []
    for m in board.legal_moves:
      if m.from_square == wq and king_distance(wq, m.to_square) == 1:
        q2 = m.to_square
        if is_safe_queen_square(q2, bk, wk):
          c2 = get_cage(q2, bk, wk)
          if c2 is not None and is_one_line_cage(c2) and c2['size'] != 6:
            if c2['size'] < best_size:
              best_size = c2['size']
              cands = [m]
            elif c2['size'] == best_size:
              cands.append(m)
    return cands

  elif rule == 'R2':
    # Shrink by one square: queen moves 1 square towards Black along rank/file.
    if cage is None:
      return []
    qf, qr = chess.square_file(wq), chess.square_rank(wq)
    bf, br = chess.square_file(bk), chess.square_rank(bk)
    df = 1 if bf > qf else -1
    dr = 1 if br > qr else -1
    step_sqs = [chess.square(qf + df, qr), chess.square(qf, qr + dr)]
    cands = []
    for q2 in step_sqs:
      m = chess.Move(wq, q2)
      if m in board.legal_moves:
        if is_safe_queen_square(q2, bk, wk) and without_crossing_black(
            wq, q2, bk
        ):
          c2 = get_cage(q2, bk, wk)
          if c2 is not None and c2['size'] != 6:
            cands.append(m)
    return cands

  elif rule == 'R3':
    # Approach queen shrink target: king distance to nearest target > 1.
    if cage is None:
      return []
    targets = get_shrink_targets(cage)
    if not targets:
      return []
    dists = {
        t: route_distance_to_shrink_target(wk, t, wq, cage['corner'])
        for t in targets
    }
    min_d = min(dists.values())
    if min_d > 1:
      cands = []
      for m in board.legal_moves:
        if m.from_square == wk:
          k2 = m.to_square
          if not in_block(k2, wq, cage['corner']):
            new_min_d = min(
                route_distance_to_shrink_target(k2, t, wq, cage['corner'])
                for t in targets
            )
            if new_min_d < min_d:
              cands.append(m)
      return cands
    return []

  elif rule == 'R4':
    # Keep supporting queen shrink target: king distance == 1.
    if cage is None:
      return []
    targets = get_shrink_targets(cage)
    if not targets:
      return []
    dists = {
        t: route_distance_to_shrink_target(wk, t, wq, cage['corner'])
        for t in targets
    }
    min_d = min(dists.values())
    if min_d == 1:
      nearest_targets = [t for t, d in dists.items() if d == 1]
      cands = []
      for m in board.legal_moves:
        if m.from_square == wk:
          k2 = m.to_square
          if not in_block(k2, wq, cage['corner']):
            if any(
                route_distance_to_shrink_target(k2, t, wq, cage['corner']) == 1
                for t in nearest_targets
            ):
              cands.append(m)
      return cands
    return []

  elif rule == 'L1':
    # Reach cage lock square: without going past Black's rank or file.
    if cage is None:
      return []
    fin = get_finishing_squares_for_one_line(cage)
    if not fin:
      return []
    lock_sq, supp_sq, mate_sq = fin
    m = chess.Move(wq, lock_sq)
    if m in board.legal_moves:
      if is_safe_queen_square(lock_sq, bk, wk) and without_going_past_black(
          wq, lock_sq, bk
      ):
        return [m]
    return []

  elif rule == 'L2':
    # Follow along the line: queen moves along rank/file reducing distance to lock.
    if cage is None:
      return []
    fin = get_finishing_squares_for_one_line(cage)
    if not fin:
      return []
    lock_sq, supp_sq, mate_sq = fin
    curr_d = king_distance(wq, lock_sq)
    best_d = curr_d
    cands = []
    for m in board.legal_moves:
      if m.from_square == wq:
        q2 = m.to_square
        if (
            chess.square_file(q2) == chess.square_file(wq)
            or chess.square_rank(q2) == chess.square_rank(wq)
        ):
          if is_safe_queen_square(q2, bk, wk) and without_crossing_black(
              wq, q2, bk
          ):
            c2 = get_cage(q2, bk, wk)
            if c2 is not None and is_one_line_cage(c2) and c2['size'] != 6:
              d2 = king_distance(q2, lock_sq)
              if d2 < best_d:
                best_d = d2
                cands = [m]
              elif d2 == best_d and best_d < curr_d:
                cands.append(m)
    return cands

  elif rule == 'L3':
    # Approach support mating square: king moves outside cage with smallest dist.
    if cage is None:
      return []
    fin = get_finishing_squares_for_one_line(cage)
    if not fin:
      return []
    lock_sq, supp_sq, mate_sq = fin
    if wk != supp_sq:
      best_d = 999
      cands = []
      for m in board.legal_moves:
        if m.from_square == wk:
          k2 = m.to_square
          if not in_block(k2, wq, cage['corner']):
            d2 = king_distance(k2, supp_sq)
            if d2 < best_d:
              best_d = d2
              cands = [m]
            elif d2 == best_d:
              cands.append(m)
      return cands
    else:
      cands = []
      for m in board.legal_moves:
        if m.from_square == wk:
          k2 = m.to_square
          if (
              not in_block(k2, wq, cage['corner'])
              and king_distance(k2, supp_sq) == 1
          ):
            cands.append(m)
      return cands

  elif rule == 'M1':
    # Reach support mating square: move outside cage with smallest dist.
    if cage is None:
      return []
    fin = get_finishing_squares_for_final_cage(cage)
    if not fin:
      return []
    lock_sq, supp_sq, mate_sq = fin
    if wk != supp_sq:
      best_d = 999
      cands = []
      for m in board.legal_moves:
        if m.from_square == wk:
          k2 = m.to_square
          if not in_block(k2, wq, cage['corner']):
            d2 = king_distance(k2, supp_sq)
            if d2 < best_d:
              best_d = d2
              cands = [m]
            elif d2 == best_d:
              cands.append(m)
      return cands
    return []

  elif rule == 'M2':
    # Mate: queen moves to mating square.
    if cage is None:
      return []
    fin = get_finishing_squares_for_final_cage(cage)
    if not fin:
      return []
    lock_sq, supp_sq, mate_sq = fin
    m = chess.Move(wq, mate_sq)
    if m in board.legal_moves:
      return [m]
    return []

  return []


PHASE_RULES = {
    0: ['Z1', 'Z2', 'Z3', 'Z4'],
    1: ['B1', 'B2', 'B3'],
    2: ['A1'],
    3: ['R1', 'R2', 'R3', 'R4'],
    4: ['L1', 'L2', 'L3'],
    5: ['M1', 'M2'],
}


# --- Candidate Selection & Continuation Management ---


def select_candidates(board: chess.Board, state: dict):
  """Evaluates current position according to instructions and remembered state.

  Returns (selected_rule_name, candidate_moves_list, next_state).
  """
  mode = state.get('mode', 'start')
  bk = board.king(chess.BLACK)
  wk = board.king(chess.WHITE)
  wq = list(board.pieces(chess.QUEEN, chess.WHITE))[0]

  if mode == 'start':
    start_phase = 0
  elif mode == 'proceed_phase':
    start_phase = state['target_phase']
  elif mode == 'after_B2':
    if get_cage(wq, bk, wk) is not None:
      start_phase = 2
      mode = 'proceed_phase'
    else:
      mode = 'continue_rule'
      state['target_rule'] = 'B1'
  elif mode == 'after_R1':
    if is_final_cage(wq, bk, wk):
      start_phase = 5
    else:
      start_phase = 4
    mode = 'proceed_phase'

  if mode in ('start', 'proceed_phase'):
    entered_phase = None
    for p in range(start_phase, 6):
      if check_phase_entry(p, board):
        entered_phase = p
        if p == 0:
          state['original_corner'] = bk
        break
    if entered_phase is None:
      return None, [], state
    rules_to_check = PHASE_RULES[entered_phase]
  elif mode == 'continue_rule':
    tr = state['target_rule']
    for p, rlist in PHASE_RULES.items():
      if tr in rlist:
        idx = rlist.index(tr)
        rules_to_check = rlist[idx:]
        break

  for r in rules_to_check:
    cands = evaluate_rule(r, board, state)
    if cands:
      next_state = dict(state)
      if r in ('Z1', 'M2'):
        next_state['mode'] = 'done'
      elif r in ('Z2', 'Z4', 'L1'):
        next_state['mode'] = 'proceed_phase'
        next_state['target_phase'] = 5
      elif r == 'Z3':
        next_state['mode'] = 'continue_rule'
        next_state['target_rule'] = 'Z4'
      elif r == 'B1':
        next_state['mode'] = 'proceed_phase'
        next_state['target_phase'] = 2
      elif r == 'B2':
        next_state['mode'] = 'after_B2'
      elif r == 'B3':
        next_state['mode'] = 'continue_rule'
        next_state['target_rule'] = 'B1'
      elif r == 'A1':
        next_state['mode'] = 'proceed_phase'
        next_state['target_phase'] = 3
      elif r == 'R1':
        next_state['mode'] = 'after_R1'
      elif r in ('R2', 'R3', 'R4'):
        next_state['mode'] = 'continue_rule'
        next_state['target_rule'] = 'R1'
      elif r in ('L2', 'L3'):
        next_state['mode'] = 'continue_rule'
        next_state['target_rule'] = 'L1'
      elif r == 'M1':
        next_state['mode'] = 'continue_rule'
        next_state['target_rule'] = 'M1'
      return r, cands, next_state

  return None, [], state


def play_game(fen: str = None, max_white_moves: int = 50, verbose: bool = True):
  """Plays a full game from a FEN or standard default position."""
  if fen:
    board = chess.Board(fen)
  else:
    # A standard non-cage starting position: Ka8, Ke1, Qd1
    board = chess.Board('k7/8/8/8/8/8/8/3QK3 w - - 0 1')

  state = {'mode': 'start'}
  white_moves = 0
  if verbose:
    print(f'Starting position: {board.fen()}')

  while not board.is_game_over() and white_moves < max_white_moves:
    rule, cands, state = select_candidates(board, state)
    if not cands:
      if verbose:
        print(f'No candidate moves found under state {state}!')
      break

    cand_strs = [m.uci() for m in cands]
    chosen = cands[0]
    white_moves += 1
    if verbose:
      print(
          f'White move {white_moves}: Rule [{rule}] candidates={cand_strs}'
          f' -> chosen {chosen.uci()}'
      )
    board.push(chosen)

    if board.is_game_over():
      break

    b_moves = list(board.legal_moves)
    b_chosen = b_moves[0]
    board.push(b_chosen)
    if verbose:
      print(f'Black reply: {b_chosen.uci()}')

  if verbose:
    if board.is_checkmate():
      print(f'Checkmate delivered in {white_moves} White moves!')
    elif board.is_stalemate():
      print('Stalemate!')
    else:
      print(f'Game ended: terminal={board.is_game_over()}, moves={white_moves}')

  return board.is_checkmate(), white_moves


if __name__ == '__main__':
  fen_arg = sys.argv[1] if len(sys.argv) > 1 else None
  play_game(fen_arg, verbose=True)
