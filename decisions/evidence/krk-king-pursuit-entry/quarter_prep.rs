use std::collections::HashMap;

#[path = "../../../src/krk/quarter.rs"]
#[allow(dead_code)]
mod quarter;

#[derive(Clone, Copy, Debug, Hash, Eq, PartialEq)]
enum Phase {
    Prepare(quarter::Play),
    Enter(usize),
    Push(usize),
}
type State = (usize, Phase);
const FAIL: u16 = u16::MAX;

// Restricted mating rule for the pushing edge. Our king must cover all
// inward exits; the rook arrives on the edge from the side.
fn edge_mates(king: u8, rook: u8, black: u8, moves: &[Move]) -> Vec<&Move> {
    if y(black) != 7
        || y(king) != 5
        || y(rook) == 7
        || !(0..8)
            .filter(|&file| (file - x(black)).abs() <= 1)
            .all(|file| (file - x(king)).abs() <= 1)
    {
        return Vec::new();
    }
    moves
        .iter()
        .filter(|m| m.king == king && y(m.rook) == 7)
        .inspect(|m| assert!(m.mate()))
        .collect()
}

fn push_choices<'a>(k: u8, r: u8, b: u8, moves: &'a [Move], all: &[Vec<Move>]) -> Vec<&'a Move> {
    let finish = edge_mates(k, r, b, moves);
    if !finish.is_empty() {
        return finish;
    }
    if b == 63 {
        if let Some(m) = moves.iter().find(|m| m.king == 46 && m.rook == r) {
            return vec![m];
        }
    }
    if let Some(t) = opposition(b) {
        if y(t) > y(k) || (y(t) == y(k) && x(t) > x(k)) {
            if let Some(m) = moves.iter().find(|m| m.king == t && m.rook == r) {
                return vec![m];
            }
        }
    }
    if y(b) == 7 {
        let choices: Vec<_> = moves
            .iter()
            .filter(|m| {
                m.king == k
                    && !m.mate()
                    && m.replies.iter().all(|&j| {
                        let (wk, wr, bk) = squares(j as usize);
                        !edge_mates(wk, wr, bk, &all[j as usize]).is_empty()
                    })
            })
            .collect();
        if !choices.is_empty() {
            return choices;
        }
    }
    if let Some(m) = moves
        .iter()
        .filter(|m| m.king == k && y(m.rook) == y(r) && x(m.rook) > x(r) && m.keeps_rectangle(b))
        .max_by_key(|m| x(m.rook))
    {
        return vec![m];
    }
    let wait = if y(r) == 0 { r + 8 } else { r - 8 };
    moves
        .iter()
        .filter(|m| m.king == k && m.rook == wait)
        .collect()
}

fn orientations(king: u8, rook: u8, black: u8) -> Vec<usize> {
    let mut directions: Vec<_> = (0..8)
        .filter(|&d| inside(corner_frame(d, black), corner_frame(d, rook)))
        .collect();
    directions.sort_by_key(|&d| {
        let k = corner_frame(d, king);
        let b = corner_frame(d, black);
        let t = opposition(b).map_or((8, 8), |t| dist(k, t));
        (7 - y(b), t)
    });
    directions
}

fn in_cage(k: u8, r: u8) -> bool {
    x(k) >= x(r) && y(k) >= y(r)
}
fn launch(k: u8, r: u8, b: u8, variant: u8) -> bool {
    match variant {
        0 => formation(k, r, b),
        1 | 3 => inside(b, r) && x(k) > x(r) && y(k) >= y(r) && y(k) <= y(b) - 2,
        6.. => {
            reliable_formation(k, r, b)
                || (inside(b, r)
                    && x(k) > x(r)
                    && y(k) >= y(r)
                    && (3..7).contains(&y(b))
                    && (2..=3).contains(&(y(b) - y(k)))
                    && (x(k) - x(b)).abs() <= 1)
        }
        4..=5 => reliable_formation(k, r, b),
        _ => inside(b, r) && in_cage(k, r),
    }
}
fn shrink<'a>(k: u8, r: u8, b: u8, moves: &'a [Move]) -> Vec<&'a Move> {
    let candidates: Vec<_> = moves
        .iter()
        .filter(|m| {
            m.king == k
                && m.rook != r
                && x(m.rook) >= x(r)
                && y(m.rook) >= y(r)
                && board::adjacent(k, m.rook)
                && m.keeps_rectangle(b)
        })
        .collect();
    let smallest = candidates
        .iter()
        .map(|m| (7 - x(m.rook)) * (7 - y(m.rook)))
        .min();
    candidates
        .into_iter()
        .filter(|m| Some((7 - x(m.rook)) * (7 - y(m.rook))) == smallest)
        .collect()
}

