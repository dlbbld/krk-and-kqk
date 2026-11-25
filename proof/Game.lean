import Method

/-! The game between the method and Black (experiment, not project evidence),
and the argument that a table of move counts proves the mating guarantee. -/

/-- A position with White to move, and what the player remembers. -/
structure St where
  pos : Pos
  mode : Mode
deriving DecidableEq

/-- `wins n s`: from `s`, White has a permitted move, and every permitted
move is a legal chess move that either mates at once or leaves Black unable
to capture the rook, not stalemated, and after each of Black's moves in a
state with `wins (n - 1)`. So every game played by the method from `s` ends
in checkmate within `n` White moves. -/
def wins : Nat → St → Bool
  | 0, _ => false
  | n + 1, s =>
    !(permitted s.pos s.mode).isEmpty &&
    (permitted s.pos s.mode).all fun m =>
      legalWhiteMove s.pos m.pos &&
      (isMate m.pos ||
        (!m.mustMate && !rookHangs m.pos && !(blackReplies m.pos).isEmpty &&
          (blackReplies m.pos).all fun q => wins n ⟨q, m.mode⟩))

/-! ### Numbering the states -/

def Mode.code : Mode → Nat
  | .start => 0 | .zeroA2 => 1 | .zeroA3 => 2 | .zeroB2 => 3 | .zeroB3 => 4
  | .one => 5 | .select => 6 | .rank => 7 | .file => 8
  | .rankPending => 9 | .filePending => 10 | .rankMate => 11 | .fileMate => 12

def Mode.ofCode : Nat → Mode
  | 1 => .zeroA2 | 2 => .zeroA3 | 3 => .zeroB2 | 4 => .zeroB3
  | 5 => .one | 6 => .select | 7 => .rank | 8 => .file
  | 9 => .rankPending | 10 => .filePending | 11 => .rankMate | 12 => .fileMate
  | _ => .start

/-- Number of placements of three pieces on 64 squares. -/
def boards : Nat := 262144

/-- Number of state numbers: 13 memories for each placement. -/
def stateCount : Nat := 13 * boards

def enc (s : St) : Nat :=
  s.pos.wk + 64 * s.pos.bk + 4096 * s.pos.r + boards * s.mode.code

def dec (i : Nat) : St :=
  ⟨⟨i % 64, i / 64 % 64, i / 4096 % 64⟩, Mode.ofCode (i / boards)⟩

/-- The starting-board enumeration represents every in-bounds placement. -/
theorem start_index (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64) :
    ∃ i, i < boards ∧ dec i = ⟨⟨wk,bk,r⟩, .start⟩ := by
  let i := wk + 64*bk + 4096*r
  have hi : i < boards := by dsimp [i, boards]; omega
  have h₁ : i % 64 = wk := by dsimp [i]; omega
  have h₂ : i / 64 % 64 = bk := by dsimp [i]; omega
  have h₃ : i / 4096 % 64 = r := by dsimp [i]; omega
  exact ⟨i, hi, by simp only [dec, h₁, h₂, h₃, Nat.div_eq_of_lt hi, Mode.ofCode]⟩

/-! ### The local condition on a table of move counts

`rk i` is the claimed number of White moves within which state `i` is mated.
The condition for one state: the count is positive, and each permitted move
mates or leads, after each Black reply, to a numbered state with a smaller
count. -/

def replyOK (rk : Nat → Nat) (i : Nat) (mode : Mode) (q : Pos) : Bool :=
  decide (enc ⟨q, mode⟩ < stateCount) && decide (dec (enc ⟨q, mode⟩) = ⟨q, mode⟩) &&
  decide (rk (enc ⟨q, mode⟩) < rk i)

def moveOK (rk : Nat → Nat) (i : Nat) (s : St) (m : Mv) : Bool :=
  legalWhiteMove s.pos m.pos &&
  (isMate m.pos ||
    (!m.mustMate && !rookHangs m.pos && !(blackReplies m.pos).isEmpty &&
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
