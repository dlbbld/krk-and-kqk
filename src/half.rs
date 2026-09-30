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
// ---------------------------------- the entry layer, and the shipped composed
//
// Moved out of src/bin/krk_daniel.rs on 2026-09-30, once `composed` stopped
// dispatching between the two methods.  That one flag test was what kept all of
// this in the file both methods share; it is `act()` in the binary now, five
// lines long, and this is half-board method code in the module that owns it.

/// Safe squares along the fence, farthest from the black king first.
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

/// Daniel's controller in the normalised north frame.  Returns (wk', wr').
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

/// The method's moves in strict rule order, best square first within a rule.
pub fn gen_candidates(wk: u8, wr: u8, bk: u8, c: Cfg, out: &mut Vec<(u8, u8)>) {
    gen_tagged(wk, wr, bk, c, out, &mut Vec::new())
}

pub fn gen_tagged(wk: u8, wr: u8, bk: u8, c: Cfg, out: &mut Vec<(u8, u8)>, tags: &mut Vec<&'static str>) {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    debug_assert!(ry < by);

    // ---- rule 3: opposition -> checking advance -------------------------
    let in_opposition = fx(wk) == bx && fy(wk) == by - 2;
    if in_opposition && rx != bx {
        let fence_adjacent = ry == by - 1;
        if c.push_any_distance || fence_adjacent {
            // rook slides up its own file onto the black king's rank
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

    // ---- rule 2: black attacks the rook -> slide to the other end -------
    let attacked = adjacent(wr, bk);
    let defended = adjacent(wr, wk);
    let must_evade = if c.evade_undefended_only {
        attacked && !defended
    } else {
        attacked
    };
    // repair 4: a rook within one file of the black king can neither check
    // safely nor squeeze, and can be boxed in by White's own king.
    let too_close = (rx - bx).abs() <= 1 && !(c.protected && adjacent(wr, wk));
    if must_evade || (c.keep_away && too_close) {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push(if must_evade { "EVADE" } else { "KEEPCLEAR" }); }
        if must_evade {
            return; // the king may not walk away from a hanging rook
        }
    }

    // ---- repair 3: quiet squeeze -----------------------------------------
    // Keep the fence immediately behind the black king.  Daniel's method only
    // advances the fence with check, so a voluntary Black retreat leaves a
    // corridor Black can run around in.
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

    // ---- repair 1: tempo instead of the sideways chase -------------------
    let on_shadow_rank = fy(wk) == by - 2;
    if c.tempo && on_shadow_rank && (fx(wk) - bx).abs() == 1 {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push("PASS"); }
        return;
    }

    // ---- rule 1: walk the king -----------------------------------------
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
            // never walk away from a rook Black can then take
            if !rook_safe(wr, bk, d) {
                continue;
            }
            let sc = dist(d);
            if sc >= here {
                continue; // only moves that make progress
            }
            steps.push((d, sc));
        }
    }
    steps.sort_by_key(|&(d, sc)| (sc, d));
    for (d, _) in steps {
        out.push((d, wr));
        tags.push("WALK");
    }

    // ---- repair 2 / extension: rook waiting move -------------------------
    if c.rook_wait || c.tempo {
        let n0 = out.len();
        fence_slides(wk, wr, bk, out);
        for _ in n0..out.len() { tags.push("WAIT"); }
    }
}

// The three cage predicates the entry layer and the audit both read.  They are
// here and not in `core` because "cage" means the half-board method's fence and
// the strip beyond it: the quarter method's cage is a different object with the
// same name, and it has its own in src/quarter.rs.

pub fn fence_state(wk: u8, wr: u8, bk: u8) -> bool {
    legal_wtm(wk, wr, bk) && fy(wr) < fy(bk)
}

/// cage depth in ranks above the fence
#[inline]
pub fn depth(wr: u8) -> i32 {
    7 - fy(wr)
}

/// Daniel's entry test in the north frame.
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

/// Which rule produced the move the controller plays.
/// WARNING (Codex review 1, P1): this labels the move `gen_tagged` would pick,
/// which is the OBSOLETE controller.  `--daniel` executes `daniel2()`, so these
/// names do not describe the move actually played.  It is left only for the
/// legacy trace modes and must not be quoted as provenance for the shipped
/// method; it now says so in its own output.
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

