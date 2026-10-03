//! Half-board method: `docs/krk-half-board-method.md`.
//! Only the KRK core is shared with other methods. Calculations use a normalised
//! north frame: the rook holds a horizontal fence and Black is above it.
//! `daniel_cfg` selects the method's controller settings; other `Cfg` values
//! support diagnostics. Complete allowed choices and the held axis are measured
//! by `krk_multi`.

use crate::core::*;

#[derive(Clone, Copy, PartialEq)]
pub enum Walk {
    Post,
    King,
}

/// Controller and diagnostic policy options.
#[derive(Clone, Copy)]
pub struct Cfg {
    pub walk: Walk,

    /// evade only when the rook is attacked *and* undefended (else: whenever attacked)
    pub evade_undefended_only: bool,

    /// allow the checking advance from any fence rank, not only from bk.y-1
    pub push_any_distance: bool,

    /// king may cross the fence (needed once Black retreats deep)
    pub king_may_enter_cage: bool,

    /// Allow a rook waiting slide when no other rule applies.
    pub rook_wait: bool,

    /// On the shadow rank one file away, pass with the rook.
    pub tempo: bool,

    /// Reject a selected move that stalemates.
    pub avoid_stalemate: bool,

    /// Use the `daniel2` controller.
    pub daniel2: bool,

    /// on a pass, send the rook to the far end rather than one square away
    pub pass_far: bool,

    /// pass to the far end when the black king is within this many files of
    /// the rook, otherwise nudge it one square
    pub pass_threshold: i32,

    /// approach with a straight step instead of a diagonal one
    pub approach_straight: bool,

    /// Use the `entry4` entry selector.
    pub entry4: bool,

    /// on an edge, head for the corner before looking for a farther edge square
    pub corner_first: bool,

    /// Use the geometric edge-mate selector.
    pub edge_mate: bool,

    /// keep a one-file shift when the king is between rook and black king
    pub shifted: bool,

    /// align files only on the final approach step
    pub align_last: bool,

    /// pass to the far end when the black king is between rook and king
    pub pass_between: bool,

    /// never go to the black king's file; stand beside the black king and herd the black king to an edge
    pub herd: bool,

    /// during the march, step onto the black king's file only as distant opposition
    pub distant_opp: bool,

    /// build a cage at once whenever one is available
    pub cage_now: bool,

    /// when already caged, tighten to a strictly smaller cage
    pub tighten: bool,

    /// post on the far side when the rook is exactly two lines from the black king
    pub far_side_at_two: bool,

    /// post on the far side when the rook is at least two lines from Black
    pub far_side_from_two: bool,

    /// waiting-move tie-break: nearest to the rook instead of farthest
    pub tie_near_rook: bool,

    /// judge rook reachability by whether our king separates it from Black
    pub broad_reach: bool,

    /// Keep the waiting move on the same side.
    pub never_cross: bool,

    /// Use the knight-distance king post outside the fence.
    pub knight_post: bool,

    /// Prefer a farther corner before building a cage.
    pub corner_before_cage: bool,

    /// fire the corner mate ahead of the ordinary rules
    pub mate_first: bool,

    /// internal: drop stalemating squares from the rules' own choices
    pub no_stale_inner: bool,

    /// if the chosen corner is blocked, take the other one
    pub other_corner: bool,

    /// go to a further corner before trying to cage
    pub far_corner_first: bool,

    /// use Manhattan distance rather than Chebyshev for "further"
    pub manhattan: bool,

    /// q6: when the rook's advance square is attacked, throw the rook to the
    /// other end of the fence instead
    pub q6: bool,

    /// re-cut perpendicular whenever it leaves a strictly tighter cage
    pub recut_tighter: bool,

    /// allow a protected advance: the rook may squeeze onto a square next to
    /// the black king when White's king defends it
    pub protected: bool,

    /// Exclude king steps onto the rook fence.
    pub king_off_fence: bool,

    /// Keep the rook at least two files from Black.
    pub keep_away: bool,

    /// Keep the fence immediately behind Black, including quiet advances.
    pub squeeze: bool,
}

impl Default for Cfg {
    fn default() -> Self {
        Cfg {
            walk: Walk::Post,
            evade_undefended_only: true,
            push_any_distance: true,
            king_may_enter_cage: true,
            rook_wait: false,
            tempo: false,
            avoid_stalemate: false,
            keep_away: false,
            king_off_fence: false,
            daniel2: false,
            pass_far: false,
            pass_threshold: -1,
            approach_straight: false,
            q6: false,
            entry4: false,
            corner_first: false,
            edge_mate: false,
            shifted: false,
            align_last: false,
            pass_between: false,
            herd: false,
            distant_opp: false,
            cage_now: false,
            tighten: false,
            far_side_at_two: false,
            far_side_from_two: false,
            tie_near_rook: false,
            broad_reach: false,
            never_cross: false,
            knight_post: false,
            corner_before_cage: false,
            mate_first: false,
            no_stale_inner: false,
            other_corner: false,
            far_corner_first: false,
            manhattan: false,
            recut_tighter: false,
            protected: false,
            squeeze: false,
        }
    }
}

pub static LAST_HRULE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(usize::MAX);

#[inline]

/// Labels for the controller return-site IDs, including diagnostic-only branches.
pub fn hrule_name(id: usize) -> &'static str {

    match id {
        usize::MAX => "ENTRY (no cage yet): see composed()",
        0 | 1 => "0/1 stalemate retry: the same rules, stalemating squares removed",
        2 => "2  evade: the black king attacks the rook -> the other end of the fence",
        3 => "3  squeeze: the rook drops to the rank behind the black king",
        4 => "4  q6: the advance square is attacked -> the other end of the fence",
        5 => "5  check: the black king stepped onto our file -> the rook checks",
        6 => "6  the check would hang -> the other end of the fence",
        7 => "7  march: distant opposition step (--distant-opp)",
        8 => "8  march: the knight square, QOPPOK reading (unverified)",
        9 => "9  in post at the knight square: pass with the rook",
        10 => "10 march: the king walks to the knight square",
        11 => "11 cannot close in: pass with the rook",
        12 => "12 knight-post: check (unverified)",
        13 => "13 knight-post: the check would hang (unverified)",
        14 => "14 knight-post: in post, pass (unverified)",
        15 => "15 knight-post: step toward the post (unverified)",
        16 => "16 knight-post: cannot close in, pass (unverified)",
        17 => "17 walk: one rank forward, closing the file (unverified)",
        18 => "18 check: kings opposite and the square ahead is safe (unverified)",
        19 => "19 the check would hang -> the other end (unverified)",
        20 => "20 no move (blocked step) (unverified)",
        21 => "21 pass with the rook along the fence (unverified)",
        22 => "22 follow the black king toward the edge (unverified)",
        23 => "23 no move (unverified)",
        24 => "24 entry: edge mate, --mate-first (unverified)",
        25 => "25 entry: edge mate after a stalemate (unverified)",
        26 => "26 entry: stalemate fallback (unverified)",

        27 => "27 composed: TIGHTEN to a strictly smaller cage",

        28 => "28 (unused: no return site carries this id)",

        29 => "29 entry: corner to corner - rook flight, creates no COMPOSED half-board cage",
        30 => "30 entry: CAGE-NOW - rook to a non-capturable square that cages",
        31 => "31 entry: no move (entry4 disabled) (unverified)",
        32 => "32 entry: ENTRY4 - free line, edge, corner, cage",
        33 => "33 entry: corner to corner (unverified)",
        34 => "34 entry: corner to corner, entry4 branch (unverified)",
        35 => "35 entry: far corner first (unverified)",
        36 => "36 entry: cage-now, entry4 branch (unverified)",
        37 => "37 entry: ENTRY4 (corner branch)",
        38 => "38 entry: far corner (unverified)",
        39 => "39 entry: cage-now (unverified)",
        40 => "40 entry: cage-now, fallback (unverified)",
        41 => "41 entry: far corner, fallback (unverified)",
        42 => "42 entry: ENTRY4 (no corner)",
        43 => "43 entry: entry3, legacy (unverified)",
        44 => "44 mate in one, ahead of everything",
        _ => "unnamed branch",
    }
}

