import Game

/-! Computing the table of move counts and checking it (experiment, not
project evidence). How the table is computed needs no trust: only the check
`certified` enters the proof. -/

def unknown : Nat := 254
def dead : Nat := 255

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

def rkOf (t : Array Nat) (i : Nat) : Nat := t.getD i dead

def allBelow (f : Nat → Bool) : Nat → Bool
  | 0 => true
  | n + 1 => f n && allBelow f n

theorem allBelow_spec (f : Nat → Bool) :
    ∀ n, allBelow f n = true → ∀ i, i < n → f i = true := by
  intro n
  induction n with
  | zero => intro _ i hi; omega
  | succ n ih =>
    intro h i hi
    simp only [allBelow, Bool.and_eq_true] at h
    by_cases hin : i = n
    · subst hin; exact h.1
    · exact ih h.2 i (by omega)

/-- How many numbers below `n` satisfy `f`. -/
def countBelow (f : Nat → Bool) (n : Nat) : Nat := go n 0
where
  go : Nat → Nat → Nat
    | 0, acc => acc
    | k + 1, acc => go k (if f k then acc + 1 else acc)

/-- The bound on White's moves. -/
def bound : Nat := 37

/-- The check that enters the proof: the local condition for every state
counted within the bound, and every legal start counted within the bound. -/
def certified (t : Array Nat) : Bool :=
  allBelow (fun i => decide (bound < rkOf t i) || localOK (rkOf t) i) stateCount &&
  allBelow (fun p => !wtmLegal (dec p).pos || decide (rkOf t p ≤ bound)) boards
