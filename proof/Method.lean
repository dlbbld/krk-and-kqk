import Chess

/-! The KRK half-board method (experiment, not project evidence), written from
`docs/methods/krk-half-board-method.md`, rules 0.1 to 2.F7.

Reading used where the text leaves a case open: such a case supplies no move.
The theorem then fails for any start that can reach it, so a proved theorem
shows that these cases never arise.

- A prescribed move that is not a legal chess move is not repaired.
- A rule whose condition holds must supply its move; play does not fall
  through to the next rule.
- Rank play needs a rank cage and file play a file cage, except in the
  two-move finish of 2.R5/2.F5.
- Resuming at 1.1 needs a position without a half cage.
- A move the text calls mate has no continuation.

The file instructions are obtained from the rank instructions by exchanging
files and ranks, and 0.2 from 0.1 in the same way. The written text gives
both; they were compared by reading, not inside Lean. -/

/-- What the player remembers between moves. -/
inductive Mode where
  | start        -- nothing played yet
  | zeroA2       -- 0.1, step 2 is next
  | zeroA3       -- 0.1, step 3 is next
  | zeroB2       -- 0.2, step 2 is next
  | zeroB3       -- 0.2, step 3 is next
  | one          -- continue with 1.1
  | select       -- proceed to phase two and select the direction
  | rank         -- rank play, continue with 2.R1
  | file         -- file play, continue with 2.F1
  | rankPending  -- after the 2.R5 check: rank cage or two-move finish
  | filePending  -- after the 2.F5 check
  | rankMate     -- 2.R5 step 2 is next
  | fileMate     -- 2.F5 step 2 is next
deriving DecidableEq, Repr

/-- A permitted White move: the new position, what is remembered, and
whether the text says the move is mate. -/
structure Mv where
  pos : Pos
  mode : Mode
  mustMate : Bool

/-! ### Exchanging files and ranks -/

def tsq (s : Nat) : Nat := sq (rankOf s) (fileOf s)
def tpos (p : Pos) : Pos := ⟨tsq p.wk, tsq p.bk, tsq p.r⟩

def flipMode : Mode → Mode
  | .zeroA2 => .zeroB2 | .zeroA3 => .zeroB3
  | .zeroB2 => .zeroA2 | .zeroB3 => .zeroA3
  | .rank => .file | .file => .rank
  | .rankPending => .filePending | .filePending => .rankPending
  | .rankMate => .fileMate | .fileMate => .rankMate
  | m => m

def tmv (m : Mv) : Mv := ⟨tpos m.pos, flipMode m.mode, m.mustMate⟩

/-! ### Definitions -/

def rankCage (p : Pos) : Bool :=
  (rankOf p.wk < rankOf p.r && rankOf p.r < rankOf p.bk) ||
  (rankOf p.bk < rankOf p.r && rankOf p.r < rankOf p.wk)

def fileCage (p : Pos) : Bool :=
  (fileOf p.wk < fileOf p.r && fileOf p.r < fileOf p.bk) ||
  (fileOf p.bk < fileOf p.r && fileOf p.r < fileOf p.wk)

/-- Ranks on Black's king's side of the rook's rank, including that rank. -/
def rankDepth (p : Pos) : Nat :=
  if rankOf p.r < rankOf p.bk then 8 - rankOf p.r else rankOf p.r + 1

def fileDepth (p : Pos) : Nat :=
  if fileOf p.r < fileOf p.bk then 8 - fileOf p.r else fileOf p.r + 1

def corner (s : Nat) : Bool :=
  (fileOf s == 0 || fileOf s == 7) && (rankOf s == 0 || rankOf s == 7)

/-- The kings share a file with one square between them. -/
def oppositionOnFile (p : Pos) : Bool :=
  fileOf p.wk == fileOf p.bk && dist (rankOf p.wk) (rankOf p.bk) == 2

def oppositionOnRank (p : Pos) : Bool :=
  rankOf p.wk == rankOf p.bk && dist (fileOf p.wk) (fileOf p.bk) == 2

