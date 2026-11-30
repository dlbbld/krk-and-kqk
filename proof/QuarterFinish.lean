import Chess

/-! KRK quarter-board, from the definitions of the quarter cage and phase five.
The lock squares and the direction belong to the cage at entry. The waiting
move keeps that direction for the prescribed mate after Black replies. -/
namespace Quarter

inductive Corner where | a1 | h1 | a8 | h8
deriving DecidableEq, Repr

def corners : List Corner := [.a1, .h1, .a8, .h8]

/-- Square at the given inward file and rank offsets from the corner. -/
def fromCorner (c : Corner) (f r : Nat) : Nat :=
  match c with
  | .a1 => sq f r
  | .h1 => sq (7-f) r
  | .a8 => sq f (7-r)
  | .h8 => sq (7-f) (7-r)

def inside (a x b : Nat) : Bool := min a b ≤ x && x ≤ max a b

def inBlock (rook corner x : Nat) : Bool :=
  inside (fileOf rook) (fileOf x) (fileOf corner) &&
  inside (rankOf rook) (rankOf x) (rankOf corner)

def validCage (p : Pos) (c : Corner) : Bool :=
  let k := fromCorner c 0 0
  inBlock p.r k p.bk && fileOf p.bk != fileOf p.r && rankOf p.bk != rankOf p.r &&
  !inBlock p.r k p.wk &&
  !(dist (fileOf p.r) (fileOf k) == 1 && dist (rankOf p.r) (rankOf k) == 1)

inductive Axis where | rank | file
deriving DecidableEq, Repr

def axes : List Axis := [.rank, .file]

def target (p : Pos) (c : Corner) (ax : Axis) : Bool :=
  validCage p c && match ax with
    | .rank => p.r == fromCorner c 2 1 && p.wk == fromCorner c 1 2
    | .file => p.r == fromCorner c 1 2 && p.wk == fromCorner c 2 1

/-- 5.R1 / 5.F1 and step 2 of 5.R2 / 5.F2: "move the rook onto Black's king's
rank" (file). The text names only the line, so every legal rook move ending
on it is permitted. -/
def matingMoves (p : Pos) : Axis → List Pos
  | .rank => ((rookTargets p).filter fun t => rankOf t == rankOf p.bk).map fun t => {p with r := t}
  | .file => ((rookTargets p).filter fun t => fileOf t == fileOf p.bk).map fun t => {p with r := t}

def legalMate (p : Pos) (ax : Axis) : Bool :=
  let qs := matingMoves p ax
  !qs.isEmpty && qs.all fun q => legalWhiteMove p q && isMate q

/-- Step 1 of 5.R2 / 5.F2: one square along the specified line to a guarded square. -/
def waits (p : Pos) (ax : Axis) : List Nat :=
  (rookTargets p).filter fun t => adjacent p.wk t && adjacent p.r t &&
    match ax with
    | .rank => fileOf t == fileOf p.r
    | .file => rankOf t == rankOf p.r

def finishes (p : Pos) (c : Corner) (ax : Axis) : Bool :=
  if p.bk == fromCorner c 0 0 then legalMate p ax else
    let moves := waits p ax
    moves.length == 1 && moves.all fun t =>
      let q := {p with r := t}
      legalWhiteMove p q && !rookHangs q && !(blackReplies q).isEmpty &&
        (blackReplies q).all fun s => legalMate s ax

end Quarter
