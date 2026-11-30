//! Full instructed move sets, without deterministic square preferences.
use krk_and_kqk::board::square_at;
use krk_and_kqk::kqk::knight_follow::{Phase, Play, Rule, rule_moves};
use std::collections::BTreeSet;

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}
fn example(king: &str, queen: &str, black: &str, rule: Rule, moves: &[(&str, &str)]) {
    // F/M examples inspect the held phase, rather than restarting from the
    // phase the same board would have as a start.
    let phase = match rule {
        Rule::F1 | Rule::F2 | Rule::F3 | Rule::F4 | Rule::F5 => Some(Phase::ReachFinalCage),
        Rule::M1 | Rule::M2 | Rule::M3 | Rule::M4 => Some(Phase::Mate),
        _ => None,
    };
    let (actual_rule, actual) = if let Some(phase) = phase {
        let actions = Play { phase }.moves(sq(king), sq(queen), sq(black));
        (
            actions.first().map(|a| a.rule),
            actions.into_iter().map(|a| a.movement).collect(),
        )
    } else {
        rule_moves(sq(king), sq(queen), sq(black))
    };
    assert_eq!(actual_rule, Some(rule));
    let expected: BTreeSet<_> = moves.iter().map(|&(k, q)| (sq(k), sq(q))).collect();
    assert_eq!(actual.len(), expected.len());
    assert_eq!(actual.into_iter().collect::<BTreeSet<_>>(), expected);
}

#[test]
fn phase_two_offers_every_move_to_knight_distance() {
    example("a1", "b1", "d4", Rule::A1, &[("a1", "b3"), ("a1", "c2")]);
}

#[test]
fn phase_two_keeps_off_the_knight_posts_and_the_mating_square_of_a_corner() {
    let mut play = Play::new(sq("d6"), sq("h2"), sq("b8"));
    let build = play
        .moves(sq("d6"), sq("h2"), sq("b8"))
        .into_iter()
        .find(|a| a.movement.1 == sq("h7"))
        .unwrap();
    assert_eq!(build.rule, Rule::C1);
    play.advance(build);
    assert_eq!(play.phase, Phase::EstablishDistance);
    // Black's king in the corner: no square at knight distance keeps a valid
    // quarter cage, so A2 applies. c7 is a knight post and b7 the mating square.
    let choices = play.moves(sq("d6"), sq("h7"), sq("a8"));
    assert!(choices.iter().all(|a| a.rule == Rule::A2));
    assert_eq!(
        choices
            .iter()
            .map(|a| a.movement.1)
            .collect::<BTreeSet<_>>(),
        BTreeSet::from([sq("b1"), sq("d7"), sq("e7"), sq("f7"), sq("g7")]),
    );
    let lock = *choices.iter().find(|a| a.movement.1 == sq("d7")).unwrap();
    assert!(krk_and_kqk::kqk::knight_follow::final_squares(sq("d6"), sq("d7"), sq("a8")).is_some());
    play.advance(lock);
    assert_eq!(play.phase, Phase::ContinueDistance);
    // Black's reply puts the queen at knight distance: phase three is
    // skipped for the target cage, and phase four begins.
    let support_moves = play.moves(sq("d6"), sq("d7"), sq("b8"));
    assert_eq!(support_moves.len(), 1);
    assert_eq!(support_moves[0].rule, Rule::M1);
    assert_eq!(support_moves[0].movement, (sq("c6"), sq("d7")));
}

