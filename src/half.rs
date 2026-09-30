//! The half-board method, and nothing else.
//!
//! The method as ruled, and the figures it stands on, are in
//! `docs/krk-half-board-method.md`; the multi-valued audit that proves it is
//! `src/bin/krk_multi.rs`.  What is here is the deterministic controller the
//! shipped binary plays: one move per position, 175,168 of 175,168, mean
//! 16.322 White moves, worst 33.
//!
//! **This module may not name anything in `quarter`.**  Daniel's instruction of
//! 2026-09-28: the two methods share no method code.  What they are allowed to
//! share is `core` — the board, not a rule about it.
//!
//! Everything is computed in a normalised "north" frame: the rook holds a
//! horizontal fence on rank `wr.y`, the black king lives on ranks above it.
//! The four real orientations are dihedral images of this frame.
//!
//! `Cfg`'s fields are `pub` because the command-line driver in
//! `src/bin/krk_daniel.rs` builds one from the flags it parses.  They were
//! private only because the whole controller used to be one file; the split of
//! 2026-09-29 made the module boundary real and nothing else about them
//! changed.  `Cfg` still carries the `quarter` flag, which belongs to neither
//! method — it is how `composed()` in the binary chooses between them, and it
//! goes when `composed()` does.
//!
//! **This is not yet all of the half-board method.**  Its legacy entry layer —
//! `composed`, `controller`, `gen_candidates`, `gen_tagged`, `fence_slides`,
//! `setup`, `convert`, `entry3`, `entry4`, `edge_mate`, `smallest_cage`,
//! `corner_cage` and their counters — is still in `src/bin/krk_daniel.rs`,
//! held there by `composed`'s dispatch on the `quarter` flag.  It follows when
//! `composed` is retired.  What is here is the controller `daniel2` and the
//! vocabulary it reaches.

use crate::core::*;


#[derive(Clone, Copy, PartialEq)]
pub enum Walk {
    Post,
    King,
}

#[derive(Clone, Copy)]
pub struct Cfg {
    pub walk: Walk,
    /// evade only when the rook is attacked *and* undefended (else: whenever attacked)
    pub evade_undefended_only: bool,
    /// allow the checking advance from any fence rank, not only from bk.y-1
    pub push_any_distance: bool,
    /// king may cross the fence (needed once Black retreats deep)
    pub king_may_enter_cage: bool,
    /// extension (not Daniel's): rook waiting slide when nothing else applies
    pub rook_wait: bool,
    /// repair 1: on the shadow rank one file away, pass with the rook instead
    /// of chasing the black king's file
    pub tempo: bool,
    /// repair 2: never choose a move that stalemates
    pub avoid_stalemate: bool,
    /// Daniel's method as dictated 2026-08-10 (the file-distance trichotomy)
    pub daniel2: bool,
    /// on a pass, send the rook to the far end rather than one square away
    pub pass_far: bool,
    /// pass to the far end when the black king is within this many files of
    /// the rook, otherwise nudge it one square
    pub pass_threshold: i32,
    /// approach with a straight step instead of a diagonal one
    pub approach_straight: bool,
    /// use the restated entry procedure
    pub entry4: bool,
    /// on an edge, head for the corner before looking for a farther edge square
    pub corner_first: bool,
    /// use the dictated edge mate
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
    /// ... or two or more
    pub far_side_from_two: bool,
    /// waiting-move tie-break: nearest to the rook instead of farthest
    pub tie_near_rook: bool,
    /// judge "he can reach the rook" by our king not being between them
    pub broad_reach: bool,
    /// simplification: the waiting move never changes side
    pub never_cross: bool,
    /// the separate quarter-board method
    pub quarter: bool,
    /// experiment: let a protected check count as shrinking the box
    /// the king's post is a knight's move from the black king, just outside
    /// the fence, on the side nearer the rook
    pub knight_post: bool,
    /// Daniel's literal order: from a corner, a farther corner before caging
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
    /// repair 5: the king never steps onto the rook's fence line, so it can
    /// never trap its own rook against the edge
    pub king_off_fence: bool,
    /// repair 4: keep the rook at least two files from the black king
    pub keep_away: bool,
    /// repair 3: quiet squeeze — keep the fence on the rank right behind the
    /// black king, not only when a check is available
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
            quarter: false,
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

/// Which branch of the half-board method produced the move.  Every `return` in
/// `daniel2` is tagged, so the attribution is read off the code rather than
/// guessed, and the census must sum to the number of positions.
/// (Codex review 2, P1: there was no half-board attribution at all, and
/// `qrule` silently reported the quarter method's answer for `--daniel`.)
pub static LAST_HRULE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(usize::MAX);

#[inline]
/// Names for the tagged `return` sites of `daniel2`, in source order.  EVERY
/// tagged return is named, not only the ones the shipped configuration reaches:
/// the control-only branches below carry names too, and are marked
/// "(unverified)".  The shipped census over all 175,168 positions contains no
/// "unnamed branch N".  (An earlier version of this comment claimed only
/// shipped-reachable branches were named, which the table right below it
/// contradicts — Codex review 9, P2-12.)
pub fn hrule_name(id: usize) -> &'static str {
    // The id is part of the label: it is the index of the `return` in source
    // order, so a wrong name can be caught by reading that return rather than
    // trusting this table.  Labels marked (unverified) are a reading of the
    // code rather than a measurement: the SHIPPED census never contains them.
    // They are NOT unreachable - documented controls do reach several (the
    // no-cage control reaches two in 220 and 10,332 roots; paired with the
    // no-entry control, three more in 10,332, 320 and 76,488).
    // (Codex review 7, P2.)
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
        // The four rules above daniel2() are the COMPOSED LAYER.  Three of them
        // still carry a historical "entry:" prefix in their labels; tighten's
        // was corrected because it is the one that runs when a cage already
        // exists, so calling it entry was actively wrong.  The prefix on the
        // others is legacy, not a claim.  (Codex review 13, P2-8; 14, P2-7.)
        27 => "27 composed: TIGHTEN to a strictly smaller cage",
        // 28 is a hole in the numbering: no `return` carries it.  Named so the
        // table is total over 0..HRULE_IDS and the branch-name test can require
        // every id in range.  (Codex review 10, P2-21.)
        28 => "28 (unused: no return site carries this id)",
        // "creates no cage" was unqualified and false under the quarter
        // predicate in 28 of these 220 roots.  Name the predicate that is
        // actually meant.  (Codex review 9, P2-13.)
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
        44 => "44 mate in one, ahead of everything (Daniel, 2026-09-06)",
        _ => "unnamed branch",
    }
}

