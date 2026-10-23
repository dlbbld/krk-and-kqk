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

fn knight(q: u8, b: u8) -> bool {
    let (qx, qy) = xy(q);
    let (bx, by) = xy(b);
    matches!(((qx - bx).abs(), (qy - by).abs()), (1, 2) | (2, 1))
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

fn rook_quarter_entry(k: u8, b: u8) -> bool {
    if corner(b) && distance(k, b) == 2 {
        return true;
    }
    let (kx, ky) = xy(k);
    let (bx, by) = xy(b);
    for (cx, cy) in [(0, 0), (7, 0), (0, 7), (7, 7)] {
        let dx = if cx == 0 { 1 } else { -1 };
        let dy = if cy == 0 { 1 } else { -1 };
        let on_horizontal_edge = bx == cx + dx && by == cy;
        let on_vertical_edge = bx == cx && by == cy + dy;
        let inward_opposition = (on_horizontal_edge && kx == bx && ky == by + 2 * dy)
            || (on_vertical_edge && kx == bx + 2 * dx && ky == by);
        let corner_diagonal = kx == cx + 2 * dx && ky == cy + 2 * dy;
        if (on_horizontal_edge || on_vertical_edge) && (inward_opposition || corner_diagonal) {
            return true;
        }
    }
    false
}

fn knight_approach_entry(k: u8, q: u8, b: u8) -> bool {
    let (bx, by) = xy(b);
    let inward = (bx + if bx == 0 { 1 } else { -1 }) + 8 * (by + if by == 0 { 1 } else { -1 });
    corner(b) && (opposition(k, b) || (knight(q, b) && distance(k, inward as u8) == 1))
}

#[test]
fn all_five_written_phase_zero_entries_match_the_controllers() {
    let mut counts = [0; 5];
    let mut domains = [0; 2];
    let mut split_counts = [0; 2];
    for k in 0..64 {
        for piece in 0..64 {
            for b in 0..64 {
                if core::legal_wtm(k, piece, b) {
                    domains[0] += 1;
                    let expected = [rook_half_entry(k, piece, b), rook_quarter_entry(k, b)];
                    let actual = [
                        krk::half::Play::new(k, piece, b).quick_active(),
                        krk::quarter::quick_shape(k, piece, b),
                    ];
                    assert_eq!(actual, expected, "KRK entry at ({k}, {piece}, {b})");
                    for i in 0..2 {
                        counts[i] += usize::from(expected[i]);
                    }
                }
                if kqk::position::legal_wtm(k, piece, b) {
                    domains[1] += 1;
                    let queen_entry = corner(b) && (opposition(k, b) || knight(piece, b));
                    let expected = [knight_approach_entry(k, piece, b), queen_entry, queen_entry];
                    let half_moves = kqk::half::Play::new(k, piece, b).moves(k, piece, b);
                    assert!(!half_moves.is_empty(), "KQK half has no first move");
                    let half_starts = half_moves
                        .iter()
                        .filter(|a| {
                            matches!(
                                a.rule,
                                kqk::half::Rule::ZA1 | kqk::half::Rule::ZB1 | kqk::half::Rule::ZB2
                            )
                        })
                        .count();
                    assert!(half_starts == 0 || half_starts == half_moves.len());
                    // Zero A has priority even when both written entries hold.
                    // If neither holds, skip both and use ordinary play.
                    let zero_a = corner(b) && opposition(k, b);
                    let zero_b = corner(b) && knight(piece, b);
                    let quarter_moves = kqk::quarter::Play::new(k, piece, b).moves(k, piece, b);
                    assert!(!quarter_moves.is_empty());
                    assert!(
                        half_moves
                            .iter()
                            .all(|a| (a.rule == kqk::half::Rule::ZA1) == zero_a)
                    );
                    assert!(
                        quarter_moves
                            .iter()
                            .all(|a| (a.rule == kqk::quarter::Rule::ZA1) == zero_a)
                    );
                    assert!(quarter_moves.iter().all(|a| matches!(
                        a.rule,
                        kqk::quarter::Rule::ZB1 | kqk::quarter::Rule::ZB2
                    ) == (!zero_a && zero_b)));
                    split_counts[0] += usize::from(zero_a);
                    split_counts[1] += usize::from(!zero_a && zero_b);
                    let actual = [
                        matches!(
                            kqk::knight_approach::Play::new(k, piece, b).phase,
                            kqk::knight_approach::Phase::Quick
                                | kqk::knight_approach::Phase::QuickKnightMate
                        ),
                        half_starts > 0,
                        kqk::quarter::entry(0, k, piece, b),
                    ];
                    assert_eq!(actual, expected, "KQK entry at ({k}, {piece}, {b})");
                    for i in 0..3 {
                        counts[i + 2] += usize::from(expected[i]);
                    }
                }
            }
        }
    }
    assert_eq!(domains, [175_168, 144_508]);
    assert_eq!(counts, [56, 1824, 392, 832, 832]);
    assert_eq!(split_counts, [376, 456]);
}
