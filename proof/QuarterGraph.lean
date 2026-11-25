import QuarterMethod
import Table

namespace Quarter

def memories : List Memory :=
  [.start, .one, .enterTwo, .afterStep, .enterThree, .three, .restore, .enterFour] ++
  (corners.flatMap fun c => axes.map (.approach c ·)) ++
  (corners.flatMap fun c => axes.map (.finish c ·)) ++
  axes.map .cornerWait ++ axes.map .lastMate

structure State where
  pos : Pos
  mem : Memory
deriving DecidableEq

def place (p : Pos) := p.wk + 64*p.bk + 4096*p.r
def index (s : State) := place s.pos + boards * memories.idxOf s.mem
def capacity := boards * memories.length
def decode (i : Nat) : State :=
  ⟨(dec i).pos, memories[i / boards]?.getD .start⟩

theorem initial_index (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64) :
    ∃ i, i < boards ∧ decode i = ⟨⟨wk,bk,r⟩, .start⟩ := by
  obtain ⟨i, hi, h⟩ := start_index wk bk r hw hb hr
  have hp := congrArg St.pos h
  exact ⟨i, hi, by simp [decode, hp, Nat.div_eq_of_lt hi, memories]⟩

inductive Side where | white | black
deriving DecidableEq

structure Ply where
  pos : Pos
  side : Side
  mem : Memory

def white (s : State) : Ply := ⟨s.pos, .white, s.mem⟩
def black (m : Move) : Ply := ⟨m.pos, .black, m.next⟩
def board (x : Ply) := (x.pos, x.side)

/-- A board has a second height during the corner waiting step or the
prescribed final mate. These are existing continuations, not player checks. -/
def tag : Memory → Bool
  | .cornerWait _ | .lastMate _ => true
  | _ => false

def vertex (b : Pos × Side) (slot : Bool) :=
  place b.1 + boards * (slot.toNat + 2 * (b.2 == .black).toNat)
def key (x : Ply) := vertex (board x) (tag x.mem)

structure Graph where
  seen : Array Bool
  states : Array Nat
  rounds : Array (Nat × Nat)
  plies : Array (Nat × Nat)

/-- Generate candidate data from the written method. The independent local
certificate check below requires all legal roots and closure under moves. -/
def enumerate (_ : Unit) : Graph := Id.run do
  let mut seen := Array.replicate capacity false
  let mut states := #[]
  for i in [0:boards] do
    if wtmLegal (decode i).pos then
      seen := seen.set! i true
      states := states.push i
  let mut rounds := #[]
  let mut plies := #[]
  let mut k := 0
  while k < states.size do
    let i := states[k]!
    k := k + 1
    let s := decode i
    for m in permitted s.pos s.mem do
      let b := key (black m)
      plies := plies.push (key (white s), b)
      for q in blackReplies m.pos do
        let child : State := ⟨q,m.next⟩
        let j := index child
        plies := plies.push (b, key (white child))
        rounds := rounds.push (i,j)
        if !seen[j]! then
          seen := seen.set! j true
          states := states.push j
  return ⟨seen, states, rounds, plies⟩

/-- Longest-path relaxation, bounded so a cyclic candidate fails the later
check. The bound here imposes no limit on the games quantified over. -/
def levels (size base : Nat) (edges : Array (Nat × Nat)) : Array Nat := Id.run do
  let mut a := Array.replicate size base
  for _ in [0:128] do
    let mut changed := false
    for (i,j) in edges do
      let v := a[j]! + 1
      if a[i]! < v then
        a := a.set! i v
        changed := true
    if !changed then break
  return a

structure Certificate where
  seen : Array Bool
  moves : Array Nat
  heights : Array Nat

def candidate (_ : Unit) : Certificate :=
  let g := enumerate ()
  ⟨g.seen, levels capacity 1 g.rounds, levels (4*boards) 0 g.plies⟩

def value (c : Certificate) (s : State) := c.moves.getD (index s) 0
def height (c : Certificate) (x : Ply) := c.heights.getD (key x) 0
def marked (c : Certificate) (s : State) : Bool :=
  decide (index s < capacity) && decide (decode (index s) = s) && c.seen.getD (index s) false

def replyOK (c : Certificate) (s : State) (m : Move) (q : Pos) : Bool :=
  let child : State := ⟨q,m.next⟩
  marked c child && decide (value c child < value c s) &&
    decide (height c (white child) < height c (black m))

def validMove (c : Certificate) (s : State) (m : Move) : Bool :=
  legalWhiteMove s.pos m.pos && decide (height c (black m) < height c (white s)) &&
    (isMate m.pos || (!m.mustMate && !rookHangs m.pos && !(blackReplies m.pos).isEmpty)) &&
    (blackReplies m.pos).all (replyOK c s m)

def localOK (c : Certificate) (i : Nat) : Bool :=
  let s := decode i
  let ms := permitted s.pos s.mem
  !c.seen.getD i false ||
    (decide (0 < value c s) && !ms.isEmpty && ms.all (validMove c s))

def check (c : Certificate) : Bool :=
  allBelow (localOK c) capacity &&
  allBelow (fun i => let s := decode i
    !wtmLegal s.pos || (marked c s && decide (value c s ≤ 36))) boards

end Quarter
