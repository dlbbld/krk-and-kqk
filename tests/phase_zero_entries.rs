//! Compare the explicit written phase-zero gates with each controller over
//! every legal starting placement. Geometry here follows the entry paragraphs,
//! independently of the controllers' orientation and corner helpers.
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

#[test]
fn krk_half_b0_entry_matches_and_every_other_start_has_a_move() {
    let mut count = 0;
    let mut domains = [0; 2];
    for k in 0..64 {
        for piece in 0..64 {
            for b in 0..64 {
                if core::legal_wtm(k, piece, b) {
                    domains[0] += 1;
                    let expected = rook_half_entry(k, piece, b)
                        && krk::half::cage(k, piece, b, krk::half::Axis::Rank).is_none()
                        && krk::half::cage(k, piece, b, krk::half::Axis::File).is_none();
                    let actual = krk::half::Play::new(k, piece, b)
                        .moves(k, piece, b)
                        .iter()
                        .any(|a| a.rule == krk::half::Rule::B0);
                    assert_eq!(actual, expected, "KRK half B0 entry at ({k}, {piece}, {b})");
                    count += usize::from(expected);
                    // KRK quarter-board has no phase zero since 2026-10-27.
                    assert!(!krk::quarter::Play::new(k, piece, b).quick_active());
                }
                if kqk::position::legal_wtm(k, piece, b) {
                    domains[1] += 1;
                    // The KQK methods have no phase zero since 2026-10-27.
                    assert!(
                        !kqk::knight_approach::Play::new(k, piece, b)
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
    assert_eq!(count, 48);
}
