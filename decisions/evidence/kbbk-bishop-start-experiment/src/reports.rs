//! What the program prints besides the table.
use crate::board::*;
use crate::checker;
use crate::see::*;
use crate::start::*;
use kbbk::audit::Audit;
use kbbk::controller::{Rule as Draft, State, choices};
use kbbk::position::{NPOS, Position, Turn, bishop_attacks, bit, king_attacks};
use std::collections::{BTreeMap, HashMap};

fn square(s: u8) -> String {
    format!("{}{}", char::from(b'a' + s % 8), s / 8 + 1)
}

fn uci(p: Position, q: Position) -> String {
    let moved = [(p.wk, q.wk), (p.dark, q.dark), (p.light, q.light), (p.bk, q.bk)];
    let (a, b) = moved.into_iter().find(|(a, b)| a != b).unwrap();
    square(a) + &square(b)
}

/// Bishop moves in the long notation B b1-e4+.
fn show(m: &Move) -> String {
    let end = if m.after.mate() {
        "#"
    } else if m.after.check() {
        "+"
    } else {
        ""
    };
    format!("B{}-{}{end}", square(m.from), square(m.to))
}

/// The start again on all 64 squares of our king, with the project's own
/// backward search in place of the search in board.rs.
pub fn check(boards: &[Board], start: &Start) {
    const NONE: u8 = 200;
    let kings: Vec<usize> = (0..64).collect();
    let rows = parallel(&kings, |&k| {
        (k * NPOS / 64..(k + 1) * NPOS / 64)
            .map(|i| {
                let p = Position::from_index(i);
                if !p.valid(Turn::White) || checker::is_pair(p) {
                    return (0, NONE, p.valid(Turn::White) && !p.drawn());
                }
                let moves = choose(&p, &start.rules).map_or(vec![], |c| c.1);
                let count = if moves.is_empty() { NONE } else { moves.len() as u8 };
                let zero = choices(p, State::default()).first().is_some_and(|c| c.rule == Draft::Ba3);
                (moves.iter().fold(0, |a, m| a | bit(m.to)), count, !p.drawn() && !zero)
            })
            .collect::<Vec<(u64, u8, bool)>>()
    });
    let (mut permitted, mut counts, mut starts) = (vec![], vec![], vec![]);
    for (i, (p, n, s)) in rows.into_iter().flatten().enumerate() {
        permitted.push(p);
        counts.push(n);
        if s {
            starts.push(i);
        }
    }
    let count = |d: Vec<u32>| {
        let ok = starts.iter().map(|&i| d[i]).filter(|&d| d != u32::MAX);
        (ok.clone().count() as u64, ok.max().unwrap_or(0))
    };
    let (every, longest) = count(checker::search(true, Some(&permitted), Some(&counts)));
    let (strict, _) = count(checker::search(false, Some(&permitted), Some(&counts)));
    let (some, _) = count(checker::search(true, Some(&permitted), None));
    let (possible, _) = count(checker::search(true, None, None));
    println!("project's search on 64 king squares: {}", start.name);
    println!(
        "starts {}\tpossible {possible}\tevery {every}\twithout early mates {strict}\tsome {some}\tmost moves {longest}",
        starts.len()
    );
    let t = measure(boards, &start.rules);
    let same =
        (t.starts, t.possible, t.every, t.every_pair, t.some) == (starts.len() as u64, possible, every, strict, some);
    println!("{}", if same { "SAME AS THE TEN-SQUARE COUNT" } else { "DIFFERENT" });
    assert!(same);
}

