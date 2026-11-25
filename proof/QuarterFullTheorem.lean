import QuarterCertificate

namespace Quarter

inductive Step : Ply → Ply → Prop
  | play (s : State) (m : Move) (hm : m ∈ permitted s.pos s.mem) : Step (white s) (black m)
  | reply (p : Pos) (mem : Memory) (q : Pos) (hq : q ∈ blackReplies p) :
      Step ⟨p,.black,mem⟩ (white ⟨q,mem⟩)

inductive Path : Nat → Ply → Ply → Prop
  | nil (x : Ply) : Path 0 x x
  | snoc (path : Path n x y) (step : Step y z) : Path (n+1) x z

private abbrev cert := candidate ()

private theorem initial (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64)
    (hl : wtmLegal ⟨wk,bk,r⟩ = true) :
    marked cert ⟨⟨wk,bk,r⟩,.start⟩ = true ∧ value cert ⟨⟨wk,bk,r⟩,.start⟩ ≤ 36 := by
  obtain ⟨i, hi, hd⟩ := initial_index wk bk r hw hb hr
  have h := certified
  simp only [check, Bool.and_eq_true] at h
  have root := allBelow_spec _ _ h.2 i hi
  simpa only [hd, hl, Bool.not_true, Bool.false_or, Bool.and_eq_true, decide_eq_true_eq] using root

private theorem checked_state {s : State} (hs : marked cert s = true) :
    0 < value cert s ∧ (permitted s.pos s.mem).isEmpty = false ∧
      ∀ m ∈ permitted s.pos s.mem, validMove cert s m = true := by
  simp only [marked, Bool.and_eq_true, decide_eq_true_eq] at hs
  obtain ⟨⟨hi, hd⟩, seen⟩ := hs
  have h := certified
  simp only [check, Bool.and_eq_true] at h
  have loc := allBelow_spec _ _ h.1 (index s) hi
  simp only [localOK, seen, Bool.not_true, Bool.false_or, hd, Bool.and_eq_true,
    Bool.not_eq_true', decide_eq_true_eq, List.all_eq_true] at loc
  exact ⟨loc.1.1, loc.1.2, loc.2⟩

/-- Every branch must have a White move, and every such move must mate
or safely admit at least one reply with every reply winning within the
remaining allowance. -/
def wins : Nat → State → Bool
  | 0, _ => false
  | n+1, s =>
    !(permitted s.pos s.mem).isEmpty && (permitted s.pos s.mem).all fun m =>
      legalWhiteMove s.pos m.pos && (isMate m.pos ||
        (!m.mustMate && !rookHangs m.pos && !(blackReplies m.pos).isEmpty &&
          (blackReplies m.pos).all fun q => wins n ⟨q,m.next⟩))

private theorem winning (n : Nat) (s : State) (hs : marked cert s = true)
    (hv : value cert s ≤ n) : wins n s = true := by
  induction n generalizing s with
  | zero =>
    have hp := (checked_state hs).1
    omega
  | succ n ih =>
    obtain ⟨_, hne, hm⟩ := checked_state hs
    simp only [wins, hne, Bool.not_false, Bool.true_and, List.all_eq_true]
    intro m hmem
    have valid := hm m hmem
    simp only [validMove, Bool.and_eq_true, Bool.or_eq_true, List.all_eq_true] at valid
    simp only [Bool.and_eq_true, Bool.or_eq_true]
    refine ⟨valid.1.1.1, ?_⟩
    rcases valid.1.2 with mate | cont
    · exact Or.inl mate
    · refine Or.inr ⟨cont, ?_⟩
      simp only [List.all_eq_true]
      intro q hq
      have child := valid.2 q hq
      simp only [replyOK, Bool.and_eq_true, decide_eq_true_eq] at child
      exact ih _ child.1.1 (by omega)

theorem quarter_board_mates (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64)
    (hl : wtmLegal ⟨wk,bk,r⟩ = true) : wins 36 ⟨⟨wk,bk,r⟩,.start⟩ = true := by
  obtain ⟨hs,hv⟩ := initial wk bk r hw hb hr hl
  exact winning _ _ hs hv

private def Good (x : Ply) : Prop :=
  match x.side with
  | .white => marked cert ⟨x.pos,x.mem⟩ = true
  | .black => ∀ q ∈ blackReplies x.pos, marked cert ⟨q,x.mem⟩ = true ∧
      height cert (white ⟨q,x.mem⟩) < height cert x

private theorem advance (h : Step x y) (hx : Good x) : Good y ∧ height cert y < height cert x := by
  cases h with
  | play s m hm =>
    have v := (checked_state (s := s) hx).2.2 m hm
    simp only [validMove, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at v
    refine ⟨?_, v.1.1.2⟩
    intro q hq
    have hr := v.2 q hq
    simp only [replyOK, Bool.and_eq_true, decide_eq_true_eq] at hr
    exact ⟨hr.1.1, hr.2⟩
  | reply p mem q hq => exact hx q hq

private theorem descend (h : Path n x y) (hx : Good x) :
    Good y ∧ height cert y + n ≤ height cert x := by
  induction h with
  | nil => exact ⟨hx, by omega⟩
  | snoc _ step ih =>
    obtain ⟨hy,hle⟩ := ih hx
    obtain ⟨hz,hlt⟩ := advance step hy
    exact ⟨hz, by omega⟩

/-- Repetition compares the pieces and player to move. Memory is excluded.
Three visits on one path would repeat a Boolean tag and hence a height. -/
theorem quarter_board_no_threefold (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64)
    (hl : wtmLegal ⟨wk,bk,r⟩ = true)
    (first : Path t (white ⟨⟨wk,bk,r⟩,.start⟩) a)
    (second : Path (u+1) a b) (third : Path (v+1) b c) :
    ¬ (board a = board b ∧ board b = board c) := by
  intro ⟨hab,hbc⟩
  have ha := (descend first (initial wk bk r hw hb hr hl).1).1
  obtain ⟨hb',dab⟩ := descend second ha
  obtain ⟨_,dbc⟩ := descend third hb'
  have diff (x y : Ply) (he : board x = board y) (lt : height cert y < height cert x) :
      tag x.mem ≠ tag y.mem := by
    intro eq
    have e : height cert x = height cert y := by simp only [height, key, he, eq]
    omega
  have ab := diff a b hab (by omega)
  have bc := diff b c hbc (by omega)
  have ac := diff a c (hab.trans hbc) (by omega)
  have two : ∀ x y z : Bool, x = y ∨ y = z ∨ x = z := by decide
  rcases two (tag a.mem) (tag b.mem) (tag c.mem) with eq | eq | eq
  · exact ab eq
  · exact bc eq
  · exact ac eq

#print axioms quarter_board_mates
#print axioms quarter_board_no_threefold
end Quarter
