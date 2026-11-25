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
  ["c1h1", "b3c2", "h1b1", "c2d2", "b1b8", "d2c3", "a1a2", "c3c4",
   "a2a3", "c4c5", "a3a4", "c5c6", "a4a5", "c6c7", "b8b1", "c7c6",
   "b1b2", "c6c5", "b2c2", "c5d4", "a5b5", "d4d3", "c2c8", "d3d2",
   "b5b4", "d2d3", "c8c7", "d3d2", "b4b3", "d2d3", "c7d7", "d3e4",
   "b3c4", "e4e5", "d7d1", "e5e6", "c4c5", "e6e5", "d1e1", "e5f4",
   "c5d5", "f4f3", "d5d4", "f3f2", "e1e8", "f2f3", "e8e7", "f3f2",
   "d4d3", "f2f3", "e7f7", "f3g4", "d3e4", "g4g5", "f7f1", "g5g6",
   "e4e5", "g6g5", "f1g1", "g5h4", "e5f5", "h4h3", "f5f4", "h3h2",
   "g1g8", "h2h1", "f4f3", "h1h2", "g8g7", "h2h1", "f3f2", "h1h2",
   "g7h7"]

/-- Ka1/Rc1 against Kb3 has a permitted game mating on White's 37th move. -/
theorem krk_half_attains_37 :
    wtmLegal ⟨0,17,2⟩ = true ∧
    ∃ z, Path (2*37-1) (white ⟨⟨0,17,2⟩, .start⟩) z ∧ z.turn = .black ∧ isMate z.pos = true := by
  constructor
  · decide
  · have h := replay_sound line (white ⟨⟨0,17,2⟩, .start⟩) (by decide +kernel)
    have length : line.length = 2*37-1 := by decide
    rwa [length] at h

#print axioms krk_half_attains_37
end HalfHistory