/// The start again if the player only knows the far pair and plays on when the
/// near pair stands.
pub fn far(boards: &[Board], start: &Start) {
    let rows = parallel(boards, |b| {
        let is_far = |p: &Position| {
            let total = |d: u8, l: u8| by_eye(d, p.bk) + by_eye(l, p.bk);
            let other = Position { dark: 63 - p.dark, light: 63 - p.light, ..*p };
            !checker::is_pair(other) || total(p.dark, p.light) > total(other.dark, other.light)
        };
        let goal: Vec<bool> = (0..SIZE).map(|i| b.goal[i] && is_far(&b.position(i))).collect();
        let (mask, _) = permitted_until(b, &goal, &start.rules);
        let every = b.every(&goal, &mask, true);
        let (possible, _) = b.solve(&goal, None, true);
        let mut n = [0u64; 4];
        for i in (0..SIZE).filter(|&i| b.start[i]) {
            n[0] += b.weight * u64::from(b.goal[i] && !goal[i]);
            n[1] += b.weight * u64::from(possible[i] != NEVER);
            n[2] += b.weight * u64::from(every[i] != NEVER);
            n[3] = n[3].max(if every[i] == NEVER { 0 } else { every[i] as u64 });
        }
        (zone(b.wk), n)
    });
    println!("{}: only the far pair counts", start.name);
    for (z, name) in ZONES.iter().enumerate() {
        let n = rows
            .iter()
            .filter(|r| r.0 == z)
            .fold([0u64; 4], |a, r| [a[0] + r.1[0], a[1] + r.1[1], a[2] + r.1[2], a[3].max(r.1[3])]);
        println!(
            "our king {name}\tstarts on a near pair {}\tpossible {}\talways succeeds {}\tmost moves {}",
            n[0], n[1], n[2], n[3]
        );
    }
}

/// A failing line: the positions with White to move, the bishop moves, and for
/// a circle the number of the position that comes back. A line into a drawn
/// position ends with that position.
struct Failure {
    kind: &'static str,
    path: Vec<usize>,
    moves: Vec<Move>,
    back: Option<usize>,
}

/// Follow permitted moves and failing replies until the position is drawn, a
/// position comes back, no rule applies, or bishops alone can no longer do it.
fn follow(b: &Board, mask: &[u32], every: &[u8], start: usize) -> Failure {
    let (mut path, mut moves) = (vec![start], vec![]);
    loop {
        let i = *path.last().unwrap();
        let options: Vec<Move> = b.steps(i, mask[i]).collect();
        if options.is_empty() {
            return Failure { kind: "no rule applies", path, moves, back: None };
        }
        let drawn = |&&r: &&u16| b.position(r as usize).drawn();
        if let Some((m, r)) = options.iter().find_map(|m| b.replies(m).iter().find(drawn).map(|&r| (*m, r as usize))) {
            moves.push(m);
            path.push(r);
            return Failure { kind: "the position is drawn", path, moves, back: None };
        }
        if let Some(m) = options.iter().find(|m| b.replies(m).iter().any(|&r| b.free[r as usize] == NEVER)) {
            moves.push(*m);
            return Failure { kind: "after this move bishops alone can no longer do it", path, moves, back: None };
        }
        let (m, r) = options
            .iter()
            .find_map(|m| b.replies(m).iter().find(|&&r| every[r as usize] == NEVER).map(|&r| (*m, r as usize)))
            .unwrap();
        moves.push(m);
        let back = path.iter().position(|&x| x == r);
        if back.is_some() {
            return Failure { kind: "goes round in a circle", path, moves, back };
        }
        path.push(r);
    }
}

impl Failure {
    /// The position the failure comes from, and the line from there: one round
    /// of the circle, or the move that spoils it.
    fn cause(&self, b: &Board) -> (usize, String) {
        let Some(k) = self.back else {
            let last =
                if self.moves.len() == self.path.len() { show(self.moves.last().unwrap()) } else { String::new() };
            return (*self.path.last().unwrap(), last);
        };
        let (circle, moves) = (&self.path[k..], &self.moves[k..]);
        let n = circle.len();
        let first = (0..n).min_by_key(|&j| circle[j]).unwrap();
        let step = |j: usize| format!("{} K{}", show(&moves[j % n]), square(b.position(circle[(j + 1) % n]).bk));
        (circle[first], (first..first + n).map(step).collect::<Vec<_>>().join(" "))
    }
}

/// The fewest bishop moves of a permitted line into a drawn position, or NEVER.
fn to_draw(b: &Board, mask: &[u32]) -> Vec<u8> {
    let mut left: Vec<u8> = (0..SIZE).map(|i| if b.white[i] && b.position(i).drawn() { 0 } else { NEVER }).collect();
    for round in 1.. {
        let more: Vec<usize> = (0..SIZE)
            .filter(|&i| b.white[i] && !b.goal[i] && left[i] == NEVER)
            .filter(|&i| b.steps(i, mask[i]).any(|m| b.replies(&m).iter().any(|&r| left[r as usize] != NEVER)))
            .collect();
        if more.is_empty() {
            break;
        }
        more.into_iter().for_each(|i| left[i] = round);
    }
    left
}