#[test]
fn phase_two_repeats_the_adjacent_line_move_until_knight_distance_is_in_reach() {
    example(
        "a1",
        "d1",
        "g7",
        Rule::A2,
        &[("a1", "d6"), ("a1", "f1"), ("a1", "f3")],
    );
    let mut play = Play::new(sq("a1"), sq("d1"), sq("g7"));
    let first = play
        .moves(sq("a1"), sq("d1"), sq("g7"))
        .into_iter()
        .find(|a| a.movement.1 == sq("f3"))
        .unwrap();
    play.advance(first);
    let second = play.moves(sq("a1"), sq("f3"), sq("h8"));
    assert!(second.iter().all(|a| a.rule == Rule::A2));
    assert_eq!(
        second.iter().map(|a| a.movement.1).collect::<BTreeSet<_>>(),
        BTreeSet::from([sq("b7"), sq("g2"), sq("g3"), sq("g4")]),
    );
    play.advance(*second.iter().find(|a| a.movement.1 == sq("g4")).unwrap());
    let third = play.moves(sq("a1"), sq("g4"), sq("h7"));
    assert_eq!(third.len(), 1);
    assert_eq!(third[0].rule, Rule::A1);
    assert_eq!(third[0].movement, (sq("a1"), sq("g5")));
    play.advance(third[0]);
    assert_eq!(play.phase, Phase::Mate);
}

#[test]
fn black_stepping_to_knight_distance_after_a2_leads_to_phase_three() {
    let mut play = Play::new(sq("a1"), sq("d1"), sq("g7"));
    let action = play
        .moves(sq("a1"), sq("d1"), sq("g7"))
        .into_iter()
        .find(|a| a.movement.1 == sq("d6"))
        .unwrap();
    assert_eq!(action.rule, Rule::A2);
    play.advance(action);
    let follow = play.moves(sq("a1"), sq("d6"), sq("f7"));
    assert_eq!(follow.len(), 1);
    assert_eq!(follow[0].rule, Rule::F4);
    assert_eq!(follow[0].movement, (sq("a1"), sq("e5")));
}

#[test]
fn building_keeps_every_cage_size() {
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
fn geometric_validity_and_local_c1_a2_safety_are_distinct() {
    use krk_and_kqk::board::adjacent;
    use krk_and_kqk::kqk::knight_follow::cage;
    use krk_and_kqk::kqk::position::legal_wtm;

    // With Black to move this block is a cage, though Kxc2 is
    // legal. The cage definition no longer makes a safety promise.
    assert!(cage(sq("a1"), sq("c2"), sq("d3")).is_some());
    let mut checked = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, queen, black) {
                    continue;
                }
                for action in Play::new(king, queen, black).moves(king, queen, black) {
                    if matches!(action.rule, Rule::C1 | Rule::A1 | Rule::A2) {
                        let (k, q) = action.movement;
                        assert_eq!(k, king);
                        assert!(adjacent(k, q) || !adjacent(black, q));
                        assert!(cage(k, q, black).is_some());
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
fn support_approach_uses_diagonals_shared_lines_and_the_walk_around_the_queen() {
    // 4.4 Approach diagonally.
    example("b1", "b5", "a8", Rule::M4, &[("c2", "b5")]);
    example("e3", "b5", "a8", Rule::M4, &[("d4", "b5")]);
    example("e4", "b4", "a2", Rule::M4, &[("d3", "b4")]);
    example("a1", "e2", "g1", Rule::M4, &[("b2", "e2")]);
    // 4.2 Approach along a rank or file.
    example("c2", "b5", "a7", Rule::M1, &[("c3", "b5")]);
    example("c1", "b4", "a2", Rule::M1, &[("c2", "b4")]);
    // 4.3 Walk around the queen: straight off the edge.
    example("e8", "d7", "a8", Rule::M3, &[("e7", "d7")]);
    example("d1", "e2", "g1", Rule::M3, &[("d2", "e2")]);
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
fn m2_moves_only_to_the_defined_mating_square() {
    example("c3", "b4", "a2", Rule::M2, &[("c3", "b2")]);
}

#[test]
fn corner_opposition_start_mates_in_phase_zero() {
    // Phase zero returned on 2026-11-25 as the corner mate.
    example("c1", "c2", "a1", Rule::Z1, &[("c1", "b2")]);
}

#[test]
fn phase_zero_mates_in_every_start_with_the_guarded_square_in_reach() {
    use krk_and_kqk::board::{adjacent, is_corner};
    use krk_and_kqk::kqk::position::{black_moves, legal_wtm, queen_hits, white_moves};
    let mut starts = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, queen, black) {
                    continue;
                }
                let (bx, by) = ((black % 8) as i32, (black / 8) as i32);
                let target = square_at(if bx == 0 { 1 } else { 6 }, if by == 0 { 1 } else { 6 });
                let mut legal = Vec::new();
                white_moves(king, queen, black, &mut legal);
                let expected =
                    is_corner(black) && adjacent(king, target) && legal.contains(&(king, target));
                let play = Play::new(king, queen, black);
                assert_eq!(play.phase == Phase::CornerMate, expected);
                if !expected {
                    continue;
                }
                starts += 1;
                let choices = play.moves(king, queen, black);
                assert_eq!(choices.len(), 1);
                assert_eq!(choices[0].rule, Rule::Z1);
                assert_eq!(choices[0].movement, (king, target));
                let mut replies = Vec::new();
                black_moves(king, target, black, &mut replies);
                assert!(replies.is_empty());
                assert!(queen_hits(target, black, king));
            }
        }
    }
    assert_eq!(starts, 192);
}

