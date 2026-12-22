//! Compile with the KBBK library as in the corner-entry decision record.
//! The longest setup and the longest game can follow different defences.
use kbbk::audit::Audit;
use kbbk::controller::{State, choices};
use kbbk::position::{NPOS, Position, Turn};

#[derive(Clone, Copy, Default)]
struct Lengths {
    setup: u8,
    game: u8,
    // Zero means no line forms either pair with White's king still.
    fixed_king_game: u8,
}

// Rotate Black's triangle to the top, independently of the controller.
// The position of White's king does not affect either entry condition.
fn formed_pair(p: Position) -> bool {
    let rotate = |s: u8| 8 * (s % 8) + (7 - s / 8);
    let (mut k, mut a, mut b) = (p.bk, p.dark, p.light);
    for _ in 0..4 {
        let (x, y) = (k % 8, k / 8);
        if y > x && x + y > 7 {
            return match (a.min(b), a.max(b)) {
                (27, 28) => true,                                      // d4 e4
                (35, 36) => matches!((x, y), (3..=4, 6) | (2..=5, 7)), // d5 e5
                _ => false,
            };
        }
        (k, a, b) = (rotate(k), rotate(a), rotate(b));
    }
    false
}

// The full audit runs first and checks acyclicity. Phase one has no history.
// At a phase-zero start or a completed cage, let the audit handle the rest.
fn lengths(p: Position, cache: &mut [Lengths], audit: &mut Audit) -> Lengths {
    let i = p.index();
    if cache[i].game != 0 {
        return cache[i];
    }
    let moves = choices(p, State::default());
    let rule = moves[0].rule.number();
    let paired = formed_pair(p);
    // When the king is already in place, a six-square cage skips phase two.
    assert_eq!(
        paired,
        rule.starts_with("2.") || matches!(rule, "3.1" | "3.2"),
        "unexpected entry under rule {rule} at {}",
        p.fen(Turn::White)
    );
    let mut longest = Lengths::default();
    if rule.starts_with("1.") {
        for c in moves {
            assert_eq!(c.next, State::default());
            for reply in c.after.black_moves() {
                let next = lengths(reply, cache, audit);
                longest.setup = longest.setup.max(next.setup);
                longest.game = longest.game.max(next.game);
                if c.after.wk == p.wk && next.fixed_king_game > 0 {
                    longest.fixed_king_game = longest.fixed_king_game.max(1 + next.fixed_king_game);
                }
            }
        }
        // Count White's move even when it mates immediately.
        longest.setup += 1;
        longest.game += 1;
    } else {
        longest.game = audit.line(p).len().try_into().unwrap();
        // Once the pair is ready the normal king walk is allowed.
        // Phase zero and mates before the pair do not qualify.
        if paired {
            longest.fixed_king_game = longest.game;
        }
    }
    cache[i] = longest;
    longest
}

fn main() {
    let mut audit = Audit::default();
    let report = audit.run();
    let mut cache = vec![Lengths::default(); NPOS];
    let mut setup = [0usize; 51];
    let mut game = [0usize; 51];
    let mut fixed = [0usize; 51];
    let mut sum = 0u64;
    for i in 0..NPOS {
        let p = Position::from_index(i);
        if p.valid(Turn::White) && !p.drawn() {
            let n = lengths(p, &mut cache, &mut audit);
            setup[usize::from(n.setup)] += 1;
            game[usize::from(n.game)] += 1;
            fixed[usize::from(n.fixed_king_game)] += 1;
            sum += u64::from(n.game);
        }
    }
    assert_eq!(sum, report.sum);
    assert_eq!(game.iter().sum::<usize>(), report.starts);
    assert_eq!(
        game.iter().rposition(|&n| n > 0),
        Some(report.maximum.into())
    );
    println!("source\t{}", kbbk::build_id());
    println!("moves\tphase_one_starts\tfull_game_starts\tfixed_king_game_starts");
    for i in 0..=usize::from(report.maximum) {
        println!("{i}\t{}\t{}\t{}", setup[i], game[i], fixed[i]);
    }
}