/// Starts that fail, by reason, and the most frequent causes.
pub fn failures(boards: &[Board], start: &Start, limit: usize) {
    let rows = parallel(boards, |b| {
        let (mask, _) = permitted(b, &start.rules);
        let every = b.every(&b.goal, &mask, true);
        let draw = to_draw(b, &mask);
        let lost: Vec<usize> = (0..SIZE).filter(|&i| b.start[i] && draw[i] != NEVER).collect();
        let nearest = lost.iter().min_by_key(|&&i| draw[i]);
        let nearest = nearest.map(|&i| (draw[i], b.position(i).fen(Turn::White)));
        let lost = (lost.len() as u64 * b.weight, nearest);
        let zero: Vec<usize> = (0..SIZE).filter(|&i| b.zero[i]).collect();
        let solved = zero.iter().filter(|&&i| every[i] != NEVER).count() as u64 * b.weight;
        let zero = (zero.len() as u64 * b.weight, solved);
        let mut groups: BTreeMap<(usize, &str), (u64, usize)> = BTreeMap::new();
        let mut roots: HashMap<(&str, usize), (u64, String)> = HashMap::new();
        for i in (0..SIZE).filter(|&i| b.start[i] && every[i] == NEVER) {
            let p = b.position(i);
            let where_king = zone(p.wk);
            if b.free[i] != NEVER {
                let failure = follow(b, &mask, &every, i);
                let (root, line) = failure.cause(b);
                groups.entry((where_king, "possible, but the start fails")).or_insert((0, i)).0 += b.weight;
                roots.entry((failure.kind, root)).or_insert((0, line)).0 += b.weight;
            } else {
                let behind = p.bishops() & bit(p.wk ^ 9) != 0 && matches!(p.wk, 9 | 14 | 49 | 54);
                let why = if where_king == 2 {
                    "impossible with bishops alone"
                } else if behind {
                    "impossible, a bishop shut in the corner behind our king"
                } else {
                    "impossible, other"
                };
                groups.entry((where_king, why)).or_insert((0, i)).0 += b.weight;
            }
        }
        (b.wk, groups, roots, lost, zero)
    });
    println!("failures of the start: {}", start.name);
    for (z, name) in ZONES.iter().enumerate() {
        let of_zone = || rows.iter().filter(|r| zone(r.0) == z);
        let n: u64 = of_zone().map(|r| r.3.0).sum();
        let nearest = of_zone().filter_map(|r| r.3.1.clone()).min();
        let nearest = nearest.map_or(String::new(), |(moves, fen)| format!("\tfewest bishop moves {moves}\t{fen}"));
        println!("{n}\tour king {name}\tstarts from which a permitted line can end in a drawn position{nearest}");
    }
    let (all, solved) = rows.iter().fold((0, 0), |a, r| (a.0 + r.4.0, a.1 + r.4.1));
    println!("{all}\tstarts of phase zero, not counted\tthe start always succeeds in {solved}");
    let mut groups: BTreeMap<(usize, &str), (u64, String)> = BTreeMap::new();
    let mut roots = vec![];
    for (b, (_, g, r, _, _)) in boards.iter().zip(rows) {
        for (k, (n, i)) in g {
            groups.entry(k).or_insert((0, b.position(i).fen(Turn::White))).0 += n;
        }
        for ((kind, root), (n, line)) in r {
            roots.push((n, kind, b.position(root).fen(Turn::White), line, b.wk));
        }
    }
    for ((z, why), (n, fen)) in &groups {
        println!("{n}\tour king {}\t{why}\t{fen}", ZONES[*z]);
    }
    roots.sort_by(|a, b| b.0.cmp(&a.0).then(a.2.cmp(&b.2)));
    println!("causes, with the number of starts whose first failing line leads there, and the line: {}", roots.len());
    for (z, name) in ZONES.iter().enumerate() {
        for (n, kind, fen, line, _) in roots.iter().filter(|r| zone(r.4) == z).take(limit) {
            println!("{n}\tour king {name}\t{kind}\t{fen}\t{line}");
        }
    }
}