#[test]
fn four_square_and_knight_corner_blocks_are_not_cages() {
    use krk_and_kqk::kqk::knight_follow::cage;
    assert!(cage(sq("c6"), sq("b7"), sq("a8")).is_none());
    assert!(cage(sq("c6"), sq("c7"), sq("a8")).is_none());
    assert!(cage(sq("c6"), sq("b6"), sq("a8")).is_none());
    assert!(cage(sq("c6"), sq("d7"), sq("a8")).is_some());
}

#[test]
fn edge_to_interior_move_is_mandatory_and_orthogonal() {
    example("f1", "a2", "c3", Rule::F3, &[("f1", "e2")]);
}

#[test]
fn edge_queen_can_restore_knight_distance_along_the_edge() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("e2"));
    assert_eq!(play.phase, Phase::EstablishDistance);
    let action = play
        .moves(sq("a1"), sq("b1"), sq("e2"))
        .into_iter()
        .find(|a| a.movement.1 == sq("c1"))
        .unwrap();
    play.advance(action);
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let choices = play.moves(sq("a1"), sq("c1"), sq("f2"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::F4);
    assert_eq!(choices[0].movement, (sq("a1"), sq("d1")));
}

#[test]
fn an_edge_queen_without_knight_distance_restores_it() {
    let mut play = Play::new(sq("a1"), sq("c2"), sq("e3"));
    let first = play
        .moves(sq("a1"), sq("c2"), sq("e3"))
        .into_iter()
        .find(|a| a.movement.1 == sq("d1"))
        .unwrap();
    assert_eq!(first.rule, Rule::F4);
    play.advance(first);
    let choices = play.moves(sq("a1"), sq("d1"), sq("e4"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::F4);
    assert_eq!(choices[0].movement, (sq("a1"), sq("d2")));
}

#[test]
fn a_queen_at_knight_distance_follows_and_may_enlarge_the_cage() {
    let play = Play {
        phase: Phase::ReachFinalCage,
    };
    let choices = play.moves(sq("a1"), sq("b2"), sq("d1"));
    assert_eq!(choices.len(), 1);
    assert_eq!(choices[0].rule, Rule::F4);
    assert_eq!(choices[0].movement, (sq("a1"), sq("c3")));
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
fn restore_keeps_both_the_final_cage_move_and_the_nonfinal_move() {
    let play = Play {
        phase: Phase::ReachFinalCage,
    };
    let choices = play.moves(sq("a1"), sq("c4"), sq("a7"));
    assert_eq!(choices.len(), 2);
    assert!(choices.iter().all(|choice| choice.rule == Rule::F4));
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
    example("a1", "f2", "d3", Rule::F5, &[("b1", "f2")]);
}

#[test]
fn f5_keeps_both_outside_steps_when_the_cage_limits_the_king() {
    example("d1", "f2", "d3", Rule::F5, &[("c1", "f2"), ("e1", "f2")]);
    example("b1", "c2", "a3", Rule::F5, &[("a1", "c2"), ("c1", "c2")]);
}

#[test]
fn f5_keeps_outside_steps_even_when_closer_steps_are_available() {
    example(
        "b1",
        "c7",
        "d5",
        Rule::F5,
        &[("a1", "c7"), ("a2", "c7"), ("b2", "c7")],
    );
}

#[test]
fn f5_allows_moving_farther_from_black_and_keeps_phase_three() {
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
    assert!(choices.iter().all(|a| a.rule == Rule::F5));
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
        assert!(queen_moves.iter().all(|a| a.rule == Rule::F4));
    }
}

#[test]
fn support_phase_excludes_knight_corner_blocks_before_freezing_the_queen() {
    assert!(krk_and_kqk::kqk::knight_follow::final_squares(sq("c8"), sq("d6"), sq("a7")).is_none());
    example("c8", "d6", "a7", Rule::C1, &[("c8", "b4"), ("c8", "b8")]);
}

#[test]
fn merged_mating_phase_approaches_before_moving_the_queen() {
    let mut play = Play::new(sq("d5"), sq("b5"), sq("a8"));
    assert_eq!(play.phase, Phase::Mate);
    let actions = play.moves(sq("d5"), sq("b5"), sq("a8"));
    assert_eq!(actions.len(), 1);
    assert_eq!(actions[0].rule, Rule::M4);
    assert_eq!(actions[0].movement, (sq("c6"), sq("b5")));
    play.advance(actions[0]);
    assert_eq!(play.phase, Phase::Mate);
    let mates = play.moves(sq("c6"), sq("b5"), sq("a7"));
    assert_eq!(mates.len(), 1);
    assert_eq!(mates[0].rule, Rule::M2);
    assert_eq!(mates[0].movement, (sq("c6"), sq("b7")));
}

#[test]
fn edge_exception_applies_to_ranks_and_files() {
    example("a1", "h5", "f6", Rule::F3, &[("a1", "d5")]);
    example("a1", "e8", "g7", Rule::F2, &[("a1", "e6")]);
}

#[test]
fn split_inversion_keeps_every_former_candidate_on_both_edge_axes() {
    use krk_and_kqk::board::{file_of, is_corner, knight_distance, rank_of};
    use krk_and_kqk::kqk::{knight_follow::cage, position};
    let edge = |s| matches!(file_of(s), 0 | 7) || matches!(rank_of(s), 0 | 7);
    let mut checked = [0usize; 2];
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !position::legal_wtm(king, queen, black)
                    || cage(king, queen, black).is_none()
                    || is_corner(black)
                    || !knight_distance(queen, black)
                    || !edge(queen)
                {
                    continue;
                }
                let rank_edge = matches!(rank_of(queen), 0 | 7);
                // A corner queen has no quarter cage with our king outside.
                assert_ne!(rank_edge, matches!(file_of(queen), 0 | 7));
                let mut legal = Vec::new();
                position::white_moves(king, queen, black, &mut legal);
                // Exact candidate conditions of the previous combined F2.
                let expected: BTreeSet<_> = legal
                    .into_iter()
                    .filter(|&(k, q)| {
                        k == king
                            && !edge(q)
                            && knight_distance(q, black)
                            && (file_of(q) == file_of(queen) || rank_of(q) == rank_of(queen))
                            && cage(k, q, black).is_some()
                    })
                    .collect();
                let play = Play {
                    phase: Phase::ReachFinalCage,
                };
                let actual = play.moves(king, queen, black);
                assert_eq!(actual.len(), 1);
                assert_eq!(
                    actual.iter().map(|a| a.movement).collect::<BTreeSet<_>>(),
                    expected
                );
                let rule = if rank_edge { Rule::F2 } else { Rule::F3 };
                assert_eq!(actual[0].rule, rule);
                let next_queen = actual[0].movement.1;
                if rank_edge {
                    assert_eq!(file_of(next_queen), file_of(queen));
                    checked[0] += 1;
                } else {
                    assert_eq!(rank_of(next_queen), rank_of(queen));
                    checked[1] += 1;
                }
                let mut after = play;
                after.advance(actual[0]);
                assert_eq!(after.phase, Phase::ReachFinalCage);
            }
        }
    }
    assert!(checked[0] > 0);
    assert_eq!(checked[0], checked[1]);
    println!(
        "Split inversion agrees with former F2: {} edge-rank and {} edge-file positions",
        checked[0], checked[1]
    );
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
fn cage_preparation_uses_the_edge_then_safe_corners() {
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
    // 1.2 takes any unattacked edge square, also on a line that holds a king.
    example(
        "d3",
        "b5",
        "c1",
        Rule::C2,
        &[
            ("d3", "a4"),
            ("d3", "a5"),
            ("d3", "a6"),
            ("d3", "b8"),
            ("d3", "e8"),
            ("d3", "h5"),
        ],
    );
    example("a1", "h3", "c2", Rule::C3, &[("a1", "h1"), ("a1", "h8")]);
    example("c1", "b1", "e2", Rule::C3, &[("c1", "a1")]);
    // 1.4: the queen is already in a corner.
    example("b1", "a1", "d2", Rule::C4, &[("b1", "a8"), ("b1", "h8")]);
}

