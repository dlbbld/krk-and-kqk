//! Instruction examples covering complete permitted move sets.
//! Prepared for an authorised test run; compiling does not execute these checks.
use krk_and_kqk::core::*;
use krk_and_kqk::krk::quarter::{
    Play, Rule, build_corner_check, cage_rectangle_contains, cage_size, connect_corner_check,
    corner_mate_moves, quick_shape, rule_moves,
};
use std::collections::BTreeSet;

fn sq(s: &str) -> u8 {
    square_at(
        (s.as_bytes()[0] - b'a') as i32,
        (s.as_bytes()[1] - b'1') as i32,
    )
}

// Check each example at every rotation/reflection. Transposition changes the
// rank/file rule label as well as the moves; no secondary tie-break is allowed.
fn example(king: &str, rook: &str, black: &str, rule: Rule, moves: &[(&str, &str)]) {
    let (wk, wr, bk) = (sq(king), sq(rook), sq(black));
    for o in 0..8 {
        let t = |s| corner_frame(o, s);
        let (k, r, b) = (t(wk), t(wr), t(bk));
        assert!(legal_wtm(k, r, b));
        let swaps_axes = rank_of(t(sq("a1"))) != rank_of(t(sq("b1")));
        let expected_rule = if swaps_axes {
            match rule {
                Rule::FR1 => Rule::FF1,
                Rule::FR2 => Rule::FF2,
                Rule::FR3 => Rule::FF3,
                Rule::FR4 => Rule::FF4,
                Rule::FR5 => Rule::FF5,
                Rule::FF1 => Rule::FR1,
                Rule::FF2 => Rule::FR2,
                Rule::FF3 => Rule::FR3,
                Rule::FF4 => Rule::FR4,
                Rule::FF5 => Rule::FR5,
                Rule::MR1 => Rule::MF1,
                Rule::MR2 => Rule::MF2,
                Rule::MF1 => Rule::MR1,
                Rule::MF2 => Rule::MR2,
                Rule::MR2Mate => Rule::MF2Mate,
                Rule::MF2Mate => Rule::MR2Mate,
                other => other,
            }
        } else {
            rule
        };
        let expected: BTreeSet<_> = moves
            .iter()
            .map(|&(nk, nr)| (t(sq(nk)), t(sq(nr))))
            .collect();
        let (actual_rule, actual) = rule_moves(k, r, b);
        assert_eq!(
            actual_rule,
            Some(expected_rule),
            "wrong rule at {}",
            fen(k, r, b, true)
        );
        assert_eq!(actual.len(), expected.len(), "duplicate or missing choices");
        assert_eq!(
            actual.into_iter().collect::<BTreeSet<_>>(),
            expected,
            "wrong allowed set at {}",
            fen(k, r, b, true)
        );
    }
}

#[test]
fn connection_keeps_every_available_cage() {
    example("a1", "d2", "c1", Rule::C2, &[("a1", "b2")]);
    example(
        "d3",
        "e5",
        "h8",
        Rule::C2,
        &[("d3", "e2"), ("d3", "e3"), ("d3", "e4")],
    );
    example("a1", "h1", "a4", Rule::C3, &[("a1", "b1")]);
    example(
        "a1",
        "h8",
        "c3",
        Rule::C4,
        &[("a1", "a8"), ("a1", "b8"), ("a1", "h1"), ("a1", "h2")],
    );
}

#[test]
fn connection_preparation_allows_a_check_on_the_later_connection_line() {
    example(
        "a1",
        "e3",
        "c1",
        Rule::C4,
        &[("a1", "a3"), ("a1", "b3"), ("a1", "e1"), ("a1", "e2")],
    );
    // C4 chooses no guarded target. After Rf6 Kc5, choose again via C2.
    example(
        "e3",
        "c6",
        "b5",
        Rule::C4,
        &[
            ("e3", "c2"),
            ("e3", "c3"),
            ("e3", "d6"),
            ("e3", "e6"),
            ("e3", "f6"),
        ],
    );
    example("e3", "f6", "c5", Rule::C2, &[("e3", "f4")]);
}