/// The present phase one as written, king moves included: the most White moves
/// from a counted start to the pair or an earlier mate, every permitted choice
/// against every reply.
pub fn draft(boards: &[Board]) {
    fn moves(p: Position, known: &mut Vec<u8>) -> u8 {
        if checker::is_pair(p) {
            return 0;
        }
        if known[p.index()] == 0 {
            let all = choices(p, State::default());
            assert!(!all.is_empty());
            let next = all.iter().flat_map(|c| c.after.black_moves().collect::<Vec<Position>>());
            known[p.index()] = 1 + next.map(|r| moves(r, known)).max().unwrap_or(0);
        }
        known[p.index()]
    }
    let mut known = vec![0; NPOS];
    let (mut starts, mut top, mut total, mut fen) = (0u64, 0, 0u64, String::new());
    for p in (0..NPOS).map(Position::from_index).filter(|p| p.valid(Turn::White) && !p.drawn()) {
        let pair = checker::is_pair(p);
        if !pair && choices(p, State::default()).first().is_some_and(|c| c.rule == Draft::Ba3) {
            continue;
        }
        let n = moves(p, &mut known);
        starts += 1;
        total += u64::from(n);
        if n > top {
            (top, fen) = (n, p.fen(Turn::White));
        }
    }
    println!(
        "present phase one with its king moves\tstarts {starts}\talways succeeds {starts}\tmost White moves {top}\tmean {:.2}\t{fen}",
        total as f64 / starts as f64
    );
    let first = parallel(boards, |b| {
        let mut n: BTreeMap<&str, u64> = BTreeMap::new();
        for i in (0..SIZE).filter(|&i| b.start[i] && b.free[i] == NEVER) {
            *n.entry(choices(b.position(i), State::default())[0].rule.number()).or_default() += b.weight;
        }
        n
    });
    let mut rules: BTreeMap<&str, u64> = BTreeMap::new();
    for (rule, n) in first.into_iter().flatten() {
        *rules.entry(rule).or_default() += n;
    }
    let list: Vec<String> = rules.iter().map(|(rule, n)| format!("{rule}: {n}")).collect();
    println!(
        "starts impossible with bishops alone\t{}\tfirst rule of the present phase one there\t{}",
        rules.values().sum::<u64>(),
        list.join(", ")
    );
    // A control against the project's own audit: all winning starts, phase zero included.
    let games = parallel(boards, |b| {
        let (mut audit, mut games) = (Audit::default(), Games::default());
        for i in (0..SIZE).filter(|&i| b.start[i] || b.zero[i]) {
            games.add(b, i, audit.line(b.position(i)).len() as u16);
        }
        games
    });
    Games::sum(games.iter()).print("whole games of the present method, phase zero included");
}

/// Side experiment, another first target: the bishops side by side on a rank or
/// file, neither at its end, and Black shut in front of them, wherever that is.
/// They may stand on the edge, for example on c1 and d1.
/// Black's king walks over all squares that are on no bishop line; it must never
/// come next to a bishop. Our king neither blocks nor guards.
fn shut_in(p: &Position) -> Option<u32> {
    let (d, l) = (p.dark, p.light);
    let inner = |a: u8| (1..7).contains(&a);
    let side_by_side = d / 8 == l / 8 && (d % 8).abs_diff(l % 8) == 1 && inner(d % 8) && inner(l % 8)
        || d % 8 == l % 8 && (d / 8).abs_diff(l / 8) == 1 && inner(d / 8) && inner(l / 8);
    if !side_by_side {
        return None;
    }
    let closed = bishop_attacks(d, 0) | bishop_attacks(l, 0) | bit(d) | bit(l);
    let mut room = bit(p.bk) & !closed;
    loop {
        let more = squares(room).fold(room, |a, s| a | king_attacks(s)) & !closed;
        if more == room {
            break;
        }
        room = more;
    }
    let touches = (king_attacks(d) | king_attacks(l)) & room != 0;
    (room != 0 && !touches).then(|| room.count_ones())
}

pub fn cage(boards: &[Board], starts: &[Start]) {
    println!("side experiment, another first target: Black shut in front of two bishops side by side");
    for most in [64, 20, 12] {
        let goals: Vec<Vec<bool>> = parallel(boards, |b| {
            (0..SIZE)
                .map(|i| b.white[i] && !b.position(i).drawn() && shut_in(&b.position(i)).is_some_and(|n| n <= most))
                .collect()
        });
        let pairs: Vec<(&Board, &Vec<bool>)> = boards.iter().zip(&goals).collect();
        cage_row(&format!("at most {most} squares, best bishop play"), &pairs, |b, goal| b.solve(goal, None, true).0);
        for s in starts.iter().filter(|s| s.name.starts_with("corner")) {
            cage_row(&format!("at most {most} squares, the start {}", s.name), &pairs, |b, goal| {
                b.every(goal, &permitted_until(b, goal, &s.rules).0, true)
            });
        }
    }
}