/// Record the controller return-site ID before returning its selected move.
pub fn hr(id: usize, m: Option<(u8, u8)>) -> Option<(u8, u8)> {
    LAST_HRULE.store(id, std::sync::atomic::Ordering::Relaxed);
    m
}

/// Half-board controller in the north frame; returns None when no branch supplies a move.
pub fn daniel2(wk: u8, wr: u8, bk: u8, c: Cfg) -> Option<(u8, u8)> {
    if c.avoid_stalemate {

        let mut c2 = c;
        c2.avoid_stalemate = false;
        if let Some((nk, nr)) = daniel2(wk, wr, bk, c2) {
            if !stalemates(nk, nr, bk) {
                return hr(0, Some((nk, nr)));
            }
        }
        let mut c3 = c;
        c3.avoid_stalemate = false;
        c3.no_stale_inner = true;
        return hr(1, daniel2(wk, wr, bk, c3));
    }
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let (wx, wy) = (fx(wk), fy(wk));

    let fence_choices = |_away_from: i32| -> Vec<u8> {
        let mut v = Vec::new();
        for dir in [-1i32, 1] {
            let mut x = rx + dir;
            while on(x, ry) {
                let s = mk(x, ry);
                if s == wk || s == bk {
                    break;
                }
                if rook_safe(s, bk, wk) && !(c.no_stale_inner && stalemates(wk, s, bk)) {
                    v.push(s);
                }
                x += dir;
            }
        }

        let raw = std::env::var("QWCTRL").unwrap_or_default() == "raw";

        if !raw {
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
        }

        if !raw && std::env::var("QFENCETB").unwrap_or_default() != "0" {
            let to_centre = |sq: u8| (2 * fx(sq) - 7).abs();
            v.sort_by_key(|&s| (-((fx(s) - bx).abs()), to_centre(s)));
        }

        if let Some(&f) = v.first() {
            let full = |sq: u8| (-((fx(sq) - bx).abs()), (2 * fx(sq) - 7).abs());
            let flat = |sq: u8| (-((fx(sq) - bx).abs()), 0);

            let n = if raw {
                v.len()
            } else if std::env::var("QFENCETB").unwrap_or_default() != "0" {
                let k = full(f);
                v.iter().filter(|&&s| full(s) == k).count()
            } else {
                let k = flat(f);
                v.iter().filter(|&&s| flat(s) == k).count()
            };
            htie(2, n);
        }
        v
    };

    {
        use std::sync::atomic::Ordering::Relaxed;
        PRED_CONSULT.fetch_add(1, Relaxed);
        let ev = adjacent(wr, bk) && (!adjacent(wr, wk) || !c.evade_undefended_only);
        let q6p = ry < by - 1 && {
            let dest = mk(rx, by - 1);
            let mut clear = dest != wk && dest != bk;
            for y in (ry + 1)..(by - 1) {
                let sq = mk(rx, y);
                if sq == wk || sq == bk {
                    clear = false;
                }
            }
            c.q6 && !(clear && rook_safe(dest, bk, wk))
        };
        let ch = c.herd && wx == bx && wy == by - 2;
        if ev { PRED_EVADE.fetch_add(1, Relaxed); }
        if q6p { PRED_Q6.fetch_add(1, Relaxed); }
        if ch { PRED_CHECK.fetch_add(1, Relaxed); }
        if ev && ch { PRED_EV_CH.fetch_add(1, Relaxed); }
        if ev && q6p { PRED_EV_Q6.fetch_add(1, Relaxed); }
        if q6p && ch { PRED_Q6_CH.fetch_add(1, Relaxed); }
    }

    if adjacent(wr, bk) && (!adjacent(wr, wk) || !c.evade_undefended_only) {
        if c.herd && wx == bx && wy == by - 2 {
            use std::sync::atomic::Ordering::Relaxed;
            CHECK_EVADE_BOTH.fetch_add(1, Relaxed);
            let dest = mk(rx, by);
            let mut clear = dest != wk && dest != bk && rx != bx;
            for y in (ry + 1)..by {
                let sq = mk(rx, y);
                if sq == wk || sq == bk {
                    clear = false;
                }
            }
            if !(clear && rook_safe(dest, bk, wk)) {
                CHECK_EVADE_UNSAFE.fetch_add(1, Relaxed);
            }
        }
        let mut v = fence_choices(rx);
        v.sort_by_key(|&s| -((fx(s) - bx).abs()));
        return hr(2, v.first().map(|&s| (wk, s)));
    }

    if ry < by - 1 {
        let dest = mk(rx, by - 1);
        let mut clear = dest != wk && dest != bk;
        for y in (ry + 1)..(by - 1) {
            let s = mk(rx, y);
            if s == wk || s == bk {
                clear = false;
            }
        }

        if clear && rook_safe(dest, bk, wk) && std::env::var("QSQUEEZE").unwrap_or_default() == "1" {
            return hr(3, Some((wk, dest)));
        }
        if c.q6 {
            {
                use std::sync::atomic::Ordering::Relaxed;
                if clear && rook_safe(dest, bk, wk) {
                    Q6_CLEAR_SAFE.fetch_add(1, Relaxed);
                } else if !clear {
                    Q6_BLOCKED.fetch_add(1, Relaxed);
                } else {
                    Q6_ATTACKED.fetch_add(1, Relaxed);
                }
            }

            if clear && rook_safe(dest, bk, wk)
                && std::env::var("QQ6GATE").unwrap_or_default() != "0"
            {

            } else {

            let mut v = fence_choices(rx);
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
            if let Some(&d) = v.first() {
                return hr(4, Some((wk, d)));
            }
            }
        }
    }

    if c.herd {

        if wx == bx && wy == by - 2 {
            let dest = mk(rx, by);
            let mut clear = dest != wk && dest != bk && rx != bx;
            for y in (ry + 1)..by {
                let sq = mk(rx, y);
                if sq == wk || sq == bk {
                    clear = false;
                }
            }
            if clear && rook_safe(dest, bk, wk) {
                return hr(5, Some((wk, dest)));
            }
            let mut v = fence_choices(rx);
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
            return hr(6, v.first().map(|&s| (wk, s)));
        }

        if c.distant_opp {
            let mut best: Option<u8> = None;
            for dy in -1..=1 {
                for dx in -1..=1 {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (x, y) = (wx + dx, wy + dy);

                    if !on(x, y) || y != wy + 1 || y >= ry || x != bx || y > by - 3 {
                        continue;
                    }
                    let d = mk(x, y);
                    if d == wr || d == bk || adjacent(d, bk) || !rook_safe(wr, bk, d) {
                        continue;
                    }
                    if stalemates(d, wr, bk) {
                        continue;
                    }
                    if best.map_or(true, |t| fy(d) > fy(t)) {
                        best = Some(d);
                    }
                }
            }
            if let Some(d) = best {
                return hr(7, Some((d, wr)));
            }
        }

        let ty = if std::env::var("QPOST").unwrap_or_default() == "fence" {
            (ry - 1).max(0)
        } else {
            (by - 2).max(0)
        };

        let gap = (rx - bx).abs();
        let flip = (c.far_side_at_two && gap == 2) || (c.far_side_from_two && gap >= 2);

        let toward: i32 = match std::env::var("QSIDE").unwrap_or_default().as_str() {
            "rook" => if rx < bx { -1 } else { 1 },
            "short" => if (7 - bx) < bx { 1 } else { -1 },
            _ => if (7 - bx) > bx { 1 } else { -1 },
        };
        let pref: i32 = if flip { -toward } else { toward };
        let legal_king = |d: u8| -> bool {
            d != wr && d != bk && !adjacent(d, bk) && rook_safe(wr, bk, d) && !stalemates(d, wr, bk)
        };
        let mut target: Option<u8> = None;
        for s in [pref, -pref] {
            let tx = bx + s;
            if !(0..8).contains(&tx) {
                continue;
            }
            let t = mk(tx, ty);
            if target.is_none() {
                target = Some(t);
            }

            if std::env::var("QTARGET").unwrap_or_default() != "hop" {
                break;
            }
            if adjacent(wk, t) && legal_king(t) {
                target = Some(t);
                break;
            }
        }

        if matches!(std::env::var("QAPPROACH").unwrap_or_default().as_str(), "manh" | "cheb")
            && fy(wk) != (ry - 1).max(0)
        {

            let cheb = std::env::var("QAPPROACH").unwrap_or_default() == "cheb";
            let md = |s: u8| {
                let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
                if cheb { dx.max(dy) } else { dx + dy }
            };
            let mut tie = 0usize;
            let mut best: Option<(i32, u8)> = None;
            for dy in -1..=1 {
                for dx in -1..=1 {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (x, y) = (wx + dx, wy + dy);
                    if !on(x, y) || y >= ry {
                        continue;
                    }
                    let d = mk(x, y);
                    if !legal_king(d) {
                        continue;
                    }

                    if std::env::var("QOPPOK").unwrap_or_default() != "1" {
                        let (ddx, ddy) = ((fx(d) - fx(bk)).abs(), (fy(d) - fy(bk)).abs());
                        if (ddx == 0 && ddy == 2) || (ddy == 0 && ddx == 2) {
                            continue;
                        }
                    }
                    let sc = md(d);
                    match best {
                        Some((b, _)) if sc == b => tie += 1,
                        Some((b, _)) if sc < b => { best = Some((sc, d)); tie = 0; }
                        None => { best = Some((sc, d)); tie = 0; }
                        _ => {}
                    }
                }
            }
            if let Some((_, d)) = best {
                APPROACH_FIRES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                if tie > 0 {
                    APPROACH_TIES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                }
                return hr(8, Some((d, wr)));
            }
        }

        let target = if std::env::var("QPOST").unwrap_or_default() == "de"
            && fy(wk) != (ry - 1).max(0)
        {
            let r = (ry - 1).max(0);
            let d_sq = mk(3, r);
            let e_sq = mk(4, r);
            let md = |t: u8| (fx(wk) - fx(t)).abs() + (fy(wk) - fy(t)).abs();
            Some(if md(d_sq) <= md(e_sq) { d_sq } else { e_sq })
        } else {
            target
        };
        let target = target?;
        if wk == target {
            return hr(9, waiting_move(wk, wr, bk, &fence_choices(rx), c.tie_near_rook, c.broad_reach, c.never_cross));
        }
        let dist = |s: u8| (fx(s) - fx(target)).abs() + (fy(s) - fy(target)).abs();
        let here = dist(wk);
        let mut best: Option<(u8, i32)> = None;
        let mut march: Vec<i32> = Vec::new();
        for dy in -1..=1 {
            for dx in -1..=1 {
                if dx == 0 && dy == 0 {
                    continue;
                }
                let (x, y) = (wx + dx, wy + dy);
                if !on(x, y) || y >= ry {
                    continue;
                }
                let d = mk(x, y);

                if !legal_king(d) {
                    continue;
                }
                if x == bx && std::env::var("QFILE").unwrap_or_default() == "ban" {
                    continue;
                }
                let sc = dist(d);
                if sc < here {
                    march.push(sc);
                }
                if sc < here && best.map_or(true, |(_, b)| sc < b) {
                    best = Some((d, sc));
                }
            }
        }
        if let Some(m) = march.iter().min().copied() {
            htie(3, march.iter().filter(|&&s| s == m).count());
        }
        if let Some((d, _)) = best {
            return hr(10, Some((d, wr)));
        }
        return hr(11, waiting_move(wk, wr, bk, &fence_choices(rx), c.tie_near_rook, c.broad_reach, c.never_cross));
    }

    if c.knight_post {

        if wx == bx && wy == by - 2 {
            let dest = mk(rx, by);
            let mut clear = dest != wk && dest != bk && rx != bx;
            for y in (ry + 1)..by {
                let sq = mk(rx, y);
                if sq == wk || sq == bk {
                    clear = false;
                }
            }
            if clear && rook_safe(dest, bk, wk) {
                return hr(12, Some((wk, dest)));
            }

            let mut v = fence_choices(rx);
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
            return hr(13, v.first().map(|&s| (wk, s)));
        }
        let side = if rx < bx { -1 } else { 1 };
        let mut tx = bx + side;
        if !(0..8).contains(&tx) {
            tx = bx - side;
        }
        let target = mk(tx.clamp(0, 7), ry - 1);
        if wk == target {

            return hr(14, waiting_move(wk, wr, bk, &fence_choices(rx), c.tie_near_rook, c.broad_reach, c.never_cross));
        }

        let dist = |s: u8| (fx(s) - fx(target)).abs() + (fy(s) - fy(target)).abs();
        let here = dist(wk);
        let mut best: Option<(u8, i32)> = None;
        for dy in -1..=1 {
            for dx in -1..=1 {
                if dx == 0 && dy == 0 {
                    continue;
                }
                let (x, y) = (wx + dx, wy + dy);
                if !on(x, y) {
                    continue;
                }
                let d = mk(x, y);
                if d == wr || d == bk || adjacent(d, bk) || !rook_safe(wr, bk, d) {
                    continue;
                }
                if y >= ry {
                    continue;
                }
                let sc = dist(d);
                if sc < here && best.map_or(true, |(_, b)| sc < b) {
                    best = Some((d, sc));
                }
            }
        }
        if let Some((d, _)) = best {
            return hr(15, Some((d, wr)));
        }

        return hr(16, waiting_move(wk, wr, bk, &fence_choices(rx), c.tie_near_rook, c.broad_reach, c.never_cross));
    }

    if wy < by - 2 {

        let between = (rx < wx && wx < bx) || (bx < wx && wx < rx);

        let last_step = wy + 1 == by - 2;
        let want_off = if c.shifted && (between || (c.align_last && !last_step)) {
            1
        } else {
            0
        };
        let nx = if c.approach_straight || (wx - bx).abs() <= want_off {
            wx
        } else {
            wx + (bx - wx).signum()
        };
        let d = mk(nx, wy + 1);
        if d != wr && d != bk && !adjacent(d, bk) && rook_safe(wr, bk, d)
            && !(c.no_stale_inner && stalemates(d, wr, bk)) {
            return hr(17, Some((d, wr)));
        }
        return None;
    }

    let off = (wx - bx).abs();
    if off == 0 {

        let dest = mk(rx, by);
        let mut clear = dest != wk && dest != bk && rx != bx;
        for y in (ry + 1)..by {
            let s = mk(rx, y);
            if s == wk || s == bk {
                clear = false;
            }
        }
        if clear && rook_safe(dest, bk, wk) {
            return hr(18, Some((wk, dest)));
        }
        if c.q6 {
            let mut v = fence_choices(rx);
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
            if let Some(&d) = v.first() {
                return hr(19, Some((wk, d)));
            }
        }
        return hr(20, None);
    } else if off == 1 {

        let mut v = fence_choices(rx);
        if c.pass_between {

            let glued = by == ry + 1;
            let black_between =
                glued && ((rx < bx && bx < wx) || (wx < bx && bx < rx));
            if black_between {

                v.sort_by_key(|&s| (-((fx(s) - rx).abs()), -((fx(s) - bx).abs())));
            } else {
                v.sort_by_key(|&s| ((fx(s) - rx).abs(), -((fx(s) - bx).abs())));
            }
        } else if c.pass_threshold >= 0 && (rx - bx).abs() > c.pass_threshold {
            v.sort_by_key(|&s| ((fx(s) - rx).abs(), -((fx(s) - bx).abs())));
        }

        PASS_FIRES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        if v.len() >= 2 {
            let k = |s: u8| {
                if c.pass_between {
                    let glued = by == ry + 1;
                    let bb = glued && ((rx < bx && bx < wx) || (wx < bx && bx < rx));
                    if bb { (-((fx(s) - rx).abs()), -((fx(s) - bx).abs())) }
                    else { ((fx(s) - rx).abs(), -((fx(s) - bx).abs())) }
                } else { ((fx(s) - rx).abs(), -((fx(s) - bx).abs())) }
            };
            let best = v.iter().map(|&s| k(s)).min().unwrap();
            let n = v.iter().filter(|&&s| k(s) == best).count();
            if n > 1 {
                PASS_TIES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                if std::env::var("QPASSDUMP").is_ok() {
                    eprintln!("PASSTIE {}", fen(wk, wr, bk, true));
                }
            }
        }
        return hr(21, v.first().map(|&s| (wk, s)));
    } else {

        let d = mk(wx + (bx - wx).signum(), wy);
        if d != wr && d != bk && !adjacent(d, bk) && rook_safe(wr, bk, d)
            && !(c.no_stale_inner && stalemates(d, wr, bk)) {
            return hr(22, Some((d, wr)));
        }
        return hr(23, None);
    }
}

