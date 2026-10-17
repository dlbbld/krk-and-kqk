//! Regression examples for the scoped phase-two-through-five draft.
use krk_and_kqk::kqk::{position, quarter};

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
        assert_eq!(rule, quarter::Rule::R4);
        assert!(!moves.is_empty());
        assert!(!moves.contains(&(next_king, 9)));
        position::black_moves(next_king, 9, black, &mut replies);
        assert!(replies.contains(&(next_black, false)));
    }
    // Kc1 retains support for c2, allowing the protected shrink later.
    assert!(quarter::phase_three_moves(1, 9, 26).1.contains(&(2, 9)));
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
    // included b2 target, so R4 Kb1 keeps supporting that same target.
    assert!(quarter::phase_two_moves(0, 10, 25).is_empty());
    assert!(quarter::phase_three_entry(0, 10, 25));
    let (rule, moves) = quarter::phase_three_moves(0, 10, 25);
    assert_eq!(rule, quarter::Rule::R4);
    assert_eq!(moves, vec![(1, 10)]);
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
fn not_passing_black_still_allows_landing_on_its_line_with_mate() {
    // Kd3/Qc2 v Ke1: Qe2# lands on Black's file without passing it.
    let (rule, moves) = quarter::phase_four_moves(19, 10, 4);
    assert_eq!(rule, quarter::Rule::L1);
    assert_eq!(moves, vec![(19, 12)]);
    let mut replies = Vec::new();
    position::black_moves(19, 12, 4, &mut replies);
    assert!(replies.is_empty());
    assert!(position::queen_hits(12, 4, 19));
}