fn reliable_formation(king: u8, rook: u8, black: u8) -> bool {
    formation(king, rook, black)
        && y(black) >= 3
        && !(y(black) == 7 && y(king) == y(rook) && x(black) == x(rook) + 1)
}
struct Study {
    variant: u8,
    legal: Vec<Vec<Move>>,
    values: HashMap<State, Option<u16>>,
    first_failure: Option<State>,
}

impl Study {
    fn edge(&mut self, i: usize, phase: Phase) -> u16 {
        if i == MATE as usize {
            return 0;
        }
        if let Some(score) = self.values.get(&(i, phase)) {
            return score.unwrap_or(FAIL);
        }
        self.values.insert((i, phase), None);
        let successors = self.choices(i, phase);
        let mut score = if successors.is_empty() { FAIL } else { 0 };
        if successors.is_empty() {
            self.first_failure.get_or_insert((i, phase));
        }
        for (child, phase) in successors {
            let value = self.edge(child, phase);
            score = score.max(value.saturating_add(1));
        }
        self.values.insert((i, phase), Some(score));
        score
    }

    fn handoff(
        &self,
        i: usize,
        phase: Phase,
        cache: &mut HashMap<State, (bool, bool)>,
    ) -> (bool, bool) {
        if i == MATE as usize {
            return (false, false);
        }
        if let Phase::Push(_) = phase {
            return (true, true);
        }
        if let Some(&result) = cache.get(&(i, phase)) {
            return result;
        }
        assert_ne!(self.values[&(i, phase)], Some(FAIL));
        let next = self.choices(i, phase);
        let mut possible = false;
        let mut forced = !next.is_empty();
        for (child, child_phase) in next {
            let (may, must) = self.handoff(child, child_phase, cache);
            possible |= may;
            forced &= must;
        }
        cache.insert((i, phase), (possible, forced));
        (possible, forced)
    }
    // Diagnostic only. Group the replies by the resulting White placement
    // and phase, which identify the White move from a given position.
    fn can_force_handoff(&self, i: usize, phase: Phase, cache: &mut HashMap<State, bool>) -> bool {
        if i == MATE as usize {
            return false;
        }
        if let Phase::Push(_) = phase {
            return true;
        }
        if let Some(&result) = cache.get(&(i, phase)) {
            return result;
        }
        assert_ne!(self.values[&(i, phase)], Some(FAIL));
        let mut by_move: HashMap<_, bool> = HashMap::new();
        for (child, p) in self.choices(i, phase) {
            let (k, r, _) = squares(child);
            let yes = self.can_force_handoff(child, p, cache);
            *by_move.entry((p, k, r)).or_insert(true) &= yes;
        }
        let result = by_move.values().any(|&yes| yes);
        cache.insert((i, phase), result);
        result
    }

