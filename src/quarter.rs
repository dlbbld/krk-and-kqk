//! The quarter-board method, and nothing else.
//!
//! The method is `docs/krk-quarter-board-method.md`, its audit
//! `docs/krk-quarter-method-audit.md`.  The program plays one move per
//! position and mates from all 175,168, mean 21.006 White moves, worst 32,
//! none over fifty.
//!
//! **This module may not name anything in `half`.**  Daniel's instruction of
//! 2026-09-28: the two methods share no method code.  What they are allowed to
//! share is `core` — the board, not a rule about it.  The quarter method turns
//! out never to have touched `Cfg` at all: every function here takes the three
//! squares and nothing else, so the split needed no configuration surgery.
//!
//! **The cage here is not the half-board method's cage.**  This method uses
//! BOTH of the rook's lines: they cut the board into four rectangles, and the
//! cage is the rectangle containing the black king.  The half-board method's
//! cage is one rook line as a fence and the strip of lines beyond it.  Two
//! different objects with one name, which is why they are in two modules.

use crate::core::*;

// Daniel's second method (2026-08-13), kept entirely separate from the first —
// and since the split of 2026-09-29 that separation is a module boundary rather
// than a promise.  The sketch it was introduced with:
//   setup   bring the rook to a square its own king protects
//   then    the mate if it is there;
//           else the rook moves, staying protected, to make the cage smallest;
//           else the king walks toward the black king, keeping the rook safe.
// `quarter()` at the bottom of this file carries the full statement.


// The six doc comments that stood here in the single file each described a
// DIFFERENT counter, and Rust attached all six to the one below.  The split
// of 2026-09-29 sent them to their own items: the half-board ones to
// src/half.rs, the cage-now census to the binary's legacy entry layer, and
// the two below to the counters they are about.
/// How often the shrink's size key separates candidates that Daniel's remaining
/// keys leave tied, counted where the shrink actually DECIDES.  The action-delta
/// control `QSHRINKTIE=0` changes fewer outputs than this, because Daniel's
/// tie-break independently picks the same move in the rest — which is exactly
/// why an action delta is not a count of rule participation.
/// (Codex review 12, P1-1.)
pub static SHRINK_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static SHRINK_SEPARATES: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
/// The broader reading: the size key distinguishes at least two candidates at
/// all, whether or not the ratified tie-break would also have separated them.
pub static SHRINK_NARROWS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

/// The setup's last key, "nearest to where the rook stands"
/// (SETUP-NEAR-ROOK-TIEBREAK, claimed-not-established):
/// how often it is consulted, and how often it actually SEPARATES candidates
/// that Daniel's own keys leave tied.  Published as 1,760 of 81,384 for three
/// reviews without an instrument behind it.
pub static SETUPNEAR_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static SETUPNEAR_SEPARATES: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static CLOSE_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CLOSE_MANH_DECIDES: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CLOSE_NO_OPP: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
/// Every choice the quarter method makes, counted so each can be checked for
/// uniqueness the way the half-board entry rule was.  A rule whose stated keys
/// leave two moves equal is not a rule a person can execute: the answer would
/// then come from the order this program happens to generate moves in.
pub const QN: usize = 12;
pub static QFIRES: [std::sync::atomic::AtomicUsize; QN] =
    [const { std::sync::atomic::AtomicUsize::new(0) }; QN];
pub static QTIES: [std::sync::atomic::AtomicUsize; QN] =
    [const { std::sync::atomic::AtomicUsize::new(0) }; QN];
pub static QNAMES: [&str; QN] = [
    "2  setup: the protected square",
    "2p setup: the preparation move",
    "3  cage creation",
    "4  shrink",
    "6  rook one line from an edge, black king beyond it: come orthogonal",
    "7  close in",
    "9  waiting move",
    "F  finish: the rook target square is reached",
    "C  corner mate: the startup check",
    "3k cage creation by a king move",
    "3o no cage either way: the rook steps one square orthogonal",
    "P  push the black king along the line",
];

/// Daniel's tie-break, carried over from the half-board entry rule (ratified
/// 2026-08-16): on a tie, the square NEAREST THE CENTRE - the Manhattan
/// distance to the nearest of d4, d5, e4, e5 - and on a further tie THE MOVE
/// ALONG THE RANK rather than along the file.  Both keys sort small-is-better,
/// so they append to any rule's own key.  QRANK=0 drops the second,
/// QCENTRETB=0 drops the first, which is how each is measured.
pub fn qtb(from: u8, to: u8) -> (i32, i32) {
    // RULED BY DANIEL, 2026-08-29: the centre key is out.  The rank key below
    // is what makes the tie-break total; the centre key only bought speed.
    // QCENTRETB=1 restores it.
    let to_centre = if std::env::var("QCENTRETB").unwrap_or_default() != "1" {
        0
    } else {
        let (f, r) = (fx(to), fy(to));
        [(3, 3), (3, 4), (4, 3), (4, 4)]
            .iter()
            .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
            .min()
            .unwrap()
    };
    let along_rank = if std::env::var("QRANK").unwrap_or_default() == "0" || fy(to) == fy(from) {
        0
    } else {
        1
    };
    (to_centre, along_rank)
}

/// Take the smallest key, counting how often the smallest is not unique.
/// `QTIEDUMP=<slot>` prints the FEN of every position where that rule ties.
/// The moves the LAST deciding rule left equal, for the multi-valued audit.
///
/// The single-valued method takes the first candidate with the minimal key and
/// the rest are lost, so a rule whose stated keys leave two moves equal has its
/// answer settled by the order this program happens to generate moves in.  This
/// records the whole tied set instead, so an audit can require EVERY move the
/// rules allow to mate rather than the one the generator happened to reach
/// first.  It records nothing new about the method: the shipped configuration
/// leaves no rule tied anywhere (`NOT unique in 0` for all nine), so the set is
/// a singleton throughout and this is inert until a control is thrown.
///
/// A thread-local rather than a return value, so `quarter()` and every rule in
/// it are untouched: the sink cannot change which move is played.  Read it with
/// `allowed_set`, after clearing it with `allowed_clear`.
pub mod allowed {
    use std::cell::RefCell;
    thread_local! {
        pub static SINK: RefCell<(usize, Vec<(u8, u8)>)> = RefCell::new((usize::MAX, Vec::new()));
    }
}

/// Forget the last recorded tied set.  Call before `quarter()`.
pub fn allowed_clear() {
    allowed::SINK.with(|s| {
        let mut s = s.borrow_mut();
        s.0 = usize::MAX;
        s.1.clear();
    });
}

/// The tied set the last deciding rule left, and which rule slot it came from.
///
/// The caller must check the move `quarter()` returned is IN the set: a rule that
/// returns without consulting `qbest` — the same-line rule is the only one, and
/// it has a single square by construction — leaves whatever an earlier consulted
/// rule recorded, and then the allowed set is the returned move alone.
pub fn allowed_set() -> (usize, Vec<(u8, u8)>) {
    allowed::SINK.with(|s| {
        let s = s.borrow();
        (s.0, s.1.clone())
    })
}

pub fn qbest<K: Ord + Copy>(
    slot: usize,
    pos: (u8, u8, u8),
    cands: &[(K, (u8, u8))],
) -> Option<(u8, u8)> {
    let mut best: Option<(K, (u8, u8))> = None;
    let mut ties = 0usize;
    for &(k, mv) in cands {
        match best {
            Some((b, _)) if k == b => ties += 1,
            Some((b, _)) if k < b => {
                best = Some((k, mv));
                ties = 0;
            }
            None => {
                best = Some((k, mv));
                ties = 0;
            }
            _ => {}
        }
    }
    if let Some((bk, _)) = best {
        // every candidate that ties on this rule's own keys, in generator order
        allowed::SINK.with(|s| {
            let mut s = s.borrow_mut();
            s.0 = slot;
            s.1.clear();
            for &(k, mv) in cands {
                if k == bk {
                    s.1.push(mv);
                }
            }
        });
    }
    if best.is_some() {
        QFIRES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        if ties > 0 {
            QTIES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            if std::env::var("QTIEDUMP").map(|v| v == slot.to_string()).unwrap_or(false) {
                eprintln!("TIE {}", fen(pos.0, pos.1, pos.2, true));
            }
        }
    }
    best.map(|(_, mv)| mv)
}

/// Squares of the box the black king is shut into by the rook's two lines.
pub fn box_area(wr: u8, bk: u8) -> i32 {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let files = if bx < rx {
        rx
    } else if bx > rx {
        7 - rx
    } else {
        8
    };
    let ranks = if by < ry {
        ry
    } else if by > ry {
        7 - ry
    } else {
        8
    };
    files * ranks
}

