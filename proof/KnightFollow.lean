import KqkChess

/-! The KQK Knight Follow method (experiment, not project evidence), written
from `docs/methods/kqk-knight-follow-method.md`, rules 0.1 to 4.4.

Reading used where the text leaves a case open: such a case supplies no move.
The theorem then fails for any start that can reach it, so a proved theorem
shows that these cases never arise.

- A prescribed move that is not a legal chess move is not repaired.
- A rule whose condition holds must supply its move; play does not fall
  through to the next rule.
- 2.1, 2.2, 3.4 and 3.5 need a valid quarter cage, and phase four needs a
  target cage.
- Resuming at 1.1 needs a position without a valid quarter cage.
- 3.1 and 4.3 are marked as allowing exactly one move. They supply a move
  only when exactly one fits: 3.1 when the queen can reach exactly one queen
  cage lock square, 4.3 when our king stands on exactly one edge line.
- A move the text calls mate has no continuation. -/
namespace Kqk.KnightFollow

/-- What the player remembers between moves. -/
inductive Mode where
  | start    -- nothing played yet: start with the first phase
  | toTwo    -- after 1.1: proceed to phase two
  | after12  -- after 1.2: phase two if there is a valid quarter cage, else 1.1
  | one      -- after 1.3 or 1.4: continue with 1.1
  | toThree  -- after 2.1: proceed to phase three
  | after22  -- after 2.2: phase three at knight distance, else 2.1
  | three    -- continue with 3.1
  | four     -- continue with 4.1
deriving DecidableEq, Repr

/-- A permitted White move: the new position, what is remembered, and
whether the text says the move is mate. -/
structure Mv where
  pos : Pos
  mode : Mode
  mustMate : Bool

def queenTo (p : Pos) (t : Nat) (mode : Mode) (mustMate : Bool := false) : Mv :=
  ⟨{ p with q := t }, mode, mustMate⟩

def kingTo (p : Pos) (t : Nat) (mode : Mode) : Mv := ⟨{ p with wk := t }, mode, false⟩

/-! ### Definitions -/

def corners : List Nat := [sq 0 0, sq 7 0, sq 0 7, sq 7 7]

def isCorner (s : Nat) : Bool :=
  (fileOf s == 0 || fileOf s == 7) && (rankOf s == 0 || rankOf s == 7)

/-- A knight on one square would attack the other. -/
def knightApart (a b : Nat) : Bool :=
  (dist (fileOf a) (fileOf b) == 1 && dist (rankOf a) (rankOf b) == 2) ||
  (dist (fileOf a) (fileOf b) == 2 && dist (rankOf a) (rankOf b) == 1)

def diagonallyNext (a b : Nat) : Bool :=
  dist (fileOf a) (fileOf b) == 1 && dist (rankOf a) (rankOf b) == 1

/-- The queen is at knight distance from Black's king. -/
def knightDistance (p : Pos) : Bool := knightApart p.q p.bk

def inside (a x b : Nat) : Bool := (a ≤ x && x ≤ b) || (b ≤ x && x ≤ a)

/-- `x` is in the block whose opposite corners are `q` and the corner `c`. -/
def inBlock (q c x : Nat) : Bool :=
  inside (fileOf q) (fileOf x) (fileOf c) && inside (rankOf q) (rankOf x) (rankOf c)

/-- Quarter cage with corner `c`: Black's king in the block, off the queen's
rank and file; our king outside the block. -/
def cage (p : Pos) (c : Nat) : Bool :=
  inBlock p.q c p.bk && fileOf p.bk != fileOf p.q && rankOf p.bk != rankOf p.q &&
  !inBlock p.q c p.wk

/-- Valid: the queen neither diagonally next to the corner nor a knight's
move from it. -/
def validCage (p : Pos) (c : Nat) : Bool :=
  cage p c && !diagonallyNext p.q c && !knightApart p.q c

/-- The corners with a valid quarter cage. At most one, since Black's king
lies on one side of the queen's file and one side of its rank. -/
def validCorners (p : Pos) : List Nat := corners.filter (validCage p)

def hasValid (p : Pos) : Bool := !(validCorners p).isEmpty

/-- The square reached from corner `c` by `f` files and `r` ranks towards
the centre. -/
def fromCorner (c f r : Nat) : Nat :=
  sq (if fileOf c == 0 then f else 7 - f) (if rankOf c == 0 then r else 7 - r)

/-- Queen cage lock squares: for a8 they are d7 and b5. -/
def lockSquares (c : Nat) : List Nat := [fromCorner c 3 1, fromCorner c 1 3]

/-- Support mating square: for a8 it is c6. -/
def supportSquare (c : Nat) : Nat := fromCorner c 2 2

/-- Mating square: for a8 it is b7. -/
def matingSquare (c : Nat) : Nat := fromCorner c 1 1

/-- Target cage with corner `c`. -/
def target (p : Pos) (c : Nat) : Bool := validCage p c && (lockSquares c).contains p.q

def targetCorners (p : Pos) : List Nat := corners.filter (target p)

def hasTarget (p : Pos) : Bool := !(targetCorners p).isEmpty

/-- `s` is on the edge of the board: rank 1, rank 8, the a-file or the h-file. -/
def isEdge (s : Nat) : Bool :=
  rankOf s == 0 || rankOf s == 7 || fileOf s == 0 || fileOf s == 7

/-- A square guarded by our king or not attacked by Black's king. -/
def safe (p : Pos) (t : Nat) : Bool := adjacent p.wk t || !adjacent p.bk t

/-- One king step towards `t`: along a shared rank or file, otherwise
diagonally. -/
def stepTowards (s t : Nat) : Nat :=
  let step (a b : Nat) : Nat := if a < b then a + 1 else if b < a then a - 1 else a
  sq (step (fileOf s) (fileOf t)) (step (rankOf s) (rankOf t))

