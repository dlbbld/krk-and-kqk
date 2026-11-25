import KnightFollowHistory

namespace Kqk.KnightFollow

theorem history_certified : check (makeCert ()) = true := by native_decide

end Kqk.KnightFollow