#[test]
fn every_connection_preparation_and_reply_allows_the_next_connection() {
    let mut legal = Vec::new();
    let mut replies = Vec::new();
    let mut checked = 0;
    for king in 0..64 {
        for rook in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, rook, black) || adjacent(king, rook) {
                    continue;
                }
                white_moves(king, rook, black, &mut legal);
                if legal.iter().any(|&(k, r)| k == king && adjacent(k, r)) {
                    continue;
                }
                let (rule, preparations) = rule_moves(king, rook, black);
                if rule != Some(Rule::C4) {
                    continue;
                }
                assert!(!preparations.is_empty());
                for (k, r) in preparations {
                    assert_eq!(k, king);
                    assert!(!adjacent(r, black));
                    black_moves(k, r, black, &mut replies);
                    assert!(!replies.is_empty());
                    for &(next_black, captured) in &replies {
                        assert!(!captured);
                        let (rule, moves) = rule_moves(k, r, next_black);
                        assert!(!moves.is_empty());
                        assert!(matches!(rule, Some(Rule::C1 | Rule::C2 | Rule::C3)));
                        if rule != Some(Rule::C1) {
                            assert!(moves.iter().all(|&(nk, nr)| nk == k && adjacent(nk, nr)));
                        }
                        checked += 1;
                    }
                }
            }
        }
    }
    assert!(checked > 0);
}

#[test]
fn building_keeps_every_rook_cage_and_every_king_cage() {
    // B2 permits both cages even though their sizes differ (12 and 10).
    // With d3/d2/d6, those sideways moves contain our king: B4 owns that shape.
    example("d3", "e4", "a1", Rule::B2, &[("d3", "c4"), ("d3", "e2")]);
    example("e7", "d7", "h6", Rule::B3, &[("d8", "d7"), ("e8", "d7")]);
    example("d4", "c4", "h4", Rule::B4, &[("d4", "c3"), ("d4", "c5")]);
}

#[test]
fn reduction_uses_the_smallest_noncrossing_shrink_and_guarded_orthogonal_steps() {
    example("d4", "e3", "a1", Rule::R1, &[("d4", "c3")]);
    // Rc4 would shrink by crossing Black's rank: use the king rule instead.
    example("d3", "c2", "b3", Rule::R3, &[("d2", "c2")]);
    example("e4", "d3", "c1", Rule::R4, &[("d4", "d3"), ("e3", "d3")]);
    example("a1", "b2", "c4", Rule::R4, &[("a2", "b2"), ("b1", "b2")]);
    example("c4", "d4", "e5", Rule::R3, &[("c5", "d4")]);
    example("a1", "b1", "d2", Rule::R2, &[("b2", "b1")]);
}

#[test]
fn r2_completes_its_rook_step_after_every_black_reply() {
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        for (king, rook, black, target, rook_target) in [
            ("a1", "b1", "d2", "b2", "c1"),
            ("d5", "d4", "e2", "e4", "d3"),
            ("b1", "c2", "b4", "b2", "c3"),
            ("d2", "c3", "a2", "c2", "b3"),
            ("c4", "c3", "b1", "b3", "c2"),
        ] {
            let (k, r, b) = (t(king), t(rook), t(black));
            let size = cage_size(k, r, b).unwrap();
            let mut play = Play::new(k, r, b);
            let (rule, moves) = play.rule_moves(k, r, b);
            assert_eq!(rule, Some(Rule::R2));
            assert_eq!(moves, vec![(t(target), r)]);

            let mut replies = Vec::new();
            black_moves(t(target), r, b, &mut replies);
            assert!(!replies.is_empty());
            for (next_black, capture) in replies {
                assert!(!capture);
                assert_eq!(cage_size(t(target), r, next_black), None);
                let mut branch = play;
                let (rule, moves) = branch.rule_moves(t(target), r, next_black);
                assert_eq!(rule, Some(Rule::R2Rook));
                assert_eq!(moves, vec![(t(target), t(rook_target))]);
                assert!(cage_size(t(target), t(rook_target), next_black).unwrap() < size);

                let mut replies = Vec::new();
                black_moves(t(target), t(rook_target), next_black, &mut replies);
                assert!(!replies.is_empty() || rook_hits(t(rook_target), next_black, t(target)));
                for (next_black, capture) in replies {
                    assert!(!capture);
                    let mut branch = branch;
                    let (rule, moves) = branch.rule_moves(t(target), t(rook_target), next_black);
                    assert!(!matches!(
                        rule,
                        Some(
                            Rule::C1
                                | Rule::C2
                                | Rule::C3
                                | Rule::C4
                                | Rule::B1
                                | Rule::B2
                                | Rule::B3
                                | Rule::B4
                        )
                    ));
                    assert!(!moves.is_empty());
                }
            }
        }
    }
}

