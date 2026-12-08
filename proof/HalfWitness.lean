import History

namespace HalfHistory

private def successors (x : Ply) : List Ply :=
  match x.turn with
  | .white => (permitted x.pos x.mode).map black
  | .black => (blackReplies x.pos).map fun q => white ⟨q, x.mode⟩

private theorem actual_step (h : y ∈ successors x) : Step x y := by
  rcases x with ⟨p,t,m⟩
  cases t <;> simp only [successors, List.mem_map] at h
  · obtain ⟨move, hm, rfl⟩ := h
    exact .play ⟨p,m⟩ move hm
  · obtain ⟨q, hq, rfl⟩ := h
    exact .reply p m q hq

private def name (s : Nat) : String :=
  String.singleton (Char.ofNat (97 + fileOf s)) ++ toString (rankOf s + 1)

private def uci (x y : Ply) : String :=
  if x.turn == .black then name x.pos.bk ++ name y.pos.bk
  else if x.pos.wk != y.pos.wk then name x.pos.wk ++ name y.pos.wk
  else name x.pos.r ++ name y.pos.r

private def replay (x : Ply) : List String → Bool
  | [] => x.turn == .black && isMate x.pos
  | move :: rest => (successors x).any fun y => uci x y == move && replay y rest

private theorem prepend (s : Step x y) (p : Path n y z) : Path (n+1) x z := by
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
  ["c6c8", "b3b4", "c8c2", "b4b3", "c2h2", "b3c3", "a1b1", "c3d3",
   "b1c1", "d3e3", "c1d1", "e3f3", "d1e1", "f3g4", "h2a2", "g4f3",
   "a2b2", "f3e4", "b2b3", "e4d4", "e1e2", "d4c5", "b3h3", "c5d4",
   "h3g3", "d4c4", "e2d2", "c4d5", "g3g4", "d5e5", "d2d3", "e5f6",
   "g4a4", "f6g5", "d3e3", "g5f5", "a4b4", "f5e6", "b4b5", "e6d6",
   "e3e4", "d6c7", "b5h5", "c7d6", "h5g5", "d6c6", "e4d4", "c6d7",
   "g5g6", "d7e7", "d4d5", "e7f8", "g6a6", "f8g7", "d5e5", "g7f7",
   "a6b6", "f7e8", "b6b7", "e8d8", "e5e6", "d8c8", "b7h7", "c8d8",
   "h7g7", "d8c8", "e6d6", "c8b8", "d6c6", "b8a8", "c6b6", "a8b8",
   "g7g8"]

/-- Ka1/Rc6 against Kb3 has a permitted game mating on White's 37th move. -/
theorem krk_half_attains_37 :
    wtmLegal ⟨0,17,42⟩ = true ∧
    ∃ z, Path (2*37-1) (white ⟨⟨0,17,42⟩, .start⟩) z ∧ z.turn = .black ∧ isMate z.pos = true := by
  constructor
  · decide
  · have h := replay_sound line (white ⟨⟨0,17,42⟩, .start⟩) (by decide +kernel)
    have length : line.length = 2*37-1 := by decide
    rwa [length] at h

#print axioms krk_half_attains_37
end HalfHistory
