//! Quick's full entry set and all bounded mating choices, checked independently
//! against the retrograde DTM table. Prepared for an authorised test run.
#[path = "support/optimal.rs"]
mod optimal;
use krk_and_kqk::core::*;
use krk_and_kqk::krk::quarter::{
    Play, QuickRule, Rule, corner_opposition_shape, quick_mate_moves, quick_mate_moves_within,
    quick_rule, quick_shape,
};
use optimal::optimal_dtm;
use std::collections::{BTreeSet, HashMap};

fn documented_roots() -> BTreeSet<usize> {
    let mut roots = BTreeSet::new();
    // Construct directly at each corner; do not use the production transforms.
    for (cx, cy) in [(0, 0), (7, 0), (0, 7), (7, 7)] {
        let sx = if cx == 0 { 1 } else { -1 };
        let sy = if cy == 0 { 1 } else { -1 };
        for (black, posts) in [
            ((0, 0), vec![(0, 2), (1, 2), (2, 2), (2, 1), (2, 0)]),
            ((1, 0), vec![(1, 2), (2, 2)]),
            ((0, 1), vec![(2, 1), (2, 2)]),
        ] {
            let bk = square_at(cx + sx * black.0, cy + sy * black.1);
            for (x, y) in posts {
                let wk = square_at(cx + sx * x, cy + sy * y);
                for wr in 0..64 {
                    if legal_wtm(wk, wr, bk) {
                        roots.insert(position_index(wk, wr, bk));
                    }
                }
            }
        }
    }
    roots
}

fn verify_choices(
    position: (u8, u8, u8),
    remaining: usize,
    wtm: &[i16],
    btm: &[i16],
    seen: &mut HashMap<(usize, usize), usize>,
    left_entry_set: &mut bool,
) -> usize {
    let (wk, wr, bk) = position;
    let key = (position_index(wk, wr, bk), remaining);
    if let Some(&v) = seen.get(&key) {
        return v;
    }
    assert!(
        remaining > 0,
        "a mating-task branch exceeded three White moves"
    );
    assert!(legal_wtm(wk, wr, bk));
    let dtm = wtm[key.0];
    assert!(dtm > 0 && dtm <= (2 * remaining - 1) as i16);
    let mut legal = Vec::new();
    white_moves(wk, wr, bk, &mut legal);
    let expected: BTreeSet<_> = legal
        .iter()
        .copied()
        .filter(|&(nk, nr)| {
            btm[position_index(nk, nr, bk)] >= 0
                && btm[position_index(nk, nr, bk)] < (2 * remaining - 1) as i16
        })
        .collect();
    let allowed = quick_mate_moves_within(wk, wr, bk, remaining as u8);
    let actual: BTreeSet<_> = allowed.iter().copied().collect();
    assert_eq!(actual.len(), allowed.len(), "duplicate mating-task choices");
    assert_eq!(
        actual,
        expected,
        "bounded choices differ at {}",
        fen(wk, wr, bk, true)
    );
    assert!(!actual.is_empty());
    let mut worst = 0;
    for (nk, nr) in allowed {
        let mut replies = Vec::new();
        black_moves(nk, nr, bk, &mut replies);
        if replies.is_empty() {
            assert!(rook_hits(nr, bk, nk), "the mating task stalemates");
            worst = worst.max(1);
        } else {
            for (d, capture) in replies {
                assert!(!capture, "the mating task allows a rook capture");
                *left_entry_set |= !quick_shape(nk, nr, d);
                let tail =
                    verify_choices((nk, nr, d), remaining - 1, wtm, btm, seen, left_entry_set);
                worst = worst.max(1 + tail);
            }
        }
    }
    assert!(worst <= remaining);
    seen.insert(key, worst);
    worst
}