pub static PRED_CONSULT: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PRED_EVADE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PRED_Q6: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PRED_CHECK: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PRED_EV_CH: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PRED_EV_Q6: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PRED_Q6_CH: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static Q6_CLEAR_SAFE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static Q6_BLOCKED: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static Q6_ATTACKED: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub static CHECK_EVADE_BOTH: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static CHECK_EVADE_UNSAFE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub const HN: usize = 6;

/// One past the largest return-site ID; distinct from the tie-counter count HN.
pub const HRULE_IDS: usize = 45;
pub static HFIRES: [std::sync::atomic::AtomicUsize; HN] =
    [const { std::sync::atomic::AtomicUsize::new(0) }; HN];
pub static HTIES: [std::sync::atomic::AtomicUsize; HN] =
    [const { std::sync::atomic::AtomicUsize::new(0) }; HN];
pub static HNAMES: [&str; HN] = [
    "which orientation: the cage to work in",
    "tighten: which smaller cage",
    "the rook's end of the fence",
    "the march: which king step",
    "entry: which cage-now square",
    "entry: which corner to run to",
];

/// Count a decision and whether its winning key leaves multiple candidates.
pub fn htie(slot: usize, tied: usize) {
    HFIRES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    if tied > 1 {
        HTIES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    }
}

