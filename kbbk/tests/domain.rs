//! Solve the domain independently, then compare phase zero with optimal play.
//! cargo test --release --manifest-path kbbk/Cargo.toml --test domain -- --ignored

use kbbk::position::{NPOS, Position, Turn, bit, king_attacks};
use std::collections::VecDeque;

#[test]
fn two_draw_families_and_the_preceding_black_trap() {
    for fen in [
        "8/8/8/8/8/8/B7/k1K1B3 w - - 0 1",
        "8/8/8/8/8/1BK5/8/Bk6 w - - 0 1",
    ] {
        let (p, _) = Position::parse(fen).unwrap();
        assert!(p.drawn());
        assert!(p.white_moves().all(|m| m.can_capture() || m.stalemate()));
    }
    let (trap, _) = Position::parse("8/8/8/8/8/1BK5/8/B1k5 b - - 0 1").unwrap();
    assert!(trap.trap() && !trap.can_capture() && !trap.stalemate());
    assert!(trap.black_moves().any(|m| m.bk == 1 && m.drawn()));
    let (escape, _) = Position::parse("8/8/8/8/8/2K5/4B3/B1k5 b - - 0 1").unwrap();
    assert!(!escape.trap());
    assert!(escape.black_moves().all(|m| !m.drawn()));
}

const DRAW: u8 = u8::MAX;

// Distances count White moves. Propagate backward in increasing distance,
// beginning with checkmates. A White position needs one winning move, a
// Black position needs every reply to win for White. Captures are counted
// but never discharged, because the remaining single bishop cannot mate.
fn solve() -> (Vec<u8>, Vec<u8>) {
    let mut white = vec![DRAW; NPOS];
    let mut black = vec![DRAW; NPOS];
    let mut pending = vec![0; NPOS];
    let mut queue = VecDeque::new();
    for i in 0..NPOS {
        let p = Position::from_index(i);
        if p.valid(Turn::Black) {
            pending[i] = p.black_targets().count_ones();
            if p.mate() {
                black[i] = 0;
                queue.push_back((Turn::Black, p));
            }
        }
    }
    while let Some((turn, p)) = queue.pop_front() {
        match turn {
            Turn::White => {
                // Black could have come from check.
                let mut sources = king_attacks(p.bk) & !p.occupied() & !king_attacks(p.wk);
                while sources != 0 {
                    let bk = sources.trailing_zeros() as u8;
                    sources &= sources - 1;
                    let i = Position { bk, ..p }.index();
                    assert!(pending[i] > 0);
                    pending[i] -= 1;
                    if pending[i] == 0 {
                        black[i] = white[p.index()];
                        queue.push_back((Turn::Black, Position { bk, ..p }));
                    }
                }
            }
            Turn::Black => {
                // All White moves here are reversible as geometric moves.
                // Filter out predecessors where Black was already in check.
                for previous in p.white_moves() {
                    let i = previous.index();
                    if white[i] == DRAW && previous.valid(Turn::White) {
                        white[i] = black[p.index()] + 1;
                        queue.push_back((Turn::White, previous));
                    }
                }
            }
        }
    }
    (white, black)
}

// Generate an independent set of destinations by walking the board. The
// bishops cannot block each other. An unchecked Black king is already off
// both diagonals, and a checked Black king vacates its square when moving.
fn diagonal_mask(s: u8, wk: u8) -> u64 {
    let mut mask = 0;
    for dx in [-1, 1] {
        for dy in [-1, 1] {
            let mut x = (s % 8) as i8 + dx;
            let mut y = (s / 8) as i8 + dy;
            while (0..8).contains(&x) && (0..8).contains(&y) {
                let t = (8 * y + x) as u8;
                if t == wk {
                    break;
                }
                mask |= bit(t);
                x += dx;
                y += dy;
            }
        }
    }
    mask
}

fn neighbours() -> [u64; 64] {
    let mut masks = [0; 64];
    for s in 0u8..64 {
        for t in 0..64 {
            if (s / 8).abs_diff(t / 8).max((s % 8).abs_diff(t % 8)) == 1 {
                masks[s as usize] |= bit(t);
            }
        }
    }
    masks
}

