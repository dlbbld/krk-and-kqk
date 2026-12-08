use std::collections::VecDeque;

#[path = "../../../src/board.rs"]
#[allow(dead_code)]
mod board;
#[path = "../../../src/core.rs"]
#[allow(dead_code, unused_imports)]
mod core;
use core::{
    NPOS, black_moves, corner_frame, fen, file_of as x, legal_wtm, position_index as index,
    position_squares as squares, rank_of as y, rook_hits, square_at as square, white_moves,
};

const UNKNOWN: u16 = u16::MAX;
const MATE: u32 = NPOS as u32;
const NO_LINK: u32 = u32::MAX;

struct Move {
    king: u8,
    rook: u8,
    replies: Vec<u32>,
}
impl Move {
    fn mate(&self) -> bool {
        self.replies == [MATE]
    }

    fn keeps_rectangle(&self, black: u8) -> bool {
        inside(black, self.rook)
            && !self.mate()
            && self
                .replies
                .iter()
                .all(|&reply| inside(squares(reply as usize).2, self.rook))
    }
}

fn inside(black: u8, rook: u8) -> bool {
    x(black) > x(rook) && y(black) > y(rook)
}

fn opposition(black: u8) -> Option<u8> {
    (y(black) >= 2).then(|| square(x(black), y(black) - 2))
}

fn formation(king: u8, rook: u8, black: u8) -> bool {
    inside(black, rook) && opposition(black) == Some(king) && y(king) >= y(rook)
}

fn dist(a: u8, b: u8) -> (i32, i32) {
    let file = (x(a) - x(b)).abs();
    let rank = (y(a) - y(b)).abs();
    (file.max(rank), file + rank)
}

fn options(king: u8, rook: u8, black: u8) -> Vec<Move> {
    let mut white = Vec::new();
    let mut replies = Vec::new();
    white_moves(king, rook, black, &mut white);
    white
        .into_iter()
        .filter_map(|(king, rook)| {
            black_moves(king, rook, black, &mut replies);
            if replies.iter().any(|&(_, takes_rook)| takes_rook) {
                return None;
            }
            let children = if replies.is_empty() {
                if !rook_hits(rook, black, king) {
                    return None;
                }
                vec![MATE]
            } else {
                replies
                    .iter()
                    .map(|&(b, _)| index(king, rook, b) as u32)
                    .collect()
            };
            Some(Move {
                king,
                rook,
                replies: children,
            })
        })
        .collect()
}

fn mates_next(m: &Move, legal: &[Vec<Move>]) -> bool {
    !m.mate()
        && m.replies
            .iter()
            .all(|&r| legal[r as usize].iter().any(Move::mate))
}

fn active<'a>(
    king: u8,
    rook: u8,
    black: u8,
    moves: &'a [Move],
    legal: &[Vec<Move>],
) -> Vec<&'a Move> {
    let mates: Vec<_> = moves.iter().filter(|m| m.mate()).collect();
    if !mates.is_empty() {
        return mates;
    }
    if black == 63 {
        if let Some(m) = moves.iter().find(|m| m.king == 46 && m.rook == rook) {
            return vec![m];
        }
    }
    if let Some(target) = opposition(black) {
        if y(target) > y(king) || (y(target) == y(king) && x(target) > x(king)) {
            if let Some(m) = moves.iter().find(|m| m.king == target && m.rook == rook) {
                return vec![m];
            }
        }
    }
    if y(black) == 7 {
        let forcing: Vec<_> = moves
            .iter()
            .filter(|m| m.king == king && mates_next(m, legal))
            .collect();
        if !forcing.is_empty() {
            return forcing;
        }
    }
    if let Some(m) = moves
        .iter()
        .filter(|m| {
            m.king == king
                && y(m.rook) == y(rook)
                && x(m.rook) > x(rook)
                && m.keeps_rectangle(black)
        })
        .max_by_key(|m| x(m.rook))
    {
        return vec![m];
    }
    let wait = if y(rook) == 0 { rook + 8 } else { rook - 8 };
    moves
        .iter()
        .filter(|m| m.rook == wait && m.king == king)
        .collect()
}

// Each edge is a choice whose value is one plus the maximum of all its children.
#[derive(Clone, Copy)]
struct Edge {
    from: u32,
    remaining: u8,
}

struct Solver {
    incoming: Vec<u32>,
    links: Vec<(u32, u32)>,
    edges: Vec<Edge>,
}

impl Solver {
    fn new() -> Self {
        Self {
            incoming: vec![NO_LINK; NPOS + 1],
            links: Vec::new(),
            edges: Vec::new(),
        }
    }