pub static PASS_FIRES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PASS_TIES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static APPROACH_FIRES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static APPROACH_TIES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

/// Controller configuration for the half-board method.
pub fn daniel_cfg() -> Cfg {
    let mut c = Cfg::default();
    c.daniel2 = true;
    c.evade_undefended_only = false;
    c.q6 = true;

    c.manhattan = true;

    c.entry4 = true;

    c.herd = true;

    c.cage_now = true;
    c.tighten = true;

    c
}

pub fn waiting_move(wk: u8, wr: u8, bk: u8, choices: &[u8], tie_near_rook: bool, broad: bool, never_cross: bool) -> Option<(u8, u8)> {
    let (rx, bx, wx) = (fx(wr), fx(bk), fx(wk));
    let mut v: Vec<u8> = choices.to_vec();

    let attack_proof = |dest: u8| -> bool {
        let mut bm = Vec::new();
        black_moves(wk, dest, bk, &mut bm);
        !bm.iter().any(|&(d, _)| adjacent(dest, d))
    };
    let reachable = if broad {
        !((rx < wx && wx < bx) || (bx < wx && wx < rx))
    } else {
        (wx < bx && bx < rx) || (rx < bx && bx < wx)
    };

    let qwctrl = std::env::var("QWCTRL").unwrap_or_default();

    let second = |s: u8| match qwctrl.as_str() {
        "1" | "raw" => 0,
        "inv" => (fx(s) - bx).abs(),
        _ => -((fx(s) - bx).abs()),
    };
    if never_cross {

        v.sort_by_key(|&s| ((fx(s) - rx).abs(), second(s)));
        return v.first().map(|&s| (wk, s));
    }
    if reachable != tie_near_rook {
        let drop_ap = std::env::var("QPASSTB").unwrap_or_default() == "0";
        v.sort_by_key(|&s| {
            (
                if drop_ap { false } else { !attack_proof(s) },
                second(s),
                -((fx(s) - rx).abs()),
            )
        });
    } else {
        v.sort_by_key(|&s| ((fx(s) - rx).abs(), second(s)));
    }

    if v.len() >= 2 {

        let drop_ap = std::env::var("QPASSTB").unwrap_or_default() == "0";
        let k = |s: u8| ((fx(s) - rx).abs(), second(s));
        let kk = |s: u8| (if drop_ap { false } else { !attack_proof(s) },
                          second(s), -((fx(s) - rx).abs()));
        let n = if reachable != tie_near_rook {
            let b = v.iter().map(|&s| kk(s)).min().unwrap();
            v.iter().filter(|&&s| kk(s) == b).count()
        } else {
            let b = v.iter().map(|&s| k(s)).min().unwrap();
            v.iter().filter(|&&s| k(s) == b).count()
        };
        PASS_FIRES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
        if n > 1 {
            PASS_TIES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            if std::env::var("QPASSDUMP").is_ok() {
                eprintln!("PASSTIE {}", fen(wk, wr, bk, true));
            }
        }
    }
    v.first().map(|&s| (wk, s))
}

pub fn fence_slides(wk: u8, wr: u8, bk: u8, out: &mut Vec<(u8, u8)>) {
    let ry = fy(wr);
    let mut sqs: Vec<u8> = Vec::new();
    for dir in [-1i32, 1] {
        let mut x = fx(wr) + dir;
        while on(x, ry) {
            let s = mk(x, ry);
            if s == wk || s == bk {
                break;
            }
            if rook_safe(s, bk, wk) {
                sqs.push(s);
            }
            x += dir;
        }
    }
    sqs.sort_by_key(|&s| -((fx(s) - fx(bk)).abs()));
    for s in sqs {
        out.push((wk, s));
    }
}

/// Alternative diagnostic controller in the north frame.
pub fn controller(wk: u8, wr: u8, bk: u8, c: Cfg) -> Option<(u8, u8)> {
    if c.daniel2 {
        return daniel2(wk, wr, bk, c);
    }
    let mut cands: Vec<(u8, u8)> = Vec::with_capacity(16);
    gen_candidates(wk, wr, bk, c, &mut cands);
    for &(nk, nr) in &cands {
        if c.avoid_stalemate && stalemates(nk, nr, bk) {
            continue;
        }
        return Some((nk, nr));
    }
    None
}

