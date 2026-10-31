//! Regression examples for the scoped phase-two-through-five draft.
use krk_and_kqk::kqk::{position, quarter};

#[test]
fn geometric_cages_and_r2_black_line_boundaries_are_separate() {
    use krk_and_kqk::core::corner_frame;
    // Capturable with Black to move, but geometrically a cage.
    assert!(quarter::cage(0, 10, 19)); // Ka1/Qc2 against Kd3.
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let (k, q, b) = (t(0), t(1), t(11)); // Ka1/Qb1 against Kd2.
        let mut legal = Vec::new();
        position::white_moves(k, q, b, &mut legal);
        assert!(legal.contains(&(k, t(9)))); // Qb2+ lands on Black's rank.
        assert!(!quarter::cage(k, t(9), b));
        let (rule, moves) = quarter::phase_three_moves(k, q, b);
        assert_eq!(rule, quarter::Rule::R5);
        assert_eq!(moves, vec![(t(9), q)]); // Kb2 enters the target; Black is off the edge.
    }
}

#[test]
fn every_r2_move_preserves_the_geometric_cage_without_a_cage_filter() {
    let mut checked = 0;
    for king in 0..64 {
        for queen in 0..64 {
            for black in 0..64 {
                if !position::legal_wtm(king, queen, black)
                    || !quarter::phase_three_entry(king, queen, black)
                {
                    continue;
                }
                let (rule, moves) = quarter::phase_three_moves(king, queen, black);
                if rule != quarter::Rule::R2 {
                    continue;
                }
                for (k, q) in moves {
                    assert!(quarter::cage(k, q, black));
                    assert_ne!(q % 8, black % 8);
                    assert_ne!(q / 8, black / 8);
                    checked += 1;
                }
            }
        }
    }
    assert!(checked > 0);
}

#[test]
fn mating_phase_approaches_under_m1_and_then_mates_under_m2() {
    use quarter::{Next, Play, Rule};
    let mut play = Play::with_next(Next::Proceed(5));
    let approach = play.moves(35, 33, 56); // Kd5/Qb5 against Ka8.
    assert!(!approach.is_empty());
    assert!(
        approach
            .iter()
            .all(|a| a.rule == Rule::M1 && a.next == Next::M)
    );
    let mates = play.moves(50, 33, 56); // Kc7 supports Qb7 mate.
    assert_eq!(mates.len(), 1);
    assert_eq!(mates[0].rule, Rule::M2);
    assert_eq!(mates[0].movement, (50, 49));
    play.advance(mates[0]);
    assert_eq!(play.next(), Next::Done);
}

#[test]
fn waiting_keeps_the_same_support_target_after_maximum_shrink() {
    // Kb1/Qa2 v Kc3: A1 Qb2+ Kc4 reaches the former R4 cycle.
    assert!(quarter::phase_two_moves(1, 8, 18).contains(&(1, 9)));
    let mut replies = Vec::new();
    position::black_moves(1, 9, 18, &mut replies);
    assert!(replies.contains(&(26, false)));
    assert!(quarter::phase_three_entry(1, 9, 26));

    // R4 Ka2 Kd3, R4 Kb1 Kc4 used to repeat. Each waiting step switches
    // targets and is excluded by the approved same-target restriction.
    for (king, black, next_king, next_black) in [(1, 26, 8, 19), (8, 19, 1, 26)] {
        let (rule, moves) = quarter::phase_three_moves(king, 9, black);
        assert_eq!(rule, quarter::Rule::R5);
        assert!(!moves.is_empty());
        assert!(!moves.contains(&(next_king, 9)));
        position::black_moves(next_king, 9, black, &mut replies);
        assert!(replies.contains(&(next_black, false)));
    }
    // The new manoeuvre reaches c2 rather than changing to support of b3.
    assert_eq!(quarter::phase_three_moves(1, 9, 26).1, vec![(10, 9)]);
}

#[test]
fn guarded_one_square_shrink_is_permitted_before_king_moves() {
    // Kc1/Qb2 v Kd3: Qc2+ is protected by our king.
    let (rule, moves) = quarter::phase_three_moves(2, 9, 19);
    assert_eq!(rule, quarter::Rule::R2);
    assert!(moves.contains(&(2, 10)));
    assert!(!moves.iter().any(|&(k, _)| k != 2));
}

#[test]
fn one_line_rule_rejects_the_long_jump_across_blacks_rank() {
    // Ka1/Qd2 v Kh3: the former R1 chose Qg5 across Black's third rank.
    // With one-step R1, R2 supplies Qe2 instead.
    let (rule, moves) = quarter::phase_three_moves(0, 11, 23);
    assert_eq!(rule, quarter::Rule::R2);
    assert_eq!(moves, vec![(0, 12)]);
}

#[test]
fn merged_phase_handles_the_blocked_lock_in_all_eight_orientations() {
    for corner in [0_u8, 7, 56, 63] {
        for transpose in [false, true] {
            let at = |x: u8, y: u8| {
                let (x, y) = if transpose { (y, x) } else { (x, y) };
                let file = if corner % 8 == 0 { x } else { 7 - x };
                let rank = if corner / 8 == 0 { y } else { 7 - y };
                rank * 8 + file
            };
            let (king, queen, black) = (at(1, 3), at(2, 2), at(0, 1));
            assert!(quarter::phase_three_entry(king, queen, black));
            let (rule, waits) = quarter::phase_three_moves(king, queen, black);
            assert_eq!(rule, quarter::Rule::R4);
            assert!(waits.contains(&(at(0, 3), queen)));
            for (nk, nq) in waits {
                let mut replies = Vec::new();
                position::black_moves(nk, nq, black, &mut replies);
                assert_eq!(replies, vec![(at(1, 0), false)]);
                let (rule, moves) = quarter::phase_three_moves(nk, nq, at(1, 0));
                assert_eq!(rule, quarter::Rule::R1);
                assert_eq!(moves, vec![(nk, at(3, 1))]);
            }
        }
    }
}

