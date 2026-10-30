//! Explicit corner mating instructions: all rook locations and board corners.
use krk_and_kqk::core::*;
use krk_and_kqk::krk::quarter::{Play, Rule, corner_mate_moves};

#[test]
fn every_corner_task_entry_follows_the_prescribed_rook_moves_and_forced_replies() {
    let mut entries = 0;
    let mut lengths = [0; 4];
    for (cx, cy) in [(0, 0), (7, 0), (0, 7), (7, 7)] {
        let (sx, sy) = (if cx == 0 { 1 } else { -1 }, if cy == 0 { 1 } else { -1 });
        let black = square_at(cx, cy);
        for (king, shared_file) in [
            (square_at(cx, cy + 2 * sy), true),
            (square_at(cx + 2 * sx, cy), false),
        ] {
            for rook in 0..64 {
                if !legal_wtm(king, rook, black) {
                    continue;
                }
                entries += 1;
                let close = if shared_file {
                    (file_of(rook) - cx).abs() <= 1
                } else {
                    (rank_of(rook) - cy).abs() <= 1
                };
                let plan = if !close {
                    vec![if shared_file {
                        square_at(file_of(rook), cy)
                    } else {
                        square_at(cx, rank_of(rook))
                    }]
                } else if shared_file {
                    let r = rank_of(rook) + sy;
                    vec![
                        square_at(cx + 2 * sx, rank_of(rook)),
                        square_at(
                            cx + 2 * sx,
                            if (0..8).contains(&r) {
                                r
                            } else {
                                rank_of(rook) - sy
                            },
                        ),
                        square_at(cx + 2 * sx, cy),
                    ]
                } else {
                    let f = file_of(rook) + sx;
                    vec![
                        square_at(file_of(rook), cy + 2 * sy),
                        square_at(
                            if (0..8).contains(&f) {
                                f
                            } else {
                                file_of(rook) - sx
                            },
                            cy + 2 * sy,
                        ),
                        square_at(cx, cy + 2 * sy),
                    ]
                };
                let entry = if adjacent(king, rook) {
                    Rule::B1
                } else {
                    Rule::C1
                };
                let mut play = Play::new(king, rook, black);
                let (mut r, mut b) = (rook, black);
                for (i, target) in plan.iter().enumerate() {
                    let (rule, choices) = play.rule_moves(king, r, b);
                    assert_eq!(rule, if i == 0 { Some(entry) } else { None });
                    assert_eq!(choices, vec![(king, *target)]);
                    r = *target;
                    let mut replies = Vec::new();
                    black_moves(king, r, b, &mut replies);
                    if i + 1 == plan.len() {
                        assert!(replies.is_empty() && rook_hits(r, b, king));
                    } else {
                        assert_eq!(replies.len(), 1);
                        assert!(!replies[0].1);
                        b = replies[0].0;
                    }
                }
                lengths[plan.len()] += 1;
            }
        }
    }
    assert_eq!(entries, 432);
    assert_eq!(lengths, [0, 336, 0, 96]);
}

#[test]
fn the_task_retains_its_step_after_black_leaves_the_corner() {
    let (k, r, b) = (square_at(0, 2), square_at(1, 7), square_at(0, 0));
    let mut play = Play::new(k, r, b);
    assert_eq!(
        play.rule_moves(k, r, b),
        (Some(Rule::C1), vec![(k, square_at(2, 7))])
    );
    assert_eq!(play.quick_remaining(), 2);
    assert_eq!(
        play.rule_moves(k, square_at(2, 7), square_at(1, 0)),
        (None, vec![(k, square_at(2, 6))])
    );
    assert_eq!(play.quick_remaining(), 1);
    assert_eq!(
        play.rule_moves(k, square_at(2, 6), b),
        (None, vec![(k, square_at(2, 0))])
    );
    assert_eq!(play.quick_remaining(), 0);
    assert!(corner_mate_moves(k, r, b, 0).is_empty());
}
