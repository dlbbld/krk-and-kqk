//! All-choice measurement and longest-line output for the current methods.
//! A graph node is a position together with the method's remembered game state.

use krk_and_kqk::board;
use krk_and_kqk::core;
use krk_and_kqk::kqk::{
    self, half as queen_half, half_check as queen_half_check,
    half_opposition as queen_half_opposition, knight_follow, knight_push, quarter as queen_quarter,
};
use krk_and_kqk::krk::half;
use krk_and_kqk::krk::quarter;
use krk_and_kqk::krk::quarter_edge_opposition;
use krk_and_kqk::krk::quarter_final_rank;
use krk_and_kqk::krk::quarter_fixed_play;
use krk_and_kqk::krk::quarter_half_finish;
use krk_and_kqk::krk::quarter_opposition_mate;
use krk_and_kqk::krk::quarter_rank_chase;
use std::collections::{HashMap, VecDeque};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Method {
    Half,
    HalfOptimized,
    HalfOneStrip,
    Quarter,
    QuarterFinalRank,
    QuarterRankChase,
    QuarterHalfFinish,
    QuarterFixedPlay,
    QuarterOppositionMate,
    QuarterEdgeOpposition,
    Queen,
    QueenPush,
    QueenHalf,
    QueenHalfCheck,
    QueenHalfOpposition,
    QueenQuarter,
}