/// The cage-now census the half-board document publishes: how often the chosen
/// destination is defended by our own king, and how often an undefended one is
/// taken while a defended CANDIDATE (same candidate set, not merely some legal
/// rook move) was on offer.  Counted here rather than reimplemented in Python,
/// because the candidate set is this function's, and a looser Python reading of
/// the published sentence gives 37,300 rather than 18,052.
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
/// "The rook cuts Black off from an edge at most four lines away and my king is
/// on the near side of that line" — the human-checkable cage predicate.
pub fn in_cage(k: u8, r: u8, b: u8, max_depth: i32) -> bool {
    fence_state(k, r, b) && fy(k) < fy(r) && depth(r) <= max_depth
}

/// Walk the white king to the near side of the intended cut (normalised frame).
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

/// Setup phase: reach a cage from an arbitrary position.
///
/// Rule S1  Push Black toward the nearer edge; take the shallower cage first.
/// Rule S2  Stand your king at least two lines on the near side of the line
///          you intend to cut on; if it is not, walk it there.
/// Rule S3  Cut directly behind the black king, keeping the rook two files
///          clear of it; if the rook is not clear, slide it clear first.
pub fn setup(wk: u8, wr: u8, bk: u8, cut_max: i32) -> Option<(u8, u8)> {
    // The two candidate directions are fixed by which half of the board the
    // black king stands in: it is pushed to the edge it is already nearer.
    // All four directions are considered; a direction is only usable if the
    // white king already stands on its near side.  Shallower cages first.
    // Pick the edge that is cheapest overall: how far Black already is from
    // it, plus how far White's king must travel to get behind the cut.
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
            continue; // not behind the cut yet; handled in the second pass
        }
        let f = fy(b) - 1;
        // S3: cut directly behind the black king.  The test is whether the cut
        // square is safe, not whether it is two files clear: a cut the king
        // protects is perfectly good and is often available a move sooner.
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
        // S3b: rook not two files clear -> slide it clear along its own rank
        let mut slides = Vec::new();
        fence_slides(k, r, b, &mut slides);
        for &(_, d) in &slides {
            if (fx(d) - fx(b)).abs() >= 2 && !stalemates(k, d, b) {
                return Some((inv_xform(o, k), inv_xform(o, d)));
            }
        }
    }

    // second pass: no cut is ready, so walk the king behind the cheapest one
    for &(_, _, o) in &dirs {
        let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
        if fy(k) <= fy(b) - 2 {
            continue;
        }
        if let Some(m) = walk_behind(k, r, b) {
            return Some((inv_xform(o, m.0), inv_xform(o, m.1)));
        }
    }

    // last resort: a safe rook move that keeps everything legal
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

/// CONVERT: we hold a cage that is too deep to finish inside fifty moves.
///
/// The deep cut is a shield — Black cannot cross it, so White's king can walk
/// on its own side without ever being shouldered.  Walk it to the far side of
/// the perpendicular cut, then slide the rook along the fence onto that line:
/// the result is a cage at most four lines deep, which the loop phase proves.
///
/// Normalised north frame: fence on rank `ry`, Black above it, king below it.
pub fn convert(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));

    // rook attacked and undefended: hold the fence first
    if adjacent(wr, bk) && !adjacent(wr, wk) {
        let mut sl = Vec::new();
        fence_slides(wk, wr, bk, &mut sl);
        if let Some(&m) = sl.first() {
            return Some(m);
        }
    }

    // The shallow perpendicular cut is fixed by which half Black stands in.
    // Cut as tight as is SAFE, not as tight as possible: when Black hugs the
    // corner the tightest cut hangs, and a cut one line wider is still shallow.
    let east = bx >= 4;
    let cuts: Vec<i32> = if east {
        (3..=bx - 1).rev().collect() // cage = files above f, size 7-f <= 4
    } else {
        (bx + 1..=4).collect() // cage = files below f, size f <= 4
    };

    // A: king already past a cut -> install it by sliding along the fence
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


