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
    // Clear h1 before moving the king. The opposite corner a8 is excluded.
    check("8/8/8/8/8/8/8/K1k1B2B", Rule::Uncorner, &[(7, 49)]);
    check("8/8/8/8/4k1K1/8/8/B2B4", Rule::Uncorner, &[(0, 9), (0, 54)]);
    check("8/8/8/8/8/1k6/8/KB2B3", Rule::Clear, &[(1, 55)]);
    // The attacked e1 bishop can cover e1 from h4 or a5, equally far from Black.
    check("8/1B6/8/8/8/8/8/K2kB3", Rule::Cover, &[(4, 31), (4, 32)]);
    check(
        "8/8/5B1k/8/7K/8/2B5/8",
        Rule::Free,
        &[(10, 3), (10, 17), (10, 24)],
    );
}

#[test]
fn lowest_rank_is_compared_across_both_bishops_in_the_current_view() {
    // Both targets are available. Reversing the ranks reverses their priority.
    check("8/7k/2B5/8/2K5/2B5/8/8", Rule::Place, &[(18, 27)]);
    check("8/8/2B5/2K5/8/2B5/7k/8", Rule::Place, &[(42, 35)]);
    // b2 is lower than e3 and e4. If both bishops can use rank two,
    // all qualifying destinations on that rank remain available.
    check("8/8/8/8/2K5/8/8/1BB1k3", Rule::Prepare, &[(2, 9)]);
    check("7k/8/8/8/2K5/8/8/2B2B2", Rule::Prepare, &[(2, 9), (5, 14)]);
    check("8/8/8/8/2KB4/5k2/8/1B6", Rule::Switch, &[(26, 34)]);
    check("8/8/2k5/8/2KB4/8/B7/8", Rule::Reroute, &[(8, 1)]);
}

#[test]
fn either_corner_neighbour_calls_for_one_switch_then_a_fresh_edge_test() {
    for board in ["8/8/8/3B4/2KB4/8/k7/8", "8/8/8/3B4/2KB4/8/8/1k6"] {
        let p = start(board);
        let [switch] = choices(p, State::default())[..] else {
            panic!("expected Kc5 only");
        };
        assert_eq!(switch.rule, Rule::Corner);
        assert_eq!(moved(p, switch.after), (26, 34));
        for reply in switch.after.black_moves() {
            let [next] = choices(reply, switch.next)[..] else {
                panic!("expected one turn after Kc5");
            };
            let expected = match reply.bk {
                16 => (Rule::Turn, (34, 43)),             // ...Ka3, Kd6
                1 | 2 | 10 => (Rule::Straight, (27, 36)), // ...Kb1, Kc1 or Kc2, Be5
                _ => panic!("unexpected reply"),
            };
            assert_eq!((next.rule, moved(reply, next.after)), expected);
        }
    }
}

#[test]
fn last_half_slide_leads_directly_to_either_check_order() {
    // Both openings lead to the unreflected view with the king on the right.
    let mut audit = Audit::default();
    let mut orders = std::collections::HashSet::new();
    for board in ["8/4k3/8/4B3/4BK2/8/8/8", "8/8/4k3/4B3/4BK2/8/8/8"] {
        let line = audit.line(start(board));
        let [
            ..,
            (slide, _),
            (king, Some(p)),
            (check, Some(q)),
            (mate, None),
        ] = line[..]
        else {
            panic!("missing two checks");
        };
        assert_eq!(slide.label().0, "5.1(1)");
        assert_eq!(king.label().0, "5.1(2)");
        assert_eq!(p.wk, 41); // b6
        assert_eq!(check.label().0, "5.3(1)");
        assert!(check.after.check());
        assert_eq!(mate.label().0, "5.3(2)");
        assert!(mate.after.mate());
        orders.insert((p.bk, moved(p, check.after), moved(q, mate.after)));
    }
    // With Black on a8 start Bb7+, and on b8 start Bd6+.
    assert!(orders.contains(&(56, (40, 49), (34, 43))));
    assert!(orders.contains(&(57, (34, 43), (40, 49))));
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
                assert_eq!(line.last().unwrap().0.label().0, "5.3(2)");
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
    assert_eq!((r.starts, r.draws), (2_503_608, 520));
    assert_eq!((r.maximum, r.at_limit, r.sum), (50, 128, 93_498_632));
    assert_eq!((r.white_edges, r.black_edges), (3_631_960, 16_057_904));
    assert!(r.by_rule.iter().all(|&n| n > 0));
    assert_eq!(r.by_rule.iter().sum::<usize>(), r.white_edges);
    assert_eq!(audit.line(r.longest).len(), usize::from(r.maximum));
}