fn cage_row(name: &str, boards: &[(&Board, &Vec<bool>)], left: impl Fn(&Board, &Vec<bool>) -> Vec<u8> + Sync) {
    let rows = parallel(boards, |(b, goal)| {
        let left = left(b, goal);
        let (mut n, mut top, mut total) = ([0u64; 3], 0, 0u64);
        for i in (0..SIZE).filter(|&i| b.start[i] && left[i] != NEVER) {
            n[zone(b.wk)] += b.weight;
            top = top.max(left[i]);
            total += b.weight * u64::from(left[i]);
        }
        (n, top, total)
    });
    let n = rows.iter().fold([0; 3], |a: [u64; 3], r| std::array::from_fn(|k| a[k] + r.0[k]));
    let sum: u64 = n.iter().sum();
    let top = rows.iter().map(|r| r.1).max().unwrap();
    let mean = rows.iter().map(|r| r.2).sum::<u64>() as f64 / sum as f64;
    println!(
        "{name}\tstarts {sum}\tour king {}: {}, {}: {}, {}: {}\tmost moves {top}\tmean {mean:.2}",
        ZONES[0], n[0], ZONES[1], n[1], ZONES[2], n[2]
    );
}

/// Facts about the board that do not depend on any start.
pub fn study(boards: &[Board]) {
    let rows = parallel(boards, |b| {
        let placed_goal: Vec<bool> = (0..SIZE)
            .map(|i| b.white[i] && !b.position(i).drawn() && (b.goal[i] || both_placed(&b.position(i))))
            .collect();
        let (home, _) = b.solve(&placed_goal, None, true);
        let (mut pair, mut both) = ([0u64; 16], [0u64; 16]);
        let (mut possible, mut reach, mut starts) = (0, 0, 0);
        for i in (0..SIZE).filter(|&i| b.start[i]) {
            starts += b.weight;
            if b.free[i] != NEVER {
                possible += b.weight;
                pair[b.free[i] as usize] += b.weight;
            }
            if home[i] != NEVER {
                reach += b.weight;
                both[home[i] as usize] += b.weight;
            }
        }
        (b.wk, starts, possible, reach, pair, both)
    });
    println!("our king\tstarts\tpair possible\tboth bishops in place possible");
    let (mut pair, mut both, mut total) = ([0u64; 16], [0u64; 16], [0u64; 3]);
    for (k, s, p, r, a, c) in rows {
        println!("{}\t{s}\t{p}\t{r}", square(k));
        for x in 0..16 {
            pair[x] += a[x];
            both[x] += c[x];
        }
        for (t, v) in total.iter_mut().zip([s, p, r]) {
            *t += v;
        }
    }
    println!("all\t{}\t{}\t{}", total[0], total[1], total[2]);
    println!("fewest bishop moves to the pair, 0 to 15\t{pair:?}");
    println!("fewest bishop moves to both in place, 0 to 15\t{both:?}");
    patterns(boards);
}

/// How often the simple moves are right, in starts bishops alone can solve.
fn patterns(boards: &[Board]) {
    let rows = parallel(boards, |b| {
        let mut n = [0u64; 8];
        for i in (0..SIZE).filter(|&i| b.start[i] && !b.goal[i] && b.free[i] != NEVER) {
            let p = b.position(i);
            let moves = safe(&p);
            let left = |m: &Move| b.free_black[m.after.index() & 0xffff];
            let best = |m: &&Move| left(m) != NEVER && left(m) + 1 == b.free[i];
            if both_placed(&p) {
                n[0] += b.weight;
                let centre: Vec<&Move> = moves.iter().filter(|m| on(CENTRE, m.to)).collect();
                if let Some(far) = centre.iter().map(|m| by_eye(m.to, p.bk)).max() {
                    let far: Vec<&Move> = centre.into_iter().filter(|m| by_eye(m.to, p.bk) == far).collect();
                    n[1] += b.weight;
                    n[2] += b.weight * u64::from(far.iter().all(best));
                }
            } else {
                n[3] += b.weight;
                let onto: Vec<&Move> = moves.iter().filter(|m| !placed(&p, m.from) && placed(&p, m.to)).collect();
                if !onto.is_empty() {
                    n[4] += b.weight;
                    n[5] += b.weight * u64::from(onto.iter().any(best));
                    n[6] += b.weight * u64::from(onto.iter().all(best));
                    n[7] += b.weight * u64::from(onto.iter().all(|m| left(m) != NEVER));
                }
            }
        }
        n
    });
    let n = rows.into_iter().fold([0u64; 8], |a, r| std::array::from_fn(|k| a[k] + r[k]));
    println!(
        "both in place, no pair yet: starts {}\ta safe central square {}\tthe farthest by eye is always a best move {}",
        n[0], n[1], n[2]
    );
    println!(
        "not both in place: starts {}\ta safe step into place {}\tone such step is a best move {}\tall are {}\tall keep the pair in reach {}",
        n[3], n[4], n[5], n[6], n[7]
    );
}