/// The half-board method as the shipped binary plays it: setup until a cage
/// exists, then the loop controller.
///
/// Until 2026-09-30 this function ALSO dispatched to the quarter method on
/// `Cfg::quarter`, and that one branch is what kept every half-board rule in the
/// file both methods share.  The branch is now `act()` in
/// `src/bin/krk_daniel.rs`, which is the only place in the repository that knows
/// both methods exist, and this is the half-board method and nothing else.
pub fn composed(wk: u8, wr: u8, bk: u8, c: Cfg, cage_max: i32, cut_max: i32) -> Option<(u8, u8)> {
    if c.daniel2 {
        // 44. Mate in one, ahead of everything — Daniel's rule, added
        // 2026-09-06, stated for the quarter method first and now made
        // general for this method too.  Several mates may be available; the
        // choice among them is counted but needs no rule, because every one
        // of them ends the game (Daniel, 2026-09-06: "any mate-in-one move
        // is our method" — the same reading already shipped for the quarter
        // method's own rule 1).  Placed here, at the entry to the WHOLE
        // daniel2 configuration, not inside daniel2() itself: composed()
        // can reach a move (the entry layer's rule 30, CAGE-NOW, among
        // others) without ever calling daniel2() for it, so a check buried
        // inside daniel2() can be silently bypassed — measured directly:
        // [FEN "5k2/8/5K2/8/8/8/8/3R4 w - - 0 1"] still took 9 white moves
        // with the check only inside daniel2(), because composed() never
        // reached that function for the first move at all.
        //
        // QMATE1H=0 removes it, to answer the separate question of whether
        // this method's OTHER rules still reach mate on their own: unlike
        // the quarter method (QMATE1=0 there converts 0.0000% — nothing
        // else in that method ever delivers the final move), this method
        // already reached its documented 175,168/175,168 with NO mate-in-one
        // rule at all, because rule 6 (Check) already produces the mate
        // itself whenever the black king is confined to the edge and the
        // kings stand in opposition. Adding this rule is expected to shorten
        // some games (it grabs a mate this method's other rules would
        // otherwise reach several moves later — 9 white moves without this
        // rule at the FEN above, 1 with it) without changing completeness.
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
            // Daniel's edge mate is what you play when the ordinary move would
            // stalemate: try the ordinary rules first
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
        // Daniel's own composition: any cage with our king outside -> the cage
        // manoeuvre; else from a corner make the smallest cage; else run the
        // rook to the far corner.
        let mut b2: Option<(i32, usize, usize)> = None;
        let mut depths: Vec<(i32, usize)> = Vec::new();
        for o in 0..4 {
            let (k, r, b) = (xform(o, wk), xform(o, wr), xform(o, bk));
            if fence_state(k, r, b) && fy(k) < fy(r) {
                // DANIEL'S KEYS, not the board's: on equal cage depth take the cage
                // that confines the black king between RANKS before the one between files
                // - "ranks before files on ties", which is already Daniel's rule in
                // the tightening step.  The orientation index remains only as a
                // last resort.  QORIENT=idx restores the old raw-index order,
                // which decided 2,240 choices by nothing.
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
        // INSTRUMENTATION: the tie-break here is the orientation INDEX, which
        // is not a chess quantity - the same defect the entry rule had before
        // 2026-08-16.  Count how often it decides.
        if let Some(m) = depths.iter().min().copied() {
            htie(0, depths.iter().filter(|&&d| d == m).count());
        }
        if let Some((_, _, o)) = b2 {
            // tighten to a strictly smaller cage if one is safely available;
            // ranks before files when the number is equal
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
            // no hr() here: daniel2 has already recorded which of its branches
            // decided, and wrapping would overwrite it with a generic label
            return Some((inv_xform(o, nk), inv_xform(o, nr)));
        }
        let (rx, ry) = (fx(wr), fy(wr));
        if c.cage_now {
            // "build the cage if possible, with our king outside" - before any
            // trip to the edge or the corner
            // QTRANSFER=0 removes the corner-transfer rule; QTRANSFER=after
            // keeps it but runs it AFTER cage-now, which is the priority
            // Daniel's later "build a cage first" instruction implies.  Both
            // were listed in the decision index with no control at all, so
            // there was no price to put beside them.  (Codex review 10, P1-9.)
            // RULED BY DANIEL, 2026-08-29: the corner-transfer rule is DELETED.
            // It ran before cage-now, so in 208 of its 220 positions it took a
            // corner trip when a cage was available - against Daniel's 2026-08-16
            // instruction to build the cage first - and removing it is very
            // slightly faster.  QTRANSFER=on restores it, QTRANSFER=after runs
            // it after cage-now (same outcome as deleting it).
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
            // The LIVE entry4 call site.  It used to ignore c.entry4, which is
            // why turning the flag off appeared to change nothing - the flag
            // only controlled two call sites that cage_now had already made
            // unreachable.  It obeys the flag now, so the rule can be measured:
            // without it the method has NO MOVE in 4,944 positions.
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
                    // Daniel's literal order: a farther corner first, then cage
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
            // even in a small cage, take a perpendicular re-cut that leaves a
            // strictly tighter one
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
            // deep cage: re-cut into a small one if that is safely available,
            // otherwise keep driving with the proved controller
            match convert(k, r, b) {
                Some(m) => m,
                None => controller(k, r, b, c)?,
            }
        };
        return Some((inv_xform(o, nk), inv_xform(o, nr))); // inner call sets the id
    }
    setup(wk, wr, bk, cut_max)
}

/// Daniel's entry procedure, dictated 2026-08-10:
///   * one of the rook's lines is always completely free;
///   * run the rook down that free line to the edge square farthest from the
///     black king;
///   * then along the edge into the corner farthest from the black king,
///     moving your own king out of that corner first if it is sitting there;
///   * then build the cage.
pub fn entry3(wk: u8, wr: u8, bk: u8, other_corner_ok: bool) -> Option<(u8, u8)> {
    let corner_of = |x: i32, y: i32| -> bool { (x == 0 || x == 7) && (y == 0 || y == 7) };
    let (rx, ry) = (fx(wr), fy(wr));
    let (bx, by) = (fx(bk), fy(bk));
    let safe_after = |nk: u8, nr: u8| -> bool { rook_safe(nr, bk, nk) && !stalemates(nk, nr, bk) };

    // already in a corner: nothing prescribed here, the cage step takes over
    if corner_of(rx, ry) {
        return None;
    }

    let file_free = fx(wk) != rx && bx != rx;
    let rank_free = fy(wk) != ry && by != ry;

    // on an edge already -> go to the far corner along that edge
    let on_file_edge = ry == 0 || ry == 7; // rook sits on rank 1 or 8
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
            // "if Daniel's own king is in that corner, first he moves out"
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

    // not on an edge -> run down a free line to its far edge square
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

/// Rook already in a corner and attacked by the black king: move it into
/// another corner.  Either of the two reachable ones; if our king blocks one,
/// take the other.
pub fn corner_to_corner(wk: u8, wr: u8, bk: u8) -> Option<(u8, u8)> {
    let (rx, ry) = (fx(wr), fy(wr));
    if !((rx == 0 || rx == 7) && (ry == 0 || ry == 7)) {
        return None;
    }
    // The two corners the rook can reach along its own lines.  Collect the ones
    // it can actually reach and land on safely FIRST, then choose: counting
    // ties over both targets regardless of whether they are legal reported a
    // tie every single time.  (Codex review 2 found the choice unruled; the
    // first instrument for it was wrong in the other direction.)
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
    // DELETED BY DANIEL, 2026-08-29, together with the corner-transfer rule
    // this choice point belonged to.  It chose WHICH corner to run to, and
    // with the transfer rule gone the choice never arises: the control that
    // measured it changed 180 actions before that ruling and 0 after.  The
    // remaining order is the generator's, which is now reachable only through
    // QTRANSFER=on.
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

/// The smallest cage reachable in one rook move, our king outside.  Ties go to
/// a RANK cage rather than a file cage - Daniel: ranks are easier to play.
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
            // "ranks before files" here is DANIEL'S, dictated with the tighten
            // rule itself: commit 6538dd9b records it as one of two qualifiers
            // of Daniel's that were load-bearing, and records that Daniel
            // accepted its cost in one position for playability.  It had no
            // control until 2026-08-24 - QTIGHTTB=0 drops it, 6,916 outputs -
            // and an earlier version of this comment mistook that missing
            // control for audit authorship.  (Codex review 11, P1-8;
            // review 12, P1-2.)
            let is_file = o >= 2 && std::env::var("QTIGHTTB").unwrap_or_default() != "0";
            let key = (size, is_file);
            keys.push(key);
            if best.map_or(true, |(_, s, f)| key < (s, f)) {
                best = Some(((nk, nr), size, is_file));
            }
        }
    }
    // The tie count is STASHED, not counted here: this function is called on
    // every position with a cage, but its answer is only used when it finds a
    // strictly smaller one.  Counting at the call site overstated the ties by
    // a factor of three.
    LAST_TIGHTEN_TIE.store(
        keys.iter().min().copied().map_or(0, |m| keys.iter().filter(|&&k| k == m).count()),
        std::sync::atomic::Ordering::Relaxed,
    );
    best
}

/// From the corner: the smallest cage, rank-wise or file-wise, with our king
/// outside it.  Returns (move, cage size).
pub fn corner_cage(wk: u8, wr: u8, bk: u8) -> Option<((u8, u8), i32)> {
    let mut wm = Vec::new();
    white_moves(wk, wr, bk, &mut wm);
    let mut best: Option<((u8, u8), (i32, i32, i32, i32))> = None;
    let mut keys: Vec<(i32, i32, i32, i32)> = Vec::new();
    let mut any_defended = false;
    for &(nk, nr) in &wm {
        if nk != wk {
            continue; // a rook move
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
            // DANIEL'S KEYS, but the AUDIT'S APPLICATION of them - he has never
            // ruled on this choice point, and unlike the orientation and fence
            // extensions this one is not a no-op: it changes 4,020 moves.
            // (Codex review 3, P1: do not call this Daniel's rule.)  Smallest
            // cage, then RANKS BEFORE FILES, then nearest the centre, then the
            // move along the rank.  Before 2026-08-17 this kept the first rook move the
            // generator happened to produce among equal cages, so the answer
            // depended on ray order.  (Codex review 2, P1.)  QCCTB=0 restores
            // the generator order.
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

/// Daniel's edge mate, dictated 2026-08-10: black king on an edge, white king
/// two lines across.  Same trichotomy as the cage manoeuvre, with rank and file
/// swapped: opposite -> the rook mates on the black king's line; one across -> rook waiting
/// move; two across -> rook checks along Daniel's own edge line, driving the black king over.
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
            // mate: the rook swings onto the black king's rank
            let dest = mk(fx(r), 7);
            if fx(r) != fx(b) && clear_file(r, 7) && dest != k && dest != b && rook_safe(dest, b, k)
            {
                return Some((inv_xform(o, k), inv_xform(o, dest)));
            }
        } else if dx.abs() == 1 {
            // waiting move along the rook's own file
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
            // check along Daniel's own edge line, from a safe distance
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
            // not reachable safely yet: put the rook at a safe distance first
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

/// Daniel's entry procedure, restated 2026-08-10:
///   interior rook -> farthest edge square from the black king;
///   on an edge, not a corner -> a farther edge square if one exists,
///     else the farthest corner (vacating our own king from it first);
///   in a corner -> a farther corner if one exists, else cage.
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
        // QTIE=sq keeps the old tie-break on the raw square index - board
        // indexing is not a chess rule and made the method answer differently
        // in reflected positions.  Default: break ties toward the centre.
        // (Codex review 1, P2.)
        if std::env::var("QTIE").unwrap_or_default() == "sq" {
            cands.into_iter().max_by_key(|&s| (d(s), s as i32))
        } else {
            // Distance to the centre, in Daniel's formulation (2026-08-16):
            // the Manhattan distance to the NEAREST of d4, d5, e4, e5.
            // Identical ordering to the doubled distance-to-centre-point that
            // was here before - mine = 2*Daniel's + 2 on every square - but this is
            // a quantity a person can count on the board.
            let to_centre = |s: u8| -> i32 {
                let (f, r) = (fx(s), fy(s));
                [(3, 3), (3, 4), (4, 3), (4, 4)]
                    .iter()
                    .map(|&(cf, cr)| (f - cf).abs() + (r - cr).abs())
                    .min()
                    .unwrap()
            };
            {
                // QPICK=wk is Daniel's proposal: forget the black king and the
                // centre, and take the square FURTHEST FROM OUR OWN KING.
                let wk_far = std::env::var("QPICK").unwrap_or_default() == "wk";
                // DANIEL'S TIE-BREAK (2026-08-16): furthest from the black king,
                // then nearest the centre, then THE MOVE ALONG THE RANK rather
                // than along the file.  QPICK=norank drops the last key.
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
            // head for the farthest corner; only if none is reachable, take a
            // farther edge square
            if let Some(s) = pick(reach.iter().copied().filter(|&s| is_corner(s)).collect()) {
                return Some((wk, s));
            }
            if let Some(s) = pick(
                reach.iter().copied().filter(|&s| is_edge(s) && d(s) > here).collect(),
            ) {
                return Some((wk, s));
            }
        } else {
            // a farther edge square first
            if let Some(s) = pick(
                reach.iter().copied().filter(|&s| is_edge(s) && d(s) > here).collect(),
            ) {
                return Some((wk, s));
            }
            if let Some(s) = pick(reach.iter().copied().filter(|&s| is_corner(s)).collect()) {
                return Some((wk, s));
            }
        }
        // our own king may be sitting in the corner we want: remove it first.
        // QVACATE=0 switches this branch off, so the claim that it decides
        // nothing can be measured rather than argued.  (Codex review 5, P2.)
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
                    // do not step onto the rook's path to that corner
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

    // interior rook: run to the farthest edge square along a free line
    pick(reach.iter().copied().filter(|&s| is_edge(s)).collect()).map(|s| (wk, s))
}
