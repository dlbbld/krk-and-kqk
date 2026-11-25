import QuarterFinish
import Game

/-! The KRK quarter-board procedure. Direct continuations are distinct from
phase entry. In phase four the chosen corner and orientation are remembered. -/
namespace Quarter

inductive Memory where
  | start | one | enterTwo | afterStep | enterThree | three | restore | enterFour
  | approach (corner : Corner) (axis : Axis)
  | finish (corner : Corner) (axis : Axis)
  | cornerWait (axis : Axis) | lastMate (axis : Axis)
deriving DecidableEq, Repr

structure Move where
  pos : Pos
  next : Memory
  mustMate : Bool := false

def rook (p : Pos) (t : Nat) (m : Memory) : Move := ⟨{p with r := t}, m, false⟩
def king (p : Pos) (t : Nat) (m : Memory) : Move := ⟨{p with wk := t}, m, false⟩

def cageCorner (p : Pos) := corners.find? (validCage p)

def oneLine (p : Pos) (c : Corner) : Option Axis :=
  let k := fromCorner c 0 0
  if dist (rankOf p.r) (rankOf k) == 1 then some .rank
  else if dist (fileOf p.r) (fileOf k) == 1 then some .file else none

def area (p : Pos) (c : Corner) : Nat :=
  let k := fromCorner c 0 0
  (dist (fileOf p.r) (fileOf k) + 1) * (dist (rankOf p.r) (rankOf k) + 1)

def shrinks (p : Pos) (c : Corner) : List Nat :=
  let size := fun t => area {p with r := t} c
  let ts := (rookTargets p).filter fun t =>
    adjacent p.wk t && validCage {p with r := t} c && size t < area p c
  smallest size ts

def closer (a b : Nat) : Nat := if a < b then a+1 else if b < a then a-1 else a

def cornerTask (p : Pos) : List Move :=
  let ax := if oppositionOnFile p then Axis.rank else Axis.file
  let across := match ax with
    | .rank => dist (fileOf p.r) (fileOf p.bk)
    | .file => dist (rankOf p.r) (rankOf p.bk)
  if across ≤ 1 then
    let t := match ax with
      | .rank => sq (if fileOf p.bk == 0 then 2 else 5) (rankOf p.r)
      | .file => sq (fileOf p.r) (if rankOf p.bk == 0 then 2 else 5)
    [rook p t (.cornerWait ax)]
  else [⟨matingMove p ax, .lastMate ax, true⟩]

def cornerWait (p : Pos) (ax : Axis) : List Move :=
  -- The same waiting step as half-board 0.1(2), transposed for shared ranks.
  let ms := match ax with
    | .rank => zeroA2 p
    | .file => onFiles zeroA2 p
  ms.map fun m => ⟨m.pos, .lastMate ax, false⟩

def guardedBuild (p : Pos) : List Nat :=
  (rookTargets p).filter fun t => adjacent p.wk t && (cageCorner {p with r := t}).isSome

def phaseOne (p : Pos) : List Move :=
  if corner p.bk && opposition p then cornerTask p else
  let build := guardedBuild p
  if !build.isEmpty then build.map fun t => rook p t .enterThree else
  let ts := rookTargets p
  let connect := ts.filter (adjacent p.wk)
  if !connect.isEmpty then connect.map fun t => rook p t .enterTwo else
  (ts.filter fun t => !adjacent p.bk t &&
    (dist (fileOf t) (fileOf p.wk) ≤ 1 || dist (rankOf t) (rankOf p.wk) ≤ 1)).map
    fun t => rook p t .one

def phaseTwo (p : Pos) : List Move :=
  if corner p.bk && opposition p then cornerTask p else
  let build := guardedBuild p
  if !build.isEmpty then build.map fun t => rook p t .enterThree else
  ((rookTargets p).filter fun t => adjacent p.r t &&
    (if rankOf p.r == rankOf p.wk then fileOf t == fileOf p.r
     else rankOf t == rankOf p.r)).map fun t => rook p t .afterStep

def afterShrink (p : Pos) (t : Nat) : Move :=
  let q := {p with r := t}
  let line := (cageCorner q).bind (oneLine q)
  rook p t (if line.isSome then .enterFour else .three)