pub fn hr(id: usize, m: Option<(u8, u8)>) -> Option<(u8, u8)> {
    LAST_HRULE.store(id, std::sync::atomic::Ordering::Relaxed);
    m
}

/// Daniel's method exactly as dictated on 2026-08-10, north frame.
/// Returns None where Daniel's description does not determine a move.
pub fn daniel2(wk: u8, wr: u8, bk: u8, c: Cfg) -> Option<(u8, u8)> {
    if c.avoid_stalemate {
        // try the method's move; if it stalemates, fall back to the same rules
        // with stalemating squares removed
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

    // every safe square the rook can reach along its own fence, both ways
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
        // QWCTRL=raw is the GENUINE deletion of the waiting move's second key.
        // QWCTRL=1 only zeroes the later comparator in waiting_move(), but this
        // vector is already ordered by the same key, so the stable sorts there
        // inherit the preference from the input and nothing is deleted at all.
        // The published "dropping the key changes 0 actions" was measuring
        // nothing.  (Codex review 13, P1-1.)
        // QWCTRL=raw suppresses the SORTS, not the instrumentation.  Returning
        // early here removed the rook's-end tie row from `full` altogether, and
        // a missing row reads as zero.  (Codex review 14, P2-9.)
        let raw = std::env::var("QWCTRL").unwrap_or_default() == "raw";
        // default order: farthest from the black king first
        if !raw {
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
        }
        // On a tie - two ends equidistant from the black king's file - take the
        // one NEARER THE CENTRE, Daniel's own tie-break from the entry rule.  Before
        // this, 48 choices were settled by the order the squares happened to be
        // generated in.  QFENCETB=0 restores that.
        if !raw && std::env::var("QFENCETB").unwrap_or_default() != "0" {
            let to_centre = |sq: u8| (2 * fx(sq) - 7).abs();
            v.sort_by_key(|&s| (-((fx(s) - bx).abs()), to_centre(s)));
        }
        // count ties on the FULL key, not just the first: counting the primary
        // key alone reported 48 ties that the centre key had already broken.
        if let Some(&f) = v.first() {
            let full = |sq: u8| (-((fx(sq) - bx).abs()), (2 * fx(sq) - 7).abs());
            let flat = |sq: u8| (-((fx(sq) - bx).abs()), 0);
            // Ties are counted against the ACTIVE key.  Under QWCTRL=raw the
            // key is intentionally empty, so every candidate ties — reporting
            // the baseline key's 0 there would be the same false zero this
            // control exists to expose.  (Codex review 14, P2-9.)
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

    // The three fence predicates, counted BEFORE any of them is applied, so the
    // published rule order can be checked against the code's order rather than
    // asserted.  (Codex review 10, P2-15.)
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
    // "if the opponent king attacks the rook, the rook goes to the other side"
    //
    // NOTE the executable order: Evade, then q6, then Check.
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

    // "whenever the black king goes back one rank voluntarily, the rook goes one rank
    //  further back — if the black king cannot capture it"
    if ry < by - 1 {
        let dest = mk(rx, by - 1);
        let mut clear = dest != wk && dest != bk;
        for y in (ry + 1)..(by - 1) {
            let s = mk(rx, y);
            if s == wk || s == bk {
                clear = false;
            }
        }
        // DROPPED by Daniel, 2026-08-17: the squeeze.  It decides 0 of 175,168
        // positions in the shipped priority - tightening reaches those first -
        // and a method judged by how short a list a person can learn should not
        // carry a clause that never fires.  QSQUEEZE=1 restores it; restored,
        // with tightening off, it decides 42,140 positions.  (An earlier
        // comment said 8,824, which was a subset of a different comparison.)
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
            // q6's OWN published premise: "the square the rook wants to advance
            // to is attacked".  Until 2026-08-24 that test lived only inside the
            // opt-in squeeze above, so with squeeze off q6 fired on "the rook is
            // more than one rank behind the black king" alone.  Shipped, the
            // priority hid it - all 4,420 q6 roots have an attacked advance
            // square - but under --no-tighten q6 took 53,424 roots of which
            // 42,140 had a clear, unattacked, SAFE advance, so that control
            // measured a broadened rule rather than the published one.
            // (Codex review 10, P1-4.)  QQ6GATE=0 restores the old behaviour so
            // the historical --no-tighten figures can still be reproduced.
            // The path is never blocked here: measured 0 in both configurations.
            if clear && rook_safe(dest, bk, wk)
                && std::env::var("QQ6GATE").unwrap_or_default() != "0"
            {
                // the rook CAN advance safely; q6 is not the rule for this
            } else {
            // "pushing the rook one rank down is not safe: in this case we play
            //  the rook to the other side of the edge"
            let mut v = fence_choices(rx);
            v.sort_by_key(|&s| -((fx(s) - bx).abs()));
            if let Some(&d) = v.first() {
                return hr(4, Some((wk, d)));
            }
            }
        }
    }

    // Daniel's rule of 2026-08-10: the king's post is the square on the line just
    // outside the fence that stands a KNIGHT'S move from the black king, on the
    // side nearer the rook.  Walk to it minimising Manhattan distance; never go
    // opposite - Black must step into the opposition himself.
    if c.herd {
        // Never go to the black king's file.  Stand beside the black king, on the side that leaves the black king
        // less room if that square is reachable, otherwise the other side, and
        // follow at one file's distance until HE steps onto our file.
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
        // March: taking the black king's file is allowed ONLY as distant opposition, i.e.
        // leaving at least two squares between the kings.  That forbids direct
        // opposition on its own.
        if c.distant_opp {
            let mut best: Option<u8> = None;
            for dy in -1..=1 {
                for dx in -1..=1 {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (x, y) = (wx + dx, wy + dy);
                    // forward step only: the march must gain ground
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
        // Daniel's words were "on the rank behind the fence"; this codes two
        // ranks behind THE BLACK KING.  They agree only when it stands in front
        // of the fence.  QPOST=fence tests Daniel's literal wording.
        let ty = if std::env::var("QPOST").unwrap_or_default() == "fence" {
            (ry - 1).max(0)
        } else {
            (by - 2).max(0)
        };
        // stand on the ROOK's side, so he is herded away from it and can
        // never attack it - EXCEPT when the rook is two lines from the black king
        // along the fence, where Daniel takes the far side instead (2026-08-13)
        let gap = (rx - bx).abs();
        let flip = (c.far_side_at_two && gap == 2) || (c.far_side_from_two && gap >= 2);
        // DANIEL'S RULE, settled 2026-08-16: the goal square is the KNIGHT SQUARE
        // TOWARDS THE CENTRE - one file from the black king on the side nearer
        // the middle of the board, two ranks behind it - and the white king
        // walks to it by MANHATTAN distance.
        //
        // Equivalently, and in Daniel's earlier words, that is the side "that leaves
        // the black king less room": the side the black king has more space on, so that
        // standing there takes the space away.  Both of Daniel's descriptions - this
        // one and "confine the black king to the side the rook is not on, otherwise the
        // other side" - pick the same square in every position he gave.
        //
        // QSIDE=rook restores the old reading (stand on the rook's side), which
        // cost 0.39 moves per game and two moves of worst case;
        // QSIDE=short is the opposite reading, worse still.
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
            // Dropped by Daniel 2026-08-16: the agent's "take the preferred
            // side only if we can step onto it now" silently switched sides
            // whenever the goal square was not adjacent.  The goal is the
            // knight square towards the centre, and the king walks to it by
            // Manhattan distance however far away it is.  QTARGET=hop restores.
            if std::env::var("QTARGET").unwrap_or_default() != "hop" {
                break;
            }
            if adjacent(wk, t) && legal_king(t) {
                target = Some(t);
                break;
            }
        }
        // DANIEL'S APPROACH RULE (2026-08-16).  While the white king is not yet on
        // the rank one below the rook's rank, it simply approaches the black
        // king: of the legal king moves, take the one with the LOWEST MANHATTAN
        // DISTANCE to the black king.  Once it reaches that rank the ordinary
        // rules take over.  QAPPROACH=manh.
        if matches!(std::env::var("QAPPROACH").unwrap_or_default().as_str(), "manh" | "cheb")
            && fy(wk) != (ry - 1).max(0)
        {
            // QAPPROACH=cheb is a CONTROL: Chebyshev ties constantly, so if the
            // tie counter reports zero for it, the counter itself is broken.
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
                    // Daniel's standing rule: never take the opposition - the black
                    // king must step into it itself.  QOPPOK=1 drops it, which
                    // is the pure lowest-Manhattan reading.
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

        // DANIEL'S ALTERNATIVE (2026-08-16): forget shadowing the black king - the king strives
        // for the NEAREST square on the d or e file, on the rank behind the
        // rook.  QPOST=de.
        // ONLY while the king is not yet on the rank one behind the rook.
        // Once it is there, the ordinary rules take over.  (Daniel's correction.)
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
                // The white king MAY step onto the black king's file, and so
                // may take the direct opposition.  Daniel dropped the ban on
                // 2026-08-16 after seeing what it costs from
                // [FEN "5k2/R7/8/6K1/8/8/8/8 w - - 0 1"]: the banned king
                // destination mates in 7 and the one the ban forces takes 9.
                // Feed that FEN to tools/krk_pgn.py with and without QFILE=ban
                // for the two complete games.  Worth 2.7 moves per game and six
                // moves of worst case.
                // QFILE=ban restores the ban.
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
        // check first: he has stepped onto our file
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
            // the check would hang: rook to the other end of the fence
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
            // in post: pass with the rook and let the black king commit
            // the waiting move goes to the EDGE away from the black king, not one
            // square: fence_choices is already ordered farthest-from-the black king first
            return hr(14, waiting_move(wk, wr, bk, &fence_choices(rx), c.tie_near_rook, c.broad_reach, c.never_cross));
        }
        // step toward the post, minimising Manhattan distance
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
                    continue; // never cross the fence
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
        // cannot get closer: pass with the rook
        return hr(16, waiting_move(wk, wr, bk, &fence_choices(rx), c.tie_near_rook, c.broad_reach, c.never_cross));
    }

    // "we step one forward" — king not yet two ranks below the black king
    if wy < by - 2 {
        // Daniel's lines step the king diagonally EXCEPT when the
        // white king stands between the rook and the black king along the
        // fence: "if the opponent king is on the other side as the rook of the
        // king then don't go opposite, one shifted."
        let between = (rx < wx && wx < bx) || (bx < wx && wx < rx);
        // align only on the final step (the one landing two ranks behind the black king),
        // and not even then when the king is between rook and black king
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
        return None; // Daniel's description does not cover a blocked step
    }

    // king exactly two ranks below: the file-distance trichotomy
    let off = (wx - bx).abs();
    if off == 0 {
        // "kings are opposite and the square ahead is not attacked -> check"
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
        // "we make a waiting move with the rook".  Daniel's lines nudge the rook one
        // square when Black is far from it and run it to the far end when Black
        // is getting close, so the choice is fitted by a file-distance test.
        let mut v = fence_choices(rx);
        if c.pass_between {
            // "the opponent king is between our rook and our king: move the
            //  rook to the other side of the rank or file building the cage."
            // Otherwise it is a one-square waiting move.
            // Daniel's stated preconditions: the black king is one line beyond the
            // fence, and it stands between the rook and our king
            let glued = by == ry + 1;
            let black_between =
                glued && ((rx < bx && bx < wx) || (wx < bx && bx < rx));
            if black_between {
                // "the other side of the rank or file which is building the
                //  cage" - measured from where the rook stands
                v.sort_by_key(|&s| (-((fx(s) - rx).abs()), -((fx(s) - bx).abs())));
            } else {
                v.sort_by_key(|&s| ((fx(s) - rx).abs(), -((fx(s) - bx).abs())));
            }
        } else if c.pass_threshold >= 0 && (rx - bx).abs() > c.pass_threshold {
            v.sort_by_key(|&s| ((fx(s) - rx).abs(), -((fx(s) - bx).abs())));
        }
        // instrumentation: how often is this choice undetermined?  sort_by_key
        // is stable, so a tie is settled by the order fence_choices happened to
        // generate the squares in - not by any rule of Daniel's.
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
        // "if the king goes towards the edge we follow with the king"
        let d = mk(wx + (bx - wx).signum(), wy);
        if d != wr && d != bk && !adjacent(d, bk) && rook_safe(wr, bk, d)
            && !(c.no_stale_inner && stalemates(d, wr, bk)) {
            return hr(22, Some((d, wr)));
        }
        return hr(23, None);
    }
}

/// Raw predicate counts for the three fence rules, and their pairwise overlaps,
/// so the published rule ORDER can be checked rather than asserted.
/// (Codex review 10, P2-15.)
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

/// Roots where the Evade predicate and the Check predicate both hold.  The
/// published rule list used to put Check first while the source tests Evade
/// first, so this counter prices the discrepancy.  (Codex review 9, P2-12.)
pub static CHECK_EVADE_BOTH: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);
/// Of those, the ones where the Check a Check-FIRST order would propose is not
/// playable — the rook would hang or the file is not clear.  The published list
/// no longer proposes Check first, so the label names the counterfactual order
/// rather than the current publication.  (Codex review 11, P2-8.)
pub static CHECK_EVADE_UNSAFE: std::sync::atomic::AtomicUsize =
    std::sync::atomic::AtomicUsize::new(0);

pub const HN: usize = 6;
/// One past the highest tagged `return` id in `daniel2`.  `HN` is the count of
/// TIE-INSTRUMENTATION sites and is not the same thing; a test that looped over
/// `0..HN` believed it was checking every branch name and was checking six of
/// forty-four.  (Codex review 10, P2-21.)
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

/// Count a choice: how many candidates share the winning key.
pub fn htie(slot: usize, tied: usize) {
    HFIRES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    if tied > 1 {
        HTIES[slot].fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    }
}

/// Half-board choice points, counted the way the quarter method's were.  A
/// rule whose stated keys leave two moves equal is not a rule a person can
/// execute.  (2026-08-17: the entry rule and the cage waiting move were already
/// counted; these are the rest.)
pub static PASS_FIRES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static PASS_TIES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static APPROACH_FIRES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub static APPROACH_TIES: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

/// The verified configuration of Daniel's method (2026-08-10): the flags that
/// mate from all 175,168 legal positions.
pub fn daniel_cfg() -> Cfg {
    let mut c = Cfg::default();
    c.daniel2 = true;            // Daniel's dictated rules
    c.evade_undefended_only = false; // attacked is attacked
    c.q6 = true;                 // advance square attacked -> rook to the other end
    // "further" means MANHATTAN - files plus ranks, not king moves.  Chosen by
    // measurement on 2026-08-10 and RATIFIED BY DANIEL on 2026-08-16 once shown
    // that it is load-bearing: under Chebyshev the method fails in 334
    // positions - 128 with no move at all and 206 loops - converting 99.8093%.
    // It is Daniel's rule now.  (An earlier comment said 558 no-move positions,
    // measured on an older configuration; retracted.)
    c.manhattan = true;
    // Daniel's entry rule: free line -> edge -> corner -> cage.  It was briefly
    // switched off on 2026-08-16 on the false evidence that it changed no
    // moves; in fact the flag did not control the live call site.  Genuinely
    // disabled, the method has no move at all in 4,944 positions (97.18%).
    c.entry4 = true;
    // dropped 2026-08-16 by Daniel: corner_first (on an edge, head for the
    // corner) - 100% either way, and it cost 0.015 moves per game.
    // --corner-first restores it.
    // the white king walks to the KNIGHT SQUARE TOWARDS THE CENTRE - one file
    // from the black king on the side nearer the middle, two ranks behind it -
    // by Manhattan distance.  It may step onto the black king's file and take
    // the opposition; the ban on that was dropped 2026-08-16.
    c.herd = true;
    // dropped 2026-08-16 by Daniel: distant_opp - "the black king's file only
    // as distant opposition".  Once the ban on that file went, the rule was
    // costing 0.336 moves per game for nothing.  Daniel's remark: minimising the
    // Manhattan distance to the black king produces distant opposition by
    // itself.  --distant-opp restores it.
    c.cage_now = true;           // build a cage as soon as one is available
    c.tighten = true;            // tighten to a strictly smaller cage, ranks first
    // dropped 2026-08-13 by Daniel: the far-side post at gap two.  Worth two
    // moves at the worst and 0.18 on average, not worth the extra clause.
    c
}

/// The waiting move: the rook goes to the safe square on the cage line
/// farthest from the black king; on a tie, the one farthest from where the
/// rook stands - which is "the other side of the line" when the black king sits
/// between our king and the rook.
pub fn waiting_move(wk: u8, wr: u8, bk: u8, choices: &[u8], tie_near_rook: bool, broad: bool, never_cross: bool) -> Option<(u8, u8)> {
    let (rx, bx, wx) = (fx(wr), fx(bk), fx(wk));
    let mut v: Vec<u8> = choices.to_vec();
    // Farthest from the black king.  On a tie: if the black king stands between our king
    // and the rook he can reach the rook without meeting our king, so go to
    // the other side of the line; otherwise stay on the rook's own side,
    // because to reach it he would have to walk into our king first.
    // "he can attack the rook without going into opposition with our king"
    // = our king does NOT stand between the rook and the black king
    // The far side is only allowed if the black king cannot attack the destination
    // on Daniel's very next move; otherwise it costs a tempo and we stay.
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
    // Reachability is the PRIMARY test, not a tie-break: if he can walk at the
    // rook without meeting our king, cross to the far end; otherwise the rook
    // stays on its own side and only steps one square.
    // QWCTRL=1 drops the waiting move's second key.  It used to be read only by
    // the tie counter BELOW the real sorts, so it reported 672 newly
    // undetermined choices while changing 0 actions - a control that never
    // reached the controller.  (Codex review 10, P1-8.)
    let qwctrl = std::env::var("QWCTRL").unwrap_or_default();
    // QWCTRL=inv REVERSES the key.  QWCTRL=1 zeroes this comparator ONLY - it is
    // not a deletion, because the candidate vector arrives already ordered by
    // the same key from fence_choices, and the stable sorts below inherit that
    // order.  QWCTRL=raw is the genuine deletion: it also suppresses the
    // upstream sort.  (Codex review 13, P1-1.)
    let second = |s: u8| match qwctrl.as_str() {
        "1" | "raw" => 0,
        "inv" => (fx(s) - bx).abs(),
        _ => -((fx(s) - bx).abs()),
    };
    if never_cross {
        // simplified: the waiting move never changes side, it only steps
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
    // instrumentation: sort_by_key is stable, so ties here are settled by the
    // order fence_choices generated the squares in, not by any rule.
    if v.len() >= 2 {
        // Both closures use `second()`, the SAME active key the sorts above use.
        // They used to hard-code the baseline.  (Codex review 12, P2-10.)
        // NOTE the counter measures ties under the later comparator only; under
        // QWCTRL=1 the input order still carries the key, so a reported tie
        // there is not evidence that the choice is undetermined.  QWCTRL=raw is
        // the configuration in which it is.  (Codex review 13, P1-1.)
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