    fn choices(&self, i: usize, phase: Phase) -> Vec<State> {
        let (king, rook, black) = squares(i);
        match phase {
            Phase::Prepare(mut prep) => {
                if prep == quarter::Play::ordinary() {
                    let dirs = orientations(king, rook, black);
                    for d in dirs {
                        let j = oriented(i, d);
                        let (k, r, b) = squares(j);
                        if launch(k, r, b, self.variant) {
                            return self.choices(j, Phase::Push(d));
                        }
                    }
                }
                let (rule, selected) = prep.rule_moves(king, rook, black);
                if self.variant >= 5
                    && prep == quarter::Play::ordinary()
                    && board::adjacent(king, rook)
                    && quarter::cage_size(king, rook, black).is_some()
                    && !matches!(
                        rule,
                        Some(quarter::Rule::R1 | quarter::Rule::B1 | quarter::Rule::C1)
                    )
                {
                    if self.variant >= 8 {
                        // Move inside only when Black cannot prevent the
                        // recognizable formation on the next White turn.
                        for d in orientations(king, rook, black) {
                            let j = oriented(i, d);
                            let (k, r, b) = squares(j);
                            let bridge: Vec<_> = self.legal[j]
                                .iter()
                                .filter(|m| {
                                    m.king != k
                                        && m.rook == r
                                        && in_cage(m.king, r)
                                        && m.keeps_rectangle(b)
                                        && m.replies.iter().all(|&reply| {
                                            let (a, z, c) = squares(reply as usize);
                                            launch(a, z, c, self.variant)
                                        })
                                })
                                .collect();
                            if !bridge.is_empty() {
                                return bridge
                                    .iter()
                                    .flat_map(|m| {
                                        m.replies.iter().map(|&j| (j as usize, Phase::Push(d)))
                                    })
                                    .collect();
                            }
                        }
                    }
                    for d in orientations(king, rook, black) {
                        let (k, r, b) = squares(oriented(i, d));
                        let Some(t) = opposition(b) else {
                            continue;
                        };
                        if let Some(m) = self.legal[oriented(i, d)]
                            .iter()
                            .find(|m| m.king == t && t != k && m.rook == r)
                        {
                            if reliable_formation(m.king, r, b) && y(b) != 7 && m.keeps_rectangle(b)
                            {
                                return m
                                    .replies
                                    .iter()
                                    .map(|&j| (j as usize, Phase::Push(d)))
                                    .collect();
                            }
                        }
                    }
                }
                if (2..4).contains(&self.variant) && matches!(rule, Some(quarter::Rule::R2)) {
                    let mut children = Vec::new();
                    for (next_king, next_rook) in &selected {
                        let Some(m) = self.legal[i]
                            .iter()
                            .find(|m| (m.king, m.rook) == (*next_king, *next_rook))
                        else {
                            return Vec::new();
                        };
                        let d = orientations(king, rook, black)
                            .into_iter()
                            .find(|&d| {
                                let (k, r, _) =
                                    squares(oriented(index(*next_king, *next_rook, black), d));
                                // Stepping through one rook boundary chooses the perpendicular push.
                                if self.variant == 3 {
                                    x(k) > x(r) && y(k) == y(r)
                                } else {
                                    x(k) == x(r) && y(k) > y(r)
                                }
                            })
                            .unwrap();
                        children.extend(
                            m.replies
                                .iter()
                                .map(|&j| (oriented(j as usize, d), Phase::Enter(d))),
                        );
                    }
                    return children;
                }
                if self.variant < 2
                    && !prep.quick_active()
                    && !matches!(
                        rule,
                        Some(
                            quarter::Rule::C1
                                | quarter::Rule::C2
                                | quarter::Rule::C3
                                | quarter::Rule::C4
                                | quarter::Rule::B1
                                | quarter::Rule::B2
                                | quarter::Rule::B4
                                | quarter::Rule::R1
                                | quarter::Rule::R2
                                | quarter::Rule::R2Rook
                                | quarter::Rule::R3
                                | quarter::Rule::R4
                        )
                    )
                {
                    return Vec::new();
                }
                let mut selected = selected;
                if self.variant >= 7 && prep == quarter::Play::ordinary() {
                    // Among the quarter-board moves, prefer one that leaves
                    // a recognizable launch after every legal Black reply.
                    let eligible: Vec<_> = selected
                        .iter()
                        .copied()
                        .filter(|&pair| {
                            self.legal[i].iter().any(|m| {
                                (m.king, m.rook) == pair
                                    && !m.mate()
                                    && m.replies.iter().all(|&j| {
                                        let (k, r, b) = squares(j as usize);
                                        orientations(k, r, b).into_iter().any(|d| {
                                            let (a, z, c) = squares(oriented(j as usize, d));
                                            launch(a, z, c, self.variant)
                                        })
                                    })
                            })
                        })
                        .collect();
                    if !eligible.is_empty() {
                        selected = eligible;
                    }
                }
                let mut children = Vec::new();
                for mov in selected {
                    let Some(m) = self.legal[i].iter().find(|m| (m.king, m.rook) == mov) else {
                        return Vec::new();
                    };
                    children.extend(
                        m.replies
                            .iter()
                            .map(|&j| (j as usize, Phase::Prepare(prep))),
                    );
                }
                children
            }
            Phase::Enter(d) => {
                let moves = &self.legal[i];
                if launch(king, rook, black, self.variant) {
                    return self.choices(i, Phase::Push(d));
                }
                let mut chosen = shrink(king, rook, black, moves);
                if chosen.is_empty() {
                    if let Some(t) = opposition(black) {
                        chosen = moves
                            .iter()
                            .filter(|m| {
                                m.rook == rook
                                    && m.keeps_rectangle(black)
                                    && in_cage(m.king, rook)
                                    && dist(m.king, t) < dist(king, t)
                            })
                            .collect();
                        let nearest = chosen.iter().map(|m| dist(m.king, t)).min();
                        chosen.retain(|m| Some(dist(m.king, t)) == nearest);
                    }
                }
                chosen
                    .iter()
                    .flat_map(|m| m.replies.iter().map(|&j| (j as usize, phase)))
                    .collect()
            }
            Phase::Push(_) => push_choices(king, rook, black, &self.legal[i], &self.legal)
                .iter()
                .flat_map(|m| m.replies.iter().map(|&j| (j as usize, phase)))
                .collect(),
        }
    }
}