#[test]
fn quick_recognises_exactly_the_documented_legal_starting_set() {
    let expected = documented_roots();
    assert_eq!(expected.len(), 1824);
    let mut ordinary_starts = 0;
    for i in 0..NPOS {
        let (wk, wr, bk) = position_squares(i);
        assert_eq!(
            quick_shape(wk, wr, bk),
            expected.contains(&i),
            "entry recognition differs at {}",
            fen(wk, wr, bk, true)
        );
        if legal_wtm(wk, wr, bk) && !expected.contains(&i) {
            ordinary_starts += 1;
            assert!(!quick_shape(wk, wr, bk));
        }
    }
    assert_eq!(ordinary_starts, 173344);
}

#[test]
fn every_bounded_quick_choice_and_defence_mates_within_three_white_moves() {
    let (wtm, btm) = optimal_dtm();
    let mut hist = [0usize; 3];
    let mut seen = HashMap::new();
    let mut left_entry_set = false;
    for i in documented_roots() {
        let (wk, wr, bk) = position_squares(i);
        assert!(!quick_mate_moves(wk, wr, bk).is_empty());
        let worst = verify_choices((wk, wr, bk), 3, &wtm, &btm, &mut seen, &mut left_entry_set);
        assert!(worst <= 3);
        hist[((wtm[i] + 1) / 2 - 1) as usize] += 1;
    }
    assert_eq!(hist, [952, 684, 188]);
    assert!(
        left_entry_set,
        "the check must also exercise corner-opposition tasks outside the entry shape"
    );
}

#[test]
fn the_mating_task_keeps_its_remaining_allowance_after_black_moves() {
    let (k, r, b) = (square_at(2, 0), square_at(1, 2), square_at(0, 0));
    // No phase zero since 2026-10-27: C1 starts the mating task at corner opposition.
    let mut play = Play::new(k, r, b);
    assert_eq!(play.quick_remaining(), 0);
    let (rule, moves) = play.rule_moves(k, r, b);
    assert_eq!(rule, Some(Rule::C1));
    assert_eq!(moves.len(), 10);
    assert!(moves.contains(&(square_at(2, 1), r)));
    assert_eq!(play.quick_remaining(), 2);
    let (k, b) = (square_at(2, 1), square_at(0, 1));
    assert_eq!(play.moves(k, r, b), quick_mate_moves_within(k, r, b, 2));
    assert_eq!(play.quick_remaining(), 1);
}

#[test]
fn quick_split_classifies_the_same_roots_without_losing_the_knight_posts() {
    let mut expected = std::collections::BTreeMap::new();
    for (cx, cy) in [(0, 0), (7, 0), (0, 7), (7, 7)] {
        let sx = if cx == 0 { 1 } else { -1 };
        let sy = if cy == 0 { 1 } else { -1 };
        for (black, posts, rule) in [
            ((0, 0), vec![(0, 2), (2, 0)], QuickRule::CornerOpposition),
            (
                (0, 0),
                vec![(1, 2), (2, 2), (2, 1)],
                QuickRule::DiagonalOrKnightPost,
            ),
            ((1, 0), vec![(1, 2), (2, 2)], QuickRule::BesideCorner),
            ((0, 1), vec![(2, 1), (2, 2)], QuickRule::BesideCorner),
        ] {
            let b = square_at(cx + sx * black.0, cy + sy * black.1);
            for (x, y) in posts {
                let k = square_at(cx + sx * x, cy + sy * y);
                for r in 0..64 {
                    if legal_wtm(k, r, b) {
                        assert!(expected.insert(position_index(k, r, b), rule).is_none());
                    }
                }
            }
        }
    }
    assert_eq!(
        expected.keys().copied().collect::<BTreeSet<_>>(),
        documented_roots()
    );
    for i in 0..NPOS {
        let (k, r, b) = position_squares(i);
        assert_eq!(quick_rule(k, r, b), expected.get(&i).copied());
        assert_eq!(
            corner_opposition_shape(k, r, b),
            expected.get(&i) == Some(&QuickRule::CornerOpposition)
        );
    }
}