/// Diagnostic controller candidates in rule order, best square first.
pub fn gen_candidates(wk: u8, wr: u8, bk: u8, c: Cfg, out: &mut Vec<(u8, u8)>) {
    gen_tagged(wk, wr, bk, c, out, &mut Vec::new())
}

/// Diagnostic candidates with rule labels, using the same order as `gen_candidates`.
pub fn gen_tagged(wk: u8, wr: u8, bk: u8, c: Cfg, out: &mut Vec<(u8, u8)>, tags: &mut Vec<&'static str>) {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    debug_assert!(ry < by);

    let in_opposition = fx(wk) == bx && fy(wk) == by - 2;
    if in_opposition && rx != bx {
        let fence_adjacent = ry == by - 1;
        if c.push_any_distance || fence_adjacent {

            let mut clear = true;
            for y in (ry + 1)..by {
                let s = mk(rx, y);
                if s == wk || s == bk {
                    clear = false;
                    break;
                }
            }
            let dest = mk(rx, by);
            if clear && dest != wk && dest != bk && rook_safe(dest, bk, wk) {
                out.push((wk, dest));
                tags.push("CHECK");
            }
        }
    }

    let attacked = adjacent(wr, bk);
    let defended = adjacent(wr, wk);
    let must_evade = if c.evade_undefended_only {
        attacked && !defended
    } else {
        attacked
    };

    let too_close = (rx - bx).abs() <= 1 && !(c.protected && adjacent(wr, wk));
    if must_evade || (c.keep_away && too_close) {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push(if must_evade { "EVADE" } else { "KEEPCLEAR" }); }
        if must_evade {
            return;
        }
    }

    if c.squeeze && ry < by - 1 && ((rx - bx).abs() >= 2 || c.protected) {
        let dest = mk(rx, by - 1);
        let mut clear = true;
        for y in (ry + 1)..(by - 1) {
            let s = mk(rx, y);
            if s == wk || s == bk {
                clear = false;
                break;
            }
        }
        if clear && dest != wk && dest != bk && (!c.protected || rook_safe(dest, bk, wk)) {
            out.push((wk, dest));
            tags.push("SQUEEZE");
        }
    }

    let on_shadow_rank = fy(wk) == by - 2;
    if c.tempo && on_shadow_rank && (fx(wk) - bx).abs() == 1 {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push("PASS"); }
        return;
    }

    let target = match c.walk {
        Walk::Post => mk(bx, (by - 2).max(0)),
        Walk::King => bk,
    };
    let dist = |s: u8| -> (i32, i32) {
        let dx = (fx(s) - fx(target)).abs();
        let dy = (fy(s) - fy(target)).abs();
        (dx.max(dy), dx + dy)
    };
    let here = dist(wk);
    let mut steps: Vec<(u8, (i32, i32))> = Vec::new();
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(wk) + dx, fy(wk) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == wr || d == bk || adjacent(d, bk) {
                continue;
            }
            if !c.king_may_enter_cage && y > ry {
                continue;
            }
            if c.king_off_fence && y >= ry {
                continue;
            }

            if !rook_safe(wr, bk, d) {
                continue;
            }
            let sc = dist(d);
            if sc >= here {
                continue;
            }
            steps.push((d, sc));
        }
    }
    steps.sort_by_key(|&(d, sc)| (sc, d));
    for (d, _) in steps {
        out.push((d, wr));
        tags.push("WALK");
    }

    if c.rook_wait || c.tempo {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push("WAIT"); }
    }
}

pub fn fence_state(wk: u8, wr: u8, bk: u8) -> bool {
    legal_wtm(wk, wr, bk) && fy(wr) < fy(bk)
}

#[inline]
/// Number of ranks above the fence in the north frame.
pub fn depth(wr: u8) -> i32 {
    7 - fy(wr)
}

pub fn entry_ok(wk: u8, wr: u8, bk: u8, max_depth: i32, king_outside: bool, strict: bool) -> bool {
    if !fence_state(wk, wr, bk) {
        return false;
    }
    if !rook_safe(wr, bk, wk) {
        return false;
    }
    if depth(wr) > max_depth {
        return false;
    }
    if king_outside && fy(wk) > fy(wr) {
        return false;
    }
    if strict && fy(wk) >= fy(wr) {
        return false;
    }
    true
}

/// Label for `gen_tagged`, not for `daniel2`; use `LAST_HRULE` for the latter.
pub fn controller_rule(wk: u8, wr: u8, bk: u8, c: Cfg) -> &'static str {
    let mut cands = Vec::new();
    let mut tags = Vec::new();
    gen_tagged(wk, wr, bk, c, &mut cands, &mut tags);
    for (i, &(nk, nr)) in cands.iter().enumerate() {
        if c.avoid_stalemate && stalemates(nk, nr, bk) {
            continue;
        }
        return tags.get(i).copied().unwrap_or("?");
    }
    "NONE"
}

pub static CAGENOW_DECISIONS: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CAGENOW_DEFENDED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CAGENOW_UNDEFENDED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static CAGENOW_MISSED: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub static LAST_TIGHTEN_TIE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
pub static PICK_FIRES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PICK_TIES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

pub fn in_cage(k: u8, r: u8, b: u8, max_depth: i32) -> bool {
    fence_state(k, r, b) && fy(k) < fy(r) && depth(r) <= max_depth
}

pub fn walk_behind(k: u8, r: u8, b: u8) -> Option<(u8, u8)> {
    let want_y = fy(b) - 2;
    let score = |s: u8| -> (i32, i32, u8) { ((fy(s) - want_y).max(0), (fx(s) - fx(b)).abs(), s) };
    let here = score(k);
    let mut best: Option<(u8, (i32, i32, u8))> = None;
    for dy in -1..=1 {
        for dx in -1..=1 {
            if dx == 0 && dy == 0 {
                continue;
            }
            let (x, y) = (fx(k) + dx, fy(k) + dy);
            if !on(x, y) {
                continue;
            }
            let d = mk(x, y);
            if d == r || d == b || adjacent(d, b) || !rook_safe(r, b, d) {
                continue;
            }
            if stalemates(d, r, b) {
                continue;
            }
            let sc = score(d);
            if sc < here && best.map_or(true, |(_, x)| sc < x) {
                best = Some((d, sc));
            }
        }
    }
    best.map(|(d, _)| (d, r))
}

pub fn setup(wk: u8, wr: u8, bk: u8, cut_max: i32) -> Option<(u8, u8)> {

    let mut dirs: Vec<(i32, i32, usize)> = Vec::new();
    for o in 0..4 {
        let (k, b) = (xform(o, wk), xform(o, bk));
        let d = 8 - fy(b);
        if d > cut_max {
            continue;
        }
        let need = (fy(k) - (fy(b) - 2)).max(0);
        dirs.push((d + need, d, o));
    }
    dirs.sort();

    for &(_, _, o) in &dirs {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(k) > fy(b) - 2 {
            continue;
        }
        let f = fy(b) - 1;

        {
            let dest = mk(fx(r), f);
            let (lo, hi) = (fy(r).min(f), fy(r).max(f));
            let mut clear = dest != k && dest != b;
            for y in (lo + 1)..hi {
                let sq = mk(fx(r), y);
                if sq == k || sq == b {
                    clear = false;
                }
            }
            if clear && rook_safe(dest, b, k) && !stalemates(k, dest, b) {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }
        }

        let mut slides = Vec::new();
        fence_slides(k, r, b, &mut slides);
        for &(_, d) in &slides {
            if (fx(d) - fx(b)).abs() >= 2 && !stalemates(k, d, b) {
                return Some((inv_xform(o, k), inv_xform(o, d)));
            }
        }
    }

    for &(_, _, o) in &dirs {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(k) <= fy(b) - 2 {
            continue;
        }
        if let Some(m) = walk_behind(k, r, b) {
            return Some((inv_xform(o, m.0), inv_xform(o, m.1)));
        }
    }

    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    for &(nk, nr) in &wm {
        if nk == wk && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) {
            return Some((nk, nr));
        }
    }
    for &(nk, nr) in &wm {
        if rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) {
            return Some((nk, nr));
        }
    }
    None
}

