use kbbk::audit::Audit;
use kbbk::controller::{Rule, State, choices, moved};
use kbbk::position::{Position, Turn};

fn start(board: &str) -> Position {
    Position::parse(&format!("{board} w - - 0 1")).unwrap().0
}

fn check(board: &str, rule: Rule, expected: &[(u8, u8)]) {
    let p = start(board);
    let moves = choices(p, State::default());
    assert!(moves.iter().all(|c| c.rule == rule));
    let mut pairs = moves.iter().map(|c| moved(p, c.after)).collect::<Vec<_>>();
    pairs.sort_unstable();
    assert_eq!(pairs, expected);
}

#[test]
fn opening_priority_and_ties() {
    // The attacked e1 bishop has equally distant escapes on h4 and a5.
    check("8/1B6/8/8/8/8/8/K2kB3", Rule::Clear, &[(4, 31), (4, 32)]);
    // Black on e4. Bh8 keeps the d4 square covered.
    check("8/8/8/8/4k1K1/8/8/B2B4", Rule::Cover, &[(0, 63)]);
    check(
        "8/8/5B1k/8/7K/8/2B5/8",
        Rule::Free,
        &[(10, 3), (10, 17), (10, 24)],
    );
    // Kc4, bishops b1 and c1. Either bishop can line up.
    check(
        "8/8/8/8/2K5/8/8/1BB1k3",
        Rule::Prepare,
        &[(1, 28), (2, 9), (2, 20)],
    );
    check("8/8/8/8/2KB4/5k2/8/1B6", Rule::Switch, &[(26, 34)]);
    check("8/8/2k5/8/2KB4/8/B7/8", Rule::Reroute, &[(8, 1)]);
}

#[test]
fn corner_route_is_committed() {
    let mut p = start("8/8/8/3B4/2KB4/8/k7/8");
    let mut state = State::default();
    // 1.Kb4 Kb1 2.Ka4 Kc1 3.Be4 Kd1 4.Kb4 Kc1 5.Kc4 Kd2
    for (i, (target, reply)) in [(25, 1), (24, 2), (28, 3), (25, 2), (26, 11)]
        .into_iter()
        .enumerate()
    {
        let options = choices(p, state);
        assert_eq!(options.len(), 1);
        let c = options[0];
        assert_eq!(moved(p, c.after).1, target);
        assert_eq!(c.label().0, format!("3.1({})", i + 1));
        p = c.after.black_moves().find(|q| q.bk == reply).unwrap();
        state = c.next;
    }
    assert_eq!(choices(p, state)[0].rule, Rule::Lead);
    assert_ne!(choices(p, State::default())[0].rule, Rule::Lead);
}

#[test]
fn every_central_pair_entry_reaches_mate_in_all_eight_views() {
    let mut audit = Audit::default();
    let mut count = 0;
    for transpose in [true, false] {
        for origin in [0, 7, 56, 63] {
            let map = |s: u8| origin ^ (if transpose { s % 8 * 8 + s / 8 } else { s });
            let (a, b) = (map(27), map(35));
            let (dark, light) = if (a % 8 + a / 8) % 2 == 0 {
                (a, b)
            } else {
                (b, a)
            };
            for bk in 0..64 {
                let p = Position {
                    wk: map(26),
                    dark,
                    light,
                    bk,
                };
                if !p.valid(Turn::White) {
                    continue;
                }
                count += 1;
                let line = audit.line(p);
                assert!(line.last().unwrap().0.after.mate());
                assert_eq!(line.last().unwrap().0.label().0, "5.4(5)");
            }
        }
    }
    assert_eq!(count, 8 * 34);
}

#[test]
#[ignore = "full method and board-history audit, run in release mode"]
fn all_starts_all_choices_and_all_replies() {
    let mut audit = Audit::default();
    let r = audit.run();
    assert!(r.maximum <= 50);
    assert!(r.by_rule.iter().all(|&n| n > 0));
    assert_eq!(r.by_rule.iter().sum::<usize>(), r.white_edges);
    assert_eq!(audit.line(r.longest).len(), usize::from(r.maximum));
}
