//! Only the checked corner component is asserted here; the full draft fails.
use krk_and_kqk::board::{corner_opposition, is_corner, knight_distance, square_at};
use krk_and_kqk::core::corner_frame;
use krk_and_kqk::kqk::position::{black_moves, legal_wtm, queen_hits};
use krk_and_kqk::kqk::quarter::{Play, Rule};
use std::collections::HashMap;

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}

#[test]
fn approved_wall_step_is_explicit_in_all_eight_frames() {
    for frame in 0..8 {
        let t = |s| corner_frame(frame, s);
        let (k, q, b) = (t(sq("d8")), t(sq("c7")), t(sq("a8")));
        let mut play = Play::new(k, q, b);
        let choices = play.moves(k, q, b);
        assert_eq!(choices.len(), 1);
        assert_eq!(choices[0].rule, Rule::Z2);
        assert_eq!(choices[0].movement, (k, t(sq("d7"))));
        play.advance(choices[0]);
        let choices = play.moves(k, t(sq("d7")), t(sq("b8")));
        assert_eq!(choices.len(), 1);
        assert_eq!(choices[0].rule, Rule::Z5);
        assert_eq!(choices[0].movement, (t(sq("e8")), t(sq("d7"))));
    }
}

#[test]
fn ordinary_r1_one_line_exit_follows_the_written_finishing_continuation() {
    let (k, q, b) = (sq("d3"), sq("e4"), sq("f1"));
    let mut play = Play::new(k, q, b);
    let choices = play.moves(k, q, b);
    let action = *choices
        .iter()
        .find(|a| a.movement == (k, sq("e2")))
        .unwrap();
    assert_eq!(action.rule, Rule::R1);
    play.advance(action);
    let next = play.moves(k, sq("e2"), sq("g1"));
    assert!(!next.is_empty());
    assert!(next.iter().all(|a| matches!(a.rule, Rule::T1 | Rule::M1)));
}

#[test]
fn all_corner_component_choices_and_replies_mate_without_asserting_the_full_draft() {
    type State = (u8, u8, u8, Play);
    fn bound(state: State, cache: &mut HashMap<State, usize>, depth: usize) -> usize {
        if let Some(&v) = cache.get(&state) {
            return v;
        }
        assert!(depth < 12, "corner component must terminate");
        let (k, q, b, play) = state;
        let choices = play.moves(k, q, b);
        assert!(!choices.is_empty());
        let mut worst = 1;
        for action in choices {
            assert!(matches!(
                action.rule,
                Rule::Z1 | Rule::Z2 | Rule::Z3 | Rule::Z4 | Rule::Z5 | Rule::T1 | Rule::M1
            ));
            let (nk, nq) = action.movement;
            let mut next = play;
            next.advance(action);
            let mut replies = Vec::new();
            black_moves(nk, nq, b, &mut replies);
            if replies.is_empty() {
                assert!(queen_hits(nq, b, nk));
            }
            for (nb, capture) in replies {
                assert!(!capture);
                worst = worst.max(1 + bound((nk, nq, nb, next), cache, depth + 1));
            }
        }
        cache.insert(state, worst);
        worst
    }
    let mut count = 0;
    let mut maximum = 0;
    let mut cache = HashMap::new();
    for k in 0..64 {
        for q in 0..64 {
            for b in 0..64 {
                if legal_wtm(k, q, b)
                    && is_corner(b)
                    && (corner_opposition(k, b) || knight_distance(q, b))
                {
                    count += 1;
                    maximum = maximum.max(bound((k, q, b, Play::new(k, q, b)), &mut cache, 0));
                }
            }
        }
    }
    assert_eq!(count, 832);
    assert_eq!(maximum, 9);
}

#[test]
fn fixed_finish_reaches_support_before_the_single_queen_destination_in_every_frame() {
    for frame in 0..8 {
        let t = |s| corner_frame(frame, sq(s));
        let q = t("d7");
        let mut play = Play::new(t("d6"), q, t("a8"));
        let choices = play.moves(t("d6"), q, t("a8"));
        assert_eq!(choices.len(), 2);
        assert!(choices.iter().all(|a| a.rule == Rule::T1));
        assert!(choices.iter().any(|a| a.movement == (t("c5"), q)));
        let approach = *choices.iter().find(|a| a.movement == (t("c6"), q)).unwrap();
        play.advance(approach);
        let choices = play.moves(t("c6"), q, t("b8"));
        assert_eq!(choices.len(), 1);
        assert_eq!(choices[0].rule, Rule::T1);
        assert_eq!(choices[0].movement, (t("b6"), q));
        play.advance(choices[0]);
        for black in [t("a8"), t("b8")] {
            let mates = play.moves(t("b6"), q, black);
            assert_eq!(mates.len(), 1);
            assert_eq!(mates[0].rule, Rule::M1);
            assert_eq!(mates[0].movement, (t("b6"), t("b7")));
            let mut replies = Vec::new();
            black_moves(t("b6"), t("b7"), black, &mut replies);
            assert!(replies.is_empty() && queen_hits(t("b7"), black, t("b6")));
        }
    }
}
