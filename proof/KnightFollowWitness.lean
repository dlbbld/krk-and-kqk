import KnightFollowHistory

/-! The bound of 31 is reached (experiment, not project evidence): one
permitted game mating on White's 31st move, replayed by Lean's kernel.
The argument is that of `HalfWitness.lean`. -/
namespace Kqk.KnightFollow

private def successors (x : Ply) : List Ply :=
  match x.turn with
  | .white => (permitted x.pos x.mode).map black
  | .black => (blackReplies x.pos).map fun q => white ⟨q, x.mode⟩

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
  if x.turn == .black then name x.pos.bk ++ name y.pos.bk
  else if x.pos.wk != y.pos.wk then name x.pos.wk ++ name y.pos.wk
  else name x.pos.q ++ name y.pos.q

private def replay (x : Ply) : List String → Bool
  | [] => x.turn == .black && isMate x.pos
  | move :: rest => (successors x).any fun y => uci x y == move && replay y rest

private theorem prepend (s : Step x y) (p : Path n y z) : Path (n + 1) x z := by
  induction p with
  | nil => exact .snoc (.nil _) s
  | snoc _ step ih => exact .snoc (ih s) step

private theorem replay_sound (moves : List String) (x : Ply) (h : replay x moves = true) :
    ∃ z, Path moves.length x z ∧ z.turn = .black ∧ isMate z.pos = true := by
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
  ["a1a8", "d2d3", "a8g2", "d3e3", "b1a1", "e3f4", "g2h3", "f4e5",
   "h3f3", "e5d4", "f3e2", "d4c3", "a1b1", "c3d4", "e2f3", "d4e5",
   "f3g4", "e5f6", "g4h5", "f6e7", "h5f5", "e7d6", "f5e4", "d6c5",
   "e4d3", "c5b4", "d3c2", "b4a3", "b1a1", "a3b4", "c2d3", "b4c5",
   "d3e4", "c5d6", "e4f5", "d6e7", "f5g6", "e7d8", "g6e6", "d8c7",
   "e6d5", "c7b6", "d5c4", "b6a5", "c4b3", "a5a6", "b3b4", "a6a7",
   "b4b5", "a7a8", "a1b2", "a8a7", "b2c3", "a7a8", "c3c4", "a8a7",
   "c4c5", "a7a8", "c5c6", "a8a7", "b5b7"]

/-- Kb1/Qa1 against Kd2 has a permitted game mating on White's 31st move. -/
theorem knight_follow_attains_31 :
    wtmLegal ⟨1, 11, 0⟩ = true ∧
    ∃ z, Path (2 * 31 - 1) (white ⟨⟨1, 11, 0⟩, .start⟩) z ∧
      z.turn = .black ∧ isMate z.pos = true := by
  constructor
  · decide
  · have h := replay_sound line (white ⟨⟨1, 11, 0⟩, .start⟩) (by decide +kernel)
    have length : line.length = 2 * 31 - 1 := by decide
    rwa [length] at h

#print axioms knight_follow_attains_31

end Kqk.KnightFollow