#[test]
fn cage_building_checks_phase_two_entry_after_black_replies() {
    let play = Play::new(sq("a1"), sq("g1"), sq("f4"));
    assert_eq!(play.phase, Phase::BuildCage);
    let choices = play.moves(sq("a1"), sq("g1"), sq("f4"));
    for (queen, expected) in [
        ("g2", Phase::EstablishDistance),
        ("b1", Phase::EstablishDistance),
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
    assert!(continuation.iter().all(|a| a.rule == Rule::A1));
}

#[test]
fn black_leaving_knight_distance_does_not_return_to_phase_two() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("d4"));
    let action = play
        .moves(sq("a1"), sq("b1"), sq("d4"))
        .into_iter()
        .find(|a| a.movement.1 == sq("c2"))
        .unwrap();
    assert_eq!(action.rule, Rule::A1);
    play.advance(action);
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let actions = play.moves(sq("a1"), sq("c2"), sq("e5"));
    assert!(!actions.is_empty());
    assert!(actions.iter().all(|a| a.rule == Rule::F4));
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
    assert_eq!(play.phase, Phase::EstablishDistance);
}

#[test]
fn corner_mate_comes_before_an_existing_target_cage() {
    example("c2", "b4", "a1", Rule::Z1, &[("c2", "b2")]);
}

#[test]
fn knight_distance_then_corner_finish_needs_no_reposition_rule() {
    let mut play = Play::new(sq("a1"), sq("b1"), sq("g7"));
    let actions = play.moves(sq("a1"), sq("b1"), sq("g7"));
    assert_eq!(actions.len(), 1);
    assert_eq!(actions[0].rule, Rule::A1);
    assert_eq!(actions[0].movement, (sq("a1"), sq("f5")));
    play.advance(actions[0]);
    assert_eq!(play.phase, Phase::ReachFinalCage);
    let finish = play.moves(sq("a1"), sq("f5"), sq("h8"));
    assert_eq!(finish.len(), 1);
    assert_eq!(finish[0].rule, Rule::F1);
    assert_eq!(finish[0].movement, (sq("a1"), sq("g5")));
}
