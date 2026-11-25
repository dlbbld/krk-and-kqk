import Chess

/-! Chess rules for king and queen against king (experiment, not project
evidence). Squares and the helpers `fileOf`, `rankOf`, `sq`, `dist`,
`between`, `adjacent` and `blocks` come from `Chess.lean`.

A position is the three squares and nothing else. Without a rook there is no
castling; without pawns, en passant and promotion cannot occur. -/
namespace Kqk

/-- White king, Black king, White queen. -/
structure Pos where
  wk : Nat
  bk : Nat
  q : Nat
deriving DecidableEq, Repr

def onDiagonal (a b : Nat) : Bool :=
  dist (fileOf a) (fileOf b) == dist (rankOf a) (rankOf b)

/-- `a` and `b` are different squares on a shared rank, file or diagonal. -/
def queenLine (a b : Nat) : Bool :=
  a != b && (rankOf a == rankOf b || fileOf a == fileOf b || onDiagonal a b)

/-- `x` stands strictly between `a` and `b` on a rank, file or diagonal
they share. -/
def blocksLine (a b x : Nat) : Bool :=
  blocks a b x ||
  (onDiagonal a b && onDiagonal a x &&
    between (fileOf a) (fileOf x) (fileOf b) && between (rankOf a) (rankOf x) (rankOf b))

/-- A queen on `q` attacks square `t` when the only other piece that can
stand in the way is on `blk`. -/
def queenAttacks (q t blk : Nat) : Bool := queenLine q t && !blocksLine q t blk

/-- A legal position with White to move: three distinct squares, the kings
not next to each other, Black's king not in check. -/
def wtmLegal (p : Pos) : Bool :=
  p.wk != p.bk && p.wk != p.q && p.bk != p.q &&
  !adjacent p.wk p.bk && !queenAttacks p.q p.bk p.wk

/-! ### White's moves -/

def whiteKingMoveOK (p : Pos) (t : Nat) : Bool :=
  t < 64 && t != p.wk && adjacent p.wk t && t != p.q && !adjacent t p.bk

/-- White's queen may move to `t`. Black's king is never captured: it is not
in check when White is to move. -/
def whiteQueenMoveOK (p : Pos) (t : Nat) : Bool :=
  t < 64 && queenLine p.q t && t != p.wk && t != p.bk &&
  !blocksLine p.q t p.wk && !blocksLine p.q t p.bk

/-- `n` arises from `p` by one legal White move. -/
def legalWhiteMove (p n : Pos) : Bool :=
  n.bk == p.bk &&
  ((n.q == p.q && whiteKingMoveOK p n.wk) || (n.wk == p.wk && whiteQueenMoveOK p n.q))

def queenTargets (p : Pos) : List Nat := (List.range 64).filter (whiteQueenMoveOK p)
def kingTargets (p : Pos) : List Nat := (List.range 64).filter (whiteKingMoveOK p)

/-! ### Black's moves, in a position with Black to move -/

def inCheck (p : Pos) : Bool := queenAttacks p.q p.bk p.wk

/-- Black's king may step to `t` without capturing. The king leaves its own
square, so only White's king can stand in the queen's way. -/
def blackStepOK (p : Pos) (t : Nat) : Bool :=
  t != p.bk && adjacent p.bk t && !adjacent t p.wk && t != p.q &&
  !queenAttacks p.q t p.wk

/-- Black's king can capture the queen: it stands next to it and White's
king does not guard it. -/
def queenHangs (p : Pos) : Bool := adjacent p.bk p.q && !adjacent p.wk p.q

/-- The positions after each of Black's non-capturing moves. -/
def blackReplies (p : Pos) : List Pos :=
  ((List.range 64).filter (blackStepOK p)).map fun t => { p with bk := t }

def isMate (p : Pos) : Bool := inCheck p && (blackReplies p).isEmpty && !queenHangs p

end Kqk
