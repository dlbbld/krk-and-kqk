//! Compare the written half-board phase-zero entry and its three rook moves
//! with every legal start, and check that the other methods start without a
//! phase-zero task. Geometry here is independent of the controllers'
//! orientation and corner helpers.
use krk_and_kqk::{core, kqk, krk};

fn xy(s: u8) -> (i32, i32) {
    (i32::from(s % 8), i32::from(s / 8))
}

fn distance(a: u8, b: u8) -> i32 {
    let (ax, ay) = xy(a);
    let (bx, by) = xy(b);
    (ax - bx).abs().max((ay - by).abs())
}

fn corner(s: u8) -> bool {
    let (x, y) = xy(s);
    [0, 7].contains(&x) && [0, 7].contains(&y)
}

fn opposition(k: u8, b: u8) -> bool {
    (k % 8 == b % 8 || k / 8 == b / 8) && distance(k, b) == 2
}

fn rook_half_entry(k: u8, r: u8, b: u8) -> bool {
    corner(b)
        && opposition(k, b)
        && if k / 8 == b / 8 {
            (xy(r).1 - xy(b).1).abs() == 1
        } else {
            (xy(r).0 - xy(b).0).abs() == 1
        }
}

/// 0.1/0.2 of the rare corner start: one prescribed move at every step.
/// Compute the waiting square directly, without the controller's corner frame.
fn trap_step(k: u8, r: u8, b: u8, start_black: u8, step: usize) -> Vec<u8> {
    let ((kx, ky), (rx, ry), (sx, sy)) = (xy(k), xy(r), xy(start_black));
    let at = |x: i32, y: i32| (y * 8 + x) as u8;
    let shared_rank = ky == sy;
    match (step, shared_rank) {
        (1, true) => vec![at(rx, ry + (ry - ky))],
        (1, false) => vec![at(rx + (rx - kx), ry)],
        (2, true) => {
            let direction = (rx - xy(b).0).signum();
            let x = rx + direction;
            vec![at(
                if (0..8).contains(&x) {
                    x
                } else {
                    rx - direction
                },
                ry,
            )]
        }
        (2, false) => {
            let direction = (ry - xy(b).1).signum();
            let y = ry + direction;
            vec![at(
                rx,
                if (0..8).contains(&y) {
                    y
                } else {
                    ry - direction
                },
            )]
        }
        (_, true) => vec![at(sx, ry)],
        (_, false) => vec![at(rx, sy)],
    }
}

/// Every permitted line from a phase-zero start: three rook moves, then mate.
fn trap_lines(k: u8, r: u8, b: u8) -> usize {
    fn walk(play: krk::half::Play, k: u8, r: u8, b: u8, start_black: u8, step: usize) -> usize {
        // 0.1 when the kings share a rank, 0.2 when they share a file.
        let rules = if xy(k).1 == xy(start_black).1 {
            [
                krk::half::Rule::TrapStep,
                krk::half::Rule::TrapWait,
                krk::half::Rule::TrapMate,
            ]
        } else {
            [
                krk::half::Rule::TrapStepF,
                krk::half::Rule::TrapWaitF,
                krk::half::Rule::TrapMateF,
            ]
        };
        let actions = play.moves(k, r, b);
        assert!(actions.iter().all(|a| a.rule == rules[step - 1]));
        let mut actual: Vec<u8> = actions.iter().map(|a| a.movement.1).collect();
        let mut expected = trap_step(k, r, b, start_black, step);
        actual.sort_unstable();
        expected.sort_unstable();
        assert_eq!(actual, expected, "step {step} at ({k}, {r}, {b})");
        let mut lines = 0;
        for action in actions {
            assert_eq!(action.movement.0, k, "our king stays");
            let rook = action.movement.1;
            let mut replies = Vec::new();
            core::black_moves(k, rook, b, &mut replies);
            if step == 3 {
                assert!(replies.is_empty() && core::rook_hits(rook, b, k), "mate");
                lines += 1;
                continue;
            }
            assert_eq!(replies.len(), 1, "one Black reply");
            assert!(!replies[0].1, "the rook is not captured");
            let mut next = play;
            next.advance(action);
            lines += walk(next, k, rook, replies[0].0, start_black, step + 1);
        }
        lines
    }
    walk(krk::half::Play::new(k, r, b), k, r, b, b, 1)
}

#[test]
fn krk_half_phase_zero_entry_matches_and_every_other_start_has_a_move() {
    let mut count = 0;
    let mut lines = 0;
    let mut domains = [0; 2];
    for k in 0..64 {
        for piece in 0..64 {
            for b in 0..64 {
                if core::legal_wtm(k, piece, b) {
                    domains[0] += 1;
                    let expected = rook_half_entry(k, piece, b);
                    let play = krk::half::Play::new(k, piece, b);
                    let actual = play.in_phase_zero();
                    assert_eq!(
                        actual, expected,
                        "KRK half phase zero at ({k}, {piece}, {b})"
                    );
                    assert!(!play.moves(k, piece, b).is_empty());
                    if expected {
                        count += 1;
                        lines += trap_lines(k, piece, b);
                    }
                    // KRK quarter-board has no phase zero since 2026-10-27.
                    assert!(!krk::quarter::Play::new(k, piece, b).quick_active());
                }
                if kqk::position::legal_wtm(k, piece, b) {
                    domains[1] += 1;
                    // The KQK half-board and quarter-board methods have no phase zero
                    // since 2026-10-27. Knight Follow's corner mate (2026-11-25) is
                    // covered in kqk_instructions.rs.
                    assert!(
                        !kqk::knight_follow::Play::new(k, piece, b)
                            .moves(k, piece, b)
                            .is_empty()
                    );
                    assert!(
                        !kqk::half::Play::new(k, piece, b)
                            .moves(k, piece, b)
                            .is_empty()
                    );
                    assert!(
                        !kqk::quarter::Play::new(k, piece, b)
                            .moves(k, piece, b)
                            .is_empty()
                    );
                }
            }
        }
    }
    assert_eq!(domains, [175_168, 144_508]);
    assert_eq!(count, 56);
    assert_eq!(lines, 56);
}
