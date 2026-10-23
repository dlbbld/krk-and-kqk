//! Development queen half-board rule priorities and held-axis continuations.
use krk_and_kqk::board::{adjacent, square_at};
use krk_and_kqk::core::corner_frame;
use krk_and_kqk::kqk::half::{Axis, Play, RULES, Rule, allowed_moves};
use krk_and_kqk::kqk::position::{black_moves, legal_wtm, queen_hits};

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}

#[test]
fn b1_keeps_the_guarded_mate_in_every_orientation() {
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        let (king, queen, black) = (t("c1"), t("c3"), t("a2"));
        let moves = Play::new(king, queen, black).moves(king, queen, black);
        assert!(moves.iter().all(|action| action.rule == Rule::B1));
        assert!(
            moves
                .iter()
                .any(|action| action.movement == (king, t("b2")))
        );
        let mut replies = Vec::new();
        black_moves(king, t("b2"), black, &mut replies);
        assert!(replies.is_empty());
        assert!(queen_hits(t("b2"), black, king));
    }
}

#[test]
fn local_queen_restrictions_precede_minimum_and_rule_selection_in_every_frame() {
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let rank = t(sq("a1")) % 8 == t(sq("a8")) % 8;
        let axis = if rank { Axis::Rank } else { Axis::File };
        for (queen, destination, number) in [("c5", "e7", 1), ("b6", "h6", 2)] {
            let (king, queen, black) = (t(sq("a1")), t(sq(queen)), t(sq("a8")));
            assert!(legal_wtm(king, queen, black));
            let actions = allowed_moves(king, queen, black, Some(axis));
            assert_eq!(actions.len(), 1);
            let expected = match (rank, number) {
                (true, 1) => Rule::FR1,
                (false, 1) => Rule::FF1,
                (true, 2) => Rule::FR2,
                (false, 2) => Rule::FF2,
                _ => unreachable!(),
            };
            assert_eq!(actions[0].rule, expected);
            assert_eq!(actions[0].movement, (king, t(sq(destination))));
            assert_eq!(actions[0].next_axis, Some(axis));
            let mut replies = Vec::new();
            black_moves(king, actions[0].movement.1, black, &mut replies);
            assert!(!replies.is_empty());
            assert!(replies.iter().all(|r| !r.1));
        }
    }
}

#[test]
fn b1_excludes_the_diagonal_corner_trap_before_selecting_a_rule() {
    // Kd3/Qd1 v Kb2: Qc2+ Ka1, rank play Kc3 would stalemate.
    // With both knight-distance destinations excluded, B3 supplies Qh1.
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        let (king, queen, black) = (t("d3"), t("d1"), t("b2"));
        let actions = Play::new(king, queen, black).moves(king, queen, black);
        assert_eq!(actions.len(), 1);
        assert_eq!(actions[0].rule, Rule::B3);
        assert_eq!(actions[0].movement, (king, t("h1")));
    }
}

#[test]
fn noncorner_edge_king_does_not_exclude_a_safe_king_approach() {
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let axis = if t(sq("a1")) % 8 == t(sq("a8")) % 8 {
            Axis::Rank
        } else {
            Axis::File
        };
        // Qc7 is a knight's move from Ke8; Kb2 is safe, with ...Kf8 available.
        let (king, queen, black) = (t(sq("a1")), t(sq("c7")), t(sq("e8")));
        let actions = allowed_moves(king, queen, black, Some(axis));
        assert_eq!(actions.len(), 1);
        assert_eq!(actions[0].movement, (t(sq("b2")), queen));
        assert_eq!(
            actions[0].rule,
            if axis == Axis::Rank {
                Rule::FR6
            } else {
                Rule::FF6
            }
        );
        let mut replies = Vec::new();
        black_moves(t(sq("b2")), queen, black, &mut replies);
        assert_eq!(replies, vec![(t(sq("f8")), false)]);
    }
}

#[test]
fn corner_opposition_startup_choices_all_mate() {
    let (king, queen, black) = (sq("a3"), sq("c2"), sq("a1"));
    let actions = Play::new(king, queen, black).moves(king, queen, black);
    assert!(!actions.is_empty());
    for action in actions {
        assert_eq!(action.rule, Rule::Z1);
        let (k, q) = action.movement;
        let mut replies = Vec::new();
        black_moves(k, q, black, &mut replies);
        assert!(replies.is_empty() && queen_hits(q, black, k));
    }
}

#[test]
fn blocked_shift_finishes_in_four_white_moves_against_every_reply_in_every_frame() {
    fn follow(play: Play, king: u8, queen: u8, black: u8, expected: &[Rule]) {
        let choices = play.moves(king, queen, black);
        assert_eq!(choices.len(), 1);
        let action = choices[0];
        assert_eq!(action.rule, expected[0]);
        let mut next = play;
        next.advance(action);
        let (k, q) = action.movement;
        let mut replies = Vec::new();
        black_moves(k, q, black, &mut replies);
        if expected.len() == 1 {
            assert!(replies.is_empty() && queen_hits(q, black, k));
        } else {
            assert!(!replies.is_empty());
            for (b, capture) in replies {
                assert!(!capture);
                follow(next, k, q, b, &expected[1..]);
            }
        }
    }
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let (k, q, b) = (t(sq("d7")), t(sq("c7")), t(sq("a8")));
        follow(
            Play::new(k, q, b),
            k,
            q,
            b,
            &[Rule::Z3, Rule::Z4, Rule::Z5, Rule::Z6],
        );
    }
}