/// The two halves of a start: until both bishops are in place, and from there.
pub fn stages(boards: &[Board], start: &Start) {
    println!("stages of the start: {}", start.name);
    println!(
        "our king\tstarts\tboth in place forced\tmost moves\tstarts with both in place\tpair forced from there\tmost moves\tof these: a permitted move and a reply can leave a bishop out of place"
    );
    let rows = parallel(boards, |b| {
        let (mask, _) = permitted(b, &start.rules);
        let both = |i: usize| b.start[i] && !b.goal[i] && both_placed(&b.position(i));
        let halfway: Vec<bool> = (0..SIZE).map(|i| b.goal[i] || both(i)).collect();
        let first = b.every(&halfway, &mask, true);
        let second = b.every(&b.goal, &mask, true);
        let mut t = [0u64; 7];
        for i in 0..SIZE {
            if b.start[i] {
                t[0] += b.weight;
                if first[i] != NEVER {
                    t[1] += b.weight;
                    t[2] = t[2].max(u64::from(first[i]));
                }
            }
            if both(i) {
                t[3] += b.weight;
                if second[i] != NEVER {
                    t[4] += b.weight;
                    t[5] = t[5].max(u64::from(second[i]));
                }
                let left = |r: usize| !b.goal[r] && !both_placed(&b.position(r));
                t[6] +=
                    b.weight * u64::from(b.steps(i, mask[i]).any(|m| b.replies(&m).iter().any(|&r| left(r as usize))));
            }
        }
        (b.wk, t)
    });
    for (k, t) in rows {
        println!("{}\t{}", square(k), t.map(|n| n.to_string()).join("\t"));
    }
    println!("starts by the longest number of moves to the pair, from 0\t{:?}", measure(boards, &start.rules).route);
}

/// Longest number of White moves to mate from each position, the later phases
/// of the draft unchanged.
struct Whole<'a> {
    b: &'a Board,
    mask: Vec<u32>,
    audit: Audit,
    value: Vec<u16>,
}

impl Whole<'_> {
    fn moves(&mut self, i: usize) -> u16 {
        if self.value[i] == 0 {
            self.value[i] = if self.b.goal[i] {
                self.audit.line(self.b.position(i)).len() as u16
            } else {
                let next: Vec<usize> =
                    self.b.steps(i, self.mask[i]).flat_map(|m| self.b.replies(&m).to_vec()).map(usize::from).collect();
                1 + next.into_iter().map(|r| self.moves(r)).max().unwrap_or(0)
            };
        }
        self.value[i]
    }
}

/// Whole games with the start and with the present method, from the same starts:
/// those in which the start always succeeds.
pub fn whole(boards: &[Board], start: &Start) {
    let rows = parallel(boards, |b| {
        let (mask, _) = permitted(b, &start.rules);
        let every = b.every(&b.goal, &mask, true);
        let mut w = Whole { b, mask, audit: Audit::default(), value: vec![0; SIZE] };
        let (mut new, mut old) = (Games::default(), Games::default());
        for i in (0..SIZE).filter(|&i| b.start[i] && every[i] != NEVER) {
            new.add(b, i, w.moves(i));
            old.add(b, i, w.audit.line(b.position(i)).len() as u16);
        }
        (b.wk, new, old)
    });
    println!("whole games: {} with the draft's later phases unchanged", start.name);
    for (k, new, _) in &rows {
        println!("{}\tstarts {}\tlongest {}\t{}", square(*k), new.starts, new.top, new.fen);
    }
    Games::sum(rows.iter().map(|r| &r.1)).print("this start");
    Games::sum(rows.iter().map(|r| &r.2)).print("present method, same starts");
}

