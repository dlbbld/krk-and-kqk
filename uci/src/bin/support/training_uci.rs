//! UCI training opponent. The reference controllers select White's moves.
//! Values count remaining White moves, with both sides maximising within the method.
use cozy_chess::{Board as ChessBoard, Color, Piece, Square, util::parse_uci_move};
use krk_and_kqk::{board, core, kqk, krk};
use std::collections::{BTreeMap, HashMap};
use std::io::{self, BufRead, Write};

#[cfg(test)]
#[path = "training_uci/coverage.rs"]
mod coverage;

#[derive(Clone, Copy)]
#[allow(dead_code)] // Each binary selects one of the three methods.
pub enum Method {
    Half,
    Quarter,
    KnightFollow,
}

#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
enum Memory {
    Half(krk::half::Play),
    Quarter(krk::quarter::Play),
    Queen(kqk::knight_follow::Play),
}

#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
struct Board {
    king: u8,
    piece: u8,
    black: u8,
}

impl Method {
    fn name(self) -> &'static str {
        match self {
            Self::Half => "KRK half-board",
            Self::Quarter => "KRK quarter-board",
            Self::KnightFollow => "KQK Knight Follow",
        }
    }

    fn queen(self) -> bool {
        matches!(self, Self::KnightFollow)
    }

    fn start(self, b: Board) -> Memory {
        let Board { king, piece, black } = b;
        match self {
            Self::Half => Memory::Half(krk::half::Play::new(king, piece, black)),
            Self::Quarter => Memory::Quarter(krk::quarter::Play::new(king, piece, black)),
            Self::KnightFollow => Memory::Queen(kqk::knight_follow::Play::new(king, piece, black)),
        }
    }

    fn replies(self, b: Board) -> Vec<(u8, bool)> {
        let mut replies = Vec::new();
        let generate = if self.queen() {
            kqk::position::black_moves
        } else {
            core::black_moves
        };
        generate(b.king, b.piece, b.black, &mut replies);
        replies
    }
}

// Controllers express a White move as the resulting (king, rook/queen) squares.
type Placement = (u8, u8);
type Choices = BTreeMap<Placement, Vec<Memory>>;

fn choices(b: Board, memories: &[Memory]) -> Choices {
    let Board { king, piece, black } = b;
    let mut result = Choices::new();
    let mut add = |movement, next| {
        let compatible = result.entry(movement).or_default();
        if !compatible.contains(&next) {
            compatible.push(next);
        }
    };
    for &memory in memories {
        match memory {
            Memory::Half(play) => {
                for action in play.moves(king, piece, black) {
                    let mut next = play;
                    next.advance(action);
                    add(action.movement, Memory::Half(next));
                }
            }
            Memory::Quarter(mut play) => {
                for movement in play.moves(king, piece, black) {
                    add(movement, Memory::Quarter(play));
                }
            }
            Memory::Queen(play) => {
                for action in play.moves(king, piece, black) {
                    let mut next = play;
                    next.advance(action);
                    add(action.movement, Memory::Queen(next));
                }
            }
        }
    }
    result
}

type Move = (u8, u8);

fn white_move(b: Board, (king, piece): Placement) -> Move {
    if b.king != king {
        (b.king, king)
    } else {
        (b.piece, piece)
    }
}

fn notation((from, to): Move) -> String {
    board::square_name(from) + &board::square_name(to)
}

struct Solver {
    method: Method,
    cache: HashMap<(Board, Vec<Memory>), u16>,
}

const DRAW: u16 = u16::MAX;

impl Solver {
    fn white_value(&mut self, b: Board, memories: &[Memory]) -> u16 {
        let key = (b, memories.to_vec());
        if let Some(&value) = self.cache.get(&key) {
            return value;
        }
        let value = self
            .white_scores(b, memories)
            .into_iter()
            .map(|(_, v)| v)
            .max()
            .expect("a reached White method state supplies a move");
        self.cache.insert(key, value);
        value
    }

    fn white_scores(&mut self, b: Board, memories: &[Memory]) -> Vec<(Move, u16)> {
        choices(b, memories)
            .into_iter()
            .map(|((king, piece), next)| {
                let after = Board { king, piece, ..b };
                // On every permitted terminal White move the reference method mates.
                let worst = self
                    .black_scores(after, &next)
                    .into_iter()
                    .map(|(_, v)| v)
                    .max()
                    .unwrap_or(0);
                (white_move(b, (king, piece)), worst.saturating_add(1))
            })
            .collect()
    }

    fn black_scores(&mut self, b: Board, memories: &[Memory]) -> Vec<(Move, u16)> {
        self.method
            .replies(b)
            .into_iter()
            .map(|(square, capture)| {
                let next = Board { black: square, ..b };
                let score = if capture {
                    DRAW
                } else if memories.is_empty() {
                    // Black-to-move setup, or White left the method: restart after this reply.
                    self.white_value(next, &[self.method.start(next)])
                } else {
                    self.white_value(next, memories)
                };
                ((b.black, square), score)
            })
            .collect()
    }
}

struct Game {
    board: Board,
    attacker_to_move: bool,
    attacker: Color,
    memories: Vec<Memory>,
    restarted: bool,
}

