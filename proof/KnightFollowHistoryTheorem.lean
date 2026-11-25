import KnightFollowHistoryCertificate

/-! No Knight Follow game reaches the same position three times (experiment,
not project evidence). The argument is that of `HistoryTheorem.lean`. -/
namespace Kqk.KnightFollow

private def Good (c : Cert) (x : Ply) : Prop :=
  match x.turn with
  | .white => marked c ⟨x.pos, x.mode⟩ = true
  | .black => repliesOK c x.pos x.mode = true

private theorem step_good (c : Cert) (hc : check c = true) (h : Step x y)
    (hx : Good c x) : Good c y ∧ drops c x y = true := by
  cases h with
  | play s m hm =>
    change marked c s = true at hx
    simp only [marked, Bool.and_eq_true, decide_eq_true_eq] at hx
    obtain ⟨⟨hi, hdec⟩, hseen⟩ := hx
    simp only [check, Bool.and_eq_true] at hc
    have valid := allBelow_spec _ _ hc.1 (enc s) hi
    simp only [localCheck, hseen, Bool.not_true, Bool.false_or, hdec, List.all_eq_true] at valid
    have pair := valid m hm
    simp only [Bool.and_eq_true] at pair
    exact ⟨pair.2, pair.1⟩
  | reply p mode q hq =>
    change repliesOK c p mode = true at hx
    simp only [repliesOK, List.all_eq_true, Bool.and_eq_true] at hx
    exact hx q hq

private theorem path_good (c : Cert) (hc : check c = true) (h : Path n x y)
    (hx : Good c x) :
    Good c y ∧ (stage x.mode = 0 ∨ stage x.mode = stage y.mode) ∧
      height c y + n ≤ height c x := by
  induction h with
  | nil => exact ⟨hx, Or.inr rfl, by omega⟩
  | snoc path step ih =>
    obtain ⟨hy, hphase, hlen⟩ := ih hx
    obtain ⟨hz, hd⟩ := step_good c hc step hy
    simp only [drops, Bool.and_eq_true, decide_eq_true_eq, Bool.or_eq_true, beq_iff_eq] at hd
    exact ⟨hz, by rcases hphase with h | h <;> rcases hd.2 with k | k <;> simp_all, by omega⟩

private theorem start_good (wk bk q : Nat) (hw : wk < 64) (hb : bk < 64) (hq : q < 64)
    (hl : wtmLegal ⟨wk, bk, q⟩ = true) :
    Good (makeCert ()) (white ⟨⟨wk, bk, q⟩, .start⟩) := by
  obtain ⟨i, hi, hd⟩ := start_index wk bk q hw hb hq
  have hc := history_certified
  simp only [check, Bool.and_eq_true] at hc
  have h := allBelow_spec _ _ hc.2 i hi
  change marked (makeCert ()) ⟨⟨wk, bk, q⟩, .start⟩ = true
  simpa only [hd, hl, Bool.not_true, Bool.false_or] using h

/-- On a single permitted game from a legal start, three ordered visits
cannot all have the same pieces and side to move. The prefix may be empty.
The two positive-length paths force distinct visits. -/
theorem knight_follow_no_threefold (wk bk q : Nat) (hw : wk < 64) (hb : bk < 64) (hq : q < 64)
    (hl : wtmLegal ⟨wk, bk, q⟩ = true)
    (first : Path t (white ⟨⟨wk, bk, q⟩, .start⟩) a)
    (second : Path (u + 1) a b) (third : Path (v + 1) b c) :
    ¬ (board a = board b ∧ board b = board c) := by
  intro ⟨hab, hbc⟩
  let cert := makeCert ()
  have ha := (path_good cert history_certified first (start_good wk bk q hw hb hq hl)).1
  obtain ⟨hb', sab, dab⟩ := path_good cert history_certified second ha
  obtain ⟨_, sbc, dbc⟩ := path_good cert history_certified third hb'
  have distinctAB : stage a.mode ≠ stage b.mode := by
    intro hs
    have e : height cert a = height cert b := by simp only [height, vertex, hab, hs]
    omega
  have distinctBC : stage b.mode ≠ stage c.mode := by
    intro hs
    have e : height cert b = height cert c := by simp only [height, vertex, hbc, hs]
    omega
  exact distinctAB ((sab.resolve_right distinctAB).trans (sbc.resolve_right distinctBC).symm)

#print axioms knight_follow_no_threefold

end Kqk.KnightFollow