/// The longest games from a set of starts.
#[derive(Default)]
struct Games {
    starts: u64,
    total: u64,
    top: u16,
    fen: String,
}

impl Games {
    fn add(&mut self, b: &Board, i: usize, moves: u16) {
        self.starts += b.weight;
        self.total += b.weight * u64::from(moves);
        if moves > self.top {
            (self.top, self.fen) = (moves, b.position(i).fen(Turn::White));
        }
    }
    fn sum<'a>(rows: impl Iterator<Item = &'a Games>) -> Games {
        rows.fold(Games::default(), |a, r| {
            let fen = if r.top > a.top { r.fen.clone() } else { a.fen };
            Games { starts: a.starts + r.starts, total: a.total + r.total, top: a.top.max(r.top), fen }
        })
    }
    fn print(&self, name: &str) {
        let mean = self.total as f64 / self.starts as f64;
        println!(
            "{name}\tstarts {}\tlongest game {}\tsum of the longest games {}\tmean {mean:.3}\t{}",
            self.starts, self.top, self.total, self.fen
        );
    }
}

/// One longest game from a position, as moves and rules for pgn.py. If the
/// start can fail there, the first failing line instead, and why it fails.
pub fn game(start: &Start, fen: &str) {
    let (p, turn) = Position::parse(fen).expect("a FEN");
    assert_eq!(turn, Turn::White);
    let b = Board::new(p.wk, 1);
    let (mask, used) = permitted(&b, &start.rules);
    let every = b.every(&b.goal, &mask, true);
    let mut i = p.index() & 0xffff;
    let white = |i: usize, m: &Move| {
        let k = used[i] as usize;
        let name = start.rules[k].text.split('.').next().unwrap();
        let line = ["anywhere", "to a diagonal beside it", "to its long diagonal"][line(m.to) as usize];
        let more = if start.name == "corner" && k == 0 { format!(", {line}") } else { String::new() };
        println!("{}\tStart {} {name}{more}", uci(b.position(i), m.after), k + 1);
    };
    println!("# {fen}");
    if every[i] == NEVER {
        assert!(b.free[i] != NEVER, "bishops alone cannot do it from here");
        let f = follow(&b, &mask, &every, i);
        for (n, m) in f.moves.iter().enumerate() {
            white(f.path[n], m);
            let next = if n + 1 < f.path.len() { Some(n + 1) } else { f.back };
            if let Some(j) = next {
                println!("{}\t", uci(m.after, b.position(f.path[j])));
            }
        }
        match f.back {
            Some(0) => println!("! The starting position is back"),
            Some(k) => println!("! The position after Black's move {k} is back"),
            None => println!("! {}", f.kind),
        }
        return;
    }
    let mut w = Whole { b: &b, mask, audit: Audit::default(), value: vec![0; SIZE] };
    while !b.goal[i] {
        let left = w.moves(i);
        let moves: Vec<Move> = b.steps(i, w.mask[i]).collect();
        if let Some(m) = moves.iter().find(|m| left == 1 && m.after.mate()) {
            return white(i, m);
        }
        let mut found = None;
        for m in &moves {
            for &r in b.replies(m) {
                if found.is_none() && w.moves(r as usize) + 1 == left {
                    found = Some((m, r as usize));
                }
            }
        }
        let (m, r) = found.unwrap();
        white(i, m);
        println!("{}\t", uci(m.after, b.position(r)));
        i = r;
    }
    let mut p = b.position(i);
    for (c, reply) in w.audit.line(p) {
        let (n, name) = c.label();
        println!("{}\t{n} {name}", uci(p, c.after));
        if let Some(r) = reply {
            println!("{}\t", uci(c.after, r));
            p = r;
        }
    }
}

/// The rule and the permitted moves in one position.
pub fn moves(start: &Start, fen: &str) {
    let (p, _) = Position::parse(fen).expect("a FEN");
    if checker::is_pair(p) {
        return println!("{fen}\tthe pair stands");
    }
    match choose(&p, &start.rules) {
        Some((k, m)) => println!("{fen}\trule {}\t{}", k + 1, m.iter().map(show).collect::<Vec<_>>().join(" ")),
        None => println!("{fen}\tno rule applies"),
    }
}
