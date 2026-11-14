//! Half-board rule choices and remembered phase-zero step, mate-trap step and axis state.
use krk_and_kqk::board::{file_of, knight_distance, square_at};
use krk_and_kqk::core::{black_moves, corner_frame, legal_wtm, rank_of};
use krk_and_kqk::krk::half::{Axis, Play, Rule, allowed_moves, cage, optimized_moves};

fn sq(name: &str) -> u8 {
    square_at(
        (name.as_bytes()[0] - b'a') as i32,
        (name.as_bytes()[1] - b'1') as i32,
    )
}

#[test]
fn edge_push_remembers_refusal_wait_and_mate_in_every_symmetry() {
    for orientation in 0..8 {
        let transform = |name| corner_frame(orientation, sq(name));
        let king = transform("c3");
        let rook = transform("h4");
        let black = transform("a5");
        let rank = rank_of(transform("h4")) != rank_of(transform("h5"));
        let axis = if rank { Axis::Rank } else { Axis::File };
        let mut play = Play::ordinary(Some(axis));
        let check = play.moves(king, rook, black);
        assert_eq!(check.len(), 1);
        assert_eq!(check[0].rule, if rank { Rule::PushR } else { Rule::PushF });
        assert_eq!(check[0].movement, (king, transform("h5")));
        play.advance(check[0]);
        let mut replies = Vec::new();
        black_moves(king, transform("h5"), black, &mut replies);
        assert_eq!(replies.len(), 3);
        for &(black, captured) in &replies {
            assert!(!captured);
            let next = play.moves(king, transform("h5"), black);
            if black == transform("a4") {
                assert_eq!(next.len(), 1);
                assert_eq!(next[0].movement, (king, transform("g5")));
                assert_eq!(next[0].rule, if rank { Rule::WaitR } else { Rule::WaitF });
                let mut finish = play;
                finish.advance(next[0]);
                let mut forced = Vec::new();
                black_moves(king, transform("g5"), black, &mut forced);
                assert_eq!(forced, vec![(transform("a3"), false)]);
                let mate = finish.moves(king, transform("g5"), transform("a3"));
                assert_eq!(mate.len(), 1);
                assert_eq!(mate[0].movement, (king, transform("a5")));
                assert_eq!(mate[0].rule, if rank { Rule::MateR } else { Rule::MateF });
                let mut none = Vec::new();
                black_moves(king, transform("a5"), transform("a3"), &mut none);
                assert!(none.is_empty());
                assert!(krk_and_kqk::core::rook_hits(
                    transform("a5"),
                    transform("a3"),
                    king
                ));
            } else {
                assert!(cage(king, transform("h5"), black, axis).is_some());
                assert_eq!(
                    next,
                    Play::ordinary(Some(axis)).moves(king, transform("h5"), black)
                );
            }
        }
        // Depth one retains the existing finish, and the existing switch
        // extension does not acquire the newly adopted core check.
        let end =
            Play::ordinary(Some(axis)).moves(transform("c6"), transform("h7"), transform("a8"));
        assert_eq!(end[0].movement, (transform("b6"), transform("h7")));
        let old = optimized_moves(king, rook, black, Some(axis));
        assert!(
            old.iter()
                .all(|a| !matches!(a.rule, Rule::PushR | Rule::PushF))
        );
    }
}

