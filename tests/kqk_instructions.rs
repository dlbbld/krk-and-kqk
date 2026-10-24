//! Full instructed move sets, without deterministic square preferences.
use krk_and_kqk::board::square_at;
use krk_and_kqk::kqk::knight_approach::{Phase, Play, Rule, rule_moves};
use std::collections::BTreeSet;

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}
fn example(king: &str, queen: &str, black: &str, rule: Rule, moves: &[(&str, &str)]) {
    let (actual_rule, actual) = rule_moves(sq(king), sq(queen), sq(black));
    assert_eq!(actual_rule, Some(rule));
    let expected: BTreeSet<_> = moves.iter().map(|&(k, q)| (sq(k), sq(q))).collect();
    assert_eq!(actual.len(), expected.len());
    assert_eq!(actual.into_iter().collect::<BTreeSet<_>>(), expected);
}

#[test]
fn reaching_knight_distance_keeps_both_queen_moves() {
    example("a1", "b1", "d4", Rule::K1, &[("a1", "b3"), ("a1", "c2")]);
}

#[test]
fn phase_two_rejects_knight_distance_that_stalemates_black() {
    let mut play = Play::new(sq("d6"), sq("h2"), sq("b8"));
    let build = play
        .moves(sq("d6"), sq("h2"), sq("b8"))
        .into_iter()
        .find(|a| a.movement.1 == sq("h7"))
        .unwrap();
    assert_eq!(build.rule, Rule::C1);
    play.advance(build);
    assert_eq!(play.phase, Phase::ReachKnightDistance);
    let choices = play.moves(sq("d6"), sq("h7"), sq("a8"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::K3);
    assert_eq!(choices[0].movement, (sq("d6"), sq("d7")));
    assert!(
        krk_and_kqk::kqk::knight_approach::final_squares(sq("d6"), sq("d7"), sq("a8")).is_some()
    );
    play.advance(choices[0]);
    assert_eq!(play.phase, Phase::Mate);
    let support_moves = play.moves(sq("d6"), sq("d7"), sq("b8"));
    assert_eq!(support_moves.len(), 2);
    assert!(support_moves.iter().all(|a| a.rule == Rule::M1));
    assert_eq!(
        support_moves
            .iter()
            .map(|a| a.movement)
            .collect::<BTreeSet<_>>(),
        BTreeSet::from([(sq("c5"), sq("d7")), (sq("c6"), sq("d7"))])
    );
}

#[test]
fn building_keeps_every_cage_size_except_forbidden() {
    example(
        "a1",
        "g1",
        "f4",
        Rule::C1,
        &[
            ("a1", "b1"),
            ("a1", "c1"),
            ("a1", "d1"),
            ("a1", "e1"),
            ("a1", "g2"),
            ("a1", "h2"),
            ("a1", "c5"),
            ("a1", "b6"),
        ],
    );
}

#[test]
fn geometric_validity_and_local_c1_k2_safety_are_distinct() {
    use krk_and_kqk::board::adjacent;
    use krk_and_kqk::kqk::knight_approach::cage_excluding_forbidden;
    use krk_and_kqk::kqk::position::legal_wtm;

    // With Black to move this cage is not forbidden, though Kxc2 is
    // legal. The cage definition no longer makes a safety promise.
    assert!(cage_excluding_forbidden(sq("a1"), sq("c2"), sq("d3")).is_some());
    let mut checked = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, queen, black) {
                    continue;
                }
                for action in Play::new(king, queen, black).moves(king, queen, black) {
                    if matches!(action.rule, Rule::C1 | Rule::K2) {
                        let (k, q) = action.movement;
                        assert_eq!(k, king);
                        assert!(adjacent(k, q) || !adjacent(black, q));
                        assert!(cage_excluding_forbidden(k, q, black).is_some());
                        checked += 1;
                    }
                }
            }
        }
    }
    assert!(checked > 0);
}
#[test]
fn c1_can_cross_black_lines_when_building_the_first_cage() {
    example(
        "a1",
        "c1",
        "b5",
        Rule::C1,
        &[
            ("a1", "c2"),
            ("a1", "d2"),
            ("a1", "a3"),
            ("a1", "c3"),
            ("a1", "e3"),
            ("a1", "f4"),
        ],
    );
    example("a1", "e1", "c2", Rule::C1, &[("a1", "b1"), ("a1", "b4")]);
}