    fn add(&mut self, from: usize, children: impl IntoIterator<Item = u32>) {
        let edge = self.edges.len() as u32;
        let mut remaining = 0;
        for child in children {
            let head = &mut self.incoming[child as usize];
            self.links.push((edge, *head));
            *head = self.links.len() as u32 - 1;
            remaining += 1;
        }
        if remaining != 0 {
            self.edges.push(Edge {
                from: from as u32,
                remaining,
            });
        }
    }

    fn solve(mut self, mut values: Vec<u16>) -> Vec<u16> {
        let max = *values.iter().filter(|&&v| v != UNKNOWN).max().unwrap();
        let mut levels = vec![VecDeque::new(); usize::from(max) + 1];
        for (state, &v) in values.iter().enumerate() {
            if v != UNKNOWN {
                levels[v as usize].push_back(state);
            }
        }
        // Scheduled base values can be improved by an earlier edge.
        for step in 0.. {
            if step == levels.len() {
                break;
            }
            while let Some(child) = levels[step].pop_front() {
                if values[child] as usize != step {
                    continue;
                }
                let mut link = self.incoming[child];
                while link != NO_LINK {
                    let (edge_index, next) = self.links[link as usize];
                    let edge = &mut self.edges[edge_index as usize];
                    edge.remaining -= 1;
                    if edge.remaining == 0 && usize::from(values[edge.from as usize]) > step + 1 {
                        values[edge.from as usize] = (step + 1) as u16;
                        if levels.len() <= step + 1 {
                            levels.push(VecDeque::new());
                        }
                        levels[step + 1].push_back(edge.from as usize);
                    }
                    link = next;
                }
            }
        }
        values
    }
}

fn empty_values() -> Vec<u16> {
    let mut v = vec![UNKNOWN; NPOS + 1];
    v[MATE as usize] = 0;
    v
}

fn oriented(i: usize, dir: usize) -> usize {
    let (k, r, b) = squares(i);
    index(
        corner_frame(dir, k),
        corner_frame(dir, r),
        corner_frame(dir, b),
    )
}

fn cost(m: &Move, values: &[u16]) -> u16 {
    m.replies
        .iter()
        .map(|&n| values[n as usize])
        .max()
        .unwrap()
        .saturating_add(1)
}

fn geometric(king: u8, rook: u8, black: u8, m: &Move) -> (u8, i32, (i32, i32)) {
    let goal = opposition(black);
    let target_dist = goal.map_or((8, 8), |s| dist(m.king, s));
    let room = (7 - x(m.rook)) * (7 - y(m.rook));
    if m.mate() {
        (0, 0, (0, 0))
    } else if m.keeps_rectangle(black) {
        let priority = if formation(m.king, m.rook, black) {
            1
        } else if m.king == king && dist(king, m.rook).0 == 1 {
            2
        } else if m.rook == rook {
            3
        } else {
            4
        };
        (priority, room, target_dist)
    } else {
        (5, 0, (dist(m.king, m.rook).0, dist(m.king, black).0))
    }
}