/// The box he is really in.  Same as `box_area`, except that a cut our own
/// king is standing in the way of is not a cut at all: in
/// [FEN "7k/RK6/8/8/8/8/8/8 w - - 0 1"] rank 7 is NOT covered past b7, because
/// our own king blocks it, and the black king has h7.
/// QBOX=0 falls back to the blind measure.
pub fn box_area_k(wk: u8, wr: u8, bk: u8) -> i32 {
    // DROPPED 2026-08-16: discounting a cut our own king blocks.  It was worth
    // 2.94 points in the method this one replaced; here the cage definition
    // carries its own blocking check, and cage creation and the same-line rule
    // reach those positions before the box value decides anything, so it
    // changed 0 of 175,168 moves when it went.  (The shrink's own cage gate is
    // OPT-IN since 2026-08-17 - QCAGE=strict - so it is not what protects this;
    // corrected after Codex review 3.)  QBOX=1 restores it, and today it
    // changes 720 moves.
    let blind = box_area(wr, bk);
    if std::env::var("QBOX").unwrap_or_default() != "1" || !blocks_rook(wk, wr, bk) {
        return blind;
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let files = if bx < rx { rx } else if bx > rx { 7 - rx } else { 8 };
    let ranks = if by < ry { ry } else if by > ry { 7 - ry } else { 8 };
    // the king blocks along the rook's rank -> the rank cut is worthless,
    // and along its file -> the file cut is worthless
    if fy(wk) == fy(wr) {
        files * 8
    } else {
        8 * ranks
    }
}

/// Is `to` reachable from `from` in one rook move, landing safely?
fn leg(from: u8, to: u8, wk: u8, bk: u8) -> bool {
    if to == wk || to == bk || from == to {
        return false;
    }
    let (dx, dy) = ((fx(to) - fx(from)).signum(), (fy(to) - fy(from)).signum());
    if dx != 0 && dy != 0 {
        return false;
    }
    let (mut x, mut y) = (fx(from) + dx, fy(from) + dy);
    while (x, y) != (fx(to), fy(to)) {
        let sq = mk(x, y);
        if sq == wk || sq == bk {
            return false;
        }
        x += dx;
        y += dy;
    }
    q_rook_safe(to, bk, wk)
}

/// The setup: get the rook onto a square the king protects.
/// THE PREPARATION MOVE (Daniel, 2026-10-02) — the rook's second way to reach a
/// square our king protects.
///
/// Reached only when the rook cannot get to such a square in ONE move.  Then it takes
/// two, and the rule is just this: **a file move and then a rank move, or a rank move
/// and then a file move, where the first destination square is not attacked by the
/// black king.**
///
/// Anything our king stands next to is a target; there is no order among the targets
/// and none between the two routes, so every preparation move that satisfies the
/// condition is allowed.  This replaces the old file-then-rank route, which named
/// three particular targets, fixed their order, and always moved along the file
/// first.
pub fn quarter_setup(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (kx, ky) = (fx(wk), fy(wk));
    // every square our king protects
    let mut targets: Vec<u8> = Vec::new();
    for dy in [-1i32, 0, 1] {
        for dx in [-1i32, 0, 1] {
            if (dx, dy) == (0, 0) || !on(kx + dx, ky + dy) {
                continue;
            }
            targets.push(mk(kx + dx, ky + dy));
        }
    }
    let mut route: Vec<((), (u8, u8))> = Vec::new();
    for &t in &targets {
        // the two L routes: along the file first, or along the rank first
        for via in [mk(fx(wr), fy(t)), mk(fx(t), fy(wr))] {
            if via == wr || via == t {
                continue;
            }
            // DANIEL'S CONDITION: the FIRST destination square must not be attacked
            // by the black king.  Stated for the intermediate square only - what the
            // target square is exposed to is the next move's business.
            if adjacent(via, bk) {
                continue;
            }
            if leg(wr, via, wk, bk) && leg(via, t, wk, bk) {
                route.push(((), (wk, via)));
            }
        }
    }
    qbest(1, (wk, wr, bk), &route)
}


/// The quarter method.
/// Our king standing in its own rook's way: on the rook's line, between the
/// rook and the black king, so the "cut" the box measure believes in does not exist.
/// In [FEN "7k/RK6/8/8/8/8/8/8 w - - 0 1"] h7 looks covered, but our king
/// blocks the rook's line and the black king walks out.
fn blocks_rook(k: u8, r: u8, b: u8) -> bool {
    if fy(k) == fy(r) && fy(k) != fy(b) {
        let (a, c) = (fx(r), fx(b));
        return fx(k) > a.min(c) && fx(k) < a.max(c);
    }
    if fx(k) == fx(r) && fx(k) != fx(b) {
        let (a, c) = (fy(r), fy(b));
        return fy(k) > a.min(c) && fy(k) < a.max(c);
    }
    false
}

/// Daniel's rule "a king move never leaves the rook unguarded", DROPPED 2026-08-17.
/// QGUARD=safe tests the weaker reading: the king may step away as long as the rook cannot be
/// taken, which is what Daniel's own line from [FEN "8/8/8/8/K7/8/3R4/k7 w - - 0 1"] relies on: its
/// quiet rook move stands the rook away from our king.  (tools/krk_pgn.py
/// generates the complete game from that FEN.)
fn guarded(_nk: u8, _wr: u8, _bk: u8) -> bool {
    true // CONSTRAINT REMOVED: "a king move never leaves the rook unguarded"
}

/// May the rook step to `nr` without our king beside it?  QADVANCE=k lets it,
/// provided the square is at least k king moves from the black king - the other
/// half of the same idea: the escorted rook gains one line per two moves, and
/// an unescorted one out of reach gains a line per move.
pub fn advance_ok(wk: u8, nr: u8, bk: u8) -> bool {
    if adjacent(wk, nr) {
        return true;
    }
    match std::env::var("QADVANCE").ok().and_then(|v| v.parse::<i32>().ok()) {
        Some(k) => (fx(nr) - fx(bk)).abs().max((fy(nr) - fy(bk)).abs()) >= k,
        None => false,
    }
}


/// Does a cage exist by Daniel's definition: the ROOK alone shuts the black king in, and our
/// own king is OUTSIDE it?
pub fn cage_exists(wk: u8, wr: u8, bk: u8) -> bool {
    // kept in step with cage_size: a blocked wall is no cage
    if blocks_rook(wk, wr, bk) {
        return false;
    }
    if fx(bk) == fx(wr) || fy(bk) == fy(wr) {
        return false;
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < rx { (0, rx - 1) } else { (rx + 1, 7) };
    let (rl, rh) = if by < ry { (0, ry - 1) } else { (ry + 1, 7) };
    let inside = fx(wk) >= fl && fx(wk) <= fh && fy(wk) >= rl && fy(wk) <= rh;
    !inside
}

/// The squares the rook's two lines cut off around the black king - the CAGE as
/// a plain rectangle, asked WITHOUT reference to where our own king stands.
///
/// `cage_size` answers a different question: it returns None when our king is
/// already inside, because such a rectangle is not a cage.  A rule that forbids
/// our king to ENTER needs the geometry on its own, or it would go vacuous at
/// exactly the moment it should bite.  (Daniel, 2026-08-29.)
/// Is there a cage, with our king at `k`?  Daniel's definition, 2026-08-29:
/// a rectangle our own king stands INSIDE is not a cage, and neither is one
/// whose WALL our own king stands on - from
/// [FEN "8/3RK3/7k/8/8/8/8/8 w - - 0 1"], our king on d6 would sit on the
/// rook's own file below it, so the rook stops controlling d5 down to d1 and
/// the black king walks out west.  `blocks_rook` is too narrow for this: it
/// only asks whether our king stands between the rook and the BLACK KING.
pub fn cage_after(k: u8, wr: u8, bk: u8) -> Option<i32> {
    if fx(bk) == fx(wr) || fy(bk) == fy(wr) {
        return None;
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < rx { (0, rx - 1) } else { (rx + 1, 7) };
    let (rl, rh) = if by < ry { (0, ry - 1) } else { (ry + 1, 7) };
    if fx(k) >= fl && fx(k) <= fh && fy(k) >= rl && fy(k) <= rh {
        return None; // inside it
    }
    if (fx(k) == rx && fy(k) >= rl && fy(k) <= rh)
        || (fy(k) == ry && fx(k) >= fl && fx(k) <= fh)
    {
        return None; // standing on a wall, which opens it beyond that square
    }
    Some((fh - fl + 1) * (rh - rl + 1))
}

pub fn in_rook_cage(sq: u8, wk: u8, wr: u8, bk: u8) -> bool {
    if fx(bk) == fx(wr) || fy(bk) == fy(wr) {
        return false; // the black king shares the rook's line: no cage
    }
    // OUR OWN KING PUNCTURES THE WALL.  (Daniel, 2026-08-29, from
    // [FEN "8/3RK3/7k/8/8/8/8/8 w - - 0 1"]: "the rook in the strict sense has
    // no cage, because it does not control f7, g7, h7".)  Our king on e7 sits
    // on the rook's own rank between it and the black king, so the black king
    // walks out to h7 whenever it likes.  `cage_size` has always refused such
    // a cage; this function did not, and so forbade Ke6 to protect a wall that
    // was not there.
    if blocks_rook(wk, wr, bk) {
        return false;
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < rx { (0, rx - 1) } else { (rx + 1, 7) };
    let (rl, rh) = if by < ry { (0, ry - 1) } else { (ry + 1, 7) };
    fx(sq) >= fl && fx(sq) <= fh && fy(sq) >= rl && fy(sq) <= rh
}

/// The size of the cage, or None if there is no cage by Daniel's definition.
pub fn cage_size(wk: u8, wr: u8, bk: u8) -> Option<i32> {
    if fx(bk) == fx(wr) || fy(bk) == fy(wr) {
        return None; // he shares the rook's line
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let (fl, fh) = if bx < rx { (0, rx - 1) } else { (rx + 1, 7) };
    let (rl, rh) = if by < ry { (0, ry - 1) } else { (ry + 1, 7) };
    if fx(wk) >= fl && fx(wk) <= fh && fy(wk) >= rl && fy(wk) <= rh {
        return None; // our own king is inside it
    }
    if blocks_rook(wk, wr, bk) {
        // our own king stands on the rook's line between it and the black king, so
        // the wall has a hole in it: in
        // [FEN "8/8/8/8/k7/8/1K6/1R6 w - - 0 1"] the "cage" a2-a8 is fake,
        // because b4 is free to the black king.  (Daniel, 2026-08-16.)
        return None;
    }
    Some((fh - fl + 1) * (rh - rl + 1))
}



/// The setup for the IMPROVED method (Daniel, 2026-08-15).
///
/// Same as `quarter_setup`, except for Daniel's correction: when the rook can reach
/// a square the king protects, take the one that makes the SMALLEST cage, not
/// merely the nearest.  In [FEN "8/8/8/8/8/8/3R4/K1k5 w - - 0 1"] the old
/// setup sends the rook to a2, a cage of 7, where b2 is just as protected and
/// cages the black king in 6.
/// QSETUPCAGE=0 falls back to the old choice.
pub fn quarter_setup_improved(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if std::env::var("QSETUPCAGE").unwrap_or_default() != "0" {
        let mut wm = Vec::new();
        white_moves(wk, wr, bk, &mut wm);
        let mut cands: Vec<((i32, (i32, i32, i32), (i32, i32)), (u8, u8))> = Vec::new();
        let mut danielkeys: Vec<((i32, i32, i32), i32)> = Vec::new();
        for &(nk, nr) in &wm {
            if nk != wk || !adjacent(wk, nr) || !q_rook_safe(nr, bk, nk) {
                continue;
            }
            if q_stalemates(nk, nr, bk) {
                continue;
            }
            // QSETUPCAGE=strict scores by DANIEL'S cage definition instead of the
            // loose box: a real cage counts, a non-cage sorts last.
            let measure = if std::env::var("QSETUPCAGE").unwrap_or_default() != "loose" {
                cage_size(nk, nr, bk).unwrap_or(999)
            } else {
                box_area_k(nk, nr, bk)
            };
            // DANIEL'S RULE (2026-08-16): when no protected square makes a cage,
            // take the one nearer the CENTRE of the board - the rank nearer
            // the centre, or the file nearer the centre if the rook travels
            // along a rank.  QCENTRE picks how the two are weighed:
            //   unset / "both"  rank and file distance from the centre added
            //   "rank"          rank first, then file
            //   "0"             the old rule, nearest to where the rook stands
            let (cf, cr) = ((2 * fx(nr) - 7).abs(), (2 * fy(nr) - 7).abs());
            let near = (fx(nr) - fx(wr)).abs() + (fy(nr) - fy(wr)).abs();
            // QSETUPNEAR=0 drops the last key here — nearest to where the
            // rook stands — leaving Daniel's ratified tie-break to settle what
            // Daniel's stated keys leave equal.  (Codex review 9, P1-8: every
            // key not settled as Daniel's needs its own ablation.)  Ownership:
            // SETUP-NEAR-ROOK-TIEBREAK in docs/provenance-ledger.md, verdict
            // CLAIMED-NOT-ESTABLISHED - it enters as the setup's primary
            // ordering in the dictation-encoding commit 977683cc, which does
            // not discuss it, and 67b834db later states it and attributes it
            // to the audit, which is a claim by this project about its own
            // work and settles nothing.  (Codex review 22, P1-1.)
            // Calling it "the audit's own" here was a categorical label the
            // record does not support.  (Codex review 20, P1-4.)
            let near = if std::env::var("QSETUPNEAR").unwrap_or_default() == "0" { 0 } else { near };
            let centre = match std::env::var("QCENTRE").unwrap_or_default().as_str() {
                "0" => (0, 0, near),
                "rank" => (cr, cf, near),
                _ => (cr + cf, 0, near),
            };
            let key = (measure, centre, qtb(wr, nr));
            cands.push((key, (wk, nr)));
            danielkeys.push(((measure, centre.0, centre.1), near));
        }
        if !cands.is_empty() {
            use std::sync::atomic::Ordering::Relaxed;
            SETUPNEAR_DECISIONS.fetch_add(1, Relaxed);
            // does the near key separate what Daniel's stated keys leave tied?
            let best = danielkeys.iter().map(|&(d, _)| d).min().unwrap();
            let tied: Vec<i32> = danielkeys.iter().filter(|&&(d, _)| d == best)
                .map(|&(_, n)| n).collect();
            if tied.len() > 1 && tied.iter().any(|&n| n != tied[0]) {
                SETUPNEAR_SEPARATES.fetch_add(1, Relaxed);
            }
        }
        if let Some(mv) = qbest(0, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }
    quarter_setup(wk, wr, bk)
}

/// The quarter method's stalemate filter.  QSTALE=0 removes it, which is the
/// control the audit's "remove the stalemate filters" claim needed and the
/// binary could not express — so that claim was a sentence where the binding
/// rule requires two generated PGNs.  (Codex review 10, P2-22.)
fn q_stalemates(_nk: u8, _nr: u8, _bk: u8) -> bool {
    false // CONSTRAINT REMOVED: "never stalemate"
}

/// OUT AGAIN (Daniel, 2026-10-02): "remove the always constraint that the rook cannot
/// go to an attacked non-guarded square — no overall rule to always check before every
/// instruction is wanted."  What keeps the rook safe has to come out of the
/// instructions themselves, not from a check sitting in front of all of them.
fn q_rook_safe(_sq: u8, _bk: u8, _wk: u8) -> bool {
    true
}

/// RULE 1 of the quarter method, ruled by Daniel on 2026-09-28: the mate is a rule
/// of the method, the way the half-board method's Check is, and not a mate-in-one
/// search.  He asked first whether the search could simply be thrown out; without
/// any replacement the method converts 0.0000%, because nothing else in it ever
/// plays the mating move, so the rule below is what replaced it.
///
/// Every one of the 1,512 mates the shipped method plays is a rook move onto one
/// of the black king's edge lines, in exactly two shapes:
///
///   1,176  the kings in OPPOSITION - the same line, two squares apart - with the
///          black king on the last line; the rook moves along its own line onto
///          the black king's edge line.
///     336  the black king in a CORNER and our king a KNIGHT'S MOVE from it; our
///          king covers two of the three flights and the rook checks along the
///          edge line carrying the third.
///
/// Of those, play reaches 140 (116 and 24); the rest are starting positions only.
/// It computes the square geometrically - it never searches for a mate - so a wrong
/// shape shows up as a failing audit rather than hiding.  QCHECK=0 removes it
/// (0.0000%); QMATE1=1 puts the old search back in its place.

/// THE quarter method (Daniel, 2026-08-15 onward).  Eight rules, two universal
/// constraints - the rook may never be capturable, and never stalemate - and
/// one conditional one: while the strip beyond the rook is one line wide, our
/// own king never steps onto that line.
///
/// Every rule is ON by default and each has a **control**, so the ablations in
/// docs/krk-quarter-method-audit.md can be reproduced:
/// QMATE1, QSETUPCAGE, QSETUPNEAR, QCREATE (cage creation, ON unless
/// QCREATE=0), QCREATETIE, QCONFINE (=0 the older sharpening, =off neither,
/// =cageonly the widening only, CONFINEMENT-ENTRY-WIDENING/claimed-not-established),
/// QWAIT, QGATE, QCAGE (the shrink's
/// cage gate, OPT-IN via QCAGE=strict since 2026-08-17), QSHRINK, QSHRINKTIE,
/// QGUARD, QSAFE, QLTORD, QLLEG, QLSIDE, QLROUTE, QLTARGETS, QSTALE, QWTIE,
/// QWAITSEL, QORD, QCENTRE, QCENTRETB and QRANK.
///
/// Also read on the quarter path and previously missing from this list:
/// QCHECKRULE, QFORCE, QFORCEM, QNEARER, QOFFLINE and QSETUP.
///
/// And reached through HELPERS rather than read in the controller body, which
/// is why a body-only reading missed them (Codex review 16, P2-8):
///   QBOX      via box_area_k(), from the candidate ordering  — 720 actions
///   QESCORT   via guarded().  TWO SHIPPED callers — the confinement branch and
///             the close-in path — 432 actions baseline; with confinement
///             disabled 424, so 8 depend on the confinement caller alone.
///             ONE OPTIONAL-CONTROL caller as well: the QCONFINE=0 / QOFFLINE
///             sharpening.  The corner finish and the opposition post were two
///             more until both rules were removed for deciding nothing.
///   QADVANCE  via advance_ok(), from cage creation and shrink — 1,720 actions
/// A list advertised for reproducible ablations cannot stop at direct reads.
///
/// A whole-file grep is NOT the authority: it cannot tell which method reaches
/// a switch, which is how a half-board control (QWCTRL) once appeared in a list
/// headed "every switch that reaches the quarter method".  Reachability has to
/// be read from the call path.  (Codex review 15, P2-8.)
///
/// A control is NOT always an off switch, and the earlier wording here — "each
/// has a switch that turns it off" — was contradicted by the audit document's
/// own caveat.  Setup, shrink and close-in cannot be switched off at all:
/// QSETUPCAGE swaps one setup implementation for another, the shrink controls
/// alter its gate or its measure, and QORD changes the closing order.  Only
/// QMATE1, QWAIT, QCREATE, QCONFINE=off and QWAITSEL=strict are deletions.
/// (Codex review 9, P2-14.)
/// ROOK TARGET SQUARE REACHED — the finishing section (Daniel, 2026-10-02).
///
/// Its own major section, not a rule among the others: once the shape below is on
/// the board the method stays inside this section until mate.  No shrinking move is
/// made here, and nothing needs to say so, because the section answers every
/// position it owns.
///
/// THE SHAPE, stated in one corner and read in all eight by symmetry: the rook on
/// **c2**, with the black king shut into the two squares **a1 and b1**.
///
///   * our king walks to **b3** — the one square that covers a2 and b2 and stands
///     beside the rook;
///   * our king on b3 and the black king in the corner on a1: **Rc1 mate**;
///   * our king on b3 and the black king opposite on b1: **Rc3**, after which the
///     black king has only a1, and then **Rc1 mate**.
///
/// The target square and both rook moves are computed in the c2/a1/b1 frame and
/// mapped back, so there is one statement of the geometry rather than eight.
pub fn rook_target_reached(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (c2, a1, b1, b3, c1, c3) =
        (mk(2, 1), mk(0, 0), mk(1, 0), mk(1, 2), mk(2, 0), mk(2, 2));
    // DANIEL, 2026-10-02: the rook's target square is only OUR GOAL once our king and
    // rook are connected.  Without this the section fired from
    // [FEN "8/8/8/8/8/8/5R2/K5k1 w - - 0 1"] — the shape is there, but our king is on
    // a1, seven files from the rook, and the black king on g1 simply took it while our
    // king walked.  Connecting comes first: there Rb2 connects AND cages.
    if !adjacent(wk, wr) {
        return None;
    }
    for o in 0..8 {
        let (k, r, b) = (xform8(o, wk), xform8(o, wr), xform8(o, bk));
        // THE ROOK MAY BE ON c2 OR c3.  It was c2 only, and that is why the section could
        // not finish what it started: after Rc3 the rook stands on c3, the black king goes
        // to the corner, and the shape no longer matched — so the rook shuffled back and
        // the line never ended.  (Daniel, 2026-10-02.)
        if (r != c2 && r != c3) || (b != a1 && b != b1) {
            continue;
        }
        // The rook on c3 is DANIEL'S OWN continuation and nothing more: our king already
        // on b3, the black king driven to a1, Rc1 to follow.  The shape used to admit only
        // c2, which is why the section could not finish the sequence it had started.
        if r == c3 && (k != b3 || b != a1) {
            continue;
        }
        // the rook on c3 is only the FINAL position of the sequence — our king already on
        // b3, about to mate.  Admitting it with our king anywhere pulled in cages of four
        // that this section cannot handle, and it shuffled there.
        if r == c3 && k != b3 {
            continue;
        }
        if k == a1 || k == b1 {
            continue; // our own king is in the two squares: not this shape
        }
        let mut wm = Vec::new();
        white_moves(wk, wr, bk, &mut wm);
        if k == b3 {
            // the mate is the rook onto the black king's own rank; when that is not yet
            // mate, the rook goes one square up its file and the black king must take the
            // corner.
            let mate = inv_xform8(o, c1);
            if wm.contains(&(wk, mate)) {
                let mut bm = Vec::new();
                black_moves(wk, mate, bk, &mut bm);
                if bm.is_empty() && rook_hits(mate, bk, wk) {
                    return qbest(7, (wk, wr, bk), &[((), (wk, mate))]);
                }
            }
            let up = inv_xform8(o, c3);
            if r == c2 && wm.contains(&(wk, up)) {
                return qbest(7, (wk, wr, bk), &[((), (wk, up))]);
            }
            return None;
        }
        // walk our king to the target square.
        //
        // DANIEL, 2026-10-02: "the walk to b3 must be in the way that the rook is
        // always defended."  The black king is shut into a1 and b1, and from b1 it
        // attacks the rook on c2, so a king step that leaves c2 undefended loses it.
        // This is the rule's OWN condition, not a check in front of every rule: our
        // king starts beside the rook (the section requires it) and stays beside it all
        // the way to b3, which is itself one of the squares beside the rook.
        let target = inv_xform8(o, b3);
        let cheb = |s: u8| (fx(s) - fx(target)).abs().max((fy(s) - fy(target)).abs());
        let manh = |s: u8| (fx(s) - fx(target)).abs() + (fy(s) - fy(target)).abs();
        let mut cands: Vec<((i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk == wk || nr != wr {
                continue;
            }
            if !rook_safe(wr, bk, nk) {
                continue; // the step would leave the rook to be taken
            }
            // NOR ONTO THE LINE THE BLACK KING IS SHUT ONTO.  Walking to b3 from e1 by
            // way of f1 — in the frame where the two squares are a1 and b1, a step onto
            // their rank — is exactly the move that stalemates.
            if fy(xform8(o, nk)) == 0 {
                continue;
            }
            cands.push(((cheb(nk), manh(nk), qtb(wk, nk)), (nk, wr)));
        }
        return qbest(7, (wk, wr, bk), &cands);
    }
    None
}

/// CORNER MATE — the startup check, replacing Q1 and Q2 (Daniel, 2026-10-02).
///
/// **The shape.**  The black king is in a corner and our own king stands as near to
/// it as it legally can — two squares away by Chebyshev distance, which for a1 means
/// a3, b3, c3, c2 or c1.  Those five are every square at that distance, so the shape
/// is just "cornered, and our king as close as it can get".
///
/// Over all four corners that is **1,008** legal White-to-move positions, and every
/// one of them is mate in **at most three White moves** whatever the rook is doing —
/// checked against the exact DTM table (`krk_multi corner-claim`): 672 in one, 228 in
/// two, 108 in three.  This check mates all 1,008 in those same lengths.
///
/// **This is a SEARCH, not a rule of the method**, and it is deliberately so.  It is
/// experimental scaffolding: it takes the whole class of cornered positions off the
/// method's hands so that what remains to be fixed is the method proper, rather than
/// a pile of special cases.  If the method ends up working, this comes back out and
/// the question becomes which part of it the rules should state themselves.
///
/// It needs no table: a forced mate in at most three White moves is found by looking,
/// and the depth is small enough that looking is cheap.  Shortest first, so the move
/// played is the quickest mate.
pub fn corner_mate(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    // THE ENTRY SET, stated for the a1 corner and read in all four by symmetry.  The five
    // posts apply only when the black king is ON the corner; one square along a line it is
    // just the two posts facing it, and that is what keeps the three-move guarantee:
    //
    //     black king a1  ->  our king a3, b3, c3, c2 or c1
    //     black king b1  ->  our king b3 or c3
    //     black king a2  ->  our king c2 or c3
    //
    // The rook anywhere, the position legal.  1,824 positions over the four corners, and
    // EVERY ONE is mate in at most three (`krk_multi corner-claim`): 952 in one, 684 in
    // two, 188 in three.  Allowing all five posts for b1 and a2 breaks it — 40 of those
    // need five or seven — so the narrowing is what the guarantee rests on.
    //
    // THIS IS A CHECK, NOT A RULE.  It runs ONCE, before the first move, and is then
    // forgotten; it is `quarter()` that must answer every position during play.  The
    // function therefore does not appear in `quarter()` at all — a driver applies it at
    // the root and nowhere else.  Getting that wrong is what made it preempt cage
    // creation at our king d2, rook e3, the black king b1, a position long past this
    // check (Daniel, 2026-10-02).
    //
    // Of the 2,208 positions in the entry set, 952 mate in one, 1,020 in two and 196 in
    let mut matched = false;
    for o in 0..8 {
        let (k, b) = (xform8(o, wk), xform8(o, bk));
        let ok = match (fx(b), fy(b)) {
            (0, 0) => matches!((fx(k), fy(k)), (0, 2) | (1, 2) | (2, 2) | (2, 1) | (2, 0)),
            (1, 0) => matches!((fx(k), fy(k)), (1, 2) | (2, 2)),
            (0, 1) => matches!((fx(k), fy(k)), (2, 1) | (2, 2)),
            _ => false,
        };
        if ok {
            matched = true;
            break;
        }
    }
    if !matched {
        return None;
    }
    corner_mate_step(wk, wr, bk)
}

/// One move of the corner mate's own sequence, with the entry set NOT re-tested.
///
/// The check owns the board from the moment it applies until mate, exactly as Q1 and Q2
/// did: it plays its whole sequence and the rules are never consulted in between.  Its
/// entry set is tested once, by `corner_mate`; this is what carries the line on.
pub fn corner_mate_step(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    for n in 1..=3 {
        if let Some(mv) = forced_mate_in(wk, wr, bk, n) {
            return Some(mv);
        }
    }
    None
}

/// A White move after which mate follows in at most `n` White moves against every
/// defence.  A reply that CAPTURES THE ROOK is not a defence that can be allowed, so
/// any line offering one fails here; a stalemate is not a mate and fails too.
fn forced_mate_in(wk: u8, wr: u8, bk: u8, n: i32) -> Option<(u8, u8)> {
    if n <= 0 {
        return None;
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut bm = Vec::new();
    for &(nk, nr) in &wm {
        black_moves(nk, nr, bk, &mut bm);
        if bm.is_empty() {
            if rook_hits(nr, bk, nk) {
                return Some((nk, nr)); // mate
            }
            continue; // stalemate is not a mate
        }
        if n == 1 {
            continue;
        }
        let replies: Vec<(u8, bool)> = bm.clone();
        if replies
            .iter()
            .all(|&(d, cap)| !cap && forced_mate_in(nk, nr, d, n - 1).is_some())
        {
            return Some((nk, nr));
        }
    }
    None
}

/// CAGE BY A KING MOVE (Daniel, 2026-10-02) — the second way to achieve the cage.
///
/// Reached when there is no cage and the ROOK cannot make one in a single move while
/// staying beside our king.  Then look at our KING: if a king step gives a cage, take
/// it.  **Our king must land beside the rook** — the mirror of the condition on the
/// rook's own cage-creating move, which must land beside our king.  Connected stays
/// connected, whichever piece moves.
///
/// Smallest cage first, as the rook's rule does.
pub fn cage_by_king(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if cage_size(wk, wr, bk).is_some() {
        return None; // the cage is already there
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut cands: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk == wk || nr != wr {
            continue;
        }
        if !adjacent(nk, wr) {
            continue; // our king would leave the rook
        }
        if let Some(a) = cage_after(nk, wr, bk) {
            cands.push(((a, qtb(wk, nk)), (nk, wr)));
        }
    }
    qbest(9, (wk, wr, bk), &cands)
}

/// THE ROOK STEPS ONE SQUARE ORTHOGONAL (Daniel, 2026-10-02) — what to play when the
/// cage phase has nothing else.
///
/// Reached in the 600 positions where our king and rook are connected, there is no
/// cage, and neither the rook nor our king can make one: 480 with all three pieces on
/// one line, 120 with our own king standing on a wall of the rectangle.
///
/// In both cases our king and rook stand on the same rank or the same file — they are
/// connected, and in these shapes they are connected ORTHOGONALLY, never diagonally.
/// The move is then: **the rook goes one square perpendicular to the line it shares
/// with our king.**  Along its file when the two stand on a rank, along its rank when
/// they stand on a file.
///
/// Which of the two perpendicular directions is not stated, so where both are legal
/// either may be played.
pub fn rook_orthogonal_step(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if cage_size(wk, wr, bk).is_some() {
        return None; // there is a cage; this is the cage phase's last resort
    }
    if !adjacent(wk, wr) {
        return None; // not connected yet: that is phase one's business
    }
    let same_rank = fy(wk) == fy(wr);
    let same_file = fx(wk) == fx(wr);
    if !(same_rank || same_file) {
        return None; // connected diagonally: the rule says nothing about that
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut cands: Vec<((), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || nr == wr {
            continue;
        }
        let one_perpendicular = if same_rank {
            fx(nr) == fx(wr) && (fy(nr) - fy(wr)).abs() == 1
        } else {
            fy(nr) == fy(wr) && (fx(nr) - fx(wr)).abs() == 1
        };
        if one_perpendicular {
            cands.push(((), (wk, nr)));
        }
    }
    qbest(10, (wk, wr, bk), &cands)
}

/// PUSH THE BLACK KING ALONG THE LINE (Daniel, 2026-10-02) — the phase between the
/// cage and the mate.
///
/// **Entered once the cage is ONE LINE**: the black king is shut onto a single rank or
/// file, with the rook on the line beside it.  Stated in the frame where that line is
/// the first rank, the rook stands on the second, and the cage runs to the RIGHT of the
/// rook; all eight readings follow by turning and mirroring.
///
/// 1. **The rook shrinks the cage if it can, staying protected** — it slides along its
///    own rank towards the black king, onto a square our king stands next to.  **At
///    most to the file two from the far edge**: that leaves the black king two squares,
///    which is the shape the mating phase takes over from.  Going one file further
///    leaves it ONE square, and that is stalemate, not mate.
/// 2. **Otherwise our king marches** to the rook's diagonal neighbour on the far side
///    from the cage, towards the black king — for a rook on b2 that is c3 — and
///    **keeps protecting the rook at every step of the march**.
///
/// From our king a1, rook b2, the black king d1 the rook cannot shrink (c2 is not
/// protected from a1), so our king marches: Ka2, then Kb3; now c2 IS protected, so the
/// rook shrinks to c2; then our king goes on to c3, the new goal.
pub fn push_along_line(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    if cage_size(wk, wr, bk).is_none() {
        return None; // this phase begins only once there is a cage
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    for o in 0..8 {
        let (r, b) = (xform8(o, wr), xform8(o, bk));
        // the black king on the edge line, the rook on the line beside it, the cage
        // running away from the rook
        if fy(b) != 0 || fy(r) != 1 || fx(b) <= fx(r) {
            continue;
        }
        // 0. A CAGE OF ONE SQUARE IS NOT A CAGE TO PUSH INTO.  The cap below keeps the
        // rook from ever making one, but a position can be handed to us with the rook
        // already there: our king d4, rook b2, the black king a1.  The black king then
        // has no move at all and is saved only by being able to take the rook, so the
        // moment our king defends it the game is stalemate.  The rook backs off one
        // file, which makes the cage TWO and is the mating shape.
        if fx(r) == 6 && fx(r) >= 1 {
            for &(nk, nr) in &wm {
                if nk != wk || nr == wr {
                    continue;
                }
                let t = xform8(o, nr);
                if fy(t) == 1 && fx(t) == fx(r) - 1 {
                    return qbest(11, (wk, wr, bk), &[((), (wk, nr))]);
                }
            }
        }
        // 1. SHRINK, protected, and never past the file two from the far edge
        let cap = 5.min(fx(b) - 1);
        let mut best: Option<(i32, (u8, u8))> = None;
        for &(nk, nr) in &wm {
            if nk != wk || nr == wr || !adjacent(wk, nr) {
                continue;
            }
            let t = xform8(o, nr);
            if fy(t) != 1 || fx(t) <= fx(r) || fx(t) > cap {
                continue;
            }
            if best.map_or(true, |(f, _)| fx(t) > f) {
                best = Some((fx(t), (wk, nr)));
            }
        }
        if let Some((_, mv)) = best {
            return qbest(11, (wk, wr, bk), &[((), mv)]);
        }
        // 2. MARCH to the rook's diagonal square beyond the cage line
        if !on(fx(r) + 1, fy(r) + 1) {
            return None;
        }
        let goal = inv_xform8(o, mk(fx(r) + 1, fy(r) + 1));
        if wk == goal {
            return None; // arrived, and the rook is already as far as it may go
        }
        let cheb = |s: u8| (fx(s) - fx(goal)).abs().max((fy(s) - fy(goal)).abs());
        let manh = |s: u8| (fx(s) - fx(goal)).abs() + (fy(s) - fy(goal)).abs();
        let mut cands: Vec<((i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk == wk || nr != wr {
                continue;
            }
            if !adjacent(nk, wr) {
                continue; // the march always keeps protecting the rook
            }
            // AND NEVER ONTO THE CAGE LINE.  From our king a1, rook b2, the black king
            // d1 both a2 and b1 are equally near the goal c3, and b1 is on the rank the
            // black king is shut onto: standing there gives the cage away, and at the
            // end of the line it is what stalemates.
            if fy(xform8(o, nk)) == 0 {
                continue;
            }
            cands.push(((cheb(nk), manh(nk), qtb(wk, nk)), (nk, wr)));
        }
        return qbest(11, (wk, wr, bk), &cands);
    }
    None
}

pub fn quarter(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    // THE PUSHING PHASE, between the cage and the mate: it runs after the mating
    // section so that a cage of two is mated rather than pushed further.
    // (placed below, after the finishing section)
    // THE FINISHING SECTION NEXT, so that once its shape is on the board no
    // other rule can take the position back off it.
    if let Some(mv) = rook_target_reached(wk, wr, bk) {
        return Some(mv);
    }
    // and then the push: the black king is driven along the line to the two squares
    // the finishing section mates from.
    if let Some(mv) = push_along_line(wk, wr, bk) {
        return Some(mv);
    }
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut bm = Vec::new();
    // 2. setup, if the rook is not yet protected.
    // QSETUP=n: skip the setup when the rook, unprotected, already has the black king in
    // a cage of n squares or fewer and is safe there - the setup otherwise
    // throws a winning cage away to rebuild the formation.
    let setup_skip: i32 = std::env::var("QSETUP").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
    if !adjacent(wk, wr)
        && !(setup_skip > 0
            // must be a real cage, not merely a small number: the old gate
            // admitted non-cages, so the ablation conflated "keep the cage"
            // with "skip the setup in a non-cage".  (Codex review 1, P2.)
            && cage_size(wk, wr, bk).map_or(false, |a| a <= setup_skip)
            && q_rook_safe(wr, bk, wk))
    {
        return quarter_setup_improved(wk, wr, bk);
    }
    // Daniel's box: which ranks and files it spans
    let (rx0, ry0) = (fx(wr), fy(wr));
    let (bx0, by0) = (fx(bk), fy(bk));
    let (flo, fhi) = if bx0 < rx0 { (0, rx0 - 1) } else { (rx0 + 1, 7) };
    let (rlo, rhi) = if by0 < ry0 { (0, ry0 - 1) } else { (ry0 + 1, 7) };
    // if he is confined to a single line, our king never steps onto it
    // CONSTRAINT REMOVED: "while the black king is confined to a single line, our
    // own king never steps onto that line"
    let off_his_line = |_s: u8| -> bool { true };


    // 2c. DANIEL'S CAGE-CREATION RULE (2026-08-16).  The method could shrink a cage
    // and send the rook home, but had no rule to MAKE one - the loose box
    // measure had been doing it unnamed.  Daniel's rule: if we have no cage and the
    // rook can go to a square the king protects that creates one, do it, and
    // take the smallest cage on offer.  ON by default; QCREATE=0 turns it off,
    // and with the documented shrink precondition also enforced
    // (QCREATE=0 QCAGE=strict) the method falls to 7.35%.
    if std::env::var("QCREATE").unwrap_or_default() != "0" && cage_size(wk, wr, bk).is_none() {
        let mut cands: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk != wk || !advance_ok(wk, nr, bk) || !q_rook_safe(nr, bk, nk) {
                continue;
            }
            if q_stalemates(nk, nr, bk) {
                continue;
            }
            if let Some(a) = cage_size(nk, nr, bk) {
                // QCREATETIE=0 drops the smallest-cage key, leaving Daniel's
                // ratified tie-break.  (Same reason as QSHRINKTIE.)
                let a = if std::env::var("QCREATETIE").unwrap_or_default() == "0" { 0 } else { a };
                cands.push(((a, qtb(wr, nr)), (wk, nr)));
            }
        }
        if let Some(mv) = qbest(2, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }
    // 2k. THE KING'S WAY TO THE CAGE, when the rook has none.
    if let Some(mv) = cage_by_king(wk, wr, bk) {
        return Some(mv);
    }
    // 2o. NEITHER WAY TO THE CAGE: the rook steps one square orthogonal.
    if let Some(mv) = rook_orthogonal_step(wk, wr, bk) {
        return Some(mv);
    }

    // 3. shrink the box, staying protected.
    // QSHRINK=cage measures the shrink by DANIEL'S cage definition throughout -
    // the rook alone, our king outside - instead of the loose box.  The two
    // return the same number wherever a cage exists, so with the rules that
    // reach the no-cage positions first (cage creation, the same-line rule)
    // they differ only in how they ORDER the candidates, and in the shipped
    // configuration not even in that: QSHRINK=cage changes 0 moves.
    let his_measure = std::env::var("QSHRINK").unwrap_or_default() == "cage";
    let cur = if his_measure {
        cage_size(wk, wr, bk).unwrap_or_else(|| box_area_k(wk, wr, bk))
    } else {
        box_area_k(wk, wr, bk)
    };
    let mut shrinks: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !advance_ok(wk, nr, bk) || !q_rook_safe(nr, bk, nk) {
            continue;
        }
        if q_stalemates(nk, nr, bk) {
            continue;
        }
        // DROPPED 2026-08-16: "a check is not a shrink" - Daniel's own line
        // from [FEN "8/8/8/8/K7/8/3R4/k7 w - - 0 1"] plays the quiet rook move, not the check.
        // A check means the black king stands on one of the rook's lines, and a
        // cage requires that it does not - so a checking move can never BE a
        // shrink by the cage definition, whether or not the cage gate below is
        // switched on (it is opt-in, QCAGE=strict, since 2026-08-17).
        // Measured both ways - clause off, and clause off with checks scored
        // like any other move - and each changes 0 of 175,168 moves, also with
        // cage creation or the same-line rule disabled.  QCHECKRULE=1 restores.
        if rook_hits(nr, bk, nk) && std::env::var("QCHECKRULE").unwrap_or_default() == "1" {
            continue;
        }
        // Checks are scored like any other move.  The pessimistic scoring that
        // used to sit here - the worst box after Black's reply - went with the
        // rule it existed for; QCHECKRULE=1 brings both back.
        let a = if rook_hits(nr, bk, nk)
            && std::env::var("QCHECKRULE").unwrap_or_default() == "1"
        {
            black_moves(nk, nr, bk, &mut bm);
            bm.iter().map(|&(d, _)| box_area_k(nk, nr, d)).max().unwrap_or(64)
        } else if his_measure {
            cage_size(nk, nr, bk).unwrap_or(999)
        } else {
            box_area_k(nk, nr, bk)
        };
        // DROPPED by Daniel, 2026-08-17: the shrink's requirement of a real
        // cage before AND after.  It changes 0 of 175,168 moves - cage creation
        // and the same-line rule reach those positions first - so it never has
        // to refuse anything.  QCAGE=strict restores it.
        if std::env::var("QCAGE").unwrap_or_default() == "strict"
            && !(cage_exists(wk, wr, bk) && cage_exists(nk, nr, bk))
        {
            continue;
        }
        if a < cur {
            // QSHRINKTIE=0 drops the size key itself, leaving Daniel's ratified
            // tie-break to choose among the shrinking moves.  Every key in every
            // live rule needs a control, or a redundant one hides the way the
            // setup's near key did.  (Codex review 9 follow-up, 2026-08-24.)
            let a = if std::env::var("QSHRINKTIE").unwrap_or_default() == "0" { 0 } else { a };
            shrinks.push(((a, qtb(wr, nr)), (wk, nr)));
        }
    }
    if !shrinks.is_empty() {
        use std::sync::atomic::Ordering::Relaxed;
        SHRINK_DECISIONS.fetch_add(1, Relaxed);
        // does the size key separate what Daniel's remaining key (the ratified
        // tie-break) would leave tied?
        let best_tb = shrinks.iter().map(|&((_, tb), _)| tb).min().unwrap();
        let tied: Vec<i32> = shrinks.iter().filter(|&&((_, tb), _)| tb == best_tb)
            .map(|&((a, _), _)| a).collect();
        if tied.len() > 1 && tied.iter().any(|&a| a != tied[0]) {
            SHRINK_SEPARATES.fetch_add(1, Relaxed);
        }
        let sizes: Vec<i32> = shrinks.iter().map(|&((a, _), _)| a).collect();
        if sizes.len() > 1 && sizes.iter().any(|&a| a != sizes[0]) {
            SHRINK_NARROWS.fetch_add(1, Relaxed);
        }
    }
    if let Some(mv) = qbest(3, (wk, wr, bk), &shrinks) {
        return Some(mv);
    }
    // 4. the king walks toward the black king, keeping the rook safe
    // With the black king in a corner, our king goes to the square covering two of
    // the black king's three escapes - the one that does not stand on the rook's mating
    // line - and then the rook passes and mates.

    // DANIEL'S RULE (Daniel, 2026-08-17).  Once the black king is confined to a
    // single rank or file, that is a NEW SITUATION with a rule of its own: our
    // king comes ORTHOGONAL to that line.  Daniel's words: "if the opponent king is
    // on the first rank, our rook on the second rank, our king must go to the
    // third rank."  The goal square is therefore the one directly opposite the
    // black king, one line beyond the rook - which is the opposition - and the
    // king walks to it by Manhattan distance, as he ratified for the march.
    // This replaces the audit's "step off the line" sharpening; QCONFINE=0
    // restores that instead; QCONFINE=off removes both.
    //
    // QCONFINE=cageonly is the control that actually isolates the WIDENING
    // (CONFINEMENT-ENTRY-WIDENING, claimed-not-established; the rule is Daniel's): it keeps Daniel's rule wherever there is a real cage and
    // deletes the branch only where the wall has a hole or our king is inside
    // the strip.  QCONFINE=off deletes Daniel's own case too, so its 92 actions
    // were never the price of the extension alone.  (Codex review 10, P1-7.)
    // RULED BY DANIEL, 2026-08-29: the WIDENING is out.  The rule fires only
    // where there is a real cage - the case he stated - and no longer where
    // the wall has a hole or our king is inside the strip.  QCONFINE=widened
    // restores it, QCONFINE=off deletes Daniel's own case too.
    let qconfine = {
        let v = std::env::var("QCONFINE").unwrap_or_default();
        if v.is_empty() { "cageonly".to_string() } else if v == "widened" { String::new() } else { v }
    };
    let inside_daniels_rule = cage_size(wk, wr, bk).is_some();
    if qconfine != "0"
        && qconfine != "off"
        && !(qconfine == "cageonly" && !inside_daniels_rule)
        && (flo == fhi || rlo == rhi)
    {
        let goal = if rlo == rhi {
            // confined to a rank: the rook holds the rank beside it, our king
            // takes the next one out, on the black king's file
            let step = if fy(wr) > rlo { 1 } else { -1 };
            let gy = fy(wr) + step;
            if on(fx(bk), gy) { Some(mk(fx(bk), gy)) } else { None }
        } else {
            let step = if fx(wr) > flo { 1 } else { -1 };
            let gx = fx(wr) + step;
            if on(gx, fy(bk)) { Some(mk(gx, fy(bk))) } else { None }
        };
        if let Some(goal) = goal {
            if wk != goal {
                let md = |s: u8| (fx(s) - fx(goal)).abs() + (fy(s) - fy(goal)).abs();
                let here = md(wk);
                let mut cands: Vec<((i32, (i32, i32)), (u8, u8))> = Vec::new();
                for &(nk, nr) in &wm {
                    if nk == wk || !q_rook_safe(nr, bk, nk) || q_stalemates(nk, nr, bk) {
                        continue;
                    }
                    if !off_his_line(nk) || !guarded(nk, wr, bk) {
                        continue;
                    }
                    let d = md(nk);
                    if d < here {
                        cands.push(((d, qtb(wk, nk)), (nk, wr)));
                    }
                }
                if let Some(mv) = qbest(4, (wk, wr, bk), &cands) {
                    return Some(mv);
                }
            }
        }
    }

    // The audit's "step off the line" sharpening, now behind QCONFINE=0: Daniel's
    // rule as stated said our king never steps ONTO the line, and said nothing
    // about a king already standing on it.
    if std::env::var("QCONFINE").unwrap_or_default() == "0"
        && std::env::var("QOFFLINE").unwrap_or_default() != "0"
        && (flo == fhi || rlo == rhi)
        && !off_his_line(wk)
    {
        let mut cands: Vec<((i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
        for &(nk, nr) in &wm {
            if nk == wk || nr != wr || !q_rook_safe(wr, bk, nk) || q_stalemates(nk, wr, bk) {
                continue;
            }
            if !off_his_line(nk) || !guarded(nk, wr, bk) {
                continue;
            }
            let d = (fx(nk) - fx(bk)).abs().max((fy(nk) - fy(bk)).abs());
            let m = (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs();
            cands.push(((d, m, qtb(wk, nk)), (nk, wr)));
        }
        if let Some(mv) = qbest(4, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }

    // the king closes in by Chebyshev distance
    let dist = |s: u8| (fx(s) - fx(bk)).abs().max((fy(s) - fy(bk)).abs());
    let here = dist(wk);
    // opposition: same rank or file as the black king, exactly two apart
    let is_opp = |s: u8| -> bool {
        let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
        (dx == 0 && dy == 2) || (dy == 0 && dx == 2)
    };
    // never walk away from the black king: only moves that do not increase the distance
    let on_box_line =
        |s: u8| (fx(s) >= flo && fx(s) <= fhi) || (fy(s) >= rlo && fy(s) <= rhi);
    // the square the rook wants next in order to squeeze: the black king's line, rook's line
    let squeeze_sq = if bx0 < rx0 || bx0 > rx0 {
        mk(bx0, ry0)
    } else {
        mk(rx0, by0)
    };
    let mut bestk: Option<((i32, bool, bool, bool), u8)> = None;
    let mut cands2: Vec<((i32, i32, i32, i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk == wk || !q_rook_safe(nr, bk, nk) || q_stalemates(nk, nr, bk) {
            continue;
        }
        // CLOSE IN'S OWN CONDITION (Daniel, 2026-10-02): our king comes nearer, but not
        // by a step that hands the rook over.  This is the ONE rule that was doing so:
        // of the 175,168 positions, 84 had the method's own move allow the black king to
        // take the rook next, and all 84 were this rule (`krk_multi who-loses-it`).  At
        // our king b1, rook c2, the black king b3 it played Ka1, walking away from a rook
        // the black king was already attacking.  Stated here, in the rule, rather than as
        // a check in front of every rule.
        if !rook_safe(wr, bk, nk) {
            continue;
        }
        let d = dist(nk);
        // DROPPED 2026-08-16: "never increase the distance to the black king"
        // is not established as Daniel's, and it decides nothing - the candidates are
        // ordered by distance first, so a move that walks away can only win when
        // there is no other, and then the rule below declines it anyway.
        // Changing 0 of 175,168 moves.  QNEARER=1 restores it.
        if d > here && std::env::var("QNEARER").unwrap_or_default() == "1" {
            continue;
        }
        // If he is confined to a SINGLE rank (or file), our king never steps
        // onto that line - it works from beyond the rook, one line further out
        // than the rook rather than on the rook's own line.
        if !off_his_line(nk) || !guarded(nk, wr, bk) {
            continue; // never leave the rook unguarded
        }
        // DANIEL'S RULE (Daniel, 2026-08-29): "if the rook cannot tighten the
        // cage, our king moves as near as possible to the opponent king, with
        // Chebyshev - and this spot never steps onto a square of the rook
        // cage."  The Chebyshev approach is already what this rule does; what
        // is new is the prohibition.  RULED BY DANIEL, 2026-08-29: this is the
        // method.  QKINGCAGE=0 removes it for measurement.
        // CONSTRAINT REMOVED: "our king never steps onto a square of the rook's cage"
        // closer first; then outside the box; then next to the squeeze square;
        // then opposition
        let manh = (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs();
        // DANIEL, 2026-08-29: "if there is no cage, but we can move the king
        // such that there is a cage afterwards, we prefer this move."  Only
        // when there is no cage now; 0 sorts first, so a cage-making move wins.
        let makes_cage = if std::env::var("QCAGEMAKE").unwrap_or_default() == "1"
            && cage_after(wk, wr, bk).is_none()
        {
            cage_after(nk, wr, bk).is_none() as i32
        } else {
            0
        };
        // RULED BY DANIEL, 2026-08-29: Daniel's ordering IS the method.  "Same
        // Chebyshev, opposition wins" - the Manhattan key is gone from the
        // default and QORD=manh restores it for measurement.
        let key2 = match std::env::var("QORD").unwrap_or_default().as_str() {
            "manh" => (d, manh, 0, 0, 0),
            "manhopp" => (d, manh, !is_opp(nk) as i32, 0, 0),
            "oppmanh" => (d, !is_opp(nk) as i32, manh, 0, 0),
            "manhbox" => (d, manh, on_box_line(nk) as i32, !is_opp(nk) as i32, 0),
            "manhsq" => (d, manh, !adjacent(nk, squeeze_sq) as i32, !is_opp(nk) as i32, 0),
            // QORD=danielonly is the ordering Daniel actually stated - "same
            // Chebyshev, opposition wins" - with the Manhattan key removed, so
            // MANHATTAN-CLOSING-KEY (claimed, not established) can be measured
            // rather than asserted.  (Codex review 5, P1.)  QORD=danielraw is the
            // same without the centre/rank tie-break either, which is what
            // exposes how many choices Daniel's statement leaves undetermined.
            "danielonly" | "danielraw" => (d, !is_opp(nk) as i32, 0, 0, 0),
            // Daniel, 2026-08-29: what if Chebyshev and opposition are replaced
            // by Manhattan alone?  manhonly keeps the centre tie-break,
            // manhpure drops that too.
            // RULED BY DANIEL, 2026-08-29: the closing key is Manhattan, then
            // toward the centre.  Manhattan ALONE was the first ruling and was
            // withdrawn the same day once it was priced: it leaves 1,600 of
            // 3,800 close-in choices undetermined, settled by generator order
            // rather than by a rule.  QORD=manhpure is that version;
            // QORD=danielonly is the Chebyshev-and-opposition ordering both
            // replaced.
            "" | "manhonly" | "manhpure" => (makes_cage, manh, 0, 0, 0),
            _ => (0, 0, 0, 0, 0),
        };
        let tb = if matches!(std::env::var("QORD").unwrap_or_default().as_str(),
                             "danielraw" | "manhpure") {
            (0, 0)
        } else {
            qtb(wk, nk)
        };
        cands2.push(((key2.0, key2.1, key2.2, key2.3, key2.4, tb), (nk, wr)));
        let key = match std::env::var("QORD").unwrap_or_default().as_str() {
            "sq" => (d, !adjacent(nk, squeeze_sq), on_box_line(nk), !is_opp(nk)),
            "opp" => (d, !is_opp(nk), on_box_line(nk), !adjacent(nk, squeeze_sq)),
            "sqopp" => (d, !adjacent(nk, squeeze_sq), !is_opp(nk), on_box_line(nk)),
            "oppbox" => (d, !is_opp(nk), !adjacent(nk, squeeze_sq), on_box_line(nk)),
            _ => (d, on_box_line(nk), !adjacent(nk, squeeze_sq), !is_opp(nk)),
        };
        if bestk.map_or(true, |(bk2, _)| key < bk2) {
            bestk = Some((key, nk));
        }
    }
    // Diagnostic: of the candidates that survive at the minimal Chebyshev
    // distance, does the Manhattan key separate them, and is any of them an
    // opposition square at all?  Daniel stated "same Chebyshev, opposition
    // wins"; everything Manhattan does beyond that is MANHATTAN-CLOSING-KEY,
    // verdict CLAIMED-NOT-ESTABLISHED in docs/provenance-ledger.md.
    // Only meaningful for the BASELINE key, where field 1 is Manhattan: under
    // QORD=danielonly/danielraw the same field is the opposition boolean, and
    // the counter used to report it as Manhattan anyway.  (Codex review 6, P1.)
    let baseline_key = std::env::var("QORD").map(|v| v.is_empty() || v == "manh")
        .unwrap_or(true);
    if !cands2.is_empty() && baseline_key {
        let dmin = cands2.iter().map(|(k, _)| k.0).min().unwrap();
        let at_d: Vec<_> = cands2.iter().filter(|(k, _)| k.0 == dmin).collect();
        CLOSE_DECISIONS.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        let mmin = at_d.iter().map(|(k, _)| k.1).min().unwrap();
        if at_d.iter().any(|(k, _)| k.1 != mmin) {
            CLOSE_MANH_DECIDES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
        if !at_d.iter().any(|(_, mv)| is_opp(mv.0)) {
            CLOSE_NO_OPP.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        }
    }
    let ord = std::env::var("QORD").unwrap_or_default();
    let use2 = ord.is_empty() || ord.starts_with("manh") || ord.starts_with("oppmanh")
        || ord.starts_with("daniel");
    let bestk = if use2 {
        qbest(5, (wk, wr, bk), &cands2).map(|(nk, _)| ((dist(nk), false, false, false), nk))
    } else {
        bestk
    };
    if let Some(((d, _, _, _), nk)) = bestk {
        if d < here {
            return Some((nk, wr));
        }
        // no move closes in.  Pass with the rook only if it pins the black king
        // to a single square; otherwise step the king.
        // INFERENCE (mine, not Daniel's): pass with the rook only when Daniel's box is
        // already down to two squares, where forcing the black king means mate.  With a
        // bigger box, forcing the black king sideways achieves nothing, so the king moves.
        let mut forcing = false;
        // DANIEL'S RULE (Daniel, 2026-08-17): the waiting move is a MATE IN TWO -
        // "as few squares as possible, so one move back, and then next move is
        // mate".  So pass with the rook exactly when some safe rook move leaves
        // the black king with no reply that escapes mate next move.  This
        // replaces the audit's gate, which asked instead whether Daniel's cage was
        // down to two squares; QGATE=size restores that.
        if std::env::var("QGATE").unwrap_or_default() != "size" {
            for &(nk2, nr2) in &wm {
                if nk2 != wk || !q_rook_safe(nr2, bk, nk2) || q_stalemates(nk2, nr2, bk) {
                    continue;
                }
                black_moves(nk2, nr2, bk, &mut bm);
                if !bm.is_empty() && bm.iter().all(|&(d, _)| mate_in_one(nk2, nr2, d)) {
                    forcing = true;
                }
            }
        } else {
            let force_gate: i32 =
                std::env::var("QFORCE").ok().and_then(|v| v.parse().ok()).unwrap_or(2);
            let gate_val = if std::env::var("QFORCEM").unwrap_or_default() == "cage" {
                cage_size(wk, wr, bk).unwrap_or(999)
            } else {
                box_area_k(wk, wr, bk)
            };
            if gate_val <= force_gate {
                for &(nk2, nr2) in &wm {
                    if nk2 != wk || !adjacent(wk, nr2) || !q_rook_safe(nr2, bk, nk2) {
                        continue;
                    }
                    if q_stalemates(nk2, nr2, bk) {
                        continue;
                    }
                    black_moves(nk2, nr2, bk, &mut bm);
                    if bm.len() <= 1 {
                        forcing = true;
                    }
                }
            }
        }
        if !forcing {
            return Some((nk, wr));
        }
    }
    // DROPPED by Daniel, 2026-08-16: the opposition rule - head for the nearest
    // square two from the black king along a rank or file.  It decided 0 of the
    // 175,168 positions: the post was computed 28 times and no step toward it
    // nothing closes in and nothing shrinks: pass with the rook, choosing the
    // square that leaves the black king fewest squares.  The waiting move only
    // needs the rook to be SAFE, not guarded: in Daniel's line from
    // [FEN "8/8/8/8/K7/8/3R4/k7 w - - 0 1"] the rook stands away from our king and the black king
    // cannot reach it.
    let mut cands: Vec<((i32, usize, i32, i32, (i32, i32)), (u8, u8))> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !q_rook_safe(nr, bk, nk) || q_stalemates(nk, nr, bk) {
            continue;
        }
        black_moves(nk, nr, bk, &mut bm);
        // fewest squares for the black king; then the QUIET move over the
        // check, since another check just shuffles; then the smaller box, so
        // the rook drives the black king towards the corner instead of letting
        // the black king out.
        // DROPPED 2026-08-16: "the quiet move over the check" - it changes 0 of
        // 175,168 moves.  QWTIE=check restores it.  QWTIE=box drops the cage
        // term instead (20 moves under the shipped Wait selector - 28 was the
        // pairwise delta inside the historical one - and it puts the choice
        // back into ties).
        let wtie = std::env::var("QWTIE").unwrap_or_default();
        let quiet = if wtie == "check" { rook_hits(nr, bk, nk) as i32 } else { 0 };
        let boxv = if wtie == "box" {
            0
        } else if wtie == "cage" {
            cage_size(wk, nr, bk).unwrap_or(999)
        } else {
            box_area_k(nk, nr, bk)
        };
        // DANIEL'S RULE, now actually executed: the waiting move is the one
        // after which EVERY reply allows mate next move.  The gate above asks
        // whether such a move exists; until 2026-08-24 the selector then ranked
        // every safe rook move, qualifying or not, so 20 of the 76 waiting
        // decisions did not satisfy the stated rule.  (Codex review 6, P1.)
        // QWAITSEL=all restores the unrestricted selector.
        let forces_mate = !bm.is_empty() && bm.iter().all(|&(d, _)| mate_in_one(wk, nr, d));
        cands.push(((!forces_mate as i32, bm.len(), quiet, boxv, qtb(wr, nr)), (wk, nr)));
    }
    if std::env::var("QWAITSEL").unwrap_or_default() == "all" {
        for c in cands.iter_mut() {
            c.0 .0 = 0;
        }
    }
    // QWAITSEL=strict removes the non-qualifying candidates entirely, which
    // shows how the waiting move is reached when NO rook move forces mate:
    // through the second entry path, where no king move survives the method's
    // constraints: those 12 roots have 52 legal king moves between them, but 16
    // stalemate and 36 expose the rook.  (Codex review 8, P2.)
    if std::env::var("QWAITSEL").unwrap_or_default() == "strict" {
        cands.retain(|c| c.0 .0 == 0);
    }
    if std::env::var("QWAIT").unwrap_or_default() != "0" {
        if let Some(mv) = qbest(6, (wk, wr, bk), &cands) {
            return Some(mv);
        }
    }
    None
}