#[test]
fn support_approach_keeps_all_closest_destinations_and_the_needed_detour() {
    example(
        "e3",
        "b5",
        "a8",
        Rule::M1,
        &[("d4", "b5"), ("e4", "b5"), ("f4", "b5")],
    );
    example("e4", "b4", "a2", Rule::M1, &[("d3", "b4")]);
    example("e8", "d7", "a8", Rule::M1, &[("e7", "d7")]);
}
#[test]
fn corner_finish_steps_towards_the_nearest_edge_in_either_direction() {
    let play = Play {
        phase: Phase::ReachFinalCage,
    };
    for (queen, destination) in [("c4", "b4"), ("d3", "d2")] {
        let actions = play.moves(sq("e5"), sq(queen), sq("a1"));
        assert_eq!(actions.len(), 1);
        assert_eq!(actions[0].rule, Rule::F1);
        assert_eq!(actions[0].movement, (sq("e5"), sq(destination)));
        let mut after = play;
        after.advance(actions[0]);
        assert_eq!(after.phase, Phase::Mate);
    }
}

#[test]
fn available_mates_do_not_override_cage_building() {
    example("d3", "h8", "d1", Rule::C1, &[("d3", "b2"), ("d3", "h2")]);
}

#[test]
fn adjacency_keeps_different_cage_sizes_without_comparing_them() {
    example(
        "a1",
        "b1",
        "f7",
        Rule::K2,
        &[("a1", "e1"), ("a1", "b6"), ("a1", "e4")],
    );
}

#[test]
fn m2_moves_only_to_the_defined_mating_square() {
    example("c2", "b4", "a2", Rule::M2, &[("c2", "b2")]);
}

#[test]
fn z1_keeps_every_mate_in_one_and_excludes_preparation_moves() {
    example(
        "c1",
        "c2",
        "a1",
        Rule::ZA1,
        &[("c1", "b1"), ("c1", "b2"), ("c1", "a4")],
    );
    example("c1", "d1", "a1", Rule::ZA1, &[("c1", "a4")]);
}

#[test]
fn z1_covers_exactly_corner_opposition_and_all_choices_mate_in_one() {
    use krk_and_kqk::kqk::position::{black_moves, legal_wtm, queen_hits};
    let mut starts = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, queen, black) {
                    continue;
                }
                let (kx, ky) = ((king % 8) as i32, (king / 8) as i32);
                let (bx, by) = ((black % 8) as i32, (black / 8) as i32);
                let expected = [0, 7].contains(&bx)
                    && [0, 7].contains(&by)
                    && ((kx == bx && (ky - by).abs() == 2) || (ky == by && (kx - bx).abs() == 2));
                let play = Play::new(king, queen, black);
                assert_eq!(play.phase == Phase::Quick, expected);
                if !expected {
                    continue;
                }
                starts += 1;
                let choices = play.moves(king, queen, black);
                assert!(!choices.is_empty());
                for action in choices {
                    assert_eq!(action.rule, Rule::ZA1);
                    let (k, q) = action.movement;
                    let mut replies = Vec::new();
                    black_moves(k, q, black, &mut replies);
                    assert!(replies.is_empty());
                    assert!(queen_hits(q, black, k));
                }
            }
        }
    }
    assert_eq!(starts, 376);
}

#[test]
fn z2_covers_every_guarded_knight_corner_picture_after_z1_and_always_mates() {
    use krk_and_kqk::kqk::position::{black_moves, legal_wtm, queen_hits};
    let mut starts = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, queen, black) {
                    continue;
                }
                let (kx, ky) = ((king % 8) as i32, (king / 8) as i32);
                let (qx, qy) = ((queen % 8) as i32, (queen / 8) as i32);
                let (bx, by) = ((black % 8) as i32, (black / 8) as i32);
                let corner = [0, 7].contains(&bx) && [0, 7].contains(&by);
                let opposition =
                    (kx == bx && (ky - by).abs() == 2) || (ky == by && (kx - bx).abs() == 2);
                let knight = matches!(((qx - bx).abs(), (qy - by).abs()), (1, 2) | (2, 1));
                let (tx, ty) = (if bx == 0 { 1 } else { 6 }, if by == 0 { 1 } else { 6 });
                let guarded = (kx - tx).abs().max((ky - ty).abs()) == 1;
                let expected = corner && !opposition && knight && guarded;
                let play = Play::new(king, queen, black);
                assert_eq!(play.phase == Phase::QuickKnightMate, expected);
                if !expected {
                    continue;
                }
                starts += 1;
                let choices = play.moves(king, queen, black);
                assert_eq!(choices.len(), 1);
                let action = choices[0];
                assert_eq!(action.rule, Rule::ZB1);
                assert_eq!(action.movement, (king, square_at(tx, ty)));
                let mut replies = Vec::new();
                black_moves(action.movement.0, action.movement.1, black, &mut replies);
                assert!(replies.is_empty());
                assert!(queen_hits(action.movement.1, black, king));
            }
        }
    }
    assert_eq!(starts, 16);
}

