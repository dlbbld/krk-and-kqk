use kbbk::position::{NPOS, Position, Turn, bishop_attacks, bit, king_attacks};
use std::collections::HashSet;

fn walk_diagonals(s: u8, occupied: u64) -> u64 {
    let mut result = 0;
    for (dx, dy) in [(1, 1), (-1, 1), (1, -1), (-1, -1)] {
        let mut x = (s % 8) as i8 + dx;
        let mut y = (s / 8) as i8 + dy;
        while (0..8).contains(&x) && (0..8).contains(&y) {
            let square = bit((8 * y + x) as u8);
            result |= square;
            if occupied & square != 0 {
                break;
            }
            x += dx;
            y += dy;
        }
    }
    result
}

#[test]
fn bishop_rays_agree_with_a_walk_for_every_blocker_pattern() {
    for s in 0..64 {
        let rays = walk_diagonals(s, 0);
        let mut blockers = rays;
        loop {
            let expected = walk_diagonals(s, blockers);
            assert_eq!(bishop_attacks(s, blockers), expected);
            assert_eq!(bishop_attacks(s, blockers | !rays), expected);
            if blockers == 0 {
                break;
            }
            blockers = (blockers - 1) & rays;
        }
    }
}

#[test]
fn indices_cover_both_colour_classes_once() {
    for i in 0..NPOS {
        let p = Position::from_index(i);
        assert_eq!((p.dark / 8 + p.dark % 8) % 2, 0);
        assert_eq!((p.light / 8 + p.light % 8) % 2, 1);
        assert_eq!(p.index(), i);
    }
}

#[test]
fn fen_checks_material_turn_and_syntax() {
    let (p, t) = Position::parse("7k/8/8/8/8/8/3K4/1BB5 w - - 12 70").unwrap();
    assert_eq!(t, Turn::White);
    assert_eq!((p.wk, p.dark, p.light, p.bk), (11, 2, 1, 63));
    assert_eq!(p.fen(t), "7k/8/8/8/8/8/3K4/1BB5 w - - 0 1");
    assert_eq!(Position::parse(&p.fen(t)), Some((p, t)));
    assert!(!Position { wk: 64, ..p }.valid(t));
    assert!(!Position { wk: p.dark, ..p }.valid(t));
    assert!(
        !Position {
            light: p.dark,
            dark: p.light,
            ..p
        }
        .valid(t)
    );
    for fen in [
        "7k/8/8/8/8/8/3K4/B1B5 w - - 0 1", // same colour
        "7k/8/8/8/8/8/3K4/1B6 w - - 0 1",
        "7k/8/8/8/8/8/3K4/1BBB4 w - - 0 1",
        "7k/8/8/8/8/8/3K4/1Bb5 w - - 0 1",
        "7k/6K1/8/8/8/8/8/1BB5 b - - 0 1", // adjacent kings
        "7k/8/8/8/8/8/3K4/BB6 w - - 0 1",  // Black in check
        "7k/8/8/8/8/8/3K4/1BB5 x - - 0 1",
        "7k/8/8/8/8/8/3K4/1BB5 w K - 0 1",
        "7k/8/8/8/8/8/3K4/1BB5 w - a6 0 1",
        "7k/8/8/8/8/8/3K4/1BB5 w - - -1 1",
        "7k/8/8/8/8/8/3K4/1BB5 w - - 0 0",
        "7k/8/8/8/8/8/3K4/1BB5 w - - 0 1 extra",
        "7k/8/8/8/8/8/3K4/1BB5 w - -",
        "7k/8/8/8/8/8/3K4/1BB4 w - - 0 1",
        "7k/8/8/8/8/8/3K4/1BB6 w - - 0 1",
        "7k/8/8/8/8/8/3K4/1BB23 w - - 0 1",
        "7k/8/8/8/8/8/8/3K4/1BB5 w - - 0 1",
    ] {
        assert!(Position::parse(fen).is_none(), "{fen}");
    }
}

#[test]
fn white_king_blocks_a_bishop_and_may_leave_one_en_prise() {
    let (p, _) = Position::parse("7k/8/8/8/8/8/3K4/1BB5 w - - 0 1").unwrap();
    let moves: Vec<_> = p.white_moves().collect();
    let unique: HashSet<_> = moves.iter().copied().collect();
    assert_eq!(unique.len(), moves.len());
    assert_eq!(moves.iter().filter(|q| q.wk != p.wk).count(), 7);
    assert_eq!(moves.iter().filter(|q| q.dark != p.dark).count(), 2);
    assert_eq!(moves.iter().filter(|q| q.light != p.light).count(), 7);
    assert!(moves.iter().all(|q| q.valid(Turn::Black)));
    assert!(moves.iter().any(|q| q.light == 55 && q.can_capture())); // Bh7
}

#[test]
fn black_cannot_escape_check_along_the_checking_diagonal() {
    let (p, _) = Position::parse("8/8/8/8/3k4/8/8/BB5K b - - 0 1").unwrap();
    assert!(p.check());
    assert_eq!(p.black_targets() & bit(36), 0); // d4 to e5
    assert!(p.black_moves().all(|q| q.valid(Turn::White)));
    assert!(p.black_moves().any(|q| q.bk == 26)); // d4 to c4
}

#[test]
fn distinguish_mate_stalemate_and_an_only_capture() {
    let (mate, _) = Position::parse("k7/2K5/1BB5/8/8/8/8/8 b - - 0 1").unwrap();
    assert!(mate.mate() && !mate.stalemate());
    let (stale, _) = Position::parse("k7/2K5/1B2B3/8/8/8/8/8 b - - 0 1").unwrap();
    assert!(stale.stalemate() && !stale.mate());
    let (capture, _) = Position::parse("k7/BBK5/8/8/8/8/8/8 b - - 0 1").unwrap();
    assert!(capture.check() && capture.can_capture());
    assert_eq!(capture.black_targets(), bit(48)); // Kxa7, since Kc7 guards b7
    assert_eq!(capture.black_moves().count(), 0);
    assert!(!capture.mate() && !capture.stalemate());
    assert_eq!(king_attacks(capture.bk), bit(48) | bit(49) | bit(57));
}
