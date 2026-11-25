import History

namespace HalfHistory

theorem history_certified : check (makeCert ()) = true := by native_decide

end HalfHistory
