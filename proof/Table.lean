import Game

/-! Computing the table of move counts and checking it.
How the table is computed needs no trust: only the check
`certified` enters the proof. -/

def moveValue (t : Array Nat) (s : St) (m : Mv) : Nat :=
  if !legalWhiteMove s.pos m.pos then dead
  else if isMate m.pos then 0
  else if m.mustMate || rookHangs m.pos then dead
  else
    let rs := blackReplies m.pos
    if rs.isEmpty then dead
    else rs.foldl (fun acc q => max acc (t.getD (enc ⟨q, m.mode⟩) dead)) 0

def stateValue (t : Array Nat) (i : Nat) : Nat :=
  let s := dec i
  if !wtmLegal s.pos then dead
  else
    let ms := permitted s.pos s.mode
    if ms.isEmpty then dead
    else
      let v := ms.foldl (fun acc m => max acc (moveValue t s m)) 0
      if v ≥ unknown then v else v + 1

/-- One sweep over the states still unknown. -/
def sweep (t : Array Nat) (todo : Array Nat) : Array Nat × Array Nat := Id.run do
  let mut t := t
  let mut rest : Array Nat := #[]
  for i in todo do
    let v := stateValue t i
    if v == unknown then rest := rest.push i else t := t.set! i v
  return (t, rest)

def computeTable (_ : Unit) : Array Nat := Id.run do
  let mut t := Array.replicate stateCount unknown
  let mut todo := Array.range stateCount
  for _ in [0:100] do
    let before := todo.size
    let (t', todo') := sweep t todo
    t := t'
    todo := todo'
    if todo.size == before then break
  return t

/-- The bound on White's moves. -/
def bound : Nat := 37

/-- The check that enters the proof: the local condition for every state
counted within the bound, and every legal start counted within the bound. -/
def certified (t : Array Nat) : Bool :=
  allBelow (fun i => decide (bound < rkOf t i) || localOK (rkOf t) i) stateCount &&
  allBelow (fun p => !wtmLegal (dec p).pos || decide (rkOf t p ≤ bound)) boards
