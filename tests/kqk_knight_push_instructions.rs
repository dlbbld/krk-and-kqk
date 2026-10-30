//! Full instructed move sets, without deterministic square preferences.
use krk_and_kqk::board::square_at;
use krk_and_kqk::kqk::knight_push::{Direction, Phase, Play, Rule, cage, rule_moves};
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
fn available_mates_do_not_override_cage_building() {
    example("d3", "h8", "d1", Rule::C1, &[("d3", "b2"), ("d3", "h2")]);
}

#[test]
fn m2_moves_only_to_the_defined_mating_square() {
    example("c2", "b4", "a2", Rule::M2, &[("c2", "b2")]);
}

#[test]
fn corner_opposition_starts_use_the_ordinary_phases() {
    // Phase zero was removed on 2026-10-27: with Kc1/Qc2 against Ka1, C1's
    // only move, Qb2, is also mate.
    example("c1", "c2", "a1", Rule::C1, &[("c1", "b2")]);
}

#[test]
fn guarded_knight_corner_starts_build_a_cage_in_phase_one_where_c1_can_mate() {
    // Phase zero B (ZB1) was removed on 2026-10-27: C1 now offers the mate.
    use krk_and_kqk::kqk::knight_push::position::{black_moves, legal_wtm, queen_hits};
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
                if !expected {
                    continue;
                }
                starts += 1;
                assert_eq!(play.phase, Phase::BuildCage);
                let choices = play.moves(king, queen, black);
                assert!(choices.iter().all(|a| a.rule == Rule::C1));
                let mate = (king, square_at(tx, ty));
                let action = *choices.iter().find(|a| a.movement == mate).unwrap();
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
fn four_square_blocks_are_cages_but_knight_corner_blocks_are_not() {
    use krk_and_kqk::kqk::knight_push::cage;
    assert!(cage(sq("c6"), sq("b7"), sq("a8")).is_some());
    assert!(cage(sq("c6"), sq("c7"), sq("a8")).is_none());
    assert!(cage(sq("c6"), sq("b6"), sq("a8")).is_none());
    assert!(cage(sq("c6"), sq("d7"), sq("a8")).is_some());
}

#[test]
fn support_phase_excludes_knight_corner_blocks_before_freezing_the_queen() {
    assert!(krk_and_kqk::kqk::knight_push::final_squares(sq("c8"), sq("d6"), sq("a7")).is_none());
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

// Phases two and three. Expected move sets are derived from the instruction
// text; file-play cases mirror the rank-play cases across the a1-h8 diagonal.

fn mirror(name: &str) -> String {
    let b = name.as_bytes();
    format!(
        "{}{}",
        (b'a' + (b[1] - b'1')) as char,
        (b'1' + (b[0] - b'a')) as char
    )
}

/// Every choice in the phase, as (rule, king, queen, next phase).
fn choices(
    phase: Phase,
    king: &str,
    queen: &str,
    black: &str,
) -> BTreeSet<(String, u8, u8, String)> {
    Play { phase }
        .moves(sq(king), sq(queen), sq(black))
        .into_iter()
        .map(|a| {
            (
                a.rule.label().to_string(),
                a.movement.0,
                a.movement.1,
                format!("{:?}", a.next_phase()),
            )
        })
        .collect()
}

fn expected(rule: Rule, moves: &[(&str, &str, Phase)]) -> BTreeSet<(String, u8, u8, String)> {
    moves
        .iter()
        .map(|&(k, q, next)| (rule.label().to_string(), sq(k), sq(q), format!("{next:?}")))
        .collect()
}

/// Check a rank-play example, then its mirrored file-play example.
fn both_directions(
    king: &str,
    queen: &str,
    black: &str,
    rules: (Rule, Rule),
    moves: &[(&str, &str, bool)],
) {
    for (direction, rule, map) in [
        (
            Direction::Rank,
            rules.0,
            (|s: &str| s.to_string()) as fn(&str) -> String,
        ),
        (Direction::File, rules.1, mirror as fn(&str) -> String),
    ] {
        // FR1/FF1 decide between 5.1 and 4.1 after Black's reply; a nonfinal
        // FR2/FF2 decides between 4.1 and FR1/FF1 after Black's reply.
        let next = |mate: bool| {
            if matches!(rule, Rule::FR1 | Rule::FF1) {
                Phase::AfterOneLine
            } else if mate {
                Phase::Mate
            } else if matches!(rule, Rule::FR2 | Rule::FF2) {
                Phase::AfterReach(direction)
            } else {
                Phase::Push(direction)
            }
        };
        let mapped: Vec<_> = moves
            .iter()
            .map(|&(k, q, m)| (map(k), map(q), next(m)))
            .collect();
        let borrowed: Vec<_> = mapped
            .iter()
            .map(|(k, q, n)| (k.as_str(), q.as_str(), *n))
            .collect();
        assert_eq!(
            choices(Phase::Push(direction), &map(king), &map(queen), &map(black)),
            expected(rule, &borrowed),
            "{direction:?} play"
        );
    }
}

#[test]
fn a_final_cage_after_a1_skips_phase_three_and_continues_with_m1() {
    // Ke4 Qh7 against Kb8: A1's smallest cage is Qd7, already the final cage.
    let mut play = Play::new(sq("e4"), sq("h7"), sq("b8"));
    assert_eq!(play.phase, Phase::ShrinkCage);
    let shrink = play.moves(sq("e4"), sq("h7"), sq("b8"));
    assert_eq!(
        shrink
            .iter()
            .map(|a| (a.rule, a.movement))
            .collect::<Vec<_>>(),
        vec![(Rule::A1, (sq("e4"), sq("d7")))]
    );
    play.advance(shrink[0]);
    assert_eq!(play.phase, Phase::SelectDirection);
    // Black's only reply is Ka8. Phase three's entry fails; phase four applies.
    assert_eq!(
        choices(play.phase, "e4", "d7", "a8"),
        expected(
            Rule::M1,
            &[("d4", "d7", Phase::Mate), ("d5", "d7", Phase::Mate)]
        )
    );
}

#[test]
fn a1_shrinks_once_and_equal_spans_permit_either_direction() {
    let mut play = Play::new(sq("a1"), sq("b3"), sq("e4"));
    assert_eq!(play.phase, Phase::ShrinkCage);
    let shrink = play.moves(sq("a1"), sq("b3"), sq("e4"));
    assert_eq!(
        shrink
            .iter()
            .map(|a| (a.rule, a.movement))
            .collect::<Vec<_>>(),
        vec![(Rule::A1, (sq("a1"), sq("c3")))]
    );
    play.advance(shrink[0]);
    // After Kf4 the c3-h8 cage spans six ranks and six files.
    let mut both = expected(
        Rule::FR2,
        &[("a1", "d3", Phase::AfterReach(Direction::Rank))],
    );
    both.extend(expected(
        Rule::FF2,
        &[("a1", "d3", Phase::AfterReach(Direction::File))],
    ));
    assert_eq!(choices(play.phase, "a1", "c3", "f4"), both);
}

#[test]
fn the_selection_follows_the_smaller_span() {
    // Qd6 against Kg8: the d6-h8 cage spans three ranks and five files.
    let rank = choices(Phase::SelectDirection, "a1", "d6", "g8");
    assert!(!rank.is_empty());
    assert!(rank.iter().all(|c| c.0.starts_with("3.R")));
    let file = choices(
        Phase::SelectDirection,
        &mirror("a1"),
        &mirror("d6"),
        &mirror("g8"),
    );
    assert!(!file.is_empty());
    assert!(file.iter().all(|c| c.0.starts_with("3.F")));
}

#[test]
fn reaching_knight_distance_never_increases_the_span() {
    // Qd3 against Kg4: Qe3 keeps the ranks; Qf2 would add one.
    both_directions(
        "a1",
        "d3",
        "g4",
        (Rule::FR2, Rule::FF2),
        &[("a1", "e3", false)],
    );
}

#[test]
fn inversion_from_an_edge_moves_along_the_queens_line_and_changes_the_corner() {
    // The document's example: Qa5 against Kb7 moves to c5; the corner h8 becomes a8.
    both_directions(
        "e1",
        "a5",
        "b7",
        (Rule::FR3, Rule::FF3),
        &[("e1", "c5", false)],
    );
    assert_eq!(
        cage(sq("e1"), sq("a5"), sq("b7")).unwrap().corner(),
        sq("h8")
    );
    assert_eq!(
        cage(sq("e1"), sq("c5"), sq("b7")).unwrap().corner(),
        sq("a8")
    );
    assert_eq!(
        cage(sq("a5"), sq("e1"), sq("g2")).unwrap().corner(),
        sq("h8")
    );
    assert_eq!(
        cage(sq("a5"), sq("e3"), sq("g2")).unwrap().corner(),
        sq("h1")
    );
}

#[test]
fn a_one_square_move_to_the_smallest_direction_specific_cage_comes_first() {
    // Qe6 against Kh8: Qe7 makes the smallest one-line cage, the final cage.
    // Whether M1 follows is decided after Black's reply.
    both_directions(
        "f5",
        "e6",
        "h8",
        (Rule::FR1, Rule::FF1),
        &[("f5", "e7", false)],
    );
    // Qc6 against Kf8: Qd7 is smaller than Qc7 and continues with FR1.
    both_directions(
        "a1",
        "c6",
        "f8",
        (Rule::FR1, Rule::FF1),
        &[("a1", "d7", false)],
    );
    // Qb3 against Kc1: Qb2 next to Black's king is guarded by Ka2.
    both_directions(
        "a2",
        "b3",
        "c1",
        (Rule::FR1, Rule::FF1),
        &[("a2", "b2", false)],
    );
}

#[test]
fn an_existing_direction_specific_cage_skips_fr1_and_reaches_knight_distance() {
    // Qc7 against Kg8 already makes a one-line cage; Qe7 is the final cage.
    both_directions(
        "a1",
        "c7",
        "g8",
        (Rule::FR2, Rule::FF2),
        &[("a1", "e7", true)],
    );
}

#[test]
fn the_waiting_move_target_is_diagonally_opposite_the_cage() {
    use krk_and_kqk::kqk::knight_push::waiting_move_target;
    // Qb4 against Kd3: the cage runs to h1, c3 lies in it, so the target is a5.
    let here = cage(sq("g8"), sq("b4"), sq("d3")).unwrap();
    assert_eq!(waiting_move_target(sq("b4"), &here), Some(sq("a5")));
    // Qa5 against Kb7: the cage runs to h8; no square lies beyond the a-file.
    let here = cage(sq("e1"), sq("a5"), sq("b7")).unwrap();
    assert_eq!(waiting_move_target(sq("a5"), &here), None);
}

#[test]
fn approaching_the_waiting_move_target_may_use_a_cage_lock_square() {
    // Qb2 against Kd1 (corner h1): the target is a3; Ka1 goes to a2.
    both_directions(
        "a1",
        "b2",
        "d1",
        (Rule::FR4, Rule::FF4),
        &[("a2", "b2", false)],
    );
    // Qf2 against Kd1 (corner a1): the target is g3; b4 is a cage lock square.
    both_directions(
        "a3",
        "f2",
        "d1",
        (Rule::FR4, Rule::FF4),
        &[("b3", "f2", false), ("b4", "f2", false)],
    );
}

#[test]
fn waiting_moves_one_square_and_keeps_guarding_the_queen() {
    // Qb3 against Kd4 (corner h8): our king on the target a2 goes to a3 or b2.
    both_directions(
        "a2",
        "b3",
        "d4",
        (Rule::FR5, Rule::FF5),
        &[("a3", "b3", false), ("b2", "b3", false)],
    );
}

#[test]
fn rank_and_file_rules_do_not_make_the_opposite_one_line_cage() {
    // Rank play could formerly choose Qb2 here, making a one-file cage.
    // It must now approach the waiting target instead; file play reflects it.
    both_directions(
        "a1",
        "c2",
        "a3",
        (Rule::FR4, Rule::FF4),
        &[("b1", "c2", false)],
    );
}

#[test]
fn c3_continues_with_c1_without_rechecking_phase_one() {
    // Ka1 Qh3 against Kc2: C3 moves the queen to a free corner.
    let play = Play::new(sq("a1"), sq("h3"), sq("c2"));
    let corner = play.moves(sq("a1"), sq("h3"), sq("c2"));
    assert!(!corner.is_empty());
    assert!(
        corner
            .iter()
            .all(|a| a.rule == Rule::C3 && a.next_phase() == Phase::ContinueC1)
    );
    // "Continue with C1" applies phase one's rules even where a cage exists;
    // entering from the start would skip phase one and shrink with A1.
    let continued = choices(Phase::ContinueC1, "a1", "b1", "d4");
    assert!(!continued.is_empty());
    assert!(continued.iter().all(|c| c.0 == Rule::C1.label()));
    let entered = choices(Phase::BuildCage, "a1", "b1", "d4");
    assert!(entered.iter().all(|c| c.0 == Rule::A1.label()));
}

#[test]
fn fr1_and_ff1_continue_with_5_1_or_4_1_after_blacks_reply() {
    for map in [
        (|s: &str| s.to_string()) as fn(&str) -> String,
        mirror as fn(&str) -> String,
    ] {
        let after = Phase::AfterOneLine;
        // After Qe7 ...Kg8 the final cage stands: continue with 5.1, king to g6.
        assert_eq!(
            choices(after, &map("f5"), &map("e7"), &map("g8")),
            expected(Rule::M1, &[(&map("g6"), &map("e7"), Phase::Mate)])
        );
        // After Qd7 ...Kg8 there is no final cage: continue with 4.1, which
        // moves the queen to the cage lock square e7.
        assert_eq!(
            choices(after, &map("a1"), &map("d7"), &map("g8")),
            expected(Rule::L1, &[(&map("a1"), &map("e7"), Phase::Mate)])
        );
    }
}

#[test]
fn fr2_and_ff2_send_a_one_line_cage_to_4_1() {
    for (direction, map) in [
        (
            Direction::Rank,
            (|s: &str| s.to_string()) as fn(&str) -> String,
        ),
        (Direction::File, mirror as fn(&str) -> String),
    ] {
        let reach = if direction == Direction::Rank {
            Rule::FR2
        } else {
            Rule::FF2
        };
        // Ka1/Qb5 against Kd8: Qb7 reaches knight distance and makes a
        // one-rank cage that is not final.
        let moves = choices(Phase::Push(direction), &map("a1"), &map("b5"), &map("d8"));
        assert!(moves.contains(&(
            reach.label().to_string(),
            sq(&map("a1")),
            sq(&map("b7")),
            format!("{:?}", Phase::AfterReach(direction))
        )));
        // After ...Ke8 play continues in phase four, not with FR1/FF1.
        let next = choices(
            Phase::AfterReach(direction),
            &map("a1"),
            &map("b7"),
            &map("e8"),
        );
        assert!(!next.is_empty());
        assert!(next.iter().all(|c| c.0.starts_with("4.")));
    }
}

#[test]
fn rule_1_1_proceeds_to_phase_four_with_a_one_line_cage() {
    // Daniel's example (2026-10-30): Kb2/Qa1 against Kd8, 1.Qa7 Kc8.
    let first = choices(Phase::BuildCage, "b2", "a1", "d8");
    assert!(first.contains(&(
        Rule::C1.label().to_string(),
        sq("b2"),
        sq("a7"),
        format!("{:?}", Phase::AfterC1)
    )));
    assert_eq!(
        choices(Phase::AfterC1, "b2", "a7", "c8"),
        expected(
            Rule::L3,
            &[
                ("c2", "a7", Phase::ReachFinalCage),
                ("c3", "a7", Phase::ReachFinalCage)
            ]
        )
    );
    // Without a one-line cage, 1.1 still proceeds to phase two.
    assert!(
        choices(Phase::AfterC1, "b2", "a5", "d7")
            .iter()
            .all(|c| c.0 == Rule::A1.label())
    );
}