pub fn convert(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));

    if adjacent(wr, bk) && !adjacent(wr, wk) {
        let mut sl = Vec::new();
        fence_slides(wk, wr, bk, &mut sl);
        if let Some(&m) = sl.first() {
            return Some(m);
        }
    }

    let east = bx >= 4;
    let cuts: Vec<i32> = if east {
        (3..=bx - 1).rev().collect()
    } else {
        (bx + 1..=4).collect()
    };

    for &f in &cuts {
        let king_ok = if east { fx(wk) < f } else { fx(wk) > f };
        if !king_ok || f == rx {
            continue;
        }
        let dest = mk(f, ry);
        let dir = if f > rx { 1 } else { -1 };
        let mut clear = dest != wk && dest != bk;
        let mut x = rx + dir;
        while x != f {
            let sq = mk(x, ry);
            if sq == wk || sq == bk {
                clear = false;
                break;
            }
            x += dir;
        }
        if clear && rook_safe(dest, bk, wk) && !stalemates(wk, dest, bk) {
            return Some((wk, dest));
        }
    }
    None
}

/// Orient the board and dispatch the configured entry and fence controllers.
pub fn composed(wk: u8, wr: u8, bk: u8, c: Cfg, cage_max: i32, cut_max: i32) -> Option<(u8, u8)> {
    if c.daniel2 {

        if std::env::var("QMATE1H").unwrap_or_default() != "0" {
            let mut wm = Vec::new();
            white_moves(wk, wr, bk, &mut wm);
            let mut bm = Vec::new();
            for &(nk, nr) in &wm {
                black_moves(nk, nr, bk, &mut bm);
                if bm.is_empty() && rook_hits(nr, bk, nk) {
                    return hr(44, Some((nk, nr)));
                }
            }
        }
        if c.edge_mate {

            let mut c2 = c;
            c2.edge_mate = false;
            if c.mate_first {
                if let Some(m) = edge_mate(wk, wr, bk, true) {
                    return hr(24, Some(m));
                }
            }
            match composed(wk, wr, bk, c2, cage_max, cut_max) {
                Some((nk, nr)) if !stalemates(nk, nr, bk) => return Some((nk, nr)),
                other => {
                    if let Some(m) = edge_mate(wk, wr, bk, false) {
                        return hr(25, Some(m));
                    }
                    return hr(26, other);
                }
            }
        }

        let mut b2: Option<(i32, usize, usize)> = None;
        let mut depths: Vec<(i32, usize)> = Vec::new();
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {

                let is_file = if std::env::var("QORIENT").unwrap_or_default() == "idx" {
                    0
                } else {
                    (o >= 2) as usize
                };
                let sc = (depth(r), is_file, o);
                depths.push((depth(r), is_file));
                if b2.map_or(true, |x| sc < x) {
                    b2 = Some(sc);
                }
            }
        }

        if let Some(m) = depths.iter().min().copied() {
            htie(0, depths.iter().filter(|&&d| d == m).count());
        }
        if let Some((_, _, o)) = b2 {

            if c.tighten {
                let cur = depth(xform(o, wr));
                if let Some((m, size, _)) = smallest_cage(wk, wr, bk) {
                    if size < cur {
                        htie(1, LAST_TIGHTEN_TIE.load(std::sync::atomic::Ordering::Relaxed));
                        return hr(27, Some(m));
                    }
                }
            }
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            let (nk, nr) = daniel2(k, r, b, c)?;

            return Some((inv_xform(o, nk), inv_xform(o, nr)));
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if c.cage_now {

            let qtransfer = std::env::var("QTRANSFER").unwrap_or_default();
            if qtransfer == "on"
                && adjacent(wr, bk) && !adjacent(wr, wk) && (rx == 0 || rx == 7) && (ry == 0 || ry == 7)
            {
                if let Some(m) = corner_to_corner(wk, wr, bk) {
                    return hr(29, Some(m));
                }
            }
            if let Some((m, _)) = corner_cage(wk, wr, bk) {
                return hr(30, Some(m));
            }
            if qtransfer == "after"
                && adjacent(wr, bk) && !adjacent(wr, wk) && (rx == 0 || rx == 7) && (ry == 0 || ry == 7)
            {
                if let Some(m) = corner_to_corner(wk, wr, bk) {
                    return hr(29, Some(m));
                }
            }

            if !c.entry4 {
                return hr(31, None);
            }
            return hr(32, entry4(wk, wr, bk, c.manhattan, c.corner_first));
        }
        if (rx == 0 || rx == 7) && (ry == 0 || ry == 7) {
            if adjacent(wr, bk) && !adjacent(wr, wk) {
                if let Some(m) = corner_to_corner(wk, wr, bk) {
                    return hr(33, Some(m));
                }
            }
            if c.entry4 {
                if adjacent(wr, bk) && !adjacent(wr, wk) {
                    if let Some(m) = corner_to_corner(wk, wr, bk) {
                        return hr(34, Some(m));
                    }
                }
                if c.corner_before_cage {

                    if let Some(m) = far_corner(wk, wr, bk, c.manhattan) {
                        return hr(35, Some(m));
                    }
                }
                if let Some((m, _)) = corner_cage(wk, wr, bk) {
                    return hr(36, Some(m));
                }
                return hr(37, entry4(wk, wr, bk, c.manhattan, c.corner_first));
            }
            if c.far_corner_first {
                if let Some(m) = far_corner(wk, wr, bk, c.manhattan) {
                    return hr(38, Some(m));
                }
                return hr(39, corner_cage(wk, wr, bk).map(|(m, _)| m));
            }
            if let Some((m, _)) = corner_cage(wk, wr, bk) {
                return hr(40, Some(m));
            }
            return hr(41, far_corner(wk, wr, bk, c.manhattan));
        }
        if c.entry4 {
            return hr(42, entry4(wk, wr, bk, c.manhattan, c.corner_first));
        }
        return hr(43, entry3(wk, wr, bk, c.other_corner));
    }
    let mut best: Option<(i32, usize)> = None;
    for o in 0..4 {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if in_cage(k, r, b, cage_max) {
            let sc = (depth(r), o);
            if best.map_or(true, |x| sc < x) {
                best = Some(sc);
            }
        }
    }
    if let Some((d, o)) = best {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        let (nk, nr) = if d <= 4 {

            let tighter = if c.recut_tighter {
                convert(k, r, b).filter(|&(nk2, nr2)| {
                    (0..4).any(|o2| {
                        let (k2, r2, b2) =
                            (xform(o2, inv_xform(o, nk2)), xform(o2, inv_xform(o, nr2)), xform(o2, bk));
                        in_cage(k2, r2, b2, 4) && depth(r2) < d
                    })
                })
            } else {
                None
            };
            match tighter {
                Some(m) => m,
                None => controller(k, r, b, c)?,
            }
        } else {

            match convert(k, r, b) {
                Some(m) => m,
                None => controller(k, r, b, c)?,
            }
        };
        return Some((inv_xform(o, nk), inv_xform(o, nr)));
    }
    setup(wk, wr, bk, cut_max)
}