#[test]
fn special_check_uses_the_adjacent_corners_diagonal_in_every_frame() {
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let (k, q, b) = (t(sq("d8")), t(sq("c6")), t(sq("b8")));
        let axis = if t(sq("a1")) % 8 == t(sq("a8")) % 8 {
            Axis::File
        } else {
            Axis::Rank
        };
        let choices = Play::ordinary(Some(axis)).moves(k, q, b);
        assert_eq!(choices.len(), 1);
        assert_eq!(choices[0].movement, (k, t(sq("b5"))));
        assert_eq!(
            choices[0].rule,
            if axis == Axis::File {
                Rule::FF4
            } else {
                Rule::FR4
            }
        );
    }
}

#[test]
fn corner_opposition_precedes_a_stalemating_shift_and_wall_entry_can_leave_the_wall() {
    let (q, b) = (sq("c7"), sq("a8"));
    let choices = Play::new(sq("c8"), q, b).moves(sq("c8"), q, b);
    assert!(choices.iter().all(|a| a.rule == Rule::Z1));
    let mut play = Play::new(sq("d8"), q, b);
    let choices = play.moves(sq("d8"), q, b);
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].movement, (sq("d8"), sq("d7")));
    play.advance(choices[0]);
    let choices = play.moves(sq("d8"), sq("d7"), sq("b8"));
    assert!(!choices.is_empty());
    assert!(
        choices
            .iter()
            .all(|a| a.rule == Rule::Z5 && [sq("e7"), sq("e8")].contains(&a.movement.0))
    );
}

#[test]
fn phase_one_preserves_choice_then_holds_the_axis_selected_on_a_later_turn() {
    let (king, queen, black) = (sq("a1"), sq("c1"), sq("a8"));
    let mut play = Play::new(king, queen, black);
    let actions = play.moves(king, queen, black);
    assert_eq!(actions.len(), 2);
    assert!(
        actions
            .iter()
            .all(|a| a.rule == Rule::B1 && a.next_axis.is_none())
    );
    let chosen = *actions.iter().find(|a| a.movement.1 == sq("c6")).unwrap();
    play.advance(chosen);
    assert_eq!(play.axis(), None);
    let later = play.moves(king, sq("c6"), sq("b8"));
    assert!(!later.is_empty());
    assert!(later.iter().all(|a| a.next_axis == Some(Axis::Rank)));
    play.advance(later[0]);
    assert_eq!(play.axis(), Some(Axis::Rank));

    let free = Play::new(sq("a1"), sq("c3"), sq("e4"));
    let choices = free.moves(sq("a1"), sq("c3"), sq("e4"));
    assert!(choices.iter().any(|a| a.next_axis == Some(Axis::Rank)));
    assert!(choices.iter().any(|a| a.next_axis == Some(Axis::File)));
}

#[test]
fn daniels_preparation_example_uses_b2_then_b3_after_both_replies() {
    let actions = Play::new(sq("c4"), sq("g4"), sq("a4")).moves(sq("c4"), sq("g4"), sq("a4"));
    assert!(actions.iter().all(|a| a.rule == Rule::B2));
    assert!(actions.iter().any(|a| a.movement.1 == sq("h4")));
    for black in [sq("a3"), sq("a5")] {
        let actions = Play::ordinary(None).moves(sq("c4"), sq("h4"), black);
        assert_eq!(actions.len(), 2);
        assert!(actions.iter().all(|a| a.rule == Rule::B3));
    }
}

#[test]
fn corner_preparation_uses_b4_in_every_orientation() {
    // Kb1/Qa1 v Kd2: the queen is already in a corner; Qa8 and Qh8
    // are the two safe moves to another corner. Qh1 is blocked by our king.
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        let (king, queen, black) = (t("b1"), t("a1"), t("d2"));
        let actions = Play::new(king, queen, black).moves(king, queen, black);
        assert_eq!(actions.len(), 2);
        assert!(actions.iter().all(|a| a.rule == Rule::B4));
        for destination in [t("a8"), t("h8")] {
            assert!(actions.iter().any(|a| a.movement == (king, destination)));
        }
    }
}

#[test]
fn removed_evade_rules_have_no_condition_in_legal_white_to_move_positions() {
    assert_eq!(RULES.len(), 22);
    assert!(
        RULES
            .iter()
            .all(|rule| !rule.label().contains("Evade queen"))
    );
    let mut starts = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if legal_wtm(king, queen, black) {
                    starts += 1;
                    assert!(!adjacent(queen, black));
                }
            }
        }
    }
    assert_eq!(starts, 144508);
}

#[test]
fn invalid_white_to_move_positions_supply_no_move() {
    for (king, queen, black) in [(0, 0, 63), (0, 1, 2), (64, 1, 63)] {
        assert!(allowed_moves(king, queen, black, None).is_empty());
    }
}

#[test]
fn standard_checks_stay_straight_for_unrelated_corners_in_every_frame() {
    for frame in 0..8 {
        let t = |name: &str| corner_frame(frame, sq(name));
        let axis = if t("a1") % 8 == t("a8") % 8 {
            Axis::Rank
        } else {
            Axis::File
        };
        for (king, queen, black, destination, mate) in [
            ("e4", "g5", "e6", "g6", false),
            ("a5", "d6", "a7", "d7", false),
            ("b6", "d7", "b8", "d8", true),
        ] {
            let (k, q, b) = (t(king), t(queen), t(black));
            assert!(legal_wtm(k, q, b));
            let actions = Play::ordinary(Some(axis)).moves(k, q, b);
            assert_eq!(actions.len(), 1);
            assert_eq!(actions[0].movement, (k, t(destination)));
            assert_eq!(
                actions[0].rule,
                if axis == Axis::Rank {
                    Rule::FR5
                } else {
                    Rule::FF5
                }
            );
            if mate {
                let mut replies = Vec::new();
                black_moves(k, t(destination), b, &mut replies);
                assert!(replies.is_empty() && queen_hits(t(destination), b, k));
            }
        }
    }
}