def opposition (p : Pos) : Bool := oppositionOnFile p || oppositionOnRank p

/-- `s` is on an outer line on which neither king stands. -/
def onKingFreeEdge (p : Pos) (s : Nat) : Bool :=
  (rankOf s == 0 && rankOf p.wk != 0 && rankOf p.bk != 0) ||
  (rankOf s == 7 && rankOf p.wk != 7 && rankOf p.bk != 7) ||
  (fileOf s == 0 && fileOf p.wk != 0 && fileOf p.bk != 0) ||
  (fileOf s == 7 && fileOf p.wk != 7 && fileOf p.bk != 7)

/-- The edge file farthest from Black's king's file. -/
def farFile (p : Pos) : Nat := if fileOf p.bk ≤ 3 then 7 else 0

def rookTo (p : Pos) (t : Nat) (mode : Mode) (mustMate : Bool := false) : Mv :=
  ⟨{ p with r := t }, mode, mustMate⟩

/-- Keep the elements of `l` with the smallest value of `f`. -/
def smallest (f : Nat → Nat) (l : List Nat) : List Nat :=
  l.filter fun x => l.all fun y => f x ≤ f y

/-! ### Phase zero -/

def zeroEntry (p : Pos) : Bool :=
  corner p.bk &&
  ((oppositionOnFile p && dist (fileOf p.r) (fileOf p.bk) == 1) ||
   (oppositionOnRank p && dist (rankOf p.r) (rankOf p.bk) == 1))

/-- 0.1 step 1: along its rank, one square further from the kings' file. -/
def zeroA1 (p : Pos) : List Mv :=
  let rf := fileOf p.r
  let kf := fileOf p.bk
  if kf < rf then [rookTo p (sq (rf + 1) (rankOf p.r)) .zeroA2]
  else if rf < kf && 0 < rf then [rookTo p (sq (rf - 1) (rankOf p.r)) .zeroA2]
  else []

/-- 0.1 step 2: one square along its file farther from Black's king's rank;
if that would leave the board, one square the other way. -/
def zeroA2 (p : Pos) : List Mv :=
  let rr := rankOf p.r
  let br := rankOf p.bk
  if br < rr then [rookTo p (sq (fileOf p.r) (if rr < 7 then rr + 1 else rr - 1)) .zeroA3]
  else if rr < br then [rookTo p (sq (fileOf p.r) (if 0 < rr then rr - 1 else rr + 1)) .zeroA3]
  else []

/-- 0.1 step 3: along its file onto Black's king's rank: mate. -/
def zeroA3 (p : Pos) : List Mv :=
  [rookTo p (sq (fileOf p.r) (rankOf p.bk)) .zeroA3 true]

/-! ### Phase one -/

/-- The four rules in order, the first that applies. -/
def phaseOne (p : Pos) : List Mv :=
  let targets := rookTargets p
  -- 1.1 Half cage now.
  let safe := targets.filter fun t => !adjacent p.bk t || adjacent p.wk t
  let rankMade := smallest (fun t => rankDepth { p with r := t })
    (safe.filter fun t => rankCage { p with r := t })
  let fileMade := smallest (fun t => fileDepth { p with r := t })
    (safe.filter fun t => fileCage { p with r := t })
  let made := rankMade ++ fileMade
  if !made.isEmpty then made.map fun t => rookTo p t .select
  else
    -- 1.2 Reach a king-free edge line.
    let edge := targets.filter fun t => onKingFreeEdge p t && !adjacent p.bk t
    if !onKingFreeEdge p p.r && !edge.isEmpty then edge.map fun t => rookTo p t .one
    else
      -- 1.3 Go to a corner; 1.4 Go to another corner.
      (targets.filter fun t => corner t && !adjacent p.bk t).map fun t => rookTo p t .one

/-! ### Phase two, rank instructions -/

/-- 2.R7 and step 1 of the 2.R5 finish: to the edge file farthest from
Black's king's file; if already there, one square inward. -/
def waitMove (p : Pos) (mode : Mode) : Mv :=
  let far := farFile p
  let f := if fileOf p.r == far then (if far == 7 then 6 else 1) else far
  rookTo p (sq f (rankOf p.r)) mode

