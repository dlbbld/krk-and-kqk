//! Half-board rule choices and remembered Q1/Q2/axis state.
use krk_and_kqk::board::square_at;
use krk_and_kqk::core::{black_moves, corner_frame, legal_wtm, rank_of, rook_hits};
use krk_and_kqk::half::{Axis, Play, Rule, allowed_moves, optimized_moves};

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}

#[test]
fn q1_and_q2_follow_the_prescribed_three_rook_moves_in_every_corner() {
    let mut counts = [0, 0];
    for orientation in 0..8 {
        let transform = |square| corner_frame(orientation, square);
        let king = transform(sq("a3"));
        for rank in 1..=7 {
            let mut rook = transform(square_at(1, rank));
            let mut black = transform(sq("a1"));
            let rule = if rank_of(king) == rank_of(black) {
                counts[0] += 1;
                Rule::Q1
            } else {
                counts[1] += 1;
                Rule::Q2
            };
            assert!(legal_wtm(king, rook, black));
            let mut play = Play::new(king, rook, black);
            let next_rank = if rank < 7 { rank + 1 } else { rank - 1 };
            for target in [square_at(2, rank), square_at(2, next_rank), sq("c1")] {
                assert!(play.quick_active());
                let actions = play.moves(king, rook, black);
                assert_eq!(actions.len(), 1);
                assert_eq!(actions[0].rule, rule);
                assert_eq!(actions[0].movement, (king, transform(target)));
                play.advance(actions[0]);
                rook = transform(target);
                let mut replies = Vec::new();
                black_moves(king, rook, black, &mut replies);
                if target == sq("c1") {
                    assert!(replies.is_empty());
                    assert!(rook_hits(rook, black, king));
                    assert!(!play.quick_active());
                } else {
                    assert_eq!(replies.len(), 1);
                    assert!(!replies[0].1);
                    black = replies[0].0;
                }
            }
        }
    }
    assert_eq!(counts, [28, 28]);
}

#[test]
fn preparation_keeps_both_axis_choices_and_does_not_choose_the_axis() {
    let actions = allowed_moves(sq("c4"), sq("d1"), sq("a6"), None);
    let mut movements: Vec<_> = actions.iter().map(|action| action.movement).collect();
    movements.sort_unstable();
    let mut expected = vec![(sq("c4"), sq("d5")), (sq("c4"), sq("b1"))];
    expected.sort_unstable();
    assert_eq!(movements, expected);
    assert!(
        actions
            .iter()
            .all(|action| action.rule == Rule::B1 && action.next_axis.is_none())
    );
}

#[test]
fn optional_extension_takes_the_switch_and_core_keeps_its_axis() {
    let (king, rook, black) = (sq("a1"), sq("b2"), sq("e3"));
    let core = allowed_moves(king, rook, black, Some(Axis::Rank));
    assert_eq!(core.len(), 1);
    assert_eq!(core[0].movement, (sq("b1"), rook));
    assert_eq!(core[0].rule, Rule::FR5);
    let optimized = optimized_moves(king, rook, black, Some(Axis::Rank));
    assert_eq!(optimized.len(), 1);
    assert_eq!(optimized[0].movement, (king, sq("c2")));
    assert_eq!(optimized[0].rule, Rule::FR0);
    let mut play = Play::optimized(king, rook, black);
    play.advance(optimized[0]);
    assert_eq!(play.axis(), Some(Axis::File));
    assert_eq!(
        play.moves(king, sq("c2"), sq("f3")),
        optimized_moves(king, sq("c2"), sq("f3"), Some(Axis::File))
    );
}