impl Method {
    pub fn name(self) -> &'static str {
        match self {
            Self::Half => "KRK half-board",
            Self::HalfOptimized => "KRK half-board optional optimization",
            Self::HalfOneStrip => "KRK half-board mandatory one-strip switch",
            Self::Quarter => "KRK quarter-board",
            Self::QuarterFinalRank => "KRK quarter-board final-rank pattern EXPERIMENT",
            Self::QuarterRankChase => "KRK quarter-board last-rank chase EXPERIMENT",
            Self::QuarterHalfFinish => "KRK quarter-board with half-board finish EXPERIMENT",
            Self::QuarterFixedPlay => "KRK quarter-board with fixed rank or file play EXPERIMENT",
            Self::QuarterOppositionMate => {
                "KRK quarter-board with forced-opposition mate EXPERIMENT"
            }
            Self::QuarterEdgeOpposition => {
                "KRK quarter-board with edge-opposition finish EXPERIMENT"
            }
            Self::Queen => "KQK knight follow method",
            Self::QueenPush => "KQK knight push method",
            Self::QueenHalf => "KQK half-board",
            Self::QueenHalfCheck => "KQK half-board check push EXPERIMENT",
            Self::QueenHalfOpposition => "KQK half-board opposition EXPERIMENT",
            Self::QueenQuarter => "KQK quarter-board development draft",
        }
    }
    pub fn is_queen(self) -> bool {
        matches!(
            self,
            Self::Queen
                | Self::QueenPush
                | Self::QueenHalf
                | Self::QueenHalfCheck
                | Self::QueenHalfOpposition
                | Self::QueenQuarter
        )
    }
    pub fn legal(self, king: u8, piece: u8, black: u8) -> bool {
        match self {
            Self::QueenPush => knight_push::position::legal_wtm(king, piece, black),
            Self::Queen
            | Self::QueenHalf
            | Self::QueenHalfCheck
            | Self::QueenHalfOpposition
            | Self::QueenQuarter => kqk::position::legal_wtm(king, piece, black),
            _ => core::legal_wtm(king, piece, black),
        }
    }
    pub fn parse(self, fen: &str) -> Option<(u8, u8, u8)> {
        match self {
            Self::QueenPush => knight_push::position::parse_fen(fen),
            Self::Queen
            | Self::QueenHalf
            | Self::QueenHalfCheck
            | Self::QueenHalfOpposition
            | Self::QueenQuarter => kqk::position::parse_fen(fen),
            _ => core::parse_fen(fen),
        }
    }
    pub fn fen(self, king: u8, piece: u8, black: u8) -> String {
        board::fen_three(
            king,
            piece,
            if self.is_queen() { b'Q' } else { b'R' },
            black,
            true,
        )
    }
    fn white_moves(self, king: u8, piece: u8, black: u8) -> Vec<(u8, u8)> {
        let mut moves = Vec::new();
        match self {
            Self::QueenPush => knight_push::position::white_moves(king, piece, black, &mut moves),
            Self::Queen
            | Self::QueenHalf
            | Self::QueenHalfCheck
            | Self::QueenHalfOpposition
            | Self::QueenQuarter => kqk::position::white_moves(king, piece, black, &mut moves),
            _ => core::white_moves(king, piece, black, &mut moves),
        }
        moves
    }
    fn black_moves(self, king: u8, piece: u8, black: u8) -> Vec<(u8, bool)> {
        let mut moves = Vec::new();
        match self {
            Self::QueenPush => knight_push::position::black_moves(king, piece, black, &mut moves),
            Self::Queen
            | Self::QueenHalf
            | Self::QueenHalfCheck
            | Self::QueenHalfOpposition
            | Self::QueenQuarter => kqk::position::black_moves(king, piece, black, &mut moves),
            _ => core::black_moves(king, piece, black, &mut moves),
        }
        moves
    }
    fn check(self, king: u8, piece: u8, black: u8) -> bool {
        match self {
            Self::QueenPush => knight_push::position::queen_hits(piece, black, king),
            Self::Queen
            | Self::QueenHalf
            | Self::QueenHalfCheck
            | Self::QueenHalfOpposition
            | Self::QueenQuarter => kqk::position::queen_hits(piece, black, king),
            _ => core::rook_hits(piece, black, king),
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
enum Memory {
    Half(half::Play),
    Quarter(quarter::Play),
    QuarterFinalRank(quarter_final_rank::Play),
    QuarterRankChase(quarter_rank_chase::Play),
    QuarterHalfFinish(quarter_half_finish::Play),
    QuarterFixedPlay(quarter_fixed_play::Play),
    QuarterOppositionMate(quarter_opposition_mate::Play),
    QuarterEdgeOpposition(quarter_edge_opposition::Play),
    Queen(knight_follow::Play),
    QueenPush(knight_push::Play),
    QueenHalf(queen_half::Play),
    QueenHalfCheck(queen_half_check::Play),
    QueenHalfOpposition(queen_half_opposition::Play),
    QueenQuarter(queen_quarter::Play),
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
struct State {
    king: u8,
    piece: u8,
    black: u8,
    memory: Memory,
}

impl State {
    fn start(method: Method, king: u8, piece: u8, black: u8) -> Self {
        let memory = match method {
            Method::Half | Method::HalfOneStrip => {
                Memory::Half(half::Play::new(king, piece, black))
            }
            Method::HalfOptimized => Memory::Half(half::Play::optimized(king, piece, black)),
            Method::Quarter => Memory::Quarter(quarter::Play::new(king, piece, black)),
            Method::QuarterFinalRank => {
                Memory::QuarterFinalRank(quarter_final_rank::Play::new(king, piece, black))
            }
            Method::QuarterRankChase => {
                Memory::QuarterRankChase(quarter_rank_chase::Play::new(king, piece, black))
            }
            Method::QuarterHalfFinish => {
                Memory::QuarterHalfFinish(quarter_half_finish::Play::new(king, piece, black))
            }
            Method::QuarterFixedPlay => {
                Memory::QuarterFixedPlay(quarter_fixed_play::Play::new(king, piece, black))
            }
            Method::QuarterOppositionMate => Memory::QuarterOppositionMate(
                quarter_opposition_mate::Play::new(king, piece, black),
            ),
            Method::QuarterEdgeOpposition => Memory::QuarterEdgeOpposition(
                quarter_edge_opposition::Play::new(king, piece, black),
            ),
            Method::Queen => Memory::Queen(knight_follow::Play::new(king, piece, black)),
            Method::QueenPush => Memory::QueenPush(knight_push::Play::new(king, piece, black)),
            Method::QueenHalf => Memory::QueenHalf(queen_half::Play::new(king, piece, black)),
            Method::QueenHalfCheck => {
                Memory::QueenHalfCheck(queen_half_check::Play::new(king, piece, black))
            }
            Method::QueenHalfOpposition => {
                Memory::QueenHalfOpposition(queen_half_opposition::Play::new(king, piece, black))
            }
            Method::QueenQuarter => {
                Memory::QueenQuarter(queen_quarter::Play::new(king, piece, black))
            }
        };
        Self {
            king,
            piece,
            black,
            memory,
        }
    }
}

#[derive(Clone, Copy)]
struct Choice {
    movement: (u8, u8),
    memory: Memory,
    label: &'static str,
}

fn choices(method: Method, state: State) -> Vec<Choice> {
    match state.memory {
        Memory::Half(play) => (if method == Method::HalfOneStrip {
            krk_and_kqk::krk::half_one_strip::moves(play, state.king, state.piece, state.black)
        } else {
            play.moves(state.king, state.piece, state.black)
        })
        .into_iter()
        .map(|action| {
            let mut after = play;
            after.advance(action);
            Choice {
                movement: action.movement,
                memory: Memory::Half(after),
                label: action.rule.label(),
            }
        })
        .collect(),
        Memory::Quarter(mut play) => {
            let (rule, moves) = play.rule_moves(state.king, state.piece, state.black);
            let label = rule.map(|rule| rule.label()).unwrap_or("Quick mating task");
            moves
                .into_iter()
                .map(|movement| Choice {
                    movement,
                    memory: Memory::Quarter(play),
                    label,
                })
                .collect()
        }
        Memory::QuarterFinalRank(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QuarterFinalRank(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
        Memory::QuarterHalfFinish(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QuarterHalfFinish(after),
                    label: action.label,
                }
            })
            .collect(),
        Memory::QuarterFixedPlay(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QuarterFixedPlay(after),
                    label: action.label,
                }
            })
            .collect(),
        Memory::QuarterOppositionMate(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QuarterOppositionMate(after),
                    label: action.label,
                }
            })
            .collect(),
        Memory::QuarterRankChase(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QuarterRankChase(after),
                    label: action.label,
                }
            })
            .collect(),
        Memory::QuarterEdgeOpposition(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QuarterEdgeOpposition(after),
                    label: action.label,
                }
            })
            .collect(),
        Memory::Queen(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::Queen(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
        Memory::QueenPush(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QueenPush(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
        Memory::QueenHalf(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QueenHalf(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
        Memory::QueenHalfCheck(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QueenHalfCheck(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
        Memory::QueenHalfOpposition(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QueenHalfOpposition(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
        Memory::QueenQuarter(play) => play
            .moves(state.king, state.piece, state.black)
            .into_iter()
            .map(|action| {
                let mut after = play;
                after.advance(action);
                Choice {
                    movement: action.movement,
                    memory: Memory::QueenQuarter(after),
                    label: action.rule.label(),
                }
            })
            .collect(),
    }
}

#[derive(Clone, Copy)]
struct Edge {
    choice: Choice,
    reply: Option<u8>,
    target: Option<usize>,
}
struct Node {
    state: State,
    edges: Vec<Edge>,
    failed: bool,
}

pub struct Measurement {
    method: Method,
    nodes: Vec<Node>,
    indices: HashMap<State, usize>,
    roots: Vec<usize>,
    values: Vec<Option<usize>>,
}

impl Measurement {
    /// Build the reachable graph from every legal starting position, then solve
    /// the maximum over all instructed White choices and all legal Black replies.
    pub fn new(method: Method) -> Self {
        let mut graph = Self {
            method,
            nodes: Vec::new(),
            indices: HashMap::new(),
            roots: Vec::new(),
            values: Vec::new(),
        };
        for position in 0..board::NPOS {
            let (king, piece, black) = board::position_squares(position);
            if method.legal(king, piece, black) {
                let root = graph.intern(State::start(method, king, piece, black));
                graph.roots.push(root);
            }
        }
        let mut cursor = 0;
        while cursor < graph.nodes.len() {
            let state = graph.nodes[cursor].state;
            let allowed = choices(method, state);
            let legal = method.white_moves(state.king, state.piece, state.black);
            let mut failed = allowed.is_empty();
            let mut edges = Vec::new();
            for choice in allowed {
                let (king, piece) = choice.movement;
                if !legal.contains(&choice.movement) {
                    failed = true;
                    edges.push(Edge {
                        choice,
                        reply: None,
                        target: None,
                    });
                    continue;
                }
                let replies = method.black_moves(king, piece, state.black);
                if replies.is_empty() {
                    if method.check(king, piece, state.black) {
                        edges.push(Edge {
                            choice,
                            reply: None,
                            target: None,
                        });
                    } else {
                        failed = true;
                        edges.push(Edge {
                            choice,
                            reply: None,
                            target: None,
                        });
                    }
                    continue;
                }
                for (black, capture) in replies {
                    if capture {
                        failed = true;
                        edges.push(Edge {
                            choice,
                            reply: Some(black),
                            target: None,
                        });
                        continue;
                    }
                    let target = graph.intern(State {
                        king,
                        piece,
                        black,
                        memory: choice.memory,
                    });
                    edges.push(Edge {
                        choice,
                        reply: Some(black),
                        target: Some(target),
                    });
                }
            }
            graph.nodes[cursor].edges = edges;
            graph.nodes[cursor].failed = failed;
            cursor += 1;
        }
        graph.solve();
        graph
    }

    fn intern(&mut self, state: State) -> usize {
        if let Some(&index) = self.indices.get(&state) {
            return index;
        }
        let index = self.nodes.len();
        self.indices.insert(state, index);
        self.nodes.push(Node {
            state,
            edges: Vec::new(),
            failed: false,
        });
        index
    }

    fn solve(&mut self) {
        let count = self.nodes.len();
        self.values = vec![None; count];
        let mut parents = vec![Vec::new(); count];
        let mut remaining = vec![0; count];
        let mut longest_child = vec![0; count];
        let mut ready = VecDeque::new();
        for (parent, node) in self.nodes.iter().enumerate() {
            for edge in &node.edges {
                if let Some(child) = edge.target {
                    parents[child].push(parent);
                    remaining[parent] += 1;
                }
            }
            if !node.failed && remaining[parent] == 0 {
                self.values[parent] = Some(1);
                ready.push_back(parent);
            }
        }
        // A node is won only after EVERY successor is won. Cycles, captures,
        // stalemates and missing moves remain unresolved and count as failures.
        while let Some(child) = ready.pop_front() {
            let value = self.values[child].unwrap();
            for &parent in &parents[child] {
                remaining[parent] -= 1;
                longest_child[parent] = longest_child[parent].max(value);
                if remaining[parent] == 0 && !self.nodes[parent].failed {
                    self.values[parent] = Some(longest_child[parent] + 1);
                    ready.push_back(parent);
                }
            }
        }
    }

    pub fn report(&self) {
        let mut converted = 0;
        let mut sum = 0usize;
        let mut longest = 0;
        let mut worst = None;
        for &root in &self.roots {
            if let Some(value) = self.values[root] {
                converted += 1;
                sum += value;
                if value > longest {
                    longest = value;
                    worst = Some(root);
                }
            }
        }
        println!(
            "{}: {converted}/{} legal starting positions mate under every allowed choice and reply",
            self.method.name(),
            self.roots.len()
        );
        println!("reachable position-and-method states: {}", self.nodes.len());
        println!(
            "mean longest line over mating starts: {:.9} White moves",
            sum as f64 / converted.max(1) as f64
        );
        println!(
            "longest line: {longest} White moves; failing starts: {}",
            self.roots.len() - converted
        );
        if let Some(index) = worst {
            let state = self.nodes[index].state;
            println!(
                "longest start: {}",
                self.method.fen(state.king, state.piece, state.black)
            );
        }
    }

    #[allow(dead_code)] // Used by the experimental comparison executable.
    pub fn root_values(&self) -> Vec<(String, Option<usize>)> {
        self.roots
            .iter()
            .map(|&index| {
                let state = self.nodes[index].state;
                (
                    self.method.fen(state.king, state.piece, state.black),
                    self.values[index],
                )
            })
            .collect()
    }

    /// Complete graph for an independent legality and maximum-length check.
    /// Tabs separate fields; '-' denotes a terminal edge or an unresolved value.
    pub fn print_graph(&self) -> std::io::Result<()> {
        use std::io::{BufWriter, Write};
        let stdout = std::io::stdout();
        let mut output = BufWriter::new(stdout.lock());
        let roots: std::collections::HashSet<_> = self.roots.iter().copied().collect();
        writeln!(output, "source\t{}", krk_and_kqk::build_id())?;
        writeln!(output, "method\t{}", self.method.name())?;
        for (index, node) in self.nodes.iter().enumerate() {
            let state = node.state;
            let value = self.values[index].map_or_else(|| "-".into(), |value| value.to_string());
            writeln!(
                output,
                "node\t{index}\t{}\t{}\t{value}\t{}\t{:?}",
                u8::from(roots.contains(&index)),
                u8::from(node.failed),
                self.method.fen(state.king, state.piece, state.black),
                state.memory
            )?;
            let mut distinct = Vec::new();
            for edge in &node.edges {
                let key = (edge.choice.movement, edge.choice.memory, edge.choice.label);
                let choice = distinct
                    .iter()
                    .position(|candidate| *candidate == key)
                    .unwrap_or_else(|| {
                        distinct.push(key);
                        distinct.len() - 1
                    });
                let (king, piece) = edge.choice.movement;
                let (from, to) = if king != state.king {
                    (state.king, king)
                } else {
                    (state.piece, piece)
                };
                let white = format!("{}{}", board::square_name(from), board::square_name(to));
                let black = edge.reply.map_or_else(
                    || "-".into(),
                    |square| {
                        format!(
                            "{}{}",
                            board::square_name(state.black),
                            board::square_name(square)
                        )
                    },
                );
                let target = edge
                    .target
                    .map_or_else(|| "-".into(), |target| target.to_string());
                writeln!(
                    output,
                    "edge\t{index}\t{choice}\t{white}\t{black}\t{target}\t{}",
                    edge.choice.label
                )?;
            }
        }
        output.flush()
    }

    pub fn longest_line(&self, fen: &str) -> Result<Vec<String>, String> {
        let (king, piece, black) = self.method.parse(fen).ok_or("invalid FEN")?;
        if !self.method.legal(king, piece, black) {
            return Err("illegal White-to-move starting position".into());
        }
        let start = State::start(self.method, king, piece, black);
        let mut index = *self
            .indices
            .get(&start)
            .ok_or("starting position absent from graph")?;
        let expected =
            self.values[index].ok_or("no finite forced mate under every permitted choice")?;
        let mut moves = Vec::new();
        loop {
            let node = &self.nodes[index];
            let edge = node
                .edges
                .iter()
                .max_by_key(|edge| {
                    edge.target
                        .map_or(1, |child| self.values[child].unwrap() + 1)
                })
                .ok_or("method supplies no move")?;
            let (king, piece) = edge.choice.movement;
            let (from, to) = if king != node.state.king {
                (node.state.king, king)
            } else {
                (node.state.piece, piece)
            };
            moves.push(format!(
                "{}{}",
                board::square_name(from),
                board::square_name(to)
            ));
            if let Some(black) = edge.reply {
                moves.push(format!(
                    "{}{}",
                    board::square_name(node.state.black),
                    board::square_name(black)
                ));
            }
            match edge.target {
                Some(child) => index = child,
                None => break,
            }
        }
        assert_eq!(
            moves.len().div_ceil(2),
            expected,
            "line length must equal the all-choice value"
        );
        Ok(moves)
    }
}

pub fn print_moves(method: Method, fen: &str) -> Result<(), String> {
    let (king, piece, black) = method.parse(fen).ok_or("invalid FEN")?;
    if !method.legal(king, piece, black) {
        return Err("illegal starting position".into());
    }
    let allowed = choices(method, State::start(method, king, piece, black));
    if allowed.is_empty() {
        return Err(format!("{fen}: instruction supplies no legal move"));
    }
    for choice in allowed {
        let (next_king, next_piece) = choice.movement;
        let (from, to) = if next_king != king {
            (king, next_king)
        } else {
            (piece, next_piece)
        };
        println!(
            "{} | {}{} | {}",
            fen,
            board::square_name(from),
            board::square_name(to),
            choice.label
        );
    }
    Ok(())
}
