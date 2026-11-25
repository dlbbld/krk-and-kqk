import KnightFollow
import Table

/-! The game between the Knight Follow method and Black (experiment, not
project evidence), and the argument that a table of move counts proves the
mating guarantee. The structure follows `Game.lean`. -/
namespace Kqk.KnightFollow

/-- A position with White to move, and what the player remembers. -/
structure St where
  pos : Pos
  mode : Mode
deriving DecidableEq

/-- `wins n s`: from `s`, White has a permitted move, and every permitted
move is a legal chess move that either mates at once or leaves Black unable
to capture the queen, not stalemated, and after each of Black's moves in a
state with `wins (n - 1)`. So every game played by the method from `s` ends
in checkmate within `n` White moves. -/
def wins : Nat → St → Bool
  | 0, _ => false
  | n + 1, s =>
    !(permitted s.pos s.mode).isEmpty &&
    (permitted s.pos s.mode).all fun m =>
      legalWhiteMove s.pos m.pos &&
      (isMate m.pos ||
        (!m.mustMate && !queenHangs m.pos && !(blackReplies m.pos).isEmpty &&
          (blackReplies m.pos).all fun q => wins n ⟨q, m.mode⟩))

/-! ### Numbering the states -/

def Mode.code : Mode → Nat
  | .start => 0 | .toTwo => 1 | .after12 => 2 | .one => 3
  | .toThree => 4 | .after22 => 5 | .three => 6 | .four => 7

def Mode.ofCode : Nat → Mode
  | 1 => .toTwo | 2 => .after12 | 3 => .one
  | 4 => .toThree | 5 => .after22 | 6 => .three | 7 => .four
  | _ => .start

/-- Number of state numbers: 8 memories for each placement. -/
def stateCount : Nat := 8 * boards

def enc (s : St) : Nat :=
  s.pos.wk + 64 * s.pos.bk + 4096 * s.pos.q + boards * s.mode.code

def dec (i : Nat) : St :=
  ⟨⟨i % 64, i / 64 % 64, i / 4096 % 64⟩, Mode.ofCode (i / boards)⟩

/-- The starting-board enumeration represents every in-bounds placement. -/
theorem start_index (wk bk q : Nat) (hw : wk < 64) (hb : bk < 64) (hq : q < 64) :
    ∃ i, i < boards ∧ dec i = ⟨⟨wk, bk, q⟩, .start⟩ := by
  let i := wk + 64 * bk + 4096 * q
  have hi : i < boards := by dsimp [i, boards]; omega
  have h₁ : i % 64 = wk := by dsimp [i]; omega
  have h₂ : i / 64 % 64 = bk := by dsimp [i]; omega
  have h₃ : i / 4096 % 64 = q := by dsimp [i]; omega
  exact ⟨i, hi, by simp only [dec, h₁, h₂, h₃, Nat.div_eq_of_lt hi, Mode.ofCode]⟩

/-! ### The local condition on a table of move counts -/

def replyOK (rk : Nat → Nat) (i : Nat) (mode : Mode) (q : Pos) : Bool :=
  decide (enc ⟨q, mode⟩ < stateCount) && decide (dec (enc ⟨q, mode⟩) = ⟨q, mode⟩) &&
  decide (rk (enc ⟨q, mode⟩) < rk i)

def moveOK (rk : Nat → Nat) (i : Nat) (s : St) (m : Mv) : Bool :=
  legalWhiteMove s.pos m.pos &&
  (isMate m.pos ||
    (!m.mustMate && !queenHangs m.pos && !(blackReplies m.pos).isEmpty &&
      (blackReplies m.pos).all (replyOK rk i m.mode)))

def localOK (rk : Nat → Nat) (i : Nat) : Bool :=
  decide (0 < rk i) && !(permitted (dec i).pos (dec i).mode).isEmpty &&
  (permitted (dec i).pos (dec i).mode).all (moveOK rk i (dec i))

/-- If the local condition holds for every state with count at most `B`,
each such state is mated within its count. -/
theorem sound (rk : Nat → Nat) (B : Nat)
    (h : ∀ i, i < stateCount → rk i ≤ B → localOK rk i = true) :
    ∀ n i, i < stateCount → rk i ≤ n → n ≤ B → wins n (dec i) = true := by
  intro n
  induction n with
  | zero =>
    intro i hi hr hB
    have hl := h i hi (by omega)
    simp only [localOK, Bool.and_eq_true, decide_eq_true_eq] at hl
    omega
  | succ n ih =>
    intro i hi hr hB
    have hl := h i hi (by omega)
    simp only [localOK, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at hl
    obtain ⟨⟨hpos, hne⟩, hall⟩ := hl
    simp only [wins, Bool.and_eq_true, List.all_eq_true]
    refine ⟨hne, ?_⟩
    intro m hm
    have hmv := hall m hm
    simp only [moveOK, Bool.and_eq_true, Bool.or_eq_true, List.all_eq_true] at hmv
    obtain ⟨hleg, hrest⟩ := hmv
    refine ⟨hleg, ?_⟩
    rw [Bool.or_eq_true]
    cases hrest with
    | inl hmate => exact Or.inl hmate
    | inr hc =>
      obtain ⟨hpre, hreps⟩ := hc
      refine Or.inr ?_
      simp only [Bool.and_eq_true, List.all_eq_true]
      refine ⟨hpre, ?_⟩
      intro q hq
      have hq' := hreps q hq
      simp only [replyOK, Bool.and_eq_true, decide_eq_true_eq] at hq'
      obtain ⟨⟨hj, hdec⟩, hlt⟩ := hq'
      have hw := ih _ hj (by omega) (by omega)
      rw [hdec] at hw
      exact hw

/-! ### Computing the table and checking it

How the table is computed needs no trust: only `certified` enters the proof. -/

def moveValue (t : Array Nat) (s : St) (m : Mv) : Nat :=
  if !legalWhiteMove s.pos m.pos then dead
  else if isMate m.pos then 0
  else if m.mustMate || queenHangs m.pos then dead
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

/-- The check that enters the proof, for the bound `b`: the local condition
for every state counted within the bound, and every legal start counted
within the bound. -/
def certified (b : Nat) (t : Array Nat) : Bool :=
  allBelow (fun i => decide (b < rkOf t i) || localOK (rkOf t) i) stateCount &&
  allBelow (fun p => !wtmLegal (dec p).pos || decide (rkOf t p ≤ b)) boards

end Kqk.KnightFollow