#[test]
fn four_square_cages_are_allowed_but_six_square_cages_remain_forbidden() {
    use krk_and_kqk::kqk::knight_approach::cage_excluding_forbidden;
    assert!(cage_excluding_forbidden(sq("c6"), sq("b7"), sq("a8")).is_some());
    assert!(cage_excluding_forbidden(sq("c6"), sq("c7"), sq("a8")).is_none());
    assert!(cage_excluding_forbidden(sq("c6"), sq("b6"), sq("a8")).is_none());
    assert!(cage_excluding_forbidden(sq("c6"), sq("d7"), sq("a8")).is_some());
}

#[test]
fn edge_to_interior_move_is_mandatory_and_orthogonal() {
    example("f1", "a2", "c3", Rule::F2, &[("f1", "e2")]);
}

#[test]
fn edge_queen_can_restore_knight_distance_along_the_edge() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("e2"));
    assert_eq!(play.phase, Phase::ReachKnightDistance);
    let action = play
        .moves(sq("a1"), sq("b1"), sq("e2"))
        .into_iter()
        .find(|a| a.movement.1 == sq("c1"))
        .unwrap();
    play.advance(action);
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let choices = play.moves(sq("a1"), sq("c1"), sq("f2"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::F3);
    assert_eq!(choices[0].movement, (sq("a1"), sq("d1")));
}

