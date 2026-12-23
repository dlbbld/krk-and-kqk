import Chess

/-! Board geometry, placement numbering and finite table checks.
No playing rules, phase memory or method-specific bounds belong here. -/

def tsq (s : Nat) : Nat := sq (rankOf s) (fileOf s)

def corner (s : Nat) : Bool :=
  (fileOf s == 0 || fileOf s == 7) && (rankOf s == 0 || rankOf s == 7)

/-- The kings share a file with one square between them. -/
def oppositionOnFile (p : Pos) : Bool :=
  fileOf p.wk == fileOf p.bk && dist (rankOf p.wk) (rankOf p.bk) == 2

def oppositionOnRank (p : Pos) : Bool :=
  rankOf p.wk == rankOf p.bk && dist (fileOf p.wk) (fileOf p.bk) == 2

def opposition (p : Pos) : Bool := oppositionOnFile p || oppositionOnRank p

/-- Keep the elements of `l` with the smallest value of `f`. -/
def smallest (f : Nat → Nat) (l : List Nat) : List Nat :=
  l.filter fun x => l.all fun y => f x ≤ f y

/-- Number of placements of three pieces on 64 squares. -/
def boards : Nat := 262144

def decodePlacement (i : Nat) : Pos :=
  ⟨i % 64, i / 64 % 64, i / 4096 % 64⟩

/-- The starting-board enumeration represents every in-bounds placement. -/
theorem placement_index (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64) :
    ∃ i, i < boards ∧ decodePlacement i = ⟨wk,bk,r⟩ := by
  let i := wk + 64*bk + 4096*r
  have hi : i < boards := by dsimp [i, boards]; omega
  have h₁ : i % 64 = wk := by dsimp [i]; omega
  have h₂ : i / 64 % 64 = bk := by dsimp [i]; omega
  have h₃ : i / 4096 % 64 = r := by dsimp [i]; omega
  exact ⟨i, hi, by simp only [decodePlacement, h₁, h₂, h₃]⟩

def unknown : Nat := 254
def dead : Nat := 255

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
