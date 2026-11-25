/-! Chess rules for king and rook against king (experiment, not project evidence).

Squares are numbers 0..63: file + 8 * rank, with file 0 = a and rank 0 = rank 1.
White has king and rook; Black has only the king.

A position is the three squares and nothing else: it carries no castling
rights, and castling is not among White's moves. This matches the project's
domain, which starts without castling rights. With rights, a king on e1 and
a rook on a1 or h1 could castle; such starts are outside this proof.
Without pawns, en passant and promotion cannot occur. -/

def fileOf (s : Nat) : Nat := s % 8
def rankOf (s : Nat) : Nat := s / 8
def sq (file rank : Nat) : Nat := file + 8 * rank

def dist (a b : Nat) : Nat := if a ≤ b then b - a else a - b

/-- `x` lies strictly between `a` and `b`. -/
def between (a x b : Nat) : Bool := (a < x && x < b) || (b < x && x < a)

/-- The squares are equal or a king's step apart. -/
def adjacent (a b : Nat) : Bool :=
  dist (fileOf a) (fileOf b) ≤ 1 && dist (rankOf a) (rankOf b) ≤ 1

/-- `x` stands strictly between `a` and `b` on a rank or file they share. -/
def blocks (a b x : Nat) : Bool :=
  (rankOf a == rankOf b && rankOf x == rankOf a && between (fileOf a) (fileOf x) (fileOf b)) ||
  (fileOf a == fileOf b && fileOf x == fileOf a && between (rankOf a) (rankOf x) (rankOf b))

/-- A rook on `r` attacks square `t` when the only other piece that can stand
in the way is on `blk`. -/
def rookAttacks (r t blk : Nat) : Bool :=
  r != t && (rankOf r == rankOf t || fileOf r == fileOf t) && !blocks r t blk

/-- White king, Black king, White rook. -/
structure Pos where
  wk : Nat
  bk : Nat
  r : Nat
deriving DecidableEq, Repr

/-- A legal position with White to move: three distinct squares, the kings
not next to each other, Black's king not in check. -/
def wtmLegal (p : Pos) : Bool :=
  p.wk != p.bk && p.wk != p.r && p.bk != p.r &&
  !adjacent p.wk p.bk && !rookAttacks p.r p.bk p.wk

/-! ### White's moves -/

/-- White's king may move to `t`. -/
def whiteKingMoveOK (p : Pos) (t : Nat) : Bool :=
  t < 64 && t != p.wk && adjacent p.wk t && t != p.r && !adjacent t p.bk

/-- White's rook may move to `t`. Black's king is never captured: it is not
in check when White is to move. -/
def whiteRookMoveOK (p : Pos) (t : Nat) : Bool :=
  t < 64 && t != p.r && (rankOf t == rankOf p.r || fileOf t == fileOf p.r) &&
  t != p.wk && t != p.bk && !blocks p.r t p.wk && !blocks p.r t p.bk

/-- `q` arises from `p` by one legal White move. -/
def legalWhiteMove (p q : Pos) : Bool :=
  q.bk == p.bk &&
  ((q.r == p.r && whiteKingMoveOK p q.wk) || (q.wk == p.wk && whiteRookMoveOK p q.r))

/-- All squares White's rook may move to. -/
def rookTargets (p : Pos) : List Nat := (List.range 64).filter (whiteRookMoveOK p)

/-! ### Black's moves, in a position with Black to move -/

def inCheck (q : Pos) : Bool := rookAttacks q.r q.bk q.wk

/-- Black's king may step to `t` without capturing. The king leaves its own
square, so only White's king can stand in the rook's way. -/
def blackStepOK (q : Pos) (t : Nat) : Bool :=
  t != q.bk && adjacent q.bk t && !adjacent t q.wk && t != q.r &&
  !rookAttacks q.r t q.wk

/-- Black's king can capture the rook: it stands next to it and White's king
does not guard it. -/
def rookHangs (q : Pos) : Bool := adjacent q.bk q.r && !adjacent q.wk q.r

/-- The positions after each of Black's non-capturing moves. -/
def blackReplies (q : Pos) : List Pos :=
  ((List.range 64).filter (blackStepOK q)).map fun t => { q with bk := t }

def isMate (q : Pos) : Bool := inCheck q && (blackReplies q).isEmpty && !rookHangs q