#[test]
fn an_edge_queen_without_knight_distance_uses_follow() {
    let mut play = Play::new(sq("a1"), sq("c2"), sq("e3"));
    let first = play.moves(sq("a1"), sq("c2"), sq("e3"));
    assert_eq!(first.len(), 1);
    assert_eq!(first[0].movement, (sq("a1"), sq("d1")));
    play.advance(first[0]);
    let choices = play.moves(sq("a1"), sq("d1"), sq("e4"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::F3);
    assert_eq!(choices[0].movement, (sq("a1"), sq("d2")));
}

#[test]
fn reaching_the_corner_requires_the_final_cage_instead_of_stalemate() {
    let mut play = Play::new(sq("e5"), sq("d3"), sq("b2"));
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let action = play
        .moves(sq("e5"), sq("d3"), sq("b2"))
        .into_iter()
        .find(|a| a.movement.1 == sq("c4"))
        .unwrap();
    play.advance(action);
    let choices = play.moves(sq("e5"), sq("c4"), sq("a1"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::F1);
    assert_eq!(choices[0].movement, (sq("e5"), sq("b4")));
    play.advance(choices[0]);
    assert_eq!(play.phase, Phase::Mate);
}

#[test]
fn follow_keeps_both_the_final_cage_move_and_the_nonfinal_move() {
    let play = Play {
        phase: Phase::ReachFinalCage,
    };
    let choices = play.moves(sq("a1"), sq("c4"), sq("a7"));
    assert_eq!(choices.len(), 2);
    assert!(choices.iter().all(|choice| choice.rule == Rule::F3));
    let expected = BTreeSet::from([(sq("a1"), sq("b5")), (sq("a1"), sq("c6"))]);
    assert_eq!(
        choices.iter().map(|c| c.movement).collect::<BTreeSet<_>>(),
        expected
    );
    for choice in choices {
        let mut after = play;
        after.advance(choice);
        assert_eq!(
            after.phase,
            if choice.movement.1 == sq("b5") {
                Phase::Mate
            } else {
                Phase::ReachFinalCage
            }
        );
    }
}

#[test]
fn king_march_stays_outside_the_cage_walls() {
    example("a1", "f2", "d3", Rule::F4, &[("b1", "f2")]);
}

#[test]
fn f4_keeps_both_outside_steps_when_the_cage_limits_the_king() {
    example("d1", "f2", "d3", Rule::F4, &[("c1", "f2"), ("e1", "f2")]);
    example("b1", "c2", "a3", Rule::F4, &[("a1", "c2"), ("c1", "c2")]);
}

#[test]
fn f4_keeps_outside_steps_even_when_closer_steps_are_available() {
    example(
        "b1",
        "c7",
        "d5",
        Rule::F4,
        &[("a1", "c7"), ("a2", "c7"), ("b2", "c7")],
    );
}

#[test]
fn f4_allows_moving_farther_from_black_and_keeps_phase_three() {
    let mut play = Play::new(sq("c3"), sq("g1"), sq("d5"));
    let build = play.moves(sq("c3"), sq("g1"), sq("d5"))[0];
    assert_eq!(build.rule, Rule::C1);
    assert_eq!(build.movement, (sq("c3"), sq("g4")));
    play.advance(build);
    let choices = play.moves(sq("c3"), sq("g4"), sq("e5"));
    assert_eq!(
        choices.iter().map(|a| a.movement).collect::<BTreeSet<_>>(),
        BTreeSet::from([
            (sq("b2"), sq("g4")),
            (sq("c2"), sq("g4")),
            (sq("d2"), sq("g4")),
            (sq("b3"), sq("g4")),
            (sq("d3"), sq("g4")),
        ]),
    );
    assert!(choices.iter().all(|a| a.rule == Rule::F4));
    let farther = *choices.iter().find(|a| a.movement.0 == sq("b2")).unwrap();
    play.advance(farther);
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let mut replies = Vec::new();
    krk_and_kqk::kqk::position::black_moves(sq("b2"), sq("g4"), sq("e5"), &mut replies);
    assert!(!replies.is_empty());
    for (black, capture) in replies {
        assert!(!capture);
        let queen_moves = play.moves(sq("b2"), sq("g4"), black);
        assert!(!queen_moves.is_empty());
        assert!(queen_moves.iter().all(|a| a.rule == Rule::F3));
    }
}

#[test]
fn support_phase_excludes_forbidden_cages_before_freezing_the_queen() {
    assert!(
        krk_and_kqk::kqk::knight_approach::final_squares(sq("c8"), sq("d6"), sq("a7")).is_none()
    );
    example("c8", "d6", "a7", Rule::C1, &[("c8", "b4"), ("c8", "b8")]);
}

#[test]
fn merged_mating_phase_approaches_before_moving_the_queen() {
    let mut play = Play::new(sq("d5"), sq("b5"), sq("a8"));
    assert_eq!(play.phase, Phase::Mate);
    let actions = play.moves(sq("d5"), sq("b5"), sq("a8"));
    assert_eq!(actions.len(), 2);
    assert_eq!(actions[0].rule, Rule::M1);
    assert_eq!(actions[0].movement, (sq("c6"), sq("b5")));
    play.advance(actions[0]);
    assert_eq!(play.phase, Phase::Mate);
    let approach = play.moves(sq("c6"), sq("b5"), sq("a7"));
    assert_eq!(approach.len(), 1);
    assert_eq!(approach[0].movement, (sq("c7"), sq("b5")));
    play.advance(approach[0]);
    assert_eq!(play.phase, Phase::Mate);
    let mates = play.moves(sq("c7"), sq("b5"), sq("a8"));
    assert!(!mates.is_empty());
    assert!(mates.iter().all(|a| a.rule == Rule::M2));
}

#[test]
fn edge_exception_applies_to_ranks_and_files() {
    example("a1", "h5", "f6", Rule::F2, &[("a1", "d5")]);
    example("a1", "e8", "g7", Rule::F2, &[("a1", "e6")]);
}

#[test]
fn c1_rejects_a_checking_cage_with_only_one_unattacked_square() {
    example("c2", "h3", "a2", Rule::C3, &[("c2", "h1"), ("c2", "h8")]);
}

#[test]
fn c1_still_bars_the_knight_posts_when_black_is_on_the_corner() {
    example(
        "d8",
        "c7",
        "a8",
        Rule::C1,
        &[
            ("d8", "c6"),
            ("d8", "c5"),
            ("d8", "c4"),
            ("d8", "c3"),
            ("d8", "c2"),
            ("d8", "c1"),
        ],
    );
}

#[test]
fn cage_preparation_uses_empty_edges_then_safe_corners() {
    example(
        "e6",
        "e2",
        "f8",
        Rule::C2,
        &[
            ("e6", "d1"),
            ("e6", "e1"),
            ("e6", "f1"),
            ("e6", "a2"),
            ("e6", "h2"),
            ("e6", "h5"),
            ("e6", "a6"),
        ],
    );
    example("a1", "h3", "c2", Rule::C3, &[("a1", "h1"), ("a1", "h8")]);
}

#[test]
fn cage_building_checks_phase_two_entry_after_black_replies() {
    let play = Play::new(sq("a1"), sq("g1"), sq("f4"));
    assert_eq!(play.phase, Phase::BuildCage);
    let choices = play.moves(sq("a1"), sq("g1"), sq("f4"));
    for (queen, expected) in [
        ("g2", Phase::ReachKnightDistance),
        ("b1", Phase::ReachKnightDistance),
    ] {
        let action = *choices
            .iter()
            .find(|action| action.movement.1 == sq(queen))
            .unwrap();
        let mut after = play;
        after.advance(action);
        assert_eq!(after.phase, expected);
    }
    let action = *choices
        .iter()
        .find(|action| action.movement.1 == sq("g2"))
        .unwrap();
    let mut after = play;
    after.advance(action);
    let continuation = after.moves(sq("a1"), sq("g2"), sq("e5"));
    assert!(!continuation.is_empty());
    assert!(continuation.iter().all(|a| a.rule == Rule::K1));
}

#[test]
fn black_leaving_knight_distance_does_not_return_to_phase_two() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("d4"));
    let action = play
        .moves(sq("a1"), sq("b1"), sq("d4"))
        .into_iter()
        .find(|a| a.movement.1 == sq("c2"))
        .unwrap();
    assert_eq!(action.rule, Rule::K1);
    play.advance(action);
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let actions = play.moves(sq("a1"), sq("c2"), sq("e5"));
    assert!(!actions.is_empty());
    assert!(actions.iter().all(|a| a.rule == Rule::F3));
    assert_eq!(play.phase, Phase::ReachFinalCage);
}

