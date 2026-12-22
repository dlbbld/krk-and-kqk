//! Compile with the KBBK library as in the corner-entry decision record.
//! The longest setup and the longest game can follow different defences.
use kbbk::audit::Audit;
use kbbk::controller::{State, choices};
use kbbk::position::{NPOS, Position, Turn};

#[derive(Clone, Copy, Default)]
struct Lengths {
    setup: u8,
    game: u8,
    // Zero means no line reaches phase two with White's king still.
    fixed_king_game: u8,
}

// The full audit runs first and checks acyclicity. Phase one has no history.
// At a phase-zero start or a completed cage, let the audit handle the rest.
fn lengths(p: Position, cache: &mut [Lengths], audit: &mut Audit) -> Lengths {
    let i = p.index();
    if cache[i].game != 0 {
        return cache[i];
    }
    let moves = choices(p, State::default());
    let mut longest = Lengths::default();
    if moves[0].rule.number().starts_with("1.") {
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
        if moves[0].rule.number().starts_with("2.") {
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