def restore (p : Pos) : Move :=
  let t := if rankOf p.wk == rankOf p.r then
      sq (fileOf p.r) (closer (rankOf p.r) (rankOf p.bk))
    else sq (closer (fileOf p.r) (fileOf p.bk)) (rankOf p.r)
  afterShrink p t

def phaseThree (p : Pos) (c : Corner) : List Move :=
  let ts := shrinks p c
  if !ts.isEmpty then ts.map (afterShrink p) else
  let k := fromCorner c 0 0
  let f := fileOf p.r
  let r := rankOf p.r
  let targets := [sq (closer f (fileOf k)) r, sq f (closer r (rankOf k))]
  let steps := targets.filter (whiteKingMoveOK p)
  if !steps.isEmpty then steps.map fun t => king p t .restore
  else if targets.any (fun t => t != p.wk && adjacent p.wk t && adjacent p.bk t) then
    let t := if fileOf p.wk == f then sq (fileOf p.bk) (rankOf p.wk)
      else if fileOf p.wk == fileOf p.bk then sq f (rankOf p.wk)
      else if rankOf p.wk == r then sq (fileOf p.wk) (rankOf p.bk)
      else sq (fileOf p.wk) r
    [king p t .three]
  else ([sq f (rankOf p.wk), sq (fileOf p.wk) r].filter (whiteKingMoveOK p)).map
    fun t => king p t .three

def phaseFive (p : Pos) (c : Corner) (ax : Axis) : List Move :=
  if p.bk == fromCorner c 0 0 then [⟨matingMove p ax, .lastMate ax, true⟩] else
  (waits p ax).map fun t => rook p t (.lastMate ax)

def phaseFour (p : Pos) (c : Corner) (ax : Axis) : List Move :=
  let (rlock, klock) := match ax with
    | .rank => (fromCorner c 2 1, fromCorner c 1 2)
    | .file => (fromCorner c 1 2, fromCorner c 2 1)
  let next := Memory.approach c ax
  let ts := if p.r != rlock then shrinks p c else []
  if !ts.isEmpty then ts.map fun t => rook p t next
  else if p.r == rlock && whiteKingMoveOK p klock then [king p klock (.finish c ax)]
  else
    -- Work in rank coordinates, transposing the file instructions.
    let orient := fun t => if ax == .rank then t else tsq t
    let wk := orient p.wk
    let wr := orient p.r
    let bk := orient p.bk
    let lock := orient klock
    if fileOf wk == fileOf bk && dist (rankOf wk) (rankOf bk) == 2 then
      [king p (orient (sq (fileOf wr) (rankOf wk))) next]
    else if rankOf wk == rankOf lock then
      [king p (orient (sq (closer (fileOf wk) (fileOf lock)) (rankOf wk))) next]
    else if rankOf wk == rankOf wr then
      ((List.range 64).filter fun t => whiteKingMoveOK p t && adjacent p.r t &&
        fileOf t != fileOf p.wk && rankOf t != rankOf p.wk &&
        !inBlock p.r (fromCorner c 0 0) t).map fun t => king p t next
    else [king p (orient (sq (fileOf wk) (rankOf wr))) next]

def enterFour (p : Pos) : List Move := Id.run do
  let some c := cageCorner p | return []
  let some ax := oneLine p c | return []
  return if target p c ax then phaseFive p c ax else phaseFour p c ax

def enterThree (p : Pos) : List Move :=
  match cageCorner p with
  | some c => if (oneLine p c).isSome then enterFour p else phaseThree p c
  | none => []

def enterTwo (p : Pos) : List Move :=
  if (cageCorner p).isSome then enterThree p else phaseTwo p

def permitted (p : Pos) : Memory → List Move
  | .start => if adjacent p.wk p.r then enterTwo p else phaseOne p
  | .one => phaseOne p
  | .enterTwo | .afterStep => enterTwo p
  | .enterThree => enterThree p
  | .three => match cageCorner p with | some c => phaseThree p c | none => []
  | .restore => [restore p]
  | .enterFour => enterFour p
  | .approach c ax => phaseFour p c ax
  | .finish c ax => phaseFive p c ax
  | .cornerWait ax => cornerWait p ax
  | .lastMate ax => [⟨matingMove p ax, .lastMate ax, true⟩]

end Quarter