pub fn entry3(wk: u8, wr: u8, bk: u8, other_corner_ok: bool) -> Option<(u8, u8)> {
    let corner_of = |x: i32, y: i32| -> bool { (x == 0 || x == 7) && (y == 0 || y == 7) };
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let safe_after = |nk: u8, nr: u8| -> bool { rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) };

    if corner_of(rx, ry) {
        return None;
    }

    let file_free = fx(wk) != rx && bx != rx;
    let rank_free = fy(wk) != ry && by != ry;

    let on_file_edge = ry == 0 || ry == 7;
    let on_rank_edge = rx == 0 || rx == 7;
    if on_file_edge || on_rank_edge {
        let mut opts: Vec<(i32, i32)> = if on_file_edge {
            vec![(if bx >= 4 { 0 } else { 7 }, ry), (if bx >= 4 { 7 } else { 0 }, ry)]
        } else {
            vec![(rx, if by >= 4 { 0 } else { 7 }), (rx, if by >= 4 { 7 } else { 0 })]
        };
        if !other_corner_ok {
            opts.truncate(1);
        }
        for (cx, cy) in opts {
        let dest = mk(cx, cy);
        if dest == wk {

            for dy in -1..=1 {
                for dx in -1..=1 {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (x, y) = (fx(wk) + dx, fy(wk) + dy);
                    if !on(x, y) {
                        continue;
                    }
                    let d = mk(x, y);
                    if d == wr || d == bk || adjacent(d, bk) || corner_of(x, y) {
                        continue;
                    }
                    if safe_after(d, wr) {
                        return Some((d, wr));
                    }
                }
            }
            return None;
        }
        let dir = if cx != rx { (cx - rx).signum() } else { 0 };
        let vdir = if cy != ry { (cy - ry).signum() } else { 0 };
        let (mut x, mut y) = (rx + dir, ry + vdir);
        let mut blocked = false;
        while (x, y) != (cx, cy) {
            let sq = mk(x, y);
            if sq == wk || sq == bk {
                blocked = true;
                break;
            }
            x += dir;
            y += vdir;
        }
        if blocked {
            continue;
        }
        if safe_after(wk, dest) {
            return Some((wk, dest));
        }
        }
        return None;
    }

    for use_file in [file_free, rank_free] {
        if !use_file {
            continue;
        }
        let dest = if use_file == file_free && file_free {
            mk(rx, if by >= 4 { 0 } else { 7 })
        } else {
            mk(if bx >= 4 { 0 } else { 7 }, ry)
        };
        if safe_after(wk, dest) {
            return Some((wk, dest));
        }
    }
    if rank_free {
        let dest = mk(if bx >= 4 { 0 } else { 7 }, ry);
        if safe_after(wk, dest) {
            return Some((wk, dest));
        }
    }
    None
}

pub fn corner_to_corner(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
        return None;
    }

    let mut valid: Vec<u8> = Vec::new();
    for t in [mk(rx, 7 - ry), mk(7 - rx, ry)] {
        let (tx, ty) = (fx(t), fy(t));
        let (dx, dy) = ((tx - rx).signum(), (ty - ry).signum());
        let (mut x, mut y) = (rx + dx, ry + dy);
        let mut clear = true;
        while (x, y) != (tx, ty) {
            let sq = mk(x, y);
            if sq == wk || sq == bk {
                clear = false;
                break;
            }
            x += dx;
            y += dy;
        }
        if !clear || t == wk || t == bk {
            continue;
        }
        if rook_safe(t, bk, wk) && !stalemates(wk, t, bk) {
            valid.push(t);
        }
    }
    if valid.is_empty() {
        return None;
    }

    htie(5, valid.len());
    Some((wk, valid[0]))
}

pub fn far_corner(wk: u8, wr: u8, bk: u8, manhattan: bool) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
        return None;
    }
    let dist = |s: u8| -> i32 {
        let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
        if manhattan { dx + dy } else { dx.max(dy) }
    };
    let here = dist(wr);
    let mut best: Option<(i32, u8)> = None;
    for t in [mk(rx, 7 - ry), mk(7 - rx, ry)] {
        let (tx, ty) = (fx(t), fy(t));
        let (dx, dy) = ((tx - rx).signum(), (ty - ry).signum());
        let (mut x, mut y) = (rx + dx, ry + dy);
        let mut clear = t != wk && t != bk;
        while (x, y) != (tx, ty) {
            let sq = mk(x, y);
            if sq == wk || sq == bk {
                clear = false;
                break;
            }
            x += dx;
            y += dy;
        }
        if !clear || !rook_safe(t, bk, wk) || stalemates(wk, t, bk) {
            continue;
        }
        let d = dist(t);
        if d > here && best.map_or(true, |(bd, _)| d > bd) {
            best = Some((d, t));
        }
    }
    best.map(|(_, t)| (wk, t))
}

/// Cage candidate and its depth, with whether the rook destination is protected.
pub fn smallest_cage(wk: u8, wr: u8, bk: u8) -> Option<((u8, u8), i32, bool)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best: Option<((u8, u8), i32, bool)> = None;
    let mut keys: Vec<(i32, bool)> = Vec::new();
    for &(nk, nr) in &wm {
        if nk != wk || !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
            continue;
        }
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if !fence_state(k, r, b) || fy(k) >= fy(r) {
                continue;
            }
            let size = depth(r);

            let is_file = o >= 2 && std::env::var("QTIGHTTB").unwrap_or_default() != "0";
            let key = (size, is_file);
            keys.push(key);
            if best.map_or(true, |(_, s, f)| key < (s, f)) {
                best = Some(((nk, nr), size, is_file));
            }
        }
    }

    LAST_TIGHTEN_TIE.store(
        keys.iter().min().copied().map_or(0, |m| keys.iter().filter(|&&k| k == m).count()),
        std::sync::atomic::Ordering::Relaxed,
    );
    best
}

pub fn corner_cage(wk: u8, wr: u8, bk: u8) -> Option<((u8, u8), i32)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best: Option<((u8, u8), (i32, i32, i32, i32))> = None;
    let mut keys: Vec<(i32, i32, i32, i32)> = Vec::new();
    let mut any_defended = false;
    for &(nk, nr) in &wm {
        if nk != wk {
            continue;
        }
        if !rook_safe(nr, bk, nk) || stalemates(nk, nr, bk) {
            continue;
        }
        for o in 0..4 {
            let (k, r, b) = (xform(o, nk), xform(o, nr), xform(o, bk));
            if !fence_state(k, r, b) || fy(k) >= fy(r) {
                continue;
            }
            let size = depth(r);

            let raw = std::env::var("QCCTB").unwrap_or_default() == "0";
            let key = if raw {
                (size, 0, 0, 0)
            } else {
                let to_centre = |sq: u8| {
                    let (f, r) = (fx(sq), fy(sq));
                    [(3, 3), (3, 4), (4, 3), (4, 4)]
                        .iter()
                        .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
                        .min()
                        .unwrap()
                };
                (
                    size,
                    (o >= 2) as i32,
                    to_centre(nr),
                    (fy(nr) != fy(wr)) as i32,
                )
            };
            keys.push(key);
            if adjacent(nr, nk) {
                any_defended = true;
            }
            if best.map_or(true, |(_, k)| key < k) {
                best = Some(((nk, nr), key));
            }
        }
    }
    if let Some(m) = keys.iter().min().copied() {
        htie(4, keys.iter().filter(|&&k| k == m).count());
    }
    if let Some(((bnk, bnr), _)) = best {
        use std::sync::atomic::Ordering::Relaxed;
        CAGENOW_DECISIONS.fetch_add(1, Relaxed);
        if adjacent(bnr, bnk) {
            CAGENOW_DEFENDED.fetch_add(1, Relaxed);
        } else {
            CAGENOW_UNDEFENDED.fetch_add(1, Relaxed);
            if any_defended {
                CAGENOW_MISSED.fetch_add(1, Relaxed);
            }
        }
    }
    best.map(|(m, k)| (m, k.0))
}