#[test]
fn final_cage_uses_the_fixed_target_and_finishes_king_positioning() {
    // FR1 reaches the final rook target c2 directly.
    example("c3", "d2", "a1", Rule::FR1, &[("c3", "c2")]);
    // The final rook target f2 is not reachable on a guarded square, so FR2
    // moves to the guarded square nearest it.
    example("b3", "a2", "d1", Rule::FR2, &[("b3", "c2")]);
    // Both d3/e3 guard the rook and lie outside the cage;
    // d3 is nearer b3 by king distance.
    example("e2", "d2", "c1", Rule::FR5, &[("d3", "d2")]);
    // Kings sharing a file: FR4 moves our king onto the rook's file.
    // Kb3 is legal but leaves the rook unguarded: FR3 needs the rook on c2.
    example("c3", "d2", "c1", Rule::FR4, &[("d3", "d2")]);
    example("c3", "b2", "c1", Rule::FR4, &[("b3", "b2")]);
    // Kings sharing the edge rank is not FR4's opposition; FR5 approaches.
    example("a1", "b2", "c1", Rule::FR5, &[("a2", "b2")]);
    // Confining Black to two edge squares alone is insufficient to enter M.
    example("d3", "c2", "a1", Rule::FR5, &[("c3", "c2")]);
    // With the rook on its target, FR3 steps onto the final king target.
    example("c3", "c2", "b1", Rule::FR3, &[("b3", "c2")]);
}

#[test]
fn final_cage_shrink_stops_at_the_rook_target_after_connection() {
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        let (king, mut rook, mut black) = (t("c3"), t("e1"), t("a3"));
        let mut play = Play::new(king, rook, black);
        assert!(!play.quick_active());
        let mut replies = Vec::new();

        for (next_rook, next_black) in [("d1", "a2"), ("d2", "a1")] {
            let moves = play.moves(king, rook, black);
            assert!(moves.contains(&(king, t(next_rook))));
            rook = t(next_rook);
            black_moves(king, rook, black, &mut replies);
            assert!(replies.contains(&(t(next_black), false)));
            black = t(next_black);
        }

        assert!(quick_shape(king, rook, black));
        assert!(!play.quick_active());
        assert_eq!(play.moves(king, rook, black), vec![(king, t("c2"))]);

        // Passing c2 reaches a guarded square, but leaves Black stalemated.
        let mut legal = Vec::new();
        white_moves(king, rook, black, &mut legal);
        assert!(legal.contains(&(king, t("b2"))));
        assert!(adjacent(king, t("b2")));
        black_moves(king, t("b2"), black, &mut replies);
        assert!(replies.is_empty());
        assert!(!rook_hits(t("b2"), black, king));
    }
}

#[test]
fn finish_has_only_mate_or_wait_and_retains_the_waiting_continuation() {
    example("b3", "c2", "a1", Rule::MR1, &[("b3", "c1")]);
    example("b3", "c2", "b1", Rule::MR2, &[("b3", "c3")]);
    // This board alone does not authorize the manoeuvre's second step.
    example("b3", "c3", "a1", Rule::B2, &[("b3", "c2")]);
}

