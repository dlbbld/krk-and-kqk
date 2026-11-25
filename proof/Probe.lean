/-! Feasibility probe (experiment, not project evidence):
    count the legal White-to-move KRK positions inside Lean. -/

def absDiff (a b : Nat) : Nat := if a ≤ b then b - a else a - b

/-- strictly between on a line -/
def between (a x b : Nat) : Bool := (a < x && x < b) || (b < x && x < a)

/-- Rook on square `r` attacks square `t`, with one possible blocker `blk`. -/
def rookAttacks (r t blk : Nat) : Bool :=
  let rf := r % 8; let rr := r / 8
  let tf := t % 8; let tr := t / 8
  let bf := blk % 8; let br := blk / 8
  if r == t then false
  else if rr == tr then !(br == rr && between rf bf tf)
  else if rf == tf then !(bf == rf && between rr br tr)
  else false

def kingsAdjacent (a b : Nat) : Bool :=
  absDiff (a % 8) (b % 8) ≤ 1 && absDiff (a / 8) (b / 8) ≤ 1

/-- Legal position with White to move: distinct squares, kings apart,
    Black's king not in check. Index = wk + 64*bk + 4096*r. -/
def legal (i : Nat) : Bool :=
  let wk := i % 64; let bk := (i / 64) % 64; let r := i / 4096
  wk != bk && wk != r && bk != r && !kingsAdjacent wk bk && !rookAttacks r bk wk

/-- Sum of `f` over `[lo, lo + 2^d)` by binary splitting (no deep recursion). -/
def sumRange (f : Nat → Nat) : Nat → Nat → Nat
  | 0, lo => f lo
  | d+1, lo => sumRange f d lo + sumRange f d (lo + 2^d)

def countLegal : Nat := sumRange (fun i => if legal i then 1 else 0) 18 0

#eval countLegal
