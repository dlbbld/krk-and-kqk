import QuarterFinish
import Shared

namespace Quarter

private def entryCheck (i : Nat) : Bool :=
  let p := decodePlacement i
  !wtmLegal p || corners.all fun c => axes.all fun ax => !target p c ax || finishes p c ax

private theorem entries_checked : allBelow entryCheck boards = true := by native_decide

/-- Every legal White-to-move target cage finishes in at most two White moves,
for either cage direction, including every legal Black reply to the wait. -/
theorem phase_five_mates (wk bk r : Nat) (hw : wk < 64) (hb : bk < 64) (hr : r < 64)
    (hl : wtmLegal ⟨wk,bk,r⟩ = true) (c : Corner) (ax : Axis)
    (ht : target ⟨wk,bk,r⟩ c ax = true) : finishes ⟨wk,bk,r⟩ c ax = true := by
  obtain ⟨i, hi, hd⟩ := placement_index wk bk r hw hb hr
  have hall := allBelow_spec _ _ entries_checked i hi
  simp only [entryCheck, hd, hl, Bool.not_true, Bool.false_or, List.all_eq_true] at hall
  have hc : c ∈ corners := by cases c <;> decide
  have ha : ax ∈ axes := by cases ax <;> decide
  simpa only [ht, Bool.not_true, Bool.false_or] using hall c hc ax ha

theorem target_start_count :
    countBelow (fun i => let p := decodePlacement i
      wtmLegal p && corners.any fun c => axes.any (target p c)) boards = 16 := by native_decide

#print axioms phase_five_mates
end Quarter