pub fn edge_mate(wk: u8, wr: u8, bk: u8, narrow: bool) -> Option<(u8, u8)> {
    for o in 0..4 {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(b) != 7 || fy(k) != 5 {
            continue;
        }
        if narrow && !(is_corner(b) && (fx(k) - fx(b)).abs() == 2) {
            continue;
        }
        let dx = fx(k) - fx(b);
        let clear_file = |from: u8, ty: i32| -> bool {
            let x = fx(from);
            let (lo, hi) = (fy(from).min(ty), fy(from).max(ty));
            for y in (lo + 1)..hi {
                let sq = mk(x, y);
                if sq == k || sq == b {
                    return false;
                }
            }
            true
        };
        if dx == 0 {

            let dest = mk(fx(r), 7);
            if fx(r) != fx(b) && clear_file(r, 7) && dest != k && dest != b && rook_safe(dest, b, k)
            {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }
        } else if dx.abs() == 1 {

            let mut best: Option<u8> = None;
            for y in 0..7 {
                if y == fy(r) {
                    continue;
                }
                let sq = mk(fx(r), y);
                if sq == k || sq == b || !clear_file(r, y) || !rook_safe(sq, b, k) {
                    continue;
                }
                if stalemates(k, sq, b) {
                    continue;
                }
                if best.map_or(true, |t| (fy(sq) - 7).abs() < (fy(t) - 7).abs()) {
                    best = Some(sq);
                }
            }
            if let Some(sq) = best {
                return Some((inv_xform(o, k), inv_xform(o, sq)));
            }
        } else if dx.abs() == 2 {

            let dest = mk(fx(b), fy(r));
            let (lo, hi) = (fx(r).min(fx(b)), fx(r).max(fx(b)));
            let mut clear = dest != k && dest != b;
            for x in (lo + 1)..hi {
                let sq = mk(x, fy(r));
                if sq == k || sq == b {
                    clear = false;
                }
            }
            if clear && rook_safe(dest, b, k) && !stalemates(k, dest, b) {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }

            let mut best: Option<u8> = None;
            for y in 0..7 {
                if y == fy(r) {
                    continue;
                }
                let sq = mk(fx(r), y);
                if sq == k || sq == b || !clear_file(r, y) || !rook_safe(sq, b, k) {
                    continue;
                }
                if stalemates(k, sq, b) {
                    continue;
                }
                if best.map_or(true, |t| (fy(sq) - 7).abs() > (fy(t) - 7).abs()) {
                    best = Some(sq);
                }
            }
            if let Some(sq) = best {
                return Some((inv_xform(o, k), inv_xform(o, sq)));
            }
        }
    }
    None
}

pub fn entry4(wk: u8, wr: u8, bk: u8, manhattan: bool, corner_first: bool) -> Option<(u8, u8)> {
    let d = |s: u8| -> i32 {
        let (dx, dy) = ((fx(s) - fx(bk)).abs(), (fy(s) - fy(bk)).abs());
        if manhattan { dx + dy } else { dx.max(dy) }
    };
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let reach: Vec<u8> = wm
        .iter()
        .filter(|&&(nk, nr)| nk == wk && rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk))
        .map(|&(_, nr)| nr)
        .collect();
    let here = d(wr);
    let pick = |cands: Vec<u8>| -> Option<u8> {

        if std::env::var("QTIE").unwrap_or_default() == "sq" {
            cands.into_iter().max_by_key(|&s| (d(s), s as i32))
        } else {

            let to_centre = |s: u8| -> i32 {
                let (f, r) = (fx(s), fy(s));
                [(3, 3), (3, 4), (4, 3), (4, 4)]
                    .iter()
                    .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
                    .min()
                    .unwrap()
            };
            {

                let wk_far = std::env::var("QPICK").unwrap_or_default() == "wk";

                let rank_first = std::env::var("QPICK").unwrap_or_default() != "norank";
                let mut key = |s: u8| {
                    if wk_far {
                        ((fx(s) - fx(wk)).abs() + (fy(s) - fy(wk)).abs(), 0, 0)
                    } else {
                        (
                            d(s),
                            -to_centre(s),
                            if rank_first && fy(s) == fy(wr) { 1 } else { 0 },
                        )
                    }
                };
                let mut best: Option<((i32, i32, i32), u8)> = None;
                let mut tie = 0usize;
                for c in cands {
                    let k = key(c);
                    match best {
                        Some((b, _)) if k == b => tie += 1,
                        Some((b, _)) if k > b => { best = Some((k, c)); tie = 0; }
                        None => { best = Some((k, c)); tie = 0; }
                        _ => {}
                    }
                }
                if best.is_some() {
                    PICK_FIRES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                    if tie > 0 {
                        PICK_TIES.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                        if std::env::var("QPICKDUMP").is_ok() {
                            eprintln!("TIE {}", fen(wk, wr, bk, true));
                        }
                    }
                }
                best.map(|(_, c)| c)
            }
        }
    };

    if is_corner(wr) {
        return pick(reach.iter().copied().filter(|&s| is_corner(s) && d(s) > here).collect())
            .map(|s| (wk, s));
    }

    if is_edge(wr) {
        if corner_first {

            if let Some(s) = pick(reach.iter().copied().filter(|&s| is_corner(s)).collect()) {
                return Some((wk, s));
            }
            if let Some(s) = pick(
                reach.iter().copied().filter(|&s| is_edge(s) && d(s) > here).collect(),
            ) {
                return Some((wk, s));
            }
        } else {

            if let Some(s) = pick(
                reach.iter().copied().filter(|&s| is_edge(s) && d(s) > here).collect(),
            ) {
                return Some((wk, s));
            }
            if let Some(s) = pick(reach.iter().copied().filter(|&s| is_corner(s)).collect()) {
                return Some((wk, s));
            }
        }

        let want = if std::env::var("QVACATE").unwrap_or_default() == "0" {
            None
        } else {
        [mk(0, 0), mk(0, 7), mk(7, 0), mk(7, 7)]
            .into_iter()
            .filter(|&cnr| cnr == wk && (fx(cnr) == fx(wr) || fy(cnr) == fy(wr)))
            .max_by_key(|&cnr| d(cnr))
        };
        if let Some(cnr) = want {
            let mut best: Option<(i32, u8)> = None;
            for dy in -1..=1 {
                for dx in -1..=1 {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (x, y) = (fx(wk) + dx, fy(wk) + dy);
                    if !on(x, y) {
                        continue;
                    }
                    let t = mk(x, y);
                    if t == wr || t == bk || adjacent(t, bk) {
                        continue;
                    }
                    if !rook_safe(wr, bk, t) || stalemates(t, wr, bk) {
                        continue;
                    }

                    let blocks = if fx(cnr) == fx(wr) {
                        fx(t) == fx(wr)
                    } else {
                        fy(t) == fy(wr)
                    };
                    let score = (if blocks { -1 } else { 0 }, t);
                    if best.map_or(true, |(bs, bt)| (score.0, score.1) > (bs, bt)) {
                        best = Some((score.0, t));
                    }
                }
            }
            if let Some((_, t)) = best {
                return Some((t, wr));
            }
        }
        return None;
    }

    pick(reach.iter().copied().filter(|&s| is_edge(s)).collect()).map(|s| (wk, s))
}