#[test]
fn every_king_approach_follows_the_three_written_cases_and_stays_outside() {
    let mut cases = [[0usize; 3]; 2];
    for king in 0..64 {
        for rook in 0..64 {
            for black in 0..64 {
                if !legal_wtm(king, rook, black) {
                    continue;
                }
                for (index, axis, rule) in [(0, Axis::Rank, Rule::FR5), (1, Axis::File, Rule::FF5)]
                {
                    if cage(king, rook, black, axis).is_none() {
                        continue;
                    }
                    let choices = allowed_moves(king, rook, black, Some(axis));
                    if !choices.iter().any(|action| action.rule == rule) {
                        continue;
                    }
                    assert_eq!(choices.len(), 1);
                    let (kx, ky) = (file_of(king), rank_of(king));
                    let (rx, ry) = (file_of(rook), rank_of(rook));
                    let (bx, by) = (file_of(black), rank_of(black));
                    let (tx, ty) = match axis {
                        Axis::Rank => (
                            bx + if bx <= 3 { 1 } else { -1 },
                            ry + if ky < ry { -1 } else { 1 },
                        ),
                        Axis::File => (
                            rx + if kx < rx { -1 } else { 1 },
                            by + if by <= 3 { 1 } else { -1 },
                        ),
                    };
                    let target = square_at(tx, ty);
                    assert!(knight_distance(target, black));
                    assert_ne!(king, target);
                    let (case, x, y) = match axis {
                        Axis::Rank if ky == ty => (0, kx + if kx < tx { 1 } else { -1 }, ky),
                        Axis::Rank if kx == tx => (1, kx, ky + if ky < ty { 1 } else { -1 }),
                        Axis::File if kx == tx => (0, kx, ky + if ky < ty { 1 } else { -1 }),
                        Axis::File if ky == ty => (1, kx + if kx < tx { 1 } else { -1 }, ky),
                        _ => (
                            2,
                            kx + if kx < tx { 1 } else { -1 },
                            ky + if ky < ty { 1 } else { -1 },
                        ),
                    };
                    cases[index][case] += 1;
                    assert_eq!(choices[0].movement, (square_at(x, y), rook));
                    assert_eq!(choices[0].next_axis, Some(axis));
                    match axis {
                        Axis::Rank => assert!((ky - ry) * (y - ry) > 0),
                        Axis::File => assert!((kx - rx) * (x - rx) > 0),
                    }
                    assert!(cage(square_at(x, y), rook, black, axis).is_some());
                }
            }
        }
    }
    assert!(cases.iter().flatten().all(|&count| count > 0));
    assert_eq!(cases[0], cases[1]);
    println!("Approach positions by [parallel, perpendicular, diagonal]: {cases:?}");
}