#[test]
fn merged_phase_supports_shrinking_when_black_is_off_the_edge() {
    // Ka1/Qc2 v Kb4: phase two skips. Ka1 already supports the newly
    // included b2 target, so 3.3 enters b2. Black is off the edge.
    assert!(quarter::phase_two_moves(0, 10, 25).is_empty());
    assert!(quarter::phase_three_entry(0, 10, 25));
    let (rule, moves) = quarter::phase_three_moves(0, 10, 25);
    assert_eq!(rule, quarter::Rule::R5);
    assert_eq!(moves, vec![(9, 10)]);
}

#[test]
fn king_target_manoeuvre_remembers_the_queen_step_in_every_frame() {
    use krk_and_kqk::core::corner_frame;
    use quarter::{Next, Play, Rule};
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let (king, queen, black) = (t(0), t(1), t(11)); // Ka1/Qb1 v Kd2.
        let mut play = Play::new(king, queen, black);
        let first = play.moves(king, queen, black);
        assert_eq!(first.len(), 1);
        assert_eq!(first[0].rule, Rule::R5);
        assert_eq!(first[0].movement, (t(9), queen)); // Kb2.
        play.advance(first[0]);
        assert_eq!(play.next(), Next::RestoreQuarter);
        let mut replies = Vec::new();
        position::black_moves(t(9), queen, black, &mut replies);
        assert!(!replies.is_empty());
        for (reply, captured) in replies {
            assert!(!captured);
            assert!(!quarter::cage(t(9), queen, reply));
            assert!(!quarter::phase_three_entry(t(9), queen, reply));
            let restoring = play.moves(t(9), queen, reply);
            assert_eq!(restoring.len(), 1);
            assert_eq!(restoring[0].rule, Rule::R5Queen);
            assert_eq!(restoring[0].movement, (t(9), t(2))); // Qc1.
            assert_eq!(restoring[0].next, Next::R1);
            assert!(quarter::cage(t(9), t(2), reply));
        }
    }
}

#[test]
fn edge_opposition_keeps_support_for_the_same_target_in_every_frame() {
    use krk_and_kqk::core::corner_frame;
    for orientation in 0..8 {
        let t = |s| corner_frame(orientation, s);
        let (king, queen, black) = (t(3), t(2), t(8)); // Kd1/Qc1 v Ka2.
        let (rule, moves) = quarter::phase_three_moves(king, queen, black);
        assert_eq!(rule, quarter::Rule::R4);
        assert_eq!(moves, vec![(t(11), queen)]); // Kd2 keeps supporting c2.
        assert!(!moves.contains(&(t(10), queen))); // Kc2 would stalemate.
        let mut replies = Vec::new();
        position::black_moves(t(11), queen, black, &mut replies);
        assert!(!replies.is_empty());
    }
}

#[test]
fn line_following_does_not_pass_black_to_reach_a_wrong_lock() {
    // Ka1/Qg8 v Kh6: Qg4 Kh7 would fail to reach a final cage.
    let (rule, moves) = quarter::phase_four_moves(0, 62, 47);
    assert_eq!(rule, quarter::Rule::L3);
    assert!(!moves.is_empty());
    assert!(moves.iter().all(|&(_, q)| q == 62));
}

#[test]
fn line_following_king_can_take_a_step_with_unchanged_distance() {
    // Ka1/Qb2 v Kd1: Ka2 is required even though distance to g3 stays six.
    let (rule, moves) = quarter::phase_four_moves(0, 9, 3);
    assert_eq!(rule, quarter::Rule::L3);
    assert_eq!(moves, vec![(8, 9)]);
}

#[test]
fn l1_does_not_reach_blacks_file_even_when_the_move_would_mate() {
    // Kd3/Qc2 v Ke1: the formerly permitted Qe2# reaches Black's file.
    // Follow L2 Qd2 instead, keeping the route through the final cage.
    let (rule, moves) = quarter::phase_four_moves(19, 10, 4);
    assert_eq!(rule, quarter::Rule::L2);
    assert_eq!(moves, vec![(19, 11)]);
    let mut replies = Vec::new();
    position::black_moves(19, 12, 4, &mut replies);
    assert!(replies.is_empty());
    assert!(position::queen_hits(12, 4, 19));
}

#[test]
fn diagonal_one_square_shrink_has_priority_in_every_orientation() {
    use krk_and_kqk::core::corner_frame;
    // Daniel's four alternatives to the former 37-move game.
    for (king, queen, black, destination) in [
        (31, 39, 61, 46), // Kh4/Qh5 v Kf8: Qg6, ahead of Qg5 or Qh6.
        (47, 38, 51, 45), // Kh6/Qg5 v Kd7: Qf6.
        (46, 37, 50, 44), // Kg6/Qf5 v Kc7: Qe6.
        (45, 36, 49, 43), // Kf6/Qe5 v Kb7: Qd6.
    ] {
        for orientation in 0..8 {
            let t = |s| corner_frame(orientation, s);
            let (rule, moves) = quarter::phase_three_moves(t(king), t(queen), t(black));
            assert_eq!(rule, quarter::Rule::R2);
            assert_eq!(moves, vec![(t(king), t(destination))]);
        }
    }
}
