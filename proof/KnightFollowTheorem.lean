import KnightFollowGame

/-! The mating guarantee of the KQK Knight Follow method (experiment, not
project evidence). `native_decide` runs the check as compiled code, so this
proof trusts Lean's compiler in addition to its kernel. -/
namespace Kqk.KnightFollow

/-- The theorem below covers 144,508 positions: the placements that
`wtmLegal` accepts. -/
theorem legal_start_count :
    countBelow (fun p => wtmLegal (dec p).pos) boards = 144508 := by native_decide

/-- The bound on White's moves. -/
def bound : Nat := 31

theorem table_certified : certified bound (computeTable ()) = true := by native_decide

/-- From every legal position with White to move, every game played by the
method ends in checkmate within 31 White moves. -/
theorem knight_follow_mates (wk bk q : Nat) (hw : wk < 64) (hb : bk < 64) (hq : q < 64)
    (hl : wtmLegal ⟨wk, bk, q⟩ = true) :
    wins 31 ⟨⟨wk, bk, q⟩, .start⟩ = true := by
  have hc := table_certified
  simp only [certified, Bool.and_eq_true] at hc
  obtain ⟨hloc, hstart⟩ := hc
  obtain ⟨i, hp, hd⟩ := start_index wk bk q hw hb hq
  have hs := allBelow_spec _ _ hstart _ hp
  rw [hd] at hs
  simp only [hl, Bool.not_true, Bool.false_or, decide_eq_true_eq] at hs
  have hsound := sound (rkOf (computeTable ())) bound (by
    intro i hi hle
    have := allBelow_spec _ _ hloc i hi
    simp only [Bool.or_eq_true, decide_eq_true_eq] at this
    cases this with
    | inl hgt => omega
    | inr hok => exact hok)
  have h31 := hsound bound _ (by simp only [stateCount, boards] at *; omega) hs (Nat.le_refl _)
  rw [hd] at h31
  exact h31

#print axioms knight_follow_mates

end Kqk.KnightFollow