fn test_quarter_preparation() {
    let roots: Vec<_> = (0..NPOS)
        .filter(|&i| {
            let (k, r, b) = squares(i);
            legal_wtm(k, r, b)
        })
        .collect();
    assert_eq!(roots.len(), 175168);
    let mut graph: Vec<Vec<Move>> = (0..NPOS).map(|_| Vec::new()).collect();
    for &i in &roots {
        let (k, r, b) = squares(i);
        graph[i] = options(k, r, b);
    }
    let mut study = Study {
        variant: 0,
        legal: graph,
        values: HashMap::new(),
        first_failure: None,
    };
    let mut buckets = std::collections::BTreeMap::new();
    let mut failure = None;
    for &i in &roots {
        let (k, r, b) = squares(i);
        if formation(k, r, b) {
            let v = study.edge(i, Phase::Push(0));
            let key = (y(b), y(k) - y(r), x(b) - x(r));
            let count = buckets.entry(key).or_insert([0u32; 2]);
            count[usize::from(v == FAIL)] += 1;
            if v == FAIL {
                failure.get_or_insert(i);
            }
        }
    }
    for (g, c) in &buckets {
        if c[1] > 0 {
            println!(
                "formation group (black rank, king ahead of rook, black right of rook) {g:?}: {c:?} finite/failed"
            );
        }
    }
    println!(
        "total formation groups {}, first active failure {:?}",
        buckets.len(),
        failure.map(|i| {
            let (k, r, b) = squares(i);
            fen(k, r, b, true)
        })
    );
    let mut entry_shapes = std::collections::BTreeMap::new();
    let mut answers = Vec::new();
    for &i in &roots {
        let (k, r, b) = squares(i);
        if !inside(b, r) || x(k) <= x(r) || y(k) < y(r) || y(b) < 3 || y(b) == 7 || y(b) - y(k) < 2
        {
            continue;
        }
        let val = study.edge(i, Phase::Push(0));
        black_moves(k, r, b, &mut answers);
        let black_safe = !answers.is_empty()
            && answers
                .iter()
                .all(|&(b, takes)| !takes && study.edge(index(k, r, b), Phase::Push(0)) != FAIL);
        let key = ((x(b) - x(k)).abs(), y(b) - y(k), board::adjacent(k, r));
        let data = entry_shapes.entry(key).or_insert([0u32; 3]);
        data[0] += 1;
        data[1] += u32::from(val == FAIL);
        data[2] += u32::from(!black_safe);
    }
    for (shape, stats) in &entry_shapes {
        if shape.0 < 4 && shape.1 < 5 {
            println!(
                "active entrance dx, dy, rook guarded {shape:?}: {stats:?} placements, WTM and BTM failures"
            );
        }
    }
    let mut bt_groups = std::collections::BTreeMap::new();
    let mut bad_accepted = 0;
    let mut replies = Vec::new();
    for i in 0..NPOS {
        let (k, r, b) = squares(i);
        if !formation(k, r, b) || !core::legal_btm(k, r, b) || rook_hits(r, b, k) {
            continue;
        }
        black_moves(k, r, b, &mut replies);
        let safe = !replies.is_empty()
            && replies
                .iter()
                .all(|&(b, takes)| !takes && study.edge(index(k, r, b), Phase::Push(0)) != FAIL);
        if !safe {
            let key = (y(b), y(k) - y(r), x(b) - x(r));
            *bt_groups.entry(key).or_insert(0) += 1;
            if reliable_formation(k, r, b) {
                if bad_accepted < 3 {
                    println!("BTM failure under accepted shape: {}", fen(k, r, b, false));
                }
                bad_accepted += 1;
            }
        }
    }
    println!("BTM failures by shape {bt_groups:?}; under accepted shape {bad_accepted}");
    for variant in 0..9 {
        study.variant = variant;
        study.values.clear();
        study.first_failure = None;
        let mut good = 0;
        let mut total = 0u64;
        let mut worst = 0;
        let mut example = None;
        for &i in &roots {
            let score = study.edge(i, Phase::Prepare(quarter::Play::ordinary()));
            if score == FAIL {
                example.get_or_insert(i);
            } else {
                good += 1;
                total += u64::from(score);
                worst = worst.max(score);
            }
        }
        if variant >= 4 {
            let mut cache = HashMap::new();
            let mut possible = 0;
            let mut forced = 0;
            for &i in &roots {
                let start = Phase::Prepare(quarter::Play::ordinary());
                if study.values[&(i, start)] == Some(FAIL) {
                    continue;
                }
                let (may, must) = study.handoff(i, start, &mut cache);
                possible += usize::from(may);
                forced += usize::from(must);
            }
            let mut best_cache = HashMap::new();
            let best_possible = roots
                .iter()
                .filter(|&&i| {
                    let start = Phase::Prepare(quarter::Play::ordinary());
                    study.values[&(i, start)] != Some(FAIL)
                        && study.can_force_handoff(i, start, &mut best_cache)
                })
                .count();
            println!(
                "variant {variant}: handoff enforceable with best permitted White choices from {best_possible} starts"
            );
            let study_position = index(25, 1, 35);
            let start = Phase::Prepare(quarter::Play::ordinary());
            let handoff = if study.values[&(study_position, start)] == Some(FAIL) {
                None
            } else {
                Some(study.handoff(study_position, start, &mut cache))
            };
            println!(
                "variant {variant}: push possible {possible}, forced {forced}; mean {:.6}; study {:?}, handoff {handoff:?}",
                total as f64 / good as f64,
                study.values[&(study_position, start)]
            );
        }
        let display = |i| {
            let (k, r, b) = squares(i);
            fen(k, r, b, true)
        };
        println!(
            "variant {variant}: covered {good}/{}; max {worst} on covered starts; first failing start {}; first missing move {:?}",
            roots.len(),
            example.map(display).unwrap_or_default(),
            study.first_failure.map(|(i, p)| (display(i), p))
        );
    }
}