#[test]
fn phase_zero_mates_with_three_rook_moves_in_every_frame() {
    let mut count = 0;
    for orientation in 0..8 {
        let transform = |square| corner_frame(orientation, square);
        let king = transform(sq("a3"));
        for rank in 1..=7 {
            let rook = transform(square_at(1, rank));
            let mut play = Play::new(king, rook, transform(sq("a1")));
            assert!(play.in_phase_zero());
            let first = play.moves(king, rook, transform(sq("a1")));
            assert_eq!(first.len(), 1);
            // Kings sharing a rank are 0.1, kings sharing a file 0.2.
            let file_case = king % 8 == transform(sq("a1")) % 8;
            let (step_rule, wait_rule, mate_rule) = if file_case {
                (Rule::TrapStepF, Rule::TrapWaitF, Rule::TrapMateF)
            } else {
                (Rule::TrapStep, Rule::TrapWait, Rule::TrapMate)
            };
            assert_eq!(first[0].rule, step_rule);
            assert_eq!(first[0].movement, (king, transform(square_at(2, rank))));
            play.advance(first[0]);
            let rook = first[0].movement.1;
            let mut replies = Vec::new();
            black_moves(king, rook, transform(sq("a1")), &mut replies);
            assert_eq!(replies, vec![(transform(sq("b1")), false)]);
            let waits = play.moves(king, rook, transform(sq("b1")));
            assert!(waits.iter().all(|a| a.rule == wait_rule));
            let mut squares: Vec<_> = waits.iter().map(|a| a.movement.1).collect();
            let mut expected: Vec<_> = (2..=7)
                .filter(|&r| r != rank)
                .map(|r| transform(square_at(2, r)))
                .collect();
            squares.sort_unstable();
            expected.sort_unstable();
            assert_eq!(squares, expected);
            for wait in waits {
                let mut play = play;
                play.advance(wait);
                let rook = wait.movement.1;
                replies.clear();
                black_moves(king, rook, transform(sq("b1")), &mut replies);
                assert_eq!(replies, vec![(transform(sq("a1")), false)]);
                let mate = play.moves(king, rook, transform(sq("a1")));
                assert_eq!(mate.len(), 1);
                assert_eq!(mate[0].rule, mate_rule);
                assert_eq!(mate[0].movement, (king, transform(sq("c1"))));
                replies.clear();
                black_moves(king, mate[0].movement.1, transform(sq("a1")), &mut replies);
                assert!(replies.is_empty());
            }
            count += 1;
        }
    }
    assert_eq!(count, 56);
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

#[test]
fn switches_filter_capture_risk_before_minimizing_and_allow_a_guarded_rook() {
    for orientation in 0..8 {
        let transform = |square| corner_frame(orientation, square);
        let rank_play = rank_of(transform(sq("a1"))) != rank_of(transform(sq("a2")));
        let axis = if rank_play { Axis::Rank } else { Axis::File };
        let switch_rule = if rank_play { Rule::FR0 } else { Rule::FF0 };
        let approach_rule = if rank_play { Rule::FR5 } else { Rule::FF5 };

        for (king, rook, black, next_king, next_rook, rule) in [
            // Rc2 would be taken: no safe switch qualifies, so use king approach.
            ("a1", "a2", "d3", "b1", "a2", approach_rule),
            // Rd2 is smaller but capturable; Rc2 is the smallest safe switch.
            ("a1", "a2", "e3", "a1", "c2", switch_rule),
            // Black attacks f2, but Ke1 guards it: this switch remains allowed.
            ("e1", "a2", "g3", "e1", "f2", switch_rule),
        ] {
            let (king, rook, black) = (
                transform(sq(king)),
                transform(sq(rook)),
                transform(sq(black)),
            );
            assert!(legal_wtm(king, rook, black));
            let actions = optimized_moves(king, rook, black, Some(axis));
            assert_eq!(actions.len(), 1);
            assert_eq!(actions[0].rule, rule);
            assert_eq!(
                actions[0].movement,
                (transform(sq(next_king)), transform(sq(next_rook)))
            );
            let mut replies = Vec::new();
            black_moves(
                actions[0].movement.0,
                actions[0].movement.1,
                black,
                &mut replies,
            );
            assert!(replies.iter().all(|reply| !reply.1));
        }
    }
}

#[test]
fn direct_b1_continuations_do_not_recheck_phase_entry() {
    for orientation in 0..8 {
        let transform = |square| corner_frame(orientation, square);
        // These are real preparation instructions. The later caged board is
        // deliberately hand-set to distinguish continuation from phase entry.
        for (king, rook, black, rule) in [
            ("c1", "b3", "e2", Rule::B2),
            ("d3", "d1", "c8", Rule::B3),
            ("e1", "h1", "c1", Rule::B4),
        ] {
            let (king, rook, black) = (
                transform(sq(king)),
                transform(sq(rook)),
                transform(sq(black)),
            );
            let mut play = Play::new(king, rook, black);
            let actions = play.moves(king, rook, black);
            assert!(!actions.is_empty());
            assert!(actions.iter().all(|action| action.rule == rule));
            play.advance(actions[0]);

            // Claude's D1 witness: initial phase entry chooses FR5/FF5, but
            // a remembered "continue with B1" must offer these four B1 moves.
            let (king, rook, black) = (
                transform(sq("e2")),
                transform(sq("a4")),
                transform(sq("e5")),
            );
            assert!(legal_wtm(king, rook, black));
            let actions = play.moves(king, rook, black);
            assert!(
                actions
                    .iter()
                    .all(|action| action.rule == Rule::B1 && action.next_axis.is_none())
            );
            let mut actual: Vec<_> = actions.iter().map(|action| action.movement).collect();
            let mut expected: Vec<_> = ["b4", "c4", "g4", "h4"]
                .into_iter()
                .map(|square| (king, transform(sq(square))))
                .collect();
            actual.sort_unstable();
            expected.sort_unstable();
            assert_eq!(actual, expected);
            assert_eq!(actions, allowed_moves(king, rook, black, None));
            assert_eq!(actions, optimized_moves(king, rook, black, None));
            assert!(
                Play::new(king, rook, black)
                    .moves(king, rook, black)
                    .iter()
                    .all(|action| matches!(action.rule, Rule::FR5 | Rule::FF5))
            );
        }
    }
}

#[test]
fn phase_two_never_falls_back_to_phase_one() {
    let board = (sq("e2"), sq("a1"), sq("e5"));
    assert!(legal_wtm(board.0, board.1, board.2));
    assert!(
        !Play::new(board.0, board.1, board.2)
            .moves(board.0, board.1, board.2)
            .is_empty()
    );
    for axis in [Axis::Rank, Axis::File] {
        assert!(
            Play::ordinary(Some(axis))
                .moves(board.0, board.1, board.2)
                .is_empty()
        );
        assert!(allowed_moves(board.0, board.1, board.2, Some(axis)).is_empty());
        assert!(optimized_moves(board.0, board.1, board.2, Some(axis)).is_empty());
    }
    // B1's continuation enters phase two after Black replies, rather than
    // returning to preparation if an invalid hand-set board has no cage.
    let mut play = Play::new(sq("c4"), sq("d1"), sq("a6"));
    let action = play.moves(sq("c4"), sq("d1"), sq("a6"))[0];
    assert_eq!(action.rule, Rule::B1);
    play.advance(action);
    assert!(play.moves(board.0, board.1, board.2).is_empty());
}