impl Game {
    fn from_board(method: Method, position: &ChessBoard) -> Option<Self> {
        if position.occupied().len() != 3 {
            return None;
        }
        let piece = position
            .pieces(if method.queen() {
                Piece::Queen
            } else {
                Piece::Rook
            })
            .next_square()?;
        let attacker = position.color_on(piece)?;
        // Run the written White method in its own coordinates when Black owns the piece.
        let orient = |sq: Square| sq as u8 ^ if attacker == Color::Black { 56 } else { 0 };
        let board = Board {
            king: orient(position.king(attacker)),
            piece: orient(piece),
            black: orient(position.king(!attacker)),
        };
        let attacker_to_move = position.side_to_move() == attacker;
        let memories = if attacker_to_move {
            vec![method.start(board)]
        } else {
            Vec::new()
        };
        Some(Self {
            board,
            attacker_to_move,
            attacker,
            memories,
            restarted: false,
        })
    }

    fn read(method: Method, fields: &[&str]) -> Result<Self, &'static str> {
        let (mut position, tail) = match fields {
            ["startpos", tail @ ..] => (ChessBoard::default(), tail),
            ["fen", placement, turn, rights, ep, half, full, tail @ ..] => {
                // The GUI adjudicates the move clocks. Only placement, turn and rights
                // affect legal moves; accept FEN clocks beyond the parser's integer limits.
                if half.parse::<u64>().is_err() || full.parse::<u64>().unwrap_or(0) == 0 {
                    return Err("Invalid FEN move counters.");
                }
                let fen = format!("{placement} {turn} {rights} {ep} 0 1");
                (
                    ChessBoard::from_fen(&fen, false).map_err(|_| "Illegal starting FEN.")?,
                    tail,
                )
            }
            _ => return Err("Expected startpos or a six-field FEN."),
        };
        let mut game = Self::from_board(method, &position);
        if !tail.is_empty() {
            let moves = tail
                .strip_prefix(&["moves"])
                .ok_or("Expected moves after position.")?;
            for token in moves {
                let mv = parse_uci_move(&position, token).map_err(|_| "Invalid move notation.")?;
                position
                    .try_play(mv)
                    .map_err(|_| "Illegal move in position history.")?;
                let mut next = Self::from_board(method, &position);
                if let (Some(previous), Some(current)) = (&mut game, &mut next) {
                    current.restarted = previous.restarted;
                    if previous.attacker_to_move {
                        let placement = (current.board.king, current.board.piece);
                        current.memories = choices(previous.board, &previous.memories)
                            .remove(&placement)
                            .unwrap_or_default();
                        current.restarted |= current.memories.is_empty();
                    } else if !previous.memories.is_empty() {
                        current.memories = std::mem::take(&mut previous.memories);
                    }
                }
                game = next;
            }
        }
        game.ok_or(if method.queen() {
            "This engine plays KQK positions."
        } else {
            "This engine plays KRK positions."
        })
    }

    fn best(&self, solver: &mut Solver, args: &[&str]) -> Option<(Move, u16)> {
        let allowed = args.iter().position(|&s| s == "searchmoves").map(|i| {
            args[i + 1..]
                .iter()
                .copied()
                .take_while(|s| {
                    let b = s.as_bytes();
                    b.len() >= 4 && (b'a'..=b'h').contains(&b[0]) && (b'1'..=b'8').contains(&b[1])
                })
                .collect::<Vec<_>>()
        });
        let scores = if self.attacker_to_move {
            solver.white_scores(self.board, &self.memories)
        } else {
            solver.black_scores(self.board, &self.memories)
        };
        let flip = if self.attacker == Color::Black { 56 } else { 0 };
        scores
            .into_iter()
            .map(|((from, to), score)| ((from ^ flip, to ^ flip), score))
            .filter(|&(m, _)| {
                allowed
                    .as_ref()
                    .is_none_or(|moves| moves.contains(&notation(m).as_str()))
            })
            .min_by_key(|&(m, score)| (DRAW - score, m))
    }
}

pub fn run(method: Method) {
    let mut solver = Solver {
        method,
        cache: HashMap::new(),
    };
    let mut game = Err("Set up a training position first.");
    let mut deferred = None;
    for line in io::stdin().lock().lines().map_while(Result::ok) {
        let words: Vec<_> = line.split_whitespace().collect();
        let Some((&command, args)) = words.split_first() else {
            continue;
        };
        match command {
            "uci" => {
                println!(
                    "id name {} training\nid author KRK and KQK project\nuciok",
                    method.name()
                );
            }
            "isready" => println!("readyok"),
            "ucinewgame" => {
                game = Err("Set up a training position first.");
                deferred = None;
                solver.cache.clear();
            }
            "position" => {
                game = Game::read(method, args);
                deferred = None;
            }
            "go" => {
                let mut answer = String::from("0000");
                match &game {
                    Err(message) => println!("info string {message}"),
                    Ok(g) => {
                        if g.restarted {
                            println!(
                                "info string The attacking side departed from the method. Restarting after the defender's reply."
                            );
                        }
                        if let Some((mv, score)) = g.best(&mut solver, args) {
                            answer = notation(mv);
                            if score == DRAW {
                                println!("info score cp 0 pv {answer}");
                            } else {
                                let mate = if g.attacker_to_move {
                                    i32::from(score)
                                } else {
                                    -i32::from(score)
                                };
                                println!("info score mate {mate} pv {answer}");
                            }
                        }
                    }
                }
                if args.contains(&"infinite") || args.contains(&"ponder") {
                    deferred = Some(answer);
                } else {
                    println!("bestmove {answer}");
                }
            }
            "stop" | "ponderhit" => {
                if let Some(answer) = deferred.take() {
                    println!("bestmove {answer}");
                }
            }
            "quit" => break,
            _ => {}
        }
        if io::stdout().flush().is_err() {
            break;
        }
    }
}
