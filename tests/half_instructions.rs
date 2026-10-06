//! Half-board rule choices and remembered Q1/axis state.
use krk_and_kqk::board::square_at;
use krk_and_kqk::core::{black_moves, corner_frame, legal_wtm, rook_hits};
use krk_and_kqk::half::{Axis, Play, Rule, allowed_moves};

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}

#[test]
fn q1_follows_the_prescribed_three_rook_moves_in_every_corner() {
    for orientation in 0..8 {
        let transform = |square| corner_frame(orientation, square);
        let king = transform(sq("a3"));
        for rank in 1..=7 {
            let mut rook = transform(square_at(1, rank));
            let mut black = transform(sq("a1"));
            assert!(legal_wtm(king, rook, black));
            let mut play = Play::new(king, rook, black);
            let next_rank = if rank < 7 { rank + 1 } else { rank - 1 };
            for target in [square_at(2, rank), square_at(2, next_rank), sq("c1")] {
                assert!(play.quick_active());
                let actions = play.moves(king, rook, black);
                assert_eq!(actions.len(), 1);
                assert_eq!(actions[0].rule, Rule::Q1);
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
            .all(|action| action.rule == Rule::P3 && action.next_axis.is_none())
    );
}

#[test]
fn an_optional_switch_can_be_declined_and_each_action_carries_its_axis() {
    let king = sq("a1");
    let rook = sq("b2");
    let black = sq("e3");
    let actions = allowed_moves(king, rook, black, Some(Axis::Rank));
    let switch = actions
        .iter()
        .find(|action| action.movement == (king, sq("c2")))
        .unwrap();
    let stay = actions
        .iter()
        .find(|action| action.movement == (sq("b1"), rook))
        .unwrap();
    assert_eq!(
        (switch.rule, switch.next_axis),
        (Rule::CR1, Some(Axis::File))
    );
    assert_eq!((stay.rule, stay.next_axis), (Rule::CR5, Some(Axis::Rank)));
    let mut play = Play::ordinary(Some(Axis::Rank));
    play.advance(*switch);
    assert_eq!(play.axis(), Some(Axis::File));
}