/-- One king step towards `t`: along a shared rank or file, otherwise
diagonally. -/
def stepTowards (s t : Nat) : Nat :=
  let step (a b : Nat) : Nat := if a < b then a + 1 else if b < a then a - 1 else a
  sq (step (fileOf s) (fileOf t)) (step (rankOf s) (rankOf t))

/-- 2.R1 to 2.R7 in order, the first that applies. -/
def rankRules (p : Pos) : List Mv :=
  if !rankCage p then [] else
  let rr := rankOf p.r
  let rf := fileOf p.r
  let br := rankOf p.bk
  let bf := fileOf p.bk
  let farSq := sq (farFile p) rr
  -- 2.R1 Tighten the rank cage.
  let tighter := (rookTargets p).filter fun t =>
    fileOf t == rf && between rr (rankOf t) br && !adjacent p.bk t
  let best := smallest (fun t => dist (rankOf t) br) tighter
  if !best.isEmpty then best.map fun t => rookTo p t .rank
  else
    -- 2.R2 Tightening square attacked.
    let one := sq rf (if rr < br then rr + 1 else rr - 1)
    if rankOf one != br && adjacent p.bk one then [rookTo p farSq .rank]
    -- 2.R3 Evade rook.
    else if adjacent p.bk p.r then [rookTo p farSq .rank]
    -- 2.R4 Check in king opposition.
    else if opposition p then [rookTo p (sq rf br) .rank (br == 0 || br == 7)]
    -- 2.R5 Check with mate trap.
    else if 2 < rankDepth p && dist (rankOf p.wk) br == 2 &&
        ((fileOf p.wk == 2 && bf ≤ 1) || (fileOf p.wk == 5 && 6 ≤ bf)) then
      [rookTo p (sq rf br) .rankPending]
    -- The king approach square is defined only next to the rook's rank.
    else if dist br rr != 1 then []
    else
      let target := sq (if bf ≤ 3 then bf + 1 else bf - 1) (if rr < br then rr - 1 else rr + 1)
      -- 2.R6 King approach.
      if p.wk != target then [⟨{ p with wk := stepTowards p.wk target }, .rank, false⟩]
      -- 2.R7 Rook waiting move.
      else [waitMove p .rank]

/-- After the 2.R5 check and Black's reply. -/
def rankPending (p : Pos) : List Mv :=
  if rankCage p then rankRules p else [waitMove p .rankMate]

/-- 2.R5 step 2: along its rank onto Black's king's file: mate. -/
def rankMate (p : Pos) : List Mv :=
  [rookTo p (sq (fileOf p.bk) (rankOf p.r)) .rankMate true]

/-! ### File play and phase 0.2, by exchanging files and ranks -/

def onFiles (rule : Pos → List Mv) (p : Pos) : List Mv := (rule (tpos p)).map tmv

/-- Select rank or file: every existing half cage may be chosen. -/
def select (p : Pos) : List Mv :=
  (if rankCage p then rankRules p else []) ++
  (if fileCage p then onFiles rankRules p else [])

/-! ### The whole method -/

/-- The White moves the instructions permit, by what is remembered. -/
def permitted (p : Pos) : Mode → List Mv
  | .start =>
    if zeroEntry p then
      (if oppositionOnFile p then zeroA1 p else onFiles zeroA1 p)
    else if !(rankCage p || fileCage p) then phaseOne p
    else select p
  | .zeroA2 => zeroA2 p
  | .zeroA3 => zeroA3 p
  | .zeroB2 => onFiles zeroA2 p
  | .zeroB3 => onFiles zeroA3 p
  | .one => if rankCage p || fileCage p then [] else phaseOne p
  | .select => select p
  | .rank => rankRules p
  | .file => onFiles rankRules p
  | .rankPending => rankPending p
  | .filePending => onFiles rankPending p
  | .rankMate => rankMate p
  | .fileMate => onFiles rankMate p
