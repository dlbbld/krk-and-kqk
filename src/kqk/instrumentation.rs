//! Rule observations, counters and controls for KQK diagnostic commands.
//! Controls default to the current method's settings.

pub static QUEEN_SAFETY_ON: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(true);

pub static N_KD_PREF_CHANGED_PICK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_IN_CAGE_EXCLUDED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static L_ESTABLISH_MULTI: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(true);

pub mod rule {
    use std::cell::RefCell;
    thread_local! {
        pub static LAST: RefCell<&'static str> = RefCell::new("(no rule)");
    }
}

pub fn rule_clear() {
    rule::LAST.with(|r| *r.borrow_mut() = "(no rule)");
}

/// Last instruction selected on this thread; clear before a new rule probe.
pub fn rule_last() -> &'static str {
    rule::LAST.with(|r| *r.borrow())
}

pub fn rule_set(name: &'static str) {
    rule::LAST.with(|r| *r.borrow_mut() = name);
}

pub static EDGE_CROSS_NEEDS_L: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(true);

pub static KING_CAGE_BAN: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(true);

pub static N_KING_INSIDE_BANNED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_KING_INSIDE_FALLBACK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_MATE1: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static L_CAGE_LOCK: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(true);

pub static N_L_LOCK_REMOVED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_INVALID_CAGE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static N_CORNER_CONFINE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_CAGE_KD: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static N_CAGE_PLAIN: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static N_QUEEN_KNIGHT_REPOSITION: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_KING_MANHATTAN: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_KING_KNIGHT_FALLBACK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_SIDE_SETUP: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static N_WAITING_MOVE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static N_KING_CHEBYSHEV_NO_QUEEN: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_KING_APPROACH_KD_FROM_QUEEN: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_OPPOSITION_CHECK: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static N_CORNER_BAND_MARCH: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