#[test]
fn connection_and_waiting_histories_keep_their_different_continuations() {
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        let swaps_axes = rank_of(t("a1")) != rank_of(t("b1"));
        let wait = if swaps_axes { Rule::MR2 } else { Rule::MF2 };
        let mate = if swaps_axes {
            Rule::MR2Mate
        } else {
            Rule::MF2Mate
        };
        let mut play = Play::new(t("f7"), t("a1"), t("h6"));
        for (rook, black, rule, destination) in [
            ("a1", "h6", Rule::C4, "f1"),
            ("f1", "h7", Rule::C3, "f6"),
            ("f6", "h8", Rule::B2, "g6"),
            ("g6", "h7", wait, "f6"),
            ("f6", "h8", mate, "h6"),
        ] {
            let (selected, moves) = play.rule_moves(t("f7"), t(rook), t(black));
            assert_eq!(selected, Some(rule));
            assert!(moves.contains(&(t("f7"), t(destination))));
            if matches!(rule, Rule::B2 | Rule::MF2Mate | Rule::MR2Mate) {
                assert_eq!(moves, vec![(t("f7"), t(destination))]);
            }
        }
        let mut replies = Vec::new();
        black_moves(t("f7"), t("h6"), t("h8"), &mut replies);
        assert!(replies.is_empty());
        assert!(rook_hits(t("h6"), t("h8"), t("f7")));
    }
}

#[test]
fn cage_size_counts_every_square_including_rook_boundaries() {
    for orientation in 0..8 {
        let t = |s: &str| corner_frame(orientation, sq(s));
        for (king, rook, black, size) in [
            ("c3", "d2", "a1", 8),
            ("b3", "c2", "a1", 6),
            ("d3", "c4", "a1", 12),
        ] {
            let (k, r, b) = (t(king), t(rook), t(black));
            assert_eq!(cage_size(k, r, b), Some(size));
            let counted = (0..64)
                .filter(|&square| cage_rectangle_contains(square, r, b))
                .count();
            assert_eq!(counted, size as usize);
        }
        assert_eq!(cage_size(t("c2"), t("d2"), t("a1")), None);
        assert_eq!(cage_size(t("d3"), t("d2"), t("c2")), None);
    }
}

#[test]
fn cages_are_geometric_while_playing_rules_require_guarded_destinations() {
    for o in 0..8 {
        let t = |s| corner_frame(o, sq(s));
        // A two-by-two block is no quarter cage (stalemate risk).
        assert_eq!(cage_size(t("h8"), t("b2"), t("a1")), None);
        assert_eq!(cage_size(t("c3"), t("b2"), t("a1")), None);
        assert_eq!(cage_size(t("h8"), t("c3"), t("a1")), Some(9));
        // Rb4 creates a geometric cage, but B2 excludes its unguarded rook.
        assert_eq!(cage_size(t("d3"), t("b4"), t("a1")), Some(8));
        assert!(
            !rule_moves(t("d3"), t("e4"), t("a1"))
                .1
                .contains(&(t("d3"), t("b4")))
        );

        // After R2 Kb2 Ke2, both rook moves restore a geometric cage.
        // R2's rook step retains only guarded Rc1 and rejects capturable Rd1.
        let mut play = Play::ordinary();
        assert_eq!(
            play.rule_moves(t("a1"), t("b1"), t("d2")),
            (Some(Rule::R2), vec![(t("b2"), t("b1"))])
        );
        assert!(cage_size(t("b2"), t("c1"), t("e2")).is_some());
        assert!(cage_size(t("b2"), t("d1"), t("e2")).is_some());
        assert_eq!(
            play.rule_moves(t("b2"), t("b1"), t("e2")),
            (Some(Rule::R2Rook), vec![(t("b2"), t("c1"))])
        );
    }
}