#[test]
fn adjacency_keeps_every_rank_or_file_choice() {
    example(
        "e1",
        "e2",
        "a8",
        Rule::K2,
        &[("e1", "b2"), ("e1", "b5"), ("e1", "e7")],
    );
    example(
        "a1",
        "b1",
        "g4",
        Rule::K2,
        &[("a1", "f1"), ("a1", "b3"), ("a1", "d3")],
    );
    example(
        "a1",
        "c1",
        "f6",
        Rule::K2,
        &[("a1", "e1"), ("a1", "e3"), ("a1", "c5")],
    );
}

#[test]
fn adjacency_can_repeat_before_knight_distance_creates_the_final_cage() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("g8"));
    for (queen, black, destination, rule, next) in [
        ("b1", "g8", "f5", Rule::K2, Phase::ContinuePreparation),
        ("f5", "h8", "d7", Rule::K2, Phase::ContinuePreparation),
        ("d7", "g8", "e7", Rule::K1, Phase::Mate),
    ] {
        let actions = play.moves(sq("a1"), sq(queen), sq(black));
        let action = *actions
            .iter()
            .find(|a| a.movement.1 == sq(destination))
            .unwrap();
        assert_eq!(action.rule, rule);
        play.advance(action);
        assert_eq!(play.phase, next);
    }
}

#[test]
fn adjacency_retries_k1_when_black_puts_the_queen_at_knight_distance() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("g4"));
    let action = *play
        .moves(sq("a1"), sq("b1"), sq("g4"))
        .iter()
        .find(|a| a.movement.1 == sq("d3"))
        .unwrap();
    assert_eq!(action.rule, Rule::K2);
    play.advance(action);
    assert_eq!(play.phase, Phase::ContinuePreparation);
    // ...Kf4 leaves Qd3 at knight distance; continuation still tries K1.
    let actions = play.moves(sq("a1"), sq("d3"), sq("f4"));
    assert_eq!(actions.len(), 1);
    assert_eq!(actions[0].rule, Rule::K1);
    assert_eq!(actions[0].movement, (sq("a1"), sq("e2")));
    play.advance(actions[0]);
    assert_eq!(play.phase, Phase::ReachFinalCage);
}

#[test]
fn c1_requires_two_unattacked_squares_and_completes_immediately() {
    example("d1", "d2", "b1", Rule::C1, &[("d1", "c3")]);
    assert_eq!(
        Play::new(sq("d1"), sq("c2"), sq("a1")).phase,
        Phase::BuildCage
    );
    let mut play = Play::new(sq("d1"), sq("d2"), sq("b1"));
    let action = play.moves(sq("d1"), sq("d2"), sq("b1"))[0];
    play.advance(action);
    assert_eq!(play.phase, Phase::ReachKnightDistance);
}
