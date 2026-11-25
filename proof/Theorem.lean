import Table

/-! The mating guarantee of the KRK half-board method (experiment, not
project evidence). `native_decide` runs the check as compiled code, so this
proof trusts Lean's compiler in addition to its kernel. -/

/-- The theorem below covers 175,168 positions: the placements that
`wtmLegal` accepts. Each placement of three pieces on 64 squares has one
number below `boards`. -/
theorem legal_start_count :
    countBelow (fun p => wtmLegal (dec p).pos) boards = 175168 := by native_decide

theorem table_certified : certified (computeTable ()) = true := by native_decide

/-- From every legal position with White to move, every game played by the
method ends in checkmate within 37 White moves. -/
theorem krk_half_board_mates (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64)
    (hl : wtmLegal ⟨wk, bk, r⟩ = true) :
    wins 37 ⟨⟨wk, bk, r⟩, .start⟩ = true := by
  have hc := table_certified
  simp only [certified, Bool.and_eq_true] at hc
  obtain ⟨hloc, hstart⟩ := hc
  have hp : wk + 64 * bk + 4096 * r < boards := by simp only [boards]; omega
  have hd : dec (wk + 64 * bk + 4096 * r) = ⟨⟨wk, bk, r⟩, .start⟩ := by
    have h1 : (wk + 64 * bk + 4096 * r) % 64 = wk := by omega
    have h2 : (wk + 64 * bk + 4096 * r) / 64 % 64 = bk := by omega
    have h3 : (wk + 64 * bk + 4096 * r) / 4096 % 64 = r := by omega
    have h4 : (wk + 64 * bk + 4096 * r) / boards = 0 := by simp only [boards]; omega
    simp only [dec, h1, h2, h3, h4, Mode.ofCode]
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
  have hw37 := hsound bound _ (by simp only [stateCount]; omega) hs (Nat.le_refl _)
  rw [hd] at hw37
  exact hw37

#print axioms krk_half_board_mates