/-! ### Phase zero -/

/-- Black's king in a corner, our king guards the square diagonally next to
that corner, and the queen can move there. -/
def zeroEntry (p : Pos) : Bool :=
  isCorner p.bk && adjacent p.wk (matingSquare p.bk) && p.wk != matingSquare p.bk &&
  whiteQueenMoveOK p (matingSquare p.bk)

/-- 0.1 Corner mate. -/
def phaseZero (p : Pos) : List Mv := [queenTo p (matingSquare p.bk) .start true]

/-! ### Phase one -/

def phaseOne (p : Pos) : List Mv :=
  let targets := queenTargets p
  -- 1.1 Build a valid quarter cage.
  let build := targets.filter fun t => safe p t && hasValid { p with q := t }
  if !build.isEmpty then build.map fun t => queenTo p t .toTwo
  -- 1.2 Reach the edge. A mating move ends the game; `wins` accepts mate
  -- after any permitted move.
  else if !isEdge p.q then
    (targets.filter fun t => isEdge t && !adjacent p.bk t).map fun t => queenTo p t .after12
  -- 1.3 Go to a corner (the queen is not in a corner) and 1.4 Go to another
  -- corner (it is): any free corner not attacked by Black's king. The
  -- queen's own square is never among its targets.
  else (targets.filter fun t => isCorner t && !adjacent p.bk t).map fun t => queenTo p t .one

/-! ### Phase two -/

def phaseTwo (p : Pos) : List Mv :=
  match validCorners p with
  | [c] =>
    let targets := queenTargets p
    -- 2.1 Move to knight distance.
    let knight := targets.filter fun t => knightApart t p.bk && validCage { p with q := t } c
    if !knight.isEmpty then knight.map fun t => queenTo p t .toThree
    -- 2.2 Move to an adjacent rank or file.
    else (targets.filter fun t =>
        (dist (fileOf t) (fileOf p.bk) == 1 || dist (rankOf t) (rankOf p.bk) == 1) &&
        safe p t && validCage { p with q := t } c).map fun t => queenTo p t .after22
  | _ => []

/-! ### Phase three -/

def phaseThree (p : Pos) : List Mv :=
  let targets := queenTargets p
  -- 3.1 Corner finish.
  if isCorner p.bk then
    let lock := targets.filter fun t => (lockSquares p.bk).contains t
    if lock.length == 1 then lock.map fun t => queenTo p t .four else []
  -- 3.2 Invert from edge rank.
  else if (rankOf p.q == 0 || rankOf p.q == 7) && knightDistance p then
    (targets.filter fun t => fileOf t == fileOf p.q && knightApart t p.bk).map fun t =>
      queenTo p t .three
  -- 3.3 Invert from edge file.
  else if (fileOf p.q == 0 || fileOf p.q == 7) && knightDistance p then
    (targets.filter fun t => rankOf t == rankOf p.q && knightApart t p.bk).map fun t =>
      queenTo p t .three
  else match validCorners p with
    | [c] =>
      -- 3.4 Follow.
      let follow := targets.filter fun t => knightApart t p.bk && validCage { p with q := t } c
      if !follow.isEmpty then follow.map fun t =>
        queenTo p t (if hasTarget { p with q := t } then .four else .three)
      -- 3.5 Keep the queen in place.
      else ((kingTargets p).filter fun t => !inBlock p.q c t).map fun t => kingTo p t .three
    | _ => []

/-! ### Phase four -/

def phaseFour (p : Pos) : List Mv :=
  match targetCorners p with
  | [c] =>
    let s := supportSquare c
    -- 4.1 Mate.
    if p.wk == s then [queenTo p (matingSquare c) .four true]
    -- 4.2 Approach along a rank or file.
    else if fileOf p.wk == fileOf s || rankOf p.wk == rankOf s then
      [kingTo p (stepTowards p.wk s) .four]
    -- 4.3 Walk around the queen: one square straight off the edge our king
    -- stands on.
    else if isEdge p.wk && diagonallyNext p.wk p.q then
      let f := fileOf p.wk
      let r := rankOf p.wk
      let off := (if r == 0 then [sq f 1] else []) ++ (if r == 7 then [sq f 6] else []) ++
        (if f == 0 then [sq 1 r] else []) ++ (if f == 7 then [sq 6 r] else [])
      if off.length == 1 then off.map fun t => kingTo p t .four else []
    -- 4.4 Approach diagonally: closer to both the support mating square's
    -- rank and its file.
    else [kingTo p (stepTowards p.wk s) .four]
  | _ => []

/-! ### The whole method

Proceeding to a phase checks its entry condition and otherwise goes on to
the next phase. -/

def fromThree (p : Pos) : List Mv := if !hasTarget p then phaseThree p else phaseFour p

def fromTwo (p : Pos) : List Mv :=
  if !hasTarget p && !knightDistance p then phaseTwo p else fromThree p

def fromOne (p : Pos) : List Mv := if !hasValid p then phaseOne p else fromTwo p

def fromZero (p : Pos) : List Mv := if zeroEntry p then phaseZero p else fromOne p

/-- The White moves the instructions permit, by what is remembered. -/
def permitted (p : Pos) : Mode → List Mv
  | .start => fromZero p
  | .toTwo => fromTwo p
  | .after12 => if hasValid p then fromTwo p else phaseOne p
  | .one => if hasValid p then [] else phaseOne p
  | .toThree => fromThree p
  | .after22 => if knightDistance p then fromThree p else phaseTwo p
  | .three => phaseThree p
  | .four => phaseFour p

end Kqk.KnightFollow