#[test]
fn r2_corner_can_be_recovered_from_rook_and_black_after_every_reply() {
    // The corner is read from the current board, without storing the old one.
    let corner = |rook, black| {
        let (rx, ry) = (file_of(rook), rank_of(rook));
        let (bx, by) = (file_of(black), rank_of(black));
        if rx == bx || ry == by {
            None
        } else {
            Some(square_at(
                if bx < rx { 0 } else { 7 },
                if by < ry { 0 } else { 7 },
            ))
        }
    };
    let mut positions = 0;
    let mut reply_count = 0;
    for king in 0..64 {
        for rook in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, rook, black) {
                    continue;
                }
                let mut play = Play::ordinary();
                let (rule, moves) = play.rule_moves(king, rook, black);
                if rule != Some(Rule::R2) {
                    continue;
                }
                positions += 1;
                let original = corner(rook, black).expect("R2 begins with a cage");
                for (next_king, next_rook) in moves {
                    assert_eq!(next_rook, rook);
                    let mut replies = Vec::new();
                    black_moves(next_king, rook, black, &mut replies);
                    assert!(!replies.is_empty());
                    for (next_black, capture) in replies {
                        assert!(!capture);
                        reply_count += 1;
                        assert_eq!(corner(rook, next_black), Some(original));
                        let mut pending = play;
                        let (rule, restores) = pending.rule_moves(next_king, rook, next_black);
                        assert_eq!(rule, Some(Rule::R2Rook));
                        assert_eq!(restores.len(), 1);
                        for (restored_king, restored_rook) in restores {
                            assert_eq!(restored_king, next_king);
                            assert!(cage_size(restored_king, restored_rook, next_black).is_some());
                            assert_eq!(corner(restored_rook, next_black), Some(original));
                        }
                    }
                }
            }
        }
    }
    assert!(positions > 0 && reply_count > positions);
    println!("R2 corner recovered in {positions} applicable positions and {reply_count} replies");
}

#[test]
fn pending_r2_rook_step_uses_the_current_corner_even_on_hand_set_memories() {
    for orientation in 0..8 {
        let t = |name: &str| corner_frame(orientation, sq(name));
        let mut play = Play::ordinary();
        assert_eq!(play.rule_moves(t("a1"), t("b1"), t("d2")).0, Some(Rule::R2));
        // In this constructed state, Rd5 and Re5 would create a guarded cage
        // towards a8, but the current rook/Black arrangement identifies h8.
        let (king, rook, black) = (t("d4"), t("a5"), t("c6"));
        assert!(legal_wtm(king, rook, black));
        let mut legal = Vec::new();
        white_moves(king, rook, black, &mut legal);
        for target in [t("d5"), t("e5")] {
            assert!(legal.contains(&(king, target)));
            assert!(adjacent(king, target));
            assert!(cage_size(king, target, black).is_some());
        }
        assert_eq!(
            play.rule_moves(king, rook, black),
            (Some(Rule::R2Rook), Vec::new())
        );
    }
}

#[test]
fn final_cage_excludes_the_rooks_rank_file_and_square_as_cage_boundaries() {
    let (r, b) = (sq("d2"), sq("c1"));
    for s in ["a1", "c1", "a2", "c2", "d1", "d2"] {
        assert!(cage_rectangle_contains(sq(s), r, b), "{s}");
    }
    for s in ["e1", "e2", "a3", "c3", "d3"] {
        assert!(!cage_rectangle_contains(sq(s), r, b), "{s}");
    }
}

#[test]
fn building_corner_check_replaces_the_former_stalemate_choice() {
    // White Kc1/Rd1, Black Ka2: after Rd2 Ka1, B's corner check starts.
    let (k, r, b) = (sq("c1"), sq("d1"), sq("a2"));
    assert!(legal_wtm(k, r, b));
    assert!(!quick_shape(k, r, b));
    let (rule, moves) = rule_moves(k, r, b);
    assert_eq!(rule, Some(Rule::B4));
    assert!(moves.contains(&(k, sq("d2"))));
    let mut replies = Vec::new();
    black_moves(k, sq("d2"), b, &mut replies);
    assert!(replies.contains(&(sq("a1"), false)));
    assert!(quick_shape(k, sq("d2"), sq("a1")));
    let (rule, moves) = rule_moves(k, sq("d2"), sq("a1"));
    assert_eq!(rule, Some(Rule::B1));
    assert_eq!(
        moves.iter().copied().collect::<BTreeSet<_>>(),
        corner_mate_moves(k, sq("d2"), sq("a1"), 3)
            .into_iter()
            .collect()
    );
    assert!(!moves.contains(&(k, sq("b2"))));
    black_moves(k, sq("b2"), sq("a1"), &mut replies);
    assert!(replies.is_empty());
    assert!(!rook_hits(sq("b2"), sq("a1"), k));
}