// Remove each generated move from an independently computed mask exactly
// once. Also verify the distance recurrence in the forward direction.
fn audit_black(p: Position, check: bool, targets: u64, white: &[u8], distance: u8) {
    let bishops = bit(p.dark) | bit(p.light);
    let capture = targets & bishops != 0;
    let stale = !check && targets == 0;
    assert_eq!(p.check(), check);
    assert_eq!(p.black_targets(), targets);
    assert_eq!(p.can_capture(), capture);
    assert_eq!(p.stalemate(), stale);
    assert_eq!(p.mate(), check && targets == 0);
    let mut remaining = targets & !bishops;
    let mut longest = if capture || stale { DRAW } else { 0 };
    for m in p.black_moves() {
        assert_eq!(m, Position { bk: m.bk, ..p });
        assert_ne!(remaining & bit(m.bk), 0);
        remaining ^= bit(m.bk);
        longest = longest.max(white[m.index()]);
    }
    assert_eq!(remaining, 0);
    assert_eq!(longest, distance);
    assert_eq!(p.trap(), longest == DRAW && !capture && !stale, "{p:?}");
}

fn audit_white(p: Position, mut remaining: [u64; 3], black: &[u8], distance: u8) {
    let mut shortest = DRAW;
    for m in p.white_moves() {
        let (i, to, expected) = if m.wk != p.wk {
            (0, m.wk, Position { wk: m.wk, ..p })
        } else if m.dark != p.dark {
            (1, m.dark, Position { dark: m.dark, ..p })
        } else {
            (
                2,
                m.light,
                Position {
                    light: m.light,
                    ..p
                },
            )
        };
        assert_eq!(m, expected);
        assert_ne!(remaining[i] & bit(to), 0);
        remaining[i] ^= bit(to);
        shortest = shortest.min(black[m.index()].saturating_add(1));
    }
    assert_eq!(remaining, [0, 0, 0]);
    assert_eq!(shortest, distance);
    assert_eq!(p.drawn(), shortest == DRAW, "{p:?}");
    if p.drawn() {
        assert!(p.white_moves().all(|m| m.can_capture() || m.stalemate()));
    }
}

// Count a departure only if every winning first move reduces the number of
// bishops on the two long diagonals. This uses no corner pattern or rule.
fn must_leave(p: Position, black: &[u8]) -> bool {
    let aligned =
        |q: Position| u8::from(q.dark % 8 == q.dark / 8) + u8::from(q.light % 8 + q.light / 8 == 7);
    let before = aligned(p);
    before != 0
        && p.white_moves()
            .all(|q| black[q.index()] == DRAW || aligned(q) < before)
}

#[test]
#[ignore = "exhaustive KBBK retrograde and legal move audit, run in release mode"]
fn every_legal_position_and_every_successor() {
    let (white, black) = solve();
    let around = neighbours();
    let mut method = kbbk::audit::Audit::default();
    let mut departures = [0; 7];
    let mut starts = 0;
    let mut draws = 0;
    let mut traps = 0;
    let mut longest = 0;
    for i in 0..NPOS {
        let p = Position::from_index(i);
        let Position {
            wk,
            dark,
            light,
            bk,
        } = p;
        assert_eq!(p.index(), i);
        assert_eq!((dark / 8 + dark % 8) % 2, 0);
        assert_eq!((light / 8 + light % 8) % 2, 1);
        let bishops = bit(dark) | bit(light);
        let valid =
            wk != bk && (bit(wk) | bit(bk)) & bishops == 0 && around[wk as usize] & bit(bk) == 0;
        assert_eq!(p.valid(Turn::Black), valid);
        if !valid {
            assert!(!p.valid(Turn::White));
            continue;
        }
        let d = diagonal_mask(dark, wk);
        let l = diagonal_mask(light, wk);
        let check = (d | l) & bit(bk) != 0;
        let replies = around[bk as usize] & !(d | l | around[wk as usize]);
        audit_black(p, check, replies, &white, black[i]);
        traps += usize::from(p.trap());
        assert_eq!(p.valid(Turn::White), !check);
        if !check {
            let k = around[wk as usize] & !(around[bk as usize] | bishops);
            audit_white(p, [k, d, l], &black, white[i]);
            starts += 1;
            if p.drawn() {
                draws += 1;
            } else {
                longest = longest.max(white[i]);
                if must_leave(p, &black) {
                    // A safe move cannot leave Black on a neighbouring square
                    // from which this picture can arise on the next turn.
                    for source in 0..64 {
                        let prev = Position { bk: source, ..p };
                        if prev.valid(Turn::Black) && prev.black_moves().any(|q| q == p) {
                            assert!(prev.can_capture());
                        }
                    }
                    let line = method.line(p);
                    assert_eq!(line[0].0.rule, kbbk::controller::Rule::Ba3);
                    assert_eq!(line.len(), usize::from(white[i]));
                    departures[line.len()] += 1;
                }
            }
        }
    }
    assert_eq!(starts, 2_504_128);
    assert_eq!(draws, 520);
    assert_eq!(traps, 48);
    assert_eq!(longest, 19);
    assert_eq!(departures, [0, 0, 0, 0, 0, 80, 16]);
}
