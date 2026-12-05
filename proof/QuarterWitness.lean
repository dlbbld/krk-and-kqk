import QuarterFullTheorem

/-! The bound of 36 is reached (experiment, not project evidence): one
permitted game mating on White's 36th move, replayed by Lean's kernel.
The argument is that of `HalfWitness.lean`. -/
namespace Quarter

private def successors (x : Ply) : List Ply :=
  match x.side with
  | .white => (permitted x.pos x.mem).map black
  | .black => (blackReplies x.pos).map fun q => white ⟨q, x.mem⟩

private theorem actual_step (h : y ∈ successors x) : Step x y := by
  rcases x with ⟨p, t, m⟩
  cases t <;> simp only [successors, List.mem_map] at h
  · obtain ⟨move, hm, rfl⟩ := h
    exact .play ⟨p, m⟩ move hm
  · obtain ⟨q, hq, rfl⟩ := h
    exact .reply p m q hq

private def name (s : Nat) : String :=
  String.singleton (Char.ofNat (97 + fileOf s)) ++ toString (rankOf s + 1)

private def uci (x y : Ply) : String :=
  if x.side == .black then name x.pos.bk ++ name y.pos.bk
  else if x.pos.wk != y.pos.wk then name x.pos.wk ++ name y.pos.wk
  else name x.pos.r ++ name y.pos.r

private def replay (x : Ply) : List String → Bool
  | [] => x.side == .black && isMate x.pos
  | move :: rest => (successors x).any fun y => uci x y == move && replay y rest

private theorem prepend (s : Step x y) (p : Path n y z) : Path (n + 1) x z := by
  induction p with
  | nil => exact .snoc (.nil _) s
  | snoc _ step ih => exact .snoc (ih s) step

private theorem replay_sound (moves : List String) (x : Ply) (h : replay x moves = true) :
    ∃ z, Path moves.length x z ∧ z.side = .black ∧ isMate z.pos = true := by
  induction moves generalizing x with
  | nil =>
    simp only [replay, Bool.and_eq_true, beq_iff_eq] at h
    exact ⟨x, .nil _, h⟩
  | cons m rest ih =>
    simp only [replay, List.any_eq_true, Bool.and_eq_true] at h
    obtain ⟨y, hy, _, hr⟩ := h
    obtain ⟨z, path, hm⟩ := ih y hr
    exact ⟨z, prepend (actual_step hy) path, hm⟩

private def line : List String :=
  ["h8a8", "e3d2", "a8a1", "d2c3", "a1a2", "c3b3", "b1a1", "b3c4",
   "a2b2", "c4d4", "a1a2", "d4c3", "a2a3", "c3d3", "a3b3", "d3e4",
   "b2c2", "e4d3", "b3b2", "d3e4", "c2c3", "e4e5", "b2b3", "e5d4",
   "b3b4", "d4e4", "b4c4", "e4f5", "c3d3", "f5e4", "c4c3", "e4f5",
   "d3d4", "f5f6", "c3c4", "f6e5", "c4c5", "e5f5", "c5d5", "f5g6",
   "d4e4", "g6f5", "d5d4", "f5g6", "e4e5", "g6g7", "d4d5", "g7f6",
   "d5d6", "f6g6", "d6e6", "g6h7", "e5f5", "h7g6", "e6e5", "g6h7",
   "f5f6", "h7h8", "e5e6", "h8g7", "e6e7", "g7h8", "f6f7", "h8g8",
   "e7f6", "g8h8", "f6g6", "h8g8", "f7f6", "g8h8", "f6f8"]

/-- Kb1/Rh8 against Ke3 has a permitted game mating on White's 36th move. -/
theorem quarter_board_attains_36 :
    wtmLegal ⟨1, 20, 63⟩ = true ∧
    ∃ z, Path (2 * 36 - 1) (white ⟨⟨1, 20, 63⟩, .start⟩) z ∧
      z.side = .black ∧ isMate z.pos = true := by
  constructor
  · decide
  · have h := replay_sound line (white ⟨⟨1, 20, 63⟩, .start⟩) (by decide +kernel)
    have length : line.length = 2 * 36 - 1 := by decide
    rwa [length] at h

#print axioms quarter_board_attains_36

end Quarter