#[test]
fn building_corner_check_is_limited_to_b_and_the_two_edge_posts() {
    for o in 0..8 {
        let (k, r, b) = (
            corner_frame(o, sq("c1")),
            corner_frame(o, sq("d2")),
            corner_frame(o, sq("a1")),
        );
        assert!(build_corner_check(k, r, b));
        assert_eq!(rule_moves(k, r, b).0, Some(Rule::B1));
    }
    assert!(!build_corner_check(sq("a3"), sq("c3"), sq("a1"))); // C owns it
    assert_eq!(rule_moves(sq("a3"), sq("c3"), sq("a1")).0, Some(Rule::C1));
    assert!(!build_corner_check(sq("c3"), sq("b3"), sq("a1"))); // knight post
    assert!(!build_corner_check(sq("b3"), sq("c2"), sq("a1"))); // M owns it
    assert!(!build_corner_check(sq("c1"), sq("d2"), sq("a2"))); // not corner
}

#[test]
fn game_driver_keeps_the_corner_task_after_its_entry_shape_is_left() {
    let mut play = Play::new(sq("c1"), sq("d1"), sq("a2"));
    assert!(!play.quick_active());
    let (mut k, mut r, mut b) = (sq("c1"), sq("d2"), sq("a1"));
    let mut left_entry = false;
    let mut mated = false;
    for _ in 0..3 {
        left_entry |= !build_corner_check(k, r, b);
        let remaining = if play.quick_active() {
            play.quick_remaining()
        } else {
            3
        };
        let moves = play.moves(k, r, b);
        assert!(play.quick_active());
        assert_same_moves(moves.clone(), corner_mate_moves(k, r, b, remaining));
        let &(nk, nr) = moves.first().expect("corner task lost its continuation");
        let mut replies = Vec::new();
        black_moves(nk, nr, b, &mut replies);
        k = nk;
        r = nr;
        if replies.is_empty() {
            mated = rook_hits(r, b, k);
            break;
        }
        assert!(!replies[0].1);
        b = replies[0].0;
    }
    assert!(
        left_entry && mated,
        "the actual task must continue beyond its entry and mate"
    );
}

#[test]
fn connection_q1_check_intercepts_the_remaining_stalemate_and_owns_the_task() {
    for o in 0..8 {
        let t = |s| corner_frame(o, sq(s));
        let (k, r, b) = (t("c1"), t("e3"), t("a2"));
        assert!(!quick_shape(k, r, b));
        let mut play = Play::new(k, r, b);
        assert!(!play.quick_active());
        let (rule, preparation) = play.rule_moves(k, r, b);
        assert_eq!(rule, Some(Rule::C4));
        assert!(preparation.contains(&(k, t("e2"))));
        let (r, b) = (t("e2"), t("a1"));
        assert!(connect_corner_check(k, r, b));
        let (rule, moves) = rule_moves(k, r, b);
        assert_eq!(rule, Some(Rule::C1));
        assert!(!moves.contains(&(k, t("b2"))));
        assert_same_moves(play.moves(k, r, b), corner_mate_moves(k, r, b, 3));
        assert!(play.quick_active());
        // The task still supplies its own moves even after leaving corner-opposition geometry.
        let (nk, nr) = *moves.first().unwrap();
        let mut replies = Vec::new();
        black_moves(nk, nr, b, &mut replies);
        for (d, capture) in replies {
            assert!(!capture);
            let mut continuation = play;
            assert_eq!(
                continuation.moves(nk, nr, d),
                corner_mate_moves(nk, nr, d, 2)
            );
        }
    }
    // The other phase-zero pictures are not repeated during connection.
    assert!(!connect_corner_check(sq("c3"), sq("h8"), sq("a1")));
    assert_eq!(rule_moves(sq("c3"), sq("h8"), sq("a1")).0, Some(Rule::C4));
    assert!(!connect_corner_check(sq("c3"), sq("h8"), sq("b1")));
}

// Move order is presentation only; preserve multiplicity when comparing sets.
fn assert_same_moves(mut actual: Vec<(u8, u8)>, mut expected: Vec<(u8, u8)>) {
    actual.sort_unstable();
    expected.sort_unstable();
    assert_eq!(actual, expected);
}