fn main() {
    if std::env::args().nth(1).as_deref() == Some("--quarter-prep") {
        return test_quarter_preparation();
    }
    let roots: Vec<_> = (0..NPOS)
        .filter(|&i| {
            let (k, r, b) = squares(i);
            legal_wtm(k, r, b)
        })
        .collect();
    assert_eq!(roots.len(), 175168);
    let mut legal: Vec<Vec<Move>> = (0..NPOS).map(|_| Vec::new()).collect();
    for &i in &roots {
        let (k, r, b) = squares(i);
        legal[i] = options(k, r, b);
    }
    let mut graph = Solver::new();
    for &i in &roots {
        let (k, r, b) = squares(i);
        graph.add(
            i,
            active(k, r, b, &legal[i], &legal)
                .iter()
                .flat_map(|m| m.replies.iter().copied()),
        );
    }
    let pushing = graph.solve(empty_values());
    let mut goals = empty_values();
    let mut interior_goals = empty_values();
    let mut starts = empty_values();
    for &i in &roots {
        let (k, r, b) = squares(i);
        if formation(k, r, b) && pushing[i] != UNKNOWN {
            starts[i] = 0;
            goals[i] = pushing[i];
            if y(b) <= 6 {
                interior_goals[i] = pushing[i];
            }
        }
    }
    println!(
        "starts={} formations={} finite-active={}",
        roots.len(),
        starts.iter().filter(|&&v| v == 0).count() - 1,
        pushing.iter().filter(|&&v| v != UNKNOWN).count() - 1
    );
    // Try to reach the formation even when a mate is available. If a separate
    // finish is necessary, measure that before choosing any practical rule.
    let mut graph = Solver::new();
    let mut greedy = Solver::new();
    for &i in &roots {
        if starts[i] == 0 {
            continue;
        }
        let (k, r, b) = squares(i);
        for m in legal[i].iter().filter(|m| !m.mate()) {
            graph.add(i, m.replies.iter().copied());
        }
        if let Some(best) = legal[i].iter().map(|m| geometric(k, r, b, m)).min() {
            greedy.add(
                i,
                legal[i]
                    .iter()
                    .filter(|m| geometric(k, r, b, m) == best)
                    .flat_map(|m| m.replies.iter().copied()),
            );
        }
    }
    let entry = graph.solve(starts.clone());
    let local = greedy.solve(starts);
    let no_entry = roots
        .iter()
        .filter(|&&i| (0..8).all(|d| entry[oriented(i, d)] == UNKNOWN))
        .count();
    let one_blocked = roots
        .iter()
        .filter(|&&i| (0..8).any(|d| entry[oriented(i, d)] == UNKNOWN))
        .count();
    let greedy_uncovered = roots
        .iter()
        .filter(|&&i| (0..8).all(|d| local[oriented(i, d)] == UNKNOWN))
        .count();
    println!(
        "formation without mating first: no orientation for {no_entry}, some orientation blocked for {one_blocked}"
    );
    println!("local entry rule (formation or early mate): no orientation for {greedy_uncovered}");
    if let Some(&i) = roots
        .iter()
        .find(|&&i| (0..8).all(|d| local[oriented(i, d)] == UNKNOWN))
    {
        let (k, r, b) = squares(i);
        println!("local rule counterexample: {}", fen(k, r, b, true));
    }

    let mut total = goals.clone();
    // Compute the best mate bound among the fastest routes to formation.
    // Entry ranks strictly decrease, so every equal choice is safe.
    let mut order = roots.clone();
    order.sort_unstable_by_key(|&i| entry[i]);
    for i in order {
        if entry[i] == 0 || entry[i] == UNKNOWN {
            continue;
        }
        total[i] = legal[i]
            .iter()
            .filter(|m| !m.mate() && cost(m, &entry) == entry[i])
            .map(|m| cost(m, &total))
            .min()
            .unwrap();
        assert_ne!(total[i], UNKNOWN);
    }
    // A second policy minimizes distance to mate, still requiring formation.
    // Independent forward Bellman checks also certify the values and all ties.
    let mut speed_graph = Solver::new();
    for &i in &roots {
        if goals[i] == UNKNOWN {
            for m in legal[i].iter().filter(|m| !m.mate()) {
                speed_graph.add(i, m.replies.iter().copied());
            }
        }
        let (k, r, b) = squares(i);
        if pushing[i] != UNKNOWN {
            assert_eq!(
                Some(pushing[i]),
                active(k, r, b, &legal[i], &legal)
                    .iter()
                    .map(|m| cost(m, &pushing))
                    .max()
            );
        }
        if entry[i] != 0 {
            assert_eq!(
                entry[i],
                legal[i]
                    .iter()
                    .filter(|m| !m.mate())
                    .map(|m| cost(m, &entry))
                    .min()
                    .unwrap_or(UNKNOWN)
            );
            assert_eq!(
                total[i],
                legal[i]
                    .iter()
                    .filter(|m| !m.mate() && cost(m, &entry) == entry[i])
                    .map(|m| cost(m, &total))
                    .min()
                    .unwrap()
            );
        }
    }
    let speed = speed_graph.solve(goals.clone());
    // Track the longest preparation among all tied fastest-mate moves.
    let mut speed_entry = vec![0u16; NPOS];
    let mut order = roots.clone();
    order.sort_unstable_by_key(|&i| speed[i]);
    for i in order {
        if goals[i] != UNKNOWN {
            assert_eq!(speed[i], goals[i]);
            continue;
        }
        assert_eq!(
            speed[i],
            legal[i]
                .iter()
                .filter(|m| !m.mate())
                .map(|m| cost(m, &speed))
                .min()
                .unwrap_or(UNKNOWN)
        );
        assert_ne!(speed[i], UNKNOWN);
        speed_entry[i] = 1 + legal[i]
            .iter()
            .filter(|m| !m.mate() && cost(m, &speed) == speed[i])
            .flat_map(|m| m.replies.iter().map(|&r| speed_entry[r as usize]))
            .max()
            .unwrap();
    }
    let mut interior_graph = Solver::new();
    for &i in &roots {
        if interior_goals[i] == UNKNOWN {
            for m in legal[i].iter().filter(|m| !m.mate()) {
                interior_graph.add(i, m.replies.iter().copied());
            }
        }
    }
    let interior = interior_graph.solve(interior_goals);
    let mut worst_interior = 0;
    let mut no_interior = 0;
    for &i in &roots {
        let best = (0..8).map(|d| interior[oriented(i, d)]).min().unwrap();
        if best == UNKNOWN {
            no_interior += 1;
        } else {
            worst_interior = worst_interior.max(best);
        }
    }
    println!(
        "requiring formation before the target edge: no orientation for {no_interior}, worst finite mate in {worst_interior}"
    );
    let near = |i: usize| {
        let (k, r, b) = squares(i);
        (7 - y(b), x(r) >= x(b), x(k) >= x(b))
    };
    let fastest = |i: usize| (entry[i], total[i]);
    for (name, simple, by_mate) in [
        ("fastest formation, nearest edge", true, false),
        ("fastest formation, compare directions", false, false),
        ("fastest mate through formation, nearest edge", true, true),
        (
            "fastest mate through formation, compare directions",
            false,
            true,
        ),
    ] {
        let mut worst = (0, 0, 0);
        let mut sum = 0u64;
        let mut max_entry = 0;
        let mut early = 0;
        let selection_key = |j| if by_mate { (speed[j], 0) } else { fastest(j) };
        for &i in &roots {
            if legal[i].iter().any(Move::mate) {
                early += 1;
                sum += 1;
                continue;
            }
            let mut frame_choices: Vec<_> = (0..8).map(|d| (d, oriented(i, d))).collect();
            if simple {
                let best = frame_choices.iter().map(|&(_, j)| near(j)).min().unwrap();
                frame_choices.retain(|&(_, j)| near(j) == best);
            } else {
                let best = frame_choices
                    .iter()
                    .map(|&(_, j)| selection_key(j))
                    .min()
                    .unwrap();
                frame_choices.retain(|&(_, j)| selection_key(j) == best);
            }
            let mut per_start = 0;
            for (d, j) in frame_choices {
                let (setup, limit) = if by_mate {
                    (speed_entry[j], speed[j])
                } else {
                    (entry[j], total[j])
                };
                assert_ne!(limit, UNKNOWN);
                max_entry = max_entry.max(setup);
                per_start = per_start.max(limit);
                if limit > worst.0 {
                    worst = (limit, i, d);
                }
            }
            sum += u64::from(per_start);
        }
        let (k, r, b) = squares(worst.1);
        println!(
            "{name}: mate instantly {early}, max entry {max_entry}, worst {} in frame {} at {}; mean {:.6}",
            worst.0,
            worst.2,
            fen(k, r, b, true),
            sum as f64 / roots.len() as f64
        );
    }
    let study = index(25, 1, 35);
    let args: Vec<_> = std::env::args().skip(1).collect();
    let inspect = if args.is_empty() {
        study
    } else {
        let (k, r, b) =
            core::parse_fen(&args.join(" ")).expect("supply a legal KRK White-to-move FEN");
        assert!(legal_wtm(k, r, b));
        index(k, r, b)
    };
    for d in 0..8 {
        let j = oriented(inspect, d);
        let (k, r, b) = squares(j);
        let moves = legal[j]
            .iter()
            .filter(|m| {
                if legal[j].iter().any(Move::mate) {
                    m.mate()
                } else {
                    entry[j] != 0
                        && entry[j] != UNKNOWN
                        && !m.mate()
                        && cost(m, &entry) == entry[j]
                        && cost(m, &total) == total[j]
                }
            })
            .map(|m| {
                let (src, dest) = if m.king != k {
                    (k, m.king)
                } else {
                    (r, m.rook)
                };
                format!(
                    "{}{}",
                    core::square_name(core::from_corner_frame(d, src)),
                    core::square_name(core::from_corner_frame(d, dest))
                )
            })
            .collect::<Vec<_>>();
        let speed_moves = if goals[j] != UNKNOWN && !legal[j].iter().any(Move::mate) {
            active(k, r, b, &legal[j], &legal)
        } else {
            legal[j]
                .iter()
                .filter(|m| {
                    if legal[j].iter().any(Move::mate) {
                        m.mate()
                    } else {
                        !m.mate() && cost(m, &speed) == speed[j]
                    }
                })
                .collect()
        };
        let speed_moves = speed_moves
            .iter()
            .map(|m| {
                let (src, dest) = if m.king != k {
                    (k, m.king)
                } else {
                    (r, m.rook)
                };
                format!(
                    "{}{}",
                    core::square_name(core::from_corner_frame(d, src)),
                    core::square_name(core::from_corner_frame(d, dest))
                )
            })
            .collect::<Vec<_>>();
        println!(
            "frame {d}: push towards rank 8 in {}; entry {}, total {}, fastest mate {}; fastest-entry moves [{}]; fastest-mate moves [{}]",
            fen(k, r, b, true),
            entry[j],
            total[j],
            speed[j],
            moves.join(" "),
            speed_moves.join(" ")
        );
    }
    let mut replies = Vec::new();
    black_moves(19, 18, 35, &mut replies);
    assert_eq!(
        replies
            .iter()
            .map(|&(b, _)| pushing[index(19, 18, b)])
            .max(),
        Some(21)
    );
}

include!("quarter_prep.rs");
